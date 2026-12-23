#!/usr/bin/env python3
"""Generate /datasets/<slug>/ specification pages for every source on an API channel or with an existing page.
usage: cat_detail.py <pack2.json> <manifest2.json> <github.io repo> <out-dir for models.json>"""
import json, sys, os, re, html, csv, io
from samplefilter import POSITION_COL, clean
PACK, MAN, GIO, OUTD = sys.argv[1:5]
P = {r["slug"]: r for r in json.load(open(PACK))}
man = json.load(open(MAN))
TODAY = os.environ.get("OD_TODAY", "2026-12-12")  # channel links and prices were checked on this date
SAMPLES = os.environ.get("OD_SAMPLES", TODAY)  # the shop samples and texts were read on this date
HERE = os.path.dirname(os.path.abspath(__file__))
N8N_CAT = set(re.findall(r'^\t"([a-z0-9-]+)": \{', open(os.path.join(HERE, "OpenDataCatalog.catalog.ts")).read(), re.M))
WIKI_ALL = "https://kaneliu120.github.io/wiki/apify-actors/"
BASE = "https://kaneliu120.github.io"
GH = "https://github.com/kaneliu120/kaneliu120/blob/main"
HFR = "https://huggingface.co/datasets/kane120/opendata-best-public-samples"
SHOP = "https://shop.opendata.best"
MCP_URL = "https://ai.opendata.best/mcp"
KEY = "Bearer odk_YOUR_KEY"
E = lambda s: html.escape(str("" if s is None else s), quote=True)
BRAND = re.compile(r"\bCursor\b")
VERT = {
 "real-estate": ("Real estate", "房产"), "ecommerce": ("E-commerce", "电商"), "social-ads": ("Social media & ads", "社媒与广告"),
 "food-delivery": ("Food delivery", "外卖"), "travel": ("Travel", "旅游出行"), "local-business": ("Local business", "本地商家"),
 "b2b": ("B2B & suppliers", "B2B 与供应商"), "jobs": ("Jobs & talent", "招聘"), "events": ("Events & tickets", "演出票务"),
 "apps-developers": ("Apps & developers", "应用与开发者"), "finance": ("Finance & markets", "金融与市场"), "automotive": ("Cars & vehicles", "汽车"),
 "auctions": ("Auctions", "拍卖"), "sports-betting": ("Sports betting & lottery", "体育赛事、赔率与彩票"), "data-tools": ("Data quality & web tools", "数据质量与网页工具")}
SOCIAL = {"Meta", "Reddit", "LinkedIn", "TikTok"}
CHN = {"shop": "OpenData Shop 网店", "apify": "Apify", "mcp": "MCP 服务器", "x402": "x402 按次付费", "agensi": "Agensi", "rapidapi": "RapidAPI", "apimarket": "API.market", "apihub": "APIHub.io"}
def not_aff(s):
    b = s.get("brand")
    return (f"Independent data service by OpenData Shop. Not affiliated with or endorsed by {b}." if b else
            "Independent data service by OpenData Shop. Not affiliated with or endorsed by any of the source websites.")
def not_aff_zh(s):
    b = s.get("brand")
    return f"本服务是 OpenData Shop 的独立数据服务，与 {b} 没有隶属或背书关系。" if b else "本服务是 OpenData Shop 的独立数据服务，与各数据来源网站没有隶属或背书关系。"
GAMB = re.compile(r"\s*Public data only; not a gambling operator; no wagering; not betting advice\. 21\+\.\s*")
def nogamb(t): return GAMB.sub(" ", t).strip() if isinstance(t, str) else t
def cell(v):
    if v is None: return ""
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
def price_x(c):
    """Per-row price text for an x402-style quote: full price for the first rows of a call, then the tail price."""
    u = c.get("unitPriceMicrousd")
    if not u: return None
    t = money(u / 1e6) + " per row"
    if c.get("fullPriceRows") and c.get("tailUnitPriceMicrousd") and c["tailUnitPriceMicrousd"] != u:
        t += f" for the first {c['fullPriceRows']} rows of a call, then {money(c['tailUnitPriceMicrousd'] / 1e6)} per row"
    return t
ORDER = list(VERT)
URLS = set()
def U(u): URLS.add(u); return u

# ---------- README parsing ----------
def sections(md):
    out = {}; cur = None; buf = []
    for line in md.split("\n"):
        if line.startswith("## "):
            if cur: out[cur] = "\n".join(buf).strip()
            cur = line[3:].strip(); buf = []
        elif cur is not None: buf.append(line)
    if cur: out[cur] = "\n".join(buf).strip()
    return out
def pick(secs, pat):
    for k, v in secs.items():
        if re.match(pat, k, re.I): return k, v
    return None, ""
def subsections(body):
    out = []; cur = None; buf = []
    for line in body.split("\n"):
        if line.startswith("### "):
            if cur is not None or buf: out.append((cur, "\n".join(buf).strip()))
            cur = line[4:].strip(); buf = []
        else: buf.append(line)
    out.append((cur, "\n".join(buf).strip()))
    return [(h, b) for h, b in out if h or b]
LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
def strip_links(t): return LINK.sub(lambda m: "" if m.group(0).startswith("!") else m.group(1), t)
def clean_md(t):
    """README fragment -> markdown without links, images, html comments or brand mentions; headings shifted down one level."""
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    out = []; infence = False
    for line in t.split("\n"):
        if line.startswith("```"): infence = not infence; out.append(line); continue
        if infence: out.append(line); continue
        if BRAND.search(line): continue
        line = strip_links(line)
        if line.startswith("#### "): line = "##### " + line[5:]
        elif line.startswith("### "): line = "#### " + line[4:]
        out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()
