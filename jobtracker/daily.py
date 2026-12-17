"""Daily update: record new and closed Canadian data job postings in a CSV."""

import csv
import re
from datetime import datetime, timezone
from pathlib import Path

from jobtracker import ashby, greenhouse, lever

# company -> the feed that hosts its job board
COMPANIES = {
    "pointclickcare": lever, "shyftlabs": lever, "achievers": lever,
    "instacart": greenhouse, "d2l": greenhouse, "stackadapt": greenhouse, "faire": greenhouse,
    "cohere": ashby, "1password": ashby, "wealthsimple": ashby, "jobber": ashby,
}
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "postings.csv"
DATA_TITLE = re.compile(r"analyst|analytics|\bdata\b|business intelligence", re.IGNORECASE)
COLUMNS = [
    "company", "job_id", "title", "location", "work_type",
    "url", "posted_date", "first_seen", "closed_date",
]


def is_wanted(record):
    """A Canadian posting with a data-related title."""
    return record["country"] == "CA" and bool(DATA_TITLE.search(record["title"]))


def read_company(company):
    return COMPANIES[company].read_company(company)


def load_rows(path):
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as handle:
        return {(r["company"], r["job_id"]): r for r in csv.DictReader(handle)}


def save_rows(path, rows):
    """Write in a fixed order so an unchanged day produces an identical file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        for key in sorted(rows):
            writer.writerow(rows[key])


def merge(rows, company, records, today):
    """Apply one company's current feed to the stored rows."""
    current = {r["job_id"]: r for r in records if is_wanted(r)}

    for job_id, record in current.items():
        old = rows.get((company, job_id), {})
        row = {name: record.get(name, "") for name in COLUMNS}
        row["first_seen"] = old.get("first_seen") or today
        row["closed_date"] = ""  # a reposted job is open again
        rows[(company, job_id)] = row

    for (name, job_id), row in rows.items():
        if name == company and job_id not in current and not row["closed_date"]:
            row["closed_date"] = today


def run(companies=COMPANIES, path=DATA_FILE, read=read_company, today=None):
    """Update the CSV and return the companies that could not be read."""
    today = today or datetime.now(timezone.utc).date().isoformat()
    rows = load_rows(path)
    failed = []

    for company in companies:
        try:
            records = read(company)
        except (OSError, ValueError, KeyError) as error:
            print(f"{company}: could not read feed ({error})")
            failed.append(company)
            continue
        if not records:
            # An empty feed is more likely a fault than every job closing at once.
            print(f"{company}: feed is empty, leaving its rows unchanged")
            failed.append(company)
            continue
        merge(rows, company, records, today)

    save_rows(path, rows)
    open_count = sum(1 for r in rows.values() if not r["closed_date"])
    print(f"{today}: {open_count} open, {len(rows) - open_count} closed")
    return failed


if __name__ == "__main__":
    raise SystemExit(1 if len(run()) == len(COMPANIES) else 0)
