# Minimal Python MCP Client

This standalone Python script connects directly to Beamedto's hosted Streamable HTTP MCP server using only the Python 3.10+ standard library. By default it uses the anonymous demo endpoint (`https://beamedto.com/mcp`).

## Quick start

```bash
python3 examples/mcp/python/client.py
```

No `pip install` is required. Each run makes 4 metered `tools/call` requests (plus unmetered `initialize` and `tools/list`). See [beamedto.com/developers#plans](https://beamedto.com/developers#plans) for current demo and account limits.

> **Need higher monthly limits in scripts?** Interactive MCP clients (Claude, Cursor, VS Code) authenticate to `https://beamedto.com/mcp/account` using standard MCP OAuth. For headless Python or Node.js scripts, use the [REST API examples](../../api/) with a free `BEAMEDTO_API_KEY` from [beamedto.com/account](https://beamedto.com/account). Never send a REST API key to `/mcp` or `/mcp/account`.

## Optional arguments and environment variables

```bash
# Optional: copy .env.example if you want to override defaults
cp examples/mcp/python/.env.example examples/mcp/python/.env

# Inspect a different company or historical cut-off date
python3 examples/mcp/python/client.py --company AMD --as-of 2025-04-16
```

| Variable | Default | Purpose |
| --- | --- | --- |
| `BEAMEDTO_MCP_URL` | `https://beamedto.com/mcp` (or `https://beamedto.com/mcp/account` when `BEAMEDTO_OAUTH_TOKEN` is set) | Remote Streamable HTTP MCP endpoint |
| `BEAMEDTO_OAUTH_TOKEN` | *(unset)* | Optional OAuth access token for `/mcp/account` (do not set a REST API key) |
| `BEAMEDTO_TIMEOUT_SECONDS` | `20` | HTTP timeout per request |

## What the script demonstrates

1. `initialize` handshake (`protocolVersion: 2025-03-26`) and `notifications/initialized` notification (unmetered)
2. `tools/list` discovery against the live server (unmetered)
3. `search_entities` to resolve a ticker or organisation
4. `get_company` to inspect issuer-isolated filings, confirmed `nextResults` date, related developments, and SEC XBRL series
5. `list_events` with `kind="news"` and `order="desc"` for newest developments
6. `get_story` with an explicit `as_of` historical UTC cut-off
7. Rate-limit and quota header inspection (`X-RateLimit-*`, `X-Quota-*`) and bounded `Retry-After` handling on burst HTTP 429 responses
