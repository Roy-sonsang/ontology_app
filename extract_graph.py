import os
import json
from google import genai
from pypdf import PdfReader
from dotenv import load_dotenv

load_dotenv()

# 최신 google-genai SDK 
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 사용자 가용 목록 중 가장 최신인 3.1-flash-lite-preview 적용
MODEL_ID = "gemini-3.1-flash-lite-preview"

def extract_text_from_pdf(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

def get_graph_data(text):
    prompt = f"""
    당신은 텍스트에서 지식 그래프(Knowledge Graph)를 추출하는 전문가입니다.
    다음 텍스트를 분석하여 엔티티(Nodes)와 그들 간의 관계(Relationships)를 추출하세요.

    텍스트:
    {text}

    출력 형식은 반드시 다음과 같은 JSON이어야 합니다:
    {{
      "nodes": [
        {{"id": "엔티티명", "label": "유형(Person, Project, Tech 등)", "properties": {{"설명": "값"}}}}
      ],
      "relationships": [
        {{"source": "엔티티명", "target": "엔티티명", "type": "관계유형(MANAGES, USES, WORKS_ON 등)", "properties": {{"상세": "값"}}}}
      ]
    }}
    """
    
    response = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt
    )
    
    # JSON 추출 (마크다운 가드 제거)
    content = response.text.replace("```json", "").replace("```", "").strip()
    return json.loads(content)

if __name__ == "__main__":
    pdf_path = "sample_report.pdf"
    if os.path.exists(pdf_path):
        print("Extracting text from PDF...")
        text = extract_text_from_pdf(pdf_path)
        
        print(f"Requesting Gemini for graph data ({MODEL_ID})...")
        try:
            graph_data = get_graph_data(text)
            with open("graph_data.json", "w", encoding="utf-8") as f:
                json.dump(graph_data, f, ensure_ascii=False, indent=2)
            print("Successfully saved graph_data.json")
        except Exception as e:
            print(f"Error during extraction: {e}")
    else:
        print(f"File not found: {pdf_path}")
