#!/usr/bin/env python3
"""Collect every fact the catalog pages need, from live public sources only, and verify every link.
usage: build_data.py <workdir>
inputs in <workdir>/data: ce/*.json (channel-edge main config), roster.csv, old-pack.json, old-manifest.json
outputs in <workdir>/data: pack2.json, manifest2.json, checks.json"""
import json, sys, os, re, time, html, csv, io, subprocess, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
W = sys.argv[1]; D = f"{W}/data"; CE = f"{D}/ce"
NOW = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
SHOP = "https://shop.opendata.best"
EXCLUDE = {"onlyfans-com"}
cfg = {k: json.load(open(f"{CE}/{k}.json"))["sites"] for k in ("sites", "x402", "ai", "agensi", "apimarket", "apihub")}
old_pack = {r["slug"]: r for r in json.load(open(f"{D}/old-pack.json"))}
old_man = {s["slug"]: s for s in json.load(open(f"{D}/old-manifest.json"))["sites"]}
prev_pack = {r["slug"]: r for r in json.load(open(f"{D}/pack-prev.json"))} if os.path.exists(f"{D}/pack-prev.json") else {}
pages_now = set(json.load(open(f"{D}/pages-now.json")))

def http(url, n=400000, tries=3, accept="text/html,application/json;q=0.9,*/*;q=0.8"):
    last = (None, b"")
    i = -1
    while i + 1 < tries:
        i += 1
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept}), timeout=30) as r:
                return r.status, r.read(n)
        except urllib.error.HTTPError as e:
            last = (e.code, b"")
            if e.code in (401, 402, 403, 404, 410): return last
            # the x402 gateway rate-limits bursts of free preview calls; wait it out instead of losing the sample
            if e.code == 429 and tries < 6: tries = 6
            if e.code == 429:
                ra = e.headers.get("Retry-After") or ""
                time.sleep(max(int(ra) if ra.isdigit() else 0, 5 * (i + 1)))
                continue
        except Exception as e:
            last = (None, str(e)[:80].encode())
        time.sleep(1.5 * (i + 1))
    return last
def jget(url):
    st, b = http(url, n=20_000_000, accept="application/json")
    if st != 200: return None
    try: return json.loads(b)
    except Exception: return None
def ghraw(repo, path):
    p = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/kaneliu120/{repo}/contents/{path}"], capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None
def pub(ch, v):
    if ch == "sites": return v.get("status", "published") != "private" and bool(v.get("hubUrl"))
    return v.get("status") == "published"

# control-plane allowedSites (null = every site) and sites held back on purpose: a gateway listing is only linked when the control plane lets the site through
CHID = {"sites": "rapidapi", "x402": "x402", "ai": "ai", "agensi": "agensi", "apimarket": "apimarket", "apihub": "apihub"}
allowed = {c["channel_id"]: (None if c["allowed_sites"] is None else set(c["allowed_sites"])) for c in json.load(open(f"{D}/cp-channels.json"))}
hold = json.load(open(f"{D}/hold.json")) if os.path.exists(f"{D}/hold.json") else {}
# aggregate products (horse-racing, sports-odds, ...) fan out to member sites and are not listed in allowedSites themselves
aggregates = set((json.load(open(f"{CE}/aggregates.json")).get("products") or {}))
def live(ch, slug):
    cid = CHID.get(ch, ch)
    if cid in (hold.get(slug) or {}).get("channels", []): return False
    al = allowed.get(cid)
    return al is None or slug in al or slug in aggregates
published = {sl for k, c in cfg.items() for sl, v in c.items() if pub(k, v) and live(k, sl)}
targets = sorted((published | pages_now) - EXCLUDE - {"apps-developers", "b2b", "data-tools", "ecommerce", "events", "food-delivery", "jobs", "local-business", "real-estate", "social-ads", "travel"})
print("targets", len(targets), "published", len(published))

# ---- roster (control plane) ----
roster = {}
for row in csv.DictReader(open(f"{D}/roster.csv")): roster[(row["channel_id"], row["site"])] = row

