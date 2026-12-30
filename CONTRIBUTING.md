# Contributing

Contributions that improve the integration examples, client configurations, and documentation in this repository are welcome.

## What belongs in this repository

- Fixes or improvements to the MCP client configs and Python MCP client in `examples/mcp/`
- Fixes or improvements to the Python, TypeScript/JavaScript, and cURL REST examples in `examples/api/`
- Documentation clarifications, troubleshooting notes, and additional verified MCP client setup guides

## Guidelines

1. **Match the live service.** Verify every tool name, endpoint path, query parameter, and response field against `https://beamedto.com/mcp` or `https://beamedto.com/api/v1/openapi.json` before submitting a pull request.
2. **Avoid hardcoded coverage counts.** Do not add exact company or story totals that will go stale; link to [beamedto.com/stocks](https://beamedto.com/stocks), [beamedto.com/research](https://beamedto.com/research), or `GET /api/v1/briefing` (`data.stats`) instead.
3. **Keep examples read-only and bounded.** Do not add bulk-scraping scripts or loops that disregard published daily, monthly, or per-minute rate limits.
4. **Do not commit secrets or credentials.** Use `.env.example` for optional configuration variables such as `BEAMEDTO_API_KEY`.
5. **Test before submitting.** Run the scripts in `examples/mcp/python/` and `examples/api/` against the live endpoint and confirm they exit cleanly. Running all REST and MCP scripts together exceeds the anonymous daily demo allowance, so set `BEAMEDTO_API_KEY` from [beamedto.com/account](https://beamedto.com/account) when testing the full suite.

## Reporting data issues or broken citations

If you spot a factual error, broken primary source link, or timestamp issue in data returned by Beamedto, email `hello@beamedto.com` or open an issue with the `eventId`, `slug`, or `seriesId` and the primary source reference.
