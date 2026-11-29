---
layout: page
title: "Connect your AI platform"
permalink: /opendata-best-docs/byo/
---

# Connect opendata.best to Your AI Platform — BYO MCP Guide for 15 Clients

**Version 1.0 · 2026-11-29** · opendata.best / OpenData Shop
本文面向全球开发者：把 opendata.best 的结构化公开网络数据 API 接入你常用的 AI 客户端。每个平台一节，给出精确的菜单路径、配置片段与排障要点。文末附通用排障。This guide is English-primary with exact menu paths verified against each vendor's live documentation on 2026-11-29.

---

## 0. Endpoints and credentials (read first)

| Endpoint | URL | Auth | What you get |
|---|---|---|---|
| **Main MCP endpoint** | `https://ai.opendata.best/mcp` | OAuth 2.1 **or** API key | All tools: `search_sources`, `describe_source`, `run_extraction`, `get_job_results`, account usage |
| **Free keyless evaluation endpoint** | `https://ai.opendata.best/public/mcp` | none | Catalog browse only (`search_sources`, `describe_source`); collecting rows needs an account — ideal for testing a client connection before signing up |
| Vertical packs | `https://ai.opendata.best/pack/{vertical}/mcp` (e.g. `ecommerce`, `jobs`, `travel` — list at `GET https://ai.opendata.best/packs`) | same as main | Same tools, scoped to one vertical |
| Single source | `https://ai.opendata.best/s/{site}/mcp` | same as main | Scoped to one site |

**Transport:** Streamable HTTP (stateless). The server negotiates current MCP protocol versions (`2025-06-18` verified on 2026-11-29).

**Authentication — two options:**

1. **OAuth 2.1 (recommended where the client supports it).** The server provides discovery metadata at `https://ai.opendata.best/.well-known/oauth-protected-resource`, supports **Dynamic Client Registration** and **PKCE S256**. The authorization server is `shop.opendata.best`. Scopes: `ai:extract`, `ai:read`. Clients that auto-discover OAuth (see the matrix) will walk you through a browser sign-in — no keys to paste.
2. **API key.** Sign in at `https://shop.opendata.best`, create a key (`odk_...`) on the API keys page `https://shop.opendata.best/pages/account/ai`, and send it either as `Authorization: Bearer odk_...` **or** as the `x-api-key: odk_...` header. Unauthenticated calls to the main endpoint return `401` with a `WWW-Authenticate` header.

> **Never paste your API key into a chat conversation.** Keys go only into the client's connector/MCP configuration fields.

---

## 1. Matrix

Verified = menu path and fields checked against the vendor's live documentation on the date shown. ⚠ marks items that could not be fully verified (details in the section).

