from pathlib import Path
import json
import re

import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer


# ============================================================
# CONFIGURATION
# ============================================================

PDF_PATH = Path(r"D:\Youtube\Python\11-Retrieval-Augmented Generation\CODE\data\An Analytical Study of the Language of Prophet Adam (عليه السلام) in Islamic Scholarship and the Origins of Human Language.pdf")
OUTPUT_DIR = Path("output2")

MODEL_NAME = "all-MiniLM-L6-v2"

# Percentage of the lowest similarity scores
# that will be considered semantic boundaries.
BREAKPOINT_PERCENTILE = 15

MAX_CHUNK_CHARACTERS = 1000


# ============================================================
# 1. DOCUMENT LOADER
# ============================================================

def load_pdf(pdf_path: Path) -> str:
    """
    Load a PDF and extract all available text.
    """

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF not found: {pdf_path}\n"
            f"Please put your PDF inside the data/ folder."
        )

    print("=" * 70)
    print("DOCUMENT LOADER")
    print("=" * 70)

    print(f"Loading PDF: {pdf_path}")

    reader = PdfReader(str(pdf_path))

    print(
        f"Number of pages: "
        f"{len(reader.pages)}"
    )

    all_text = []

    for page_number, page in enumerate(
        reader.pages,
        start=1
    ):

        page_text = page.extract_text()

        if page_text:
            all_text.append(page_text)

        print(
            f"  Loaded page "
            f"{page_number}/{len(reader.pages)}"
        )

    text = "\n\n".join(all_text)

    print("\nPDF loading complete.")

    print(
        f"Extracted characters: "
        f"{len(text):,}"
    )

    return text


# ============================================================
# 2. TEXT CLEANING
# ============================================================

def clean_text(text: str) -> str:
    """
    Perform basic cleanup on extracted PDF text.
    """

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove excessive whitespace
    text = re.sub(
        r"[ \t]+",
        " ",
        text
    )

    # Normalize excessive blank lines
    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text
    )

    return text.strip()


# ============================================================
# 3. SENTENCE SPLITTING
# ============================================================

def split_into_sentences(text: str) -> list[str]:
    """
    Split text into approximately sentence-level units.

    This is intentionally simple for learning purposes.
    """

    # Replace line breaks with spaces
    text = text.replace("\n", " ")

    # Collapse repeated spaces
    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    # Basic sentence boundary detection
    sentences = re.split(
        r"(?<=[.!?])\s+(?=[A-Z\"'])",
        text
    )

    # Clean sentences
    sentences = [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]

    return sentences


# ============================================================
# 4. LOAD EMBEDDING MODEL
# ============================================================

def load_embedding_model() -> SentenceTransformer:

    print("\n")
    print("=" * 70)
    print("EMBEDDING MODEL")
    print("=" * 70)

    print(
        f"Loading model: {MODEL_NAME}"
    )

    model = SentenceTransformer(
        MODEL_NAME
    )

    print("Embedding model loaded.")

    return model


# ============================================================
# 5. CREATE SENTENCE EMBEDDINGS
# ============================================================

