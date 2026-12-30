# Code Licence vs. Data Access Terms

This repository separates the licence for the example code from the terms governing access to Beamedto's hosted service and data.

## Example code and documentation (MIT License)

All example scripts, client libraries, configuration templates, and documentation files in this repository are licensed under the [MIT License](./LICENSE). You may copy, modify, and integrate the example code into your own applications.

## Hosted API, remote MCP server, and data

The hosted REST API (`https://beamedto.com/api/v1/*`) and remote MCP endpoints (`https://beamedto.com/mcp/account` and `https://beamedto.com/mcp`) are operated by Beamedto and are governed by:

- [Beamedto Terms and Conditions & API/MCP Licence](https://beamedto.com/terms#api-licence)
- [Beamedto Privacy Notice](https://beamedto.com/privacy)
- [Beamedto Methodology and Sourcing](https://beamedto.com/methodology)
- [Current Plans and Rate Limits](https://beamedto.com/developers#plans)

Key points when using data returned by Beamedto:

1. **Research information only.** Beamedto provides financial research for preparation and monitoring. Nothing returned by the API or MCP server is investment, financial, legal, or tax advice, nor a recommendation to buy, sell, or hold any security.
2. **Primary source verification.** Figures, filings, and timelines are compiled from public primary sources (including U.S. SEC EDGAR filings, UK Companies House records, U.S. Bureau of Labor Statistics releases, and official government, central bank, and regulator notices) alongside source-linked news reports. Verify critical numbers against the cited primary source before relying on them.
3. **Licensed by tier, not open-source.** Access to the hosted API and MCP server is licensed per tier as set out in [beamedto.com/terms#api-licence](https://beamedto.com/terms#api-licence):
   - **Anonymous demo and Free account:** Personal research, evaluation, prototypes, and personal AI assistant queries, with attribution to Beamedto and the cited primary source. No commercial redistribution or bulk republication.
   - **Developer (early access):** Personal and internal business research, monitoring tools, scripts, and internal AI workflows, with attribution. No external redistribution or reselling.
   - **Business (early access):** Higher volume, custom burst limits, and a written commercial redistribution licence for products displaying or redistributing Beamedto briefings and structured records to end users.
4. **Fair use and rate limits.** Do not scrape, bulk-harvest, or circumvent daily, monthly, or per-minute rate limits. See [beamedto.com/developers#plans](https://beamedto.com/developers#plans) for current allowances.
5. **Source-level permission flags.** Every time series and source object carries explicit permission metadata (such as `permissions.rest`, `permissions.mcp`, and `restricted`). Unlicensed feeds return `restricted: true` or `availableCount: 0` rather than substituting figures. Underlying public filings and news reports remain subject to their primary source terms.
6. **Public beta status.** The service is provided on an "as is" basis with no uptime SLA during the public beta. Coverage, rate limits, and plan terms may change over time.

For licensing questions, corrections, or legal notices, contact `hello@beamedto.com`.