| # | Client | Where to add | Transport support | OAuth 2.1 auto? | API-key header? | Plan requirement | Docs | Verified |
|---|---|---|---|---|---|---|---|---|
| 1 | **Gemini CLI** | `~/.gemini/settings.json` → `mcpServers` | Streamable HTTP (`httpUrl`) + SSE | Yes — auto-discovery, DCR, PKCE (`/mcp auth`) | Yes (`headers`) | Free | geminicli.com/docs/tools/mcp-server | 2026-11-29 |
| 2 | **Google Antigravity** | App: Customizations → Installed → MCP Servers → Add; file `~/.gemini/config/mcp_config.json` | Streamable HTTP + SSE | Yes — CIMD/DCR auto; manual fallback | Yes (`headers`) | Free | antigravity.google/docs/mcp | 2026-11-29 |
| 3 | **Perplexity** | perplexity.ai/computer/plugins → Add custom → Add MCP connector → Remote | Streamable HTTP or SSE (selectable) | Yes (OAuth option) | API Key field (no custom headers) | Personal + Enterprise org | perplexity.ai/help-center article 13915507 | 2026-11-29 |
| 4 | **Grok** | grok.com/connectors → New Connector → Custom | Streamable HTTP | Yes — complete auth in flow | Yes | All Grok users | docs.x.ai/grok/connectors | 2026-11-29 |
| 5 | **Mistral Le Chat / Vibe Work** | Connectors → + Add Connector → **Custom MCP Connector** tab | Streamable HTTP | Yes — auto-detect incl. OAuth 2.1 + DCR | HTTP Bearer auto-detect | Admin-only; Free/Pro owners are admins | docs.mistral.ai/vibe/work | 2026-11-29 |
| 6 | **Genspark** | Skills → Connectors → add MCP connection | MCP (OAuth 2.1 PKCE / API key / token / server URL) | Yes — OAuth 2.1 PKCE supported | Yes | Custom MCP governed by org policy | genspark.ai/helpcenter/connectors-and-integrations | ⚠ 2026-11-29 (exact click path uncertain) |
| 7 | **Replit** | Settings → Integrations → Add custom → **Add personal MCP server** | HTTPS remote | Yes — walks through OAuth flow if required | Yes — Advanced settings custom headers (`X-API-Key`) | Free personal + workspace | docs.replit.com/build/connect-via-mcp | 2026-11-29 |
| 8 | **Lovable** | lovable.dev/dashboard?connectors → Add custom → MCP server | Remote MCP | Yes — OAuth default | Bearer token / API key | All plans | docs.lovable.dev/integrations/custom-mcp | 2026-11-29 |
| 9 | **Bolt** | Chat plus icon → Connectors → Manage connectors → Custom MCP server | `HTTP` (standard) or `SSE` | MCP OAuth | `API key` auth option | per-project toggle | support.bolt.new/integrations/mcp | 2026-11-29 |
| 10 | **v0** | Prompt form + menu → MCPs → configure custom | Remote MCP | OAuth (one of 4 kinds) | Custom Headers / Bearer Token | MCP tools used during generation | v0.app/docs/MCP | 2026-11-29 |
| 11 | **Dust** | Spaces > Tools → Add tools → Add MCP Server (admin) | Streamable HTTP | Yes — automatic (CIMD preferred, falls back to DCR) | Bearer token | Admin role required | docs.dust.tt | 2026-11-29 |
| 12 | **Langdock** | Integrations → add MCP server (enter URL) | `STREAMABLE_HTTP` or `SSE` | Yes — CIMD **or** DCR **or** manual auth-code+PKCE | Yes — X-API-Key, Bearer, Basic, etc. selectable | Workspace integration | docs.langdock.com (guides/integrations/mcp) | 2026-11-29 |
| 13 | **Felo** | Felo Agent builder → Tools → MCP Services → **Add custom MCP server** | Remote MCP (URL) | OAuth window appears for servers that require it | "complete any authentication it requires" | Felo account (no extra fee stated) | felo.ai/blog/add-mcp-to-felo-agent | 2026-11-29 |
| 14 | **Command Code** | CLI: `cmd mcp add` | `--transport http` | Yes — auth-code + PKCE auto-detected (`cmd mcp auth`) | `--header` flag / `${VAR}` env in JSON | Free | commandcode.ai/docs/mcp | 2026-11-29 |
| 15 | **You.com** | — | — | — | — | — | — | ⚠ **Not supported as a client** (see §17) |

---

## 2. Gemini CLI

**Where to configure:** `~/.gemini/settings.json` (user-global) under the `mcpServers` key. In that file, the `httpUrl` property selects **Streamable HTTP** transport (the plain `url` property selects SSE), and a `headers` object adds static headers. Gemini CLI has built-in MCP OAuth 2.0: auto-discovery of the authorization server, dynamic client registration and PKCE, managed with the `/mcp auth` command in the interactive session.

**Option A — API key (JSON):**

```json
{
  "mcpServers": {
    "opendata-best": {
      "httpUrl": "https://ai.opendata.best/mcp",
      "headers": {
        "Authorization": "Bearer odk_REPLACE_WITH_YOUR_KEY"
      }
    }
  }
}
```