def create_embeddings(
    sentences: list[str],
    model: SentenceTransformer
) -> np.ndarray:

    print("\n")
    print("=" * 70)
    print("CREATING SENTENCE EMBEDDINGS")
    print("=" * 70)

    print(
        f"Number of sentences: "
        f"{len(sentences):,}"
    )

    embeddings = model.encode(
        sentences,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    print(
        f"Embedding shape: "
        f"{embeddings.shape}"
    )

    return embeddings


# ============================================================
# 6. CALCULATE COSINE SIMILARITY
# ============================================================

def calculate_similarity(
    embedding_a: np.ndarray,
    embedding_b: np.ndarray
) -> float:
    """
    Calculate cosine similarity between two embeddings.

    Because the embeddings are normalized,
    dot product gives cosine similarity.
    """

    similarity = np.dot(
        embedding_a,
        embedding_b
    )

    return float(similarity)


# ============================================================
# 7. CALCULATE ALL NEIGHBOR SIMILARITIES
# ============================================================

def calculate_similarities(
    embeddings: np.ndarray
) -> list[float]:

    similarities = []

    for i in range(
        len(embeddings) - 1
    ):

        similarity = calculate_similarity(
            embeddings[i],
            embeddings[i + 1]
        )

        similarities.append(similarity)

    return similarities


# ============================================================
# 8. FIND SEMANTIC BREAKPOINTS
# ============================================================

def find_breakpoints(
    similarities: list[float],
    percentile: float
) -> tuple[list[int], float]:
    """
    Identify unusually low similarity scores.

    A low similarity between sentence i and i+1
    suggests a possible topic boundary.
    """

    if not similarities:
        return [], 0.0

    threshold = np.percentile(
        similarities,
        percentile
    )

    breakpoints = []

    for i, similarity in enumerate(
        similarities
    ):

        if similarity <= threshold:
            breakpoints.append(i)

    return breakpoints, float(threshold)


# ============================================================
# 9. CREATE SEMANTIC CHUNKS
# ============================================================

def create_semantic_chunks(
    sentences: list[str],
    breakpoints: list[int],
    max_characters: int
) -> list[dict]:
    """
    Group sentences into semantic chunks.

    A new chunk starts after a detected
    semantic breakpoint.

    We also prevent chunks from becoming
    excessively large.
    """

    chunks = []

    current_sentences = []
    current_length = 0

    breakpoint_set = set(
        breakpoints
    )

    for i, sentence in enumerate(
        sentences
    ):

        sentence_length = len(sentence)

        # ----------------------------------------------------
        # Check whether adding this sentence would make
        # the chunk too large.
        # ----------------------------------------------------

        would_exceed_limit = (
            current_sentences
            and
            current_length + sentence_length
            > max_characters
        )

        if would_exceed_limit:

            chunks.append(
                {
                    "chunk_id": len(chunks),
                    "text": " ".join(
                        current_sentences
                    ),
                    "character_count": current_length,
                    "sentence_count": len(
                        current_sentences
                    ),
                }
            )

            current_sentences = []
            current_length = 0

        # ----------------------------------------------------
        # Add current sentence
        # ----------------------------------------------------

        current_sentences.append(
            sentence
        )

        current_length += (
            sentence_length + 1
        )

        # ----------------------------------------------------
        # If current sentence is followed by
        # a semantic breakpoint, close the chunk.
        #
        # breakpoint i means:
        #
        # sentence i
        #       ↓
        # topic change
        #       ↓
        # sentence i+1
        # ----------------------------------------------------

        if i in breakpoint_set:

            chunks.append(
                {
                    "chunk_id": len(chunks),
                    "text": " ".join(
                        current_sentences
                    ),
                    "character_count": current_length,
                    "sentence_count": len(
                        current_sentences
                    ),
                }
            )

            current_sentences = []
            current_length = 0

    # --------------------------------------------------------
    # Add final chunk
    # --------------------------------------------------------

    if current_sentences:

        chunks.append(
            {
                "chunk_id": len(chunks),
                "text": " ".join(
                    current_sentences
                ),
                "character_count": current_length,
                "sentence_count": len(
                    current_sentences
                ),
            }
        )

    return chunks


# ============================================================
# 10. CALCULATE STATISTICS
# ============================================================

def calculate_statistics(
    original_text: str,
    sentences: list[str],
    chunks: list[dict],
    similarities: list[float],
    threshold: float
) -> dict:

    if chunks:

        chunk_lengths = [
            chunk["character_count"]
            for chunk in chunks
        ]

    else:

        chunk_lengths = [0]

    return {

        "original_character_count":
            len(original_text),

        "number_of_sentences":
            len(sentences),

        "number_of_chunks":
            len(chunks),

        "number_of_similarity_scores":
            len(similarities),

        "breakpoint_threshold":
            threshold,

        "average_similarity":
            round(
                float(
                    np.mean(similarities)
                ),
                4
            )
            if similarities
            else 0,

        "minimum_similarity":
            round(
                float(
                    np.min(similarities)
                ),
                4
            )
            if similarities
            else 0,

        "maximum_similarity":
            round(
                float(
                    np.max(similarities)
                ),
                4
            )
            if similarities
            else 0,

        "average_chunk_size":
            round(
                sum(chunk_lengths)
                / len(chunk_lengths),
                2
            ),

        "smallest_chunk":
            min(chunk_lengths),

        "largest_chunk":
            max(chunk_lengths),
    }


# ============================================================
# 11. DISPLAY SIMILARITY SCORES
# ============================================================

def display_similarity_scores(
    sentences: list[str],
    similarities: list[float],
    breakpoints: list[int],
    threshold: float,
    number_to_display: int = 20
) -> None:

    print("\n")
    print("=" * 70)
    print("SEMANTIC SIMILARITY ANALYSIS")
    print("=" * 70)

    print(
        f"Breakpoint threshold: "
        f"{threshold:.4f}"
    )

    print(
        "\nLower similarity means "
        "greater semantic difference.\n"
    )

    for i in range(
        min(
            number_to_display,
            len(similarities)
        )
    ):

        marker = (
            " <-- BREAKPOINT"
            if i in breakpoints
            else ""
        )

        print(
            f"\nSentence {i} → "
            f"Sentence {i + 1}"
        )

        print(
            f"Similarity: "
            f"{similarities[i]:.4f}"
            f"{marker}"
        )

        print(
            f"Sentence {i}: "
            f"{sentences[i][:150]}"
        )

        print(
            f"Sentence {i + 1}: "
            f"{sentences[i + 1][:150]}"
        )


# ============================================================
# 12. DISPLAY CHUNKS
# ============================================================

def display_chunks(
    chunks: list[dict],
    number_of_chunks: int = 5
) -> None:

    print("\n")
    print("=" * 70)
    print("SEMANTIC CHUNK PREVIEW")
    print("=" * 70)

    for chunk in chunks[
        :number_of_chunks
    ]:

        print(
            f"\n--- CHUNK "
            f"{chunk['chunk_id']} ---"
        )

        print(
            f"Characters: "
            f"{chunk['character_count']}"
        )

        print(
            f"Sentences: "
            f"{chunk['sentence_count']}"
        )

        print("-" * 70)

        print(chunk["text"])

        print("-" * 70)


# ============================================================
# 13. DISPLAY STATISTICS
# ============================================================

def display_statistics(
    statistics: dict
) -> None:

    print("\n")
    print("=" * 70)
    print("SEMANTIC CHUNKING STATISTICS")
    print("=" * 70)

    print(
        f"Original characters : "
        f"{statistics['original_character_count']:,}"
    )

    print(
        f"Number of sentences : "
        f"{statistics['number_of_sentences']:,}"
    )

    print(
        f"Number of chunks    : "
        f"{statistics['number_of_chunks']:,}"
    )

    print(
        f"Average similarity  : "
        f"{statistics['average_similarity']}"
    )

    print(
        f"Minimum similarity  : "
        f"{statistics['minimum_similarity']}"
    )

    print(
        f"Maximum similarity  : "
        f"{statistics['maximum_similarity']}"
    )

    print(
        f"Breakpoint threshold: "
        f"{statistics['breakpoint_threshold']:.4f}"
    )

    print(
        f"Average chunk size  : "
        f"{statistics['average_chunk_size']}"
    )

    print(
        f"Smallest chunk      : "
        f"{statistics['smallest_chunk']}"
    )

    print(
        f"Largest chunk       : "
        f"{statistics['largest_chunk']}"
    )


# ============================================================
# 14. SAVE RESULTS
# ============================================================

def save_results(
    chunks: list[dict],
    statistics: dict,
    breakpoints: list[int],
    output_dir: Path
) -> None:

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = (
        output_dir /
        "semantic_chunks.json"
    )

    output_data = {

        "strategy":
            "semantic_chunking",

        "configuration": {

            "embedding_model":
                MODEL_NAME,

            "breakpoint_percentile":
                BREAKPOINT_PERCENTILE,

            "max_chunk_characters":
                MAX_CHUNK_CHARACTERS
        },

        "statistics":
            statistics,

        "breakpoints":
            breakpoints,

        "chunks":
            chunks
    }

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output_data,
            file,
            ensure_ascii=False,
            indent=2
        )

    print("\n")
    print("=" * 70)
    print("OUTPUT")
    print("=" * 70)

    print(
        f"Results saved to: "
        f"{output_file}"
    )


