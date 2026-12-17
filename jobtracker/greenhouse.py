"""Read job postings from a company's public Greenhouse feed."""

from jobtracker.common import fetch_json, is_canada

FEED_URL = "https://boards-api.greenhouse.io/v1/boards/{company}/jobs"


def fetch_postings(company):
    return fetch_json(FEED_URL.format(company=company))["jobs"]


def to_record(company, posting):
    location = ((posting.get("location") or {}).get("name") or "").strip()
    return {
        "source": "greenhouse",
        "company": company,
        "job_id": str(posting["id"]),
        "title": (posting.get("title") or "").strip(),
        "location": location,
        "country": "CA" if is_canada(location) else "",
        "work_type": "",
        "url": posting.get("absolute_url") or "",
        "posted_date": (posting.get("first_published") or "")[:10],
    }


def read_company(company, fetch=fetch_postings):
    return [to_record(company, posting) for posting in fetch(company)]
