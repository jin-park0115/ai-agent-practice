# My Safety RAG Portfolio

## Chapter 01 — Basic RAG baseline

- 서비스 목적과 대상 사용자: 건설·고소작업 현장 작업자와 안전관리자가 안전대 착용·점검 기준을 질문하면 공식 교육자료 근거와 함께 답하는 교육용 파일럿. 현장 안전 판단을 대체하지 않는다.
- 전체 아키텍처와 오늘 구현한 빌딩블록: React(Vite) → FastAPI `/api/query` → LangGraph(route → retrieve → prevention/regulation) → PostgreSQL pgvector 검색 → LLM 생성. MOCK(기본)/LIVE(토큰 승인) 분리, LangSmith 자동 추적.
- 직접 수정한 기능 및 파일:
  - `api/index.py`: LIVE 검색 503 원인(`search_chunks` 인자명 불일치) 수정, `/api/query` 인증을 `HTTPBearer`로 바꿔 Swagger Authorize로 LIVE 호출 가능
  - `src.jsx`: 서비스 제목·배경색 개인화, 응답의 검색 후보 근거(source · page) 목록 표시
- 데이터셋 버전 / 모델 / 임베딩 / Top-K: 안전대 교육자료 웹용 PDF 1개(3페이지, 3청크) / 채팅 모델 `CHAT_MODEL` 설정값 / `text-embedding-3-small`(1536차원) / Top-K 4
- 실제 측정한 지표와 한계:
  - LIVE 1문항(착용 전 점검사항): HTTP 200, route=prevention, top1 근거=p.3, 원문 대조 결과 근거 일치·환각 없음(마지막 일반 권고 문장만 원문 외)
  - 출처 태그가 항목별이 아닌 1회만 표기됨
  - Hit@K, MRR, 정답률(평가셋 기준): NOT_RUN — 평가셋 1문항뿐이라 지표로 쓰지 않음
  - MOCK 계약: M01~M04는 STEP 11에서 확인
- 테스트 / 빌드 결과: `pytest tests` 342 passed(`RAG_DB_BACKEND=supabase` 기본값 기준), `npm run build` 성공
- Preview URL (공개 가능할 때): NOT_RUN (STEP 12에서 확인)
- 다음 Chapter에서 개선할 점: 평가셋 확장(관련·무관·복합 질문)과 Hit@K 측정, 항목별 출처 표기, 로컬 `.env`가 테스트에 섞이지 않게 테스트 환경 분리
