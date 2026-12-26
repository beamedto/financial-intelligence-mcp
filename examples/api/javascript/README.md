# Beamedto REST API — TypeScript / JavaScript Examples

Standalone TypeScript examples for Beamedto's versioned REST API (`/api/v1/*`) using Node.js built-in `fetch` with zero runtime dependencies.

## Quick start

### Node.js 22.6+ (native TypeScript execution, zero install)

```bash
node examples/api/javascript/src/examples.ts
node examples/api/javascript/src/briefing.ts NVDA
```

### Node.js 18 to 21 (via `tsx`)

```bash
cd examples/api/javascript
npm install
npm run examples
npm run briefing -- NVDA
```

## Optional flags and configuration

```bash
# Optional environment overrides
cp examples/api/javascript/.env.example examples/api/javascript/.env

# Historical point-in-time briefing or JSON output
node examples/api/javascript/src/briefing.ts NVDA --as-of 2025-05-29
node examples/api/javascript/src/briefing.ts AMD --json
```

## Files

- `src/client.ts` — Typed REST client with `.env` loading, structured `BeamedtoApiError`, HTTP 429 `Retry-After` backoff, and async generator cursor pagination (`paginateEvents`).
- `src/examples.ts` — Walks through company search, company financial series, latest events with pagination, event details, and connected stories.
- `src/briefing.ts` — Generates a source-backed company research briefing combining SEC XBRL financial context, recent filings, related news, and active timelines.