**Option A′ — same, via CLI:**

```bash
gemini mcp add --transport http opendata-best https://ai.opendata.best/mcp \
  --header "Authorization: Bearer odk_REPLACE_WITH_YOUR_KEY"
```

**Option B — OAuth:** omit `headers`; start a session and run `/mcp auth` to trigger discovery + browser sign-in.

**Evaluate without an account:** point `httpUrl` at `https://ai.opendata.best/public/mcp` with no headers.

**Note:** Google's unpaid Gemini CLI tier is being folded into the Antigravity CLI as of mid-2026; if you migrate, the same server works there (next section).

Docs: https://geminicli.com/docs/tools/mcp-server — verified 2026-11-29.

---

## 3. Google Antigravity

**Where to configure:**
- In the **App**: Customizations → Installed → MCP Servers → Add MCP Server. In the **IDE**: MCP Store / Manage MCP Servers → View raw config.
- In files: global `~/.gemini/config/mcp_config.json`, or per-workspace `<workspace>/.agents/mcp_config.json`.
- The JSON property for a remote URL is `serverUrl`; `headers` is supported.

**OAuth:** Antigravity automatically uses OAuth for servers advertising CIMD or DCR — opendata.best supports DCR, so the flow is zero-config: add the URL, complete browser sign-in. Tokens are stored in `~/.gemini/antigravity/mcp_oauth_tokens.json`. If you ever need manual mode, `oauth.clientId`/`oauth.clientSecret` fields exist; the redirect URI to register is `https://antigravity.google/oauth-callback`.

**Option A — OAuth (recommended):**

```json
{
  "mcpServers": {
    "opendata-best": {
      "serverUrl": "https://ai.opendata.best/mcp"
    }
  }
}
```

**Option B — API key:**

```json
{
  "mcpServers": {
    "opendata-best": {
      "serverUrl": "https://ai.opendata.best/mcp",
      "headers": {
        "x-api-key": "odk_REPLACE_WITH_YOUR_KEY"
      }
    }
  }
}
```

Docs: https://antigravity.google/docs/mcp — verified 2026-11-29.

---

## 4. Perplexity

**Where to add:**
- **Personal:** the Plugins page at `https://perplexity.ai/computer/plugins` → **Add custom** → **Add MCP connector** → choose **Remote**.
- **Organization:** Organization settings → Connectors → **Custom connector** (requires org admin).

**Fields:** Name (max 64 chars) — `opendata.best`; MCP server URL (`https://ai.opendata.best/mcp`); optional description and icon (≤128 KB). Under **Advanced**: Authentication = **OAuth** / **API Key** / **None**; Transport = **Streamable HTTP** or **SSE** — pick Streamable HTTP.

**Important:** Perplexity does **not** accept arbitrary custom headers (the only exception is Cloudflare Access service-token headers). Therefore:
- For API-key auth use their dedicated **API Key** field — the key is sent on your behalf.
- OAuth discovery is supported; the redirect URI Perplexity uses is `https://www.perplexity.ai/rest/connections/oauth_callback`.

**Quick evaluate:** URL `https://ai.opendata.best/public/mcp`, Authentication **None**.

Docs: https://www.perplexity.ai/help-center/en/articles/13915507-adding-custom-remote-connectors — verified 2026-11-29.

---

## 5. Grok

**Where to add:** `https://grok.com/connectors` → **New Connector** → **Custom** → enter the MCP server URL and complete authentication in the flow.

**Facts:** Custom MCP connectors are available to **all** Grok users. The server must be reachable on the public internet (ours is). Enter `https://ai.opendata.best/mcp`; choose OAuth if offered (our server supports discovery), or supply your key as `Bearer`/API-key credential when prompted.

**Evaluate free first:** `https://ai.opendata.best/public/mcp` — no credential needed.

Docs: https://docs.x.ai/grok/connectors (updated Oct 2026) — verified 2026-11-29.