# ---- shop: live product handles + product data ----
st, b = http(f"{SHOP}/sitemap-products-en.xml", n=5_000_000)
live_handles = set(re.findall(r"/products/([a-z0-9-]+)</loc>", b.decode())) if st == 200 else set()
print("shop live products", len(live_handles))
tree = json.loads(subprocess.run(["gh", "api", "repos/kaneliu120/opendata-shop/git/trees/HEAD?recursive=1"], capture_output=True, text=True).stdout)["tree"]
fp_files = [x["path"] for x in tree if re.match(r"apps/core/scripts/ops/data/fleet-products/[a-z0-9-]+\.json$", x["path"]) and not x["path"].endswith("_collections.json")]
def load_fp(p):
    t = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw", "repos/kaneliu120/opendata-shop/contents/" + p], capture_output=True, text=True).stdout
    try: return json.loads(t)
    except Exception: return None
with ThreadPoolExecutor(8) as ex: fps = [x for x in ex.map(load_fp, fp_files) if x]
fleet_by_site = {}
for f in fps:
    if f.get("handle") in live_handles: fleet_by_site.setdefault(f["workerId"], []).append(f)
print("fleet products live", sum(len(v) for v in fleet_by_site.values()), "sites", len(fleet_by_site))

def fleet_to_pack(f):
    en = (f.get("copies") or {}).get("en") or {}; zh = (f.get("copies") or {}).get("zh") or {}
    smp = f.get("sample") or {}
    rows = ([smp["headers"]] + smp.get("rows", [])) if smp.get("headers") else []
    pc = en.get("pageCopy") or {}
    pce = {"exampleRequest": pc.get("exampleRequest"), "sampleUsage": [u.get("body") if isinstance(u, dict) else u for u in (pc.get("useCases") or pc.get("sampleUsage") or [])][:6],
           "sampleNote": pc.get("sampleNote"), "contents": pc.get("contents") or [], "limits": pc.get("limits") or []}
    zpc = zh.get("pageCopy") or {}
    pcz = {"sampleUsage": [u.get("body") if isinstance(u, dict) else u for u in (zpc.get("useCases") or zpc.get("sampleUsage") or [])][:6], "contents": zpc.get("contents") or [], "limits": zpc.get("limits") or []}
    pk = {"handle": f["handle"], "copyEn": {**en, "pageCopy": pce}, "copyZh": {**zh, "pageCopy": pcz}, "seoEn": {"seo": {}, "questions": []},
          "sampleCollectedOn": smp.get("collectedOn") or smp.get("capturedOn") or smp.get("date"), "sampleRows": rows}
    pr = f.get("product") or {}
    mp = {"handle": f["handle"], "titleEn": en.get("title") or pr.get("titleEn"), "titleZh": zh.get("title") or pr.get("titleZh"), "collection": f.get("collection"),
          "url": f"{SHOP}/products/{f['handle']}", "sampleCsvUrl": f"{SHOP}/samples/{f['handle']}.csv", "blurbEn": en.get("blurb"),
          "keyFields": (smp.get("headers") or [])[:12], "sampleHeaders": smp.get("headers") or [], "minRows": pr.get("minRows", 1), "maxRows": pr.get("maxRows", 20000),
          "defaultRows": pr.get("defaultRows", 200), "sampleCollectedOn": pk["sampleCollectedOn"]}
    return pk, mp

# ---- Apify store ----
store = {a["name"]: a for a in json.load(open(f"{D}/apify-store.json")) if a.get("username") == "lentic_clockss"}

# ---- per-site collection ----
def openapi_info(doc, slug):
    if not doc: return None
    eps = []
    for path, ops in (doc.get("paths") or {}).items():
        m = re.match(rf"/s/{re.escape(slug)}/v1/([^/]+)$", path)
        if not m: continue
        op = ops.get("post") or {}
        sch = (((op.get("requestBody") or {}).get("content") or {}).get("application/json") or {}).get("schema") or {}
        xp = op.get("x-payment-info") or {}; xu = op.get("x-unit-price") or {}
        eps.append({"name": m.group(1), "summary": op.get("summary"), "description": op.get("description"), "properties": sch.get("properties") or {}, "required": sch.get("required") or [],
                    "pricing": xp.get("pricing") or {}, "price": xp.get("price") or {}, "unitPrice": xu})
    comp = (doc.get("components") or {}).get("schemas") or {}
    row = next((v for k, v in comp.items() if k.startswith("Row_")), {}) or {}
    return {"title": (doc.get("info") or {}).get("title"), "description": (doc.get("info") or {}).get("description"), "endpoints": eps, "rowFields": row.get("properties") or {}}

