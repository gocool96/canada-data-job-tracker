"""Read job postings from a company's public Lever feed."""

import json
import sys
import urllib.request
from datetime import datetime, timezone

FEED_URL = "https://api.lever.co/v0/postings/{company}?mode=json"


def fetch_postings(company):
    """Download the raw list of postings for one company."""
    request = urllib.request.Request(
        FEED_URL.format(company=company),
        headers={"User-Agent": "job-tracker"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def to_record(company, posting):
    """Keep only the fields we store. Descriptions are deliberately left out."""
    categories = posting.get("categories") or {}
    created_ms = posting.get("createdAt")
    posted_date = ""
    if created_ms:
        created = datetime.fromtimestamp(created_ms / 1000, tz=timezone.utc)
        posted_date = created.date().isoformat()

    return {
        "source": "lever",
        "company": company,
        "job_id": posting["id"],
        "title": (posting.get("text") or "").strip(),
        "location": (categories.get("location") or "").strip(),
        "country": posting.get("country") or "",
        "work_type": posting.get("workplaceType") or "",
        "url": posting.get("hostedUrl") or "",
        "posted_date": posted_date,
    }


def read_company(company, fetch=fetch_postings):
    """Return clean records for one company. `fetch` is swapped out in tests."""
    return [to_record(company, posting) for posting in fetch(company)]


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "pointclickcare"
    records = read_company(name)
    canada = [r for r in records if r["country"] == "CA"]
    print(f"{name}: {len(records)} postings, {len(canada)} in Canada")
    for record in canada[:5]:
        print(f"  {record['posted_date']}  {record['title']}  ({record['location']})")
