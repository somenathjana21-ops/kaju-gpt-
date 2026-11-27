import re
from pathlib import Path
import fitz  # PyMuPDF
import ftfy


INPUT_DIR = Path("./raw/data/chemistry")
OUTPUT_DIR = Path("./cleaned_biology")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Boilerplate patterns specific to OpenStax textbooks
NOISE_PATTERNS = [
    r"(?i)^access for free at openstax\.org.*$",
    r"(?i)^this openstax book is available for free at.*$",
    r"(?i)^figure\s+\d+\.\d+.*$",              # Figure captions
    r"(?i)^table\s+\d+\.\d+.*$",               # Table titles
    r"(?i)^\(credit:.*\)$",                    # Image attribution lines
    r"(?i)^link to learning.*$",               # Interactive web callouts
    r"(?i)^visual connection.*$",              # Callout box headers
    r"^\d+\s*\|\s*chapter\s+\d+.*$",           # Running footers/headers
    r"^chapter\s+\d+\s*\|\s*\d+.*$",
    r"^\d+$",                                  # Standalone page numbers
]
COMPILED_NOISE = [re.compile(p) for p in NOISE_PATTERNS]


def extract_clean_blocks(page: fitz.Page) -> list[str]:
    """Extract body paragraphs while ignoring headers, footers, and tiny labels."""
    page_height = page.rect.height
    top_margin = page_height * 0.07
    bottom_margin = page_height * 0.93

    blocks = page.get_text("dict", flags=fitz.TEXT_PRESERVE_WHITESPACE)["blocks"]
    clean_paragraphs = []

    for block in blocks:
        if block["type"] != 0:  # Skip image blocks (type 1)
            continue

        x0, y0, x1, y1 = block["bbox"]
        # Drop running headers and footers by vertical position
        if y1 < top_margin or y0 > bottom_margin:
            continue

        block_lines = []
        font_sizes = []

        for line in block["lines"]:
            line_text = "".join(span["text"] for span in line["spans"]).strip()
            for span in line["spans"]:
                if span["text"].strip():
                    font_sizes.append(span["size"])
            if line_text:
                block_lines.append(line_text)

        if not block_lines or not font_sizes:
            continue

        # Drop tiny diagram labels / footnotes (body text is typically 9.5–11pt)
        avg_font_size = sum(font_sizes) / len(font_sizes)
        if avg_font_size < 8.0:
            continue

        paragraph = " ".join(block_lines)

        # Skip lines matching OpenStax metadata/attribution noise
        if any(pattern.match(paragraph) for pattern in COMPILED_NOISE):
            continue

        clean_paragraphs.append(paragraph)

    return clean_paragraphs


def normalize_text(raw_text: str) -> str:
    """Fix encoding artifacts, broken end-of-line hyphens, and whitespace."""
    # Fix mojibake and Unicode ligatures (ﬁ -> fi, ﬂ -> fl)
    text = ftfy.fix_text(raw_text)

    # Rejoin words hyphenated across line breaks: "mito-\nchondria" -> "mitochondria"
    text = re.sub(r"([a-zA-Z])-\s+([a-zA-Z])", r"\1\2", text)

    # Collapse multiple spaces/tabs while preserving paragraph breaks
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def process_pdf(pdf_path: Path, out_path: Path) -> None:
    doc = fitz.open(pdf_path)
    all_paragraphs = []

    for page in doc:
        page_blocks = extract_clean_blocks(page)
        all_paragraphs.extend(page_blocks)

    doc.close()

    merged = "\n\n".join(all_paragraphs)
    cleaned = normalize_text(merged)
    out_path.write_text(cleaned, encoding="utf-8")


if __name__ == "__main__":
    pdf_files = sorted(INPUT_DIR.glob("*.pdf"))
    print(f"Found {len(pdf_files)} PDFs")

    for pdf in pdf_files:
        out_file = OUTPUT_DIR / f"{pdf.stem}.txt"
        process_pdf(pdf, out_file)
        size_mb = out_file.stat().st_size / (1024 * 1024)
        print(f"Extracted {pdf.name} -> {out_file.name} ({size_mb:.2f} MB)")