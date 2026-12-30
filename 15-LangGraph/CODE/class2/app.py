import streamlit as st
import os
import time
import httpx
from langchain_ollama import ChatOllama
from langchain_core.embeddings import Embeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.chains import create_retrieval_chain
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import  PyPDFLoader


class DirectOllamaEmbeddings(Embeddings):
    def __init__(self, model: str = "nomic-embed-text", base_url: str = "http://localhost:11434", batch_size: int = 20):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.batch_size = batch_size
        self._client = httpx.Client(timeout=httpx.Timeout(120.0, connect=10.0))

    def _embed(self, texts: list[str]) -> list[list[float]]:
        all_embeddings: list[list[float]] = []
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i : i + self.batch_size]
            response = self._client.post(
                f"{self.base_url}/api/embed",
                json={"model": self.model, "input": batch},
            )
            response.raise_for_status()
            data = response.json()
            all_embeddings.extend([list(map(float, e)) for e in data.get("embeddings", [])])
        return all_embeddings

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embed(texts)

    def embed_query(self, text: str) -> list[float]:
        return self._embed([text])[0]

    def close(self) -> None:
        self._client.close()



st.set_page_config(page_title="Local RAG Document Q&A", layout="wide")

# Sidebar configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    ollama_host = st.text_input("Ollama Host", value="http://localhost:11434", help="Ollama server address")
    os.environ["OLLAMA_HOST"] = ollama_host
    
    llm_model = st.selectbox(
        "LLM Model",
        options=["llama3.2:1b", "llama3.1:8b"],
        index=0,
        help="Model used for generating answers"
    )
    
    embedding_model = st.selectbox(
        "Embedding Model",
        options=["nomic-embed-text", "llama3:embed", "mxbai-embed-large"],
        index=0,
        help="Model used for embedding documents"
    )
    
    pdf_folder = st.text_input(
        "PDF Folder Path",
        value="Docs",
        help="Path to folder containing PDF files. You can use D drive path here like D:\\research_papers"
    )
    
    if st.button("🔄 Refresh File List"):
        st.rerun()
    
    pdf_files = []
    if os.path.isdir(pdf_folder):
        pdf_files = sorted([f for f in os.listdir(pdf_folder) if f.lower().endswith(".pdf")])
    
    if pdf_files:
        st.caption(f"Found {len(pdf_files)} PDF(s) in folder:")
        selected_pdfs = st.multiselect(
            "Select PDFs to embed",
            options=pdf_files,
            default=pdf_files,
            help="Choose which PDF files to use for Q&A"
        )
    else:
        st.warning(f"No PDFs found in `{pdf_folder}`. Add PDF files and click Refresh.")
        selected_pdfs = []
    
    chunk_size = st.slider("Chunk Size", min_value=500, max_value=2000, value=1000, step=100)
    chunk_overlap = st.slider("Chunk Overlap", min_value=100, max_value=500, value=200, step=50)
    top_k = st.slider("Top-K Retrieved Documents", min_value=2, max_value=20, value=3)
    
    if st.button("Test Ollama Connection"):
        try:
            import requests
            response = requests.get(f"{ollama_host}/api/tags", timeout=5)
            if response.status_code == 200:
                st.success("✅ Ollama is running")
                models = response.json().get("models", [])
                model_names = [m.get("name", "") for m in models]
                if model_names:
                    st.caption("Available models: " + ", ".join(model_names))
            else:
                st.error("❌ Ollama returned non-200 status")
        except Exception as e:
            st.error(f"❌ Cannot connect to Ollama: {e}")
    
    if st.button("Clear Embeddings Cache"):
        if "vectors" in st.session_state:
            del st.session_state["vectors"]
        if "docs" in st.session_state:
            del st.session_state["docs"]
        if "final_documents" in st.session_state:
            del st.session_state["final_documents"]
        st.success("Embeddings cache cleared. Re-embed to rebuild.")

# Main area
st.title("📚 RAG Document Q&A With Ollama")
st.caption(f"LLM: `{llm_model}` | Embeddings: `{embedding_model}` | PDFs: `{pdf_folder}`")

# Initialize models
llm = ChatOllama(model=llm_model, base_url=ollama_host)
embeddings = DirectOllamaEmbeddings(model=embedding_model, base_url=ollama_host)

prompt = ChatPromptTemplate.from_template(
    """
    Answer the questions based on the provided context only.
    Please provide the most accurate respone based on the question
    <context>
    {context}
    <context>
    Question:{input}

    """

)

def create_vector_embedding():
    if "vectors" not in st.session_state:
        if not selected_pdfs:
            st.warning("Please select at least one PDF from the sidebar.")
            return
        
        with st.spinner("Loading selected PDFs..."):
            docs = []
            for pdf_file in selected_pdfs:
                pdf_path = os.path.join(pdf_folder, pdf_file)
                loader = PyPDFLoader(pdf_path)
                docs.extend(loader.load())
            st.session_state.docs = docs
        
        if not st.session_state.docs:
            st.warning(f"No content loaded from selected PDFs.")
            return
        
        st.info(f"Loaded {len(st.session_state.docs)} pages from {len(selected_pdfs)} PDF(s). Splitting into chunks...")
        
        with st.spinner("Splitting documents..."):
            st.session_state.text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            )
            st.session_state.final_documents = st.session_state.text_splitter.split_documents(
                st.session_state.docs
            )
        
        with st.spinner("Creating embeddings with Ollama..."):
            st.session_state.vectors = FAISS.from_documents(
                st.session_state.final_documents,
                embeddings
            )
        
        st.success(
            f"✅ Vector Database ready! {len(st.session_state.final_documents)} chunks indexed."
        )

user_prompt = st.text_input("Enter your query...", placeholder="Ask a question about your documents...")

col1, col2 = st.columns([1, 1])
with col1:
    if st.button("📄 Document Embedding", type="primary"):
        create_vector_embedding()
with col2:
    if st.button("🗑️ Clear"):
        st.session_state.clear()
        st.rerun()

import time

if user_prompt:
    if "vectors" not in st.session_state:
        st.warning("Please click **Document Embedding** first to build the vector database.")
    else:
        document_chain = create_stuff_documents_chain(llm, prompt)
        retriever = st.session_state.vectors.as_retriever(search_kwargs={"k": top_k})
        retrieval_chain = create_retrieval_chain(retriever, document_chain)

        start = time.process_time()
        response = retrieval_chain.invoke({'input': user_prompt})
        elapsed = time.process_time() - start
        
        st.write(f"⏱️ **Response time:** {elapsed:.2f} seconds")
        st.divider()
        st.subheader("🤖 Answer")
        st.write(response['answer'])

        with st.expander("📑 Document Similarity Search"):
            for i, doc in enumerate(response['context']):
                source = doc.metadata.get('source', 'Unknown')
                page = doc.metadata.get('page', 'Unknown')
                st.markdown(f"**Chunk {i+1}** — Source: `{source}`, Page: {page}")
                st.write(doc.page_content)
                st.write('------------------------')





