import asyncio
from agents.router import run_router
from agents.critique_crew import run_critique_crew

async def run_critique_pipeline(resume_text: str, job_description: str) -> str:
    router_result = await run_router(resume_text, job_description)

    if router_result != "PROCEED":
        return router_result  # friendly clarification message, crew never runs

    crew_output = await run_critique_crew(resume_text, job_description)
    return crew_output


if __name__ == "__main__":
    # test case 1: missing JD
    import asyncio
    result1 = asyncio.run(run_critique_pipeline("Some resume text here", ""))
    print("=== TEST 1 (missing JD) ===")
    print(result1)
    print()

    # test case 2: both present
    sample_resume = """
    Jane Doe - Software Engineer
    3 years experience in Python development. Worked on backend systems.
    Built REST APIs. Used SQL databases.
    """
    sample_jd = """
    Looking for a Senior Python Developer with experience in FastAPI, AWS,
    Docker, and microservices architecture. Must have 5+ years experience.
    """
    result2 = asyncio.run(run_critique_pipeline(sample_resume, sample_jd))
    print("=== TEST 2 (both present) ===")
    print(result2)