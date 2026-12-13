#!/usr/bin/env python3
"""Launch checklist P2: every internal link, #anchor and file in site/dist resolves, and
every outside link answers. Usage: python3 scripts/check-links.py [--no-external]"""
import html, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlsplit, unquote

dist = os.path.join(os.path.dirname(__file__), "..", "site", "dist")
redirects = {l.split()[0] for l in open(os.path.join(dist, "_redirects")) if l.strip() and not l.startswith("#")}
pages, ids = {}, {}
for root, _, files in os.walk(dist):
    for f in files:
        if f.endswith(".html"):
            p = os.path.join(root, f)
            route = "/" + os.path.relpath(p, dist).replace(os.sep, "/")
            route = route[: -len("index.html")] if route.endswith("index.html") else route
            text = open(p, encoding="utf-8").read()
            pages[route] = text
            ids[route] = set(re.findall(r'\sid="([^"]+)"', text))

def target(path):
    if path in pages or path in redirects:
        return path
    f = os.path.join(dist, unquote(path).lstrip("/"))
    if os.path.isfile(f):
        return path
    if os.path.isdir(f) and (path + "/") in pages:
        return path + "/"
    return None

broken, external = [], {}
for route, text in pages.items():
    for attr, raw in re.findall(r'\s(href|src)="([^"]*)"', text):
        url = html.unescape(raw)
        if url.startswith(("mailto:", "data:", "javascript:")) or not url:
            continue
        absu = urljoin("https://equitylanguagecommons.org" + route, url)
        s = urlsplit(absu)
        if s.netloc != "equitylanguagecommons.org":
            external.setdefault(absu.split("#")[0], route)
            continue
        t = target(s.path)
        if t is None:
            broken.append(f"{route}: {url} (no such page or file)")
        elif s.fragment and t in ids and s.fragment not in ids[t]:
            broken.append(f"{route}: {url} (no #{s.fragment} on {t})")
print(f"internal: {len(pages)} pages checked, {len(broken)} broken")
for b in broken:
    print("BROKEN", b)

bad = []
if "--no-external" not in sys.argv:
    def check(url):
        for method in ("HEAD", "GET"):
            try:
                req = urllib.request.Request(url, method=method, headers={"User-Agent": "Mozilla/5.0 (elc-link-check)"})
                with urllib.request.urlopen(req, timeout=25) as r:
                    return url, r.status
            except urllib.error.HTTPError as e:
                code = e.code
            except Exception as e:
                code = type(e).__name__
        return url, code
    with ThreadPoolExecutor(12) as pool:
        for url, code in pool.map(check, sorted(external)):
            if code != 200:
                bad.append((url, code))
    print(f"external: {len(external)} URLs checked, {len(bad)} not 200")
    for url, code in bad:
        print("EXTERNAL", code, url, "(first seen on", external[url] + ")")
sys.exit(1 if broken else 0)
