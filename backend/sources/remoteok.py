"""RemoteOK — free public JSON API. https://remoteok.com/api"""
import urllib.request
import json
from datetime import datetime
from html import unescape
import re

API_URL = "https://remoteok.com/api"


def _strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", " ", unescape(text or "")).strip()


def fetch(limit: int = 30) -> list[dict]:
    req = urllib.request.Request(API_URL, headers={"User-Agent": "Mozilla/5.0 (AI Job Hunter)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read())

    # First item is metadata, skip it
    jobs = []
    for j in data[1:limit + 1]:
        salary = None
        if j.get("salary_min") and j.get("salary_max"):
            salary = f"${j['salary_min']:,} – ${j['salary_max']:,}"
        elif j.get("salary_min"):
            salary = f"${j['salary_min']:,}+"

        posted = None
        if j.get("date"):
            try:
                posted = datetime.fromisoformat(j["date"].replace("Z", "+00:00"))
            except Exception:
                pass

        jobs.append({
            "source": "remoteok",
            "source_id": f"remoteok-{j.get('id')}",
            "title": j.get("position", "(unknown)"),
            "company": j.get("company", "(unknown)"),
            "location": j.get("location") or "Remote",
            "remote": "remote",
            "salary": salary,
            "url": j.get("url") or f"https://remoteok.com/remote-jobs/{j.get('id')}",
            "description": _strip_html(j.get("description", ""))[:3000],
            "posted_at": posted,
        })
    return jobs
