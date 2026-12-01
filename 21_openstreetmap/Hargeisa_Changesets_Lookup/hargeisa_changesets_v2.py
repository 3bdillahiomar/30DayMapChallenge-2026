"""List OSM changesets in the Hargeisa box for each of the eight big days (version 2 of the script the user pasted: the same box, windows, columns and output; the changes are a retry when the OSM server answers 5xx
or times out, and windows of more than one day asked for one day at a time, because the server answered 503 'first byte timeout' to the first version).

Run:  python3 hargeisa_changesets_v2.py
Writes hargeisa_changesets.csv. Needs only the Python standard library.
"""
import csv
import datetime as dt
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

BBOX = "43.95,9.45,44.17,9.66"  # west,south,east,north
UA = "hargeisa-30daymapchallenge/1.0 (personal map project)"

# (label, first day, last day), both inclusive
WINDOWS = [
    ("22 Aug 2011", "2011-08-22", "2011-08-22"),
    ("30 Nov 2015", "2015-11-30", "2015-11-30"),
    ("21 Apr 2016", "2016-04-21", "2016-04-21"),
    ("8 to 28 May 2018", "2018-05-08", "2018-05-28"),
    ("27 Dec 2021 to 1 Jan 2022", "2021-12-27", "2022-01-01"),
    ("23 Apr to 1 May 2024", "2024-04-23", "2024-05-01"),
    ("22 Dec 2025", "2025-12-22", "2025-12-22"),
    ("12 Apr 2026", "2026-04-12", "2026-04-12"),
]


def get(req, tries=6):
    wait = 5
    for k in range(tries):
        try:
            return urllib.request.urlopen(req, timeout=120).read()
        except Exception as e:
            code = getattr(e, "code", None)
            if k == tries - 1 or (code is not None and code < 500 and code != 429):
                raise
            print(f"  {type(e).__name__} {code}: waiting {wait} s", flush=True)
            time.sleep(wait); wait *= 2


def fetch_window(first, last):
    """One day at a time, joined; a changeset that spans days is kept once."""
    out, seen = [], set()
    d = dt.date.fromisoformat(first)
    while d <= dt.date.fromisoformat(last):
        for r in fetch(f"{d}T00:00:00Z", f"{d + dt.timedelta(days=1)}T00:00:00Z"):
            if r["changeset"] not in seen:
                seen.add(r["changeset"]); out.append(r)
        d += dt.timedelta(days=1); time.sleep(1)
    return out


def fetch(start, end):
    """All changesets in the box between start and end (ISO strings), newest first."""
    rows, seen = [], set()
    while True:
        q = urllib.parse.urlencode(
            {"bbox": BBOX, "time": f"{start},{end}", "limit": 100, "closed": "true"}
        )
        req = urllib.request.Request(
            f"https://api.openstreetmap.org/api/0.6/changesets?{q}",
            headers={"User-Agent": UA},
        )
        root = ET.fromstring(get(req))
        batch = root.findall("changeset")
        new = [c for c in batch if c.get("id") not in seen]
        if not new:
            break
        for c in new:
            seen.add(c.get("id"))
            tags = {t.get("k"): t.get("v") for t in c.findall("tag")}
            rows.append(
                {
                    "changeset": c.get("id"),
                    "user": c.get("user"),
                    "created_at": c.get("created_at"),
                    "changes_count": c.get("changes_count"),
                    "editor": tags.get("created_by", ""),
                    "comment": tags.get("comment", ""),
                    "source": tags.get("source", ""),
                    "imagery_used": tags.get("imagery_used", ""),
                    "hashtags": tags.get("hashtags", ""),
                }
            )
        if len(batch) < 100:
            break
        # page backwards: next request ends at the oldest created_at seen
        end = min(c.get("created_at") for c in batch)
        time.sleep(1)
    return rows


with open("hargeisa_changesets.csv", "w", newline="", encoding="utf-8") as f:
    w = None
    for label, first, last in WINDOWS:
        rows = fetch_window(first, last)
        print(f"{label}: {len(rows)} changesets")
        for r in rows:
            r["big_day"] = label
            if w is None:
                w = csv.DictWriter(f, fieldnames=["big_day"] + [k for k in r if k != "big_day"])
                w.writeheader()
            w.writerow(r)
        time.sleep(1)

print("Wrote hargeisa_changesets.csv. Sort by changes_count to find the main changeset(s) per day.")
