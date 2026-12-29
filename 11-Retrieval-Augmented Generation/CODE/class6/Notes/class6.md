## Lab 2 — Important Things to Remember

### 1. Main purpose

Lab 2 is testing **Recursive Character Chunking** using the **same PDF and setup as Lab 1**.

The only major change is:

```text
Lab 1 → Fixed-size chunking
Lab 2 → Recursive character chunking
```

---

### 2. How recursive chunking works

It tries to split text using the **largest/natural boundaries first**:

```text
\n\n   → paragraph
 ↓
\n     → line
 ↓
" "   → word/space
 ↓
""    → individual characters
```

So it tries to preserve the structure of the text instead of blindly cutting every N characters.

---

### 3. Chunk size ≠ exact chunk length

If you set:

```python
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
```

**1000 is the target/maximum size, not a guarantee that every chunk will be exactly 1000 characters.**

You might get:

```text
927
843
991
756
```

That's normal.

---

### 4. The biggest difference from Lab 1

**Fixed-size:**

```text
Character 0 → 1000 → CUT
Character 800 → 1800 → CUT
```

It doesn't care about paragraphs or sentences.

**Recursive:**

```text
Try paragraph boundary
        ↓
Does it fit?
   ↓           ↓
 YES           NO
 Keep       Try newline
              ↓
           Try space
              ↓
        Character level
```

---

### 5. Use the same PDF

Keep the experiment controlled:

```text
Same PDF
Same loader
Same cleaning
Same chunk size
Same overlap
```

Only change the **chunking strategy**.

That makes your comparison meaningful.

---

### 6. Inspect the actual chunks

Don't just look at statistics.

Open:

```text
fixed_size_chunks.json
recursive_chunks.json
```

Look at the boundaries and ask:

- Did it cut in the middle of a paragraph?
- Did it preserve paragraphs?
- Did it split in the middle of a word?
- How large are the chunks?
- Does the recursive version look more natural?

**This inspection is one of the most important parts of the lab.**

---

### 7. Important PDF lesson

PDF extraction can already be messy:

```text
PDF
 ↓
Text extraction
 ↓
Bad formatting
 ↓
Chunking
```

A chunker **cannot completely fix bad PDF extraction**.

Therefore:

```text
Bad extraction
      ↓
Bad chunks
      ↓
Bad embeddings
      ↓
Bad retrieval
      ↓
Bad RAG answer
```

---

### 8. Experiment with different sizes

After the first run, try:

```python
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100
```

Then:

```python
CHUNK_SIZE = 2000
CHUNK_OVERLAP = 400
```

Compare what happens.

---

### 9. Don't add RAG components yet

For now, **do not add**:

```text
❌ Embeddings
❌ Vector database
❌ FAISS
❌ Chroma
❌ Pinecone
❌ RAG chain
```

You're still learning the **ingestion + chunking layer**.

---

### 10. The one sentence you should remember

> **Fixed-size chunking cuts by size; recursive chunking tries to respect natural text boundaries while staying within the desired chunk size.**

### Current progression

```text
Lab 1 → Fixed-size chunking
Lab 2 → Recursive character chunking
Lab 3 → Semantic chunking
```
