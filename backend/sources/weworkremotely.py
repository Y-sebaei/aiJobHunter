"""We Work Remotely — public RSS feeds, no auth."""
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
import re
from html import unescape

FEEDS = {
    "programming": "https://weworkremotely.com/categories/remote-programming-jobs.rss",
    "fullstack": "https://weworkremotely.com/categories/remote-full-stack-programming-jobs.rss",
    "backend": "https://weworkremotely.com/categories/remote-back-end-programming-jobs.rss",
}


def _strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", " ", unescape(text or "")).strip()


def fetch(limit_per_feed: int = 15) -> list[dict]:
    jobs = []
    seen = set()

    for category, url in FEEDS.items():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                root = ET.fromstring(resp.read())
        except Exception as e:
            print(f"[wwr/{category}] fetch error: {e}")
            continue

        items = root.findall(".//item")[:limit_per_feed]
        for item in items:
            link = (item.findtext("link") or "").strip()
            if link in seen:
                continue
            seen.add(link)

            title_full = (item.findtext("title") or "").strip()
            # WWR titles are usually "Company: Job Title"
            if ":" in title_full:
                company, title = title_full.split(":", 1)
                company, title = company.strip(), title.strip()
            else:
                company, title = "(unknown)", title_full

            posted = None
            pub = item.findtext("pubDate")
            if pub:
                try:
                    posted = parsedate_to_datetime(pub)
                except Exception:
                    pass

            jobs.append({
                "source": "weworkremotely",
                "source_id": f"wwr-{link.rsplit('/', 1)[-1]}",
                "title": title,
                "company": company,
                "location": "Remote",
                "remote": "remote",
                "salary": None,
                "url": link,
                "description": _strip_html(item.findtext("description") or "")[:3000],
                "posted_at": posted,
            })
    return jobs
