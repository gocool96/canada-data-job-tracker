#!/usr/bin/env bash
# Run once a day by cron. Commits only when the data changed.
set -euo pipefail
cd "$(dirname "$0")/.."

date -u "+--- %Y-%m-%d %H:%M UTC"
git pull --quiet --rebase
python3 -B -m jobtracker.daily

git add data/postings.csv
if git diff --cached --quiet; then
    echo "no change, nothing to commit"
else
    git commit --quiet -m "Data: job postings update $(date -u +%F)"
    git push --quiet
    echo "pushed"
fi
