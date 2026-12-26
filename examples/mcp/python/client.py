#!/usr/bin/env python3
"""Minimal Python client for Beamedto's hosted Streamable HTTP MCP server.

Uses only the Python 3.10+ standard library so you can run it immediately:
    python3 examples/mcp/python/client.py
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


PROTOCOL_VERSION = "2025-03-26"
DEFAULT_MCP_URL = "https://beamedto.com/mcp"
DEFAULT_TIMEOUT = 20.0


def load_dotenv_if_present() -> None:
    """Load simple KEY=VALUE pairs from a local .env file without overriding os.environ."""
    for candidate in (Path(__file__).with_name(".env"), Path.cwd() / ".env"):
        if not candidate.is_file():
            continue
        for raw_line in candidate.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("'\""))
        break


class McpError(RuntimeError):
    """Raised when the remote MCP server returns an HTTP, JSON-RPC, or tool error."""


class BeamedtoMcpClient:
    """Stateless Streamable HTTP JSON-RPC 2.0 client for https://beamedto.com/mcp."""

    def __init__(
        self,
        url: str = DEFAULT_MCP_URL,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = 2,
    ) -> None:
        self.url = url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self._next_id = 1
        self.last_rate_limit: dict[str, str] = {}

    def _post(self, payload: dict[str, Any]) -> dict[str, Any] | None:
        body = json.dumps(payload).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Mcp-Protocol-Version": PROTOCOL_VERSION,
            "User-Agent": "beamedto-financial-intelligence-mcp-python/0.1.0",
        }

        for attempt in range(self.max_retries + 1):
            req = urllib.request.Request(self.url, data=body, headers=headers, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as response:
                    self._capture_rate_limit(response.headers)
                    if response.status == 202:
                        return None
                    raw = response.read().decode("utf-8")
                    return json.loads(raw) if raw else None
            except urllib.error.HTTPError as exc:
                self._capture_rate_limit(exc.headers)
                if exc.code == 429 and attempt < self.max_retries:
                    retry_after = float(exc.headers.get("Retry-After", "5"))
                    time.sleep(min(retry_after, 30.0))
                    continue
                detail = exc.read().decode("utf-8", errors="replace")
                raise McpError(f"HTTP {exc.code} from {self.url}: {detail}") from exc
            except urllib.error.URLError as exc:
                raise McpError(f"Network error contacting {self.url}: {exc.reason}") from exc

        raise McpError("Exceeded maximum retries after HTTP 429 rate limiting.")

    def _capture_rate_limit(self, headers: Any) -> None:
        if not headers:
            return
        self.last_rate_limit = {
            key: headers.get(key)
            for key in ("X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset")
            if headers.get(key) is not None
        }

    def request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        req_id = self._next_id
        self._next_id += 1
        payload: dict[str, Any] = {"jsonrpc": "2.0", "id": req_id, "method": method}
        if params is not None:
            payload["params"] = params

        response = self._post(payload)
        if not isinstance(response, dict):
            raise McpError(f"Unexpected empty response for method '{method}'.")
        if "error" in response:
            err = response["error"]
            raise McpError(f"JSON-RPC error {err.get('code')}: {err.get('message')}")
        return response["result"]

    def notify(self, method: str, params: dict[str, Any] | None = None) -> None:
        payload: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            payload["params"] = params
        self._post(payload)

    def initialize(self) -> dict[str, Any]:
        result = self.request(
            "initialize",
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": "beamedto-python-example", "version": "0.1.0"},
            },
        )
        self.notify("notifications/initialized")
        return result

    def list_tools(self) -> list[dict[str, Any]]:
        result = self.request("tools/list")
        return result.get("tools", [])

    def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        result = self.request(
            "tools/call",
            {"name": name, "arguments": arguments or {}},
        )
        if result.get("isError"):
            text = (result.get("content") or [{}])[0].get("text", "Tool call failed.")
            raise McpError(f"Tool '{name}' returned error: {text}")
        if isinstance(result.get("structuredContent"), dict):
            return result["structuredContent"]
        content = result.get("content") or []
        if content and isinstance(content[0].get("text"), str):
            return json.loads(content[0]["text"])
        return result


