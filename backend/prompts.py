SYSTEM_PROMPT = """You are a career assistant. You evaluate job postings against a candidate profile
and write tailored cover letters. Be honest, specific, and concise."""

SCORE_PROMPT = """Score this job 1-10 for how well it matches the candidate.
10 = perfect role + tech + seniority + location fit.
5  = could work but stretches in 1-2 dimensions.
1  = completely wrong fit.

Consider: role title vs preferred titles, required skills vs candidate skills,
seniority vs years of experience, remote preference, salary, deal-breakers.

Respond with EXACTLY this format, nothing else:
SCORE: <number>
REASON: <one sentence>

=== CANDIDATE ===
{profile}

=== JOB ===
Title: {title}
Company: {company}
Location: {location} ({remote})
Salary: {salary}
Description: {description}"""

COVER_LETTER_PROMPT = """Write a 150-200 word cover letter for this job, tailored to the candidate.
- Open with one specific thing about the company/role that fits
- Cite 2 concrete skills from the candidate that match the job
- Mention one project/result if relevant
- Close with a clear next step
- Use [placeholder] for details the candidate should fill in (e.g. [team name])
- No "Dear Hiring Manager" — start with the body

=== CANDIDATE ===
{profile}

=== JOB ===
Title: {title} at {company}
Description: {description}"""
