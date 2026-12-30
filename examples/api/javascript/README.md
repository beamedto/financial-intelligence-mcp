# Beamedto REST API — TypeScript / JavaScript Examples

Standalone TypeScript examples for Beamedto's versioned REST API (`/api/v1/*`) using Node.js built-in `fetch` with zero runtime dependencies.

## Quick start

Uncomment and set `BEAMEDTO_API_KEY` from [beamedto.com/account](https://beamedto.com/account) to use your monthly account allowance, or omit it to use the anonymous demo. See [beamedto.com/developers#plans](https://beamedto.com/developers#plans) for current limits.

### Node.js 22.18+ (native TypeScript execution, zero install)

```bash
# Optional: uncomment to use your free account key
# export BEAMEDTO_API_KEY="your_key_here"
node examples/api/javascript/src/examples.ts       # 8 REST calls
node examples/api/javascript/src/briefing.ts NVDA  # 2 REST calls
```

### Node.js 18 to 22.17 (via `tsx`)

```bash
cd examples/api/javascript
npm install
npm run examples
npm run briefing -- NVDA
```

## Optional flags and configuration

```bash
# Optional environment overrides (including BEAMEDTO_API_KEY)
cp examples/api/javascript/.env.example examples/api/javascript/.env

# Historical point-in-time briefing or JSON output
node examples/api/javascript/src/briefing.ts NVDA --as-of 2025-05-29
node examples/api/javascript/src/briefing.ts AMD --json
```

## Files

- `src/client.ts` — Typed REST client with `.env` loading, optional `BEAMEDTO_API_KEY` Bearer auth, `X-Quota-*` and `X-RateLimit-*` tracking, structured `BeamedtoApiError`, bounded HTTP 429 burst retry, and async generator cursor pagination (`paginateEvents`).
- `src/examples.ts` — Walks through company search, company financial series, latest events with pagination, event details, and connected stories.
- `src/briefing.ts` — Generates a source-backed company research briefing combining SEC XBRL financial context, confirmed `nextResults` date, recent filings, related news, and active timelines.
