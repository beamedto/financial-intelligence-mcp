"""Reusable Python client for Beamedto's read-only REST API (/api/v1/*).

Uses only the Python 3.10+ standard library. Includes environment configuration,
optional Bearer API key support (BEAMEDTO_API_KEY), quota/rate-limit tracking,
structured error handling, bounded HTTP 429 burst retry, and cursor pagination.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Iterator


DEFAULT_BASE_URL = "https://beamedto.com"
DEFAULT_TIMEOUT = 20.0


def load_dotenv_if_present() -> None:
    """Load KEY=VALUE lines from a local .env file without overriding existing env vars."""
    candidates = [
        Path(__file__).with_name(".env"),
        Path(__file__).resolve().parent.parent / ".env",
        Path.cwd() / ".env",
    ]
    for candidate in candidates:
        if not candidate.is_file():
            continue
        for raw_line in candidate.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("'\""))
        break


class BeamedtoApiError(RuntimeError):
    """Raised when the Beamedto REST API returns an HTTP or network error."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        error_code: str | None = None,
        retry_after: int | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code
        self.retry_after = retry_after


class BeamedtoRestClient:
    """Client for https://beamedto.com/api/v1/* endpoints."""

    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        timeout: float | None = None,
        max_retries: int = 2,
    ) -> None:
        load_dotenv_if_present()
        self.base_url = (base_url or os.environ.get("BEAMEDTO_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        raw_key = api_key if api_key is not None else os.environ.get("BEAMEDTO_API_KEY", "")
        self.api_key = raw_key.strip() or None
        self.timeout = float(timeout if timeout is not None else os.environ.get("BEAMEDTO_TIMEOUT_SECONDS", DEFAULT_TIMEOUT))
        self.max_retries = max_retries
        self.last_rate_limit: dict[str, str] = {}
        self.last_quota: dict[str, str] = {}

    def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Perform a GET request and return the decoded JSON envelope ({data, meta})."""
        query = self._encode_params(params)
        url = f"{self.base_url}{path}" + (f"?{query}" if query else "")
        headers = {
            "Accept": "application/json",
            "User-Agent": "beamedto-financial-intelligence-api-python/0.1.0",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        for attempt in range(self.max_retries + 1):
            req = urllib.request.Request(url, headers=headers, method="GET")
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as response:
                    self._capture_limits(response.headers)
                    return json.loads(response.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                self._capture_limits(exc.headers)
                raw = exc.read().decode("utf-8", errors="replace")
                error_code, error_message = self._parse_error_body(raw)
                retry_after = self._parse_retry_after(exc.headers)

                # Retry short per-minute burst limits, but fail immediately on daily/monthly quotas.
                should_retry = (
                    exc.code == 429
                    and attempt < self.max_retries
                    and error_code != "QUOTA_EXCEEDED"
                    and (retry_after is None or retry_after <= 60)
                )
                if should_retry:
                    time.sleep(float(retry_after or 5))
                    continue

                raise BeamedtoApiError(
                    f"HTTP {exc.code} on {path}: {error_message or raw}",
                    status_code=exc.code,
                    error_code=error_code,
                    retry_after=retry_after,
                ) from exc
            except urllib.error.URLError as exc:
                raise BeamedtoApiError(f"Network error contacting {url}: {exc.reason}") from exc

        raise BeamedtoApiError(f"Exceeded retries after HTTP 429 on {path}.", status_code=429, error_code="RATE_LIMITED")

    @staticmethod
    def _encode_params(params: dict[str, Any] | None) -> str:
        if not params:
            return ""
        clean: list[tuple[str, str]] = []
        for key, value in params.items():
            if value is None:
                continue
            if isinstance(value, bool):
                clean.append((key, "true" if value else "false"))
            elif isinstance(value, (list, tuple)):
                clean.append((key, ",".join(str(item) for item in value)))
            else:
                clean.append((key, str(value)))
        return urllib.parse.urlencode(clean)

    def _capture_limits(self, headers: Any) -> None:
        if not headers:
            return
        rate_limit = {
            key: headers.get(key)
            for key in ("X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset")
            if headers.get(key) is not None
        }
        if rate_limit:
            self.last_rate_limit = rate_limit
        quota = {
            key: headers.get(key)
            for key in ("X-Quota-Limit", "X-Quota-Remaining", "X-Quota-Reset")
            if headers.get(key) is not None
        }
        if quota:
            self.last_quota = quota

    @staticmethod
    def _parse_retry_after(headers: Any) -> int | None:
        if not headers:
            return None
        raw = headers.get("Retry-After")
        if raw and raw.isdigit():
            return int(raw)
        return None

    @staticmethod
    def _parse_error_body(raw: str) -> tuple[str | None, str | None]:
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            return None, None
        err = parsed.get("error")
        if isinstance(err, dict):
            return err.get("code"), err.get("message")
        return None, None

    # ---- High-level endpoint helpers ----

    def search(self, query: str, limit: int = 10) -> dict[str, Any]:
        return self.get("/api/v1/search", {"q": query, "limit": limit})

    def get_company(self, identifier: str, *, as_of: str | None = None, time_axis: str | None = None) -> dict[str, Any]:
        safe_id = urllib.parse.quote(identifier, safe="")
        return self.get(f"/api/v1/companies/{safe_id}", {"as_of": as_of, "time_axis": time_axis})

    def get_company_peers(self, identifier: str, *, metric: str = "revenue_q", as_of: str | None = None) -> dict[str, Any]:
        safe_id = urllib.parse.quote(identifier, safe="")
        return self.get(f"/api/v1/companies/{safe_id}/peers", {"metric": metric, "as_of": as_of})

    def get_series_observations(self, series_id: str, *, as_of: str | None = None) -> dict[str, Any]:
        safe_id = urllib.parse.quote(series_id, safe="")
        return self.get(f"/api/v1/series/{safe_id}/observations", {"as_of": as_of})

    def list_events(self, **params: Any) -> dict[str, Any]:
        return self.get("/api/v1/events", params)

    def get_event(self, event_id: str, *, as_of: str | None = None) -> dict[str, Any]:
        safe_id = urllib.parse.quote(event_id, safe="")
        return self.get(f"/api/v1/events/{safe_id}", {"as_of": as_of})

    def list_stories(self, **params: Any) -> dict[str, Any]:
        return self.get("/api/v1/stories", params)

    def get_story(self, slug: str, *, as_of: str | None = None) -> dict[str, Any]:
        safe_slug = urllib.parse.quote(slug, safe="")
        return self.get(f"/api/v1/stories/{safe_slug}", {"as_of": as_of})

    def get_markets(self, *, segment: str | None = None, country: str | None = None, as_of: str | None = None) -> dict[str, Any]:
        return self.get("/api/v1/markets", {"segment": segment, "country": country, "as_of": as_of})

    def get_briefing(self, *, limit: int = 10, as_of: str | None = None) -> dict[str, Any]:
        return self.get("/api/v1/briefing", {"limit": limit, "as_of": as_of})

    def get_updates(self, **params: Any) -> dict[str, Any]:
        return self.get("/api/v1/updates", params)

    def iter_events(self, *, max_pages: int = 2, limit: int = 10, **params: Any) -> Iterator[dict[str, Any]]:
        """Yield events across bounded cursor-paginated pages."""
        cursor: str | None = None
        for _ in range(max_pages):
            page = self.list_events(limit=limit, cursor=cursor, **params)
            data = page.get("data", {})
            for item in data.get("items", []):
                yield item
            cursor = data.get("nextCursor")
            if not cursor:
                break
