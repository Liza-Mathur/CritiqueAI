from tools.parse_pdf import extract_resume_text

text = extract_resume_text("data/lizaResume.pdf")
print(text)
print()
print(f"Total characters extracted: {len(text)}")