"""
pdf_extractor.py
----------------
Extracts raw text from legal PDF contracts, page by page.
Uses PyMuPDF (fitz) because it preserves text layout better than PyPDF2,
which matters for legal documents with clauses, numbering, and indentation.
"""

import fitz  # PyMuPDF


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Opens a PDF file and returns its full text content as a single string.
    Each page's text is separated by a page-break marker so we can trace
    which page a clause came from later if needed.
    """
    doc = fitz.open(pdf_path)
    full_text = []

    for page_num, page in enumerate(doc, start=1):
        page_text = page.get_text("text")
        full_text.append(f"\n--- PAGE {page_num} ---\n{page_text}")

    doc.close()
    return "\n".join(full_text)


def extract_text_multiple_pdfs(pdf_folder: str) -> dict:
    """
    Runs extract_text_from_pdf on every PDF inside a folder.
    Returns a dict: { "contract1.pdf": "full text...", "contract2.pdf": "..." }
    Useful when processing the CUAD dataset (500+ contracts) in bulk.
    """
    import os

    results = {}
    for filename in os.listdir(pdf_folder):
        if filename.lower().endswith(".pdf"):
            path = os.path.join(pdf_folder, filename)
            try:
                results[filename] = extract_text_from_pdf(path)
            except Exception as e:
                print(f"Failed to read {filename}: {e}")
    return results


if __name__ == "__main__":
    # Quick manual test — replace with a real PDF path to try it out
    sample_path = "../data/sample_contract.pdf"
    text = extract_text_from_pdf(sample_path)
    print(text[:1000])  # print first 1000 characters to check output
