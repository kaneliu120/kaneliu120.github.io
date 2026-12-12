#!/usr/bin/env python3
"""Internal link check over a built Jekyll site: every same-site href/src must resolve to a file, and every #fragment to an id. usage: linkcheck.py <site-dir>"""
import os, re, sys, json, html
from urllib.parse import urlparse, unquote
S = sys.argv[1]; BASE = "kaneliu120.github.io"
files = {}
for d, _, fs in os.walk(S):
    for f in fs: files[os.path.relpath(os.path.join(d, f), S)] = os.path.join(d, f)
ids = {}
def target(path):
    p = unquote(path).lstrip("/")
    for c in (p, p.rstrip("/") + "/index.html", p + ".html", (p + "index.html") if p.endswith("/") or p == "" else None):
        if c is not None and c in files: return c
    return None
def getids(rel):
    if rel not in ids: ids[rel] = set(re.findall(r'\sid="([^"]+)"', open(files[rel], errors="replace").read()))
    return ids[rel]
broken = []; n = 0; frag_bad = []
for rel, fp in files.items():
    if not rel.endswith(".html"): continue
    t = open(fp, errors="replace").read()
    t = re.sub(r"<pre>.*?</pre>|<code>.*?</code>", "", t, flags=re.S)
    for u in re.findall(r'(?:href|src)="([^"]+)"', t):
        u = html.unescape(u); pu = urlparse(u)
        if pu.scheme in ("mailto", "javascript", "data", "tel"): continue
        if pu.netloc and pu.netloc != BASE: continue
        if pu.scheme and pu.scheme not in ("http", "https"): continue
        n += 1
        if not pu.path and not pu.netloc:
            if pu.fragment and pu.fragment not in getids(rel): frag_bad.append((rel, u))
            continue
        path = pu.path if pu.path.startswith("/") else "/" + os.path.normpath(os.path.join(os.path.dirname(rel), pu.path))
        tg = target(path)
        if not tg: broken.append((rel, u)); continue
        if pu.fragment and tg.endswith(".html") and pu.fragment not in getids(tg): frag_bad.append((rel, u))
print(json.dumps({"htmlFiles": sum(1 for r in files if r.endswith(".html")), "internalLinks": n, "broken": len(broken), "brokenSample": broken[:40], "badFragments": len(frag_bad), "fragSample": frag_bad[:40]}))
