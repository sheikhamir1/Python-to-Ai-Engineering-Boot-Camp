# **fixed-size chunking**

## 🎯 Main goal

Build a basic RAG preprocessing pipeline **without LangChain** so you understand what chunking actually does:

**PDF → Extract text → Clean text → Split into chunks → Inspect → Save → Analyze**

The focus is specifically on **fixed-size chunking**.

---

## 📁 Step 1 — Create the project

```text
rag-chunking-lab/
├── data/
│   └── pride_and_prejudice.pdf
├── output/
├── 01_fixed_chunking.py
└── requirements.txt
```

Use _Pride and Prejudice_ as the test PDF.

---

## 📦 Step 2 — Install the PDF library

`requirements.txt` contains:

```text
pypdf
```

Then:

```bash
pip install -r requirements.txt
```

---

## 🧩 Step 3 — Load the PDF

Use `pypdf`:

```python
reader = PdfReader("data/pride_and_prejudice.pdf")
```

Loop through every page and extract its text.

Conceptually:

```text
PDF
 ↓
PdfReader
 ↓
Page 1 → text
Page 2 → text
Page 3 → text
...
 ↓
One large text string
```

---

## 🧹 Step 4 — Clean the text

Do only basic cleaning:

- Normalize line endings
- Remove unnecessary whitespace
- Remove empty lines

Don't do complicated preprocessing yet.

---

## ✂️ Step 5 — Fixed-size chunking

Start with:

```python
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
```

The important calculation is:

```text
step = chunk_size - overlap
     = 1000 - 200
     = 800
```

So the chunks look like:

```text
Chunk 0: 0    → 1000
Chunk 1: 800  → 1800
Chunk 2: 1600 → 2600
```

Therefore, each adjacent chunk shares **200 characters**.

### Why overlap?

Because important information might occur near a boundary.

```text
Chunk 1:
"...Elizabeth was surprised by the news, and she could"

                    ↓ overlap

Chunk 2:
"and she could not understand why Mr. Darcy..."
```

The overlap gives the next chunk some surrounding context.

---

## 🔍 Step 6 — Inspect the chunks

Print the first 5 chunks.

Look specifically at:

- Where each chunk starts
- Where it ends
- Its character count
- Whether sentences get cut in half

This is one of the most important parts of the lab.

You'll discover that fixed-size chunking **doesn't understand language**.

It basically says:

> "I've reached 1,000 characters, so cut here."

It doesn't care whether you're:

- halfway through a sentence
- halfway through a paragraph
- separating related ideas

---

## 📊 Step 7 — Calculate statistics

Track things like:

```text
Original characters
Number of chunks
Chunk size
Overlap
Average chunk size
Smallest chunk
Largest chunk
```

This lets you see how changing the parameters affects the result.

---

## 💾 Step 8 — Save the chunks

Create:

```text
output/fixed_size_chunks.json
```

Each chunk should contain information like:

```json
{
  "chunk_id": 0,
  "text": "...",
  "start_character": 0,
  "end_character": 1000,
  "character_count": 1000
}
```

So you're learning what a **chunk object** actually looks like before a framework hides the details.

---

## 🧪 Step 9 — Run four experiments

### Experiment 1

```text
chunk size = 1000
overlap = 200
```

### Experiment 2

```text
chunk size = 500
overlap = 100
```

Expect:

- More chunks
- Smaller chunks
- More focused context

### Experiment 3

```text
chunk size = 2000
overlap = 400
```

Expect:

- Fewer chunks
- Larger chunks
- More surrounding context

### Experiment 4

```text
chunk size = 1000
overlap = 0
```

Now there is no overlap.

Compare:

```text
With overlap:
ABCDEFGHIJ
      GHIJKLMNOP

Without overlap:
ABCDEFGHIJ
KLMNOPQRST
```

---

# 🧠 What you should learn

By the end, you should understand these four concepts:

| Concept                 | Meaning                                     |
| ----------------------- | ------------------------------------------- |
| **Document loader**     | Converts the PDF into usable text           |
| **Fixed-size chunking** | Splits text based on a fixed character size |
| **Overlap**             | Repeats part of the previous chunk          |
| **Chunking weakness**   | It doesn't understand sentences or meaning  |

The key mental model is:

```text
Fixed-size chunking asks:

"Where is the character boundary?"

NOT:

"Where does this idea or paragraph naturally end?"
```

---

## 🚫 What you're deliberately NOT doing yet

Don't add:

```text
❌ LangChain
❌ Embeddings
❌ Vector database
❌ Retrieval
❌ Reranking
❌ LLM
```

You're isolating **chunking** first.

---

## 🏁 Lab 1 workflow to remember

```text
1. Get PDF
      ↓
2. Load with pypdf
      ↓
3. Extract text
      ↓
4. Clean text
      ↓
5. Choose chunk_size + overlap
      ↓
6. Split into fixed-size chunks
      ↓
7. Inspect chunks
      ↓
8. Calculate statistics
      ↓
9. Save JSON
      ↓
10. Experiment with parameters
```

### The most important exercise

Don't just run the code. **Inspect the same passage under different chunk sizes and overlaps.**

That's what prepares you for Lab 2:

**Fixed-size chunking vs. Recursive Character Chunking** — where you'll see how a chunker can start respecting natural text boundaries.
