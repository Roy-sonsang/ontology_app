import os
from google import genai
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

# 최신 google-genai SDK
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL_ID = "gemini-3.1-flash-lite-preview"


def get_neo4j_context(query_text):
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "password123")

    driver = GraphDatabase.driver(uri, auth=(user, password))

    # 1. 질문에서 검색 키워드 추출 (한글 -> 영어 ID 유추 포함)
    kw_prompt = f"""
    다음 질문에서 지식 그래프 조회를 위한 핵심 엔티티 2~3개를 추출하세요.
    중요: 그래프의 ID가 영어(예: Park Ji-min)로 되어 있을 수 있으므로, 
    한글 이름에 대응하는 영어 표기나 핵심 명사를 반드시 포함하세요.
    결과는 콤마로만 구분하여 답하세요.
    질문: {query_text}
    """
    response = client.models.generate_content(model=MODEL_ID, contents=kw_prompt)
    keywords = [k.strip() for k in response.text.strip().split(",")]
    print(f"[*] 추출된 검색 키워드: {keywords}")

    context_chunks = []
    with driver.session() as session:
        for kw in keywords:
            # 2. 대소문자 무관하게 포함 여부 검색
            cypher = """
            MATCH (n)-[r]-(m)
            WHERE toLower(n.id) CONTAINS toLower($kw) OR toLower(m.id) CONTAINS toLower($kw)
            RETURN n.id, type(r), m.id, labels(n)[0], labels(m)[0] LIMIT 5
            """
            results = session.run(cypher, kw=kw)
            for record in results:
                chunk = f"({record[0]}:{record[3]}) -[{record[1]}]-> ({record[2]}:{record[4]})"
                context_chunks.append(chunk)

    driver.close()
    dedup_context = list(set(context_chunks))
    if dedup_context:
        print(f"[*] 그래프에서 {len(dedup_context)}개의 관계를 찾았습니다.")
    else:
        print("[!] 그래프에서 관련 정보를 찾지 못했습니다.")

    return "\n".join(dedup_context)


def answer_with_graph_rag(query_text):
    print(f"\n[Step 1] 질문 분석 및 그래프 검색 시작: {query_text}")
    context = get_neo4j_context(query_text)

    prompt = f"""
    당신은 지식 그래프 정보를 바탕으로 답변하는 전문가입니다.
    제공된 [그래프 데이터]는 실제 데이터베이스에서 검색된 신뢰할 수 있는 정보입니다.
    이 정보를 활용하여 [사용자 질문]에 대해 구체적이고 전문적으로 답변하세요.
    정보가 부족하다면 그래프 데이터를 기반으로 유추할 수 있는 점을 설명해 주세요.

    [그래프 데이터]:
    {context}

    [사용자 질문]:
    {query_text}
    """

    print("[Step 2] Gemini가 답변을 생성 중입니다...")
    response = client.models.generate_content(model=MODEL_ID, contents=prompt)
    return response.text


if __name__ == "__main__":
    import sys

    user_query = (
        " ".join(sys.argv[1:])
        if len(sys.argv) > 1
        else "프로젝트 피닉스에서 박지민과 이영희의 역할 차이는 무엇인가요?"
    )

    try:
        answer = answer_with_graph_rag(user_query)
        print("\n" + "=" * 50)
        print("Final GraphRAG Answer")
        print("=" * 50)
        print(answer)
    except Exception as e:
        print(f"\n[!] 에러 발생: {e}")
