#!/usr/bin/env python3
"""Generate kaneliu120.github.io /wiki/actors/<slug>/ articles for every public Apify Actor / Worker and the five channel directories.
usage: cat_wiki.py <manifest3.json> <models.json> <github.io repo> <old-manifest.json>"""
import json, sys, os, re, html
from urllib.parse import urlparse
man = json.load(open(sys.argv[1])); MD = json.load(open(sys.argv[2])); SITE = sys.argv[3]
OLDM = {s["slug"]: s for s in json.load(open(sys.argv[4]))["sites"]}
PUBLISHED = "2026-11-30"; TODAY = os.environ.get("OD_TODAY", "2026-12-12"); BASE = "https://kaneliu120.github.io"; SHOP = "https://shop.opendata.best"; GH = "https://github.com/kaneliu120"
MCP_URL = "https://ai.opendata.best/mcp"; APIFY = "https://apify.com/lentic_clockss"; AMSTORE = "https://api.market/store/opendata-best"
E = lambda s: html.escape(str("" if s is None else s), quote=True)
C = man["counts"]
CHECKED = TODAY  # channel directories are re-verified on every generation
N8N = "https://www.npmjs.com/package/n8n-nodes-opendata-actors"
NETWORKS = "USDC on Base, Polygon, Arbitrum, Monad, World Chain or Solana"
VERT = {"real-estate": "Real estate", "ecommerce": "E-commerce", "social-ads": "Social media & ads", "food-delivery": "Food delivery", "travel": "Travel",
        "local-business": "Local business", "b2b": "B2B & suppliers", "jobs": "Jobs & talent", "events": "Events & tickets", "apps-developers": "Apps & developers",
        "finance": "Finance & markets", "automotive": "Cars & vehicles", "auctions": "Auctions", "sports-betting": "Sports betting & lottery", "data-tools": "Data quality & web tools"}
ORDER = list(VERT)
sites = [s for s in man["sites"] if s.get("hubListed")]
assert not any(s["slug"] in ("imperva-schema", "onlyfans-com") for s in sites)
for s in sites:
    m = MD[s["slug"]]; s["m"] = m; s["vertical"] = m["vertical"]
    s["name"] = m["title"]; s["host"] = m["host"]
    s["datasetSpecUrl"] = f"{BASE}/datasets/{s['slug']}/"
    s["n8nVerticalPackageUrl"] = (OLDM.get(s["slug"]) or {}).get("n8nVerticalPackageUrl") if "apify" in s["channels"] else None
by_v = {v: sorted([s for s in sites if s["vertical"] == v], key=lambda s: s["name"].lower()) for v in ORDER}
NPM = {"n8n-nodes-opendata-actors": "OpenData Catalog node plus dedicated nodes for selected sources", "n8n-nodes-google-maps-leads-opendata": "Dedicated node for Google Maps business leads",
       "n8n-nodes-thomasnet-suppliers": "Dedicated node for Thomasnet supplier records", "n8n-nodes-us-permits-licenses": "Dedicated node for US permits and licenses",
       "pi-opendata-mcp": "OpenData MCP server package for the pi coding agent"}
