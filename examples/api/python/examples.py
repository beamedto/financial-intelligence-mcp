#!/usr/bin/env python3
"""End-to-end REST API walkthrough for Beamedto (/api/v1/*).

Demonstrates:
  1. Company search (/api/v1/search)
  2. Company dossier and financial series (/api/v1/companies/{id} + /api/v1/series/{id}/observations)
  3. Latest events with cursor pagination (/api/v1/events)
  4. Single event detail with facts and primary sources (/api/v1/events/{id})
  5. Connected stories and timelines (/api/v1/stories + /api/v1/stories/{slug})
"""

from __future__ import annotations

import sys
from beamedto_client import BeamedtoApiError, BeamedtoRestClient


def main() -> int:
    client = BeamedtoRestClient()

    # 1. Search entities and developments
    search_resp = client.search("NVDA", limit=3)
    results = search_resp["data"]["results"]
    print(f"1) Search 'NVDA' -> {len(results)} entity match(es)")
    for entity in results:
        print(f"   - {entity.get('ticker') or entity.get('slug')}: {entity.get('displayName')} ({entity.get('segment')})")

    # 2. Company dossier and SEC XBRL financial series
    company_resp = client.get_company("NVDA")
    company_data = company_resp["data"]
    company = company_data["company"]
    print(f"\n2) Company financial data: {company['displayName']} (CIK {company.get('secCik')})")
    next_results = company_data.get("nextResults") or {}
    if next_results.get("status") == "scheduled" and next_results.get("date"):
        label = "Confirmed results call" if next_results.get("gives") == "call" else "Confirmed next results"
        print(f"   {label} ({next_results.get('period') or 'upcoming'}): {next_results['date']}")
    for series in company_data.get("series", [])[:4]:
        latest = series.get("latestObservation") or {}
        print(
            f"   - {series['metric']} ({series['id']}): {latest.get('value')} {series.get('unit')} "
            f"[period {latest.get('periodDate')}]"
        )

    # Fetch full quarterly revenue observations for the latest 3 quarters
    rev_obs = client.get_series_observations("ser_nvda_revenue_q")["data"]["observations"]
    print("   Latest 3 revenue quarters (USD millions):")
    for obs in rev_obs[-3:]:
        print(f"     {obs['periodDate']}: {obs['value']} (disclosed {obs['publicDisclosureTime'][:10]})")

    # 3. Latest news events across 2 paginated pages
    print("\n3) Latest news events (2 pages x 3 items via cursor pagination):")
    events = list(client.iter_events(max_pages=2, limit=3, kind="news", order="desc"))
    for idx, event in enumerate(events, start=1):
        level = (event.get("level") or {}).get("label", "Unknown")
        print(f"   {idx}. [{event.get('publicDisclosureTime', '')[:10]}] ({level}) {event.get('headline')}")

    # 4. Single event detail with facts and primary SEC EDGAR source
    event_resp = client.get_event("evt_nvda_20250415_h20_8k")
    ev = event_resp["data"]["event"]
    print(f"\n4) Event detail: {ev['headline']}")
    print(f"   Event time: {ev.get('eventTime')} | Public disclosure: {ev.get('publicDisclosureTime')}")
    for fact in ev.get("facts", [])[:2]:
        print(f"   Fact: {fact['label']} = {fact['value']} {fact.get('unit') or ''}".rstrip())
    for source in ev.get("sources", [])[:2]:
        print(f"   Source: {source.get('title')} -> {source.get('permanentUrl')}")

    # 5. Connected stories and historical cut-off timeline
    stories_resp = client.list_stories()
    stories = stories_resp["data"]["items"]
    print(f"\n5) Connected stories ({stories_resp['data']['count']} active timelines):")
    for st in stories[:3]:
        print(f"   - {st['slug']} ({st.get('storyType')}): {st['title']}")

    story_resp = client.get_story("us-chip-export-restrictions", as_of="2025-04-16")
    story_data = story_resp["data"]
    print(
        f"   Story 'us-chip-export-restrictions' as_of=2025-04-16: "
        f"{len(story_data.get('events', []))} event(s), status={(story_data.get('position') or {}).get('statusLabel')}"
    )

    if client.last_quota:
        rem = client.last_quota.get("X-Quota-Remaining")
        lim = client.last_quota.get("X-Quota-Limit")
        reset = client.last_quota.get("X-Quota-Reset")
        print(f"\nAccount quota remaining: {rem}/{lim} calls (resets {reset}).")
    elif client.last_rate_limit:
        rem = client.last_rate_limit.get("X-RateLimit-Remaining")
        lim = client.last_rate_limit.get("X-RateLimit-Limit")
        print(f"\nDemo burst limit remaining: {rem}/{lim} requests in current 60s window.")

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BeamedtoApiError as exc:
        print(f"API error: {exc}", file=sys.stderr)
        raise SystemExit(1)
