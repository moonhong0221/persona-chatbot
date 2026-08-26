# 1단계: 터미널에서 실행하는 최소 예제 챗봇입니다.
# 실행: .venv/Scripts/python.exe chat_cli.py

# 전체 흐름: 입력받기 -> 히스토리에 추가 -> 시스템 프롬프트 + 전체 히스토리로 API 호출 ->  테스트 추출 -> 히스토리에 추가 -> 출력 -> 반복

import sys
# sys: 표준 입출력(stdin/stdout) 스트림 인코딩을 직접 제어하기 위해 필요한 표준 라이브러리

import anthropic  
# anthropic: claude API를 호출하기 위한 공식 SDK
# 이 안에 Anthropic 클라이언트 클래스, APIError등 예외 클래스들이 들어있음

from dotenv import load_dotenv    # .env파일에 넣어둔 API 키를 Python에서 사용할 수 있게 해줌
# python-dotenv 패키지에서 load_dotenv 함수만 가져옴
# .env 파일의 KEY=VALUE 줄들을 환경변수(os.environ)로 등록해주는 역할

from persona import PERSONA_SYSTEM_PROMPT   # 페르소나를 결정하는 부분 
# 같은 폴더의 persona.py에서 PERSONA_SYSTEM_PROMPT 변수를 가져옴
# 이 변수는 Claude에게 "유키"라는 페르소나(역할/말투/제약)를 지정하는 시스템 프롬프트 문자열


# Windows 콘솔 환경에 따라 한글 입출력이 깨지는 경우가 있어
# 표준 입출력을 UTF-8로 강제 고정합니다.
sys.stdin.reconfigure(encoding="utf-8")
# 터미널에서 "입력받는" 스트림의 인코딩을 UTF-8로 재설정
# (Windows 콘솔 기본 인코딩이 CP949 등일 때 한글 입력이 깨지는 걸 방지)

sys.stdout.reconfigure(encoding="utf-8")
# 터미널에 "출력하는" 스트림의 인코딩도 UTF-8로 재설정
# (한글 출력이 깨지는 걸 방지)

# .env 파일에 있는 ANTHROPIC_API_KEY를 환경변수로 불러옵니다.
load_dotenv()
# 현재 디렉토리(또는 상위 경로)의 .env 파일을 찾아서
# 그 안의 ANTHROPIC_API_KEY=sk-ant-... 같은 값을 os.environ에 등록
# 이 줄을 실행한 뒤부터 os.environ["ANTHROPIC_API_KEY"]로 접근 가능해짐

# 클라이언트를 만듭니다. api_key를 직접 안 넣어도
# ANTHROPIC_API_KEY 환경변수를 자동으로 읽어갑니다.
client = anthropic.Anthropic()
# API 클라이언트 객체 생성
# 생성자에 api_key를 명시하지 않으면 SDK가 자동으로 ANTHROPIC_API_KEY 환경변수를 찾아서 사용
# (방금 load_dotenv()로 이미 등록해뒀으므로 여기서 자동 인증됨)

MODEL = "claude-opus-5"
# 매 API 호출마다 사용할 모델 이름을 상수로 분리
# 나중에 모델을 바꾸고 싶으면 이 한 줄만 수정하면 됨

# 대화 기록을 저장할 리스트입니다.
# {"role": "user", ...}, {"role": "assistant", ...} 형태로 계속 쌓아가야
# Claude가 이전 대화 내용을 "기억"한 것처럼 답할 수 있습니다.
messages = []
# 빈 리스트로 시작
# Claude API는 서버 쪽에 대화 상태를 저장하지 않는 stateless 구조이기 때문에
# 매 요청마다 이 리스트 전체(과거 대화 전부)를 통째로 함께 보내야
# 이전 맥락을 이어받은 것처럼 답변할 수 있음


