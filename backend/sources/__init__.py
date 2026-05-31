from .remoteok import fetch as fetch_remoteok
from .weworkremotely import fetch as fetch_wwr

ALL_SOURCES = {
    "remoteok": fetch_remoteok,
    "weworkremotely": fetch_wwr,
}


def fetch_all() -> list[dict]:
    """Fetch from every configured source. Returns normalized job dicts."""
    jobs = []
    for name, fn in ALL_SOURCES.items():
        try:
            jobs.extend(fn())
        except Exception as e:
            print(f"[{name}] fetch failed: {e}")
    return jobs
