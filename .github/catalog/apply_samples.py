#!/usr/bin/env python3
"""Put the shop's real sample rows into the catalog data, the only place catalog rows may come from.

usage: apply_samples.py <pack in> <manifest in> <shop-samples.json> <shop text dir> <pack out> <manifest out>
<shop text dir>: product-copy/{en,zh}/<handle>.json and seo-texts/en/<handle>.json from the shop repo's main branch

- real sample: the first rows of the file the shop serves, with the date the shop states;
- no real sample: no rows, no sample link, no "free sample" wording;
- columns the shop never delivers (shopcolumns.py): no column, no explanation;
- product page gone (404/410): the shop product is removed from the source.
The note under the rows is the shop's current one. REFRESH lists products whose whole text comes from the shop again.
"""
import json, os, sys
from samplefilter import PEOPLE, clean, denied, private_seller
from shopcolumns import clean_md, clean_product, clean_record, stripped

SHOWN = 5
REFRESH = {"stubhub-tickets"}
pack_in, man_in, smp_in, txt, pack_out, man_out = sys.argv[1:7]
pack = json.load(open(pack_in)); man = json.load(open(man_in)); S = json.load(open(smp_in))["samples"]
def text(kind, loc, h):
    f = os.path.join(txt, kind, loc, h + ".json")
    return json.load(open(f)) if os.path.exists(f) else None
stats = {"real": 0, "people": 0, "none": [], "gone": [], "notesChanged": 0, "refreshed": []}
view = {}
for h, r in S.items():
    if r["productStatus"] in (404, 410):
        stats["gone"].append(h); view[h] = None; continue
    v = {"from": "shop", "rows": [], "collectedOn": None, "cols": [], "fileCols": 0, "fileRows": 0, "hidden": 0, "empty": 0, "people": h in PEOPLE, "private": False, "link": r["kind"] == "real", "shown": []}
    if r["kind"] == "real":
        hdr, rows, hid, emp = clean(r["headers"], r["rows"][:SHOWN], h)
        cols = [c for c in r["headers"] if not stripped(c)]
        v.update(collectedOn=r["collectedOn"], cols=cols, private=private_seller(h, r["headers"], r["rows"][:SHOWN]), fileCols=len(cols), fileRows=len(r["rows"]), hidden=hid, empty=emp, shown=hdr)
        if v["people"]: stats["people"] += 1
        else: v["rows"] = [hdr] + rows; stats["real"] += 1
    else: stats["none"].append(h)
    view[h] = v
def key_fields(old, v):
    """the names listed before that the file really has, filled up in file order; without a file the page checks them against the output fields"""
    if not v["shown"]: return [k for k in old if not denied(k) and not stripped(k)]
    out = [k for k in old if k in v["shown"]]
    return (out + [k for k in v["shown"] if k not in out])[:max(10, len(out))]
for s in man["sites"]:
    keep = []
    for p in s.get("products") or []:
        v = view[p["handle"]]
        if v is None: s["shopProductGone"] = True; continue
        if not v["link"]: p["sampleCsvUrl"] = None
        p["keyFields"] = key_fields(p.get("keyFields") or [], v)
        for k in ("sampleHeaders", "sampleBytes", "sampleStatus"): p.pop(k, None)
        p["sampleCollectedOn"] = v["collectedOn"]; p["sampleRowCount"] = v["fileRows"]
        if p["handle"] in REFRESH:
            en, zh = text("product-copy", "en", p["handle"]), text("product-copy", "zh", p["handle"])
            p.update(titleEn=en["title"], titleZh=zh["title"], blurbEn=en["blurb"]); p.pop("seoDescription", None)
        keep.append(p)
    s["products"] = keep
    if s.get("longDescription"): s["longDescription"] = clean_md(s["longDescription"])
if "withShopProduct" in (man.get("counts") or {}): man["counts"]["withShopProduct"] = sum(1 for s in man["sites"] if s["products"])
for r in pack:
    clean_record(r)
    keep = []
    for q in r.get("products") or []:
        h = q["handle"]; v = view.get(h)
        if v is None: continue
        q["sampleRows"] = v["rows"]; q["sampleCollectedOn"] = v["collectedOn"]; q["shopSample"] = {k: v[k] for k in ("from", "cols", "fileCols", "fileRows", "hidden", "empty", "people", "private")}
        en = text("product-copy", "en", h)
        if h in REFRESH:
            q["copyEn"], q["copyZh"], q["seoEn"] = en, text("product-copy", "zh", h), text("seo-texts", "en", h); stats["refreshed"].append(h)
        elif en and (q.get("copyEn") or {}).get("pageCopy"):
            new = (en.get("pageCopy") or {}).get("sampleNote")
            if q["copyEn"]["pageCopy"].get("sampleNote") != new: q["copyEn"]["pageCopy"]["sampleNote"] = new; stats["notesChanged"] += 1
        clean_product(q)
        keep.append(q)
    r["products"] = keep
json.dump(pack, open(pack_out, "w"), ensure_ascii=False); json.dump(man, open(man_out, "w"), ensure_ascii=False)
print(json.dumps(stats))
