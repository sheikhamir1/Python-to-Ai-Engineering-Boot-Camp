"""
05_grounding.py -- Grounding: Tying Actions to Real-World Data/Tools
=====================================================================

What you will learn:
  - What grounding means in agent systems
  - Why ungrounded LLMs hallucinate
  - How RAG (Retrieval-Augmented Generation) grounds responses
  - How LangChain retrievers and LangGraph context injection work
  - A working demo: LLM answers ONLY from retrieved documents

Key distinction:
  - Ungrounded LLM = relies on training data (outdated, hallucinated)
  - Grounded LLM = relies on retrieved documents (current, verifiable)
"""

from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, List, Optional

import ollama

# ---------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------
# Ollama models are stored in: D:\Coding\Ollama Models
# (configured via Ollama Desktop settings)
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
client = ollama.Client(host=OLLAMA_HOST)

# ---------------------------------------------------------------
# EXPLANATION: GROUNDING
# ---------------------------------------------------------------
# EXPLANATION = """
# ============================================================
#        GROUNDING: TYING ACTIONS TO REAL-WORLD DATA
# ============================================================

#   WHAT IS GROUNDING?
#     Grounding means tying an LLM's responses to verifiable,
#     real-world data instead of relying only on training data.

#   WHY GROUNDING MATTERS:
#     LLMs have knowledge cutoffs and can hallucinate:
#       - Training data is frozen at a point in time
#       - LLMs can make up plausible-sounding but false info
#       - LLMs don't know YOUR company's specific policies

#     Grounding solves this by:
#       - Retrieving real documents before answering
#       - Injecting those documents into the LLM prompt
#       - Forcing the LLM to answer ONLY from those documents

#   IN LANGCHAIN/LANGGRAPH:
#     - LangChain: VectorStore + Retriever + RetrievalQAChain
#     - LangGraph: Context injection into state/prompt
#     - LangSmith: Traces show which documents were retrieved

#   ANALOGY:
#     Ungrounded = student answering from memory (may guess)
#     Grounded   = student answering from textbook (verified)

# ============================================================
# """
# print(EXPLANATION)


