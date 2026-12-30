# GitHub Repository Metadata and Publishing Checklist

Use the metadata below when creating or configuring `https://github.com/beamedto/financial-intelligence-mcp`.

## Repository settings

- **Owner:** `beamedto`
- **Repository name:** `financial-intelligence-mcp`
- **Visibility:** Public
- **Website / Homepage URL:** `https://beamedto.com/developers`
- **Description (156 characters):**

  > Source-backed financial intelligence MCP server and REST API: SEC filings, company financials, financial news, CPI-U releases, and connected event timelines.

## GitHub topics (16 topics)

```text
mcp
mcp-server
model-context-protocol
financial-data
financial-news
sec-filings
sec-edgar
edgar-xbrl
company-financials
financial-research
stock-market-research
claude
cursor
rest-api
python
typescript
```

## Social preview

Upload a clean 1280x640 social preview image matching `assets/beamedto-banner.png` on the `#242220` ink ground with `#F6F2EC` text and the `#EE8568` vermilion point (no gradients or drop shadows).

## Publication checklist

Once authenticated with GitHub CLI (`gh auth login`), run from the repository root:

```bash
# 1. Create the public repository in the beamedto organisation and push main
gh repo create beamedto/financial-intelligence-mcp \
  --public \
  --description "Source-backed financial intelligence MCP server and REST API: SEC filings, company financials, financial news, CPI-U releases, and connected event timelines." \
  --homepage "https://beamedto.com/developers" \
  --source . \
  --remote origin \
  --push

# 2. Apply discovery topics
gh repo edit beamedto/financial-intelligence-mcp \
  --add-topic mcp \
  --add-topic mcp-server \
  --add-topic model-context-protocol \
  --add-topic financial-data \
  --add-topic financial-news \
  --add-topic sec-filings \
  --add-topic sec-edgar \
  --add-topic edgar-xbrl \
  --add-topic company-financials \
  --add-topic financial-research \
  --add-topic stock-market-research \
  --add-topic claude \
  --add-topic cursor \
  --add-topic rest-api \
  --add-topic python \
  --add-topic typescript
```

## Security check before pushing

- Confirm `git status` shows no `.env` files, keys, or private backend files.
- Confirm only public endpoints (`https://beamedto.com/mcp`, `https://beamedto.com/mcp/account`, `https://beamedto.com/api/v1/*`) are referenced — never `/api/internal/*`, database URLs, S3 buckets, or Clerk/Stripe webhook routes.