---

## 6. Mistral Le Chat / Vibe Work

**Where to add:** the Connectors page → **+ Add Connector** → the **Custom MCP Connector** tab. Adding connectors is **admin-only** — on Free/Pro/Student plans the workspace owner is the admin, so individual users can add their own.

**Fields:** Connector name (**no spaces** — e.g. `opendata-best`), Server URL `https://ai.opendata.best/mcp`, optional description. Le Chat auto-detects the authentication scheme: none / HTTP Bearer / Basic / **OAuth 2.1 with Dynamic Client Registration**. Our server supports OAuth 2.1 + DCR, so the OAuth path is automatic; otherwise select Bearer and paste `odk_...`.

**After connecting:** open the connector and set per-function permissions (**Always allow** for `search_sources` and `describe_source` is convenient).

**Limitations to know:** no dynamic tool discovery after setup, no MCP resources/prompts support; streamable HTTP is the standard transport (matches our server).

Docs: https://docs.mistral.ai/vibe/work/web/connectors/mcp-connectors — verified 2026-11-29.

---

## 7. Genspark ⚠ partially verified

**What is confirmed** (helpcenter, 2026-11-29): Genspark supports MCP connections — authentication can be **OAuth 2.1 with PKCE**, **API Key**, access token, or a dedicated server URL. Connectors are added from **Skills → Connectors**: search/browse for the service, choose the connection method, complete OAuth consent or enter the credential in the setup form, then confirm the service shows as **Connected** and run a connection test if offered. Custom/community MCP servers are governed by your organization's **custom MCP policy** — enterprise users may need admin approval.

**What is uncertain:** the exact click path for adding a *custom* MCP URL (community posts describe a wrench-icon → "Add new MCP server" flow inside the agent chat; the help center does not document a self-serve custom-MCP form). What we tried: help center connectors article (full read), web search for the custom-MCP path — no authoritative page found. **未核实** — treat the precise click sequence as unverified; if you cannot find a custom-MCP entry point on your plan, ask your Genspark admin or support.

**Recommended attempt:** Skills → Connectors → look for "Custom MCP" / community MCP → enter `https://ai.opendata.best/mcp` → choose OAuth (2.1 PKCE is supported by both sides) or paste your API key.

Help center: https://www.genspark.ai/helpcenter/connectors-and-integrations — verified 2026-11-29 (custom-MCP path unverified).

---

## 8. Replit

**Where to add:** Settings → Integrations → Your integrations → **Add custom** → **Add personal MCP server** (or **Add workspace MCP server** for shared use). Fill in display name and the HTTPS URL `https://ai.opendata.best/mcp`. Open **Advanced settings** to add custom headers. Save with **Test & save** — Replit walks you through an OAuth flow if the server requires it (ours offers OAuth discovery; it will be detected).

**API-key variant:** Advanced settings → add header `X-API-Key: odk_REPLACE_WITH_YOUR_KEY` (or `Authorization: Bearer odk_...`).

**One-click install link** (optional convenience — share or bookmark):

```
https://replit.com/integrations?mcp=<base64url of {"displayName":"opendata.best","baseUrl":"https://ai.opendata.best/mcp"}>
```

Docs: https://docs.replit.com/build/connect-via-mcp — verified 2026-11-29.

---

## 9. Lovable

**Where to add:** `https://lovable.dev/dashboard?connectors` (Connectors) → **Add custom** → **MCP server**. Available on **all plans**. The connection is **personal per user** and is never embedded in a published app — it's a build-time assistant capability.

**Auth options in the dialog:** OAuth (default — click **Add & authorize**), Bearer token, API key, or none. Our server's OAuth discovery (DCR) makes the default path work out of the box; alternatively paste `odk_...` as the bearer token or API key.

Static-IP egress is Enterprise-only and irrelevant here.

Docs: https://docs.lovable.dev/integrations/custom-mcp — verified 2026-11-29.

---

