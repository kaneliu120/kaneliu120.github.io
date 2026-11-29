---
layout: page
title: "OpenData Best documentation"
permalink: /opendata-best-docs/
---

# OpenData Best documentation

OpenData Best is a Structured Public Web Data API: one row per entity from 100+ public websites (e-commerce listings
and prices, job posts, property listings, hotels and travel, local businesses, B2B suppliers), returned as JSON.

## Start here

| Endpoint | Key | Tools |
|---|---|---|
| `https://ai.opendata.best/public/mcp` | None | `search_sources`, `describe_source` |
| `https://ai.opendata.best/mcp` | OAuth 2.1 or API key | adds `run_extraction`, `get_job_results`, `get_account_usage` |

Create an API key on the [API keys page](https://shop.opendata.best/pages/account/ai). Machine-readable overview:
[llms.txt](https://ai.opendata.best/llms.txt).

## Guides

- [Connect your AI platform (15 clients, BYO MCP)](byo/)
- [Integrations for workflow tools](integrations/)

## Free samples

- [Sample CSVs on Hugging Face](https://huggingface.co/datasets/kane120/opendata-best-public-samples)
- [Ready-made files at OpenData Shop](https://shop.opendata.best)

Contact: kane@opendata.best
