from pathlib import Path
import json
from pypdf import PdfReader


# ============================================================
# CONFIGURATION
# ============================================================

PDF_PATH = Path(r"D:\Youtube\Python\11-Retrieval-Augmented Generation\CODE\data\An Analytical Study of the Language of Prophet Adam (عليه السلام) in Islamic Scholarship and the Origins of Human Language.pdf")
OUTPUT_DIR = Path("Experiment 5")

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


# ============================================================
# 1. DOCUMENT LOADER
# ============================================================

def load_pdf(pdf_path: Path) -> str:
    """
    Load a PDF and extract all available text.

    Returns:
        str: The complete extracted text.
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

    print(f"Number of pages: {len(reader.pages)}")

    all_text = []

    for page_number, page in enumerate(reader.pages, start=1):

        page_text = page.extract_text()

        if page_text:
            all_text.append(page_text)

        # print(f"  Loaded page {page_number}/{len(reader.pages)}")

    text = "\n\n".join(all_text)

    print("\nPDF loading complete")
    print(f"Extracted characters: {len(text):,}")

    return text


# ============================================================
# 2. CLEAN EXTRACTED TEXT
# ============================================================

def clean_text(text: str) -> str:
    """
    Perform basic cleanup on extracted PDF text.

    This is NOT advanced document cleaning.
    We are only doing minimal cleanup for this experiment.
    """

    # Replace Windows-style line endings
    text = text.replace("\r\n", "\n")

    # Replace old Mac-style line endings
    text = text.replace("\r", "\n")

    # Remove trailing spaces from each line
    lines = [line.strip() for line in text.split("\n")]

    # Remove completely empty lines
    lines = [line for line in lines if line]

    # Reconstruct the text
    text = "\n".join(lines)

    return text


# ============================================================
# 3. FIXED-SIZE CHUNKING
# ============================================================

def fixed_size_chunking(
    text: str,
    chunk_size: int,
    overlap: int
) -> list[str]:
    """
    Split text into fixed-size character chunks.

    Example:

        chunk_size = 1000
        overlap = 200

        Chunk 1: 0    -> 1000
        Chunk 2: 800  -> 1800
        Chunk 3: 1600 -> 2600

    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0.")

    if overlap < 0:
        raise ValueError("overlap cannot be negative.")

    if overlap >= chunk_size:
        raise ValueError(
            "overlap must be smaller than chunk_size."
        )

    chunks = []

    start = 0
    chunk_number = 0

    step = chunk_size - overlap

    while start < len(text):

        end = start + chunk_size

        chunk_text = text[start:end]

        chunk = {
            "chunk_id": chunk_number,
            "text": chunk_text,
            "start_character": start,
            "end_character": min(end, len(text)),
            "character_count": len(chunk_text),
        }

        chunks.append(chunk)

        chunk_number += 1
        start += step

    return chunks


# ============================================================
# 4. CALCULATE STATISTICS
# ============================================================

def calculate_statistics(
    text: str,
    chunks: list[dict]
) -> dict:

    if not chunks:
        return {}

    chunk_lengths = [
        chunk["character_count"]
        for chunk in chunks
    ]

    statistics = {
        "original_character_count": len(text),
        "number_of_chunks": len(chunks),
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "average_chunk_size": round(
            sum(chunk_lengths) / len(chunk_lengths),
            2
        ),
        "smallest_chunk": min(chunk_lengths),
        "largest_chunk": max(chunk_lengths),
    }

    return statistics


# ============================================================
# 5. DISPLAY CHUNKS
# ============================================================

def display_chunks(
    chunks: list[dict],
    number_of_chunks: int = 5
) -> None:

    print("\n")
    print("=" * 70)
    print("CHUNK PREVIEW")
    print("=" * 70)

    for chunk in chunks[:number_of_chunks]:

        print(
            f"\n--- CHUNK {chunk['chunk_id']} ---"
        )

        print(
            f"Characters: "
            f"{chunk['start_character']} -> "
            f"{chunk['end_character']}"
        )

        print(
            f"Length: "
            f"{chunk['character_count']}"
        )

        print("-" * 70)

        print(chunk["text"])

        print("-" * 70)


# ============================================================
# 6. SAVE CHUNKS TO JSON
# ============================================================

def save_chunks(
    chunks: list[dict],
    statistics: dict,
    output_dir: Path
) -> None:

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = (
        output_dir /
        "fixed_size_chunks.json"
    )

    output_data = {
        "strategy": "fixed_size",
        "configuration": {
            "chunk_size": CHUNK_SIZE,
            "overlap": CHUNK_OVERLAP
        },
        "statistics": statistics,
        "chunks": chunks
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
        f"Chunks saved to: {output_file}"
    )


# ============================================================
# 7. DISPLAY STATISTICS
# ============================================================

def display_statistics(
    statistics: dict
) -> None:

    print("\n")
    print("=" * 70)
    print("CHUNKING STATISTICS")
    print("=" * 70)

    print(
        f"Original characters : "
        f"{statistics['original_character_count']:,}"
    )

    print(
        f"Number of chunks    : "
        f"{statistics['number_of_chunks']:,}"
    )

    print(
        f"Chunk size          : "
        f"{statistics['chunk_size']:,}"
    )

    print(
        f"Overlap             : "
        f"{statistics['chunk_overlap']:,}"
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
# 8. MAIN PROGRAM
# ============================================================

def main():

    print("\n")
    print("=" * 70)
    print("FIXED-SIZE RAG CHUNKING EXPERIMENT")
    print("=" * 70)

    # --------------------------------------------------------
    # STEP 1 — Load document
    # --------------------------------------------------------

    text = load_pdf(PDF_PATH)
    # print(text)

    # --------------------------------------------------------
    # STEP 2 — Clean extracted text
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("TEXT CLEANING")
    print("=" * 70)

    cleaned_text = clean_text(text)

    # print(cleaned_text)

    print(
        f"Characters before cleaning: "
        f"{len(text):,}"
    )

    print(
        f"Characters after cleaning : "
        f"{len(cleaned_text):,}"
    )

    # --------------------------------------------------------
    # STEP 3 — Fixed-size chunking
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("FIXED-SIZE CHUNKING")
    print("=" * 70)

    print(
        f"Chunk size: {CHUNK_SIZE}"
    )

    print(
        f"Overlap: {CHUNK_OVERLAP}"
    )

    chunks = fixed_size_chunking(
        cleaned_text,
        chunk_size=CHUNK_SIZE,
        overlap=CHUNK_OVERLAP
    )

    # print(chunks)

    print(
        f"Created {len(chunks):,} chunks."
    )

    # --------------------------------------------------------
    # STEP 4 — Statistics
    # --------------------------------------------------------

    statistics = calculate_statistics(
        cleaned_text,
        chunks
    )

    display_statistics(statistics)

    # --------------------------------------------------------
    # STEP 5 — Show chunks
    # --------------------------------------------------------

    display_chunks(
        chunks,
        number_of_chunks=5
    )

    # --------------------------------------------------------
    # STEP 6 — Save results
    # --------------------------------------------------------

    save_chunks(
        chunks,
        statistics,
        OUTPUT_DIR
    )

    print("\n")
    print("=" * 70)
    print("EXPERIMENT COMPLETE")
    print("=" * 70)


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()