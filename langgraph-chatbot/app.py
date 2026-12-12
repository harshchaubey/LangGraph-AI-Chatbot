"""
Streamlit Web Interface for the LangGraph Gemini Chatbot

This module handles only the UI (chat bubbles, input box, history display,
loading spinner, and clear chat button). All LangGraph workflow logic lives
in chatbot.py.
"""

import uuid
import streamlit as st

# ---------------------------------------------------------------------------
# 1. Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="LangGraph Gemini Chatbot",
    page_icon="💬",
    layout="centered",
)

st.title("💬 LangGraph Gemini Chatbot")
st.caption("Powered by LangGraph, Google Gemini Flash, and Streamlit")

# Import the LangGraph backend and show a friendly message if the API key
# has not been configured in the .env file yet.
try:
    from chatbot import get_bot_response
except ValueError as error:
    st.error(str(error))
    st.info(
        "Open the `.env` file in the project folder and replace `your_api_key` "
        "with your real Google Gemini API key, then refresh this page."
    )
    st.stop()


# ---------------------------------------------------------------------------
# 2. Initialize Session State
# ---------------------------------------------------------------------------
# Streamlit reruns this script after every interaction, so we store the
# displayed chat messages and the LangGraph thread_id in st.session_state.
if "messages" not in st.session_state:
    st.session_state.messages = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())


# ---------------------------------------------------------------------------
# 3. Sidebar with Clear Chat Button
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Conversation")
    if st.button("Clear Chat", use_container_width=True):
        # Clear the visible messages and start a new thread_id so
        # LangGraph's InMemorySaver begins with a fresh conversation.
        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.rerun()

    st.divider()
    st.caption(f"Current Thread ID:\n`{st.session_state.thread_id}`")


# ---------------------------------------------------------------------------
# 4. Display Chat History
# ---------------------------------------------------------------------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ---------------------------------------------------------------------------
# 5. Handle New User Messages
# ---------------------------------------------------------------------------
user_input = st.chat_input("Type your message here...")

if user_input:
    # Show the user's message immediately and save it to UI history.
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate and display the AI response with a loading indicator.
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                bot_reply = get_bot_response(
                    user_message=user_input,
                    thread_id=st.session_state.thread_id,
                )
                st.markdown(bot_reply)
                st.session_state.messages.append(
                    {"role": "assistant", "content": bot_reply}
                )
            except RuntimeError as error:
                st.error(str(error))
