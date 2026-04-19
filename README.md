# 🧠 GraphRAG Visualizer

**GraphRAG Visualizer**는 비정형 텍스트 데이터로부터 지식 그래프(Knowledge Graph)를 추출하고, 이를 기반으로 지능형 하이브리드 RAG(Retrieval-Augmented Generation) 채팅을 경험할 수 있는 인터랙티브 웹 어플리케이션입니다.

사용자가 직접 온톨로지(지식의 구조)를 설계하고, Gemini AI를 통해 실시간으로 지식이 연결되는 과정을 프리미엄 시각화 UI로 확인할 수 있습니다.

## ✨ 주요 기능

- **🛠️ Dynamic Ontology Editor**: 노드 카테고리와 관계 타입을 사용자가 직접 정의할 수 있는 CRUD 인터페이스 제공.
- **📊 Real-time Graph Extraction**: Gemini AI 모델을 활용하여 복잡한 문서에서 객체(Node)와 관계(Edge)를 실시간으로 추출.
- **🎨 Premium Visualization**: `react-force-graph-2d` 기반의 고품질 네트워크 시각화. 노드 컬러 코딩 및 관계선 라벨 표시 지원.
- **💬 Hybrid RAG Chatbot**: 지식 그래프의 구조적 데이터와 원본 텍스트의 맥락적 데이터를 동시에 참고하여 답변하는 지능형 채팅 모듈.
- **☀️/🌙 Theme Toggle**: 사용자의 환경에 최적화된 다크 모드 및 라이트 모드 지원.
- **📱 Responsive Layout**: 어떤 해상도나 배율에서도 깨지지 않는 유연한 대시보드 레이아웃.

## 🛠️ 기술 스택

### Backend
- **Framework**: FastAPI
- **AI Model**: Google Gemini (Google GenAI SDK)
- **Environment**: Python 3.10+, `python-dotenv`

### Frontend
- **Framework**: React (Vite)
- **Visualization**: `react-force-graph-2d`
- **Iconography**: `lucide-react`
- **Styling**: Vanilla CSS (Global Scaling & Glassmorphism)
- **HTTP Client**: Axios

## 🚀 시작하기

### 1. 환경 설정 (.env)
프로젝트 루트 또는 `backend` 폴더에 `.env` 파일을 생성하고 Gemini API 키를 설정합니다.
```env
GEMINI_API_KEY=your_api_key_here
```

### 2. Backend 실행
```bash
cd visualizer/backend
pip install -r requirements.txt
python main.py
```

### 3. Frontend 실행
```bash
cd visualizer/frontend
npm install
npm run dev
```
브라우저에서 `http://localhost:5173` 접속 시 앱이 실행됩니다.

## 📝 사용 예시
1. **Ontology Editor**: 왼쪽 패널에서 `Person`, `Device`, `Error` 등의 라벨을 추가합니다.
2. **Input Context**: 분석하고자 하는 수리 매뉴얼이나 텍스트를 입력합니다.
3. **Build Graph**: `Build Knowledge Graph` 버튼을 클릭하여 지식을 추출합니다.
4. **Chat**: 우측 채팅창에서 질문을 던져 분석 결과를 확인합니다.

## 📄 라이선스
이 프로젝트는 MIT 라이선스에 따라 자유롭게 사용할 수 있습니다.
