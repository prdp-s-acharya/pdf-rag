import pymupdf4llm


def is_scanned_pdf(pdf_path: str) -> bool:
    md_text = pymupdf4llm.to_markdown(pdf_path, show_progress=False)
    return len(md_text.strip()) < 50


def extract_text(pdf_path: str) -> str:
    return pymupdf4llm.to_markdown(pdf_path, show_progress=False)
