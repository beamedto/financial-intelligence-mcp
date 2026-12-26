<p align="left">
  <a href="https://beamedto.com">
    <img src="./assets/beamedto-wordmark.svg" alt="beamedto — What changed, when it became public, and where to verify it." width="640" />
  </a>
</p>

# Beamedto Financial Intelligence — Remote MCP & REST API

Official developer examples, client configurations, and integration guides for [Beamedto](https://beamedto.com), a source-backed financial research platform with a hosted **financial data MCP** server (`https://beamedto.com/mcp`) and versioned **financial news API** and **SEC filings API** (`https://beamedto.com/api/v1/*`).

Every record answers one question: **what changed, when did it become public, and where can I verify it?**

- **Website:** [beamedto.com](https://beamedto.com)
- **Developer Hub & Live Playground:** [beamedto.com/developers](https://beamedto.com/developers)
- **Remote MCP Endpoint:** `https://beamedto.com/mcp` ([MCP Guide](https://beamedto.com/developers/financial-mcp))
- **REST API Base URL:** `https://beamedto.com/api/v1` ([REST Reference](https://beamedto.com/developers/financial-events-api) | [OpenAPI 3.1.0](https://beamedto.com/api/v1/openapi.json))
- **Access:** Free public beta, read-only, no API key required (30 requests/minute per client)

---

## What Beamedto provides

Beamedto connects corporate filings, financial statements, official releases, economic data, and source-linked news into one verifiable research model shared across web, REST, and MCP:

- **Company fundamentals (SEC XBRL & UK Companies House):** Quarterly, semiannual, and annual reported revenue, gross profit, operating income, net income, diluted EPS, cash, and long-term debt across covered US S&P 500 and UK FTSE 100 issuers, keeping currencies and reporting periods explicit.
- **SEC disclosures and corporate events:** Material Form 8-K, 10-Q, and 10-K disclosures alongside UK filings, separated cleanly from routine administrative updates.
- **Financial news and official releases:** Developments from central banks, regulators, government departments, company newsrooms, and multi-outlet reports, labelled by source level (`official_record`, `company_statement`, `media_report`).
- **Economic releases:** Dated U.S. Bureau of Labor Statistics (BLS) CPI-U series (`ser_us_cpi_yoy_m`, `ser_us_cpi_mom_m`) and macroeconomic developments, preserving missing periods as explicit `null` values with `missingReason`.
- **Connected event timelines:** Persistent multi-event investigations and evolving timelines (such as `us-chip-export-restrictions`) with what started the story, what changed last, documented company exposure, unresolved items, and stated dates ahead.
- **Historical cut-offs (`as_of`):** Reconstruct what was publicly disclosed at any UTC date or timestamp without look-ahead bias, preserving `eventTime`, `publicDisclosureTime`, and `ingestionTime` separately.

## Who this is for

- **Investors and analysts** using **Claude financial research** workflows or Cursor to inspect filings, timelines, and company financials with direct primary source links.
- **Researchers and quants** running historical point-in-time queries (`as_of`) across corporate disclosures, SEC XBRL time series, and BLS CPI-U releases.
- **Developers** building AI-powered **stock market research tools**, monitoring pipelines, or research briefings via MCP or REST.

---

## Start in under five minutes

Choose either route below. Both read from the same hosted production query engine and agree on IDs, values, units, dates, and primary source citations.

### Route 1: Connect an AI assistant via Remote MCP

No local server or API key is required. Point any Streamable HTTP MCP client at `https://beamedto.com/mcp`.

**Claude Code:**

```bash
claude mcp add --transport http beamedto https://beamedto.com/mcp
```

**Cursor** (`~/.cursor/mcp.json` or `.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "beamedto": {
      "url": "https://beamedto.com/mcp"
    }
  }
}
```

**Claude Desktop / claude.ai:** Open **Settings > Connectors > Add Custom Connector**, enter `https://beamedto.com/mcp`, and save.

**Minimal Python MCP client (zero third-party dependencies):**

```bash
python3 examples/mcp/python/client.py
```

See [examples/mcp/README.md](./examples/mcp/README.md) for VS Code config, troubleshooting, and [ready-to-paste research prompts](./examples/mcp/prompts.md).

### Route 2: Integrate directly via the REST API

Use cURL, Python, or TypeScript/JavaScript without MCP.

**cURL:**

```bash
# Company dossier, filings, related news, and SEC XBRL series
curl -s "https://beamedto.com/api/v1/companies/NVDA"

# Point-in-time historical cut-off (public disclosures on or before 16 Apr 2025)
curl -s "https://beamedto.com/api/v1/stories/us-chip-export-restrictions?as_of=2025-04-16"
```

**Python (zero external dependencies):**

```bash
python3 examples/api/python/examples.py
python3 examples/api/python/company_briefing.py NVDA
```

**TypeScript / Node.js (native on Node 22.6+, or via `npm install` on Node 18+):**

```bash
node examples/api/javascript/src/examples.ts
node examples/api/javascript/src/briefing.ts NVDA
```

See [examples/api/README.md](./examples/api/README.md) for full endpoint documentation, pagination, and error handling.

---

## Available tools and endpoints

### Remote MCP tools (`POST https://beamedto.com/mcp`)

| Tool | Description |
| --- | --- |
| `search_entities` | Search covered US and UK companies, economic series, and developments naming an organisation. |
| `get_company` | Company dossier, What-changed summary, issuer-isolated filings, related news with connection tier, facts, and SEC XBRL series metadata. |
| `list_events` | Unified feed of filings and news with filters for `entity_id`, `include_related`, `kind`, `section`, `topic`, `geography`, `level`, `material_only`, `dedupe`, `as_of`, and `cursor`. |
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

| Endpoint | Returns |
| --- | --- |
| `GET /api/v1/search?q=NVDA` | Matching companies, economic series, and developments |
| `GET /api/v1/companies/{id}` | Company profile, What-changed summary, filings, related news, facts, series, stories |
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
| `GET /api/v1/openapi.json` | Machine-readable OpenAPI 3.1.0 schema |

---

## Example response

A real response excerpt from `GET https://beamedto.com/api/v1/events/evt_nvda_20250415_h20_8k` (same fields returned by MCP `get_event`):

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
      "lastSuccessfulCheck": "2026-12-26T22:00:00.000Z",
      "stale": false
    }
  }
}
```

---

## Coverage, freshness, quotas, and current limitations

Beamedto is designed for research preparation and monitoring. Read these boundaries before building on the service:

- **Current coverage:** As of December 2026, the dataset covers 66 listed issuers (51 US S&P 500 companies and 15 UK FTSE 100 companies), US CPI-U inflation series, 31 active connected timelines, and ongoing official releases and source-linked news. Check live totals via `GET /api/v1/briefing` (`data.stats`).
- **No live quotes or real-time market prices:** Beamedto is not a real-time price feed or brokerage platform. Currently `/api/v1/market-prices` and `get_market_prices` report `licensedFeedEnabled: false` (`availableCount: 0`). Beamedto never substitutes revenue or invents share prices when a licensed price feed is unavailable.
- **Not financial advice or trade execution:** Nothing returned by Beamedto is an investment recommendation, trade signal, or financial advice.
- **Data freshness and delays:** Every response carries `meta.freshness` (`lastSuccessfulCheck`, `lastSubstantiveChange`, `stale`, `delayNotice`). Each event keeps `eventTime`, `publicDisclosureTime`, and `ingestionTime` separate. Automated news briefings are drafted by a language model from listed sources and verified in code against source figures, dates, and quotations before publication (see [beamedto.com/methodology](https://beamedto.com/methodology)).
- **Authentication and quotas:** Free public beta with no API key required. Shared rate limit of **30 requests per minute per client** across `/mcp` and `/api/v1/*`, exposed via `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`, and `Retry-After` on HTTP 429.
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
│   └── beamedto-wordmark.svg
├── docs/
│   ├── github-metadata.md        # Repository description, topics, and publication checklist
│   └── mcp-registry.md           # Guide to registering https://beamedto.com/mcp
└── examples/
    ├── mcp/                      # Standalone MCP setup, client configs, prompts, Python client
    └── api/                      # Standalone REST API examples (cURL, Python, TypeScript/JS)
```

---

## Licensing and data terms

- **Example code in this repository:** Licensed under the [MIT License](./LICENSE).
- **Hosted API, MCP server, and returned financial data:** Governed separately by [Beamedto's Terms and Conditions](https://beamedto.com/terms) and underlying primary source licences. See [DATA_TERMS.md](./DATA_TERMS.md) for details.

Questions, corrections, or feedback: `hello@beamedto.com` | [beamedto.com/developers](https://beamedto.com/developers)
