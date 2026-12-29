from pathlib import Path
import json

from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ============================================================
# CONFIGURATION
# ============================================================

PDF_PATH = Path(r"D:\Youtube\Python\11-Retrieval-Augmented Generation\CODE\data\An Analytical Study of the Language of Prophet Adam (عليه السلام) in Islamic Scholarship and the Origins of Human Language.pdf")
OUTPUT_DIR = Path("output6")

CHUNK_SIZE = 2000
CHUNK_OVERLAP = 0
SEPARATORS = ["\n\n", "\n", ".", ",", " ", ""]


# ============================================================
# 1. DOCUMENT LOADER
# ============================================================

def load_pdf(pdf_path: Path) -> str:
    """
    Load a PDF and extract all available text.

    Returns:
        str: Complete extracted text.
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

    # Remove trailing spaces
    lines = [
        line.strip()
        for line in text.split("\n")
    ]

    # Remove completely empty lines
    lines = [
        line
        for line in lines
        if line
    ]

    text = "\n".join(lines)

    return text


# ============================================================
# 3. RECURSIVE CHARACTER CHUNKING
# ============================================================

def recursive_chunking(
    text: str,
    chunk_size: int,
    chunk_overlap: int
) -> list[str]:
    """
    Split text using recursive character splitting.

    The splitter attempts to preserve larger
    semantic/structural boundaries before falling
    back to smaller separators.
    """

    if chunk_size <= 0:
        raise ValueError(
            "chunk_size must be greater than 0."
        )

    if chunk_overlap < 0:
        raise ValueError(
            "chunk_overlap cannot be negative."
        )

    if chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be smaller "
            "than chunk_size."
        )

    print("\n")
    print("=" * 70)
    print("RECURSIVE CHARACTER CHUNKING")
    print("=" * 70)

    print(f"Chunk size: {chunk_size}")
    print(f"Chunk overlap: {chunk_overlap}")

    # --------------------------------------------------------
    # Separators
    # --------------------------------------------------------


    print("\nSeparators being used:")

    for separator in SEPARATORS:

        if separator == "":
            display = "[empty string / character level]"

        elif separator == "\n\n":
            display = "\\n\\n  (paragraph boundary)"

        elif separator == "\n":
            display = "\\n     (line boundary)"

        elif separator == " ":
            display = "[space]"

        else:
            display = repr(separator)

        print(f"  {display}")

    # --------------------------------------------------------
    # Create splitter
    # --------------------------------------------------------

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=SEPARATORS,
        length_function=len, 
    )

    # --------------------------------------------------------
    # Split document
    # --------------------------------------------------------

    chunks = splitter.split_text(text)

    print(
        f"\nCreated {len(chunks):,} chunks."
    )

    return chunks


# ============================================================
# 4. CONVERT CHUNKS TO STRUCTURED DATA
# ============================================================

def create_chunk_records(
    chunks: list[str]
) -> list[dict]:
    """
    Convert plain chunk strings into dictionaries
    containing useful information.
    """

    chunk_records = []

    for chunk_id, chunk_text in enumerate(chunks):

        record = {
            "chunk_id": chunk_id,
            "text": chunk_text,
            "character_count": len(chunk_text),
        }

        chunk_records.append(record)

    return chunk_records


# ============================================================
# 5. CALCULATE STATISTICS
# ============================================================

def calculate_statistics(
    original_text: str,
    chunks: list[dict]
) -> dict:

    if not chunks:
        return {}

    chunk_lengths = [
        chunk["character_count"]
        for chunk in chunks
    ]

    statistics = {
        "original_character_count": len(
            original_text
        ),

        "number_of_chunks": len(chunks),

        "chunk_size": CHUNK_SIZE,

        "chunk_overlap": CHUNK_OVERLAP,

        "average_chunk_size": round(
            sum(chunk_lengths) /
            len(chunk_lengths),
            2
        ),

        "smallest_chunk": min(
            chunk_lengths
        ),

        "largest_chunk": max(
            chunk_lengths
        ),
    }

    return statistics


# ============================================================
# 6. DISPLAY CHUNKS
# ============================================================

def display_chunks(
    chunks: list[dict],
    number_of_chunks: int = 5
) -> None:

    print("\n")
    print("=" * 70)
    print("CHUNK PREVIEW")
    print("=" * 70)

    for chunk in chunks[
        :number_of_chunks
    ]:

        print(
            f"\n--- CHUNK "
            f"{chunk['chunk_id']} ---"
        )

        print(
            f"Length: "
            f"{chunk['character_count']}"
        )

        print("-" * 70)

        print(chunk["text"])

        print("-" * 70)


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
        f"Target chunk size   : "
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
# 8. SAVE RESULTS
# ============================================================

def save_results(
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
        "recursive_chunks.json"
    )

    output_data = {
        "strategy": "recursive_character",
        "configuration": {
            "chunk_size": CHUNK_SIZE,
            "chunk_overlap": CHUNK_OVERLAP,
            "separators": SEPARATORS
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
        f"Chunks saved to: "
        f"{output_file}"
    )


# ============================================================
# 9. MAIN PROGRAM
# ============================================================

def main():

    print("\n")
    print("=" * 70)
    print("RECURSIVE CHARACTER CHUNKING EXPERIMENT")
    print("=" * 70)

    # --------------------------------------------------------
    # STEP 1 — Load PDF
    # --------------------------------------------------------

    text = load_pdf(PDF_PATH)

    # --------------------------------------------------------
    # STEP 2 — Clean text
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("TEXT CLEANING")
    print("=" * 70)

    cleaned_text = clean_text(text)

    print(
        f"Characters before cleaning: "
        f"{len(text):,}"
    )

    print(
        f"Characters after cleaning : "
        f"{len(cleaned_text):,}"
    )

    # --------------------------------------------------------
    # STEP 3 — Recursive chunking
    # --------------------------------------------------------

    chunks = recursive_chunking(
        cleaned_text,
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    # --------------------------------------------------------
    # STEP 4 — Create records
    # --------------------------------------------------------

    chunk_records = create_chunk_records(
        chunks
    )

    # --------------------------------------------------------
    # STEP 5 — Calculate statistics
    # --------------------------------------------------------

    statistics = calculate_statistics(
        cleaned_text,
        chunk_records
    )

    # --------------------------------------------------------
    # STEP 6 — Display statistics
    # --------------------------------------------------------

    display_statistics(
        statistics
    )

    # --------------------------------------------------------
    # STEP 7 — Display chunks
    # --------------------------------------------------------

    display_chunks(
        chunk_records,
        number_of_chunks=5
    )

    # --------------------------------------------------------
    # STEP 8 — Save JSON
    # --------------------------------------------------------

    save_results(
        chunk_records,
        statistics,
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
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()