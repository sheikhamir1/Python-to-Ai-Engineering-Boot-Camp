import streamlit as st
import os
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import OllamaLLM
from dotenv import load_dotenv
load_dotenv()

os.environ["LANGCHAIN_PROJECT"] = "Simple Q&A Chatbot With Ollama"

st.set_page_config(page_title="Ollama Q&A Chatbot", page_icon="🦙", layout="wide")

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
</style>
""", unsafe_allow_html=True)

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful assistant. Please respond to the user queries."),
        ("user", "Question: {question}")
    ]
)

@st.cache_resource
def get_ollama_llm(model_name):
    return OllamaLLM(model=model_name)

def generate_response(question, model, temperature, max_tokens, persona):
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

    llm = get_ollama_llm(model)
    output_parser = StrOutputParser()
    chain = dynamic_prompt | llm | output_parser
    answer = chain.invoke({"question": question})
    return answer, system_prompt

if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0

with st.sidebar:
    st.title("🛠️ Settings")
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    model = st.selectbox("🦙 Ollama Model", ["llama3.2:1b", "mistral", "codellama", "phi3", "gemma2"])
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
    st.subheader("⚡ Actions")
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
        st.metric("Messages", len(st.session_state.messages))
        st.metric("Est. Tokens", st.session_state.total_tokens)

col1, col2 = st.columns([3, 1])
with col1:
    st.title("🦙 Ollama Q&A Chatbot")
with col2:
    st.info("Local Mode", icon="🏠")

st.caption(f"Running locally via Ollama — model: `{model}`")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if user_input := st.chat_input("Ask anything..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        placeholder.markdown("🤔 Thinking...")
        try:
            answer, system_prompt = generate_response(
                question=user_input,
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
