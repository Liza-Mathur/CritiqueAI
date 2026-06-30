import asyncio
import streamlit as st
from tools.parse_pdf import extract_resume_text
from run_pipeline import run_critique_pipeline
from tools.pdf_generator import generate_resume_pdf

st.set_page_config(page_title="CritiqueAI - Resume Review", page_icon="📝")

st.title("📝 CritiqueAI")
st.caption("AI-powered resume review against a job description")

resume_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
job_description = st.text_area("Paste the job description", height=200)

if st.button("Review My Resume"):
    if not resume_file:
        st.warning("Please upload a resume PDF first.")
    else:
        with st.spinner("Extracting resume text..."):
            # save uploaded file temporarily so pypdf can read it
            with open("temp_resume.pdf", "wb") as f:
                f.write(resume_file.getbuffer())
            resume_text = extract_resume_text("temp_resume.pdf")

        with st.spinner("Reviewing your resume (this may take a minute)..."):
            result = asyncio.run(run_critique_pipeline(resume_text, job_description))

        st.markdown("---")
        st.markdown(result)

        pdf_bytes = generate_resume_pdf(result)
        st.download_button(
            label="📥 Download Improved Resume (PDF)",
            data=pdf_bytes,
            file_name="improved_resume.pdf",
            mime="application/pdf",
        )