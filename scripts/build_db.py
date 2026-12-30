"""Build data/jobs.db from data/postings.csv: python scripts/build_db.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from jobtracker.db import DB_FILE, build  # noqa: E402

if __name__ == "__main__":
    conn = build(db_path=DB_FILE)
    for table in ("companies", "postings", "posting_cities", "skills", "posting_skills"):
        print("%-15s %d" % (table, conn.execute("SELECT COUNT(*) FROM " + table).fetchone()[0]))
