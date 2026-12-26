#!/usr/bin/env bash
# Equivalent cURL requests for Beamedto's read-only REST API (/api/v1/*).
# Free public beta: no API key required (30 requests/minute per client).

set -euo pipefail

BASE_URL="${BEAMEDTO_BASE_URL:-https://beamedto.com}"
BASE_URL="${BASE_URL%/}"

fetch_preview() {
  local title="$1"
  local url="$2"
  echo "=== ${title} ==="
  local body
  body="$(curl -fsS -H "Accept: application/json" "${url}")"
  printf '%s\n\n' "${body:0:400}"
}

fetch_preview "1. Search companies, economic series, and developments" \
  "${BASE_URL}/api/v1/search?q=NVDA&limit=3"

fetch_preview "2. Company dossier and financial series metadata" \
  "${BASE_URL}/api/v1/companies/NVDA"

fetch_preview "3. SEC XBRL quarterly revenue observations" \
  "${BASE_URL}/api/v1/series/ser_nvda_revenue_q/observations"

fetch_preview "4. Latest news developments (newest first, bounded page)" \
  "${BASE_URL}/api/v1/events?kind=news&order=desc&limit=3"

fetch_preview "5. Single event detail with facts and primary sources" \
  "${BASE_URL}/api/v1/events/evt_nvda_20250415_h20_8k"

fetch_preview "6. Connected stories list" \
  "${BASE_URL}/api/v1/stories"

fetch_preview "7. Connected story timeline with historical UTC cut-off (as_of)" \
  "${BASE_URL}/api/v1/stories/us-chip-export-restrictions?as_of=2025-04-16"

fetch_preview "8. Prioritised daily material briefing" \
  "${BASE_URL}/api/v1/briefing?limit=3"

fetch_preview "9. Incremental updates for specific companies" \
  "${BASE_URL}/api/v1/updates?companies=NVDA,META&limit=3"
