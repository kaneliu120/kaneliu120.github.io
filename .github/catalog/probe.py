#!/usr/bin/env python3
"""Probe every pay-per-call and MCP endpoint without paying: x402 and Agensi must answer 402, MCP 401.
Drops channels whose endpoint does not answer that way. usage: probe.py <workdir>  (manifest2.json -> manifest3.json)"""
import json, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
W = sys.argv[1]; D = f"{W}/data"
man = json.load(open(f"{D}/manifest2.json")); ag = json.load(open(f"{D}/ce/agensi.json"))["sites"]
def post(url):
    for i in range(3):
        try:
            req = urllib.request.Request(url, data=b"{}", method="POST", headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "opendata-catalog-check/1"})
            with urllib.request.urlopen(req, timeout=30) as r: return r.status
        except urllib.error.HTTPError as e:
            if e.code in (401, 402, 404, 400): return e.code
            st = e.code
        except Exception: st = None
        time.sleep(2 * (i + 1))
    return st
jobs = []
for s in man["sites"]:
    ch = s["channels"]
    if "x402" in ch: jobs.append((s["slug"], "x402", ch["x402"]["endpointUrl"], 402))
    if "agensi" in ch:
        pe = (ag.get(s["slug"]) or {}).get("primaryEndpoint") or (ch.get("x402") or {}).get("primaryEndpoint")
        ch["agensi"]["endpointUrl"] = f"https://agensi.opendata.best/s/{s['slug']}/v1/{pe}"; ch["agensi"]["primaryEndpoint"] = pe
        jobs.append((s["slug"], "agensi", ch["agensi"]["endpointUrl"], 402))
    if "mcp" in ch: jobs.append((s["slug"], "mcp", ch["mcp"]["mcpEndpoint"], 401))
with ThreadPoolExecutor(10) as ex: res = list(ex.map(lambda j: (j, post(j[2])), jobs))
by = {s["slug"]: s for s in man["sites"]}; bad = []
for (slug, c, url, want), st in res:
    if st != want:
        bad.append({"slug": slug, "channel": c, "url": url, "status": st, "expected": want}); by[slug]["channels"].pop(c, None)
man["endpointProbe"] = {"checked": len(jobs), "bad": bad, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
man["unreachable"] += bad
for k in ("mcp", "x402", "agensi"): man["counts"][k] = sum(1 for s in man["sites"] if k in s["channels"])
json.dump(man, open(f"{D}/manifest3.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({"checked": len(jobs), "bad": bad, "counts": man["counts"]}))
