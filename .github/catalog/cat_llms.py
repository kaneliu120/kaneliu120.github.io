"""Write /llms.txt: a plain index of the dataset catalog for LLM crawlers."""
import json, os, sys
manifest, models, repo = sys.argv[1:4]
B = "https://kaneliu120.github.io"
m = json.load(open(manifest)); M = json.load(open(models))
VN = {"real-estate": "Real estate", "ecommerce": "E-commerce", "social-ads": "Social media and ads", "food-delivery": "Food delivery",
      "travel": "Travel", "local-business": "Local business", "b2b": "B2B and suppliers", "jobs": "Jobs", "events": "Events and tickets",
      "apps-developers": "Apps and developers", "finance": "Finance and markets", "automotive": "Automotive", "auctions": "Auctions",
      "sports-betting": "Sports, odds and lottery", "data-tools": "Data quality and web tools"}
by = {}
sites = {s["slug"]: s for s in m["sites"]}
for s in m["sites"]:
    by.setdefault(s["vertical"], []).append(s["slug"])
L = ["# OpenData public web datasets", "",
     f"> Structured data from {len(m['sites'])} public websites, delivered through the OpenData Shop, Apify, an MCP server, x402 and Agensi pay-per-call APIs, RapidAPI, API.market and APIHub. "
     "Each dataset page lists fields, a real sample (or says the sample is pending), prices and the public channel links. "
     "OpenData is not affiliated with any of the source websites.", "",
     "## Catalog", "",
     f"- [All datasets]({B}/datasets/): index of every source by category",
     f"- [AI gateway APIs]({B}/wiki/ai-gateway-apis/): MCP, x402 and Agensi endpoints per source",
     f"- [Apify Actors]({B}/wiki/apify-actors/), [RapidAPI]({B}/wiki/rapidapi-apis/), [API.market]({B}/wiki/apimarket-apis/), [APIHub]({B}/wiki/apihub-apis/)",
     f"- [中文目录]({B}/zh/)", ""]
for v in sorted(by, key=lambda v: (-len(by[v]), v)):
    L += [f"## {VN.get(v, v)}", "", f"- [{VN.get(v, v)} category]({B}/datasets/{v}/)"]
    for sl in sorted(by[v]):
        d = M[sl]; blurb = " ".join((d.get("blurb") or "").split())
        ch = sites[sl]["channels"]; eps = [e for e in ((ch.get("x402") or ch.get("mcp") or {}).get("endpoints") or []) if e != "health"]
        L.append(f"- [{d['title']}]({B}/datasets/{sl}/)" + (f": {blurb}" if blurb else "") + (f" Gateway endpoints (MCP, x402, Agensi): {', '.join(eps)}." if eps else ""))
    L.append("")
open(os.path.join(repo, "llms.txt"), "w").write("\n".join(L))
print(json.dumps({"llms": len(m["sites"]), "bytes": len("\n".join(L).encode())}))
