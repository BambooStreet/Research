# Research Idea Assistant

AI 기반 연구 아이디어 개발 및 검증 도구입니다. Claude와의 구조화된 대화를 통해 연구자가 아이디어를 **탐색 → 정제 → 검증**하는 과정을 지원합니다.

## 주요 기능

- **다단계 연구 파이프라인**: 탐색(Exploration) → 정제(Refinement) → 검증(Validation) 3단계로 연구 아이디어를 체계적으로 발전
- **실시간 논문 검색**: ArXiv, Semantic Scholar API를 통한 관련 논문 자동 검색 및 분석
- **근거 기반 추론**: 모든 신규성/타당성 주장에 논문 인용을 요구하는 증거 기반 시스템
- **스트리밍 대화**: SSE(Server-Sent Events) 기반 실시간 응답 스트리밍
- **세션 관리**: SQLite 기반 다중 세션 지원, 아티팩트 및 증거 자동 저장
- **논문 업로드**: PDF/TXT 파일 업로드를 통한 사용자 논문 메타데이터 추출

## 기술 스택

| 구분 | 기술 |
|------|------|
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS |
| **Backend** | FastAPI, SQLAlchemy 2.0, Uvicorn |
| **LLM** | Anthropic Claude API (SDK 0.42+) |
| **검색** | ArXiv API, Semantic Scholar API |
| **DB** | SQLite |
| **기타** | PyMuPDF (PDF 파싱), httpx (비동기 HTTP) |

## 프로젝트 구조

```
Research/
├── frontend/                # React SPA
│   ├── src/
│   │   ├── components/      # UI 컴포넌트 (ChatView, SessionSidebar 등)
│   │   ├── hooks/           # 커스텀 훅 (useChat, useSessions)
│   │   ├── api/             # API 클라이언트
│   │   └── types/           # TypeScript 인터페이스
│   └── vite.config.ts       # Vite 설정 (/api 프록시 포함)
│
├── backend/                 # FastAPI 서버
│   ├── main.py              # 앱 초기화, CORS, 라우터 등록
│   ├── config.py            # 환경 설정
│   ├── routers/             # API 엔드포인트 (chat, sessions, upload)
│   ├── db/                  # DB 모델 및 연결
│   ├── llm/                 # Claude 통합 (클라이언트, 도구, 도구 실행)
│   ├── pipeline/            # 오케스트레이션 (단계 관리, 프롬프트, 아티팩트)
│   ├── search/              # 논문 검색 (ArXiv, Semantic Scholar, 캐싱)
│   └── schemas/             # Pydantic 요청/응답 스키마
│
└── .gitignore
```

## 설치 및 실행

### 사전 요구사항

- Python 3.10+ (또는 [uv](https://docs.astral.sh/uv/))
- Node.js 16+
- Anthropic API Key

### 1. 환경 변수 설정

`backend/.env` 파일을 생성하고 다음 값을 설정합니다:

```env
ANTHROPIC_API_KEY=sk-ant-...    # 필수
S2_API_KEY=...                   # 선택 (Semantic Scholar, 설정 시 rate limit 완화)
```

### 2. Backend 실행

**uv 사용 (권장)**

```bash
cd backend
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
uv run uvicorn main:app --reload --host localhost --port 8000
```

**venv + pip 사용**

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host localhost --port 8000
```

### 3. Frontend 실행

```bash
cd frontend
npm install
npm run dev
```

`http://localhost:5173`에서 앱에 접속할 수 있습니다.

## 파이프라인 동작 방식

1. **탐색 (Exploration)**: ArXiv/Semantic Scholar에서 논문을 검색하고, 5~8개의 연구 방향 후보를 신규성·타당성·검증 용이성 기준으로 평가
2. **정제 (Refinement)**: 선택한 연구 방향에 대해 기존 연구와의 차별점 분석, 적대적 신규성 평가 수행
3. **검증 (Validation)**: 최소 실험 설계, 성공/실패 기준 정의, kill/continue 조건 수립

각 단계에서 Claude는 `search_papers`, `get_paper_details`, `expand_related_papers` 등의 도구를 자율적으로 호출하여 근거를 수집합니다.

## 설정 옵션

| 변수 | 기본값 | 설명 |
|------|--------|------|
| `ANTHROPIC_API_KEY` | - | Claude API 키 (필수) |
| `S2_API_KEY` | - | Semantic Scholar API 키 (선택) |
| `MODEL_FAST` | `claude-sonnet-4-20250514` | 탐색 단계 모델 |
| `MODEL_DEEP` | `claude-sonnet-4-20250514` | 정제/검증 단계 모델 |
| `MAX_TOKENS` | `4096` | 최대 응답 토큰 수 |
| `MAX_UPLOAD_SIZE_MB` | `50` | 최대 업로드 파일 크기 |

데이터베이스는 `~/.research-assistant/data.db`에 저장됩니다.

## 라이선스

MIT
