"""Read job postings from a company's public Ashby feed."""

from jobtracker.common import fetch_json, is_canada

FEED_URL = "https://api.ashbyhq.com/posting-api/job-board/{company}"


def fetch_postings(company):
    return fetch_json(FEED_URL.format(company=company))["jobs"]


def _country(places):
    """CA if the main or any secondary location is in Canada."""
    for place in places:
        address = (place.get("address") or {}).get("postalAddress") or {}
        if address.get("addressCountry") == "Canada" or is_canada(place.get("location") or ""):
            return "CA"
    return ""


def to_record(company, posting):
    places = [posting] + (posting.get("secondaryLocations") or [])
    names = [(place.get("location") or "").strip() for place in places]
    return {
        "source": "ashby",
        "company": company,
        "job_id": posting["id"],
        "title": (posting.get("title") or "").strip(),
        "location": "; ".join(dict.fromkeys(n for n in names if n)),
        "country": _country(places),
        "work_type": (posting.get("workplaceType") or "").lower(),
        "url": posting.get("jobUrl") or "",
        "posted_date": (posting.get("publishedAt") or "")[:10],
    }


def read_company(company, fetch=fetch_postings):
    listed = [p for p in fetch(company) if p.get("isListed", True)]
    return [to_record(company, posting) for posting in listed]
