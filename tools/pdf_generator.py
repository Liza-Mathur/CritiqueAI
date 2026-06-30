from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch
import io

def generate_resume_pdf(text: str) -> bytes:
    """
    Convert plain/markdown-ish text output into a simple downloadable PDF.
    Returns PDF bytes, ready for Streamlit's download_button.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                             topMargin=0.75*inch, bottomMargin=0.75*inch,
                             leftMargin=0.75*inch, rightMargin=0.75*inch)

    styles = getSampleStyleSheet()
    body_style = ParagraphStyle('Body', parent=styles['Normal'], fontSize=10, leading=14, spaceAfter=6)
    heading_style = ParagraphStyle('Heading', parent=styles['Heading2'], spaceBefore=10, spaceAfter=6)

    story = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            story.append(Spacer(1, 6))
            continue
        if line.startswith("**") and line.endswith("**") and len(line) < 60:
            # treat short bold lines as headings
            clean = line.replace("**", "")
            story.append(Paragraph(clean, heading_style))
        else:
            clean = line.replace("**", "").replace("---", "")
            if clean:
                story.append(Paragraph(clean, body_style))

    doc.build(story)
    buffer.seek(0)
    return buffer.read()