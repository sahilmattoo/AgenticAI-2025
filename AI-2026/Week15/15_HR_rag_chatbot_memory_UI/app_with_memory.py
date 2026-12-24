import os
import streamlit as st
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.prompts import ChatPromptTemplate

# -----------------------------------------
# ENV
# -----------------------------------------
load_dotenv()

st.set_page_config(
    page_title="HR Support Chatbot",
    page_icon="💼",
    layout="centered"
)

# -----------------------------------------
# CONSTANTS
# -----------------------------------------
VECTOR_DB_PATH = "hr_faiss_index"
EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4o-mini"

# -----------------------------------------
# LOAD VECTOR STORE
# -----------------------------------------
@st.cache_resource
def load_vectorstore():
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    return FAISS.load_local(
        VECTOR_DB_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )

vectorstore = load_vectorstore()
retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

# -----------------------------------------
# LOAD LLM
# -----------------------------------------
@st.cache_resource
def load_llm():
    return ChatOpenAI(model=CHAT_MODEL, temperature=0)

llm = load_llm()

# -----------------------------------------
# PROMPTS (MEMORY-AWARE)
# -----------------------------------------
rewrite_prompt = ChatPromptTemplate.from_messages([
    ("system", """
Rewrite the latest employee question as a standalone query for searching HR policies.
Use the conversation to resolve omitted topics and references. For example, after
a discussion about new-hire onboarding, "How many days?" becomes "How many days
does new-hire onboarding last?"
Keep questions that are already clear unchanged, including questions on a new topic.
If the conversation does not resolve the reference, keep the original question.
Return only the search query.
"""),
    ("human", "Conversation history:\n{chat_history}\n\nLatest question:\n{question}"),
])

prompt = ChatPromptTemplate.from_template("""
You are an HR Support Assistant.

Use:
1. HR policy context to answer factually
2. Conversation history to understand follow-up questions

Rules:
- Base all policy claims on the HR policy context.
- Ask a brief clarifying question if the intended topic is unclear.
- If the HR policy context does not answer a clear question, say: "I’m not sure based on current HR policies."

Conversation History:
{chat_history}

HR Policy Context:
{context}

Employee Question:
{question}
""")

# -----------------------------------------
# SESSION STATE
# -----------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------------------
# UI
# -----------------------------------------
st.title("💼 HR Support Chatbot (Memory Enabled)")
st.markdown(
    "Ask HR-related questions. Follow-up questions are supported."
)

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -----------------------------------------
# CHAT INPUT
# -----------------------------------------
user_question = st.chat_input("Ask an HR-related question...")

if user_question:
    # Capture the last six prior messages before adding the current question.
    history = st.session_state.messages[-6:]
    chat_history = "\n".join(
        f"{m['role'].upper()}: {m['content']}" for m in history
    )

    # Add user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.markdown(user_question)

    with st.spinner("Thinking..."):
        search_query = user_question
        if history:
            rewritten_question = llm.invoke(
                rewrite_prompt.format_messages(
                    chat_history=chat_history,
                    question=user_question
                )
            ).content
            if isinstance(rewritten_question, str):
                search_query = rewritten_question.strip() or user_question

        docs = retriever.invoke(search_query)
        context = "\n\n".join(doc.page_content for doc in docs)

        response = llm.invoke(
            prompt.format_messages(
                chat_history=chat_history,
                context=context,
                question=user_question
            )
        )

    with st.chat_message("assistant"):
        st.markdown(response.content)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response.content
    })
       