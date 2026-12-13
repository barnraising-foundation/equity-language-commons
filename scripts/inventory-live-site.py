#!/usr/bin/env python3
"""Inventory a live site for launch checklist row B4: every sitemap URL plus every
same-site link found by crawling, with status, title and description. Writes CSV to stdout.
Usage: python3 scripts/inventory-live-site.py https://equitylanguagecommons.org > out.csv"""
import csv, html, re, sys, urllib.request
from urllib.parse import urljoin, urlsplit

base = sys.argv[1].rstrip("/")
host = urlsplit(base).netloc
UA = {"User-Agent": "elc-launch-inventory/1.0"}

def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.headers.get("content-type", ""), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("content-type", ""), ""

def norm(url):
    s = urlsplit(url)
    return f"{s.scheme}://{s.netloc}{s.path or '/'}"

_, _, sm = fetch(base + "/sitemap.xml")
queue = [norm(u) for u in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sm)]
in_sitemap = set(queue)
queue.insert(0, base + "/")
seen, rows = set(), []
while queue:
    url = queue.pop(0)
    if url in seen:
        continue
    seen.add(url)
    status, ctype, body = fetch(url)
    title = desc = ""
    if "html" in ctype:
        m = re.search(r"<title>(.*?)</title>", body, re.S)
        title = html.unescape(m.group(1).strip()) if m else ""
        m = re.search(r'<meta name="description" content="([^"]*)"', body)
        desc = html.unescape(m.group(1)) if m else ""
        for href in re.findall(r'href="([^"#]+)', body):
            u = urljoin(url, html.unescape(href))
            s = urlsplit(u)
            if s.netloc == host and s.scheme.startswith("http") and not re.search(r"\.(css|js|png|svg|jpg|webp|mp4|vtt|woff2?|ico|json|sqlite|xml|txt|pdf)$", s.path):
                queue.append(norm(u))
    rows.append((urlsplit(url).path, status, "yes" if url in in_sitemap else "no", title, desc))
w = csv.writer(sys.stdout)
w.writerow(["path", "status", "in_sitemap", "title", "description"])
for r in sorted(rows):
    w.writerow(r)
