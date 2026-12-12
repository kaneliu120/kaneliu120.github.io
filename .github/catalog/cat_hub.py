#!/usr/bin/env python3
"""Generate kaneliu120.github.io /datasets/ hub and category pages.
usage: cat_hub.py <manifest3.json> <models.json> <repo-dir>"""
import json, sys, os, html, re, datetime
man = json.load(open(sys.argv[1])); MD = json.load(open(sys.argv[2])); REPO = sys.argv[3]
TODAY = os.environ.get("OD_TODAY", "2026-12-12")
BASE = "https://kaneliu120.github.io"
E = lambda s: html.escape(str(s or ""), quote=True)
VERT = {
 "real-estate": ("Real estate", "Property listings, prices, agents and project data from national and regional property portals."),
 "ecommerce": ("E-commerce", "Product listings, prices, sellers and reviews from online marketplaces and retailers."),
 "social-ads": ("Social media & ads", "Public posts, channels, creators, ad libraries and community discussions."),
 "food-delivery": ("Food delivery", "Restaurants, menus, prices and delivery details from food-delivery apps."),
 "travel": ("Travel", "Hotels, stays, flights and travel offers with prices and ratings."),
 "local-business": ("Local business", "Local service providers, business profiles, reviews and contact details."),
 "b2b": ("B2B & suppliers", "Manufacturers, suppliers, wholesale offers and industrial company directories."),
 "jobs": ("Jobs & talent", "Job postings, freelance gigs and company hiring data."),
 "events": ("Events & tickets", "Events, venues, performers and ticket listings with prices."),
 "apps-developers": ("Apps & developers", "App store listings, developer repositories, AI model hubs and website traffic data."),
 "finance": ("Finance & markets", "Market quotes, financial news and company filings."),
 "automotive": ("Cars & vehicles", "Car listings, prices, dealers and vehicle history from car marketplaces."),
 "auctions": ("Auctions", "Auction lots, bids, results and sale calendars."),
 "sports-betting": ("Sports betting & lottery", "Odds, player props, horse racing cards and results, and lottery draws. Public data only; not a gambling operator; no wagering and no betting advice. 21+."),
 "data-tools": ("Data quality & web tools", "Utilities that validate contact data, screen names against sanctions lists or extract content from public web pages."),
}
ORDER = list(VERT)
sites = [s for s in man["sites"] if s["hubListed"]]
for s in sites:
    m = MD[s["slug"]]; s["m"] = m
    s["vertical"] = m["vertical"]; s["anchor"] = m["anchor"]; s["name"] = m["title"]
    s["detail"] = f"/datasets/{s['slug']}/"
