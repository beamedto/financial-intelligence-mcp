#!/usr/bin/env python3
"""Runnable company research briefing built on Beamedto's REST API.

Retrieves a company's SEC XBRL financial context, confirmed upcoming results
date (when announced), recent own disclosures, related news developments,
connected stories, and primary source links.

Usage:
    python3 examples/api/python/company_briefing.py NVDA
    python3 examples/api/python/company_briefing.py NVDA --as-of 2025-05-29
    python3 examples/api/python/company_briefing.py AMD --json
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from beamedto_client import BeamedtoApiError, BeamedtoRestClient


def format_financial_value(value: Any, unit: str | None, currency: str | None) -> str:
    if value is None:
        return "Not available"
    if unit and unit.endswith("_millions"):
        symbol = {"USD": "$", "GBP": "£", "EUR": "€"}.get(currency or "", "")
        if abs(float(value)) >= 1000:
            return f"{symbol}{float(value) / 1000:.2f}bn ({value}m {currency or ''})".strip()
        return f"{symbol}{value}m"
    if unit == "USD_per_share":
        return f"${value}/share"
    return f"{value} {unit or ''}".strip()


def extract_sources(event: dict[str, Any]) -> list[dict[str, str]]:
    links: list[dict[str, str]] = []
    for src in event.get("sources") or []:
        url = src.get("permanentUrl") or src.get("url")
        if url:
            links.append({"label": src.get("publisher") or src.get("title") or "Primary source", "url": url})
    for cov in event.get("coverage") or []:
        url = cov.get("url")
        if url and len(links) < 3:
            links.append({"label": cov.get("publisher") or "Report", "url": url})
    if not links and event.get("url"):
        links.append({"label": "Beamedto record", "url": event["url"]})
    return links[:3]


def build_briefing(client: BeamedtoRestClient, identifier: str, *, as_of: str | None, limit: int) -> dict[str, Any]:
    dossier_resp = client.get_company(identifier, as_of=as_of)
    dossier = dossier_resp["data"]
    meta = dossier_resp.get("meta", {})
    company = dossier["company"]

    # Fetch newest combined feed (company filings + related news) for this issuer
    feed_resp = client.list_events(
        entity_id=company["slug"],
        include_related=True,
        order="desc",
        limit=limit,
        as_of=as_of,
    )
    developments = feed_resp["data"].get("items", [])

    financials = []
    for series in dossier.get("series", []):
        latest = series.get("latestObservation")
        financials.append(
            {
                "seriesId": series.get("id"),
                "metric": series.get("metric"),
                "frequency": series.get("frequency"),
                "currency": series.get("currency"),
                "unit": series.get("unit"),
                "periodDate": latest.get("periodDate") if latest else None,
                "value": latest.get("value") if latest else None,
                "publicDisclosureTime": latest.get("publicDisclosureTime") if latest else None,
                "restricted": series.get("restricted", False),
            }
        )

    formatted_developments = []
    for event in developments:
        formatted_developments.append(
            {
                "eventId": event.get("eventId"),
                "headline": event.get("headline"),
                "summary": (event.get("intelligence") or {}).get("summary") or event.get("summary"),
                "publicDisclosureTime": event.get("publicDisclosureTime"),
                "level": (event.get("level") or {}).get("label"),
                "significance": event.get("significance"),
                "beamedtoUrl": event.get("url"),
                "sources": extract_sources(event),
            }
        )

    return {
        "company": {
            "displayName": company.get("displayName"),
            "ticker": (company.get("tickers") or [{}])[0].get("symbol"),
            "exchange": (company.get("tickers") or [{}])[0].get("exchange"),
            "country": company.get("country"),
            "segment": company.get("segment"),
            "secCik": company.get("secCik"),
            "companiesHouseNumber": company.get("companiesHouseNumber"),
            "url": f"{client.base_url}/stocks/{company.get('slug')}",
        },
        "nextResults": dossier.get("nextResults"),
        "asOf": meta.get("asOf"),
        "freshness": meta.get("freshness"),
        "financialContext": financials,
        "recentDevelopments": formatted_developments,
        "connectedStories": [
            {
                "slug": st.get("slug"),
                "title": st.get("title"),
                "storyType": st.get("storyType"),
                "url": f"{client.base_url}/stories/{st.get('slug')}",
            }
            for st in dossier.get("stories", [])
        ],
    }


def render_text(briefing: dict[str, Any]) -> str:
    company = briefing["company"]
    lines = [
        f"BEAMEDTO RESEARCH BRIEFING: {company['displayName']} ({company.get('ticker') or 'N/A'})",
        f"Sector: {company.get('segment') or 'N/A'} | Country: {company.get('country')} | URL: {company['url']}",
    ]
    next_results = briefing.get("nextResults") or {}
    if next_results.get("status") == "scheduled" and next_results.get("date"):
        label = "Confirmed results call" if next_results.get("gives") == "call" else "Confirmed next results"
        source_url = (next_results.get("source") or {}).get("url")
        suffix = f" ({source_url})" if source_url else ""
        lines.append(
            f"{label} ({next_results.get('period') or 'upcoming'}): {next_results['date']}{suffix}"
        )
    if briefing.get("asOf"):
        lines.append(f"Historical cut-off (as_of): {briefing['asOf']}")
    checked = (briefing.get("freshness") or {}).get("lastSuccessfulCheck")
    if checked:
        lines.append(f"Dataset last checked: {checked}")

    lines.append("\nFinancial context (latest reported filings):")
    for row in briefing["financialContext"]:
        formatted = format_financial_value(row["value"], row["unit"], row["currency"])
        period = row["periodDate"] or "unknown period"
        lines.append(f"  - {row['metric']} ({row['frequency']}): {formatted} [period {period}]")

    lines.append(f"\nRecent developments ({len(briefing['recentDevelopments'])} shown, filings + related news):")
    for idx, dev in enumerate(briefing["recentDevelopments"], start=1):
        date_str = (dev.get("publicDisclosureTime") or "")[:10]
        level = dev.get("level") or "Record"
        lines.append(f"  {idx}. [{date_str}] ({level}) {dev['headline']}")
        if dev.get("summary"):
            lines.append(f"     {dev['summary']}")
        for src in dev.get("sources", []):
            lines.append(f"     Source ({src['label']}): {src['url']}")

    if briefing["connectedStories"]:
        lines.append("\nConnected stories and timelines:")
        for st in briefing["connectedStories"][:5]:
            lines.append(f"  - {st['title']} ({st['url']})")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate a source-backed company research briefing from Beamedto's REST API."
    )
    parser.add_argument("identifier", nargs="?", default="NVDA", help="Ticker, slug, or CIK (default: NVDA)")
    parser.add_argument("--as-of", default=None, help="Optional UTC historical cut-off (YYYY-MM-DD or ISO-8601)")
    parser.add_argument("--limit", type=int, default=6, help="Max recent developments to show (default: 6)")
    parser.add_argument("--json", action="store_true", help="Print structured JSON instead of text")
    args = parser.parse_args()

    client = BeamedtoRestClient()
    briefing = build_briefing(client, args.identifier, as_of=args.as_of, limit=args.limit)

    if args.json:
        print(json.dumps(briefing, indent=2))
    else:
        print(render_text(briefing))

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BeamedtoApiError as exc:
        print(f"API error: {exc}", file=sys.stderr)
        raise SystemExit(1)
