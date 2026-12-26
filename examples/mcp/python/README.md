# Minimal Python MCP Client

This standalone Python script connects directly to Beamedto's hosted Streamable HTTP MCP server (`https://beamedto.com/mcp`) using only the Python 3.10+ standard library.

## Quick start

```bash
python3 examples/mcp/python/client.py
```

No `pip install` or API key is required during the free public beta.

## Optional arguments and environment variables

```bash
# Optional: copy .env.example if you want to override defaults
cp examples/mcp/python/.env.example examples/mcp/python/.env

# Inspect a different company or historical cut-off date
python3 examples/mcp/python/client.py --company AMD --as-of 2025-04-16
```

| Variable | Default | Purpose |
| --- | --- | --- |
| `BEAMEDTO_MCP_URL` | `https://beamedto.com/mcp` | Remote Streamable HTTP MCP endpoint |
| `BEAMEDTO_TIMEOUT_SECONDS` | `20` | HTTP timeout per request |

## What the script demonstrates

1. `initialize` handshake (`protocolVersion: 2025-03-26`) and `notifications/initialized` notification
2. `tools/list` discovery against the live server
3. `search_entities` to resolve a ticker or organisation
4. `get_company` to inspect issuer-isolated filings, related developments, and SEC XBRL series
5. `list_events` with `kind="news"` and `order="desc"` for newest developments
6. `get_story` with an explicit `as_of` historical UTC cut-off
7. Rate-limit header inspection (`X-RateLimit-Remaining`) and `Retry-After` handling on HTTP 429
