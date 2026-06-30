import os
from openai import OpenAI
from dotenv import load_dotenv
from tools.parse_pdf import extract_resume_text

load_dotenv()

client = OpenAI()

ROUTER_SYSTEM_PROMPT = """You are the front-door assistant for CritiqueAI, a resume review tool.

You receive: (1) whether a resume has been uploaded/extracted, and (2) whether a job
description has been provided.

If BOTH are present and non-empty — respond with exactly: PROCEED

If either is missing — respond with a short, warm, helpful message asking the user to
provide whatever is missing (resume upload and/or job description). Do NOT prefix this
with anything else, just write the message directly.
"""

async def run_router(resume_text: str, job_description: str) -> str:
    status = f"""Resume provided: {'YES' if resume_text and resume_text.strip() else 'NO'}
Job description provided: {'YES' if job_description and job_description.strip() else 'NO'}
"""

    response = client.chat.completions.create(
        model="gpt-4o",
        temperature=0,
        messages=[
            {"role": "system", "content": ROUTER_SYSTEM_PROMPT},
            {"role": "user", "content": status},
        ],
    )

    return response.choices[0].message.content.strip()


if __name__ == "__main__":
    import asyncio
    result = asyncio.run(run_router("", "Looking for a Python developer..."))
    print(result)