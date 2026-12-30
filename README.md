<p align="left">
  <a href="https://beamedto.com">
    <img src="./assets/beamedto-banner.png" alt="beamedto: What changed, when it became public, and where to verify it." width="640" />
  </a>
</p>

# Beamedto Financial Intelligence: Remote MCP and REST API

Official developer examples, client configurations, and integration guides for [Beamedto](https://beamedto.com), a source-backed financial research platform with a hosted **financial data MCP** server (`https://beamedto.com/mcp/account` via OAuth, or public demo `https://beamedto.com/mcp`) and versioned **financial news API** and **SEC filings API** (`https://beamedto.com/api/v1/*`).

Every record answers one question: **what changed, when did it become public, and where can I verify it?**

- **Website:** [beamedto.com](https://beamedto.com)
- **Account & Free API Key:** [beamedto.com/account](https://beamedto.com/account)
- **Developer Hub & Live Playground:** [beamedto.com/developers](https://beamedto.com/developers)
- **Remote MCP Endpoints:** `https://beamedto.com/mcp/account` (OAuth, recommended) and `https://beamedto.com/mcp` (anonymous demo) ([MCP Guide](https://beamedto.com/developers/financial-mcp))
- **Official MCP Registry:** [`com.beamedto/financial-intelligence`](https://registry.modelcontextprotocol.io/?q=com.beamedto%2Ffinancial-intelligence) ([registry record](https://registry.modelcontextprotocol.io/v0.1/servers/com.beamedto%2Ffinancial-intelligence/versions/latest))
- **REST API Base URL:** `https://beamedto.com/api/v1` ([REST Reference](https://beamedto.com/developers/financial-events-api) | [OpenAPI 3.1.0](https://beamedto.com/api/v1/openapi.json))
- **Access:** Read-only. Anonymous demo available without sign-in, or create a free account at [beamedto.com/account](https://beamedto.com/account) for higher shared REST & MCP limits. See [beamedto.com/developers#plans](https://beamedto.com/developers#plans) for current plans and limits.

---

## What Beamedto provides

Beamedto connects corporate filings, financial statements, official releases, economic data, and source-linked news into one verifiable research model shared across web, REST, and MCP:

- **Company fundamentals (SEC XBRL & UK Companies House):** Quarterly, semiannual, and annual reported revenue, gross profit, operating income, net income, diluted EPS, cash, and long-term debt across hundreds of major US and UK listed companies, keeping currencies and reporting periods explicit.
- **SEC disclosures, corporate events, and confirmed results dates:** Material Form 8-K, 10-Q, and 10-K disclosures alongside UK filings, separated cleanly from routine administrative updates, plus company-confirmed upcoming earnings dates (`nextResults`) linked to the issuer's own notice.
- **Financial news and official releases:** Developments from central banks, regulators, government departments, company newsrooms, and multi-outlet reports, labelled by source level (`official_record`, `company_statement`, `media_report`) and verification status.
- **Economic releases:** Dated U.S. Bureau of Labor Statistics (BLS) CPI-U series (`ser_us_cpi_yoy_m`, `ser_us_cpi_mom_m`) and macroeconomic developments, preserving missing periods as explicit `null` values with `missingReason`.
- **Connected event timelines:** Persistent multi-event investigations and evolving timelines (such as `us-chip-export-restrictions`) with what started the story, what changed last, documented company exposure, unresolved items, and stated dates ahead.
- **Historical cut-offs (`as_of`):** Reconstruct what was publicly disclosed at any UTC date or timestamp without look-ahead bias, preserving `eventTime`, `publicDisclosureTime`, and `ingestionTime` separately.

## Who this is for

- **Investors and analysts** using **Claude financial research** workflows or Cursor to inspect filings, timelines, and company financials with direct primary source links.
- **Researchers and quants** running historical point-in-time queries (`as_of`) across corporate disclosures, SEC XBRL time series, and BLS CPI-U releases.
- **Developers** building AI-powered **stock market research tools**, monitoring pipelines, or research briefings via MCP or REST.

---

## Start in under five minutes

Choose either route below. Both read from the same hosted production query engine, share one account allowance, and agree on IDs, values, units, dates, and primary source citations.

### Route 1: Connect an AI assistant via Remote MCP

With a free account ([beamedto.com/account](https://beamedto.com/account)), connect any Streamable HTTP MCP client to `https://beamedto.com/mcp/account` and complete the standard MCP OAuth prompt. No manual API key copy-paste is needed.

To try the anonymous demo without signing in, use `https://beamedto.com/mcp` instead.

**Claude Code:**

```bash
# Recommended: free account via OAuth
claude mcp add --transport http beamedto https://beamedto.com/mcp/account

# Or try the anonymous demo without signing in
claude mcp add --transport http beamedto-demo https://beamedto.com/mcp
```

**Cursor** (`~/.cursor/mcp.json` or `.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "beamedto": {
      "url": "https://beamedto.com/mcp/account"
    }
  }
}
```

**Claude Desktop / claude.ai:** Open **Settings > Connectors > Add Custom Connector**, enter `https://beamedto.com/mcp/account`, and follow the OAuth sign-in prompt (or use `https://beamedto.com/mcp` for the anonymous demo).

**Minimal Python MCP demo client (zero third-party dependencies, anonymous demo endpoint):**

```bash
python3 examples/mcp/python/client.py
```

See [examples/mcp/README.md](./examples/mcp/README.md) for VS Code config, OAuth notes, troubleshooting, and [ready-to-paste research prompts](./examples/mcp/prompts.md).

### Route 2: Integrate directly via the REST API

Use cURL, Python, or TypeScript/JavaScript without MCP. Create a free account at [beamedto.com/account](https://beamedto.com/account) to generate a Bearer API key, or omit the `Authorization` header to test the anonymous demo.

**cURL:**

```bash
# Anonymous demo (no sign-in required)
curl -s "https://beamedto.com/api/v1/stories/us-chip-export-restrictions?as_of=2025-04-16"

# Authenticated request using a free API key from https://beamedto.com/account
curl -s -H "Authorization: Bearer $BEAMEDTO_API_KEY" "https://beamedto.com/api/v1/companies/NVDA"
```

**Python (zero external dependencies):**

```bash
# Optional: uncomment to use your free account key from https://beamedto.com/account
# export BEAMEDTO_API_KEY="your_key_here"
python3 examples/api/python/examples.py
python3 examples/api/python/company_briefing.py NVDA
```

**TypeScript / Node.js (native on Node 22.18+, or via `npm install` on Node 18 to 22.17):**

```bash
# Optional: uncomment to use your free account key from https://beamedto.com/account
# export BEAMEDTO_API_KEY="your_key_here"
node examples/api/javascript/src/examples.ts
node examples/api/javascript/src/briefing.ts NVDA
```

See [examples/api/README.md](./examples/api/README.md) for full endpoint documentation, authentication, pagination, and error handling.

---

## Available tools and endpoints

### Remote MCP tools (`POST /mcp/account` or `POST /mcp`)

For the live, authoritative list of tools and parameter schemas, inspect `GET https://beamedto.com/mcp` or [beamedto.com/developers/financial-mcp](https://beamedto.com/developers/financial-mcp).

| Tool | Description |
| --- | --- |
| `search_entities` | Search covered US and UK companies, economic series, and developments naming an organisation. |
| `get_company` | Company dossier, What-changed summary, confirmed `nextResults` date, issuer-isolated filings, related news with connection tier, facts, and SEC XBRL series metadata. |
| `list_events` | Unified feed of filings and news with filters for `entity_id`, `include_related`, `kind`, `section`, `topic`, `geography`, `level`, `verification`, `relationship`, `material_only`, `dedupe`, `as_of`, and `cursor`. |
| `get_event` | Full single event record with facts, primary source citations, revisions, and structured intelligence. |
| `list_stories` | List reviewed investigations and automated timelines with current status and next known dates. |
| `get_story` | Fetch a connected timeline with dated steps, `position`, `affectedCompanies`, and `as_of` filtering. |
| `get_series` | Dated SEC XBRL or BLS CPI-U observations with explicit `null` values for missing periods. |
| `get_market_snapshot` | Multi-company fundamentals snapshot and sector medians across covered US and UK issuers. |
| `compare_companies` | Compare an SEC XBRL metric (`revenue_q`, `gross_profit_q`, `operating_income_q`, `net_income_q`, `eps_diluted_q`, `cash_q`, `debt_q`) across up to 6 companies. |
| `get_daily_briefing` | Prioritised, deduplicated daily briefing of material developments, active timelines, and macro releases. |
| `get_updates` | Incremental feed of material developments since a timestamp for named companies, topics, and stories. |
| `get_market_prices` | Genuine share-price licensing status (kept strictly separate from fundamentals). |

### REST API endpoints (`https://beamedto.com/api/v1/*`)

For the full schema and query parameters, see [OpenAPI 3.1.0](https://beamedto.com/api/v1/openapi.json) or [beamedto.com/developers/financial-events-api](https://beamedto.com/developers/financial-events-api).

| Endpoint | Returns |
| --- | --- |
| `GET /api/v1/search?q=NVDA` | Matching companies, economic series, and developments |
| `GET /api/v1/companies/{id}` | Company profile, What-changed summary, `nextResults`, filings, related news, facts, series, stories |
| `GET /api/v1/companies/{id}/peers?metric=revenue_q` | Peer comparison on an SEC XBRL series |
| `GET /api/v1/events` | Paginated feed of filings and news (`nextCursor`, `totalCount`) |
| `GET /api/v1/events/{id}` | Single event with full `intelligence`, `facts`, `sources`, and `revisions` |
| `GET /api/v1/stories` | Active reviewed investigations and evolving timelines |
| `GET /api/v1/stories/{slug}` | Connected timeline, `position`, `affectedCompanies`, and linked events |
| `GET /api/v1/series/{id}/observations` | Dated SEC XBRL or BLS CPI-U observations |
| `GET /api/v1/markets` | Multi-company fundamentals snapshot and sector medians |
| `GET /api/v1/briefing` | Prioritised daily material intelligence briefing |
| `GET /api/v1/updates` | Incremental developments since a timestamp with `nextSince` and `nextCursor` |
| `GET /api/v1/market-prices` | Share-price licensing status |
| `GET /api/v1/openapi.json` | Machine-readable OpenAPI 3.1.0 schema (unmetered) |

---

## Example response

An illustrative response excerpt from `GET https://beamedto.com/api/v1/events/evt_nvda_20250415_h20_8k` (same event fields returned by MCP `get_event`, which returns `event` and `freshness` at the top level):

```json
{
  "data": {
    "event": {
      "eventId": "evt_nvda_20250415_h20_8k",
      "headline": "NVIDIA discloses US export licence requirement for H20 and up to ~$5.5bn charge",
      "eventTime": "2025-04-09T00:00:00.000Z",
      "publicDisclosureTime": "2025-04-15T21:22:59.000Z",
      "facts": [
        {
          "id": "fact_nvda_q1fy26_h20_charge_estimate",
          "label": "Estimated Q1 FY2026 H20 charge (upper bound)",
          "value": 5500,
          "unit": "USD_millions",
          "currency": "USD",
          "valueKind": "estimate_upper_bound",
          "fiscalPeriod": "Q1 FY2026",
          "sourceId": "src_nvda_20250415_8k_h20"
        }
      ],
      "sources": [
        {
          "sourceId": "src_nvda_20250415_8k_h20",
          "publisher": "U.S. Securities and Exchange Commission (EDGAR)",
          "title": "NVIDIA Corporation Form 8-K (Item 8.01, H20 export license requirement)",
          "section": "Item 8.01 Other Events",
          "permanentUrl": "https://www.sec.gov/Archives/edgar/data/1045810/000104581025000082/nvda-20250409.htm",
          "accessionOrReleaseId": "0001045810-25-000082"
        }
      ]
    }
  },
  "meta": {
    "apiVersion": "v1",
    "surface": "rest",
    "freshness": {
      "mode": "scheduled_ingestion",
      "lastSuccessfulCheck": "2026-12-30T20:00:00.000Z",
      "stale": false
    }
  }
}
```

---

## Accounts, rate limits, coverage, and current limitations

Beamedto is designed for research preparation and monitoring. Read these boundaries before building on the service:

- **Accounts and rate limits:** All tiers serve the same public research dataset.
  - **Anonymous demo (no sign-in):** 20 successful calls per UTC day per client (shared across anonymous `/api/v1/*` and `/mcp`), with a 30 requests/minute burst limit.
  - **Free account ([beamedto.com/account](https://beamedto.com/account)):** 1,000 successful calls per UTC calendar month shared across REST API keys (`Authorization: Bearer`) and MCP OAuth (`/mcp/account`), with a 60 requests/minute burst limit.
  - **Higher tiers (early access):** Developer and Business tiers offer higher monthly call allowances and, on Business, custom burst limits and a commercial redistribution licence. See [beamedto.com/developers#plans](https://beamedto.com/developers#plans) and [beamedto.com/terms#api-licence](https://beamedto.com/terms#api-licence) for current plans, pricing, and licence terms.
  - **What counts:** Each successful REST data response or MCP `tools/call` result counts once. `GET /api/v1/openapi.json`, MCP handshakes (`initialize`, `notifications/initialized`, `ping`), `tools/list`, and error responses do not count.
  - **Headers:** Metered authenticated responses and quota 429s include `X-Quota-Limit`, `X-Quota-Remaining`, and `X-Quota-Reset` (successful authenticated responses omit `X-RateLimit-*`). Anonymous responses and burst 429s expose `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `X-RateLimit-Reset`. Always honour `Retry-After` on HTTP 429.
  - **Keep REST keys and MCP OAuth separate:** Use your REST API key only with `/api/v1/*`. Use OAuth at `/mcp/account` for authenticated MCP clients; public `/mcp` rejects `Authorization` headers.
- **Live coverage:** Covers hundreds of major US and UK listed issuers, US CPI-U inflation series, active connected timelines, and ongoing official releases and source-linked news. Browse current company and story coverage at [beamedto.com/stocks](https://beamedto.com/stocks) and [beamedto.com/research](https://beamedto.com/research), or inspect live counts via `GET /api/v1/briefing` (`data.stats`).
- **No live quotes or real-time market prices:** Beamedto is not a real-time price feed or brokerage platform. When a licensed price feed is unavailable, `/api/v1/market-prices` and `get_market_prices` report `licensedFeedEnabled: false` rather than substituting revenue or inventing share prices.
- **Not financial advice or trade execution:** Nothing returned by Beamedto is an investment recommendation, trade signal, or financial advice.
- **Data freshness and delays:** Every response carries `meta.freshness` (`lastSuccessfulCheck`, `lastSubstantiveChange`, `stale`, `delayNotice`). Each event keeps `eventTime`, `publicDisclosureTime`, and `ingestionTime` separate. Automated news briefings are drafted by a language model from listed sources and verified in code against source figures, dates, and quotations before publication (see [beamedto.com/methodology](https://beamedto.com/methodology)).
- **Currency and period discipline:** Company fundamentals are reported in each issuer's filing currency (`USD`, `GBP`, `EUR`) and reporting frequency (`quarterly`, `semiannual`, `annual`) without silent FX conversion or annualisation.

---

## Repository structure

```text
.
├── README.md
├── LICENSE                       # MIT License for example code and docs in this repo
├── DATA_TERMS.md                 # Terms governing Beamedto's hosted API, MCP, and data
├── CONTRIBUTING.md
├── .env.example
├── server.json                   # Official MCP Registry manifest (remote streamable-http)
├── assets/
│   ├── beamedto-icon.png
│   └── beamedto-banner.png
├── docs/
│   ├── github-metadata.md        # Repository description, topics, and publication checklist
│   └── mcp-registry.md           # Registry listing, verification, and how to publish a new version
└── examples/
    ├── mcp/                      # Standalone MCP setup, client configs, prompts, Python client
    └── api/                      # Standalone REST API examples (cURL, Python, TypeScript/JS)
```

---

## Licensing and data terms

- **Example code in this repository:** Licensed under the [MIT License](./LICENSE).
- **Hosted API, MCP server, and returned financial data:** Governed separately by [Beamedto's API and MCP Licence](https://beamedto.com/terms#api-licence), [Terms and Conditions](https://beamedto.com/terms), and underlying primary source licences. See [DATA_TERMS.md](./DATA_TERMS.md) for details.

Questions, corrections, or feedback: `hello@beamedto.com` | [beamedto.com/developers](https://beamedto.com/developers)