## 10. Bolt (bolt.new)

**Where to add:** the plus icon in the chatbox → Connectors → **Manage connectors** → **Custom MCP server**.

**Fields:** Name (`opendata.best`), URL `https://ai.opendata.best/mcp`, Transport type — choose **`HTTP`** (the standard; use `SSE` only if a server's docs say so — ours doesn't), Authentication — choose **`MCP OAuth`** for browser sign-in or **`API key`** to paste `odk_...`. Optionally enable per-project with the auto-enable toggle.

Docs: https://support.bolt.new/integrations/mcp — verified 2026-11-29.

---

## 11. v0 (v0.app)

**Where to add:** the **+** menu in the prompt form → **MCPs** → configure a custom server.

**Auth — four kinds:** No Auth / Custom Headers / Bearer Token / OAuth. For opendata.best use OAuth (discovery supported), or Bearer Token `odk_...`, or Custom Headers with `x-api-key: odk_...`.

**Note:** MCP tools are used by v0 only during generation chat — they shape the app being built; they are not exported into the deployed product.

Docs: https://v0.app/docs/MCP — verified 2026-11-29.

---

## 12. Dust

**Where to add:** **Spaces > Tools → Add tools → Add MCP Server** — requires **admin** role. Enter the public URL `https://ai.opendata.best/mcp`.

**Auth:** Dust performs automatic OAuth discovery — it prefers CIMD and falls back to DCR. Our server supports DCR, so the default flow works. Alternatives: Bearer token (`odk_...`) or Static OAuth (client ID/secret). If your Dust setup requires allowlisting their callback URLs, whitelist `/oauth/mcp/finalize` (and `/oauth/mcp_static/finalize` for static) on the domains `dust.tt`, `eu.dust.tt`, and `app.dust.tt` — no action needed on our side, since DCR does not require pre-registered redirect URIs.

Docs: https://docs.dust.tt (adding an MCP server) — verified 2026-11-29.

---

## 13. Langdock

**Where to add:** Integrations → create a new MCP integration → **enter the endpoint URL** `https://ai.opendata.best/mcp`. Langdock validates URLs and blocks private/internal addresses (ours is public).

**Transport:** `STREAMABLE_HTTP` (select this) or SSE.

**Authentication — five options; recommended pick:**
- **OAuth 2.0 (Dynamic Client Registration)** — our server supports DCR + PKCE S256: select it, click **Add connection**, complete sign-in. Then click **List Server Features**, select the tools, and **Save** (`CMD+S`/`Ctrl+S`; `CMD+Enter` tests).
- **API Key** — Langdock lets you pick the header format: `X-API-Key`, `Authorization: Bearer`, etc. Both work with our server; paste `odk_...`.
- OAuth 2.0 (CIMD) or manual auth-code+PKCE exist for other server types — not needed here.

After saving, tools are discovered automatically and can be used by Agents and in Workflow action nodes.

Docs: https://docs.langdock.com/en/using-langdock/guides/integrations/mcp/mcp — verified 2026-11-29.

---

## 14. Felo

**Where to add:** Felo Agent workspace → **Create Agent** → in the agent builder open the **Tools** section → **MCP Services** → choose **Add custom MCP server** and paste the server URL `https://ai.opendata.best/mcp` (or `/public/mcp` to browse the catalog without a key). Complete any authentication it requires — for OAuth-enabled servers an OAuth authorization window appears; save and test with a real task.

**Notes:** no separate API key or fee on the Felo side; the custom-server flow is identical to their curated list once pasted. If the agent answers generically without calling tools, reopen the Tools panel and confirm the service shows connected.

Docs: https://felo.ai/blog/add-mcp-to-felo-agent — verified 2026-11-29.

---

## 15. Command Code

**Where to add:** CLI-managed MCP registry.

**Option A — API key:**

```bash
cmd mcp add --transport http opendata-best https://ai.opendata.best/mcp \
  --header "X-API-Key: odk_REPLACE_WITH_YOUR_KEY"
```

