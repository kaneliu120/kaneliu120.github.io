#!/usr/bin/env python3
"""Stop when a catalog page shows a sample row that nobody collected.

usage: check_rows.py <github.io repo> <manifest> <shop-samples.json> <pack>

Reads the finished pages, not the generator's data, and compares every shown value with the raw file the
shop serves (shop-samples.json, written by shop_samples.py) or, for a source without a shop product, with
the dated gateway preview in the pack. Exit code 1 lists every page that does not match.
"""
import html, json, os, re, sys
from samplefilter import PEOPLE, PLACE, denied, mask, private_seller, show
from shopcolumns import drop_keys

repo, man_in, smp_in, pack_in = sys.argv[1:5]
man = json.load(open(man_in)); S = json.load(open(smp_in))["samples"]
preview = {r["slug"]: r.get("preview") for r in json.load(open(pack_in))}
bad, seen = [], {"shop": 0, "preview": 0, "people": 0, "pending": 0, "privateSellers": 0}
rows_checked = values_checked = 0


def text(fragment): return html.unescape(re.sub(r"<[^>]+>", "", fragment))
def squeeze(v): return re.sub(r"\s+", " ", v).strip()


def table(section):
    """-> (column names, rows) of the transposed table on the page"""
    t = re.search(r'<div class="ds-scroll ds-sample"><table.*?</table></div>', section, re.S)
    if not t: return [], []
    lines = [[text(c) for c in re.findall(r"<td>(.*?)</td>", tr, re.S)] for tr in re.findall(r"<tr>(<td>.*?)</tr>", t.group(0), re.S)]
    n = len(re.findall(r"<th>Row \d+</th>", t.group(0)))
    if any(len(x) != n + 1 for x in lines): raise ValueError("table is not rectangular")
    return [x[0] for x in lines], [[x[i + 1] for x in lines] for i in range(n)]


def delivered(v):
    return json.dumps(drop_keys(json.loads(v)), ensure_ascii=False, separators=(",", ":")) if '"leadAbsences"' in v and v[:1] in "[{" else v


def same(shown, want):
    return shown == want or (shown.endswith("…") and len(shown) == 140 and want.startswith(shown[:-1]))


def compare(slug, cols, shown, header, raw, norm=lambda c, v: mask(v)):
    """row i on the page must be row i of the source, value by value"""
    global rows_checked, values_checked
    if len(shown) > len(raw): bad.append(f"{slug}: {len(shown)} rows shown, the source has {len(raw)}"); return
    for c in cols:
        if c not in header: bad.append(f"{slug}: column {c!r} is not in the source"); return
    pos = [header.index(c) for c in cols]
    for i, row in enumerate(shown):
        rows_checked += 1
        for c, k, v in zip(cols, pos, row):
            values_checked += 1
            r = raw[i][k] if k < len(raw[i]) else ""
            if not same(v, squeeze(norm(c, r))): bad.append(f"{slug}: row {i + 1} {c!r} shows {v[:60]!r}, the source has {squeeze(r)[:60]!r}"); return


for s in man["sites"]:
    slug = s["slug"]; f = os.path.join(repo, "datasets", slug, "index.html")
    if not os.path.exists(f): bad.append(f"{slug}: page missing"); continue
    page = open(f, encoding="utf-8").read()
    m = re.search(r'<section id="sample">.*?</section>', page, re.S)
    if not m: bad.append(f"{slug}: no sample section"); continue
    sec = m.group(0); cols, shown = table(sec); said = squeeze(text(sec)); p = (s.get("products") or [None])[0]
    if page.count("<th>Row 1</th>") > (1 if shown else 0): bad.append(f"{slug}: sample rows outside the sample section")
    if not p:
        pv = preview.get(slug)
        if not pv:
            seen["pending"] += 1
            if shown: bad.append(f"{slug}: rows shown, but there is no preview to take them from")
            continue
        seen["preview"] += 1
        head = []
        for r in pv["rows"]: head += [k for k in r if k not in head]
        cell = lambda v: "" if v is None else v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
        if not shown: bad.append(f"{slug}: the preview has rows, the page shows none")
        if (pv.get("capturedAt") or "")[:10] not in said: bad.append(f"{slug}: capture date missing")
        raw = [[cell(r.get(k)) for k in head] for r in pv["rows"]]
        compare(slug, cols, shown, head, raw, (lambda c, v: mask(v)) if s.get("shopProductGone") else lambda c, v: v)
        continue
    h = p["handle"]; smp = S.get(h) or {}
    if smp.get("kind") != "real":
        seen["pending"] += 1
        if shown: bad.append(f"{slug}: rows shown, but the shop has no collected sample for {h}")
        if "No sample yet" not in said: bad.append(f"{slug}: does not say that there is no sample")
        continue
    if smp["collectedOn"] not in said: bad.append(f"{slug}: collection date {smp['collectedOn']} missing")
    if h in PEOPLE:
        seen["people"] += 1
        if shown: bad.append(f"{slug}: rows about private people are shown")
        continue
    seen["shop"] += 1
    if not shown: bad.append(f"{slug}: the shop has a sample, the page shows no rows")
    for c in cols:
        if denied(c): bad.append(f"{slug}: column {c!r} can name or contact a person")
    private = private_seller(h, smp["headers"], smp["rows"][:len(shown)])
    if private:
        seen["privateSellers"] += 1
        for i, c in enumerate(cols):
            if c in PLACE: bad.append(f"{slug}: {c!r} shows where a private seller is")
            if re.search(r"lat|lng|lon|geo|coord|address|locat", c, re.I) and any(re.search(r"\d{1,3}\.\d{3,}", x[i]) for x in shown): bad.append(f"{slug}: {c!r} has exact coordinates of a private seller")
    compare(slug, cols, shown, smp["headers"], smp["rows"], lambda c, v: show(c, delivered(v), private))

# a sample link anywhere in the repository needs a collected sample behind it, a product link needs a live product
dead = {h for h, r in S.items() if r["kind"] != "real"}; gone = {h for h, r in S.items() if r["productStatus"] in (404, 410)}
for d, sub, files in os.walk(repo):
    sub[:] = [x for x in sub if x != ".git"]
    for n in files:
        if not n.endswith((".html", ".md", ".txt", ".xml", ".json")): continue
        t = open(os.path.join(d, n), encoding="utf-8", errors="replace").read(); rel = os.path.relpath(os.path.join(d, n), repo)
        if "leadAbsences" in t: bad.append(f"{rel}: mentions a column the shop never delivers")
        if "样本待补" in t: bad.append(f"{rel}: shows the Chinese placeholder for a missing sample")
        for h in set(re.findall(r"shop\.opendata\.best/samples/([a-z0-9-]+)\.csv", t)) & dead: bad.append(f"{rel}: links the sample of {h}, which has no collected rows")
        for h in set(re.findall(r"shop\.opendata\.best/products/([a-z0-9-]+)", t)) & gone: bad.append(f"{rel}: links the product {h}, which the shop no longer has")

print(json.dumps({"pages": len(man["sites"]), **seen, "rows": rows_checked, "values": values_checked, "problems": len(bad)}))
if bad:
    print("\n".join(bad[:60])); sys.exit(1)
