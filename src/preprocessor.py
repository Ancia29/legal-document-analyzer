"""
preprocessor.py
----------------
Cleans raw extracted PDF text so it's ready for NLP processing.
Legal PDFs often have broken line breaks, page numbers, headers/footers,
and extra whitespace — this module removes that noise.
"""

import re


def clean_text(raw_text: str) -> str:
    """
    Cleans raw text extracted from a PDF:
    1. Removes page markers added by pdf_extractor.py
    2. Collapses multiple newlines/spaces into single ones
    3. Removes common footer patterns (e.g. "Page 3 of 10")
    """
    text = re.sub(r"--- PAGE \d+ ---", " ", raw_text)
    text = re.sub(r"Page \d+ of \d+", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"\n+", " ", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


def split_into_sentences(text: str) -> list:
    """
    Basic sentence splitter for legal text. Legal sentences often end with
    numbers/abbreviations (e.g. "Sec. 4.1"), so we avoid splitting on those.
    For production-grade splitting, spaCy's sentencizer (used in
    ner_extractor.py) is more reliable — this is a lightweight fallback.
    """
    # Avoid splitting on abbreviations like "Sec." "No." "Inc."
    text = re.sub(r"(Sec|No|Inc|Ltd|Art)\.", r"\1<DOT>", text)
    sentences = re.split(r"(?<=[.!?])\s+", text)
    sentences = [s.replace("<DOT>", ".").strip() for s in sentences if s.strip()]
    return sentences


def split_into_paragraphs(text: str, min_length: int = 40) -> list:
    """
    Splits cleaned text into paragraph-like chunks based on double spacing
    or numbered clause patterns (e.g. "4.1", "Section 5"). Chunks shorter
    than min_length characters are dropped as noise (headers, page numbers).
    """
    chunks = re.split(r"(?=\b(?:Section|SECTION|Clause|Article)\s+\d+)", text)
    return [c.strip() for c in chunks if len(c.strip()) >= min_length]
