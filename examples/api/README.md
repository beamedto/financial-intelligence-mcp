# Beamedto REST API Integration Guide

Integrate Beamedto's versioned REST API (`/api/v1/*`) directly into Python, TypeScript/JavaScript, or shell scripts without using MCP. Every endpoint is read-only, returns JSON (`{ "data": ..., "meta": ... }`), and uses the same query engine as the web platform and remote MCP server.

## Connection details

| Setting | Value |
| --- | --- |
| Base URL | `https://beamedto.com` |
| OpenAPI 3.1.0 schema | [beamedto.com/api/v1/openapi.json](https://beamedto.com/api/v1/openapi.json) (unmetered) |
| Authentication | Optional `Authorization: Bearer <BEAMEDTO_API_KEY>` header from a free account at [beamedto.com/account](https://beamedto.com/account) |
| Rate limits & quotas | Shared REST & MCP allowances by tier (or anonymous demo without a key); see [beamedto.com/developers#plans](https://beamedto.com/developers#plans) |
| Historical cut-offs | `as_of=YYYY-MM-DD` or ISO-8601 UTC (`time_axis=public_disclosure` or `ingestion`) |
| Official reference | [beamedto.com/developers/financial-events-api](https://beamedto.com/developers/financial-events-api) |

## Examples in this directory

| Folder | Language | Highlights |
| --- | --- | --- |
| [curl/](./curl/requests.sh) | cURL / Bash | Equivalent one-line HTTP requests (with optional `BEAMEDTO_API_KEY`) for search, company financials, events, stories, updates, and `as_of` cut-offs |
| [python/](./python/) | Python 3.10+ (zero external deps) | Reusable client with Bearer auth, quota/rate-limit tracking, 429 burst retry, and pagination, plus endpoint walkthrough and company research briefing |
| [javascript/](./javascript/) | TypeScript / Node.js 18+ (zero runtime deps) | Typed `fetch` client with Bearer auth, quota/rate-limit tracking, 429 burst retry, and async pagination, plus endpoint walkthrough and company research briefing |

## Key endpoints

See [OpenAPI 3.1.0](https://beamedto.com/api/v1/openapi.json) for full request parameters and response schemas.

| Endpoint | Purpose |
| --- | --- |
| `GET /api/v1/search?q=NVDA` | Search covered US and UK companies, economic series, and developments naming an organisation |
| `GET /api/v1/companies/{id}` | Issuer-isolated company dossier: profile, What-changed summary, confirmed `nextResults` date, filings, related developments, facts, SEC XBRL series, and stories |
| `GET /api/v1/companies/{id}/peers?metric=revenue_q` | Compare a company against sector peers on an SEC XBRL financial metric |
| `GET /api/v1/events` | Unified paginated feed of filings and news (`entity_id`, `include_related`, `story_slug`, `kind`, `section`, `order`, `topic`, `geography`, `event_type`, `from`, `to`, `materiality`, `level`, `verification`, `relationship`, `significance`, `material_only`, `dedupe`, `as_of`, `time_axis`, `cursor`, `limit`) |
| `GET /api/v1/events/{id}` | Single event with full `intelligence`, `facts`, `sources`, `verification`, and `revisions` |
| `GET /api/v1/stories` | List reviewed investigations and automated timelines (`entity_id`, `topic`, `status`, `as_of`, `time_axis`) |
| `GET /api/v1/stories/{slug}` | Connected timeline with dated steps, `position`, `affectedCompanies`, and linked events |
| `GET /api/v1/series/{id}/observations` | Dated SEC XBRL or BLS CPI-U observations with explicit `null` for missing periods |
| `GET /api/v1/markets` | Multi-company fundamentals snapshot and sector medians (`country`, `segment`, `as_of`) |
| `GET /api/v1/briefing` | Prioritised, deduplicated daily material briefing with active timelines and macro releases |
| `GET /api/v1/updates` | Incremental feed of material developments since a timestamp (`companies`, `topics`, `stories`, `since`, `as_of`, `time_axis` defaulting to `ingestion`, `cursor`, `limit`) |
| `GET /api/v1/market-prices` | Share-price licensing status (kept strictly separate from company fundamentals) |

## Quick start

Uncomment and set `BEAMEDTO_API_KEY` from [beamedto.com/account](https://beamedto.com/account) to use your monthly account allowance, or leave it unset to run against the anonymous demo. Keep API keys in environment variables or a secret store, never in URLs or client bundles.

### cURL

```bash
# Optional: uncomment to use your free account key
# export BEAMEDTO_API_KEY="your_key_here"
bash examples/api/curl/requests.sh
```

### Python

```bash
# Optional: uncomment to use your free account key
# export BEAMEDTO_API_KEY="your_key_here"
python3 examples/api/python/examples.py
python3 examples/api/python/company_briefing.py NVDA
```

### TypeScript / Node.js

```bash
# Optional: uncomment to use your free account key
# export BEAMEDTO_API_KEY="your_key_here"

# Node 22.18+ runs TypeScript directly with zero installation:
node examples/api/javascript/src/examples.ts
node examples/api/javascript/src/briefing.ts NVDA

# Node 18 to 22.17:
cd examples/api/javascript && npm install && npm run examples && npm run briefing -- NVDA
```

## Authentication, rate limits, pagination, and error handling

- **Account quota headers:** Metered authenticated responses and quota `429`s return `X-Quota-Limit`, `X-Quota-Remaining`, and `X-Quota-Reset` (UTC reset timestamp), and omit `X-RateLimit-*` on successful responses. Each successful REST data call counts once; errors and `/api/v1/openapi.json` do not count.
- **Burst rate-limit headers:** Anonymous responses and burst `429`s include `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `X-RateLimit-Reset`.
- **HTTP 429 (`RATE_LIMITED` or `QUOTA_EXCEEDED`):** Check `error.code` and `Retry-After`. Both example clients automatically retry short burst limits (`RATE_LIMITED` with `Retry-After <= 60s`) and stop immediately on `QUOTA_EXCEEDED` (monthly account allowance) or on `RATE_LIMITED` with `Retry-After` above 60 seconds (such as the anonymous daily demo limit).
- **Cursor pagination:** Pass `limit` (1 to 50) to `/api/v1/events` or `/api/v1/updates`. When `data.nextCursor` is non-null, pass it as `cursor` on the next request while keeping all other query parameters identical.
- **Error codes:** `400` (`INVALID_FILTER`, `INVALID_AS_OF`, `INVALID_TIME_AXIS`, `INVALID_KIND`, `INVALID_ORDER`, `INVALID_CURSOR`), `401` (`INVALID_KEY`), `404` (`NOT_FOUND`), `429` (`RATE_LIMITED`, `QUOTA_EXCEEDED`), `500` (`INTERNAL_ERROR`), and `503` (`ACCOUNT_UNAVAILABLE`).
