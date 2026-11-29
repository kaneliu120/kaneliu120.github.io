---
layout: page
title: "Integrations"
permalink: /opendata-best-docs/integrations/
---

# Integrations

| Platform | What you get | Link |
|---|---|---|
| Dify | Plugin with five tools (search, describe, collect, job results, usage) | [Source and .difypkg](https://github.com/kaneliu120/dify-plugin-opendata-best/releases/tag/v0.1.0) · [Marketplace submission](https://github.com/langgenius/dify-plugins/pull/4034) |
| GitHub Actions | Collect rows into JSON, JSONL or CSV inside a workflow | [`kaneliu120/opendata-best-action@v1`](https://github.com/kaneliu120/opendata-best-action) |
| Hugging Face | MCP connection page and a Gradio MCP server you can run yourself | [Space](https://huggingface.co/spaces/kane120/opendata-best-mcp) · [Gradio source](https://github.com/kaneliu120/opendata-best-gradio-mcp) |
| Activepieces | Piece with five actions | [Source](https://github.com/kaneliu120/activepieces-piece-opendata-best) |
| Zapier | Catalog trigger and search, Collect Rows and Get Job Results actions | [Source (tar.gz)](../downloads/zapier-opendata-best.tar.gz) |
| MiniMax | Plugin package (keyless catalog MCP) | [ZIP](../downloads/minimax-plugin-opendata-best.zip) |
| Pipedream | App request (native app pending) | [Request](https://github.com/PipedreamHQ/pipedream/issues/22699) |
| Any MCP client | Remote MCP over Streamable HTTP | [BYO guide](../byo/) |

## GitHub Action example

```yaml
- uses: kaneliu120/opendata-best-action@v1
  with:
    dataset: amazon-com
    query_json: '{"keywords": ["usb hub"], "market": "US"}'
    max_rows: 5
    output_format: csv
    api_key: ${{ secrets.OPENDATA_API_KEY }}
```