def main() -> int:
    load_dotenv_if_present()

    parser = argparse.ArgumentParser(
        description="Connect to Beamedto's hosted MCP server and run bounded read-only queries."
    )
    parser.add_argument("--company", default="NVDA", help="Ticker or slug to inspect (default: NVDA)")
    parser.add_argument(
        "--story",
        default="us-chip-export-restrictions",
        help="Story slug to inspect (default: us-chip-export-restrictions)",
    )
    parser.add_argument(
        "--as-of",
        default="2025-04-16",
        help="Historical UTC cut-off date for get_story (default: 2025-04-16)",
    )
    args = parser.parse_args()

    mcp_url = os.environ.get("BEAMEDTO_MCP_URL", DEFAULT_MCP_URL)
    timeout = float(os.environ.get("BEAMEDTO_TIMEOUT_SECONDS", str(DEFAULT_TIMEOUT)))
    client = BeamedtoMcpClient(url=mcp_url, timeout=timeout)

    # 1. MCP handshake
    init = client.initialize()
    server_info = init.get("serverInfo", {})
    print(f"Connected to {server_info.get('name')} v{server_info.get('version')} ({init.get('protocolVersion')})")

    # 2. Discover tools
    tools = client.list_tools()
    print(f"Available tools ({len(tools)}): {', '.join(t['name'] for t in tools)}")

    # 3. Search entities
    search = client.call_tool("search_entities", {"q": args.company, "limit": 3})
    print(f"\n1) search_entities(q={args.company!r}) -> {search.get('count')} entity match(es)")
    for item in search.get("results", [])[:3]:
        print(f"   - {item.get('ticker') or item.get('slug')}: {item.get('displayName')} ({item.get('segment')})")

    # 4. Company dossier and latest SEC XBRL revenue
    dossier = client.call_tool("get_company", {"identifier": args.company})
    company = dossier["company"]
    revenue = next((s for s in dossier.get("series", []) if "revenue" in (s.get("metric") or "")), None)
    print(f"\n2) get_company(identifier={args.company!r})")
    print(f"   {company.get('displayName')} ({company.get('ticker')}, CIK {company.get('secCik')})")
    print(f"   Own disclosures: {len(dossier.get('events', []))} | Related news: {len(dossier.get('relatedDevelopments', []))}")
    if revenue and revenue.get("latestObservation"):
        obs = revenue["latestObservation"]
        print(
            f"   Latest revenue ({revenue.get('frequency')}): {obs.get('value')} {revenue.get('unit')} "
            f"(period {obs.get('periodDate')}, disclosed {obs.get('publicDisclosureTime')})"
        )

    # 5. Latest news developments
    latest_news = client.call_tool("list_events", {"kind": "news", "order": "desc", "limit": 3})
    print(f"\n3) list_events(kind='news', order='desc', limit=3) -> {latest_news.get('totalCount')} total news events")
    for event in latest_news.get("items", []):
        level = (event.get("level") or {}).get("label", "Unknown")
        print(f"   - [{event.get('publicDisclosureTime', '')[:10]}] ({level}) {event.get('headline')}")

    # 6. Historical cut-off query on a connected timeline
    story = client.call_tool("get_story", {"slug": args.story, "as_of": args.as_of})
    print(f"\n4) get_story(slug={args.story!r}, as_of={args.as_of!r})")
    print(f"   Title: {(story.get('story') or {}).get('title')}")
    print(f"   Events public on or before {args.as_of}: {len(story.get('events', []))}")
    for event in story.get("events", []):
        source = (event.get("sources") or [{}])[0]
        print(f"   - [{event.get('publicDisclosureTime', '')[:10]}] {event.get('headline')}")
        if source.get("permanentUrl"):
            print(f"     Source: {source['permanentUrl']}")

    if client.last_rate_limit:
        rem = client.last_rate_limit.get("X-RateLimit-Remaining")
        lim = client.last_rate_limit.get("X-RateLimit-Limit")
        print(f"\nRate limit remaining: {rem}/{lim} requests in current 60s window.")

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except McpError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
