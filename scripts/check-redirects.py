#!/usr/bin/env python3
"""Launch checklist rows P9 / L7: request every old URL in the redirect map and check it
gets the planned status and destination in one hop (and that a destination returns 200).
Usage: python3 scripts/check-redirects.py <base-url> [docs/launch-2026-12-13/redirect-map.csv]
Set CF_ACCESS_CLIENT_ID / CF_ACCESS_CLIENT_SECRET to test an Access-protected preview."""
import csv, os, sys, urllib.request
from urllib.parse import urljoin, urlsplit

base = sys.argv[1].rstrip("/")
path = sys.argv[2] if len(sys.argv) > 2 else "docs/launch-2026-12-13/redirect-map.csv"
headers = {"User-Agent": "elc-redirect-check/1.0"}
if os.environ.get("CF_ACCESS_CLIENT_ID"):
    headers["CF-Access-Client-Id"] = os.environ["CF_ACCESS_CLIENT_ID"]
    headers["CF-Access-Client-Secret"] = os.environ["CF_ACCESS_CLIENT_SECRET"]

class NoFollow(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None
opener = urllib.request.build_opener(NoFollow)

def get(url):
    try:
        r = opener.open(urllib.request.Request(url, headers=headers), timeout=30)
        return r.status, r.headers.get("location")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("location")

failures = 0
rows = list(csv.DictReader(open(path)))
for row in rows:
    status, loc = get(base + row["old_path"])
    want = int(row["status"])
    problem = None
    if status != want:
        problem = f"got {status} (Location {loc}), want {want}"
    elif row["destination"]:
        dest = urljoin(base + row["old_path"], loc or "")
        if urlsplit(dest).path + (("#" + urlsplit(dest).fragment) if urlsplit(dest).fragment else "") != row["destination"]:
            problem = f"Location {loc}, want {row['destination']}"
        else:
            final, floc = get(dest.split("#")[0])
            if final != 200:
                problem = f"destination returned {final} (Location {floc}): more than one hop"
    if problem:
        failures += 1
        print(f"FAIL {row['old_path']}: {problem}")
print(f"{'PASS' if not failures else 'FAIL'} {len(rows) - failures}/{len(rows)} redirect-map rows as planned against {base}")
sys.exit(1 if failures else 0)
