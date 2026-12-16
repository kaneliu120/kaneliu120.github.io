---
metaLinks:
  canonical: https://kaneliu120.github.io/x402-weekly/2026-w51-github-crawlers/
---

# New this week: the Python crawler repos GitHub starred most

*x402 weekly, week 51 of 2026. Each week I take one small dataset from my own pay-per-row endpoints and show how you would get it yourself.*

Which new Python crawler and scraper projects got noticed this week? I asked my GitHub endpoint for Python repositories created on or after 9 December 2026 that match "crawler" or "scraper", sorted by stars. Every repository in the list is less than a week old, so every star it has was earned this week.

Short answer: the bar is low. The most-starred new repository has 10 stars.

The endpoint is paid per delivered row with [x402](https://x402.org), the HTTP 402 payment standard: no account, no API key. Below you can read the real price quote for free and see the payment code. The data in this post was collected by us directly from our own service, so the post has no payment of its own to show.

## What you need

- Python 3.10 or newer
- The example repo: [kaneliu120/opendata-x402-examples](https://github.com/kaneliu120/opendata-x402-examples)
- To pay (step 2 only): a wallet with a little USDC on Base

```bash
git clone https://github.com/kaneliu120/opendata-x402-examples
cd opendata-x402-examples/python
```

## Step 1: read the price for free

`quote.py` sends the request without payment and prints the 402 quote. It uses only the Python standard library, signs nothing and spends nothing. The search text takes normal GitHub qualifiers, so `created:>=` limits it to new repositories:

```bash
python3 quote.py github-com search \
  '{"searchType": "repositories", "query": "crawler language:python created:>=2026-12-09", "sort": "stars", "order": "desc", "enrichDetails": false, "maxResults": 5}'
```

Real output on 16 December 2026:

```text
scheme  network       max charge (USDC)
upto    Base                   0.008000
exact   Base                   0.008000
upto    Polygon                0.008000
exact   Polygon                0.008000
upto    Arbitrum               0.008000
exact   Arbitrum               0.008000
upto    Monad                  0.008000
exact   Monad                  0.008000
upto    World Chain            0.008000
exact   World Chain            0.008000
exact   Solana                 0.008000
```

The quote also lists two Incentiv payment methods, not shown here. Five rows cost at most $0.008: the first three rows are $0.002 each and each further row is $0.001. With the `upto` scheme you pay only for rows actually delivered, and a call that returns nothing or fails is free.

## Step 2: pay and fetch (example code)

`fetch_paid.py` is example code built on the official [x402 Python SDK](https://pypi.org/project/x402/). It prefers `upto` on Base and refuses to sign any single payment above `--max-usd`. I have not run it end-to-end against a live payment, so read it before you use it and keep the cap small.

```bash
pip install -r requirements.txt
export EVM_PRIVATE_KEY=0x...   # keep it out of shell history and git
python3 fetch_paid.py github-com search \
  '{"searchType": "repositories", "query": "crawler language:python created:>=2026-12-09", "sort": "stars", "order": "desc", "enrichDetails": false, "maxResults": 5}' \
  --max-usd 0.01 --out crawler.json
python3 fetch_paid.py github-com search \
  '{"searchType": "repositories", "query": "scraper language:python created:>=2026-12-09", "sort": "stars", "order": "desc", "enrichDetails": false, "maxResults": 5}' \
  --max-usd 0.01 --out scraper.json
```

## Step 3: rank them

Both files, collected on 16 December at 01:53 UTC, are in the repo under `weekly/2026-w51-github-crawlers/data/`. `rank_repos.py` merges the two searches, drops repositories that matched both, sorts by stars and works out stars per day since creation (a repository younger than a day counts as one day):

```bash
python3 rank_repos.py ../weekly/2026-w51-github-crawlers/data/crawler.json \
                      ../weekly/2026-w51-github-crawlers/data/scraper.json
```

```text
 #  repository                                    stars  forks  created    stars/day
 1  Kinoraaa/Kinora                                  10      5  2026-12-09       1.6
 2  Paueti24/scraper-practicas-upv                    5      0  2026-12-15       5.0
 3  TR4CR/scraptok                                    4      0  2026-12-09       0.6
 4  gris-li/Dolon                                     2      0  2026-12-15       2.0
 5  U4RASD/auto-scraper                               2      0  2026-12-10       0.3
 6  xiaciyiding24/wechat-article-scraper              2      0  2026-12-14       1.4
 7  Ziqing-Wu1/crawler                                1      0  2026-12-12       0.3
 8  wayyet/MediaCrawler                               1      1  2026-12-11       0.2
 9  Eternity-tzy/X-Media-Crawler                      1      0  2026-12-14       0.6
10  jiniyu/steam-review-crawler                       1      0  2026-12-15       1.0
```

What each one is, from its own description (descriptions not written in English are translated):

| # | Repository | What it does | Stars | Created | Licence |
|---|---|---|---|---|---|
| 1 | [Kinoraaa/Kinora](https://github.com/Kinoraaa/Kinora) | Stream-link providers for a free film, series, anime and live-TV site | 10 | 9 Dec | not identified |
| 2 | [Paueti24/scraper-practicas-upv](https://github.com/Paueti24/scraper-practicas-upv) | Saves the internship offers on a Spanish university's careers portal to a text file | 5 | 15 Dec | none |
| 3 | [TR4CR/scraptok](https://github.com/TR4CR/scraptok) | Command-line tool that tracks a TikTok account's profile stats and videos as JSON, no login | 4 | 9 Dec | none |
| 4 | [gris-li/Dolon](https://github.com/gris-li/Dolon) | "A polite, scope-aware web crawler and reconnaissance tool" | 2 | 15 Dec | none |
| 5 | [U4RASD/auto-scraper](https://github.com/U4RASD/auto-scraper) | AI agent that writes Python scraping code, caches what works and reuses it, inside a Docker sandbox | 2 | 10 Dec | none |
| 6 | [xiaciyiding24/wechat-article-scraper](https://github.com/xiaciyiding24/wechat-article-scraper) | Collects WeChat Official Account articles and exports them to Markdown, JSON and note apps; packaged as an agent skill | 2 | 14 Dec | MIT |
| 7 | [Ziqing-Wu1/crawler](https://github.com/Ziqing-Wu1/crawler) | No description | 1 | 12 Dec | none |
| 8 | [wayyet/MediaCrawler](https://github.com/wayyet/MediaCrawler) | A local branch of MediaCrawler with Kuaishou login and browser-control patches | 1 | 11 Dec | not identified |
| 9 | [Eternity-tzy/X-Media-Crawler](https://github.com/Eternity-tzy/X-Media-Crawler) | Desktop app that searches X (Twitter) posts by keyword and downloads the images and videos | 1 | 14 Dec | MIT |
| 10 | [jiniyu/steam-review-crawler](https://github.com/jiniyu/steam-review-crawler) | Collects Steam game reviews; packaged as a skill | 1 | 15 Dec | MIT |

Three things stand out.

**First-week stars are scarce.** GitHub reported 219 new Python repositories matching "crawler" and 589 matching "scraper" this week, and the best of them has 10 stars. Seven of this top ten have one or two. A week-old repository with a handful of stars has been noticed by a few people, not by the field.

**Most are built for one site.** TikTok, X, WeChat, Steam, Kuaishou, a university careers portal, a streaming site. Of the nine with a description, only Dolon and auto-scraper are general-purpose crawlers. People seem to write a scraper for the one site they care about, not a new framework.

**Agents are becoming the user.** Three of the ten are written for AI agents rather than people: two are packaged as agent "skills" (the WeChat and Steam collectors), and auto-scraper is itself an LLM agent that writes and reuses its own scraping code. Their GitHub topics include `ai-agent`, `agent-skills` and `llm`.

One practical note if you want to build on any of these: five of the ten have no licence, which by default means you may read the code but not reuse it. Two have a licence GitHub could not identify, and only three are MIT.

Ten rows from two keywords over one week is a narrow slice, so read this as a snapshot, not a trend.

## What a reader's run would cost

Two searches of five rows each cost at most $0.016, and less if fewer rows come back. The free quote in step 1 costs nothing.

## Notes

- Star counts are a snapshot at 01:53 UTC on 16 December and keep changing. I checked the top five of each search against GitHub's own search API the same day and they matched.
- Repositories with the same star count appear in GitHub's order.
- GitHub search matches the keyword in a repository's name, description or topics, so some results are only loosely about crawling.
- `created:>=` uses the date the repository was created on GitHub. A project moved to a new repository this week counts as new even if its code is older; MediaCrawler (#8) is an example.
- The published data files keep only public repository fields (name, description, language, stars, forks, dates, licence, topics, link). `enrichDetails` was off, so no profile details were collected.
- The example commands add `?src=kaneliu120-blog` to the URL. It only tells us which tutorial a call came from. Change or remove it with `--src`.
- The same endpoint is available over MCP at `https://x402.opendata.best/mcp`. Field descriptions: [GitHub dataset page](https://kaneliu120.github.io/datasets/github-com/).

Last week: [one Paris weekend, 12 days apart](https://kaneliu120.github.io/x402-weekly/2026-w50-paris-hotels/). Next week: what Hacker News's front page said about x402 and AI agents.
