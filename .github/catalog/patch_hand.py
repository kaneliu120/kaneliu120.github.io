#!/usr/bin/env python3
"""Small idempotent patches to hand-written pages that summarise the catalog. usage: patch_hand.py <repo> <manifest3.json> [<models.json>]"""
import json, re, sys
R, MAN = sys.argv[1], json.load(open(sys.argv[2]))
TODAY = "2026-12-12"; C = MAN["counts"]; N = len(MAN["sites"])
def sub(path, pairs, must=True):
    t = open(f"{R}/{path}").read(); t0 = t
    for a, b in pairs:
        if a in t: t = t.replace(a, b)
        elif must and b not in t: raise SystemExit(f"{path}: pattern not found: {a[:60]}")
    if t != t0: open(f"{R}/{path}", "w").write(t)
    return t != t0
out = {}
# wiki home: list the MCP / x402 / Agensi directory next to the other channel directories
t = open(f"{R}/wiki/index.html").read()
if "/wiki/ai-gateway-apis/" not in t:
    li = '<li><a href="/wiki/apify-actors/"><strong>Apify Actors and Workers</strong></a>'
    i = t.index(li); j = t.index("</li>", i) + 5
    t = t[:j] + '<li><a href="/wiki/ai-gateway-apis/"><strong>MCP, x402 and Agensi gateways</strong></a> — Directory of the sources on the MCP server, the x402 pay-per-call gateway and Agensi, with OpenAPI links and prices.</li>' + t[j:]
    def renum(m):
        items = json.loads("[" + m.group(1) + "]"); k = next(i for i, x in enumerate(items) if x["url"].endswith("/wiki/apify-actors/"))
        items.insert(k + 1, {"@type": "ListItem", "position": 0, "url": "https://kaneliu120.github.io/wiki/ai-gateway-apis/", "name": "MCP, x402 and Agensi gateways"})
        for n, x in enumerate(items): x["position"] = n + 1
        return '"itemListElement":' + json.dumps(items, ensure_ascii=False, separators=(",", ":")).replace('"@type":"ListItem","position"', '"@type":"ListItem","position"')
    t2, n = re.subn(r'"itemListElement":\[(\{"@type":"ListItem","position":1,"url":.*?)\](?=\}\})', renum, t, count=1)
    assert n == 1; t = t2
    open(f"{R}/wiki/index.html", "w").write(t); out["wiki/index.html"] = True
sub("wiki/index.html", [('"dateModified":"2026-12-08"', f'"dateModified":"{TODAY}"'), ("last updated 2026-12-08", f"last updated {TODAY}")], must=False)
# x402 article: live price range (TASK-127 lowered odds to $0.001 and added tail pricing)
out["x402"] = sub("wiki/x402-data-apis/index.html", [
    ("$0.002–$0.005 per delivered row</td>", "$0.001–$0.005 per delivered row; most routes charge that for the first 3 rows of a call and $0.001 per row after</td>"),
    ("priced at $0.002–$0.005 per row,", "priced at $0.001–$0.005 per row for the first rows of a call and $0.001 per row after,"),
    ("Between $0.002 and $0.005 per delivered row, depending on the route;", "Between $0.001 and $0.005 per delivered row, depending on the route (most routes charge that for the first 3 rows of a call and $0.001 per row after);"),
    ('"dateModified":"2026-12-08"', f'"dateModified":"{TODAY}"'), ("last updated 2026-12-08", f"last updated {TODAY}")])
# /zh/: Chinese pointer to the data catalog
z = open(f"{R}/zh/index.md").read()
blk = (f'<!-- catalog-zh:start -->\n<section class="language-panel">\n  <div class="language-copy">\n    <p class="eyebrow">数据目录</p>\n'
       f'    <h2>公开网页数据目录：{N} 个数据来源</h2>\n'
       f'    <p>每个来源都有一页完整说明（英文为主，附中文简介）：输入参数、输出字段、样本预览、各渠道链接和价格。渠道包括 OpenData Shop 网店（{C["withShopProduct"]} 个）、Apify（{C["apify"]} 个）、MCP 服务器（{C["mcp"]} 个）、x402 按次付费（{C["x402"]} 个）、Agensi（{C["agensi"]} 个）、RapidAPI（{C["rapidapi"]} 个）、API.market（{C["apimarket"]} 个）和 APIHub.io（{C["apihub"]} 个），{TODAY} 核对。'
       f'这些都是 OpenData Shop 的独立数据服务，与各数据来源网站没有隶属或背书关系。</p>\n'
       f'    <p><a href="/datasets/">打开数据目录</a> · <a href="/wiki/apify-actors/">Apify 目录</a> · <a href="/wiki/ai-gateway-apis/">MCP、x402 和 Agensi 目录</a> · <a href="/wiki/rapidapi-apis/">RapidAPI 目录</a></p>\n  </div>\n</section>\n<!-- catalog-zh:end -->\n')
