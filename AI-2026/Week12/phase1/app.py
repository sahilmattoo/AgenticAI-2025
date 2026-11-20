"""Streamlit multi-session conversational AI prototype."""

import os
import uuid
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI
from pydantic import ValidationError

from prompt_loader import get_persona_prompt
from schemas import ChatRequest, ChatResponse, Persona, SessionInfo


st.set_page_config(page_title="Persona AI", page_icon="🧭", layout="centered")

# Find credentials in phase1/.env first, then the parent Week12/.env.
APP_DIR = Path(__file__).resolve().parent
load_dotenv(APP_DIR / ".env")
load_dotenv(APP_DIR.parent / ".env")

MODEL_OPTIONS = {
    "GPT-4o mini": "gpt-4o-mini",
    "GPT-4.1 mini": "gpt-4.1-mini",
    "GPT-5 mini": "gpt-5-mini",
}


def create_session(persona: Persona = Persona.TECH) -> str:
    """Create a session whose history and persona are isolated from other chats."""
    session_id = str(uuid.uuid4())
    st.session_state.session_counter += 1
    session = SessionInfo(
        session_id=session_id,
        title=f"Chat {st.session_state.session_counter}",
        persona=persona,
    )
    st.session_state.sessions[session_id] = session
    st.session_state.history_store[session_id] = ChatMessageHistory()
    return session_id


def initialize_state() -> None:
    if "sessions" not in st.session_state:
        st.session_state.sessions = {}
        st.session_state.history_store = {}
        st.session_state.session_counter = 0
        st.session_state.selected_session_id = create_session()


def get_session_history(session_id: str) -> ChatMessageHistory:
    if session_id not in st.session_state.history_store:
        st.session_state.history_store[session_id] = ChatMessageHistory()
    return st.session_state.history_store[session_id]


def normalize_content(content: Any) -> str:
    """Convert text or provider content blocks into Markdown-ready text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and isinstance(block.get("text"), str):
                parts.append(block["text"])
            elif isinstance(getattr(block, "text", None), str):
                parts.append(block.text)
        if parts:
            return "\n\n".join(parts)
    return str(content)


def build_conversation(request: ChatRequest) -> RunnableWithMessageHistory:
    """Create a persona-aware LangChain runnable for a validated request."""
    model_kwargs: dict[str, Any] = {"model": request.model_name}
    if not request.model_name.startswith("gpt-5"):
        model_kwargs["temperature"] = 0.3

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a trustworthy conversational AI. Follow the selected "
                "persona instructions below. Use prior messages only from this "
                "chat session. Return clear Markdown.\n\n{persona_prompt}",
            ),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{input}"),
        ]
    )
    chain = prompt | ChatOpenAI(**model_kwargs)
    return RunnableWithMessageHistory(
        chain,
        get_session_history,
        input_messages_key="input",
        history_messages_key="history",
    )


def generate_response(request: ChatRequest) -> ChatResponse:
    response = build_conversation(request).invoke(
        {
            "input": request.message,
            "persona_prompt": get_persona_prompt(request.persona),
        },
        config={"configurable": {"session_id": request.session_id}},
    )
    return ChatResponse(
        session_id=request.session_id,
        content=normalize_content(response.content),
        persona=request.persona,
        model_name=request.model_name,
    )


initialize_state()

st.sidebar.title("Conversation settings")
model_label = st.sidebar.selectbox("Model", options=list(MODEL_OPTIONS))

if st.sidebar.button("＋ New session", use_container_width=True):
    st.session_state.selected_session_id = create_session()
    st.rerun()

session_ids = list(st.session_state.sessions)
selected_session_id = st.sidebar.selectbox(
    "Session",
    options=session_ids,
    format_func=lambda value: st.session_state.sessions[value].title,
    key="selected_session_id",
)
current_session: SessionInfo = st.session_state.sessions[selected_session_id]

selected_persona = st.sidebar.selectbox(
    "Persona",
    options=list(Persona),
    index=list(Persona).index(current_session.persona),
    format_func=lambda value: value.value,
    help="The persona is saved independently for each session.",
    key=f"persona_{selected_session_id}",
)
if selected_persona != current_session.persona:
    st.session_state.sessions[selected_session_id] = current_session.model_copy(
        update={"persona": selected_persona}
    )
    current_session = st.session_state.sessions[selected_session_id]

if st.sidebar.button("Clear current session", use_container_width=True):
    get_session_history(selected_session_id).clear()
    st.rerun()

st.sidebar.caption("Memory is temporary and lasts for this browser session.")

st.title("🧭 Persona AI")
st.caption(
    f"{current_session.title} · {current_session.persona.value} · {model_label}"
)

if not os.getenv("OPENAI_API_KEY"):
    st.error("OPENAI_API_KEY is missing. Add it to Week12/.env or phase1/.env.")
    st.stop()

history = get_session_history(selected_session_id)
if not history.messages:
    st.info(
        f"Start a conversation with your {current_session.persona.value} assistant."
    )

for message in history.messages:
    role = "user" if message.type == "human" else "assistant"
    with st.chat_message(role):
        st.markdown(normalize_content(message.content))

if user_input := st.chat_input("Type your message…"):
    with st.chat_message("user"):
        st.markdown(user_input)

    try:
        request = ChatRequest(
            session_id=selected_session_id,
            message=user_input,
            persona=current_session.persona,
            model_name=MODEL_OPTIONS[model_label],
        )
        with st.chat_message("assistant"):
            with st.spinner("Thinking…"):
                result = generate_response(request)
            st.markdown(result.content)
    except ValidationError as error:
        st.error(f"Invalid chat request: {error}")
    except Exception as error:
        st.error(f"Unable to generate a response: {error}")

