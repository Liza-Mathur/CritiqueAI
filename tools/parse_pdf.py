from pypdf import PdfReader

def extract_resume_text(file_path: str) -> str:
    """
    Extract all text content from a resume PDF.
    """
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text.strip()