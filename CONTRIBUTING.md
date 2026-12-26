# Contributing

Contributions that improve the integration examples, client configurations, and documentation in this repository are welcome.

## What belongs in this repository

- Fixes or improvements to the MCP client configs and Python MCP client in `examples/mcp/`
- Fixes or improvements to the Python, TypeScript/JavaScript, and cURL REST examples in `examples/api/`
- Documentation clarifications, troubleshooting notes, and additional verified MCP client setup guides

## Guidelines

1. **Match the live service.** Verify every tool name, endpoint path, query parameter, and response field against `https://beamedto.com/mcp` or `https://beamedto.com/api/v1/openapi.json` before submitting a pull request.
2. **Keep examples read-only and bounded.** Do not add bulk-scraping scripts or loops that disregard the 30 requests per minute rate limit.
3. **Do not commit secrets or credentials.** Use `.env.example` for optional configuration variables.
4. **Test before submitting.** Run the scripts in `examples/mcp/python/` and `examples/api/` against the live endpoint and confirm they exit cleanly.

## Reporting data issues or broken citations

If you spot a factual error, broken primary source link, or timestamp issue in data returned by Beamedto, email `hello@beamedto.com` or open an issue with the `eventId`, `slug`, or `seriesId` and the primary source reference.
