# Code Licence vs. Data Access Terms

This repository separates the licence for the example code from the terms governing access to Beamedto's hosted service and data.

## Example code and documentation (MIT License)

All example scripts, client libraries, configuration templates, and documentation files in this repository are licensed under the [MIT License](./LICENSE). You may copy, modify, and integrate the example code into your own applications.

## Hosted API, remote MCP server, and data

The hosted REST API (`https://beamedto.com/api/v1/*`) and remote MCP server (`https://beamedto.com/mcp`) are operated by Beamedto and are governed by:

- [Beamedto Terms and Conditions](https://beamedto.com/terms)
- [Beamedto Privacy Notice](https://beamedto.com/privacy)
- [Beamedto Methodology and Sourcing](https://beamedto.com/methodology)

Key points when using data returned by Beamedto:

1. **Research information only.** Beamedto provides financial research for preparation and monitoring. Nothing returned by the API or MCP server is investment, financial, legal, or tax advice, nor a recommendation to buy, sell, or hold any security.
2. **Primary source verification.** Figures, filings, and timelines are compiled from public primary sources (including U.S. SEC EDGAR filings, UK Companies House records, U.S. Bureau of Labor Statistics releases, and official government, central bank, and regulator notices) alongside source-linked news reports. Verify critical numbers against the cited primary source before relying on them.
3. **Permitted use and redistribution.** Do not scrape, bulk-harvest, circumvent rate limits (currently 30 requests per minute per client), or redistribute third-party market data unless permitted by the relevant data provider licence and Beamedto's published terms.
4. **Source-level permission flags.** Every time series and source object carries explicit permission metadata (such as `permissions.rest`, `permissions.mcp`, and `restricted`). Unlicensed feeds return `restricted: true` or `availableCount: 0` rather than substituting figures.
5. **Public beta status.** Access is currently free with no API key required and no uptime SLA. Coverage, rate limits, and authentication requirements may change over time.

For licensing questions, corrections, or legal notices, contact `hello@beamedto.com`.
