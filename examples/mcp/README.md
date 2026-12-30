# Beamedto MCP Integration Guide

Connect Claude Desktop, Claude Code, Cursor, VS Code, or your own application directly to Beamedto's hosted Streamable HTTP MCP server. No local server installation is required.

Use **`https://beamedto.com/mcp/account`** (standard MCP OAuth) with a free [Beamedto account](https://beamedto.com/account) for your monthly shared allowance, or **`https://beamedto.com/mcp`** for an anonymous demo. See [beamedto.com/developers#plans](https://beamedto.com/developers#plans) for current plans and limits.

## Connection details

| Setting | Value |
| --- | --- |
| Account OAuth endpoint (recommended) | `https://beamedto.com/mcp/account` |
| Anonymous demo endpoint | `https://beamedto.com/mcp` |
| Transport | Stateless Streamable HTTP (`JSON-RPC 2.0` over `POST`) |
| Metadata check | `GET https://beamedto.com/mcp` |
| Protocol versions | `2025-03-26`, `2024-11-05` |
| Authentication | Standard MCP OAuth (`profile` scope) on `/mcp/account`; none on public demo `/mcp`. Keep REST API keys for `/api/v1/*` only. |
| Rate limits & quotas | Shared REST & MCP allowances by tier; see [beamedto.com/developers#plans](https://beamedto.com/developers#plans) |
| Safety boundary | Read-only tools only; no trade execution, no writes, no arbitrary URL fetching |
| Official docs | [beamedto.com/developers/financial-mcp](https://beamedto.com/developers/financial-mcp) |

## Quick setup by client

All client configs below point to `https://beamedto.com/mcp/account` so you can sign in with a free [Beamedto account](https://beamedto.com/account) via standard MCP OAuth. To test without signing in, replace `/mcp/account` with `/mcp`.

### 1. Claude Desktop and claude.ai

Claude Desktop connects to remote Streamable HTTP MCP servers as Custom Connectors:

1. Open **Claude Desktop** (or [claude.ai](https://claude.ai)).
2. Go to **Settings > Connectors** (or **Customize > Connectors**).
3. Select **Add Custom Connector**.
4. Enter name `beamedto` and URL `https://beamedto.com/mcp/account`.
5. Save and follow the OAuth sign-in prompt to approve `profile` access. (Or use `https://beamedto.com/mcp` without OAuth for the anonymous demo.)

See [configs/claude-desktop.md](./configs/claude-desktop.md) for full steps, including the `mcp-remote` bridge fallback for older desktop builds.

### 2. Claude Code

Run one command in your terminal:

```bash
# Recommended: free account via OAuth
claude mcp add --transport http beamedto https://beamedto.com/mcp/account

# Or try the anonymous demo without signing in
claude mcp add --transport http beamedto-demo https://beamedto.com/mcp
```

Add `--scope user` to enable Beamedto across all projects, or copy [configs/claude-code.mcp.json](./configs/claude-code.mcp.json) to `.mcp.json` in your repository root:

```json
{
  "mcpServers": {
    "beamedto": {
      "type": "http",
      "url": "https://beamedto.com/mcp/account"
    }
  }
}
```

### 3. Cursor

Copy [configs/cursor.mcp.json](./configs/cursor.mcp.json) into `~/.cursor/mcp.json` (global) or `.cursor/mcp.json` (project), then complete the OAuth sign-in prompt:

```json
{
  "mcpServers": {
    "beamedto": {
      "url": "https://beamedto.com/mcp/account"
    }
  }
}
```

### 4. VS Code (GitHub Copilot / MCP)

Copy [configs/vscode.mcp.json](./configs/vscode.mcp.json) into `.vscode/mcp.json`:

```json
{
  "servers": {
    "beamedto": {
      "type": "http",
      "url": "https://beamedto.com/mcp/account"
    }
  }
}
```

### 5. Other Streamable HTTP MCP clients

Use [configs/generic.mcp.json](./configs/generic.mcp.json) or configure your client with URL `https://beamedto.com/mcp/account` (OAuth) or `https://beamedto.com/mcp` (anonymous demo) and transport `streamable-http`.

## Minimal Python MCP client

Run the standalone Python example in [python/](./python/) against the anonymous demo endpoint with zero external dependencies (Python 3.10+):

```bash
python3 examples/mcp/python/client.py
```

For automated scripts that need a free account allowance without an interactive OAuth browser flow, use the REST API examples in [../api/](../api/) with a `BEAMEDTO_API_KEY` from [beamedto.com/account](https://beamedto.com/account). See [python/README.md](./python/README.md) for custom flags and environment variables.

## Example prompts

See [prompts.md](./prompts.md) for ready-to-paste prompts covering:

- Company research, confirmed upcoming earnings dates, and SEC XBRL financial context
- Recent corporate and regulatory developments
- US economic releases (CPI-U) and central bank decisions
- Connected multi-event timelines
- Historical point-in-time queries with `as_of`

## Available MCP tools

Inspect `GET https://beamedto.com/mcp` or [beamedto.com/developers/financial-mcp](https://beamedto.com/developers/financial-mcp) for the live tool list and full parameter schemas.

| Tool | Required arguments | What it returns |
| --- | --- | --- |
| `search_entities` | None (`q`, `limit`) | Matching covered US and UK companies, economic series, and developments naming an organisation. |
| `get_company` | `identifier` | Company profile, What-changed summary, confirmed `nextResults` date, issuer-isolated filings, related developments with connection tier, facts, SEC XBRL series metadata, and linked stories. |
| `list_events` | None (filters: `entity_id`, `include_related`, `story_slug`, `kind`, `section`, `order`, `topic`, `geography`, `event_type`, `from`, `to`, `materiality`, `level`, `verification`, `relationship`, `significance`, `material_only`, `dedupe`, `as_of`, `time_axis`, `cursor`, `limit`) | Unified feed of company filings and corporate, economic, political, and global news with source citations. |
| `get_event` | `event_id` | Full single event record with facts, primary sources, revisions, and structured intelligence. |
| `list_stories` | None (`entity_id`, `topic`, `status`, `as_of`, `time_axis`) | Curated investigations and automated evolving timelines with current status and next known dates. |
| `get_story` | `slug` | Connected timeline with dated steps, `position` (started, latest, unresolved, milestones), `affectedCompanies`, and linked events. |
| `get_series` | `series_id` | Dated observations for SEC XBRL series (for example `ser_nvda_revenue_q`) or BLS CPI-U series (`ser_us_cpi_yoy_m`), preserving missing periods as explicit `null`. |
| `get_market_snapshot` | None (`segment`, `country`, `as_of`) | Latest reported fundamentals and sector medians across covered US and UK issuers. |
| `compare_companies` | `identifiers` (up to 6) | Side-by-side SEC XBRL time series (`revenue_q`, `gross_profit_q`, `operating_income_q`, `net_income_q`, `eps_diluted_q`, `cash_q`, `debt_q`). |
| `get_daily_briefing` | None (`as_of`, `time_axis`, `limit`) | Prioritised, deduplicated daily material briefing with active timelines, macro releases, and coverage counts. |
| `get_updates` | None (`companies`, `topics`, `stories`, `since`, `as_of`, `time_axis`, `cursor`, `limit`) | Material developments since a timestamp for named companies, topics, and stories, with `nextSince` and `nextCursor`. |
| `get_market_prices` | None (`segment`, `country`, `as_of`) | Share-price licensing status across covered symbols. Reports `licensedFeedEnabled: false` when a licensed feed is unavailable rather than substituting revenue or invented figures. |

## Authentication, quotas, and rate limits

- **Account OAuth (`/mcp/account`):** Connect with a free [Beamedto account](https://beamedto.com/account) using standard MCP OAuth (`profile` scope, client ID metadata documents). Shares one monthly allowance with REST; see [beamedto.com/developers#plans](https://beamedto.com/developers#plans) for current limits and higher tiers.
- **Anonymous demo (`/mcp`):** No sign-in required. Subject to daily and per-minute demo limits shared with anonymous REST; see [beamedto.com/developers#plans](https://beamedto.com/developers#plans).
- **No REST keys on MCP:** Do not send a REST API key to `/mcp` or `/mcp/account`. Public `/mcp` returns HTTP `401` if an `Authorization` header is sent, and `/mcp/account` accepts OAuth tokens only.
- **What counts:** Only successful `tools/call` responses count against your allowance. Handshakes (`initialize`, `notifications/initialized`, `ping`), `tools/list`, and error responses do not count.
- **Batch behaviour:** JSON-RPC batch arrays must contain between 1 and 10 messages. A batch that exceeds your remaining allowance returns HTTP `429` without delivering or charging any results.
- **Response headers and errors:**
  - Metered authenticated responses and quota `429`s include `X-Quota-Limit`, `X-Quota-Remaining`, and `X-Quota-Reset` (successful authenticated responses omit `X-RateLimit-*`).
  - Anonymous responses and burst `429`s expose `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `X-RateLimit-Reset`.
  - On HTTP `429`, check `Retry-After`. Public `/mcp` burst `429`s and quota `429`s return JSON-RPC error `-32029`; account burst `429`s on `/mcp/account` return `{"error":"rate_limited"}`.
  - On `/mcp/account`, missing or invalid OAuth tokens return `401 invalid_token`, missing scope returns `403 insufficient_scope`, unverified email accounts return `403 verification_required`, and temporary account/metering outages return `503`.

## Troubleshooting

1. **Client expects SSE instead of Streamable HTTP.**
   Beamedto uses stateless Streamable HTTP (`POST` returning `application/json`). Confirm your client is configured for `http` or `streamable-http`, not legacy `sse`.
2. **HTTP 401 or 403 on `/mcp` or `/mcp/account`.**
   On `/mcp`, remove any `Authorization` header. On `/mcp/account`, complete the OAuth sign-in flow (`401 invalid_token`), approve the `profile` scope (`403 insufficient_scope`), and verify your primary email at [beamedto.com/account](https://beamedto.com/account) (`403 verification_required`). Never pass a REST API key to an MCP endpoint.
3. **Verify the endpoint is reachable.**
   Run `curl -s https://beamedto.com/mcp` to confirm you receive the JSON server metadata and live tool list.
4. **HTTP 429 rate limit or quota exceeded.**
   If you hit the anonymous daily limit, connect to `https://beamedto.com/mcp/account` with a free account. For burst limits, wait the seconds reported in `Retry-After` before retrying.
5. **Empty results on `as_of` queries.**
   Pass `as_of` as `YYYY-MM-DD` or an ISO-8601 UTC timestamp (`2025-04-16T23:59:59Z`). Day-precision filings are excluded from intraday timestamps until the UTC day closes.
6. **Tool returns `NOT_FOUND` for a ticker.**
   Run `search_entities` or browse [beamedto.com/stocks](https://beamedto.com/stocks) to check whether the issuer is currently covered.
