"""LangChain으로 Claude를 호출하는 가장 간단한 데모입니다.

실행 (실습 폴더에서):
    .\\.venv\\Scripts\\python.exe examples/demo/langchain_demo.py
    .\\.venv\\Scripts\\python.exe examples/demo/langchain_demo.py "파이썬 리스트와 튜플 차이는?"
"""

import sys
from os import getenv
from pathlib import Path

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

# 어느 폴더에서 실행해도 실습 폴더의 .env를 읽어요.
LAB_DIR = Path(__file__).resolve().parents[2]
load_dotenv(LAB_DIR / ".env")

if not getenv("ANTHROPIC_API_KEY"):
    raise SystemExit("실습 폴더의 .env에 ANTHROPIC_API_KEY를 넣어 주세요.")

# 1) 프롬프트: 시스템 지시와 사용자 질문 자리({question})를 정해요.
prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 친절한 파이썬 튜터입니다. 쉬운 한국어로 3문장 이내로 답하세요."),
    ("human", "{question}"),
])

# 2) 모델: 사용할 Claude 모델과 응답 길이를 정해요.
model = ChatAnthropic(model="claude-haiku-4-5", max_tokens=300, timeout=30)

# 3) 파서: 모델이 보낸 메시지에서 글자만 꺼내요.
parser = StrOutputParser()

# 세 단계를 | 로 이어 하나의 체인을 만들어요.
chain = prompt | model | parser

if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "venv는 무엇인가요?"
    print(f"질문: {question}\n")
    print("답변: ", end="", flush=True)
    # stream()을 쓰면 답변이 만들어지는 대로 조금씩 출력돼요.
    for chunk in chain.stream({"question": question}):
        print(chunk, end="", flush=True)
    print()