def inline(t):
    codes = []
    def keep(m): codes.append(m.group(1)); return f"\x00{len(codes)-1}\x00"
    t = re.sub(r"`([^`]+)`", keep, strip_links(t))
    t = E(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    return re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{E(codes[int(m.group(1))])}</code>", t)
def md_html(t, h=3):
    """Small markdown renderer for README fragments (already passed through clean_md)."""
    L = t.split("\n"); i = 0; out = []; para = []
    def flush():
        if para: out.append("<p>" + inline(" ".join(para)) + "</p>"); para.clear()
    while i < len(L):
        ln = L[i]
        if ln.startswith("```"):
            flush(); j = i + 1; code = []
            while j < len(L) and not L[j].startswith("```"): code.append(L[j]); j += 1
            out.append("<pre><code>" + E("\n".join(code)) + "</code></pre>"); i = j + 1; continue
        m = re.match(r"^(#{4,6}) (.*)", ln)
        if m: flush(); lv = min(6, h + len(m.group(1)) - 4); out.append(f"<h{lv}>{inline(m.group(2))}</h{lv}>"); i += 1; continue
        if ln.strip().startswith("|"):
            flush(); rows = []
            while i < len(L) and L[i].strip().startswith("|"):
                cells = [c.strip() for c in L[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c): rows.append(cells)
                i += 1
            if rows:
                out.append('<div class="ds-scroll"><table class="ds-table"><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>" +
                           "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:]) + "</tbody></table></div>")
            continue
        m = re.match(r"^\s*([-*]|\d+\.) (.*)", ln)
        if m:
            flush(); tag = "ol" if m.group(1)[0].isdigit() else "ul"; items = []
            while i < len(L):
                m2 = re.match(r"^\s*([-*]|\d+\.) (.*)", L[i])
                if m2: items.append(m2.group(2)); i += 1
                elif L[i].startswith("  ") and L[i].strip() and items: items[-1] += " " + L[i].strip(); i += 1
                else: break
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
        if not ln.strip(): flush(); i += 1; continue
        para.append(ln.strip()); i += 1
    flush()
    return "\n".join(out)
def plain(t): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(str(t or "")))).strip()
def first_sentence(t):
    t = (t or "").strip(); m = re.match(r"(.+?[.!?。])(\s|$)", t); return m.group(1) if m else t
SAFE_TAGS = re.compile(r"</?(p|ul|ol|li|strong|em|b|i|br)\s*/?>", re.I)
def safe_html(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", h or "", flags=re.S | re.I)
    parts = re.split(r"(<[^>]+>)", h); out = []
    for p in parts:
        if p.startswith("<"):
            m = re.match(r"<(/?)(\w+)", p)
            if m and m.group(2).lower() in ("p", "ul", "ol", "li", "strong", "em", "b", "i", "br"): out.append(f"<{m.group(1)}{m.group(2).lower()}>")
        else: out.append(E(html.unescape(p)))
    return "".join(out)
def html_to_md(h):
    h = re.sub(r"</p>\s*", "\n\n", h or ""); h = re.sub(r"<li>", "\n- ", h); h = re.sub(r"<br\s*/?>", "\n", h)
    h = re.sub(r"</?(strong|b)>", "**", h)
    return re.sub(r"\n{3,}", "\n\n", html.unescape(re.sub(r"<[^>]+>", "", h))).strip()
def mdcell(v, n=None):
    s = re.sub(r"\s+", " ", str("" if v is None else v)).strip()
    if n and len(s) > n: s = s[: n - 1] + "…"
    return s.replace("|", "\\|")
def short(v, n):
    s = re.sub(r"\s+", " ", str("" if v is None else v)).strip()
    return s if len(s) <= n else s[: n - 1] + "…"

# ---------- model ----------
def jfmt(v): return json.dumps(v, ensure_ascii=False)
def tstr(t): return " | ".join(t) if isinstance(t, list) else (t or "")
def build(s):
    r = P[s["slug"]]; a = r.get("actor") or {}; secs = sections(r.get("readme") or ""); ch = s["channels"]
    p = s["products"][0] if s["products"] else None
    pk = r["products"][0] if r.get("products") else None
    ce = (pk or {}).get("copyEn") or {}; cz = (pk or {}).get("copyZh") or {}; se = ((pk or {}).get("seoEn") or {})
    pc = ce.get("pageCopy") or {}; pz = cz.get("pageCopy") or {}
    oa = r.get("openapi") or {}; oad = oa.get("ai") or oa.get("x402") or oa.get("agensi") or {}
    m = {"s": s, "r": r, "p": p, "pk": pk, "slug": s["slug"], "ch": ch}
    m["vertical"] = s["vertical"] if s["vertical"] in VERT else "data-tools"
    m["anchor"] = p["handle"] if p else s["slug"]
    m["title"] = s["title"] if (s.get("brand") in SOCIAL or not p) else (ce.get("title") or p["titleEn"])
    m["titleZh"] = None if s.get("brand") in SOCIAL else (cz.get("title") or (p["titleZh"] if p else None))
    m["subtitle"] = ce.get("subtitle") if ce.get("subtitle") not in (None, "None") else None
    m["host"] = s.get("host")
    m["lead"] = nogamb((se.get("seo") or {}).get("lead") or ce.get("blurb") or s.get("shortDescription") or a.get("description") or oad.get("description"))
    m["blurb"] = nogamb(ce.get("blurb") or a.get("description") or s.get("shortDescription")); m["blurbZh"] = cz.get("blurb")
    m["descHtml"] = safe_html(ce.get("descriptionHtml")); m["descZhMd"] = html_to_md(cz.get("descriptionHtml")); m["descZhHtml"] = safe_html(cz.get("descriptionHtml"))
    m["descMd"] = html_to_md(ce.get("descriptionHtml"))
    m["longMd"] = clean_md(re.sub(r"^## ", "### ", s.get("longDescription") or "", flags=re.M)) if not ce.get("descriptionHtml") else ""
    m["contents"] = pc.get("contents") or []; m["contentsZh"] = pz.get("contents") or []
    m["usage"] = [x for x in (pc.get("sampleUsage") or []) if x]; m["usageZh"] = [x for x in (pz.get("sampleUsage") or []) if x]
    m["limits"] = pc.get("limits") or []; m["limitsZh"] = pz.get("limits") or []
    m["sampleNote"] = pc.get("sampleNote"); m["exampleRequest"] = pc.get("exampleRequest")
    m["shopQ"] = [(q["q"], q["a"]) for q in (se.get("questions") or []) if not BRAND.search(q["q"] + q["a"])]
    for key, pat in [("whatDoes", r"^What does"), ("whatData", r"^What data can you"), ("howTo", r"^How to (scrape|use)"),
                     ("why", r"^Why use"), ("cost", r"^How much does it cost"), ("timeout", r"^What happens when the run timeout"),
                     ("faq", r"^FAQ"), ("lim", r"^Limitations"), ("fill", r"^What to fill in"), ("outex", r"^Output example")]:
        k, v = pick(secs, pat); m[key] = v; m[key + "H"] = k
    m["readmeFaq"] = [(h, clean_md(b)) for h, b in subsections(m["faq"]) if h and not BRAND.search(h + b)]
    m["modesFromReadme"] = [h for h, _ in subsections(m["howTo"]) if h]
    # inputs: the Actor input schema; sources without an Actor use the gateway request schema
    props = (r.get("input") or {}).get("properties") or {}; req = set((r.get("input") or {}).get("required") or [])
    m["inputSource"] = "actor"
    if not props:
        m["inputSource"] = "gateway"; props = {}; req = set()
        for e in oad.get("endpoints") or []:
            for k, v in e["properties"].items(): props.setdefault(k, v)
            if not req: req = set(e.get("required") or [])
    m["props"] = props
    m["inputs"] = [(k, v, k in req) for k, v in props.items() if v.get("editor") != "hidden"]
    m["endpoints"] = [(e["name"], re.sub(r"^[^:]*\bAPI:\s*", "", e.get("summary") or ""), plain(e.get("description"))) for e in (oad.get("endpoints") or []) if e["name"] != "health"]
    modes = []
    if "mode" in props and props["mode"].get("enum"):
        en = props["mode"]["enum"]; tt = props["mode"].get("enumTitles") or en
        modes = [f"{t} (`{e}`)" if t != e else f"`{e}`" for e, t in zip(en, tt)]
    m["modes"] = modes or [f"{h}" for h in m["modesFromReadme"]] or [f"`{e[0]}`" for e in m["endpoints"] if len(m["endpoints"]) > 1]
    markets = []
    for key in ("market", "country", "countryCode", "site", "marketplace", "region", "domain", "store", "locale", "language"):
        v = props.get(key)
        if v and v.get("enum") and len(v["enum"]) > 1:
            markets = [str(t) for t in (v.get("enumTitles") or v["enum"]) if str(t) != "auto"]; m["marketKey"] = key; break
    m["markets"] = markets
    ex = []
    for body in (m["fill"], m["howTo"]):
        for line_h, b in subsections(body):
            for blk in re.findall(r"```json\n(.*?)```", b, re.S):
                try: o = json.loads(blk)
                except Exception: continue
                if isinstance(o, dict) and o and set(o) <= set(props) | {"proxyConfiguration"}: ex.append((line_h or "Example input", o))
        if ex: break
    if not ex:
        for epn, ep in (s.get("rapidapiEndpoints") or {}).items():
            if isinstance(ep, dict) and ep.get("example"): ex.append((ep.get("summary") or f"Example input ({epn})", ep["example"])); break
    if not ex:
        o = {k: (v.get("prefill") if "prefill" in v else v.get("default")) for k, v, rq in m["inputs"] if ("prefill" in v or rq) and k != "proxyConfiguration"}
        o = {k: v for k, v in o.items() if v is not None}
        if "maxResults" in props: o["maxResults"] = 3
        ex.append(("Example input", o))
    m["examples"] = ex[:3]
    # outputs: dataset schema, else the gateway row schema, else the sample header
    df = r.get("datasetFields") or {}
    # rows come from the shop's own sample file only; a source without a shop product shows its dated gateway preview
    sh = (pk or {}).get("shopSample") or {}
    rows = p and pk and pk.get("sampleRows") or []
    m["shopSample"] = sh; m["people"] = bool(sh.get("people"))
    m["sampleKind"] = "shop" if sh.get("fileRows") else None
    if not p and r.get("preview"):
        pv = r["preview"]; hdr = []
        for row in pv["rows"]:
            for k in row:
                if k not in hdr: hdr.append(k)
        rows = [hdr] + [[cell(row.get(k)) for k in hdr] for row in pv["rows"]]
        if s.get("shopProductGone"):
            h2, r2, _, _ = clean(hdr, rows[1:]); rows = [h2] + r2
        m["sampleKind"] = "preview"; m["previewUrl"] = pv["url"]; m["previewOn"] = (pv.get("capturedAt") or "")[:10]
    m["sampleHeader"] = rows[0] if rows else []; m["roundedHere"] = bool(sh.get("private")) and any(POSITION_COL.search(c) and re.search(r"\d\.\d", v) for x in rows[1:6] for c, v in zip(rows[0], x)); m["sampleData"] = rows[1:6] if rows else []
    rf = oad.get("rowFields") or {}
    if df:
        m["outputs"] = [(k, tstr(v.get("type")), v.get("title") or "", plain(v.get("description")), v.get("enum")) for k, v in df.items()]
    elif rf:
        m["outputs"] = [(k, tstr(v.get("type")), v.get("title") or "", plain(v.get("description")), v.get("enum")) for k, v in rf.items()]
    else:
        keys = list(sh.get("cols") or m["sampleHeader"])
        if not keys:
            for blk in re.findall(r"```json\n(.*?)```", m["outex"], re.S):
                try:
                    o = json.loads(blk); o = o[0] if isinstance(o, list) and o else o
                    if isinstance(o, dict): keys = list(o.keys()); break
                except Exception: pass
        m["outputs"] = [(k, "", "", "", None) for k in keys]
    names = [o[0] for o in m["outputs"]]
    m["keyFields"] = [k for k in (p or {}).get("keyFields") or [] if sh.get("fileRows") or k in names] or names[:10]
    m["fileCols"] = sh.get("fileCols") or len(m["sampleHeader"]); m["fileRows"] = sh.get("fileRows") or len(m["sampleData"])
    m["collectedOn"] = (pk or {}).get("sampleCollectedOn") if m["sampleKind"] == "shop" else m.get("previewOn")
    # channels: only addresses that answered HTTP 200 when the data was collected
    links = []
    if p:
        h = p["handle"]
        links += [("OpenData Shop", "Order as CSV or Excel (English product page)", U(p["url"])),
                  ("OpenData Shop", "中文商品页", U(p["url"] + "?lang=zh"))]
        if p.get("sampleCsvUrl"): links += [("Free sample", "Download the sample CSV (no login)", U(p["sampleCsvUrl"]))]
    if m["sampleKind"] == "preview": links.append(("Free preview", "Preview rows from the x402 gateway (JSON, free)", U(m["previewUrl"])))
    if "mcp" in ch:
        links += [("Claude", "Connect Claude to the OpenData MCP server", U(f"{SHOP}/pages/ai#ai-client-claude")),
                  ("Gemini", "Connect Gemini CLI to the OpenData MCP server", U(f"{SHOP}/pages/ai#ai-client-gemini")),
                  ("MCP gateway", "OpenAPI description of this source's MCP tool and REST routes", U(ch["mcp"]["openapiUrl"]))]
    if "apify" in ch: links.append(("Apify Store", f"Apify Actor {ch['apify']['actorName']}", U(ch["apify"]["url"])))
    if "x402" in ch: links.append(("x402 (USDC)", "OpenAPI description, pay per row without an account", U(ch["x402"]["openapiUrl"])))
    if "agensi" in ch: links.append(("Agensi", "OpenAPI description of the Agensi listing gateway", U(ch["agensi"]["openapiUrl"])))
    if "rapidapi" in ch: links.append(("RapidAPI", f"RapidAPI listing ({ch['rapidapi']['team']} team)", U(ch["rapidapi"]["url"])))
    if "apimarket" in ch: links.append(("API.market", "API.market listing", U(ch["apimarket"]["url"])))
    if "apihub" in ch: links.append(("APIHub.io gateway", "OpenAPI 3.0 description of the APIHub.io gateway", U(ch["apihub"]["openapiUrl"])))
    if "apify" in ch:
        if s["slug"] in N8N_CAT: links.append(("n8n", f"n8n-nodes-opendata-actors (OpenData Catalog node, source {s['slug']})", U(N8N)))
        else: links.append(("n8n", "n8n-nodes-opendata-actors community node package", U(N8N)))
    links.append(("Wiki", "Encyclopedia article for this source", U(f"{BASE}/wiki/actors/{s['slug']}/")))
    m["links"] = links
    m["page"] = f"{BASE}/datasets/{s['slug']}/"
    m["actorId"] = f"lentic_clockss/{ch['apify']['actorName']}" if "apify" in ch else None
    m["actorTitle"] = a.get("title") if "apify" in ch else None
    m["mcpPrice"] = ch.get("mcp", {}).get("unitPriceMicrousd"); m["x402Price"] = ch.get("x402", {}).get("unitPriceMicrousd")
    pi = [x for x in (a.get("pricingInfos") or []) if x.get("pricingModel") == "PAY_PER_EVENT"] if "apify" in ch else []
    ev = (pi[-1].get("pricingPerEvent") or {}).get("actorChargeEvents", {}) if pi else {}
    m["apifyStart"] = (ev.get("apify-actor-start") or {}).get("eventPriceUsd")
    row = ev.get("apify-default-dataset-item") or next((v for k, v in ev.items() if k != "apify-actor-start"), None) or {}
    m["apifyRow"] = row.get("eventPriceUsd") or (row.get("eventTieredPricingUsd") or {}).get("FREE", {}).get("tieredEventPriceUsd")
    prim = None
    for k, v, rq in m["inputs"]:
        if k in ("mode", "proxyConfiguration", "cursor", "maxResults"): continue
        if v.get("type") in ("string", "array") and not v.get("enum"): prim = (k, v); break
    m["primary"] = prim
    return m

N8N = "https://www.npmjs.com/package/n8n-nodes-opendata-actors"
sites = [s for s in man["sites"] if s.get("hubListed")]
MODELS = {s["slug"]: build(s) for s in sites}
by_v = {v: sorted([m for m in MODELS.values() if m["vertical"] == v], key=lambda m: m["title"].lower()) for v in ORDER}

def faqs(m):
    f = list(m["shopQ"])
    for h, b in m["readmeFaq"]:
        if len(f) >= 12: break
        f.append((h, plain(md_html(b))))
    return f
def money(x):
    if x is None: return None
    t = f"{x:.4f}".rstrip("0").rstrip(".")
    return "$" + (t + "0" if re.fullmatch(r"\d+\.\d", t) else t)
def example_for_template(m):
    o = json.loads(json.dumps(m["examples"][0][1]))
    if m["primary"]:
        k, v = m["primary"]; t = v.get("title") or k
        o[k] = ["{{" + t + "}}"] if v.get("type") == "array" else "{{" + t + "}}"
    if "maxResults" in m["props"]: o["maxResults"] = o.get("maxResults", 10)
    return o
def src_name(m): return m["title"].split("|")[0].strip()
def prompts(m):
    src = src_name(m); req = m["exampleRequest"] or (m["examples"][0][0] + ": " + jfmt(m["examples"][0][1]))
    kf = ", ".join(m["keyFields"][:10])
    collect = (f"Use the OpenData MCP server to collect {src} data. Request: {req}. Return up to 20 rows "
               f"(one row per entity) as a table with these columns: {kf}. Tell me how many rows were delivered and what they cost before showing them.")
    tasks = " ".join(m["usage"][:3]) or "Summarise the main patterns in the data."
    ncols = m['fileCols'] or len(m['outputs'])
    analyse = (f"I attached a CSV export of {src} ({f'{ncols} columns, ' if ncols else ''}one row per entity). {tasks} "
               f"Use only the values in the file and point out empty columns instead of guessing." + (f" Note: {m['sampleNote']}" if m["sampleNote"] else ""))
    return collect, analyse
CLAUDE_CODE = f"claude mcp add --transport http opendata {MCP_URL}\n# then run /mcp in Claude Code and choose Authenticate\n\n# or with an API key\nclaude mcp add --transport http opendata {MCP_URL} --header \"Authorization: {KEY}\""
GEMINI_CLI = f"gemini mcp add --transport http opendata {MCP_URL}\n# then run /mcp auth opendata in Gemini CLI and approve access\n\n# or with an API key\ngemini mcp add --transport http --header \"Authorization: {KEY}\" opendata {MCP_URL}"
GEMINI_JSON = json.dumps({"mcpServers": {"opendata": {"httpUrl": MCP_URL, "headers": {"Authorization": KEY}}}}, indent=2)
CLAUDE_WEB = ["Open Customize > Connectors in Claude (web or desktop), choose + Add, then Add custom connector.",
              f"Name it OpenData and paste the server URL {MCP_URL}.",
              "Sign in with OAuth, or set Authentication to No sign in and add the header Authorization with the value Bearer odk_YOUR_KEY.",
              "In a chat, turn the connector on from the + menu under Connectors."]
NETWORKS = "USDC on Base, Polygon, Arbitrum, Monad, World Chain or Solana"
def gw_body(m):
    o = {k: v for k, v in m["examples"][0][1].items() if k in m["props"]} if m["inputSource"] == "gateway" else {}
    return o
def workflow(m):
    aid = m["actorId"]; tid = aid.replace("/", "~"); exi = m["examples"][0][1]; tmpl = example_for_template(m)
    curl = (f"curl -X POST \"https://api.apify.com/v2/acts/{tid}/run-sync-get-dataset-items?maxTotalChargeUsd=1\" \\\n"
            f"  -H \"Authorization: Bearer $APIFY_TOKEN\" -H \"Content-Type: application/json\" \\\n  -d '{json.dumps(exi, ensure_ascii=False)}'")
    clay = json.dumps({"actorId": aid, "input": tmpl}, ensure_ascii=False, indent=2)
    return curl, clay

# ---------- HTML ----------
HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/datasets.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<div class="page-shell">
<header class="site-header">
<div class="site-identity"><a class="brand" href="/">Kane Liu</a><p class="site-note">Public web data catalog</p></div>
<nav class="site-nav" aria-label="Primary"><a href="/">Articles</a><a href="/datasets/">Data catalog</a><a href="/wiki/">Wiki</a><a href="/en/">English Industry Library</a><a href="/zh/">中文行业库</a><a href="/profile/">GitHub README</a><a href="https://github.com/kaneliu120">GitHub</a></nav>
</header>
<main class="ds-detail">
"""
FOOT = """</main>
<footer class="ds-footer"><p>{aff} Maintained by Kane Liu (<a href="https://github.com/kaneliu120">GitHub</a>, <a href="https://www.linkedin.com/in/boliu2024/">LinkedIn</a>). Updated {today} from the live channel gateways, the shop catalog and the collector's published schemas; every link on this page returned HTTP 200 when it was generated, and every pay-per-call endpoint returned its unpaid answer (402 or 401).{samples}</p></footer>
</div>
</body>
</html>
"""
def ldj(o): return json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
def code(t, lang=""): return f'<pre><code{(" class=language-" + lang) if lang else ""}>{E(t)}</code></pre>'
def inputs_html(m):
    rows = []; sec = None
    for k, v, rq in m["inputs"]:
        if v.get("sectionCaption") and v["sectionCaption"] != sec:
            sec = v["sectionCaption"]; rows.append(f'<tr class="ds-sec"><th colspan="5">{E(sec)}</th></tr>')
        allowed = []
        if v.get("enum"):
            tt = v.get("enumTitles") or v["enum"]
            items = [f"<code>{E(e)}</code>" + (f" {E(t)}" if str(t) != str(e) else "") for e, t in zip(v["enum"], tt)]
            allowed.append(", ".join(items[:40]) + (f" … and {len(items)-40} more" if len(items) > 40 else ""))
        if (v.get("items") or {}).get("enum"):
            allowed.append("any of " + ", ".join(f"<code>{E(e)}</code>" for e in v["items"]["enum"][:40]))
        if "minimum" in v or "maximum" in v: allowed.append(f"{E(v.get('minimum', '…'))} to {E(v.get('maximum', '…'))}")
        dflt = []
        if "default" in v: dflt.append(f"default <code>{E(jfmt(v['default']))}</code>")
        if "prefill" in v: dflt.append(f"form prefill <code>{E(short(jfmt(v['prefill']), 80))}</code>")
        rows.append(f"<tr><td><code>{E(k)}</code>{' <strong>required</strong>' if rq else ''}</td><td>{E(v.get('title'))}</td><td>{E(tstr(v.get('type')))}{(' / ' + E(v.get('editor'))) if v.get('editor') else ''}</td>"
                    f"<td>{'<br>'.join(dflt) or '—'}{('<br>' + '<br>'.join(allowed)) if allowed else ''}</td><td>{E(plain(v.get('description')))}</td></tr>")
    return '<div class="ds-scroll"><table class="ds-table ds-params"><thead><tr><th>Parameter</th><th>Title</th><th>Type</th><th>Default and allowed values</th><th>What it does</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>"
EXAMPLE_NOTE = "The Example columns below only show what a value looks like. They are not collected data; collected rows are in the sample preview."
def nof(n, word): return f"{n:,} {word}" + ("" if n == 1 else "s")
def sample_text(m):
    """What the shown rows are, in numbers that match the shop's file."""
    sh, n = m["shopSample"], len(m["sampleData"]); when = f", collected {E(m['collectedOn'])}" if m["collectedOn"] else ""
    dl = f' <a href="{E(m["p"]["sampleCsvUrl"])}">Download the full sample CSV</a>.'
    if m["people"]:
        return f"The free sample file has {nof(m['fileRows'], 'row')} and {nof(m['fileCols'], 'column')}{when}. Each row describes one person, so no rows are copied to this page.{dl}"
    left = [f"{sh['hidden']} with contact details, personal details or raw text" if sh.get("hidden") else "", f"{sh['empty']} that {'is' if sh['empty'] == 1 else 'are'} empty in {'this row' if n == 1 else 'these rows'}" if sh.get("empty") else ""]
    left = " and ".join(x for x in left if x)
    which = f"{'The only row' if n == 1 else f'All {n} rows'} of the free sample file" if n == m["fileRows"] else f"The first {n} of {m['fileRows']:,} rows in the free sample file"
    return (f"{which}{when}, shown one column per line. {len(m['sampleHeader'])} of {nof(m['fileCols'], 'column')} are shown" + (f"; not shown: {left}" if left else "") +
            f". Email addresses and phone numbers inside texts are masked" + (", and coordinates are rounded because private people offer these items" if m["roundedHere"] else "") + f".{dl}")
def outputs_html(m):
    hs = set(m["shopSample"].get("cols") or m["sampleHeader"])
    rows = "".join(f"<tr><td><code>{E(k)}</code></td><td>{E(t) or '—'}</td><td>{E(ti)}</td><td>{E(d)}{(' Values: ' + ', '.join(f'<code>{E(x)}</code>' for x in en[:20])) if en else ''}</td><td>{'yes' if k in hs else ''}</td></tr>" for k, t, ti, d, en in m["outputs"])
    return '<div class="ds-scroll"><table class="ds-table ds-params"><thead><tr><th>Field</th><th>Type</th><th>Title</th><th>Description</th><th>In sample</th></tr></thead><tbody>' + rows + "</tbody></table></div>"
def sample_html(m):
    hdr, data = m["sampleHeader"], m["sampleData"]
    if not hdr: return ""
    th = "".join(f"<th>Row {i+1}</th>" for i in range(len(data)))
    body = "".join("<tr><td><code>" + E(c) + "</code></td>" + "".join(f"<td>{E(short(r[i] if i < len(r) else '', 140))}</td>" for r in data) + "</tr>" for i, c in enumerate(hdr))
    return f'<div class="ds-scroll ds-sample"><table class="ds-table"><thead><tr><th>Column</th>{th}</tr></thead><tbody>{body}</tbody></table></div>'
def price_lines(m):
    """(channel, text) pairs; every number comes from the live gateway OpenAPI, the Apify Store or the shop."""
    ch = m["ch"]; out = []
    if m["apifyRow"]: out.append(("Apify", f"{money(m['apifyRow'])} per delivered row on the Free plan" + (f" plus a {money(m['apifyStart'])} start event per GB of memory" if m["apifyStart"] else "") + "; the run stops at your <code>maxTotalChargeUsd</code>"))
    if m["mcpPrice"]: out.append(("MCP server", f"{money(m['mcpPrice']/1e6)} per delivered row from a prepaid OpenData wallet"))
    if "x402" in ch and price_x(ch["x402"]): out.append(("x402", price_x(ch["x402"]) + f", paid in {NETWORKS}" + (f"; up to {ch['x402']['maxRows']} rows per call" if ch["x402"].get("maxRows") else "") + "; an unpaid call returns a 402 quote"))
    if "agensi" in ch and price_x(ch["agensi"]): out.append(("Agensi", price_x(ch["agensi"]) + "; an unpaid call returns a 402 quote"))
    if m["p"]: out.append(("OpenData Shop", "priced per row for the query and row count you choose; the product page shows the exact total before you pay, and rows that are not delivered are credited back to your account balance"))
    if any(k in ch for k in ("rapidapi", "apimarket", "apihub")): out.append(("RapidAPI, API.market, APIHub.io", "billed under the marketplace plan you subscribe to"))
    return out
def zh_block(m):
    s, ch = m["s"], m["ch"]
    zh = ['<div class="ds-zhblock" lang="zh"><h3>中文简介</h3>']
    if m["titleZh"]: zh.append(f"<p><strong>{E(m['titleZh'])}</strong></p>")
    if m["blurbZh"]: zh.append(f"<p>{E(m['blurbZh'])}</p>")
    if m["descZhHtml"]: zh.append(m["descZhHtml"])
    if not (m["blurbZh"] or m["descZhMd"]):
        zh.append(f"<p>数据来源：{E(m['host'] or '你提供的数据')}。每行是一个实体，按实际交付的行数计费；空结果、输入错误、来源故障和超时不计费。</p>")
    if m["contentsZh"]: zh.append("<ul>" + "".join(f"<li><strong>{E(c['title'])}：</strong>{E(c['body'])}</li>" for c in m["contentsZh"]) + "</ul>")
    if m["usageZh"]: zh.append("<p><strong>用法：</strong>" + E(" ".join(m["usageZh"])) + "</p>")
    zh.append("<p><strong>获取渠道：</strong>" + "、".join(CHN[k] for k in CHN if (k == "shop" and m["p"]) or k in ch) + "。")
    zh.append("" if m["sampleKind"] else "这个来源还没有公开样本。")
    zh.append("</p><p>" + E(not_aff_zh(s)) + "</p></div>")
    return "".join(zh)
def page(m):
    s, p, ch = m["s"], m["p"], m["ch"]; vl, vz = VERT[m["vertical"]]
    url = m["page"]; fq = faqs(m); collect, analyse = prompts(m)
    desc = short(f"{m['title']}: {plain(m['lead'])}", 300)
    ds = {"@type": "Dataset", "@id": url + "#dataset", "name": m["title"], "alternateName": [x for x in [m["titleZh"]] if x],
          "description": short(plain(m["lead"]) + " " + plain(m["blurb"]) + " " + not_aff(s), 4900), "url": url,
          "creator": {"@type": "Organization", "name": "OpenData Shop", "url": SHOP}, "keywords": [vl, m["host"] or src_name(m), "web data", "API"],
          "variableMeasured": m["keyFields"][:15], "isAccessibleForFree": False, "dateModified": SAMPLES if p else TODAY}
    if p:
        ds["sameAs"] = p["url"]
        if p.get("sampleCsvUrl"): ds["distribution"] = [{"@type": "DataDownload", "name": "Free sample CSV", "encodingFormat": "text/csv", "contentUrl": p["sampleCsvUrl"]}]
    elif m["sampleKind"] == "preview":
        ds["distribution"] = [{"@type": "DataDownload", "name": "Free preview rows (JSON)", "encodingFormat": "application/json", "contentUrl": m["previewUrl"]}]
    if m["markets"]: ds["spatialCoverage"] = ", ".join(m["markets"][:40])
    graph = [ds]
    if "apify" in ch:
        app = {"@type": "SoftwareApplication", "@id": url + "#actor", "name": m["actorTitle"] or m["title"], "applicationCategory": "BusinessApplication",
               "operatingSystem": "Web", "url": ch["apify"]["url"], "description": short(plain((m["r"].get("actor") or {}).get("description")) or plain(m["lead"]), 500)}
        if m["apifyRow"]: app["offers"] = {"@type": "Offer", "price": str(m["apifyRow"]), "priceCurrency": "USD", "description": "Price per delivered row on the Apify Free plan"}
        graph.append(app)
    docs = [ch[k]["openapiUrl"] for k in ("x402", "mcp", "agensi", "apihub") if k in ch]
    if docs: graph.append({"@type": "WebAPI", "@id": url + "#api", "name": m["title"], "documentation": docs[0], "provider": {"@type": "Organization", "name": "OpenData Shop", "url": SHOP}, "sameAs": docs[1:]})
    graph.append({"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Data catalog", "item": f"{BASE}/datasets/"},
        {"@type": "ListItem", "position": 2, "name": vl, "item": f"{BASE}/datasets/{m['vertical']}/"},
        {"@type": "ListItem", "position": 3, "name": m["title"], "item": url}]})
    if fq: graph.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in fq]})
    B = [HEAD.format(title=E(short(m["title"], 95) + " · Data catalog"), desc=E(desc), canon=url, ld=ldj({"@context": "https://schema.org", "@graph": graph}))]
    B.append(f'<p class="ds-crumb"><a href="/datasets/">Data catalog</a> › <a href="/datasets/{m["vertical"]}/">{E(vl)}</a> › {E(short(m["title"], 80))}</p>')
    B.append(f'<section class="hero"><p class="eyebrow">{E(vl)} · {E(m["host"] or "public web tool")}</p><h1>{E(m["title"])}</h1>')
    if m["titleZh"]: B.append(f'<p class="ds-zh" lang="zh">{E(m["titleZh"])}</p>')
    if m["subtitle"]: B.append(f'<p class="lede">{E(m["subtitle"])}</p>')
    B.append(f'<p class="lede">{E(plain(m["lead"]))}</p>')
    B.append(f'<p class="ds-aff">{E(not_aff(s))}' + (" Public data only; not a gambling operator; no wagering and no betting advice. 21+." if s.get("gambling") else "") + "</p>")
    acts = []
    if p:
        acts.append(f'<a class="button-link" href="{E(p["url"])}">Order dataset CSV on OpenData Shop →</a>')
        if p.get("sampleCsvUrl"): acts.append(f'<a class="button-link secondary" href="{E(p["sampleCsvUrl"])}">Free sample CSV</a>')
    elif m["sampleKind"] == "preview": acts.append(f'<a class="button-link secondary" href="{E(m["previewUrl"])}">Free preview rows (JSON)</a>')
    if "apify" in ch: acts.append(f'<a class="button-link secondary" href="{E(ch["apify"]["url"])}">Run on Apify</a>')
    if "x402" in ch: acts.append(f'<a class="button-link secondary" href="{E(ch["x402"]["openapiUrl"])}">x402 API (OpenAPI)</a>')
    elif "mcp" in ch: acts.append(f'<a class="button-link secondary" href="{E(ch["mcp"]["openapiUrl"])}">MCP tool (OpenAPI)</a>')
    B.append('<div class="action-row">' + "".join(acts) + "</div></section>")
    cov = nogamb(s.get("shortDescription")) or plain((m["r"].get("actor") or {}).get("description")) or plain(m["lead"])
    facts = [("Source", E(m["host"] or "Pages and data you supply")), ("Coverage", E(cov))]
    if m["modes"]: facts.append(("Collection modes", ", ".join(inline(x) for x in m["modes"])))
    if m["markets"]: facts.append((f"Markets ({len(m['markets'])})", E(", ".join(m["markets"][:60]))))
    facts.append(("Row contract", "1 row = 1 entity. " + E(first_sentence(m["blurb"] or cov))))
    if m["sampleKind"] == "shop":
        facts.append(("Columns", f"{len(m['outputs'])} documented output fields; the free sample file has {nof(m['fileCols'], 'column')} and {nof(m['fileRows'], 'row')}" + (f", collected {E(m['collectedOn'])}" if m["collectedOn"] else "")))
    elif m["sampleHeader"]:
        facts.append(("Columns", f"{len(m['outputs'])} documented output fields; the free preview has {len(m['sampleHeader'])} columns" + (f" collected {E(m['collectedOn'])}" if m["collectedOn"] else "")))
    else:
        facts.append(("Columns", f"{len(m['outputs'])} documented output fields; no sample yet" if m["outputs"] else "No field list and no sample yet"))
    facts.append(("Channels", ", ".join(E(CHN[k].replace(" 网店", "").replace(" 按次付费", "").replace(" 服务器", " server")) for k in CHN if (k == "shop" and p) or k in ch)))
    if p: facts.append(("Order size", f"{p.get('minRows', 1):,} to {p.get('maxRows', 20000):,} rows per order on the shop (default {p.get('defaultRows', 200):,})"))
    B.append('<section class="ds-facts"><dl>' + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in facts) + "</dl></section>")
    toc = [("overview", "Overview"), ("channels", "Where to get it"), ("inputs", "Input parameters"), ("outputs", "Output fields"), ("sample", "Sample preview"),
           ("ai", "Claude and Gemini"), ("workflows", "n8n, Clay and Make" if "apify" in ch else "HTTP and agents"), ("pricing", "Pricing and limits")] + ([("faq", "FAQ")] if fq else []) + [("related", "Related sources")]
    B.append('<nav class="ds-toc" aria-label="On this page"><ul>' + "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t in toc) + "</ul></nav>")
    # overview
    ov = ['<section id="overview"><h2>Overview</h2>']
    if m["descHtml"]: ov.append(m["descHtml"])
    elif m["longMd"]: ov.append(md_html(m["longMd"], 3))
    elif plain(m["blurb"]) != plain(m["lead"]): ov.append(f"<p>{E(plain(m['blurb']))}</p>")
    if m["endpoints"] and m["inputSource"] == "gateway":
        ov.append("<h3>Endpoints</h3><ul>" + "".join(f"<li><code>{E(n)}</code>: {E(sm or d)}</li>" for n, sm, d in m["endpoints"]) + "</ul>")
    if m["contents"]: ov.append("<h3>What the file contains</h3><ul>" + "".join(f"<li><strong>{E(c['title'])}.</strong> {E(c['body'])}</li>" for c in m["contents"]) + "</ul>")
    if m["whatDoes"]: ov.append(f"<h3>{E(m['whatDoesH'])}</h3>" + md_html(clean_md(m["whatDoes"]), 4))
    if m["whatData"]:
        wd = md_html(clean_md(m["whatData"]), 4)
        ov.append(f"<h3>{E(m['whatDataH'])}</h3>" + (f"<p>{EXAMPLE_NOTE}</p>" if "<th>Example</th>" in wd else "") + wd)
    if m["howTo"]: ov.append(f"<h3>{E(m['howToH'])}</h3>" + md_html(clean_md(m["howTo"]), 4))
    if m["usage"]: ov.append("<h3>What you can do with it</h3><ul>" + "".join(f"<li>{E(x)}</li>" for x in m["usage"]) + "</ul>")
    if m["why"]: ov.append(f"<h3>{E(m['whyH'])}</h3>" + md_html(clean_md(m["why"]), 4))
    ov.append(zh_block(m))
    ov.append("</section>"); B.append("\n".join(ov))
    # channels
    gw = []
    if "mcp" in ch: gw.append(f'<p>MCP endpoint for this source only: <code>{E(ch["mcp"]["mcpEndpoint"])}</code>; all sources: <code>{MCP_URL}</code>. Both accept MCP clients (POST) and answer 401 until you sign in; they are not web pages.</p>')
    if "x402" in ch: gw.append(f'<p>x402 pay-per-call endpoint: <code>{E(ch["x402"]["endpointUrl"])}</code>. An unpaid call returns a 402 quote; the payment settles in {NETWORKS} for the rows delivered. No account or API key.</p>')
    if "agensi" in ch: gw.append(f'<p>Agensi endpoint: <code>{E(ch["agensi"]["endpointUrl"])}</code> (same x402 payment flow, Agensi listing price).</p>')
    if m["endpoints"] and any(k in ch for k in ("mcp", "x402", "agensi")):
        gw.append(f'<p>Endpoints on these gateways (POST <code>/s/{E(s["slug"])}/v1/&lt;endpoint&gt;</code>; the same names are MCP tools):</p><ul>' +
                  "".join(f"<li><code>{E(n)}</code>: {E(sm or d)}</li>" for n, sm, d in m["endpoints"]) + "</ul>")
    if "apimarket" in ch: gw.append(f'<p>API.market native MCP endpoint: <code>{E(ch["apimarket"]["mcpUrl"])}</code> (API.market key required).</p>')
    B.append('<section id="channels"><h2>Where to get it</h2><p>Every link below goes to the live channel page or description for this source.</p><div class="ds-scroll"><table class="ds-table"><thead><tr><th>Channel</th><th>Link</th></tr></thead><tbody>' +
             "".join(f'<tr><td>{E(c)}</td><td><a href="{E(u)}">{E(t)}</a></td></tr>' for c, t, u in m["links"]) + "</tbody></table></div>" + "".join(gw) +
             f'<p>Encyclopedia article with every channel side by side: <a href="/wiki/actors/{s["slug"]}/">{E(m["title"])} (wiki)</a>.</p>' + "</section>")
    # inputs
    if m["inputs"]:
        src = (f'All {len(m["inputs"])} parameters of the Apify Actor <code>{E(m["actorId"])}</code>, read from its input schema. The shop form, the MCP tool and the APIs accept the same fields.' if m["inputSource"] == "actor" and m["actorId"] else
               f'All {len(m["inputs"])} parameters, read from the {"Actor input schema" if m["inputSource"] == "actor" else "live gateway OpenAPI request schema"}. The MCP tool, x402 and the other APIs accept the same fields.')
        ins = [f'<section id="inputs"><h2>Input parameters</h2><p>{src}</p>', inputs_html(m), "<h3>Example input</h3>"]
        for t, o in m["examples"]: ins.append(f"<p><strong>{E(t)}</strong></p>" + code(json.dumps(o, ensure_ascii=False, indent=2), "json"))
        ins.append("</section>"); B.append("\n".join(ins))
    else:
        B.append('<section id="inputs"><h2>Input parameters</h2><p>This source takes no parameters: each call returns the current rows.</p></section>')
    osrc = "the dataset schema" if (m["r"].get("datasetFields")) else ("the live gateway row schema" if (m["r"].get("openapi") and any((m["r"]["openapi"].get(k) or {}).get("rowFields") for k in ("ai", "x402", "agensi"))) else "the sample header")
    if not m["outputs"]: B.append('<section id="outputs"><h2>Output fields</h2><p>We have not published a field list for this source yet.</p></section>')
    else: B.append(f'<section id="outputs"><h2>Output fields</h2><p>{len(m["outputs"])} fields from {osrc}. Optional fields stay empty when the source does not publish them; nothing is estimated.</p>{outputs_html(m)}</section>')
    if m["sampleKind"] == "shop":
        B.append(f'<section id="sample"><h2>Sample preview</h2><p>{sample_text(m)}</p>{sample_html(m)}' + (f"<p>{E(m['sampleNote'])}</p>" if m["sampleNote"] else "") + "</section>")
    elif m["sampleKind"] == "preview":
        B.append(f'<section id="sample"><h2>Sample preview</h2><p>{len(m["sampleData"])} real rows from the free preview of the x402 gateway' + (f", captured {E(m['collectedOn'])}" if m["collectedOn"] else "") +
                 f', shown one column per line. Open the <a href="{E(m["previewUrl"])}">preview endpoint</a> to see the current rows as JSON (free, no payment).</p>{sample_html(m)}</section>')
    elif "Utility" in (m["actorTitle"] or "") or m["vertical"] == "data-tools":
        B.append('<section id="sample"><h2>Sample preview</h2><p>This tool works on data you supply, so there is no fixed sample file. Run it with your own input to see the output fields above.</p></section>')
    else:
        B.append('<section id="sample"><h2>Sample preview</h2><p><strong>No sample yet.</strong> ' + ("We have not published a sample file for this source. The output fields above show every column." if m["outputs"] else "We have not published a sample file or a field list for this source.") + "</p></section>")
    # AI
    ai = ['<section id="ai"><h2>Use it from Claude and Gemini</h2>']
    if "mcp" in ch:
        ai.append(f'<p>This source is a tool on the OpenData MCP server. Connect once and every MCP source is available; rows are billed from a prepaid OpenData wallet{(" at " + money(m["mcpPrice"]/1e6) + " per delivered row") if m["mcpPrice"] else ""}. Setup guides: <a href="{SHOP}/pages/ai#ai-client-claude">Claude</a> · <a href="{SHOP}/pages/ai#ai-client-gemini">Gemini</a>.</p>')
        ai.append("<h3>Claude (web and desktop)</h3><ol>" + "".join(f"<li>{E(x)}</li>" for x in CLAUDE_WEB) + "</ol>")
        ai.append("<h3>Claude Code</h3>" + code(CLAUDE_CODE, "bash"))
        ai.append("<h3>Gemini CLI</h3>" + code(GEMINI_CLI, "bash") + "<p>Or add it to <code>~/.gemini/settings.json</code>:</p>" + code(GEMINI_JSON, "json"))
        ai.append("<h3>Prompt to collect data</h3>" + code(collect))
    elif "apify" in ch:
        ai.append(f'<p>This source is not on the OpenData MCP server. Claude and Gemini can run the Apify Actor <code>{E(m["actorId"])}</code> through the <a href="https://docs.apify.com/platform/integrations/mcp">Apify MCP server</a> with your own Apify token.</p>')
    else:
        ai.append("<p>This source is not on the OpenData MCP server. AI agents with an x402 wallet can call the pay-per-call endpoint listed above.</p>")
    ai.append("<h3>Prompt to analyse the CSV</h3>" + code(analyse) + "</section>")
    B.append("\n".join(ai))
    # workflows
    if "apify" in ch:
        curl, clay = workflow(m)
        wf = ['<section id="workflows"><h2>n8n, Clay and Make</h2>',
              f'<p>All three run the Apify Actor <code>{E(m["actorId"])}</code> with your Apify token. Set a spending cap with <code>maxTotalChargeUsd</code>: the run stops when it reaches that amount, and you pay only for delivered rows.</p>',
              "<h3>Apify API (any tool that can send HTTP)</h3>" + code(curl, "bash"),
              f'<h3>n8n</h3><ol><li>Add the Apify node (<a href="https://docs.apify.com/platform/integrations/n8n">Apify n8n integration</a>), choose <em>Run an Actor and get dataset</em>, and enter Actor <code>{E(m["actorId"])}</code>.</li><li>Paste the example input above as the Input JSON and set the memory and timeout you need.</li><li>Or install the <a href="https://github.com/kaneliu120/n8n-nodes-opendata-actors">n8n-nodes-opendata-actors</a> community node: it exposes the main inputs as fields and a <em>Max Total Charge (USD)</em> setting sent as <code>maxTotalChargeUsd</code> (default $1). It covers a growing set of these Actors; use the Apify node for the rest.</li></ol>',
              f'<h3>Clay</h3><p>Add the <em>Run Apify Actor</em> enrichment from <a href="https://www.clay.com/integrations/data-provider/apify">Clay\'s Apify integration</a>, choose the Actor and paste this input. Replace the <code>{{{{…}}}}</code> placeholder with a column reference (type <code>/</code> in Clay).</p>' + code(clay, "json"),
              f'<h3>Make</h3><ol><li>Add the Apify module <em>Run an Actor</em> (<a href="https://docs.apify.com/platform/integrations/make">Apify Make integration</a>), pick <code>{E(m["actorId"])}</code>, paste the input JSON and turn on <em>Run synchronously</em>.</li><li>Add <em>Get Dataset Items</em> with the run\'s <code>defaultDatasetId</code>.</li><li>Send the rows to Google Sheets, Airtable or your CRM with an iterator.</li></ol></section>']
    else:
        wf = ['<section id="workflows"><h2>HTTP and agents</h2><p>This source is not published as an Apify Actor. Call it over HTTP instead:</p><ul>']
        if "x402" in ch:
            body = json.dumps(m["examples"][0][1], ensure_ascii=False)
            wf.append(f"<li><strong>x402:</strong> send a POST without payment to get the 402 quote, then repeat it with an x402 client (for example <a href=\"https://www.npmjs.com/package/x402-fetch\">x402-fetch</a>) that pays in USDC.</li>")
            wf.append("</ul>" + code(f"curl -i -X POST \"{ch['x402']['endpointUrl']}\" \\\n  -H \"Content-Type: application/json\" -d '{body}'\n# HTTP/1.1 402 Payment Required  (the body is the price quote)", "bash") + "<ul>")
        if "mcp" in ch: wf.append("<li><strong>MCP:</strong> any MCP client, including n8n's MCP Client node, can use the MCP endpoint above with an OpenData API key.</li>")
        if any(k in ch for k in ("rapidapi", "apimarket", "apihub")): wf.append("<li><strong>Marketplaces:</strong> n8n, Make and Clay HTTP modules can call the RapidAPI, API.market or APIHub.io listing with that marketplace's key.</li>")
        wf.append("</ul></section>")
    B.append("\n".join(wf))
    # pricing
    pr = ['<section id="pricing"><h2>Pricing, billing and limits</h2><ul>']
    pr.append("<li><strong>Billing unit:</strong> one delivered row is one billable unit on every channel. A confirmed empty result, an input error, a source failure or a timeout creates no billable rows.</li>")
    pr += [f"<li><strong>{E(c)}:</strong> {t}.</li>" for c, t in price_lines(m)]
    pr.append("</ul>")
    if m["cost"]: pr.append(f"<h3>{E(m['costH'])}</h3>" + md_html(clean_md(m["cost"]), 4))
    if m["timeout"]: pr.append(f"<h3>{E(m['timeoutH'])}</h3>" + md_html(clean_md(m["timeout"]), 4))
    if m["limits"] or m["lim"]:
        pr.append("<h3>Limitations</h3>")
        if m["limits"]: pr.append("<ul>" + "".join(f"<li>{E(x)}</li>" for x in m["limits"]) + "</ul>")
        if m["lim"]: pr.append(md_html(clean_md(m["lim"]), 4))
    pr.append("</section>"); B.append("\n".join(pr))
    if fq: B.append('<section id="faq"><h2>Frequently asked questions</h2>' + "".join(f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in fq) + "</section>")
    rel = [x for x in by_v[m["vertical"]] if x["slug"] != m["slug"]]
    B.append(f'<section id="related"><h2>Related {E(vl.lower())} sources</h2><ul class="ds-related">' + "".join(f'<li><a href="/datasets/{x["slug"]}/">{E(x["title"])}</a></li>' for x in rel) +
             f'</ul><p><a href="/datasets/{m["vertical"]}/#{E(m["anchor"])}">Back to the {E(vl)} category</a> · <a href="/datasets/">All sources</a> · <a href="/wiki/actors/{m["slug"]}/">Wiki article</a> · <a href="/wiki/apify-actors/">All Apify Actors</a> · <a href="/wiki/ai-gateway-apis/">MCP, x402 and Agensi directory</a></p></section>')
    B.append(FOOT.format(today=TODAY, aff=E(not_aff(s)), samples="" if not p else f" Sample file read from the shop on {SAMPLES}." if m["sampleKind"] else f" The shop had no sample file for this product on {SAMPLES}."))
    return "\n".join(B)

# ---------- write ----------
sizes = {}
for slug, m in MODELS.items():
    d = f"{GIO}/datasets/{slug}"; os.makedirs(d, exist_ok=True)
    h = page(m); open(f"{d}/index.html", "w").write(h); sizes[slug] = len(h.encode())
    U(m["page"])
for m in MODELS.values():
    for _, _, u in m["links"]: URLS.add(u)
open(f"{OUTD}/urls.txt", "w").write("\n".join(sorted(URLS)) + "\n")
def summ(sl, m):
    ins = [x for x in m["inputs"] if x[0] not in ("proxyConfiguration", "cursor")]
    return {k: m[k] for k in ("vertical", "anchor", "title", "titleZh", "host", "lead", "blurb", "modes", "markets", "outputs", "keyFields", "examples", "mcpPrice", "x402Price", "apifyRow", "apifyStart", "collectedOn", "actorId", "actorTitle", "sampleKind", "inputSource")} | {
        "nInputs": len(m["inputs"]), "required": [k for k, v, rq in m["inputs"] if rq], "inputsBrief": [{"name": k, "title": v.get("title"), "required": rq} for k, v, rq in ins],
        "nSampleCols": m["fileCols"], "nSampleRows": m["fileRows"], "inCatalogNode": sl in N8N_CAT, "actorDesc": (m["r"].get("actor") or {}).get("description"),
        "previewUrl": m.get("previewUrl"), "prices": price_lines(m), "notAffiliated": not_aff(m["s"])}
json.dump({sl: summ(sl, m) for sl, m in MODELS.items()}, open(f"{OUTD}/models.json", "w"), ensure_ascii=False)
print(json.dumps({"pages": len(sizes), "maxBytes": max(sizes.values()), "minBytes": min(sizes.values()), "urls": len(URLS),
                  "sample": {k: sum(1 for m in MODELS.values() if m["sampleKind"] == k) for k in ("shop", "preview", None)}}))