def ask_claude(user_input: str) -> str:
    # 사용자 입력(문자열)을 받아서 Claude의 답변(문자열)을 돌려주는 함수
    # 2단계부터는 "스트리밍" 방식으로 바뀌어서, 답변 전체가 다 만들어질 때까지
    # 기다리지 않고 토큰이 생성되는 즉시 화면에 바로바로 출력합니다.

    """사용자 입력을 받아 Claude의 답변을 실시간 출력하고, 최종 텍스트를 돌려주는 함수"""

    # 이번에 사용자가 보낸 메시지를 대화 기록에 추가합니다.
    messages.append({"role": "user", "content": user_input})
    # 사용자 입력을 role="user"로 감싸서 messages 리스트 끝에 추가
    # 이 시점의 messages = [이전 턴들...] + [이번 사용자 메시지]

    print("유키: ", end="", flush=True)
    # 답변이 시작되기 전에 먼저 "유키: " 라벨만 출력해둠
    # (스트리밍으로 뒤에 글자들이 이어서 출력될 예정이라 줄바꿈 없이 end="" 사용)

    with client.messages.stream(
        model=MODEL,
        # 위에서 정의한 모델 ID ("claude-opus-5") 사용

        max_tokens=64000,
        # 스트리밍 방식에서는 타임아웃 걱정이 적어서 최대 출력 토큰을 넉넉하게 잡음

        system=PERSONA_SYSTEM_PROMPT,  # 페르소나(역할) 지정
        # 대화 목록과는 별도로 전달되는 시스템 프롬프트
        # Claude의 역할, 말투, 지켜야 할 제약 등을 지정

        messages=messages,  # 지금까지의 전체 대화 기록을 함께 보냄
        # user/assistant가 번갈아 쌓인 전체 히스토리를 그대로 전송
        # 이래야 Claude가 이전 대화 맥락을 "기억"하는 것처럼 응답 가능
    ) as stream:
        # client.messages.stream(...)은 with 블록(context manager)으로 사용
        # 블록을 벗어나면 연결이 자동으로 정리됨

        for text in stream.text_stream:
            # stream.text_stream: 텍스트가 생성되는 대로 조각(chunk)씩 흘러나오는 반복자
            print(text, end="", flush=True)
            # 조각을 받는 즉시 화면에 출력 (줄바꿈 없이 이어붙임)

        print()  # 답변이 다 끝난 뒤 줄바꿈 한 번

        final_message = stream.get_final_message()
        # 스트리밍이 끝난 뒤, 조각들이 다 합쳐진 완전한 응답 객체를 받아옴
        # (response.content, response.usage 등을 그대로 사용 가능)

    # final_message.content는 여러 블록으로 이루어진 리스트입니다.
    # 텍스트 블록(type == "text")만 골라서 하나로 합칩니다.
    reply_text = "".join(
        block.text for block in final_message.content if block.type == "text"
    )
    # 지금은 도구를 안 쓰므로 보통 텍스트 블록 하나만 오지만,
    # 방어적으로 type이 "text"인 블록만 필터링해서 .text를 이어붙임

    # Claude의 답변도 대화 기록에 추가해야 다음 턴에서 맥락이 이어집니다.
    messages.append({"role": "assistant", "content": reply_text})
    # Claude의 답변을 role="assistant"로 감싸서 히스토리에 추가
    # 이 줄이 빠지면 다음 턴에서 Claude가 자기가 방금 뭐라고 답했는지 모르게 됨

    return reply_text
    # 호출한 쪽(main 함수)으로 답변 텍스트를 반환


def main():
    print("일본 취업 상담 챗봇입니다. 종료하려면 'exit' 또는 'quit'을 입력하세요.\n")
    # 프로그램 시작 시 안내 메시지 한 번 출력

    while True:
        # 무한 루프 시작 — exit/quit 입력이나 Ctrl+C 전까지 계속 반복

        user_input = input("나: ").strip()
        # 터미널에 "나: " 프롬프트를 띄우고 사용자 입력을 기다림
        # .strip()으로 입력 앞뒤의 공백/개행 문자 제거

        if user_input.lower() in ("exit", "quit"):
            print("상담을 종료합니다.")
            break
        # 대소문자 구분 없이 "exit" 또는 "quit"이면
        # 종료 메시지 출력 후 break로 while 루프 탈출 → 프로그램 종료

        if not user_input:
            continue
        # 빈 문자열(그냥 엔터만 친 경우)이면 아무 처리 없이 다음 루프로 건너뜀
        # (불필요한 API 호출 방지)

        try:
            ask_claude(user_input)
            # 위에서 정의한 ask_claude 함수 호출
            # 답변은 함수 안에서 이미 스트리밍으로 다 출력했으므로, 여기서는 반환값을 따로 쓰지 않음
            print()  # 다음 "나: " 프롬프트와 구분되도록 빈 줄 하나 추가

        except anthropic.RateLimitError:
            # 너무 짧은 시간에 요청을 많이 보내서 속도 제한에 걸린 경우
            print("\n[요청이 너무 많습니다. 잠시 후 다시 시도해주세요.]\n")

        except anthropic.APIConnectionError:
            # 네트워크 연결 자체가 안 된 경우 (인터넷 끊김 등)
            print("\n[연결에 실패했습니다. 인터넷 연결을 확인해주세요.]\n")

        except anthropic.APIStatusError as e:
            # 그 외 API가 오류 응답을 준 경우 (인증 실패, 잘못된 요청 등)
            print(f"\n[오류가 발생했습니다: {e}]\n")
            # 위 세 개의 except를 구체적인 것부터 순서대로 둬서
            # 오류 종류에 따라 다른 안내 메시지를 보여줄 수 있게 함


if __name__ == "__main__":
    main()
    # 이 파일을 "직접" 실행했을 때만 main() 호출
    # (다른 파일에서 import chat_cli로 불러올 경우엔 자동 실행되지 않게 하는 관용구)