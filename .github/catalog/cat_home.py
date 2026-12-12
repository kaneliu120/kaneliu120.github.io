import json, sys, html, re
R, MODELS = sys.argv[1], json.load(open(sys.argv[2]))
man = json.load(open(sys.argv[3]))
VERT = [("real-estate","Real estate"),("ecommerce","E-commerce"),("social-ads","Social media & ads"),("food-delivery","Food delivery"),("travel","Travel"),("local-business","Local business"),("b2b","B2B & suppliers"),("jobs","Jobs & talent"),("events","Events & tickets"),("apps-developers","Apps & developers"),("finance","Finance & markets"),("automotive","Cars & vehicles"),("auctions","Auctions"),("sports-betting","Sports betting & lottery"),("data-tools","Data quality & web tools")]
shop = {s["slug"]: (s["products"][0]["url"] if s["products"] else None) for s in man["sites"] if s.get("hubListed")}
E = lambda x: html.escape(str(x), quote=True)
parts = ['<!-- products:start -->', '<section class="home-products">', f'<h2>All {len(MODELS)} public data sources in the catalog</h2>', '<p>Every source has a full specification page with inputs, output fields, a sample preview (or a note that the sample is pending), Claude and Gemini setup, workflow templates, pricing and FAQ. These are independent data services, not affiliated with or endorsed by the source websites.</p>']
for v, label in VERT:
    ms = sorted([(sl, m) for sl, m in MODELS.items() if m["vertical"] == v], key=lambda x: x[1]["title"].lower())
    if not ms: continue
    parts.append(f'<h3><a href="/datasets/{v}/">{E(label)}</a> ({len(ms)})</h3><ul class="home-plist">')
    for sl, m in ms:
        parts.append(f'<li><a href="/datasets/{sl}/">{E(m["title"])}</a>' + (f' · <a href="{E(shop[sl])}">order on OpenData Shop</a>' if shop.get(sl) else '') + '</li>')
    parts.append('</ul>')
parts += ['</section>', '<!-- products:end -->']
blk = "\n".join(parts)
p = f"{R}/index.md"; s = open(p).read()
if "<!-- products:start -->" in s: s = re.sub(r"<!-- products:start -->.*?<!-- products:end -->", lambda _: blk, s, flags=re.S)
else: s = s.replace("</section>", "</section>\n\n" + blk, 1) if '<section class="profile-intro">' in s else s + "\n" + blk
open(p, "w").write(s)
css = f"{R}/assets/datasets.css"; c = open(css).read()
if ".ds-detail" not in c:
    c += """
.ds-detail section { margin: 2rem 0; }
.ds-detail h2 { margin-top: 2.2rem; }
.ds-zh { font-size: 1.1rem; color: #555; margin: .2rem 0 .8rem; }
.ds-facts dl { display: grid; grid-template-columns: 11rem 1fr; gap: .4rem 1rem; }
.ds-facts dt { font-weight: 600; }
.ds-params td, .ds-params th { vertical-align: top; font-size: .9rem; }
.ds-params tr.ds-sec th { background: #f3efe8; text-align: left; }
.ds-sample td { font-size: .82rem; max-width: 28rem; word-break: break-word; }
.ds-detail pre { background: #f6f6f4; padding: .8rem 1rem; overflow-x: auto; border-radius: 6px; font-size: .85rem; white-space: pre-wrap; }
.ds-zhblock { border-left: 3px solid #d8cbb7; padding-left: 1rem; margin-top: 1.5rem; }
.ds-related { columns: 2; }
.ds-cta { font-weight: 600; }
.home-plist { columns: 2; font-size: .95rem; }
@media (max-width: 720px) { .ds-facts dl { grid-template-columns: 1fr; } .ds-related, .home-plist { columns: 1; } }
"""
    open(css, "w").write(c)
print("home ok", s.count("/datasets/"))