(An `Authorization: Bearer odk_...` header works identically.)

**Option B — OAuth:** Command Code auto-detects OAuth 2.0 authorization-code + PKCE support. Add without headers, then run:

```bash
cmd mcp auth opendata-best
```

(or use the `/mcp` interactive menu). Scopes can be stored at local/project/user scope.

**Option C — JSON with env expansion:**

```bash
cmd mcp add-json opendata-best '{
  "type": "http",
  "url": "https://ai.opendata.best/mcp",
  "headers": { "X-API-Key": "${OPENDATA_API_KEY}" }
}'
```

`${VAR}` references expand from your environment, so keys stay out of dotfiles.

Docs: https://commandcode.ai/docs/mcp — verified 2026-11-29.

---

## 16. Quick test with the free keyless endpoint

Before configuring credentials anywhere, you can smoke-test any client's MCP support in two minutes:

```
URL:  https://ai.opendata.best/public/mcp
Auth: none
```

Then ask the assistant something like: *"Use the opendata tools to find what data sources are available for jobs, describe one, and run a tiny extraction with maxResults 3."* A correct integration will call `search_sources` → `describe_source` → `run_extraction` and return structured rows. The keyless `/public/mcp` endpoint stops at `describe_source`; for `run_extraction`, create a key at `https://shop.opendata.best/pages/account/ai` or sign in with OAuth.

## 17. Platforms that do not accept third-party MCP servers

- **You.com** — as of 2026-11-29, You.com *offers* its own hosted MCP server (so other agents can call You.com search) but provides **no documented way to add third-party/custom MCP servers** to the You.com chat or ARI research experience. We checked `you.com/docs/agents`, `you.com/docs/integrations`, and related help pages. If You.com ships custom connectors later, our server will work there unchanged. **未核实/不支持 as a client.**

## 18. Troubleshooting (all clients)

| Symptom | Likely cause | Fix |
|---|---|---|
| `401` on every call | Missing/expired credential, or wrong header shape | Use `Authorization: Bearer odk_...` or `x-api-key: odk_...` exactly. OAuth clients: redo the sign-in flow; tokens do expire. |
| `401` only on `run_extraction`/`get_job_results` but `search_sources` works | You're on the keyless `/public/mcp` endpoint, which serves catalog tools only | Move to `https://ai.opendata.best/mcp` with a real key. |
| Client reports "transport" or handshake errors | Client defaulted to SSE, or a redirecting/proxied URL | Our transport is **Streamable HTTP**; pick `httpUrl`/`serverUrl`/`STREAMABLE_HTTP`/`HTTP` (naming varies by client). Use the exact URLs in §0 — no trailing path edits. |
| OAuth flow never starts | Client does not auto-discover; or popup blocked | Trigger auth manually (Gemini CLI `/mcp auth`, Command Code `cmd mcp auth`, Replit Test & save). Else fall back to API key. |
| OAuth starts but fails at callback | Redirect URI mismatch in manual registration mode | Use DCR (automatic) — no redirect registration needed. Manual mode: register the exact callback of your client (Antigravity `https://antigravity.google/oauth-callback`, Perplexity `https://www.perplexity.ai/rest/connections/oauth_callback`). |
| Headers "not supported" in UI | Some clients (Perplexity) don't accept arbitrary headers | Use their dedicated API Key field — never try to smuggle the key in the URL. |
| Everything fails including `/public/mcp` | Network egress blocked (corporate proxy) | Whitelist `ai.opendata.best` (443). |
| Billing questions | Rows cost US$0.005/row by default; zero-row and failed jobs are never billed | See `https://shop.opendata.best/pages/terms`; usage is visible via the account-usage tool. |

**Support:** kane@opendata.best · product `https://shop.opendata.best` · API overview `https://ai.opendata.best/llms.txt` · MCP Registry entry `best.opendata.ai/web-intelligence`.