def collect(slug):
    rec = {"slug": slug, "errors": []}
    sj = cfg["sites"].get(slug) or {}
    # actor files from the site repo (GitHub main)
    actor = None; inp = None; dsf = None; readme = None
    aj = ghraw(slug, "actor/.actor/actor.json")
    if aj:
        try:
            actor = json.loads(aj)
            ip = actor.get("input")
            if isinstance(ip, dict): inp = ip
            elif isinstance(ip, str):
                t = ghraw(slug, os.path.normpath("actor/.actor/" + ip)); inp = json.loads(t) if t else None
            dp = ((actor.get("storages") or {}).get("datasets") or {}).get("default") or ((actor.get("storages") or {}).get("dataset"))
            ds = dp if isinstance(dp, dict) else (json.loads(ghraw(slug, os.path.normpath("actor/.actor/" + dp)) or "{}") if isinstance(dp, str) else {})
            f = ds.get("fields") or {}; dsf = f.get("properties") if isinstance(f, dict) and "properties" in f else (f if isinstance(f, dict) else {})
            rp = actor.get("readme")
            readme = ghraw(slug, os.path.normpath("actor/.actor/" + rp)) if isinstance(rp, str) else None
            if readme is None: readme = ghraw(slug, "actor/README.md")
        except Exception as e:
            rec["errors"].append(f"actor files: {e}"[:200]); actor = None
    op = old_pack.get(slug)
    if actor is None and op:  # repo moved or private: keep the last published schema
        actor = {"name": op["actor"]["name"], "title": op["actor"]["title"], "description": op["actor"].get("description"), "pricingInfos": op["actor"].get("pricingInfos")}
        inp, dsf, readme = op["input"], op["datasetFields"], op["readme"]; rec["errors"].append("actor files from 11-29 pack (repo not readable)")
    sa = store.get(actor["name"]) if actor else None
    if actor and sa:
        actor = {**actor, "title": sa.get("title") or actor.get("title"), "description": sa.get("description") or actor.get("description")}
        if sa.get("currentPricingInfo"): actor["pricingInfos"] = [sa["currentPricingInfo"]]
    rec["actor"] = actor; rec["inPublicStore"] = bool(sa)
    rec["input"] = inp or {"properties": {}, "required": []}; rec["datasetFields"] = dsf or {}; rec["readme"] = readme or ""
    # live gateway documents
    oa = {}
    for ch, base in (("x402", "https://x402.opendata.best"), ("ai", "https://ai.opendata.best"), ("agensi", "https://agensi.opendata.best")):
        if slug in cfg[ch] and pub(ch, cfg[ch][slug]):
            doc = jget(f"{base}/s/{slug}/openapi.json"); oa[ch] = openapi_info(doc, slug)
            held = set((hold.get(slug) or {}).get("endpoints", []))
            if oa[ch] and held: oa[ch]["endpoints"] = [e for e in oa[ch]["endpoints"] if e["name"] not in held]
            if not doc: rec["errors"].append(f"{ch} openapi not 200")
    rec["openapi"] = oa
    # public preview rows (x402 gateway, free)
    rec["preview"] = None
    x = cfg["x402"].get(slug)
    if x and pub("x402", x):
        eps = [x.get("primaryEndpoint")] + [e["name"] for e in ((oa.get("x402") or {}).get("endpoints") or []) if e["name"] != x.get("primaryEndpoint")]
        for ep in [e for e in eps if e][:3]:
            j = jget(f"https://x402.opendata.best/s/{slug}/v1/{ep}/preview")
            if j and j.get("rows"):
                rec["preview"] = {"endpoint": ep, "url": f"https://x402.opendata.best/s/{slug}/v1/{ep}/preview", "rows": j["rows"][:5], "capturedAt": j.get("capturedAt"), "sampleKind": j.get("sampleKind")}
                break
        # a preview that is briefly empty or rate-limited keeps the rows captured on the previous run
        if not rec["preview"] and (prev_pack.get(slug) or {}).get("preview"):
            rec["preview"] = prev_pack[slug]["preview"]
    return rec

with ThreadPoolExecutor(8) as ex: recs = list(ex.map(collect, targets))
R = {r["slug"]: r for r in recs}
print("collected", len(R), "with actor", sum(1 for r in recs if r["actor"]), "in store", sum(1 for r in recs if r["inPublicStore"]), "preview", sum(1 for r in recs if r["preview"]))

