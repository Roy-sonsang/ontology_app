import os
import json
from typing import List, Dict, Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from dotenv import load_dotenv
# import numpy as np (미사용으로 제거)

load_dotenv(dotenv_path="../../.env")

app = FastAPI()

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL_ID = "gemini-3.1-flash-lite-preview"

class OntologyItem(BaseModel):
    name: str
    description: str

class Ontology(BaseModel):
    node_labels: List[OntologyItem]
    relationship_types: List[OntologyItem]

class ExtractionRequest(BaseModel):
    text: str
    ontology: Ontology

class ChatRequest(BaseModel):
    query: str
    graph: Dict[str, Any]
    content: str # 원본 텍스트

@app.post("/extract")
async def extract_graph(request: ExtractionRequest):
    ontology_str = f"Node Labels: {[item.name for item in request.ontology.node_labels]}\nRelationship Types: {[item.name for item in request.ontology.relationship_types]}"
    
    prompt = "당신은 지식 그래프 추출 전문가입니다.\n"
    prompt += "다음 온톨로지 규칙을 바탕으로 제시된 텍스트에서 노드와 관계를 추출하세요.\n\n"
    prompt += f"[Ontology Rules]\n{ontology_str}\n\n"
    prompt += f"[Text]\n{request.text}\n\n"
    prompt += "반드시 다음 JSON 형식으로만 답변하세요:\n"
    prompt += '{\n  "nodes": [{"id": "name", "label": "type", "properties": {"desc": "..."}}],\n  "edges": [{"source": "name", "target": "name", "type": "relation_type"}]\n}\n'
    
    try:
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt,
            config={"response_mime_type": "application/json"}
        )
        print("Model response received.")
        return json.loads(response.text)
    except Exception as e:
        print(f"Extraction Error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def hybrid_chat(request: ChatRequest):
    # 하이브리드 RAG 시뮬레이션
    # 1. 그래프 탐색 (질문 키워드와 관련된 노드 찾기)
    # 2. 텍스트 검색 (질문 키워드와 관련된 문장 찾기)
    
    prompt = f"""
    당신은 수리 도우미 전문가입니다. 
    제공된 지식 그래프 데이터와 원본 텍스트를 모두 참고하여 사용자의 질문에 답변하세요.
    
    [Knowledge Graph]
    {json.dumps(request.graph, ensure_ascii=False)}
    
    [Full Text Context]
    {request.content}
    
    [User Question]
    {request.query}
    
    답변에는 다음 내용을 포함하세요:
    1. 질문에 대한 직접적인 해결책
    2. 참고한 그래프 노드와 관계 (어떤 연결을 통해 원인을 찾았는지)
    3. 원본 텍스트의 상세 주의사항
    """
    
    try:
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt
        )
        return {"answer": response.text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