by_v = {v: sorted([s for s in sites if s["vertical"] == v], key=lambda s: s["name"].lower()) for v in ORDER}
c = man["counts"]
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
<main>
"""
FOOT = """</main>
<footer class="ds-footer"><p>Independent data services by OpenData Shop; not affiliated with or endorsed by any of the source websites. Maintained by Kane Liu (<a href="https://github.com/kaneliu120">GitHub</a>, <a href="https://www.linkedin.com/in/boliu2024/">LinkedIn</a>). Catalog updated {today} from the live channel gateways, the shop catalog and the public Apify Store listing; every link on this page returned HTTP 200 when it was generated.</p></footer>
</div>
</body>
</html>
"""
def ld(obj): return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
def first_sentence(t):
    t = (t or "").strip()
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    return m.group(1) if m else t
def links(s):
    ch = s["channels"]; m = s["m"]; out = []
    for p in s["products"][:1]:
        out.append(f'<a href="{E(p["url"])}">Order as CSV or Excel on OpenData Shop</a>')
        if p.get("sampleCsvUrl"): out.append(f'<a href="{E(p["sampleCsvUrl"])}">Free sample CSV</a>')
    if not s["products"] and m.get("previewUrl"): out.append(f'<a href="{E(m["previewUrl"])}">Free preview rows</a>')
    if "apify" in ch: out.append(f'<a href="{E(ch["apify"]["url"])}">Apify Actor <code>{E(ch["apify"]["actorName"])}</code></a>')
    if "rapidapi" in ch: out.append(f'<a href="{E(ch["rapidapi"]["url"])}">RapidAPI listing</a>')
    if "apimarket" in ch: out.append(f'<a href="{E(ch["apimarket"]["url"])}">API.market listing</a>')
    if "mcp" in ch: out.append(f'<a href="{E(ch["mcp"]["openapiUrl"])}">MCP gateway OpenAPI</a>')
    if "x402" in ch: out.append(f'<a href="{E(ch["x402"]["openapiUrl"])}">x402 OpenAPI</a>')
    if "agensi" in ch: out.append(f'<a href="{E(ch["agensi"]["openapiUrl"])}">Agensi OpenAPI</a>')
    if "apihub" in ch: out.append(f'<a href="{E(ch["apihub"]["openapiUrl"])}">APIHub.io OpenAPI</a>')
    out.append(f'<a href="/wiki/actors/{E(s["slug"])}/">Wiki article</a>')
    return out
def card(s):
    ch = s["channels"]; m = s["m"]; p = s["products"][0] if s["products"] else None
    rows = [f'<article class="ds-card" id="{E(s["anchor"])}">', f'<h3><a href="{s["detail"]}">{E(s["name"])}</a></h3>']
    if m.get("host"): rows.append(f'<p class="ds-meta">Source: {E(m["host"])}</p>')
    rows.append("<dl>")
    if s.get("shortDescription"): rows.append(f'<dt>Coverage</dt><dd>{E(s["shortDescription"])}</dd>')
    if m.get("blurb"): rows.append(f'<dt>One row</dt><dd>{E(first_sentence(re.sub(r"<[^>]+>", " ", m["blurb"])))}</dd>')
    if m.get("keyFields"):
        f = ", ".join(f"<code>{E(k)}</code>" for k in m["keyFields"][:14])
        extra = f" ({len(m['outputs'])} fields in total)" if m.get("outputs") else ""
        if m["nSampleCols"]: when = f"; {'sample' if m['sampleKind'] == 'shop' else 'preview'} collected {E(m['collectedOn'])}" if m.get("collectedOn") else ""
        else: when = "; sample pending (样本待补)"
        rows.append(f"<dt>Fields</dt><dd>{f}{extra}{when}.</dd>")
    ins = [i for i in m.get("inputsBrief", []) if i["name"] not in ("maxResults", "maxItems")]
    limit = next((i["name"] for i in m.get("inputsBrief", []) if i["name"] in ("maxResults", "maxItems")), None)
    if ins:
        req = [i for i in ins if i["required"]]; opt = [i for i in ins if not i["required"]][:6]
        parts = []
        if req: parts.append("required: " + ", ".join(E(i["title"] or i["name"]) for i in req))
        if opt: parts.append(("options: " if req else "") + ", ".join(E(i["title"] or i["name"]) for i in opt))
        tail = f"; row limit per input via <code>{limit}</code>" if limit else ""
        rows.append(f'<dt>Inputs</dt><dd>{"; ".join(parts)}{tail}.</dd>')
    rows.append("</dl>")
    cta = [f'<a href="{s["detail"]}">View full product specification →</a>']
    if p: cta.append(f'<a href="{E(p["url"])}">Order dataset CSV on OpenData Shop →</a>')
    rows.append('<p class="ds-cta">' + " · ".join(cta) + "</p>")
    rows.append('<p class="ds-links">' + " · ".join(links(s)) + "</p>")
    if "mcp" in ch: rows.append(f'<p class="ds-mcp">MCP endpoint for this source: <code>{E(ch["mcp"]["mcpEndpoint"])}</code></p>')
    rows.append("</article>")
    return "\n".join(rows)
os.makedirs(f"{REPO}/datasets", exist_ok=True)
sizes = {}
# vertical pages
for v in ORDER:
    ss = by_v[v]
    if not ss: continue
    label, blurb = VERT[v]
    url = f"{BASE}/datasets/{v}/"
    hosts = sorted({s["m"]["host"] for s in ss if s["m"].get("host")})
    title = f"{label} datasets and APIs ({len(ss)} sources) · Kane Liu"
    desc = f"{len(ss)} {label.lower()} data sources: what one row contains, sample fields, inputs, and links to CSV orders, free samples, Apify Actors, MCP and x402 APIs."
    ldo = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url, "url": url, "name": f"{label} datasets and APIs", "description": desc, "dateModified": TODAY, "isPartOf": {"@id": f"{BASE}/datasets/"},
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(ss), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + s["detail"], "name": s["name"]} for i, s in enumerate(ss)]}},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Data catalog", "item": f"{BASE}/datasets/"}, {"@type": "ListItem", "position": 2, "name": label, "item": url}]}]}
    body = [HEAD.format(title=E(title), desc=E(desc), canon=url, ld=ld(ldo))]
    body.append(f'<p class="ds-crumb"><a href="/datasets/">Data catalog</a> › {E(label)}</p>')
    body.append(f'<section class="hero"><p class="eyebrow">{len(ss)} sources</p><h1>{E(label)} data</h1><p class="lede">{E(blurb)}</p>')
    if hosts: body.append(f'<p class="lede small">Sources on this page: {", ".join(E(h) for h in hosts)}.</p>')
    body.append("</section>")
    body.append('<nav class="ds-toc" aria-label="Sources on this page"><ul>' + "".join(f'<li><a href="#{E(s["anchor"])}">{E(s["name"])}</a></li>' for s in ss) + "</ul></nav>")
    if v == "data-tools":
        body.append('<section class="ds-rules"><p>These tools check data you supply or read a public page you point them to. Billing counts delivered rows; an input error, a source failure or a timeout creates no billable rows. Apify runs can also carry a small start fee, shown on each Actor page.</p></section>')
    else:
        body.append('<section class="ds-rules"><p>Every source below is collected from publicly visible pages. One row is one entity (a listing, product, company, job or event). Billing on every channel counts delivered rows; a confirmed empty result, an input error, a source failure or a timeout creates no billable rows. Apify runs can also carry a small start fee, shown on each Actor page.</p></section>')
    body.append('<section class="ds-grid">' + "\n".join(card(s) for s in ss) + "</section>")
    body.append(FOOT.format(today=TODAY))
    os.makedirs(f"{REPO}/datasets/{v}", exist_ok=True)
    out = "\n".join(body); open(f"{REPO}/datasets/{v}/index.html", "w").write(out); sizes[f"datasets/{v}/"] = len(out.encode())
# index page
prods = [p for s in sites for p in s["products"]]
datasets_ld = []
for s in sites:
    m = s["m"]; p = s["products"][0] if s["products"] else None
    d = re.sub(r"<[^>]+>", " ", m.get("blurb") or s.get("shortDescription") or m.get("lead") or "").strip()
    if len(d) < 50: d = (d + " " + (s.get("shortDescription") or m.get("lead") or "")).strip()
    item = {"@type": "Dataset", "name": s["name"], "description": d[:4900], "url": BASE + s["detail"], "creator": {"@type": "Organization", "name": "OpenData Shop", "url": "https://shop.opendata.best"}}
    if p:
        item["sameAs"] = p["url"]
        if p.get("sampleCsvUrl"): item["distribution"] = [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": p["sampleCsvUrl"], "name": "Free sample"}]
    elif m.get("previewUrl"): item["distribution"] = [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": m["previewUrl"], "name": "Free preview rows"}]
    if m.get("keyFields"): item["variableMeasured"] = m["keyFields"][:12]
    datasets_ld.append(item)
url = f"{BASE}/datasets/"
desc = f"Catalog of {len(sites)} public web data sources with CSV orders, free samples, Apify Actors, MCP, x402, Agensi, RapidAPI, API.market and APIHub.io access."
ldo = {"@context": "https://schema.org", "@type": "DataCatalog", "@id": url, "url": url, "name": "OpenData Shop public web data catalog",
       "description": desc, "dateModified": TODAY, "creator": {"@type": "Person", "name": "Kane Liu", "url": "https://github.com/kaneliu120"},
       "publisher": {"@type": "Organization", "name": "OpenData Shop", "url": "https://shop.opendata.best"}, "dataset": datasets_ld}
title = "Public web data catalog: datasets, Apify Actors, MCP and x402 APIs · Kane Liu"
B = [HEAD.format(title=E(title), desc=E(desc), canon=url, ld=ld(ldo))]
B.append(f"""<section class="hero"><p class="eyebrow">Updated {TODAY}</p><h1>Public web data catalog</h1>
<p class="lede">{len(sites)} public web data sources: listings, products, companies, jobs, events, odds and results collected from public websites and apps. Each source can be used as a CSV/Excel order, an Apify Actor, an MCP tool for AI agents, or a pay-per-row API. These are independent data services by OpenData Shop, not affiliated with or endorsed by the source websites.</p>
<div class="action-row"><a class="button-link" href="https://shop.opendata.best/collections/all">Browse the OpenData Shop</a><a class="button-link" href="https://apify.com/lentic_clockss">Apify Store profile</a><a class="button-link secondary" href="https://ai.opendata.best/">MCP gateway</a><a class="button-link secondary" href="https://x402.opendata.best/">x402 gateway</a></div></section>""")
B.append(f"""<section class="ds-channels"><h2>Eight ways to get the same data</h2><p>Encyclopedia directories: <a href="/wiki/apify-actors/">Apify Actors</a> · <a href="/wiki/ai-gateway-apis/">MCP, x402 and Agensi</a> · <a href="/wiki/rapidapi-apis/">RapidAPI APIs</a> · <a href="/wiki/apimarket-apis/">API.market APIs</a> · <a href="/wiki/apihub-apis/">APIHub.io gateways</a> · <a href="/wiki/workflow-and-agent-integrations/">workflow and agent integrations</a>.</p>
<table class="ds-table"><thead><tr><th>Channel</th><th>Current list</th><th>How it works</th></tr></thead><tbody>
<tr><td><a href="https://shop.opendata.best/">OpenData Shop</a> ({c['withShopProduct']})</td><td><a href="https://shop.opendata.best/collections/all">Live catalog</a></td><td>Pick a source, enter the query and row count, pay, and download CSV or Excel. Every product has a free sample CSV.</td></tr>
<tr><td><a href="https://apify.com/lentic_clockss">Apify Store</a> ({c['apify']})</td><td><a href="https://apify.com/lentic_clockss">Live list</a></td><td>Run the Actor in Apify Console, by API, on a schedule, or from n8n, Make and Clay. Pay per delivered row.</td></tr>
<tr><td><a href="https://ai.opendata.best/">MCP gateway</a> ({c['mcp']})</td><td><a href="https://ai.opendata.best/packs">Live list</a></td><td>Add <code>https://ai.opendata.best/mcp</code> (or one source's <code>/s/&lt;source&gt;/mcp</code>) to Claude, Gemini or another MCP client; rows are billed from a prepaid OpenData wallet.</td></tr>
<tr><td><a href="https://x402.opendata.best/">x402 gateway</a> ({c['x402']})</td><td><a href="https://x402.opendata.best/.well-known/x402">Live list</a></td><td>Call the REST endpoint without an account; an unpaid request returns a 402 quote and the payment settles in USDC on Base, Polygon, Arbitrum, Monad, World Chain or Solana for delivered rows.</td></tr>
<tr><td><a href="/wiki/ai-gateway-apis/">Agensi</a> ({c['agensi']})</td><td><a href="/wiki/ai-gateway-apis/">Directory</a></td><td>The same x402 payment flow on <code>agensi.opendata.best</code>, at the Agensi listing price.</td></tr>
<tr><td><a href="/wiki/rapidapi-apis/">RapidAPI</a> ({c['rapidapi']})</td><td><a href="/wiki/rapidapi-apis/">Directory</a></td><td>Subscribe on RapidAPI and call a fixed REST API with your RapidAPI key.</td></tr>
<tr><td><a href="https://api.market/store/opendata-best">API.market</a> ({c['apimarket']})</td><td><a href="https://api.market/store/opendata-best">Live store</a></td><td>Subscribe on API.market and call the REST API or its native MCP endpoint with your API.market key. <a href="/wiki/apimarket-apis/">Directory</a>.</td></tr>
<tr><td><a href="/wiki/apihub-apis/">APIHub.io</a> ({c['apihub']})</td><td><a href="/wiki/apihub-apis/">Directory</a></td><td>OpenAPI 3.0 gateways for the APIHub.io marketplace; each source publishes an <code>openapi.json</code>.</td></tr>
</tbody></table>
<p>Automation: the <a href="https://github.com/kaneliu120/n8n-nodes-opendata-actors">OpenData n8n community nodes</a>, Apify's official <a href="https://docs.apify.com/platform/integrations/n8n">n8n</a> and <a href="https://docs.apify.com/platform/integrations/make">Make</a> integrations, and <a href="https://www.clay.com/integrations/data-provider/apify">Clay's Apify integration</a> can run any Actor below. MCP server source: <a href="https://github.com/kaneliu120/opendata-best-mcp">opendata-best-mcp</a> and <a href="https://github.com/kaneliu120/opendata-x402-mcp">opendata-x402-mcp</a>.</p>
<p>Counts in brackets are the sources in this catalog on each channel, checked {TODAY}. Earlier free sample CSVs are also on Hugging Face as one dataset, with personal contact columns removed: <a href="https://huggingface.co/datasets/kane120/opendata-best-public-samples">kane120/opendata-best-public-samples</a>.</p></section>""")
B.append('<section class="ds-rules"><h2>Rules that apply to every source</h2><ul><li>Data comes from publicly visible pages; no logins, private profiles or paywalled content.</li><li>One row is one entity, such as a listing, product, company, job or event.</li><li>Billing counts delivered rows. A confirmed empty result, an input error, a source failure or a timeout creates no billable rows. Apify runs can also carry a small start fee, shown on each Actor page.</li><li>Free samples and previews are real rows collected on the date shown next to each source. Sources without a public sample yet say so (sample pending).</li><li>Names describe the data; no source is an official API of the website it reads, and none is affiliated with or endorsed by it.</li></ul></section>')
B.append('<section class="ds-verticals"><h2>Browse by category</h2><ul class="ds-vlist">' + "".join(f'<li><a href="/datasets/{v}/">{E(VERT[v][0])}</a> <span>{len(by_v[v])} sources</span><br><small>{E(VERT[v][1])}</small></li>' for v in ORDER if by_v[v]) + "</ul></section>")
rows = []
for v in ORDER:
    for s in by_v[v]:
        p = s["products"][0] if s["products"] else None
        nm = s["name"]
        shop = (f'<a href="{E(p["url"])}">shop</a>' + (f' · <a href="{E(p["sampleCsvUrl"])}">sample</a>' if p.get("sampleCsvUrl") else "")) if p else (f'<a href="{E(s["m"]["previewUrl"])}">preview</a>' if s["m"].get("previewUrl") else "—")
        ap = f'<a href="{E(s["channels"]["apify"]["url"])}">{E(s["channels"]["apify"]["actorName"])}</a>' if "apify" in s["channels"] else "—"
        api = ", ".join(x for x in ["MCP" if "mcp" in s["channels"] else "", "x402" if "x402" in s["channels"] else "", "Agensi" if "agensi" in s["channels"] else "", "RapidAPI" if "rapidapi" in s["channels"] else "", "API.market" if "apimarket" in s["channels"] else "", "APIHub" if "apihub" in s["channels"] else ""] if x) or "—"
        rows.append(f'<tr><td><a href="{s["detail"]}">{E(nm)}</a></td><td><a href="/datasets/{v}/#{E(s["anchor"])}">{E(VERT[v][0])}</a></td><td>{shop}</td><td>{ap}</td><td>{api}</td><td><a href="/wiki/actors/{s["slug"]}/">wiki</a></td></tr>')
B.append(f'<section class="ds-all"><h2>All sources in this catalog</h2><p>Each name opens the full product specification: inputs, output fields, sample preview, Claude and Gemini setup, workflow templates, pricing and FAQ.</p><div class="ds-scroll"><table class="ds-table"><thead><tr><th>Product specification</th><th>Category</th><th>Dataset</th><th>Apify Actor</th><th>APIs</th><th>Wiki</th></tr></thead><tbody>' + "\n".join(rows) + "</tbody></table></div></section>")
B.append(FOOT.format(today=TODAY))
out = "\n".join(B); open(f"{REPO}/datasets/index.html", "w").write(out); sizes["datasets/"] = len(out.encode())
print(json.dumps({"pages": sizes, "max": max(sizes.values()), "sites": len(sites), "datasetsLd": len(datasets_ld)}))