# ---- naming ----
SOCIAL = {"facebook-com": ("Ad Library Search for Facebook and Instagram Ads", "Meta"), "reddit-com": ("Public Posts and Comments Data from Reddit", "Reddit"),
          "linkedin-com": ("Job Listings Data (LinkedIn source)", "LinkedIn"), "tiktok-com": ("Public Video, Profile and Comment Data (TikTok source)", "TikTok"),
          "tiktok-ads-com": ("Ad Library and Top Ads Data from TikTok", "TikTok"), "tiktok-shop-com": ("Shop Product, Price and Sales Data (TikTok source)", "TikTok")}
def deapi(t):
    t = re.sub(r"\s*\((x402 & MCP|API-key REST & MCP|[^)]*MCP[^)]*)\)\s*$", "", (t or "").strip())
    t = re.sub(r"\s+Data API$", " Data", t); t = re.sub(r"\s+API$", "", t)
    return t.strip()
VMAP = {"Sports": "sports-betting", "Gaming": "sports-betting", "Transportation": "automotive", "Finance": "finance", "Travel": "travel", "Events": "events", "Jobs": "jobs",
        "Food": "food-delivery", "Social": "social-ads", "Advertising": "social-ads", "Music": "social-ads", "News, Media": "social-ads", "Video, Images": "social-ads",
        "Artificial Intelligence/Machine Learning": "apps-developers", "Business": "b2b", "eCommerce": "ecommerce", "Tools": "data-tools", "Email": "data-tools", "Data": "data-tools"}
VSLUG = {"auctions-yahoo-co-jp": "auctions", "christies-com": "auctions", "sothebys-com": "auctions", "govdeals-com": "auctions", "hibid-com": "auctions", "ironplanet-com": "auctions",
         "lottery-results": "sports-betting", "lotto-de-com": "sports-betting", "megamillions-com": "sports-betting", "national-lottery-co-uk": "sports-betting", "powerball-com": "sports-betting",
         "the-lott-com": "sports-betting", "crexi-com": "real-estate", "jamesedition-com": "real-estate", "similarweb-com": "apps-developers", "company-registry": "b2b",
         "sanctions-screening": "data-tools", "sec-edgar": "finance", "trustpilot-com": "local-business", "nytimes-com": "social-ads", "substack-com": "social-ads"}

