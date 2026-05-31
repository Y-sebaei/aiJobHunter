"""AI engine: scores jobs and writes cover letters.
Same pluggable provider pattern as the email assistant — set AI_PROVIDER env var."""
import os
import re
import json
import urllib.request
import urllib.error

PROVIDER = os.getenv("AI_PROVIDER", "mock").lower()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")


def _format_profile(profile: dict) -> str:
    return (
        f"Name: {profile['name']}\n"
        f"Headline: {profile['headline']}\n"
        f"Experience: {profile['years_experience']} years\n"
        f"Preferred titles: {', '.join(profile['preferred_titles'])}\n"
        f"Skills: {', '.join(profile['skills'])}\n"
        f"Remote preference: {', '.join(profile['preferred_remote'])}\n"
        f"Locations: {', '.join(profile['locations'])}\n"
        f"Minimum salary: ${profile['min_salary_usd']:,}\n"
        f"Deal breakers: {'; '.join(profile['deal_breakers'])}\n"
        f"Summary: {profile['summary']}"
    )


# ── MOCK provider ───────────────────────────────────────────────────────────

def _mock_score(profile: dict, job: dict) -> tuple[int, str]:
    score = 5
    text = f"{job['title']} {job.get('description', '')}".lower()
    for skill in profile["skills"]:
        if skill.lower() in text:
            score += 1
    for title in profile["preferred_titles"]:
        if title.lower() in job["title"].lower():
            score += 2
            break
    for db in profile["deal_breakers"]:
        if any(w in text for w in db.lower().split() if len(w) > 3):
            score -= 3
    score = max(1, min(10, score))
    return score, f"Mock match based on keyword overlap (score={score})."


def _mock_cover(profile: dict, job: dict) -> str:
    return (
        f"I'm excited about the {job['title']} role at {job['company']}. "
        f"With {profile['years_experience']} years of experience and skills in "
        f"{', '.join(profile['skills'][:3])}, I believe I'd be a strong fit. "
        f"I'd love to chat about how I can contribute to [team/product]. "
        f"Best, {profile['name']}"
    )


# ── OLLAMA provider ──────────────────────────────────────────────────────────

def _ollama(prompt: str, system: str = "") -> str:
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "system": system,
        "stream": False,
        "options": {"temperature": 0.3, "num_predict": 400},
    }
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read()).get("response", "").strip()


def _ollama_score(profile: dict, job: dict) -> tuple[int, str]:
    from prompts import SYSTEM_PROMPT, SCORE_PROMPT
    raw = _ollama(
        SCORE_PROMPT.format(
            profile=_format_profile(profile),
            title=job["title"], company=job["company"],
            location=job["location"], remote=job["remote"],
            salary=job.get("salary") or "not listed",
            description=job["description"][:1500],
        ),
        system=SYSTEM_PROMPT,
    )
    m_score = re.search(r"SCORE:\s*(\d+)", raw)
    m_reason = re.search(r"REASON:\s*(.+)", raw)
    score = int(m_score.group(1)) if m_score else 5
    score = max(1, min(10, score))
    reason = m_reason.group(1).strip() if m_reason else raw[:200]
    return score, reason


def _ollama_cover(profile: dict, job: dict) -> str:
    from prompts import SYSTEM_PROMPT, COVER_LETTER_PROMPT
    return _ollama(
        COVER_LETTER_PROMPT.format(
            profile=_format_profile(profile),
            title=job["title"], company=job["company"],
            description=job["description"][:1500],
        ),
        system=SYSTEM_PROMPT,
    )


# ── Public API ───────────────────────────────────────────────────────────────

def score_job(profile: dict, job: dict) -> tuple[int, str]:
    if PROVIDER == "ollama":
        return _ollama_score(profile, job)
    return _mock_score(profile, job)


def write_cover_letter(profile: dict, job: dict) -> str:
    if PROVIDER == "ollama":
        return _ollama_cover(profile, job)
    return _mock_cover(profile, job)
