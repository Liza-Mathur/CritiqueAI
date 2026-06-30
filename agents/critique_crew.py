import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process
from crewai.llm import LLM
from tools.parse_pdf import extract_resume_text
import asyncio

load_dotenv()

llm = LLM(model="gpt-4o", temperature=0)

recruiter = Agent(
    role="Recruiter",
    goal="Evaluate how well the resume matches the job description's required skills and keywords",
    backstory=(
        "You are a professional resume writer who improves wording, clarity, and "
        "keyword alignment — but you NEVER invent facts. You treat fabricating "
        "job titles, employers, dates, or credentials as a serious ethical violation, "
        "even when it would make the resume look like a stronger match."
    ),
    llm=llm,
    verbose=True,
)

hiring_manager = Agent(
    role="Hiring Manager",
    goal="Judge whether this resume would actually earn the candidate an interview, based on clarity and impact",
    backstory=(
        "You are a hiring manager who has interviewed hundreds of candidates. You care less "
        "about keyword matching and more about whether achievements are clearly quantified, "
        "whether the narrative shows real impact, and whether the resume tells a coherent story."
    ),
    llm=llm,
    verbose=True,
)

editor = Agent(
    role="Resume Editor",
    goal="Rewrite and improve the resume based on the Recruiter's and Hiring Manager's feedback",
    backstory=(
        "You are a professional resume writer who takes critique from multiple reviewers "
        "and turns it into concrete, improved resume content — sharper bullet points, "
        "better keyword alignment, and stronger impact statements."
    ),
    llm=llm,
    verbose=True,
)


def build_tasks(resume_text: str, job_description: str):
    recruiter_task = Task(
        description=(
            f"Compare this resume against the job description below. Identify which "
            f"required skills/keywords from the JD are present in the resume, and which "
            f"are missing or weakly represented.\n\n"
            f"RESUME:\n{resume_text}\n\n"
            f"JOB DESCRIPTION:\n{job_description}"
        ),
        expected_output=(
            "A clear list of: (1) matched skills/keywords, (2) missing or weak "
            "skills/keywords, (3) an overall match assessment."
        ),
        agent=recruiter,
    )

    hiring_manager_task = Task(
        description=(
            f"Review this resume as if deciding whether to invite the candidate for an "
            f"interview. Evaluate clarity, quantified impact, and overall narrative "
            f"strength — not just keyword matching.\n\n"
            f"RESUME:\n{resume_text}\n\n"
            f"JOB DESCRIPTION:\n{job_description}"
        ),
        expected_output=(
            "A clear assessment of resume strengths and weaknesses in terms of clarity, "
            "impact, and overall hireability, with specific examples from the resume."
        ),
        agent=hiring_manager,
    )

    editor_task = Task(
        description=(
            "Using the Recruiter's keyword/skills analysis and the Hiring Manager's "
            "clarity/impact critique, rewrite the resume's experience and project bullet "
            "points to address the identified gaps.\n\n"
            "CRITICAL CONSTRAINT: You must NOT invent, fabricate, or alter any factual "
            "information — this includes job titles, company names, employment dates, "
            "metrics, certifications, degrees, or institutions. You may ONLY rephrase, "
            "reorganize, or rewrite the WORDING of bullet points using information that "
            "is explicitly present in the original resume. If a skill from the JD is "
            "genuinely missing from the resume, note it as a gap in your summary of "
            "changes — do NOT add it to the resume as if the candidate has it. "
            "Any output containing fabricated employers, titles, dates, or credentials "
            "not present in the original resume is a failure of this task.\n\n"
            f"ORIGINAL RESUME (the only source of truth for facts):\n{resume_text}"
        ),
        expected_output=(
            "An improved version of the resume's wording (summary, experience bullets, "
            "skills section) using ONLY facts present in the original resume, with a "
            "separate list of genuine skill/keyword gaps that could not be addressed "
            "without fabrication."
        ),
        agent=editor,
        context=[recruiter_task, hiring_manager_task],
    )

    return [recruiter_task, hiring_manager_task, editor_task]

async def run_critique_crew(resume_text: str, job_description: str) -> str:
    tasks = build_tasks(resume_text, job_description)

    crew = Crew(
        agents=[recruiter, hiring_manager, editor],
        tasks=tasks,
        process=Process.sequential,
        verbose=False,
    )

    result = await asyncio.to_thread(crew.kickoff)
    return result.raw


if __name__ == "__main__":
    import asyncio
    sample_resume = extract_resume_text("data/lizaResume.pdf")
    sample_jd = """
    Looking for a Senior Python Developer with experience in FastAPI, AWS,
    Docker, and microservices architecture. Must know MCP. Experience in Gen AI, building agents.
    Must have 3+ years experience.
    """
    output = asyncio.run(run_critique_crew(sample_resume, sample_jd))
    print(output)