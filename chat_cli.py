# 1단계: 터미널에서 실행하는 최소 예제 챗봇입니다.
# 실행: .venv/Scripts/python.exe chat_cli.py

import sys

import anthropic
from dotenv import load_dotenv

from persona import PERSONA_SYSTEM_PROMPT

# Windows 콘솔 환경에 따라 한글 입출력이 깨지는 경우가 있어
# 표준 입출력을 UTF-8로 강제 고정합니다.
sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")

# .env 파일에 있는 ANTHROPIC_API_KEY를 환경변수로 불러옵니다.
load_dotenv()

# 클라이언트를 만듭니다. api_key를 직접 안 넣어도
# ANTHROPIC_API_KEY 환경변수를 자동으로 읽어갑니다.
client = anthropic.Anthropic()

MODEL = "claude-opus-5"

# 대화 기록을 저장할 리스트입니다.
# {"role": "user", ...}, {"role": "assistant", ...} 형태로 계속 쌓아가야
# Claude가 이전 대화 내용을 "기억"한 것처럼 답할 수 있습니다.
messages = []


def ask_claude(user_input: str) -> str:
    """사용자 입력을 받아 Claude의 답변 텍스트를 돌려주는 함수"""

    # 이번에 사용자가 보낸 메시지를 대화 기록에 추가합니다.
    messages.append({"role": "user", "content": user_input})

    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=PERSONA_SYSTEM_PROMPT,  # 페르소나(역할) 지정
        messages=messages,  # 지금까지의 전체 대화 기록을 함께 보냄
    )

    # response.content는 여러 블록으로 이루어진 리스트입니다.
    # 텍스트 블록(type == "text")만 골라서 하나로 합칩니다.
    reply_text = "".join(
        block.text for block in response.content if block.type == "text"
    )

    # Claude의 답변도 대화 기록에 추가해야 다음 턴에서 맥락이 이어집니다.
    messages.append({"role": "assistant", "content": reply_text})

    return reply_text


def main():
    print("일본 취업 상담 챗봇입니다. 종료하려면 'exit' 또는 'quit'을 입력하세요.\n")

    while True:
        user_input = input("나: ").strip()

        if user_input.lower() in ("exit", "quit"):
            print("상담을 종료합니다.")
            break

        if not user_input:
            continue

        try:
            reply = ask_claude(user_input)
            print(f"유키: {reply}\n")
        except anthropic.APIError as e:
            # API 호출 자체가 실패한 경우 (네트워크, 요청 오류 등)
            print(f"[오류가 발생했습니다: {e}]\n")


if __name__ == "__main__":
    main()