if "<!-- catalog-zh:start -->" in z: z2 = re.sub(r"<!-- catalog-zh:start -->.*?<!-- catalog-zh:end -->\n", lambda _: blk, z, flags=re.S)
else: z2 = z.replace("</section>\n", "</section>\n\n" + blk, 1)
if z2 != z: open(f"{R}/zh/index.md", "w").write(z2); out["zh"] = True
# no OnlyFans mention anywhere on the site
out["zh102"] = sub("_zh_docs/102.md", [("订阅付费（Patreon/OnlyFans）", "订阅付费（Patreon 等会员订阅平台）")])
# /profile/: the product table mirrors the catalog; links point to the web pages (the products/*.md files only exist in the GitHub profile repo)
if len(sys.argv) > 3:
    MD = json.load(open(sys.argv[3])); BY = {s["slug"]: s for s in MAN["sites"]}
    VL = [("real-estate", "Real estate"), ("ecommerce", "E-commerce"), ("social-ads", "Social media & ads"), ("food-delivery", "Food delivery"), ("travel", "Travel"), ("local-business", "Local business"),
          ("b2b", "B2B & suppliers"), ("jobs", "Jobs & talent"), ("events", "Events & tickets"), ("apps-developers", "Apps & developers"), ("finance", "Finance & markets"), ("automotive", "Cars & vehicles"),
          ("auctions", "Auctions"), ("sports-betting", "Sports betting & lottery"), ("data-tools", "Data quality & web tools")]
    def cell(v, n=None):
        v = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(v or ""))).strip()
        if n and len(v) > n: v = v[: n - 1] + "…"
        return v.replace("|", "\\|")
    def first(t):
        m = re.match(r"(.+?[.!?])(\s|$)", (t or "").strip()); return m.group(1) if m else (t or "")
    B = ["## Data products", "", f"All {N} public sources, each with a web specification page on [kaneliu120.github.io/datasets](https://kaneliu120.github.io/datasets/) (checked {TODAY}). Independent data services; not affiliated with or endorsed by the source websites.", ""]
    for v, lab in VL:
        ms = sorted([(sl, m) for sl, m in MD.items() if m["vertical"] == v], key=lambda x: x[1]["title"].lower())
        if not ms: continue
        B += [f"### {lab} ({len(ms)})", "", "| Product | What one row is | Key inputs | Key outputs | Links |", "|---|---|---|---|---|"]
        for sl, m in ms:
            s = BY[sl]; ch = s["channels"]; p = s["products"][0] if s["products"] else None
            ki = ", ".join(f"`{i['name']}`" for i in m["inputsBrief"] if i["name"] not in ("maxResults", "maxItems"))[:0] or ", ".join(f"`{i['name']}`" for i in [i for i in m["inputsBrief"] if i["name"] not in ("maxResults", "maxItems")][:5])
            ko = ", ".join(f"`{k}`" for k in m["keyFields"][:6])
            lk = [f"[spec](https://kaneliu120.github.io/datasets/{sl}/)", f"[wiki](https://kaneliu120.github.io/wiki/actors/{sl}/)"]
            if p: lk.append(f"[shop]({p['url']})")
            if p and p.get("sampleCsvUrl"): lk.append(f"[sample CSV]({p['sampleCsvUrl']})")
            elif m.get("previewUrl"): lk.append(f"[preview]({m['previewUrl']})")
            if "apify" in ch: lk.append(f"[Apify]({ch['apify']['url']})")
            if "x402" in ch: lk.append(f"[x402]({ch['x402']['openapiUrl']})")
            if "rapidapi" in ch: lk.append(f"[RapidAPI]({ch['rapidapi']['url']})")
            if "apimarket" in ch: lk.append(f"[API.market]({ch['apimarket']['url']})")
            B.append(f"| **{cell(m['title'])}** | {cell(first(m['blurb'] or m['lead']), 160)} | {ki} | {ko} | {' · '.join(lk)} |")
        B.append("")
    p = open(f"{R}/profile.md").read()
    p2, n = re.subn(r"## Data products\n.*?(?=\*\*Rules for every source:\*\*)", lambda _: "\n".join(B) + "\n", p, flags=re.S)
    assert n == 1
    agrow = "| **Agensi** | The x402 sources listed on Agensi, same pay-per-row flow at the Agensi price. | [Directory](https://kaneliu120.github.io/wiki/ai-gateway-apis/) |\n"
    if "| **Agensi** |" not in p2: p2 = p2.replace("| **Hugging Face** |", agrow + "| **Hugging Face** |", 1)
    if p2 != p: open(f"{R}/profile.md", "w").write(p2); out["profile"] = True
# English industry docs: the "source" links pointed at Chinese .md files that are not published; point them at the published Chinese page
import glob, os
for f in glob.glob(f"{R}/_en_docs/*.md"):
    t = open(f).read(); t2 = t
    for m in re.finditer(r"\]\(\.\./(03-行业评估-[^)]+\.md)\)", t):
        zh = [z for z in glob.glob(f"{R}/_zh_docs/*.md") if f'source_file: "{m.group(1)}"' in open(z).read()]
        if len(zh) == 1: t2 = t2.replace(m.group(0), f"](/zh/{os.path.basename(zh[0])[:-3]}/)")
    if t2 != t: open(f, "w").write(t2); out.setdefault("enDocs", []).append(os.path.basename(f))
print(json.dumps(out))
