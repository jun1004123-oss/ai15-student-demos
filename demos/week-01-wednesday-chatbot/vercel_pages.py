"""Vercel에 배포하는 실습 페이지를 연결해요."""

import streamlit as st

from examples.sdk_chat import ChatError, read_api_key


# st.navigation: 여러 페이지를 하나의 앱으로 묶고 왼쪽 메뉴를 만들어요.
# st.Page(파일, title=메뉴 이름, url_path=주소 뒤에 붙는 이름)
page = st.navigation([
    st.Page("app.py", title="가상환경 챗봇", default=True),
    st.Page("app2.py", title="오늘 뭐 먹지?", url_path="food"),
    # 새로 만든 LangChain 데모 챗봇 → 배포 주소/demo 로 열려요.
    st.Page("examples/demo/streamlit_demo.py", title="LangChain 데모", url_path="demo"),
])

try:
    read_api_key()
except ChatError:
    st.info(
        "이 배포에는 Claude API 키가 설정되어 있지 않아요. "
        "직접 실행할 때는 실습 폴더의 `.env`에 `ANTHROPIC_API_KEY`를 넣어 주세요."
    )

page.run()
