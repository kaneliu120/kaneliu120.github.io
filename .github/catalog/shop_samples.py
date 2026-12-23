#!/usr/bin/env python3
"""Fetch what the shop serves as the free sample of every catalog product and keep only real rows.

usage: shop_samples.py <manifest3.json> <out json> <csv dir>

A sample is real only when the shop answers /samples/<handle>.csv itself (no redirect), names the file
"<handle>-sample.csv" and states a collection date on the product page. "-example.csv" files hold rows
written by hand to show the layout; they are recorded as "example" and carry no rows.
"""
import csv, datetime, io, json, os, re, sys, time, urllib.error, urllib.request

SHOP = "https://shop.opendata.best"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) opendata-catalog-check"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def get(url):
    st = None
    for i in range(4):
        try:
            with OPENER.open(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.status, r.read(), dict((k.lower(), v) for k, v in r.headers.items())
        except urllib.error.HTTPError as e:
            st = e.code
            if e.code in (301, 302, 307, 308, 404, 410):
                return e.code, b"", dict((k.lower(), v) for k, v in e.headers.items())
        except Exception as e:
            st = str(e)[:80]
        time.sleep(3 * (i + 1))
    raise SystemExit(f"{url}: no usable answer ({st}); nothing written")


def main(manifest, out_path, csv_dir):
    man = json.load(open(manifest))
    os.makedirs(csv_dir, exist_ok=True)
    out = {}
    for site in man["sites"]:
        for p in site.get("products") or []:
            h = p["handle"]
            if h in out:
                continue
            st, body, hd = get(f"{SHOP}/samples/{h}.csv")
            time.sleep(0.3)
            pst, page, _ = get(f"{SHOP}/products/{h}")
            time.sleep(0.3)
            rec = {"slug": site["slug"], "csvStatus": st, "productStatus": pst, "kind": "none", "collectedOn": None}
            name = re.search(r'filename="([^"]+)"', hd.get("content-disposition") or "")
            if st == 200 and "csv" in (hd.get("content-type") or "") and name:
                text = body.decode("utf-8-sig")
                rows = list(csv.reader(io.StringIO(text)))
                m = re.search(r"rows? collected in a test run on ([A-Z][a-z]{2} \d{1,2}, \d{4})", page.decode("utf-8", "replace"))
                if name.group(1).endswith("-sample.csv") and m and len(rows) > 1:
                    rec.update(kind="real", collectedOn=datetime.datetime.strptime(m.group(1), "%b %d, %Y").date().isoformat(),
                               headers=rows[0], rows=rows[1:])
                    open(f"{csv_dir}/{h}.csv", "w", encoding="utf-8").write(text)
                else:
                    rec["kind"] = "example" if name.group(1).endswith("-example.csv") else "undated"
            out[h] = rec
    json.dump({"generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "samples": out},
              open(out_path, "w"), ensure_ascii=False)
    from collections import Counter
    print(len(out), Counter(v["kind"] for v in out.values()), Counter((v["csvStatus"], v["productStatus"]) for v in out.values()))
    for h, v in out.items():
        if v["kind"] != "real":
            print(h, v["kind"], v["csvStatus"], v["productStatus"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
