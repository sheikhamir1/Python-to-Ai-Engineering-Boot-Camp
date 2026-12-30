import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
import os
from dotenv import load_dotenv
load_dotenv()

"""
answer = llm.invoke("What is Python?")
print(type(answer))
# <class 'langchain_core.messages.ai.AIMessage'>

len(answer)                  # TypeError, or silently wrong
answer.upper()               # AttributeError
f"{answer}"                  # prints the whole ugly repr, not the text
answer.split()               # AttributeError

"""

os.environ["LANGCHAIN_PROJECT"] = "Simple Q&A Chatbot With Gemini"

st.set_page_config(page_title="Gemini Q&A Chatbot", page_icon="✨", layout="wide")

st.markdown("""
<style>
.chat-bubble {
  padding: 10px 14px;
  border-radius: 14px;
  margin: 8px 0;
  line-height: 1.5;
}
.user-bubble {
  background: linear-gradient(135deg, #d0e8ff, #a8d8ff);
  text-align: right;
}
.assistant-bubble {
  background: linear-gradient(135deg, #f1f1f1, #e4e4e4);
  text-align: left;
}
.sidebar-section {
  background: #f8f9fa;
  padding: 12px;
  border-radius: 10px;
  margin-bottom: 12px;
}
.metric-box {
  background: #ffffff;
  padding: 10px;
  border-radius: 8px;
  border-left: 4px solid #4a90d9;
}
</style>
""", unsafe_allow_html=True)

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful assistant. Please respond to the user queries."),
        ("user", "Question: {question}")
    ]
)

def generate_response(question, api_key, model, temperature, max_tokens, persona):
    persona_map = {
        "Default": "You are a helpful assistant.",
        "Professional": "You are a professional expert. Provide concise, structured answers.",
        "Friendly": "You are a friendly tutor. Explain things simply and warmly.",
        "Code Expert": "You are a senior software engineer. Provide technical, code-focused answers."
    }
    system_prompt = persona_map.get(persona, persona_map["Default"])

    dynamic_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("user", "Question: {question}")
        ]
    )

    llm = ChatGoogleGenerativeAI(model=model, GOOGLE_API_KEY=api_key, temperature=temperature, max_tokens=max_tokens)
    output_parser = StrOutputParser()
    chain = dynamic_prompt | llm | output_parser
    answer = chain.invoke({"question": question})
    return answer, system_prompt

if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0

with st.sidebar:
    st.title("⚙️ Settings")
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    api_key = os.getenv("GOOGLE_API_KEY", "")
    if api_key:
        st.success("API key loaded from .env", icon="✅")
    else:
        st.error("Missing GOOGLE_API_KEY in .env", icon="❌")
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    st.markdown(f"**Model:** `{model}`")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.subheader("🎛️ Parameters")
    temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.7, step=0.05)
    max_tokens = st.slider("Max Tokens", min_value=50, max_value=1024, value=512, step=32)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.subheader("🧠 Persona")
    persona = st.selectbox("Assistant Persona", ["Default", "Professional", "Friendly", "Code Expert"])
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.subheader("🛠️ Actions")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    with col2:
        if st.button("New Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    with st.expander("📊 Session Stats"):
        if "total_tokens" not in st.session_state:
            st.session_state.total_tokens = 0
        st.metric("Messages", len(st.session_state.messages))
        st.metric("Est. Tokens", st.session_state.total_tokens)

col1, col2 = st.columns([3, 1])
with col1:
    st.title("✨ Gemini Q&A Chatbot")
with col2:
    if api_key:
        st.success("API Ready", icon="✅")
    else:
        st.warning("Check .env", icon="⚠️")

st.caption("Chat with Gemini — powered by LangChain + Streamlit")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if user_input := st.chat_input("Ask Gemini anything..."):
    if not api_key:
        st.error("Missing GOOGLE_API_KEY in .env file.")
    else:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            placeholder = st.empty()
            placeholder.markdown("🤔 Thinking...")
            try:
                answer, system_prompt = generate_response(
                    question=user_input,
                    api_key=api_key,
                    model=model,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    persona=persona,
                )
                placeholder.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
                st.session_state.total_tokens += len(user_input.split()) + len(answer.split())
            except Exception as e:
                placeholder.error(f"Error: {e}")