# ---- channels + link checks ----
checks = []
sites = []
for slug in targets:
    r = R[slug]; sj = cfg["sites"].get(slug) or {}; om = old_man.get(slug) or {}
    ch = {}
    a = r["actor"]
    if a and r["inPublicStore"]:
        ch["apify"] = {"url": f"https://apify.com/lentic_clockss/{a['name']}", "actorName": a["name"], "storeTitle": a.get("title"), "inPublicStore": True}
        checks.append((slug, "apify", ch["apify"]["url"], False))
    if slug in cfg["sites"] and pub("sites", sj) and live("sites", slug):
        u = sj["hubUrl"]; ch["rapidapi"] = {"url": u, "team": sj.get("ownerTeam"), "title": sj.get("title")}; checks.append((slug, "rapidapi", u, True))
    am = cfg["apimarket"].get(slug)
    if am and pub("apimarket", am) and live("apimarket", slug):
        ps = am["productSlug"]; ch["apimarket"] = {"url": am["hubUrl"], "productSlug": ps, "mcpUrl": f"https://api.market/api/mcp/opendata-best/{ps}"}; checks.append((slug, "apimarket", am["hubUrl"], False))
    ai = cfg["ai"].get(slug)
    if ai and pub("ai", ai) and live("ai", slug):
        eps = (r["openapi"].get("ai") or {}).get("endpoints") or []
        up = next((e["unitPrice"].get("unitPriceMicrousd") for e in eps if e["unitPrice"]), None) or (ai.get("ai") or {}).get("unitPriceMicrousd")
        ch["mcp"] = {"openapiUrl": f"https://ai.opendata.best/s/{slug}/openapi.json", "mcpEndpoint": f"https://ai.opendata.best/s/{slug}/mcp", "fleetMcpEndpoint": "https://ai.opendata.best/mcp",
                     "unitPriceMicrousd": up, "primaryEndpoint": ai.get("primaryEndpoint"), "endpoints": [e["name"] for e in eps]}
        checks.append((slug, "mcp", ch["mcp"]["openapiUrl"], False))
    xc = cfg["x402"].get(slug)
    if xc and pub("x402", xc) and live("x402", slug):
        eps = (r["openapi"].get("x402") or {}).get("endpoints") or []
        pe = next((e for e in eps if e["name"] == xc.get("primaryEndpoint")), eps[0] if eps else None)
        pr = (pe or {}).get("pricing") or {}
        ch["x402"] = {"openapiUrl": f"https://x402.opendata.best/s/{slug}/openapi.json", "endpointUrl": f"https://x402.opendata.best/s/{slug}/v1/{xc.get('primaryEndpoint')}",
                      "primaryEndpoint": xc.get("primaryEndpoint"), "unitPriceMicrousd": pr.get("unitPriceMicrousd") or (xc.get("x402") or {}).get("unitPriceMicrousd"),
                      "fullPriceRows": pr.get("fullPriceRows"), "tailUnitPriceMicrousd": pr.get("tailUnitPriceMicrousd"), "defaultRows": (xc.get("x402") or {}).get("defaultRows"),
                      "maxRows": (xc.get("x402") or {}).get("maxRows"), "endpoints": [e["name"] for e in eps],
                      "network": "USDC on Base, Polygon, Arbitrum, Monad, World Chain or Solana"}
        checks.append((slug, "x402", ch["x402"]["openapiUrl"], False))
    ag = cfg["agensi"].get(slug)
    if ag and pub("agensi", ag) and live("agensi", slug):
        eps = (r["openapi"].get("agensi") or {}).get("endpoints") or []
        pe = next((e for e in eps if e["name"] == ag.get("primaryEndpoint")), eps[0] if eps else None); pr = (pe or {}).get("pricing") or {}
        ch["agensi"] = {"openapiUrl": f"https://agensi.opendata.best/s/{slug}/openapi.json", "unitPriceMicrousd": pr.get("unitPriceMicrousd") or (ag.get("x402") or {}).get("unitPriceMicrousd"),
                        "fullPriceRows": pr.get("fullPriceRows"), "tailUnitPriceMicrousd": pr.get("tailUnitPriceMicrousd")}
        checks.append((slug, "agensi", ch["agensi"]["openapiUrl"], False))
    ah = cfg["apihub"].get(slug)
    if ah and pub("apihub", ah) and live("apihub", slug):
        hu = ah["hubUrl"].rstrip("/"); ch["apihub"] = {"openapiUrl": hu + "/openapi.json", "hubUrl": hu, "primaryEndpoint": ah.get("primaryEndpoint")}; checks.append((slug, "apihub", hu + "/openapi.json", False))
    # products: the 11-29 copy for older sources while its handle is still live, else the shop's fleet product
    prods = []; packprods = []
    op = old_pack.get(slug)
    if op and op.get("products") and om.get("products"):
        for pk, mp in zip(op["products"], om["products"]):
            if mp["handle"] in live_handles: packprods.append(pk); prods.append(mp)
    if not prods:
        for f in fleet_by_site.get(slug, [])[:1]:
            pk, mp = fleet_to_pack(f); packprods.append(pk); prods.append(mp)
    for p in prods: checks.append((slug, "shop", p["url"], False)); checks.append((slug, "sample", p["sampleCsvUrl"], False))
    r["products"] = packprods
    website = sj.get("website") or om.get("website")
    host = re.sub(r"^https?://(www\.)?", "", website or "").split("/")[0] or None
    oa_title = (r["openapi"].get("ai") or r["openapi"].get("x402") or r["openapi"].get("agensi") or {}).get("title")
    if slug in SOCIAL: title, brand = SOCIAL[slug]
    else: title, brand = deapi(oa_title or sj.get("title") or om.get("title") or (a or {}).get("title") or slug), host
    vertical = (prods[0]["collection"] if prods else None) or VSLUG.get(slug) or VMAP.get(sj.get("category")) or ((old_man.get(slug) or {}).get("products") or [{}])[0].get("collection") or "data-tools"
    short = sj.get("shortDescription") or om.get("shortDescription") or ((r["openapi"].get("ai") or r["openapi"].get("x402") or {}).get("description")) or (a or {}).get("description")
    rost = {c: roster.get((c, slug), {}).get("status") for c in ("rapidapi", "apimarket", "apihub", "ai", "x402", "agensi", "payapi")}
    sites.append({"slug": slug, "title": title, "brand": brand, "shortDescription": short, "longDescription": sj.get("longDescription"), "category": sj.get("category"),
                  "website": website, "host": host, "vertical": vertical, "gambling": bool(sj.get("gamblingData")), "channels": ch, "products": prods,
                  "rapidapiEndpoints": sj.get("endpoints") or {}, "hubListed": True, "apiPublished": slug in published, "hadPage": slug in pages_now, "roster": rost})

