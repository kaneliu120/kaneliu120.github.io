# Catalog generator

Builds `/datasets/` (one page per source plus category pages), `/wiki/actors/`, the wiki channel directories, the product list on the home page, `/zh/` and `/profile/` from live public sources. It is not published by Jekyll (dot directory).

Run on a build machine, not in CI:

1. `build_data.py <workdir>` reads the channel-edge site configs (`<workdir>/data/ce/*.json`), the control-plane roster export, the previous pack, and fetches the gateway OpenAPI documents, free x402 previews, site repo Actor schemas, shop fleet products and the public Apify Store list. Every channel link is fetched; anything that does not answer HTTP 200 is left out. A gateway or marketplace channel is also left out when the control-plane `allowedSites` for that channel (`cp-channels.json`, read-only export; aggregate products are exempt) does not include the site, or when `hold.json` holds the site back (`channels`), and endpoints listed under `endpoints` in `hold.json` are left off every page. A free preview that is briefly empty or rate-limited keeps the rows from the previous run (`pack-prev.json`). Writes `pack2.json` and `manifest2.json`.
2. `probe.py <workdir>` sends one unpaid POST to every x402 and Agensi endpoint (must answer 402) and every MCP endpoint (must answer 401) and drops channels that do not. Writes `manifest3.json`.
3. `run_all.sh` runs `cat_detail.py`, `cat_hub.py`, `cat_wiki.py`, `cat_home.py`, `patch_hand.py` and `cat_llms.py` (writes `/llms.txt`) with `OD_TODAY` as the "updated" date.
4. `linkcheck.py <built _site>` checks every same-site link and `#fragment` after `jekyll build`.

Rules the generator enforces: page names describe the data and never read as an official "<Brand> API"; every page says the service is not affiliated with the source; only public channel listings are linked; samples are real rows (shop sample CSV or the free x402 preview), otherwise the page says the sample is pending.
