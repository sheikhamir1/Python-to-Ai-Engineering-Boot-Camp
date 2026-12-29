# What Is **Generation Pipeline**

If the **Indexing Pipeline** (offline) was about building a perfectly organized library, the **Generation Pipeline** (online) is the master librarian who instantly finds the exact paragraph you need and reads it to you in plain English.

It is called "online" because this entire process happens in real-time—often in under two seconds—the moment a user types a prompt and hits "Send."

This is a highly **practical** topic. While the math behind embeddings is theoretical, building this pipeline is standard software engineering. You use this practical architecture anytime you are building an AI application that needs to answer questions securely using private, enterprise, or continuously updating data.

<img src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTroNQoplk8ryHU8ntWDFjDimDRF2omu_qChAe1LZqvw4Hn8JTBSjN44w&s=10" width=500>

---

## The Core Workflow (Basic Level)

When a user asks a question (e.g., _"What is our company's remote work policy?"_), the system executes a sequence of strict steps before the Large Language Model (LLM) is allowed to speak.

### 1. Query Embedding

The system takes the user's raw text question and runs it through the _exact same embedding model_ you used in the Indexing Pipeline. The question is converted into a vector (a long array of numbers).

### 2. Retrieval (The Search)

This query vector is sent to the Vector Database. The database mathematically compares the query vector against all the document chunk vectors stored during the offline phase. Using algorithms like Cosine Similarity, it measures the "distance" between the concepts.

- **The Result:** The database returns the top-K (usually 3 to 5) text chunks that are most semantically related to the user's question.

### 3. Context Augmentation (Prompt Construction)

This is where the "Augmented" in RAG happens. The system intercepts the user's original question and injects the retrieved text chunks into a hidden "Super Prompt".
It looks like this:

> _"You are a helpful HR assistant. Answer the user's question using ONLY the context provided below. If the answer is not in the context, say 'I don't know.'_
> _[Context: Chunk 1 text... Chunk 2 text... Chunk 3 text...]_
> _[User Question: What is our company's remote work policy?]"_

### 4. Generation

This massive, combined prompt is finally sent to the LLM (like GPT-4, Claude, or Llama). Because the LLM is now looking at hard facts, it generates a highly accurate, grounded answer instead of guessing from its static training memory.

---

## Advanced Online Pipeline Techniques

A basic pipeline works for simple proofs-of-concept, but in the real world, users ask messy, vague, or complex questions. Advanced RAG pipelines introduce middle-layers to catch errors and improve accuracy.

### 1. Query Transformation (Pre-Retrieval)

Users rarely ask perfect questions. If a user asks, _"What about last year?"_, a basic vector search will fail because "last year" lacks context.

- **Query Rewriting:** An LLM rewrites the query into a standalone search intent: _"What was the company's remote work policy in 2025?"_.
- **Query Decomposition:** If a user asks a multi-part question (_"Compare the remote policy to the vacation policy"_), the system splits it into two separate retrieval searches and combines the results.

### 2. Reranking (Post-Retrieval)

Vector databases are fast, but sometimes they return chunks that are conceptually similar but factually useless.

- **The Fix:** You retrieve a larger net of results (e.g., 20 chunks), and then pass them through a specialized AI model called a **Cross-Encoder Reranker**. The reranker reads the actual text and scores how perfectly it answers the prompt, re-sorting the list and dropping the garbage before sending the top 3 to the LLM. Research shows reranking can improve answer correctness by over 15% in complex domains like finance.

### 3. Corrective / Self-Reflective RAG (CRAG)

Instead of a straight line, advanced pipelines use logic loops. Before showing the user the final answer, the system asks the LLM to grade its own work: _"Does this answer completely satisfy the prompt based on the evidence?"_ If the LLM says no, the system automatically rewrites the query and triggers a second retrieval pass to find better data.

---

## Summary: The Problem it Solves & Connected Topics

**The Problem Solved:** The Generation Pipeline entirely eliminates the "Knowledge Cutoff" limitation of LLMs and drastically reduces AI hallucinations. It separates the "knowledge" (your database) from the "reasoning engine" (the LLM).

**Directly Connected Topics:**
If you are studying this phase, you will inevitably interact with:

- **Prompt Engineering:** Designing the rigid templates that force the LLM to obey the retrieved context.
- **Cross-Encoders:** The machine learning models used for Reranking.
- **Metadata Filtering:** Using standard SQL-like filters alongside vector search (e.g., _"Search vectors, but ONLY where `department == 'HR'`"_).
