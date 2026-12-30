# Beamedto REST API — Python Examples

Standalone Python 3.10+ examples for Beamedto's versioned REST API (`/api/v1/*`). Uses only the Python standard library so you can run every script immediately without installing packages.

## Quick start

```bash
# Optional: uncomment and set a free account key from https://beamedto.com/account
# Leave unset to use the anonymous demo (see https://beamedto.com/developers#plans)
# export BEAMEDTO_API_KEY="your_key_here"

# Run endpoint walkthrough (8 REST calls: search, financials, events, details, stories, pagination)
python3 examples/api/python/examples.py

# Run the company research briefing (2 REST calls: financial context + developments + source links)
python3 examples/api/python/company_briefing.py NVDA
```

## Optional flags and configuration

```bash
# Optional environment overrides (including BEAMEDTO_API_KEY)
cp examples/api/python/.env.example examples/api/python/.env

# Historical point-in-time briefing or JSON output
python3 examples/api/python/company_briefing.py NVDA --as-of 2025-05-29
python3 examples/api/python/company_briefing.py AMD --json
```

## Files

- `beamedto_client.py` — Reusable client with `.env` support, optional `BEAMEDTO_API_KEY` Bearer auth, `X-Quota-*` and `X-RateLimit-*` header tracking, structured error handling, bounded HTTP 429 burst retry, and cursor pagination (`iter_events`).
- `examples.py` — Demonstrates company search, company financials, latest events, event details, connected stories, and 2-page cursor pagination.
- `company_briefing.py` — Builds a source-linked company research briefing combining latest SEC XBRL fundamentals, confirmed `nextResults` date, own filings, related news developments, and active timelines.
