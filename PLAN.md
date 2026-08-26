# 일본 취업 상담 페르소나 챗봇 - 개발 플랜

## 목표

일본 취업(취업활동, 이력서/ES, 면접, 비자, 직장 문화 등)을 도와주는 페르소나 챗봇의 최소 예제(MVP)를 만든다.
**터미널 CLI로 먼저 동작을 확인한 뒤, 같은 로직을 그대로 옮겨 웹 UI(Streamlit)로 넘어간다.**

## 스택

- 언어: Python
- LLM: Anthropic Claude API (`anthropic` 파이썬 SDK)
- 모델: `claude-opus-5` (기본값. 비용을 낮추고 싶으면 `claude-sonnet-5`나 `claude-haiku-4-5`로 교체 가능)
- 웹 UI(3단계): Streamlit

## 파일 구조 (완성 시)

```
persona-chatbot/
  .env                  # ANTHROPIC_API_KEY (이미 생성됨, git에는 커밋 안 됨)
  .gitignore            # (이미 생성됨)
  requirements.txt       # anthropic, python-dotenv, streamlit
  persona.py             # 페르소나 시스템 프롬프트 정의
  chat_cli.py             # 1단계: 터미널 대화 루프
  app.py                  # 3단계: Streamlit 웹 UI
```

---

## 0단계 - 환경 준비 ✅ 완료

- [x] `requirements.txt` 작성 (`anthropic`, `python-dotenv`)
- [x] 가상환경 생성 및 패키지 설치
- [x] `.env`의 `ANTHROPIC_API_KEY`가 정상적으로 로드되는지 최소 스크립트로 확인 (`check_env.py`)

## 1단계 - 터미널 CLI 최소 예제 (여기서 먼저 확인) ✅ 완료

- [x] `persona.py`에 페르소나 시스템 프롬프트 작성
  - 역할: 일본 취업 준비를 돕는 상담사 (이력서/ES 첨삭, 면접 대비, 비자·재류자격 안내, 일본 기업 문화 조언 등)
  - 톤/말투, 답변 언어(한국어/일본어 혼용 여부) 정의
- [x] `chat_cli.py`에서:
  - `anthropic.Anthropic()` 클라이언트 생성 (환경변수 자동 인식)
  - `messages` 리스트에 대화 기록을 누적하며 턴마다 API 호출
  - `system`에 `persona.py`의 프롬프트 전달
  - 사용자 입력을 받아 응답을 출력하는 `while` 루프
  - (추가) Windows 한글 입출력 인코딩 깨짐 방지 처리
- [x] 터미널에서 실제로 몇 턴 대화해보며 페르소나가 의도대로 답하는지 확인
- [ ] 필요하면 시스템 프롬프트를 수정하며 톤/답변 스타일 튜닝 (사용자 직접 사용해보며 판단 예정)

**완료 기준:** 터미널에서 여러 턴 대화가 이어지고, 이전 대화 맥락을 기억하며, 일본 취업 관련 질문에 페르소나에 맞게 답한다.

## 2단계 - 대화 품질 다듬기

- [x] 스트리밍 응답으로 전환 (`client.messages.stream(...)`) - 답변이 실시간으로 출력되도록
- [ ] 페르소나 프롬프트 보완 (실제 대화해보며 어색한 답변 패턴 수정) - 필요할 때 진행
- [ ] 대화 기록이 너무 길어질 때의 처리 방식 결정 (지금 단계에서는 불필요하면 생략 가능)

## 3단계 - 간단한 웹 UI (Streamlit) ✅ 완료

- [x] `app.py` 작성
  - `st.session_state`로 대화 기록 관리 (CLI의 `messages` 리스트와 동일한 역할)
  - `st.chat_message` / `st.chat_input`으로 채팅 UI 구성
  - 1~2단계에서 검증한 시스템 프롬프트와 호출 로직을 그대로 재사용
  - 스트리밍 응답을 `st.write_stream`으로 표시
- [x] `streamlit run app.py`로 로컬 실행 후 브라우저에서 대화 테스트

**완료 기준:** 브라우저에서 채팅 UI로 대화가 가능하고, CLI 버전과 동일한 페르소나/품질로 응답한다.

---

## 지금 범위에 포함하지 않는 것 (나중에 필요하면 별도 논의)

- 이력서/ES 파일 업로드 및 분석 (Files API, 문서 파싱)
- RAG(채용공고·비자 규정 등 외부 지식 검색)
- 대화 기록 영구 저장(DB)
- 다중 사용자 인증/세션 관리
- 배포(클라우드 호스팅)