# ---------------------------------------------------------------
# DOCUMENT STORE -- simulates a vector DB + retriever
# ---------------------------------------------------------------
class SimpleDocumentStore:
    """
    Mirrors LangChain's VectorStore + Retriever.
    In production: embeddings + Chroma/Pinecone/PGVector.
    Here: simple keyword matching for demo purposes.
    """

    def __init__(self):
        self.documents: List[Dict[str, str]] = []

    def add_document(self, content: str, source: str, metadata: Optional[Dict[str, str]] = None) -> None:
        self.documents.append({"content": content, "source": source, "metadata": metadata or {}})

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, str]]:
        """Keyword-based retrieval. LangChain would use cosine similarity on embeddings."""
        stop_words = {"a", "an", "the", "is", "are", "was", "were", "on", "in", "at", "to", "for",
                      "of", "and", "or", "but", "with", "by", "from", "up", "about", "into",
                      "how", "do", "can", "what", "which", "who", "when", "where", "why"}
        query_words = set(re.findall(r"\w+", query.lower())) - stop_words
        scored = []
        for doc in self.documents:
            content_words = set(re.findall(r"\w+", doc["content"].lower())) - stop_words
            overlap = len(query_words & content_words)
            if overlap >= 2:
                scored.append((overlap, doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored[:top_k]]


def build_grounded_prompt(question: str, retrieved_docs: List[Dict[str, str]]) -> str:
    """
    Build a prompt that forces the LLM to answer from retrieved documents.
    This is exactly what LangChain's create_retrieval_chain does.
    """
    context_blocks = []
    for i, doc in enumerate(retrieved_docs):
        context_blocks.append(f"[{doc['source']}]: {doc['content']}")
    context_str = "\n\n".join(context_blocks)

    return f"""Answer the question based ONLY on the context documents below.
If the answer is not in the documents, say "I don't have that information."
Always cite the source using [Source] notation.

CONTEXT:
{context_str}

QUESTION: {question}

ANSWER:"""


# ---------------------------------------------------------------
# DEMO DATA -- company knowledge base
# ---------------------------------------------------------------
def create_knowledge_base() -> SimpleDocumentStore:
    """
    Create a simulated company knowledge base.
    In production: LangChain loaders + splitters + embeddings + vector DB.
    """
    store = SimpleDocumentStore()

    # HR policies
    store.add_document(
        "Remote work policy: Employees may work remotely up to 3 days per week with manager approval. Core hours are 10am-3pm in the employee's local timezone.",
        source="HR Wiki (2026-03-15)",
        metadata={"category": "HR", "type": "policy"},
    )
    store.add_document(
        "PTO policy: Full-time employees receive 20 days of paid time off per year. Unused days roll over up to 5 days. Request PTO at least 2 weeks in advance.",
        source="HR Wiki (2026-01-10)",
        metadata={"category": "HR", "type": "policy"},
    )
    store.add_document(
        "Expense policy: All expenses over $50 require a receipt and manager approval. Submit expense reports within 30 days. Reimbursement takes 5-7 business days.",
        source="Finance Wiki (2026-02-20)",
        metadata={"category": "Finance", "type": "policy"},
    )

    # Technical docs
    store.add_document(
        "API rate limits: Public API allows 100 requests per minute per API key. Enterprise tier allows 1000 requests per minute. Exceeding limits returns HTTP 429.",
        source="API Docs (2026-06-01)",
        metadata={"category": "Tech", "type": "documentation"},
    )
    store.add_document(
        "Supported Python versions: The SDK supports Python 3.9, 3.10, 3.11, and 3.12. Python 3.8 reached end-of-life on 2024-10-07 and is no longer supported.",
        source="SDK Docs (2026-04-15)",
        metadata={"category": "Tech", "type": "documentation"},
    )

    return store


# ---------------------------------------------------------------
# DEMO
# ---------------------------------------------------------------
def llm_call(prompt: str, system: str = "You are a helpful assistant.", temperature: float = 0.3, model: str = OLLAMA_MODEL) -> str:
    """Raw Ollama call."""
    response = client.chat(
        model=model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
        options={"temperature": temperature},
    )
    return response["message"]["content"].strip()


def check_ollama() -> tuple:
    """
    Check if Ollama is running and return available models.
    Returns: (is_running, model_to_use, available_model_names)
    """
    try:
        response = client.list()
        model_names = [m.model for m in response.models]
        if not model_names:
            return False, "", []
        if OLLAMA_MODEL in model_names:
            return True, OLLAMA_MODEL, model_names
        return True, model_names[0], model_names
    except Exception as exc:
        print(f"Cannot connect to Ollama at {OLLAMA_HOST}: {exc}")
        print("Make sure Ollama Desktop is running.")
        return False, "", []


def main() -> None:
    print("\n" + "=" * 70)
    print("  05_grounding.py -- Tying Actions to Real-World Data")
    print("=" * 70)


    is_running, detected_model, available_models = check_ollama()
    if not is_running:
        print(f"\n[Ollama not available -- some demos will show static examples]")
        print(f"  Make sure Ollama Desktop is running and models are in: D:\\Coding\\Ollama Models")
    else:
        print(f"[Ollama connected] Using model: {detected_model}")

    knowledge_base = create_knowledge_base()

    # --- DEMO 1: Ungrounded vs Grounded ---
    print("\n" + "-" * 70)
    print("DEMO 1: Ungrounded vs Grounded LLM")
    print("-" * 70)

    question = "What is the remote work policy?"

    print(f"\nQuestion: {question}")

    # Ungrounded: LLM answers from training data only
    print("\n--- UNGROUNDED (LLM alone) ---")
    if is_running:
        ungrounded_response = llm_call(question, system="You are an HR assistant.", model=detected_model)
        print(f"Response: {ungrounded_response}")
        print("\nPROBLEM: The LLM may give generic info about 'tech companies'")
        print("         instead of YOUR company's actual policy.")
    else:
        print("[Ollama not available -- showing concept only]")
        print("Without grounding, the LLM might say:")
        print("  'Most tech companies allow 2-3 days of remote work per week...'")
        print("This is WRONG because it's not your company's actual policy!")

    # Grounded: Retrieve documents and inject into prompt
    print("\n--- GROUNDED (with document retrieval) ---")
    retrieved_docs = knowledge_base.search(question, top_k=3)
    grounded_prompt = build_grounded_prompt(question, retrieved_docs)

    print("\nRetrieved documents:")
    for doc in retrieved_docs:
        print(f"  [{doc['source']}]: {doc['content'][:80]}...")

    print(f"\nGrounded prompt sent to LLM:")
    print("-" * 50)
    print(grounded_prompt)
    print("-" * 50)

    if is_running:
        grounded_response = llm_call(grounded_prompt, system="You are an HR assistant. Answer ONLY from the provided context.", model=detected_model)
        print(f"\nGrounded response: {grounded_response}")
        print("\nSUCCESS: The LLM now answers from actual company policy documents!")

    # --- DEMO 2: Multiple questions with grounding ---
    print("\n" + "-" * 70)
    print("DEMO 2: Multiple grounded questions")
    print("-" * 70)

    questions = [
        "How many days of PTO do employees get?",
        "What is the API rate limit?",
        "Which Python versions are supported?",
    ]

    for q in questions:
        print(f"\nQ: {q}")
        docs = knowledge_base.search(q, top_k=1)
        if docs:
            prompt = build_grounded_prompt(q, docs)
            if is_running:
                answer = llm_call(prompt, system="Answer ONLY from the provided context.", model=detected_model)
                print(f"A: {answer[:150]}{'...' if len(answer) > 150 else ''}")
            else:
                print(f"A: [Ollama unavailable] Would answer from: {docs[0]['source']}")
        else:
            print("A: I don't have that information.")

    # --- DEMO 3: Show what happens without grounding ---
    print("\n" + "-" * 70)
    print("DEMO 3: The hallucination problem (without grounding)")
    print("-" * 70)

    tricky_question = "What is the company policy on pet insurance?"
    print(f"\nQ: {tricky_question}")

    docs = knowledge_base.search(tricky_question, top_k=2)
    if not docs:
        print("No relevant documents found.")
        prompt = build_grounded_prompt(tricky_question, [])
        print("\nGrounded prompt (no docs):")
        print(prompt)
        if is_running:
            answer = llm_call(prompt, system="Answer ONLY from the provided context.", model=detected_model)
            print(f"\nGrounded LLM response: {answer}")
            print("\nGOOD: The grounded LLM says 'I don't have that information'")
            print("      instead of making up a policy!")

    print("\n" + "=" * 70)
    print("Key Takeaway:")
    print("  - Ungrounded LLM = may hallucinate or give outdated info")
    print("  - Grounded LLM = answers from real, current documents")
    print("  - LangChain: VectorStore + Retriever + RetrievalQAChain")
    print("  - This is the foundation of RAG (Retrieval-Augmented Generation)")
    print("=" * 70)


if __name__ == "__main__":
    main()