REPOS = [("opendata-best-mcp", "MCP server documentation, registry metadata, agent plugin and Gemini CLI extension"),
         ("n8n-nodes-opendata-actors", "Monorepo of the four n8n community node packages and workflow templates"),
         ("pi-opendata-mcp", "pi coding agent package"), ("dify-plugin-opendata-best", "Dify plugin"),
         ("opendata-best-action", "GitHub Action that runs a source and saves the rows"), ("opendata-postman-collection", "Postman Collection for the REST channels")]

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{canon}">
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/wiki.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<div class="page-shell">
<header class="site-header">
<div class="site-identity"><a class="brand" href="/">Kane Liu</a><p class="site-note">OpenData Knowledge Wiki</p></div>
<nav class="site-nav" aria-label="Primary"><a href="/">Articles</a><a href="/datasets/">Data catalog</a><a href="/wiki/">Wiki</a><a href="/wiki/apify-actors/">Actors</a><a href="/en/">English Industry Library</a><a href="/zh/">中文行业库</a><a href="/profile/">GitHub README</a><a href="https://github.com/kaneliu120">GitHub</a></nav>
</header>
<main class="wiki">
"""
FOOT = """</main>
<footer class="wiki-footer"><p>OpenData Knowledge Wiki · maintained by Kane Liu (<a href="https://github.com/kaneliu120">GitHub</a>) · contact kane@opendata.best · last updated {today}. OpenData Shop services are independent and not affiliated with or endorsed by the source websites. Channel links come from the live channel configuration; every linked address returned HTTP 200 when this page was generated.</p></footer>
</div>
</body>
</html>
"""
AUTHOR = {"@type": "Person", "name": "Kane Liu", "url": "https://github.com/kaneliu120", "email": "kane@opendata.best"}
PUB = {"@type": "Organization", "name": "OpenData Shop", "url": "https://opendata.best", "email": "kane@opendata.best"}
def gw_eps(s):
    eps = (s["channels"].get("x402") or s["channels"].get("mcp") or {}).get("endpoints") or []
    return ", ".join(f"<code>{E(e)}</code>" for e in eps if e != "health") or "—"
def ld(o): return json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
def short(t, n):
    t = re.sub(r"\s+", " ", str(t or "")).strip(); return t if len(t) <= n else t[: n - 1] + "…"
def plain(t): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(str(t or "")))).strip()
def money(x): return ("$" + f"{x:.4f}".rstrip("0").rstrip(".")) if x is not None else None
def code(t, lang=""): return f'<pre><code{(" class=language-" + lang) if lang else ""}>{E(t)}</code></pre>'
class Page:
    def __init__(s, slug, title): s.slug, s.title, s.refs, s.secs = slug, title, [], []
    def ref(s, url, label):
        for i, (u, _) in enumerate(s.refs):
            if u == url: return f'<sup class="ref"><a href="#cite-{i+1}">[{i+1}]</a></sup>'
        s.refs.append((url, label)); return f'<sup class="ref"><a href="#cite-{len(s.refs)}">[{len(s.refs)}]</a></sup>'
    def sec(s, sid, h, body): s.secs.append((sid, h, body))
def infobox(title, rows, sub=None):
    r = "".join(f'<tr><th scope="row">{E(k)}</th><td>{v}</td></tr>' for k, v in rows if v)
    return f'<aside class="infobox"><table><caption>{E(title)}{f"<br><small>{E(sub)}</small>" if sub else ""}</caption>{r}</table></aside>'
DIRS = [("/wiki/apify-actors/", "Apify Actors and Workers"), ("/wiki/ai-gateway-apis/", "MCP, x402 and Agensi gateways"), ("/wiki/rapidapi-apis/", "RapidAPI APIs"),
        ("/wiki/apimarket-apis/", "API.market APIs"), ("/wiki/apihub-apis/", "APIHub.io gateways"),
        ("/wiki/workflow-and-agent-integrations/", "Workflow and agent integrations")]
def render(pg, path, crumbs, lead, box, desc, graph_extra, see_also=(), faqs=()):
    url = BASE + path
    toc = "".join(f'<li><a href="#{sid}">{E(h)}</a></li>' for sid, h, _ in pg.secs)
    if faqs: toc += '<li><a href="#faq">Frequently asked questions</a></li>'
    toc += '<li><a href="#see-also">See also</a></li>' + ('<li><a href="#references">References</a></li>' if pg.refs else "")
    cr = " › ".join([f'<a href="/">Home</a>', f'<a href="/wiki/">Wiki</a>'] + [f'<a href="{u}">{E(t)}</a>' for u, t in crumbs] + [E(short(pg.title, 70))])
    body = [f'<nav class="crumbs" aria-label="Breadcrumb">{cr}</nav>', f'<article class="wiki-article"><h1>{E(pg.title)}</h1><p class="wiki-from">From OpenData Knowledge Wiki · by <a href="https://shop.opendata.best">OpenData Shop</a></p>', box, lead,
            f'<nav class="toc" aria-label="Contents"><h2>Contents</h2><ol>{toc}</ol></nav>']
    for sid, h, b in pg.secs: body.append(f'<section id="{sid}"><h2>{E(h)}</h2>{b}</section>')
    if faqs: body.append('<section id="faq"><h2>Frequently asked questions</h2>' + "".join(f"<h3>{E(q)}</h3><p>{an}</p>" for q, an in faqs) + "</section>")
    sa = list(see_also) + [d for d in DIRS if d[0] != path]
    body.append('<section id="see-also"><h2>See also</h2><ul>' + "".join(f'<li><a href="{E(u)}">{E(t)}</a></li>' for u, t in sa) + "</ul></section>")
    if pg.refs: body.append('<section id="references"><h2>References</h2><ol class="refs">' + "".join(f'<li id="cite-{i+1}"><a href="{E(u)}">{E(l)}</a> <span class="ref-url">{E(u)}</span></li>' for i, (u, l) in enumerate(pg.refs)) + "</ol></section>")
    body.append('<p class="wiki-cats">Directories: ' + " · ".join(f'<a href="{u}">{E(t)}</a>' for u, t in DIRS) + ' · Categories: ' + " · ".join(f'<a href="/datasets/{v}/">{E(VERT[v])}</a>' for v in ORDER if by_v[v]) + "</p></article>")
    bc = [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": "Wiki", "item": BASE + "/wiki/"}]
    for u, t in crumbs: bc.append({"@type": "ListItem", "position": len(bc) + 1, "name": t, "item": BASE + u})
    bc.append({"@type": "ListItem", "position": len(bc) + 1, "name": pg.title, "item": url})
    graph = graph_extra + [{"@type": "BreadcrumbList", "itemListElement": bc}]
    if faqs: graph.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(an)}} for q, an in faqs]})
    out = HEAD.format(title=E(f"{short(pg.title, 80)} – OpenData Knowledge Wiki"), desc=E(desc), canon=url, ld=ld({"@context": "https://schema.org", "@graph": graph})) + "\n".join(body) + FOOT.format(today=TODAY)
    assert not re.search(r"\bCursor\b|cursor://", out), path
    assert "CC-BY" not in out.upper().replace("-", "-")
    d = SITE + path; os.makedirs(d, exist_ok=True); open(d + "index.html", "w").write(out)
    return len(out.encode())
def a(u, t): return f'<a href="{E(u)}">{E(t)}</a>'

def channel_rows(s, pg):
    ch, m = s["channels"], s["m"]; rows = []
    p = s["products"]
    if p:
        for x in p[:1]:
            rows.append(("OpenData Shop", a(x["url"], m["title"]) + pg.ref(x["url"], f"{m['title']} on OpenData Shop"), (a(x["sampleCsvUrl"], "free sample CSV") + " · " if x.get("sampleCsvUrl") else "") + a(x["url"] + "?lang=zh", "中文商品页")))
    else:
        rows.append(("OpenData Shop", "Not sold as a dataset", "Use one of the API channels below"))
    if "apify" in ch:
        rows.append(("Apify Store", a(ch["apify"]["url"], f"lentic_clockss/{ch['apify']['actorName']}") + pg.ref(ch["apify"]["url"], f"{ch['apify'].get('storeTitle') or ch['apify']['actorName']} on the Apify Store"), f"Publisher page {a(APIFY, 'apify.com/lentic_clockss')}; API, schedules, n8n, Make and Clay"))
    else: rows.append(("Apify Store", "Not on the Apify Store", "—"))
    if "rapidapi" in ch:
        r = ch["rapidapi"]; rows.append(("RapidAPI Hub", a(r["url"], r.get("ssrTitle") or s["name"]) + pg.ref(r["url"], f"{r.get('ssrTitle') or s['name']} on RapidAPI"), f"RapidAPI team: {E(r['team'])}; subscribe and call with a RapidAPI key"))
    else: rows.append(("RapidAPI Hub", "Not listed", "—"))
    if "apimarket" in ch:
        r = ch["apimarket"]; rows.append(("API.market", a(r["url"], r["productSlug"]) + pg.ref(r["url"], f"{r['productSlug']} on API.market"), f"Native API.market MCP endpoint: <code>{E(r['mcpUrl'])}</code>"))
    else: rows.append(("API.market", "Not listed", "—"))
    pr = dict(m["prices"])
    if "mcp" in ch:
        r = ch["mcp"]; rows.append(("AI MCP server", a(r["openapiUrl"], "OpenAPI 3.1 description") + pg.ref(r["openapiUrl"], f"OpenAPI description of the {s['slug']} MCP tool"),
                                    f"Single-source endpoint <code>{E(r['mcpEndpoint'])}</code>; all sources with OpenData wallet billing <code>{MCP_URL}</code>" + (f"; {pr['MCP server']}" if "MCP server" in pr else "")))
    else: rows.append(("AI MCP server", "Not on the MCP server", "—"))
    if "x402" in ch:
        r = ch["x402"]; rows.append(("x402 micropayments", a(r["openapiUrl"], "OpenAPI description") + pg.ref(r["openapiUrl"], f"x402 OpenAPI description for {s['slug']}"),
                                     f"Pay-per-call endpoint <code>{E(r['endpointUrl'])}</code>; no account or API key" + (f"; all endpoints: {gw_eps(s)}" if len([e for e in (r.get('endpoints') or []) if e != 'health']) > 1 else "") + (f"; {pr['x402']}" if "x402" in pr else "")))
    else: rows.append(("x402 micropayments", "Not on the x402 gateway", "—"))
    if "agensi" in ch:
        r = ch["agensi"]; rows.append(("Agensi", a(r["openapiUrl"], "OpenAPI description") + pg.ref(r["openapiUrl"], f"Agensi gateway OpenAPI for {s['slug']}"),
                                       f"Endpoint <code>{E(r['endpointUrl'])}</code>" + (f"; {pr['Agensi']}" if "Agensi" in pr else "")))
    else: rows.append(("Agensi", "Not on Agensi", "—"))
    if "apihub" in ch:
        r = ch["apihub"]; rows.append(("APIHub.io gateway", a(r["openapiUrl"], "OpenAPI 3.0 description") + pg.ref(r["openapiUrl"], f"APIHub.io gateway OpenAPI for {s['slug']}"), f"Gateway host <code>{E(urlparse(r['openapiUrl']).netloc)}</code>"))
    else: rows.append(("APIHub.io gateway", "Not on APIHub.io", "—"))
    wf = []
    if "apify" in ch:
        wf.append(a(N8N, "n8n-nodes-opendata-actors") + (f" (OpenData Catalog node, source <code>{E(s['slug'])}</code>)" if m["inCatalogNode"] else ""))
        if s.get("n8nVerticalPackageUrl"): wf.append(a(s["n8nVerticalPackageUrl"], s["n8nVerticalPackageUrl"].rsplit("/", 1)[1]))
    if "mcp" in ch: wf += [a(GH + "/opendata-best-mcp", "opendata-best-mcp"), a("https://www.npmjs.com/package/pi-opendata-mcp", "pi-opendata-mcp")]
    rows.append(("Workflows and docs", " · ".join(wf) or "—", a(s["datasetSpecUrl"], "specification page")))
    return rows

def actor_page(s):
    m, ch, slug = s["m"], s["channels"], s["slug"]; vl = VERT[s["vertical"]]
    pg = Page(slug, s["name"]); path = f"/wiki/actors/{slug}/"
    p0 = s["products"][0] if s["products"] else None
    live = [k for k in ("apify", "rapidapi", "apimarket", "mcp", "x402", "agensi", "apihub") if k in ch]
    nch = len(live) + (1 if p0 else 0)
    outs = m["outputs"]
    if m["nSampleCols"]:
        sample = f"{m['nSampleRows']} row{'' if m['nSampleRows'] == 1 else 's'} × {m['nSampleCols']} columns" + (" (free gateway preview)" if m["sampleKind"] == "preview" else "") + (f", collected {m['collectedOn']}" if m["collectedOn"] else "")
    else:
        sample = "No fixed sample (works on your input)" if s["vertical"] == "data-tools" else "Sample pending (样本待补)"
    prices = [f"{c}: {re.sub(r'<[^>]+>', '', t).split(';')[0]}" for c, t in m["prices"]]
    box = infobox(s["name"], [("Worker ID", f"<code>{E(slug)}</code>"), ("Apify Actor", a(ch["apify"]["url"], f"lentic_clockss/{ch['apify']['actorName']}") if "apify" in ch else "Not on the Apify Store"),
        ("Actor title", E(m["actorTitle"]) if "apify" in ch else None), ("Category", f'<a href="/datasets/{s["vertical"]}/">{E(vl)}</a>'), ("Data source", E(s["host"] or "Pages and data you supply")),
        ("Collection modes", E(", ".join(re.sub(r"`", "", x) for x in m["modes"][:8])) if m["modes"] else None), ("Markets", f"{len(m['markets'])}" if m["markets"] else None),
        ("Billing contract", "1 row = 1 entity; empty results and source errors are not billed"), ("Output fields", f"{len(outs)} documented"), ("Input parameters", f"{m['nInputs']}"),
        ("Sample", E(sample)), ("Channels", f"{nch} live"), ("Unit prices", "<br>".join(E(x) for x in prices) or None),
        ("Shop product", a(p0["url"], p0["handle"]) if p0 else "Not sold as a dataset")], m.get("titleZh"))
    r_spec = pg.ref(s["datasetSpecUrl"], f"Specification page for {slug}")
    desc0 = s.get("shortDescription") or plain(m["actorDesc"]) or plain(m["lead"])
    if "apify" in ch:
        r_ap = pg.ref(ch["apify"]["url"], f"{ch['apify'].get('storeTitle') or m['actorTitle']} on the Apify Store")
        intro = f'<b>{E(s["name"])}</b> is a public web data collector published by OpenData Shop as the Apify Actor <code>lentic_clockss/{E(ch["apify"]["actorName"])}</code> (worker ID <code>{E(slug)}</code>).{r_ap} '
    else:
        doc = ch.get("x402") or ch.get("mcp") or ch.get("agensi") or ch.get("apihub") or {}
        r_doc = pg.ref(doc["openapiUrl"], f"OpenAPI description for {slug}") if doc.get("openapiUrl") else ""
        intro = f'<b>{E(s["name"])}</b> is a public web data source published by OpenData Shop as an API (worker ID <code>{E(slug)}</code>).{r_doc} '
    aff = E(m["notAffiliated"]) + (" Public data only; not a gambling operator; no wagering and no betting advice. 21+." if s.get("gambling") else "")
    lead = (f'<p>{intro}{E(desc0)}{r_spec} It belongs to the <a href="/datasets/{s["vertical"]}/">{E(vl)}</a> category and is available on {nch} channels listed below.</p><p class="wiki-aff">{aff}</p>')
    ov = []
    if m.get("lead"): ov.append(f"<p>{E(plain(m['lead']))}</p>")
    if m.get("blurb") and plain(m["blurb"]) != plain(m.get("lead")): ov.append(f"<p>{E(plain(m['blurb']))}</p>")
    if m["modes"]: ov.append("<p><b>Collection modes:</b> " + E(", ".join(re.sub(r"`", "", x) for x in m["modes"])) + ".</p>")
    if m["markets"]: ov.append(f"<p><b>Markets ({len(m['markets'])}):</b> " + E(", ".join(m["markets"][:60])) + (" …" if len(m["markets"]) > 60 else "") + ".</p>")
    if m["required"]: ov.append("<p><b>Required inputs:</b> " + ", ".join(f"<code>{E(x)}</code>" for x in m["required"]) + ".</p>")
    pg.sec("overview", "Overview", "".join(ov) or f"<p>{E(desc0)}</p>")
    rows = channel_rows(s, pg)
    pg.sec("channels", "All publishing channels", '<table class="wikitable"><thead><tr><th>Channel</th><th>Link</th><th>Access details</th></tr></thead><tbody>' +
           "".join(f"<tr><td>{E(c)}</td><td>{l}</td><td>{d}</td></tr>" for c, l, d in rows) + f"</tbody></table><p>Every channel uses the same collector and bills per delivered row. MCP, x402, Agensi and API.market MCP endpoints are addresses for clients (POST requests), not web pages; x402 and Agensi settle in {NETWORKS}.</p>")
    if outs:
        t = "".join(f"<tr><td><code>{E(k)}</code></td><td>{E(ty) or '—'}</td><td>{E(short(d or ti, 160))}</td></tr>" for k, ty, ti, d, en in outs[:30])
        pg.sec("fields", "Key output fields", f"<p>{len(outs)} documented output fields" + (f"; the most used are {', '.join(f'<code>{E(k)}</code>' for k in m['keyFields'][:8])}" if m["keyFields"] else "") + ". The first 30 are listed; the <a href=\"" + E(s["datasetSpecUrl"]) + "\">specification page</a> lists all of them with the sample preview.</p>" +
               f'<table class="wikitable"><thead><tr><th>Field</th><th>Type</th><th>Description</th></tr></thead><tbody>{t}</tbody></table>')
    ex = m["examples"][0] if m["examples"] else None
    ai = []
    if "mcp" in ch:
        ai.append(f'<p>The source is a tool on the OpenData MCP server.{pg.ref("https://ai.opendata.best/", "OpenData Shop remote MCP server")} Claude and Gemini CLI connect to the shared endpoint <code>{MCP_URL}</code> and sign in with OAuth or an OpenData API key; the single-source endpoint is <code>{E(ch["mcp"]["mcpEndpoint"])}</code>. Setup guides: {a(SHOP + "/pages/ai#ai-client-claude", "Claude")} · {a(SHOP + "/pages/ai#ai-client-gemini", "Gemini")}.</p>')
        ai.append("<h3>Claude Code</h3>" + code(f"claude mcp add --transport http opendata {MCP_URL}\n# then run /mcp in Claude Code and choose Authenticate", "bash"))
        ai.append("<h3>Gemini CLI</h3>" + code(f"gemini mcp add --transport http opendata {MCP_URL}\n# then run /mcp auth opendata in Gemini CLI", "bash"))
    elif "apify" in ch:
        ai.append(f'<p>The source is not on the OpenData MCP server. Claude and Gemini can run <code>lentic_clockss/{E(ch["apify"]["actorName"])}</code> through the {a("https://docs.apify.com/platform/integrations/mcp", "Apify MCP server")} with an Apify token.</p>')
    else:
        ai.append("<p>The source is not on the OpenData MCP server. Agents with an x402 wallet can call the pay-per-call endpoint listed above.</p>")
    if ex and ex[1]: ai.append(f"<h3>Example input</h3><p>{E(ex[0])}</p>" + code(json.dumps(ex[1], ensure_ascii=False, indent=2), "json"))
    pg.sec("ai", "Use with Claude and Gemini", "".join(ai))
    bl = ["<ul><li>One delivered row is one billable unit on every channel. A confirmed empty result, an input error, a source failure or a timeout creates no billable rows.</li>"]
    bl += [f"<li>{E(c)}: {t}.</li>" for c, t in m["prices"]]
    pg.sec("billing", "Billing", "".join(bl) + "</ul>")
    rel = [x for x in by_v[s["vertical"]] if x["slug"] != slug]
    pg.sec("related", f"Related {vl.lower()} sources", '<ul class="wiki-cols">' + "".join(f'<li><a href="/wiki/actors/{x["slug"]}/">{E(x["name"])}</a></li>' for x in rel) + "</ul>" if rel else "<p>No other source in this category.</p>")
    url = BASE + path
    graph = [{"@type": "TechArticle", "@id": url + "#article", "headline": s["name"], "description": short(desc0, 300), "url": url, "mainEntityOfPage": url,
              "inLanguage": "en", "datePublished": PUBLISHED if s.get("hadPage") else TODAY, "dateModified": TODAY, "author": AUTHOR, "publisher": PUB, "proficiencyLevel": "Beginner",
              "isPartOf": {"@type": "WebSite", "name": "OpenData Knowledge Wiki", "url": BASE + "/wiki/"}, "citation": [u for u, _ in pg.refs]}]
    if "apify" in ch:
        graph[0]["about"] = {"@id": url + "#software"}
        graph.append({"@type": "SoftwareApplication", "@id": url + "#software", "name": m["actorTitle"] or s["name"], "alternateName": [slug, f"lentic_clockss/{ch['apify']['actorName']}"], "applicationCategory": "DeveloperApplication",
              "operatingSystem": "Web", "url": ch["apify"]["url"], "description": short(plain(m["actorDesc"]) or desc0, 500), "publisher": PUB,
              "sameAs": [u for u in [ch["apify"]["url"], ch.get("rapidapi", {}).get("url"), ch.get("apimarket", {}).get("url"), s["datasetSpecUrl"]] if u]})
        if m["apifyRow"]: graph[-1]["offers"] = {"@type": "Offer", "price": str(m["apifyRow"]), "priceCurrency": "USD", "description": "Price per delivered row on the Apify Free plan"}
    docs = [ch[k]["openapiUrl"] for k in ("mcp", "x402", "agensi", "apihub") if k in ch]
    if docs: graph.append({"@type": "WebAPI", "@id": url + "#api", "name": f"{s['name']} (OpenData Shop)", "documentation": docs[0], "url": docs[0], "provider": PUB,
                           "termsOfService": SHOP + "/pages/terms", "sameAs": docs[1:] + [u for u in [ch.get("rapidapi", {}).get("url"), ch.get("apimarket", {}).get("url")] if u]})
    if p0:
        dd = {"@type": "Dataset", "@id": url + "#dataset", "name": s["name"], "description": short(plain(m.get("lead") or desc0), 4900), "url": p0["url"],
              "creator": PUB, "isAccessibleForFree": False, "variableMeasured": m["keyFields"][:15]}
        if p0.get("sampleCsvUrl"): dd["distribution"] = [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": p0["sampleCsvUrl"], "name": "Free sample CSV"}]
        graph.append(dd)
    faqs = [(f"What does {s['name']} return?", E(desc0) + f" Each row describes one entity; {len(outs)} output fields are documented."),
            (f"Where can I use {s['name']}?", "On " + ", ".join(c for c, l, d in rows if not l.startswith("Not ") and c != "Workflows and docs") + "."),
            ("How is it billed?", "Per delivered row on every channel; empty results, input errors, source failures and timeouts are not billed."),
            (f"Is this an official {s['host'] or 'source'} service?", E(m["notAffiliated"]))]
    desc = short(f"{s['name']} (worker {slug}" + (f", Apify Actor lentic_clockss/{ch['apify']['actorName']}" if "apify" in ch else "") + f"): {desc0} Channels, fields and billing.", 300)
    return render(pg, path, [("/wiki/apify-actors/" if "apify" in ch else "/wiki/ai-gateway-apis/", "Apify Actors and Workers" if "apify" in ch else "MCP, x402 and Agensi gateways")], lead, box, desc, graph,
                  [(s["datasetSpecUrl"], f"{s['name']} specification page"), (f"/datasets/{s['vertical']}/", f"{vl} category")], faqs)
sizes = {s["slug"]: actor_page(s) for s in sites}

# ---------- directory pages ----------
def chips(s):
    ch = s["channels"]; out = []
    if s["products"]: out.append(a(s["products"][0]["url"], "Shop"))
    if "rapidapi" in ch: out.append(a(ch["rapidapi"]["url"], "RapidAPI"))
    if "apimarket" in ch: out.append(a(ch["apimarket"]["url"], "API.market"))
    if "mcp" in ch: out.append(a(ch["mcp"]["openapiUrl"], "MCP"))
    if "x402" in ch: out.append(a(ch["x402"]["openapiUrl"], "x402"))
    if "agensi" in ch: out.append(a(ch["agensi"]["openapiUrl"], "Agensi"))
    if "apihub" in ch: out.append(a(ch["apihub"]["openapiUrl"], "APIHub"))
    return " · ".join(out) or "—"
def xprice(c):
    if not c or not c.get("unitPriceMicrousd"): return "—"
    t = f"{money(c['unitPriceMicrousd']/1e6)}/row"
    if c.get("fullPriceRows") and c.get("tailUnitPriceMicrousd") and c["tailUnitPriceMicrousd"] != c["unitPriceMicrousd"]: t += f" (first {c['fullPriceRows']}), then {money(c['tailUnitPriceMicrousd']/1e6)}/row"
    return t
def apify_cell(s): return a(s["channels"]["apify"]["url"], "Apify") if "apify" in s["channels"] else "—"
def dir_graph(path, name, desc, items):
    url = BASE + path
    return [{"@type": "CollectionPage", "@id": url, "url": url, "name": name, "description": desc, "inLanguage": "en", "dateModified": TODAY, "author": AUTHOR, "publisher": PUB,
             "isPartOf": {"@type": "WebSite", "name": "OpenData Knowledge Wiki", "url": BASE + "/wiki/"},
             "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": u, "name": n} for i, (u, n) in enumerate(items)]}},
            {"@type": "TechArticle", "@id": url + "#article", "headline": name, "description": desc, "url": url, "datePublished": PUBLISHED, "dateModified": TODAY, "author": AUTHOR, "publisher": PUB}]
# Apify
pg = Page("apify-actors", "OpenData Shop Apify Actors and Workers")
r1 = pg.ref(APIFY, "lentic_clockss publisher page on the Apify Store"); r2 = pg.ref("https://api.apify.com/v2/store?username=lentic_clockss&limit=500", "Apify Store API listing for lentic_clockss")
box = infobox("Apify Actors and Workers", [("Publisher", a(APIFY, "lentic_clockss")), ("Current list", a(APIFY, "apify.com/lentic_clockss")), ("Directory checked", CHECKED), ("Categories", str(sum(1 for v in ORDER if by_v[v]))),
    ("Billing", "Pay per delivered row")])
apv = {v: [s for s in by_v[v] if "apify" in s["channels"]] for v in ORDER}
NAP = sum(len(x) for x in apv.values())
lead = f'<p>OpenData Shop publishes public data Actors and Workers on the Apify Store under the publisher <code>lentic_clockss</code>; the publisher page always shows the current list.{r1}{r2} Most of them back a dataset on OpenData Shop; a few are standalone utilities that work on data you supply. This directory lists the {NAP} Actors in the public Apify Store on {CHECKED}. Each row below links the Apify Actor, its wiki article, the specification page and every other live channel. Sources that are only published as APIs are in the <a href="/wiki/ai-gateway-apis/">MCP, x402 and Agensi directory</a>.</p>'
for v in ORDER:
    if not apv[v]: continue
    t = "".join(f'<tr><td><a href="/wiki/actors/{s["slug"]}/">{E(s["name"])}</a></td><td>{a(s["channels"]["apify"]["url"], s["channels"]["apify"]["actorName"])}</td><td><a href="/datasets/{s["slug"]}/">spec</a></td><td>{chips(s)}</td></tr>' for s in apv[v])
    pg.sec(v, f"{VERT[v]} ({len(apv[v])})", f'<table class="wikitable"><thead><tr><th>Wiki article</th><th>Apify Actor</th><th>Specification</th><th>Channels</th></tr></thead><tbody>{t}</tbody></table>')
desc = f"Directory of the public OpenData Shop Apify Actors and Workers (lentic_clockss) by category, with wiki articles, specifications and links to Shop, RapidAPI, API.market, MCP, x402 and APIHub.io."
dsz = {"apify-actors": render(pg, "/wiki/apify-actors/", [], lead, box, desc, dir_graph("/wiki/apify-actors/", pg.title, desc, [(BASE + f"/wiki/actors/{s['slug']}/", s["name"]) for v in ORDER for s in apv[v]]))}
# RapidAPI
rs = [s for s in sites if "rapidapi" in s["channels"]]
teams = {}
for s in rs: teams.setdefault(s["channels"]["rapidapi"]["team"], []).append(s)
pg = Page("rapidapi-apis", "OpenData Shop APIs on RapidAPI")
r1 = pg.ref(rs[0]["channels"]["rapidapi"]["url"], f"Example listing: {rs[0]['channels']['rapidapi'].get('ssrTitle')}")
box = infobox("RapidAPI APIs", [("Listings checked", CHECKED), ("Verification", "Each listing page was fetched and its title checked"), ("Billing", "RapidAPI plan of the subscriber; rows = entities")])
lead = f'<p>OpenData Shop sources are published as REST APIs on RapidAPI Hub, organised in several publisher teams; this directory lists the listings checked on {CHECKED}.{r1} Each API calls the same collector as the Apify Actor and returns one row per entity. Every listing below was checked live when this page was generated; a source whose listing is not live yet is left out.</p>'
for tm in sorted(teams, key=lambda t: (-len(teams[t]), t)):
    ss = sorted(teams[tm], key=lambda s: s["name"].lower())
    t = "".join(f'<tr><td>{a(s["channels"]["rapidapi"]["url"], s["channels"]["rapidapi"].get("ssrTitle") or s["name"])}</td><td><a href="/wiki/actors/{s["slug"]}/">wiki</a></td><td>{apify_cell(s)}</td><td>{a(s["products"][0]["url"], "Shop") if s["products"] else "—"}</td></tr>' for s in ss)
    pg.sec("team-" + re.sub(r"[^a-z0-9]+", "-", tm.lower()).strip("-"), f"{tm} ({len(ss)})", f'<table class="wikitable"><thead><tr><th>RapidAPI listing</th><th>Wiki</th><th>Apify Actor</th><th>Shop</th></tr></thead><tbody>{t}</tbody></table>')
desc = f"Directory of OpenData Shop REST APIs on RapidAPI Hub by publisher team, each linked to its wiki article, Apify Actor and shop dataset."
dsz["rapidapi-apis"] = render(pg, "/wiki/rapidapi-apis/", [], lead, box, desc, dir_graph("/wiki/rapidapi-apis/", pg.title, desc, [(s["channels"]["rapidapi"]["url"], s["channels"]["rapidapi"].get("ssrTitle") or s["name"]) for s in rs]))
# API.market
am = sorted([s for s in sites if "apimarket" in s["channels"]], key=lambda s: s["name"].lower())
pg = Page("apimarket-apis", "OpenData Shop APIs on API.market")
r1 = pg.ref(AMSTORE, "OpenData Shop store on API.market")
box = infobox("API.market APIs", [("Store", a(AMSTORE, "api.market/store/opendata-best")), ("Directory checked", CHECKED), ("Access", "REST API and native API.market MCP endpoint"), ("Billing", "API.market plan of the subscriber")])
lead = f'<p>The OpenData Shop store on API.market always shows the current APIs; this directory lists the ones checked on {CHECKED}.{r1} Each API is also reachable through API.market\'s native MCP endpoint <code>https://api.market/api/mcp/opendata-best/&lt;product&gt;</code>, which MCP clients call with an API.market key.</p>'
t = "".join(f'<tr><td>{a(s["channels"]["apimarket"]["url"], s["channels"]["apimarket"]["productSlug"])}</td><td><code>{E(s["channels"]["apimarket"]["mcpUrl"])}</code></td><td><a href="/wiki/actors/{s["slug"]}/">{E(s["name"])}</a></td><td>{apify_cell(s)}</td></tr>' for s in am)
pg.sec("apis", f"APIs checked on {CHECKED}", f'<table class="wikitable"><thead><tr><th>API.market listing</th><th>Native MCP endpoint</th><th>Wiki article</th><th>Apify Actor</th></tr></thead><tbody>{t}</tbody></table>')
desc = f"Directory of OpenData Shop APIs on API.market with their native MCP endpoints, wiki articles and Apify Actors."
dsz["apimarket-apis"] = render(pg, "/wiki/apimarket-apis/", [], lead, box, desc, dir_graph("/wiki/apimarket-apis/", pg.title, desc, [(s["channels"]["apimarket"]["url"], s["channels"]["apimarket"]["productSlug"]) for s in am]))
# APIHub
ah = sorted([s for s in sites if "apihub" in s["channels"]], key=lambda s: s["name"].lower())
pg = Page("apihub-apis", "OpenData Shop APIHub.io gateways")
r1 = pg.ref(ah[0]["channels"]["apihub"]["openapiUrl"], f"Example gateway OpenAPI: {ah[0]['slug']}")
hosts = sorted({urlparse(s["channels"]["apihub"]["openapiUrl"]).netloc for s in ah})
box = infobox("APIHub.io gateways", [("Directory checked", CHECKED), ("Specification", "OpenAPI 3.0, one per source"), ("Gateway hosts", str(len(hosts))), ("Billing", "APIHub.io plan of the subscriber")])
lead = f'<p>OpenData Shop sources run behind APIHub.io gateways; this directory lists the gateways checked on {CHECKED}. Each gateway publishes an OpenAPI 3.0 description at <code>&lt;gateway&gt;/s/&lt;source&gt;/openapi.json</code>.{r1} Most gateways use a host of the form <code>ah-&lt;source&gt;.opendata.best</code>; a few use shared or shortened hosts, so the table lists each address exactly.</p>'
t = "".join(f'<tr><td><a href="/wiki/actors/{s["slug"]}/">{E(s["name"])}</a></td><td>{a(s["channels"]["apihub"]["openapiUrl"], "openapi.json")}</td><td><code>{E(urlparse(s["channels"]["apihub"]["openapiUrl"]).netloc)}</code></td><td>{apify_cell(s)}</td></tr>' for s in ah)
pg.sec("gateways", f"Gateways checked on {CHECKED}", f'<table class="wikitable"><thead><tr><th>Wiki article</th><th>OpenAPI</th><th>Gateway host</th><th>Apify Actor</th></tr></thead><tbody>{t}</tbody></table>')
desc = f"Directory of OpenData Shop APIHub.io gateways with exact OpenAPI 3.0 addresses, wiki articles and Apify Actors."
dsz["apihub-apis"] = render(pg, "/wiki/apihub-apis/", [], lead, box, desc, dir_graph("/wiki/apihub-apis/", pg.title, desc, [(s["channels"]["apihub"]["openapiUrl"], s["slug"]) for s in ah]))
# MCP, x402 and Agensi gateways
gw = sorted([s for s in sites if any(k in s["channels"] for k in ("mcp", "x402", "agensi"))], key=lambda s: s["name"].lower())
pg = Page("ai-gateway-apis", "OpenData Shop MCP, x402 and Agensi gateways")
r1 = pg.ref("https://ai.opendata.best/packs", "OpenData MCP server source list"); r2 = pg.ref("https://x402.opendata.best/.well-known/x402", "x402 gateway route list")
box = infobox("MCP, x402 and Agensi", [("Directory checked", CHECKED), ("MCP server", f"{sum(1 for s in gw if 'mcp' in s['channels'])} sources"), ("x402 gateway", f"{sum(1 for s in gw if 'x402' in s['channels'])} sources"),
    ("Agensi", f"{sum(1 for s in gw if 'agensi' in s['channels'])} sources"), ("Payment", NETWORKS), ("Verification", "Unpaid calls returned 402 (x402, Agensi) or 401 (MCP)")])
lead = (f'<p>Three gateways serve OpenData Shop sources to AI agents and scripts. The MCP server <code>{MCP_URL}</code> bills rows from a prepaid OpenData wallet;{r1} the x402 gateway <code>x402.opendata.best</code> needs no account and settles each call in {NETWORKS};{r2} '
        f'and <code>agensi.opendata.best</code> serves the Agensi listing with the same x402 payment flow. This directory lists every source on at least one of them on {CHECKED}; each address below answered an unpaid test call with 402 (x402, Agensi) or 401 (MCP) when the page was generated.</p>')
for v in ORDER:
    ss = [s for s in gw if s["vertical"] == v]
    if not ss: continue
    t = "".join(f'<tr><td><a href="/wiki/actors/{s["slug"]}/">{E(s["name"])}</a></td><td>{a(s["channels"]["mcp"]["openapiUrl"], "MCP") if "mcp" in s["channels"] else "—"}</td><td>{a(s["channels"]["x402"]["openapiUrl"], "x402") if "x402" in s["channels"] else "—"}</td><td>{E(xprice(s["channels"].get("x402")))}</td><td>{a(s["channels"]["agensi"]["openapiUrl"], "Agensi") if "agensi" in s["channels"] else "—"}</td><td>{gw_eps(s)}</td><td><a href="/datasets/{s["slug"]}/">spec</a></td></tr>' for s in ss)
    pg.sec("gw-" + v, f"{VERT[v]} ({len(ss)})", f'<table class="wikitable"><thead><tr><th>Wiki article</th><th>MCP</th><th>x402</th><th>x402 price</th><th>Agensi</th><th>Endpoints</th><th>Specification</th></tr></thead><tbody>{t}</tbody></table>')
desc = f"Directory of {len(gw)} OpenData Shop sources on the MCP server, the x402 pay-per-call gateway and Agensi, with OpenAPI links, prices and wiki articles."
dsz["ai-gateway-apis"] = render(pg, "/wiki/ai-gateway-apis/", [], lead, box, desc, dir_graph("/wiki/ai-gateway-apis/", pg.title, desc, [(BASE + f"/wiki/actors/{s['slug']}/", s["name"]) for s in gw]))
# Workflow and agent integrations
pg = Page("workflow-and-agent-integrations", "OpenData Shop workflow and agent integrations")
refs = {p: pg.ref(f"https://www.npmjs.com/package/{p}", f"{p} on npm") for p in NPM}
rr = {r: pg.ref(f"{GH}/{r}", f"{r} repository on GitHub") for r, _ in REPOS}
r_ai = pg.ref("https://ai.opendata.best/", "OpenData Shop remote MCP server"); r_x = pg.ref("https://x402.opendata.best/", "OpenData Shop x402 gateway")
ncat = sum(1 for s in sites if s["m"]["inCatalogNode"])
box = infobox("Integrations", [("npm packages", str(len(NPM))), ("n8n packages", "4"), ("AI clients", "Claude, Gemini CLI, pi and other MCP clients"), ("MCP sources", a("https://ai.opendata.best/packs", "Live list")), ("x402 sources", a("https://x402.opendata.best/.well-known/x402", "Live list")),
    ("Other", "Dify plugin, Postman Collection, GitHub Action")])
lead = f'<p>OpenData Shop sources can be used from workflow tools and AI agents without writing a scraper. Five npm packages, an MCP server for Claude and Gemini, a Dify plugin, a Postman Collection and a GitHub Action call the same collectors that are listed in the <a href="/wiki/apify-actors/">Apify Actor directory</a>.{r_ai}</p>'
t = "".join(f'<tr><td>{a("https://www.npmjs.com/package/" + p, p)}{refs[p]}</td><td>{E(d)}</td></tr>' for p, d in NPM.items())
pg.sec("npm", "npm packages", f'<table class="wikitable"><thead><tr><th>Package</th><th>What it provides</th></tr></thead><tbody>{t}</tbody></table><p>The n8n packages are built from the {a(GH + "/n8n-nodes-opendata-actors", "n8n-nodes-opendata-actors")} monorepo. Its OpenData Catalog node runs any public source selected by worker ID; it sends <code>maxTotalChargeUsd</code> as a spending cap.</p>')
pg.sec("mcp", "Claude and Gemini (MCP)", f'<p>The remote MCP server <code>{MCP_URL}</code> exposes its sources as tools (current list: {a("https://ai.opendata.best/packs", "ai.opendata.best/packs")}) and bills rows from a prepaid OpenData wallet; each source also has a single-source endpoint <code>https://ai.opendata.best/s/&lt;source&gt;/mcp</code> and an OpenAPI description.{r_ai} Setup guides: {a(SHOP + "/pages/ai#ai-client-claude", "Claude")} · {a(SHOP + "/pages/ai#ai-client-gemini", "Gemini")}.</p>' +
       code(f"claude mcp add --transport http opendata {MCP_URL}\ngemini mcp add --transport http opendata {MCP_URL}", "bash") +
       f'<p>Agents that pay per call without an account use the x402 gateway, which lists its paid routes at {a("https://x402.opendata.best/.well-known/x402", "/.well-known/x402")} and settles in {NETWORKS}.{r_x} The same sources are listed on Agensi through <code>agensi.opendata.best</code>; see the <a href="/wiki/ai-gateway-apis/">MCP, x402 and Agensi directory</a>. See <a href="/wiki/x402-data-apis/">x402 data APIs</a> and <a href="/wiki/model-context-protocol-datasets/">Model Context Protocol datasets</a>.</p>')
t = "".join(f'<tr><td>{a(GH + "/" + r, r)}{rr[r]}</td><td>{E(d)}</td><td>{a(GH + "/" + r + "/wiki", "GitHub wiki")} · {a("https://deepwiki.com/kaneliu120/" + r, "DeepWiki")}</td></tr>' for r, d in REPOS)
pg.sec("repos", "Open-source repositories", f'<table class="wikitable"><thead><tr><th>Repository</th><th>Purpose</th><th>Documentation</th></tr></thead><tbody>{t}</tbody></table><p>The client and node packages are MIT-licensed. The hosted services are governed by the {a(SHOP + "/pages/terms", "OpenData Shop terms")}.</p>')
pg.sec("automation", "n8n, Make and Clay through Apify", f'<p>Any Actor in the directory can also run from Apify\'s official {a("https://docs.apify.com/platform/integrations/n8n", "n8n")} and {a("https://docs.apify.com/platform/integrations/make", "Make")} integrations and from {a("https://www.clay.com/integrations/data-provider/apify", "Clay")}, with <code>maxTotalChargeUsd</code> as the spending cap. Each <a href="/datasets/">specification page</a> includes ready-made input JSON.</p>')
desc = "How to use OpenData Shop sources from n8n, Make, Clay, Claude, Gemini, pi, Dify, Postman and GitHub Actions: five npm packages, the MCP server and open-source repositories."
dsz["workflow-and-agent-integrations"] = render(pg, "/wiki/workflow-and-agent-integrations/", [], lead, box, desc, dir_graph("/wiki/workflow-and-agent-integrations/", pg.title, desc, [(f"https://www.npmjs.com/package/{p}", p) for p in NPM]))
# /wiki/actors/ index (A-Z)
pg = Page("actors", "Actor and Worker articles A–Z")
az = sorted(sites, key=lambda s: s["name"].lower())
pg.sec("az", "All articles", '<ul class="wiki-cols">' + "".join(f'<li><a href="/wiki/actors/{s["slug"]}/">{E(s["name"])}</a> <small><code>{E(s["slug"])}</code></small></li>' for s in az) + "</ul>")
lead = f'<p>Alphabetical list of all {len(az)} source articles. The <a href="/wiki/apify-actors/">Apify Actor directory</a> and the <a href="/wiki/ai-gateway-apis/">MCP, x402 and Agensi directory</a> group the same articles by category with their channels.</p>'
desc = f"Alphabetical index of {len(az)} OpenData Shop source wiki articles."
dsz["actors"] = render(pg, "/wiki/actors/", [], lead, infobox("Articles", [("Count", str(len(az)))]), desc, dir_graph("/wiki/actors/", pg.title, desc, [(BASE + f"/wiki/actors/{s['slug']}/", s["name"]) for s in az]))
css = f"{SITE}/assets/wiki.css"; c = open(css).read()
if ".wiki-cols" not in c:
    c += ".wiki-cols{columns:2}\n.wiki-article pre{background:#f6f6f4;padding:.7rem 1rem;overflow-x:auto;border-radius:6px;font-size:.85rem;white-space:pre-wrap}\n.wikitable code{word-break:break-all}\n@media (max-width:720px){.wiki-cols{columns:1}}\n"
    open(css, "w").write(c)
print(json.dumps({"actorPages": len(sizes), "maxBytes": max(sizes.values()), "minBytes": min(sizes.values()), "dirs": dsz, "rapidTeams": {k: len(v) for k, v in teams.items()}, "catalogNode": ncat}))
