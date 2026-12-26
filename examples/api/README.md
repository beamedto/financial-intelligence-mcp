# Beamedto REST API Integration Guide

Integrate Beamedto's versioned REST API (`/api/v1/*`) directly into Python, TypeScript/JavaScript, or shell scripts without using MCP. Every endpoint is read-only, returns JSON (`{ "data": ..., "meta": ... }`), and uses the same query engine as the web platform and remote MCP server.

## Connection details

| Setting | Value |
| --- | --- |
| Base URL | `https://beamedto.com` |
| OpenAPI 3.1.0 schema | [beamedto.com/api/v1/openapi.json](https://beamedto.com/api/v1/openapi.json) |
| Authentication | None (free public beta) |
| Rate limit | 30 requests per minute per client (shared with `/mcp`) |
| Historical cut-offs | `as_of=YYYY-MM-DD` or ISO-8601 UTC (`time_axis=public_disclosure` or `ingestion`) |
| Official reference | [beamedto.com/developers/financial-events-api](https://beamedto.com/developers/financial-events-api) |

## Examples in this directory

| Folder | Language | Highlights |
| --- | --- | --- |
| [curl/](./curl/requests.sh) | cURL / Bash | Equivalent one-line HTTP requests for search, company financials, events, stories, updates, and `as_of` cut-offs |
| [python/](./python/) | Python 3.10+ (zero external deps) | Reusable client with 429 retry and pagination, endpoint walkthrough, and runnable company research briefing |
| [javascript/](./javascript/) | TypeScript / Node.js 18+ (zero runtime deps) | Typed `fetch` client with 429 retry and async pagination, endpoint walkthrough, and runnable company research briefing |

## Key endpoints

| Endpoint | Purpose |
| --- | --- |
| `GET /api/v1/search?q=NVDA` | Search covered US and UK companies, economic series, and developments naming an organisation |
| `GET /api/v1/companies/{id}` | Issuer-isolated company dossier: profile, What-changed summary, filings, related developments, facts, SEC XBRL series, and stories |
| `GET /api/v1/companies/{id}/peers?metric=revenue_q` | Compare a company against sector peers on an SEC XBRL financial metric |
| `GET /api/v1/events` | Unified paginated feed of filings and news (`entity_id`, `include_related`, `kind`, `section`, `order`, `topic`, `geography`, `level`, `material_only`, `dedupe`, `as_of`, `cursor`, `limit`) |
| `GET /api/v1/events/{id}` | Single event with full `intelligence`, `facts`, `sources`, `verification`, and `revisions` |
| `GET /api/v1/stories` | List reviewed investigations and automated timelines (`entity_id`, `topic`, `status`, `as_of`) |
| `GET /api/v1/stories/{slug}` | Connected timeline with dated steps, `position`, `affectedCompanies`, and linked events |
| `GET /api/v1/series/{id}/observations` | Dated SEC XBRL or BLS CPI-U observations with explicit `null` for missing periods |
| `GET /api/v1/markets` | Multi-company fundamentals snapshot and sector medians (`country`, `segment`, `as_of`) |
| `GET /api/v1/briefing` | Prioritised, deduplicated daily material briefing with active timelines and macro releases |
| `GET /api/v1/updates` | Incremental feed of material developments since a timestamp (`companies`, `topics`, `stories`, `since`, `cursor`) |
| `GET /api/v1/market-prices` | Share-price licensing status (kept strictly separate from company fundamentals) |

## Quick start

### cURL

```bash
bash examples/api/curl/requests.sh
```

### Python

```bash
python3 examples/api/python/examples.py
python3 examples/api/python/company_briefing.py NVDA
```

### TypeScript / Node.js

```bash
# Node 22.6+ runs TypeScript directly with zero installation:
node examples/api/javascript/src/examples.ts
node examples/api/javascript/src/briefing.ts NVDA

# Node 18-21:
cd examples/api/javascript && npm install && npm run examples && npm run briefing -- NVDA
```

## Rate limits, pagination, and error handling

- **Rate limit headers:** Inspect `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `X-RateLimit-Reset` on every response.
- **HTTP 429 (`RATE_LIMITED`):** Wait the seconds specified in `Retry-After` before retrying. Both clients implement bounded automatic retry on 429.
- **Cursor pagination:** Pass `limit` (1 to 50) to `/api/v1/events` or `/api/v1/updates`. When `data.nextCursor` is non-null, pass it as `cursor` on the next request while keeping all other query parameters identical.
- **Error codes:** `400` (`INVALID_AS_OF`, `INVALID_KIND`, `INVALID_ORDER`, `INVALID_CURSOR`), `404` (`NOT_FOUND`), and `429` (`RATE_LIMITED`).
