# Example Prompts for Beamedto MCP

Once Beamedto (`https://beamedto.com/mcp/account` via OAuth, or public demo `https://beamedto.com/mcp`) is connected to Claude Desktop, Claude Code, Cursor, or another MCP client, try these prompts. Each prompt maps directly to live read-only tools and returns primary source links.

## 1. Company research, upcoming earnings date, and financial context

> Use Beamedto to pull NVIDIA's company profile, confirmed next results date (`nextResults`), latest quarterly SEC XBRL revenue and cash figures, recent filings, and any related news developments. Cite the SEC EDGAR accession numbers or primary source URLs for every number.

*Tools typically called:* `get_company(identifier="NVDA")`, `get_series(series_id="ser_nvda_revenue_q")`

## 2. Recent corporate and regulatory developments

> Use Beamedto to fetch today's prioritised daily briefing and the 10 newest news developments. Separate confirmed official records from media reports that are still unconfirmed, and include the primary source links.

*Tools typically called:* `get_daily_briefing(limit=10)`, `list_events(kind="news", order="desc", limit=10)`

## 3. Economic releases and inflation data

> Use Beamedto to retrieve the latest US CPI-U 12-month observations (`ser_us_cpi_yoy_m`) and recent economics developments. Report any missing periods explicitly as missing rather than zero, and include the BLS release links.

*Tools typically called:* `get_series(series_id="ser_us_cpi_yoy_m")`, `list_events(kind="news", section="economics", order="desc", limit=10)`

## 4. Connected event timelines

> Use Beamedto to list active stories and inspect the `us-chip-export-restrictions` timeline. Summarise what started the story, what changed last, which companies have documented exposure, what remains unresolved, and the source links for each step.

*Tools typically called:* `list_stories()`, `get_story(slug="us-chip-export-restrictions")`

## 5. Point-in-time historical analysis (zero look-ahead bias)

> Use Beamedto to compare what was publicly disclosed for NVIDIA on `as_of="2025-04-16"` versus `as_of="2025-05-29"`. Show which filings and financial figures became public between those two dates, using `time_axis="public_disclosure"`.

*Tools typically called:* `list_events(entity_id="NVDA", as_of="2025-04-16")`, `list_events(entity_id="NVDA", as_of="2025-05-29")`

## 6. Sector peer comparison

> Use Beamedto to compare quarterly revenue (`revenue_q`) across NVDA, AMD, and AVGO, and check the Semiconductors sector snapshot and medians. Keep currencies and reporting frequencies explicit.

*Tools typically called:* `compare_companies(identifiers=["NVDA", "AMD", "AVGO"], metric="revenue_q")`, `get_market_snapshot(country="US", segment="Semiconductors")`
