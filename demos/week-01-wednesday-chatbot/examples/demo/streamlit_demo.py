"""langchain_demo.py의 체인에 Streamlit 채팅 화면을 입힌 데모입니다.

실행 (실습 폴더에서):
    .\\.venv\\Scripts\\python.exe -m streamlit run examples/demo/streamlit_demo.py

[Streamlit이 동작하는 방식 - 꼭 알아 두기]
Streamlit은 버튼을 누르거나 글을 보낼 때마다 이 파일을 "맨 위부터 끝까지 다시" 실행해요.
그래서 일반 변수는 매번 초기화되고, 계속 기억해야 하는 값(대화 기록)은
st.session_state라는 특별한 저장 공간에 넣어 둡니다.
"""

# ── 1. 필요한 도구 불러오기 (import) ─────────────────────────────
from os import getenv          # 환경 변수(예: API 키)를 읽는 함수
from pathlib import Path       # 파일·폴더 경로를 다루는 도구

import streamlit as st         # 웹 화면을 만드는 라이브러리. 보통 st라는 짧은 이름으로 써요.
from dotenv import load_dotenv # .env 파일의 내용을 환경 변수로 올려 주는 함수
from langchain_anthropic import ChatAnthropic                 # LangChain에서 Claude 모델을 부르는 도구
from langchain_core.output_parsers import StrOutputParser     # 모델 응답에서 글자만 꺼내는 도구
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder  # 프롬프트(질문 틀) 도구

# ── 2. API 키 준비 ──────────────────────────────────────────────
# __file__은 "지금 이 파일의 위치"예요.
# parents[2]는 두 단계 위 폴더(demo → examples → 실습 폴더)를 뜻해요.
# 이렇게 하면 터미널이 어느 폴더에 있든 실습 폴더의 .env를 찾을 수 있어요.
LAB_DIR = Path(__file__).resolve().parents[2]
load_dotenv(LAB_DIR / ".env")  # 이제 getenv("ANTHROPIC_API_KEY")로 키를 읽을 수 있어요.

# 첫 화면에 보여 줄 예시 질문 목록(리스트)이에요.
SUGGESTIONS = ["venv는 무엇인가요?", "리스트와 튜플 차이는?", "pip는 어떤 일을 하나요?"]


# ── 3. LangChain 체인 만들기 ───────────────────────────────────
# @st.cache_resource: 이 함수의 결과를 한 번만 만들고 저장해 두라는 표시예요.
# 파일이 매번 다시 실행되어도 체인을 새로 만들지 않아 빨라요.
@st.cache_resource
def build_chain():
    """langchain_demo.py와 같은 prompt | model | parser 체인이에요.

    채팅 화면에서는 앞선 문답도 함께 보내도록 history 자리를 하나 더 둡니다.
    """
    # (1) 프롬프트: 모델에게 보낼 메시지의 "틀"이에요.
    prompt = ChatPromptTemplate.from_messages([
        # system: 모델의 역할과 말투를 정하는 지시
        ("system", "당신은 친절한 파이썬 튜터입니다. 쉬운 한국어로 3문장 이내로 답하세요."),
        # history: 지금까지 주고받은 대화가 들어갈 빈자리 (그래서 이어서 질문할 수 있어요)
        MessagesPlaceholder("history"),
        # human: 사용자의 새 질문. {question} 자리에 실제 질문이 채워져요.
        ("human", "{question}"),
    ])
    # (2) 모델: 사용할 Claude 모델과 답변 최대 길이(max_tokens), 기다릴 시간(초)을 정해요.
    model = ChatAnthropic(model="claude-haiku-4-5", max_tokens=300, timeout=30)
    # (3) | 기호로 세 단계를 이어요: 프롬프트 → 모델 → 글자만 꺼내기
    return prompt | model | StrOutputParser()


# ── 4. 화면 윗부분 그리기 ───────────────────────────────────────
st.set_page_config(page_title="LangChain 데모 챗봇", page_icon=":material/smart_toy:")  # 브라우저 탭 제목·아이콘
st.title(":material/smart_toy: LangChain 데모 챗봇")  # 큰 제목
st.caption("prompt | ChatAnthropic | StrOutputParser 체인에 채팅 화면을 입혔어요.")  # 작은 설명 글

