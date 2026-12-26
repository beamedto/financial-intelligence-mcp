# Beamedto MCP Integration Guide

Connect Claude Desktop, Claude Code, Cursor, VS Code, or your own Python application directly to Beamedto's hosted Streamable HTTP MCP server. No local server installation or API key is required during the free public beta.

## Connection details

| Setting | Value |
| --- | --- |
| Endpoint URL | `https://beamedto.com/mcp` |
| Transport | Stateless Streamable HTTP (`JSON-RPC 2.0` over `POST`) |
| Metadata check | `GET https://beamedto.com/mcp` |
| Protocol versions | `2025-03-26`, `2024-11-05` |
| Authentication | None (free public beta) |
| Rate limit | 30 requests per minute per client (shared with REST `/api/v1/*`) |
| Safety boundary | Read-only tools only; no trade execution, no writes, no arbitrary URL fetching |
| Official docs | [beamedto.com/developers/financial-mcp](https://beamedto.com/developers/financial-mcp) |

## Quick setup by client

### 1. Claude Desktop and claude.ai

Claude Desktop connects to remote Streamable HTTP MCP servers as Custom Connectors:

1. Open **Claude Desktop** (or [claude.ai](https://claude.ai)).
2. Go to **Settings > Connectors** (or **Customize > Connectors**).
3. Select **Add Custom Connector**.
4. Enter name `beamedto` and URL `https://beamedto.com/mcp`.
5. Save without configuring OAuth or headers (no auth is required during the beta).

See [configs/claude-desktop.md](./configs/claude-desktop.md) for full steps, including the `mcp-remote` bridge fallback for older desktop builds.

### 2. Claude Code

Run one command in your terminal:

```bash
claude mcp add --transport http beamedto https://beamedto.com/mcp
```

Add `--scope user` to enable Beamedto across all projects, or copy [configs/claude-code.mcp.json](./configs/claude-code.mcp.json) to `.mcp.json` in your repository root:

```json
{
  "mcpServers": {
    "beamedto": {
      "type": "http",
      "url": "https://beamedto.com/mcp"
    }
  }
}
```

### 3. Cursor

Copy [configs/cursor.mcp.json](./configs/cursor.mcp.json) into `~/.cursor/mcp.json` (global) or `.cursor/mcp.json` (project):

```json
{
  "mcpServers": {
    "beamedto": {
      "url": "https://beamedto.com/mcp"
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
      "url": "https://beamedto.com/mcp"
    }
  }
}
```

### 5. Other Streamable HTTP MCP clients

Use [configs/generic.mcp.json](./configs/generic.mcp.json) or configure your client with URL `https://beamedto.com/mcp` and transport `streamable-http`.

## Minimal Python MCP client

Run the standalone Python example in [python/](./python/) with zero external dependencies (Python 3.10+):

```bash
python3 examples/mcp/python/client.py
```

See [python/README.md](./python/README.md) for custom flags and environment variables.

## Example prompts

See [prompts.md](./prompts.md) for ready-to-paste prompts covering:

- Company research and SEC XBRL financial context
- Recent corporate and regulatory developments
- US economic releases (CPI-U) and central bank decisions
- Connected multi-event timelines
- Historical point-in-time queries with `as_of`

## Available MCP tools (12 read-only tools)

| Tool | Required arguments | What it returns |
| --- | --- | --- |
| `search_entities` | None (`q`, `limit`) | Matching US S&P 500 and UK FTSE 100 companies, economic series, and developments naming an organisation. |
| `get_company` | `identifier` | Company profile, What-changed summary, issuer-isolated filings, related developments with connection tier, facts, SEC XBRL series metadata, and linked stories. |
| `list_events` | None (filters: `entity_id`, `include_related`, `kind`, `section`, `order`, `topic`, `geography`, `level`, `verification`, `material_only`, `dedupe`, `as_of`, `cursor`, `limit`) | Unified feed of company filings and corporate, economic, political, and global news with source citations. |
| `get_event` | `event_id` | Full single event record with facts, primary sources, revisions, and structured intelligence. |
| `list_stories` | None (`entity_id`, `topic`, `status`, `as_of`) | Curated investigations and automated evolving timelines with current status and next known dates. |
| `get_story` | `slug` | Connected timeline with dated steps, `position` (started, latest, unresolved, milestones), `affectedCompanies`, and linked events. |
| `get_series` | `series_id` | Dated observations for SEC XBRL series (for example `ser_nvda_revenue_q`) or BLS CPI-U series (`ser_us_cpi_yoy_m`), preserving missing periods as explicit `null`. |
| `get_market_snapshot` | None (`segment`, `country`, `as_of`) | Latest reported fundamentals and sector medians across covered US and UK issuers. |
| `compare_companies` | `identifiers` (up to 6) | Side-by-side SEC XBRL time series (`revenue_q`, `gross_profit_q`, `operating_income_q`, `net_income_q`, `eps_diluted_q`, `cash_q`, `debt_q`). |
| `get_daily_briefing` | None (`as_of`, `time_axis`, `limit`) | Prioritised, deduplicated daily material briefing with active timelines, macro releases, and coverage counts. |
| `get_updates` | None (`companies`, `topics`, `stories`, `since`, `time_axis`, `cursor`, `limit`) | Material developments since a timestamp for named companies, topics, and stories, with `nextSince` and `nextCursor`. |
| `get_market_prices` | None (`segment`, `country`, `as_of`) | Share-price licensing status across covered symbols. Currently returns `licensedFeedEnabled: false` rather than substituting revenue or invented figures. |

## Authentication and rate limits

- **Authentication:** No API key, bearer token, or login is required during the free public beta.
- **Rate limits:** 30 requests per minute per client IP, shared across `/mcp` and `/api/v1/*`.
- **Rate-limit headers:** Every `POST /mcp` response includes `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `X-RateLimit-Reset`.
- **HTTP 429:** When exceeded, the server returns HTTP `429` with JSON-RPC error code `-32029` and a `Retry-After` header in seconds.
- **Batch size:** JSON-RPC batch arrays must contain between 1 and 10 messages.

## Troubleshooting

1. **Client expects SSE instead of Streamable HTTP.**
   Beamedto uses stateless Streamable HTTP (`POST https://beamedto.com/mcp` returning `application/json`). Confirm your client is configured for `http` or `streamable-http`, not legacy `sse`.
2. **Verify the endpoint is reachable.**
   Run `curl -s https://beamedto.com/mcp` to confirm you receive the JSON server metadata and 12 tool names.
3. **HTTP 429 rate limit exceeded.**
   Wait the number of seconds reported in `Retry-After` before retrying. Keep interactive tool calls focused and avoid polling in tight loops.
4. **Empty results on `as_of` queries.**
   Pass `as_of` as `YYYY-MM-DD` or an ISO-8601 UTC timestamp (`2025-04-16T23:59:59Z`). Day-precision filings are excluded from intraday timestamps until the UTC day closes.
5. **Tool returns `NOT_FOUND` for a ticker.**
   Run `search_entities` first to confirm whether the issuer is in the current covered universe (currently 66 US and UK issuers plus US CPI-U).
