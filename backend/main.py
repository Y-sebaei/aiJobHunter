from dotenv import load_dotenv
load_dotenv(dotenv_path="../.env")

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

from database import init_db, get_db, Job
from sources import fetch_all
from ai_engine import score_job, write_cover_letter
from profile import PROFILE

app = FastAPI(title="AI Job Hunter")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    init_db()


# ── Called by n8n on schedule ────────────────────────────────────────────────

@app.post("/refresh-jobs")
def refresh_jobs(limit_per_source: int = 2, db: Session = Depends(get_db)):
    """Fetch from all sources, dedupe, score, save. Caps work per run for speed."""
    raw_jobs = fetch_all()
    new_count = 0
    scored_count = 0

    for j in raw_jobs:
        if scored_count >= limit_per_source * 2:
            break
        if db.query(Job).filter_by(source_id=j["source_id"]).first():
            continue

        score, reason = score_job(PROFILE, j)
        scored_count += 1

        # Only keep jobs scoring 6+ — saves DB space and time on cover letters
        if score < 6:
            db.add(Job(
                source_id=j["source_id"], source=j["source"], title=j["title"],
                company=j["company"], location=j["location"], remote=j["remote"],
                salary=j.get("salary"), url=j["url"], description=j["description"],
                posted_at=j.get("posted_at"), match_score=score, match_reason=reason,
            ))
            new_count += 1
            continue

        cover = write_cover_letter(PROFILE, j)
        db.add(Job(
            source_id=j["source_id"], source=j["source"], title=j["title"],
            company=j["company"], location=j["location"], remote=j["remote"],
            salary=j.get("salary"), url=j["url"], description=j["description"],
            posted_at=j.get("posted_at"), match_score=score, match_reason=reason,
            cover_letter=cover,
        ))
        new_count += 1

    db.commit()
    return {"fetched": len(raw_jobs), "new": new_count, "scored": scored_count}


# ── Frontend endpoints ───────────────────────────────────────────────────────

@app.get("/jobs")
def list_jobs(min_score: int = 6, db: Session = Depends(get_db)):
    return (
        db.query(Job)
        .filter(Job.match_score >= min_score)
        .order_by(Job.match_score.desc(), Job.fetched_at.desc())
        .all()
    )


@app.get("/jobs/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Job).filter_by(id=job_id).first()
    if not job:
        raise HTTPException(status_code=404)
    return job


@app.get("/profile")
def get_profile():
    return PROFILE


@app.get("/stats")
def stats(db: Session = Depends(get_db)):
    total = db.query(Job).count()
    top = db.query(Job).filter(Job.match_score >= 8).count()
    good = db.query(Job).filter(Job.match_score >= 6, Job.match_score < 8).count()
    by_source = {}
    for src in ["remoteok", "weworkremotely"]:
        by_source[src] = db.query(Job).filter_by(source=src).count()
    return {"total": total, "top_matches": top, "good_matches": good, "by_source": by_source}