# API 키가 없으면 빨간 안내를 띄우고 st.stop()으로 여기서 실행을 멈춰요.
if not getenv("ANTHROPIC_API_KEY"):
    st.error("실습 폴더의 `.env`에 `ANTHROPIC_API_KEY`를 넣고 앱을 다시 실행하세요.")
    st.stop()

# ── 5. 대화 기록 저장 공간 준비 ─────────────────────────────────
# 처음 접속했을 때만 빈 리스트를 만들어요. (이미 있으면 기존 대화를 그대로 둬요)
# 각 대화는 {"role": "user" 또는 "assistant", "content": "내용"} 모양의 딕셔너리로 저장돼요.
if "messages" not in st.session_state:
    st.session_state.messages = []

# ── 6. 왼쪽 사이드바 ────────────────────────────────────────────
with st.sidebar:  # with 블록 안에 쓴 것은 모두 사이드바에 그려져요.
    st.subheader("설정")
    # st.button은 눌린 그 순간에만 True를 돌려줘요.
    if st.button("대화 지우기", icon=":material/delete:", use_container_width=True):
        st.session_state.messages = []            # 대화 기록 비우기
        st.session_state.pop("suggestion", None)  # 눌려 있던 예시 질문 선택도 지우기
        st.rerun()                                # 화면을 처음부터 다시 그리기
    st.caption("모델: claude-haiku-4-5 · max_tokens 300")

# ── 7. 지금까지의 대화를 말풍선으로 다시 그리기 ────────────────
# 파일이 매번 다시 실행되므로, 저장해 둔 대화를 매번 다시 그려 줘야 화면에 남아 있어요.
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):  # role에 맞는 아이콘의 말풍선을 만들어요.
        st.markdown(msg["content"])

# ── 8. 질문 받기 ────────────────────────────────────────────────
# 화면 아래 입력창이에요. 사용자가 글을 보내면 그 글이, 아니면 None이 들어와요.
# submit_mode="disable": 답변을 받는 동안 입력창을 잠가서 중복 전송을 막아요.
question = st.chat_input("파이썬에 대해 물어보세요", submit_mode="disable")

# 아직 대화가 없을 때만 예시 질문 버튼을 보여 줘요.
if not st.session_state.messages and not question:
    picked = st.pills("예시 질문", SUGGESTIONS, label_visibility="collapsed", key="suggestion")
    if picked:            # 버튼을 눌렀다면
        question = picked # 그 예시를 질문으로 사용해요.

# ── 9. 질문이 있으면 Claude에게 보내고 답 받기 ─────────────────
if question:
    # 이번 질문 "전까지"의 대화를 LangChain이 원하는 (역할, 내용) 모양으로 바꿔요.
    # 화면용 이름 "user"는 LangChain에서 "human"으로, 나머지(assistant)는 "ai"로 바꿔 줘요.
    history = [("human" if m["role"] == "user" else "ai", m["content"])
               for m in st.session_state.messages]

    # 사용자의 질문을 기록에 저장하고 말풍선으로 보여 줘요.
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            # chain.stream(): 답변을 한 번에 다 받지 않고 조각조각 받아요.
            # st.write_stream(): 받은 조각을 화면에 바로 이어 붙이고, 끝나면 전체 답을 돌려줘요.
            answer = st.write_stream(build_chain().stream({"question": question, "history": history}))
        except Exception as error:
            # 키가 틀렸거나 인터넷이 끊기는 등 오류가 나면 여기로 와요.
            # 원인을 찾을 수 있게 오류 종류와 상태 코드만 서버 로그(터미널·Vercel Logs)에 남겨요.
            # 예: AuthenticationError 401 → 키가 틀림 / APIConnectionError → 인터넷 연결 문제
            # (키 값은 절대 출력하지 않아요.)
            print(f"[demo] Claude 호출 실패: {type(error).__name__} {getattr(error, 'status_code', '')}", flush=True)
            st.session_state.messages.pop()  # 답을 못 받았으니 방금 저장한 질문은 지워요.
            st.error("Claude 응답을 받지 못했어요. API 키와 인터넷 연결을 확인하세요.")
            st.stop()

    # 받은 답을 기록에 저장하고, 화면을 새로 그려 예시 버튼 등을 정리해요.
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()
