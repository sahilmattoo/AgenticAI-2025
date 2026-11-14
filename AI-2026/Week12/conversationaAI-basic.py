import os
import uuid
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI

# Streamlit page configuration must be the first Streamlit command.
st.set_page_config(page_title="Conversational AI", page_icon="💬")

# Load environment variables before creating the OpenAI client.
load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    st.error("OPENAI_API_KEY was not found. Add it to your .env file.")
    st.stop()


def create_session() -> str:
    """Create an empty chat session and return its unique ID."""
    session_id = str(uuid.uuid4())
    st.session_state.session_counter += 1
    st.session_state.sessions[session_id] = (
        f"Chat {st.session_state.session_counter}"
    )
    st.session_state.history_store[session_id] = ChatMessageHistory()
    return session_id


def get_session_history(session_id: str) -> ChatMessageHistory:
    """Return the LangChain history for one chat session."""
    if session_id not in st.session_state.history_store:
        st.session_state.history_store[session_id] = ChatMessageHistory()
    return st.session_state.history_store[session_id]


def content_to_markdown(content: Any) -> str:
    """Normalize model content into text that Streamlit can render safely."""
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []
        for block in content:
            if isinstance(block, str):
                text_parts.append(block)
            elif isinstance(block, dict) and isinstance(block.get("text"), str):
                text_parts.append(block["text"])
            elif hasattr(block, "text") and isinstance(block.text, str):
                text_parts.append(block.text)

        if text_parts:
            return "\n\n".join(text_parts)

    return str(content)


# Streamlit reruns this file after every interaction. Persist all sessions and
# their histories in session_state so switching chats does not lose messages.
if "sessions" not in st.session_state:
    st.session_state.sessions = {}
    st.session_state.history_store = {}
    st.session_state.session_counter = 0
    first_session_id = create_session()
    st.session_state.selected_session_name = st.session_state.sessions[
        first_session_id
    ]


# Model selection. GPT-5 uses its supported defaults; in particular, no custom
# temperature is sent because GPT-5 reasoning configurations may reject it.
st.sidebar.title("Chat sessions")
model_label = st.sidebar.selectbox(
    "Model",
    options=["GPT-4o mini", "GPT-5 mini"],
    help="Changing the model keeps the current session history.",
)

if model_label == "GPT-5 mini":
    llm = ChatOpenAI(model="gpt-5-mini")
else:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a helpful conversational AI assistant. Return your final "
            "answer as clear Markdown text.",
        ),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{input}"),
    ]
)

conversation = RunnableWithMessageHistory(
    prompt | llm,
    get_session_history,
    input_messages_key="input",
    history_messages_key="history",
)

# Session controls
st.sidebar.divider()

if st.sidebar.button("＋ New session", use_container_width=True):
    new_session_id = create_session()
    st.session_state.selected_session_name = st.session_state.sessions[
        new_session_id
    ]

session_name = st.sidebar.selectbox(
    "Select a session",
    options=list(st.session_state.sessions.values()),
    key="selected_session_name",
)
selected_session_id = next(
    session_id
    for session_id, name in st.session_state.sessions.items()
    if name == session_name
)

if st.sidebar.button("Clear current session", use_container_width=True):
    st.session_state.history_store[selected_session_id].clear()
    st.rerun()

# Current session chat
st.title("🤖 Conversational AI with Memory")
st.caption(f"Current session: {session_name} · Model: {model_label}")

history = get_session_history(selected_session_id)
for message in history.messages:
    role = "user" if message.type == "human" else "assistant"
    with st.chat_message(role):
        st.markdown(content_to_markdown(message.content))

if user_input := st.chat_input("Type your message..."):
    with st.chat_message("user"):
        st.markdown(user_input)

    try:
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = conversation.invoke(
                    {"input": user_input},
                    config={
                        "configurable": {"session_id": selected_session_id}
                    },
                )
            st.markdown(content_to_markdown(response.content))
    except Exception as error:
        st.error(f"Unable to generate a response: {error}")