# ============================================================
# 15. MAIN
# ============================================================

def main():

    print("\n")
    print("=" * 70)
    print("SEMANTIC CHUNKING EXPERIMENT")
    print("=" * 70)

    # --------------------------------------------------------
    # STEP 1 — Load PDF
    # --------------------------------------------------------

    text = load_pdf(
        PDF_PATH
    )

    # --------------------------------------------------------
    # STEP 2 — Clean text
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("TEXT CLEANING")
    print("=" * 70)

    cleaned_text = clean_text(
        text
    )

    print(
        f"Characters before cleaning: "
        f"{len(text):,}"
    )

    print(
        f"Characters after cleaning : "
        f"{len(cleaned_text):,}"
    )

    # --------------------------------------------------------
    # STEP 3 — Sentence splitting
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("SENTENCE SPLITTING")
    print("=" * 70)

    sentences = split_into_sentences(
        cleaned_text
    )

    print(
        f"Created "
        f"{len(sentences):,} sentences."
    )

    # --------------------------------------------------------
    # STEP 4 — Load embedding model
    # --------------------------------------------------------

    model = load_embedding_model()

    # --------------------------------------------------------
    # STEP 5 — Create embeddings
    # --------------------------------------------------------

    embeddings = create_embeddings(
        sentences,
        model
    )

    # --------------------------------------------------------
    # STEP 6 — Compare neighboring sentences
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("CALCULATING SEMANTIC SIMILARITY")
    print("=" * 70)

    similarities = calculate_similarities(
        embeddings
    )

    print(
        f"Calculated "
        f"{len(similarities):,} "
        f"similarity scores."
    )

    # --------------------------------------------------------
    # STEP 7 — Find semantic breakpoints
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("FINDING SEMANTIC BREAKPOINTS")
    print("=" * 70)

    breakpoints, threshold = find_breakpoints(
        similarities,
        BREAKPOINT_PERCENTILE
    )

    print(
        f"Breakpoint percentile: "
        f"{BREAKPOINT_PERCENTILE}%"
    )

    print(
        f"Breakpoint threshold: "
        f"{threshold:.4f}"
    )

    print(
        f"Detected breakpoints: "
        f"{len(breakpoints):,}"
    )

    # --------------------------------------------------------
    # STEP 8 — Create semantic chunks
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("CREATING SEMANTIC CHUNKS")
    print("=" * 70)

    chunks = create_semantic_chunks(
        sentences,
        breakpoints,
        MAX_CHUNK_CHARACTERS
    )

    print(
        f"Created "
        f"{len(chunks):,} semantic chunks."
    )

    # --------------------------------------------------------
    # STEP 9 — Statistics
    # --------------------------------------------------------

    statistics = calculate_statistics(
        cleaned_text,
        sentences,
        chunks,
        similarities,
        threshold
    )

    display_statistics(
        statistics
    )

    # --------------------------------------------------------
    # STEP 10 — Similarity inspection
    # --------------------------------------------------------

    display_similarity_scores(
        sentences,
        similarities,
        breakpoints,
        threshold,
        number_to_display=20
    )

    # --------------------------------------------------------
    # STEP 11 — Chunk inspection
    # --------------------------------------------------------

    display_chunks(
        chunks,
        number_of_chunks=5
    )

    # --------------------------------------------------------
    # STEP 12 — Save
    # --------------------------------------------------------

    save_results(
        chunks,
        statistics,
        breakpoints,
        OUTPUT_DIR
    )

    # --------------------------------------------------------
    # COMPLETE
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("EXPERIMENT COMPLETE")
    print("=" * 70)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()