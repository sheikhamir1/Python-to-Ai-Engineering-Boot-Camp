# What Is Data Processing & Ingestion

Welcome to Phase 2. If Phase 1 was understanding the blueprint of the factory, Phase 2 is getting onto the factory floor.

**The quality of your RAG system is dictated entirely by how you handle the raw data.** You can use the most expensive LLM in the world (like GPT-4), but if you feed it poorly chopped, unformatted, contextless text, it will give you terrible answers. Garbage in, garbage out.

<img src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRxnAOF9VyiJEFdMlEqgiQ8m5VCL0akrGP7-zQwsnkOBBFqPfWZ2Sn0z4w&s=10" width=500>

---

## 1. Document Loaders (Parsing)

### What it is & Why it exists

Imagine you are handed a 100-page PDF, a chaotic HTML webpage, and a messy Word document, and told to extract just the facts. As a human, you can ignore the page numbers, the footers, the ad banners, and the weird formatting. Computers cannot.

**Document Loaders** are software libraries (like Unstructured, PyPDF, or BeautifulSoup) that strip away the file formatting and extract just the clean, raw text.

### The Problem it Solves

If this didn't exist, the AI would read garbage. An LLM reading a raw PDF file would see formatting code (like `<< /Length 124 /Filter /FlateDecode >>`) instead of the actual sentences. Loaders translate human file formats into machine-readable text strings.

### Practical Application & Trade-offs

- **When to use:** Step 1 of every single RAG pipeline.
- **Limitations:** PDFs are notoriously difficult. Standard loaders often destroy data tables, turning rows and columns into a jumbled wall of text.
- **Advanced usage:** Modern RAG systems use "Layout-aware" parsers (often powered by smaller AI models or OCR) that can recognize a table as a table, or a header as a header, preserving that structure for the next step.

---

## 2. Chunking Strategies

This is the most critical engineering decision in Phase 2. Once you have a massive string of raw text, you must cut it into pieces (chunks).

### Why Chunking Exists

1. **Token Limits:** LLMs can only read a certain amount of text at once. You can't fit a whole book into a prompt.
2. **Embedding Dilution:** If you create a vector embedding of an entire 50-page chapter, the mathematical "meaning" becomes a muddy, average blur. If you search for a specific fact about "vacation days," it will get lost in the math of the other 49 pages.

We must chop the text. But _how_ you chop it changes everything.

<img src="./image.png" width=500>

### A. Fixed-Size Chunking (The Basic Approach)

- **What it is:** You tell the system: _"Chop the text every 1,000 characters. To prevent cutting a sentence in half, overlap the chunks by 200 characters."_
- **Pros:** Incredibly fast, cheap, and easy to code.
- **Cons / Trade-offs:** It is blind. It will frequently slice a critical paragraph right in the middle, separating a subject from its verb, destroying the meaning.
- **When to use:** Quick prototypes, or when your data has absolutely no logical structure (like raw server logs).

### B. Recursive Character Chunking (The Industry Standard)

- **What it is:** Instead of a hard character limit, it tries to split gracefully using punctuation. It tries to split by double newlines `\n\n` (paragraphs). If a paragraph is still too big, it splits by single newlines `\n`. If still too big, it splits by spaces (words).
- **How it solves the problem:** It respects human formatting. It tries very hard to keep whole paragraphs together before resorting to slicing sentences in half.
- **When to use:** This is the default starting point for 90% of RAG applications (it is the default in frameworks like LangChain).

### C. Semantic Chunking (The Advanced Approach)

- **What it is:** A theoretical and highly advanced practical concept. Instead of looking at characters, it looks at _meaning_.
- **How it works:** It embeds sentence 1. Then it embeds sentence 2. It compares their vector math (Cosine Similarity). If they are talking about the same thing, they stay in the same chunk. If the topic shifts wildly, it makes a cut.
- **Trade-offs:** It is computationally heavy and expensive because you have to run an embedding model just to figure out where to cut the text, _before_ you run the final embedding for storage.
- **When to use:** When you need maximum accuracy in highly complex documents (like legal contracts or research papers) where a single concept might span a weird number of sentences.

### D. Document-Aware Chunking (The Structural Approach)

- **What it is:** You chunk based on the specific format of the document.
- **Markdown Splitting:** It chunks text strictly under `## Header 1`, `### Header 2`.
- **Code AST (Abstract Syntax Tree):** If you are feeding Python code to an AI, chunking by character will break the code. AST chunking ensures a whole `def function():` stays perfectly intact in one chunk.

- **When to use:** When your data is highly structured (Code, JSON, Markdown).

## <img src='https://encrypted-tbn2.gstatic.com/licensed-image?q=tbn:ANd9GcT0ee948adiA1Z05biSc45lyMO__6Ir_p-nAcisyQrNUBDZn07ZxQ5P-OipC2_v58cWWTf-FEKSAOHcB7Q' width=500>

## 3. Metadata Extraction

### What it is & Why it exists

When you chop a beautiful, well-labeled 100-page document into 500 disconnected chunks, you create a new problem: **Loss of Context**.

If Chunk #42 says, _"The CEO was fired on Tuesday,"_ and the AI retrieves that chunk, it doesn't know _which_ CEO, _which_ company, or _which_ Tuesday.

**Metadata Extraction** solves this by attaching a dictionary of facts (tags) to every single chunk.

### How it solves the problem

Before storing the chunk in your Vector Database (which you learned about in Phase 1), you append data. The final stored object looks like this:

```json
{
  "text": "The CEO was fired on Tuesday.",
  "embedding": [0.034, -0.112, ...],
  "metadata": {
    "source_file": "TechCorp_Q3_Report.pdf",
    "date_created": "2026-08-20",
    "author": "Board of Directors",
    "clearance_level": "public"
  }
}

```

### Practical Application: Pre-Retrieval Filtering

Metadata is the secret weapon of high-performance RAG. Vector databases (like MongoDB Vector Search, Pinecone, etc.) use metadata for **Pre-Retrieval Filtering**.

If a user asks, _"What did the TechCorp board say in 2026?"_, the system doesn't do vector math on your entire database. It first runs a standard SQL-like filter: `WHERE company = 'TechCorp' AND year = 2026`. This reduces the search space from millions of chunks down to a few hundred _before_ running the complex semantic search.

### Security Considerations (RBAC)

If you don't use metadata, your system is a massive security risk. If the CEO's salary is in the database, any employee could ask the bot for it. By attaching `"clearance_level": "HR_Only"` as metadata, the Generation Pipeline can read who is asking the question and silently filter out any chunks they aren't authorized to see.

---

### Connection to Phase 1

Phase 1 taught you the architecture (Data goes in -> Embeddings -> Database -> LLM).
**Phase 2 is the microscope on that very first arrow.** If your Document Loaders miss the tables, your Chunking strategy slices sentences in half, and you forget to extract Metadata, the Vector Database in Phase 1 is just storing neatly organized garbage.
