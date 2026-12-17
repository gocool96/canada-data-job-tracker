"""Helpers shared by the job feeds."""

import json
import re
import urllib.request

# Greenhouse gives no country field, so the location text is all we have.
CANADA_WORDS = re.compile(
    r"\b(canada|toronto|vancouver|montr[eé]al|ottawa|calgary|edmonton|"
    r"waterloo|kitchener|mississauga|ontario|british columbia|alberta|qu[eé]bec)\b",
    re.IGNORECASE,
)
# Places in the United States that share a name with a Canadian one.
US_LOOKALIKES = re.compile(r"vancouver, wa\b|ontario, ca\b", re.IGNORECASE)


def fetch_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "job-tracker"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def is_canada(location):
    return bool(CANADA_WORDS.search(US_LOOKALIKES.sub("", location)))