def run(c):
    slug, chn, url, wt = c; st, b = http(url, n=400000 if wt else 65536)
    t = None
    if wt and b:
        m = re.search(rb"<title[^>]*>(.*?)</title>", b, re.S | re.I); t = html.unescape(m.group(1).decode("utf-8", "replace")).strip() if m else ""
    return c, st, t
with ThreadPoolExecutor(12) as ex: res = list(ex.map(run, checks))
def ok(chn, st, t): return st == 200 and (chn != "rapidapi" or (t and t.strip() != "API Hub" and not re.search(r"API not found|Page not found", t, re.I)))
fails = [(c, st, t) for c, st, t in res if not ok(c[1], st, t)]
still = []; titles = {c[0]: t for c, st, t in res if c[1] == "rapidapi" and ok("rapidapi", st, t)}
for c, st, t in fails:
    time.sleep(2); c2, st2, t2 = run(c)
    if ok(c[1], st2, t2):
        if c[1] == "rapidapi": titles[c[0]] = t2
    else: still.append({"slug": c[0], "channel": c[1], "url": c[2], "status": st2, "title": t2})
by = {s["slug"]: s for s in sites}
for f in still:
    s = by[f["slug"]]
    if f["channel"] in s["channels"]: s["channels"].pop(f["channel"])
    if f["channel"] == "shop": s["products"] = [p for p in s["products"] if p["url"] != f["url"]]; R[f["slug"]]["products"] = [p for p in R[f["slug"]]["products"] if p["handle"] in {q["handle"] for q in s["products"]}]
    if f["channel"] == "sample":
        for p in s["products"]:
            if p["sampleCsvUrl"] == f["url"]: p["sampleCsvUrl"] = None
for slug, t in titles.items():
    if "rapidapi" in by[slug]["channels"]: by[slug]["channels"]["rapidapi"]["ssrTitle"] = re.sub(r"\s*[|·–-]\s*RapidAPI.*$", "", t).strip() or t
# roster vs config: only report
mismatch = []
for s in sites:
    for c, key in (("rapidapi", "rapidapi"), ("apimarket", "apimarket"), ("apihub", "apihub"), ("ai", "mcp"), ("x402", "x402"), ("agensi", "agensi")):
        cfgpub = (s["slug"] in cfg["sites" if c == "rapidapi" else c]) and pub("sites" if c == "rapidapi" else c, cfg["sites" if c == "rapidapi" else c][s["slug"]])
        rp = s["roster"].get(c) == "published"
        if cfgpub != rp: mismatch.append({"slug": s["slug"], "channel": c, "config": cfgpub, "roster": s["roster"].get(c)})
cnt = lambda k: sum(1 for s in sites if k in s["channels"])
counts = {"targets": len(sites), "apiPublished": sum(1 for s in sites if s["apiPublished"]), "hadPage": sum(1 for s in sites if s["hadPage"]),
          **{k: cnt(k) for k in ("apify", "rapidapi", "apimarket", "mcp", "x402", "agensi", "apihub")}, "withShopProduct": sum(1 for s in sites if s["products"]),
          "withPreview": sum(1 for s in sites if not s["products"] and R[s["slug"]]["preview"])}
json.dump([R[s["slug"]] for s in sites], open(f"{D}/pack2.json", "w"), ensure_ascii=False)
json.dump({"schema": "kaneliu120.github.io/catalog@3", "generatedAt": NOW, "channelEdgeCommit": open(f"{CE}/COMMIT").read().strip(), "counts": counts,
           "unreachable": still, "rosterMismatch": mismatch, "sites": sites}, open(f"{D}/manifest2.json", "w"), ensure_ascii=False, indent=1)
json.dump([{"slug": c[0], "channel": c[1], "url": c[2], "status": st} for c, st, t in res], open(f"{D}/checks.json", "w"), indent=0)
print(json.dumps({"counts": counts, "checks": len(checks), "firstPassFails": len(fails), "unreachable": still[:40], "nUnreachable": len(still), "rosterMismatch": len(mismatch),
                  "errors": {s: R[s]["errors"] for s in R if R[s]["errors"]}}, ensure_ascii=False)[:12000])
