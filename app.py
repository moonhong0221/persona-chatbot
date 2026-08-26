# 3단계: 브라우저에서 실행하는 채팅 웹 UI입니다.
# 실행: streamlit run app.py
#
# chat_cli.py와 핵심 로직(페르소나, 대화 기록 누적, 스트리밍)은 동일하고,
# "터미널 입출력" 대신 "Streamlit 화면 요소"를 사용한다는 점만 다릅니다.

import anthropic
import streamlit as st
from dotenv import load_dotenv

from persona import PERSONA_SYSTEM_PROMPT

load_dotenv()
# .env 파일의 ANTHROPIC_API_KEY를 환경변수로 등록 (chat_cli.py와 동일)

client = anthropic.Anthropic()
MODEL = "claude-opus-5"

st.set_page_config(page_title="일본 취업 상담 챗봇")
st.title("일본 취업 상담 챗봇 - 유키")
# 브라우저 탭 제목과 페이지 상단 제목을 지정


# Streamlit은 사용자가 뭔가 입력할 때마다 이 파일 전체를 처음부터 다시 실행합니다.
# 그래서 대화 기록을 그냥 보통 변수(messages = [])에 두면 매번 초기화되어 사라집니다.
# st.session_state는 이 "다시 실행" 사이에도 값을 유지해주는 저장 공간입니다.
if "messages" not in st.session_state:
    st.session_state.messages = []
    # 처음 접속했을 때만 빈 리스트로 초기화 (chat_cli.py의 messages = [] 와 같은 역할)


# 지금까지 쌓인 대화 기록을 화면에 다시 그려줍니다.
# (다시 실행될 때마다 이 반복문이 처음부터 실행되어 이전 대화들을 다시 출력)
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        # st.chat_message("user") / st.chat_message("assistant")는
        # 말풍선 모양의 UI를 만들어주는 Streamlit 기능
        st.markdown(message["content"])


def stream_reply(user_input: str):
    """chat_cli.py의 ask_claude()와 같은 역할.
    다른 점: return 대신 yield를 써서, 텍스트 조각이 도착하는 대로
    Streamlit이 바로바로 화면에 그릴 수 있게 넘겨줍니다."""

    st.session_state.messages.append({"role": "user", "content": user_input})

    with client.messages.stream(
        model=MODEL,
        max_tokens=64000,
        system=PERSONA_SYSTEM_PROMPT,
        messages=st.session_state.messages,
    ) as stream:
        for text in stream.text_stream:
            yield text
            # print(text, ...) 대신 yield text
            # -> 이 함수를 호출하는 쪽(st.write_stream)이 조각을 하나씩 받아서 화면에 그림

        final_message = stream.get_final_message()

    reply_text = "".join(
        block.text for block in final_message.content if block.type == "text"
    )
    st.session_state.messages.append({"role": "assistant", "content": reply_text})
    # 완성된 답변을 대화 기록에 저장해야 다음 턴에서도 맥락이 이어짐


user_input = st.chat_input("메시지를 입력하세요")
# 화면 맨 아래에 채팅 입력창을 만듦. 사용자가 엔터를 치기 전까지는 None

if user_input:
    with st.chat_message("user"):
        st.markdown(user_input)
    # 사용자가 방금 입력한 내용을 먼저 화면에 표시

    with st.chat_message("assistant"):
        try:
            st.write_stream(stream_reply(user_input))
            # st.write_stream: 넘겨받은 제너레이터(stream_reply)가 yield하는 조각들을
            # 순서대로 받아서 실시간으로 화면에 이어붙여 출력해주는 Streamlit 전용 기능
        except anthropic.RateLimitError:
            st.error("요청이 너무 많습니다. 잠시 후 다시 시도해주세요.")
        except anthropic.APIConnectionError:
            st.error("연결에 실패했습니다. 인터넷 연결을 확인해주세요.")
        except anthropic.APIStatusError as e:
            st.error(f"오류가 발생했습니다: {e}")
