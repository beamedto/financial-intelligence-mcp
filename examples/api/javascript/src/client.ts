import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const DEFAULT_BASE_URL = "https://beamedto.com";
const DEFAULT_TIMEOUT_MS = 20_000;

export interface RateLimitInfo {
  limit: number | null;
  remaining: number | null;
  reset: number | null;
}

export interface QuotaInfo {
  limit: number | null;
  remaining: number | null;
  reset: string | null;
}

export interface ApiMeta {
  apiVersion?: string;
  surface?: string;
  asOf?: string | null;
  timeAxis?: string;
  freshness?: {
    mode?: string;
    lastSuccessfulCheck?: string | null;
    lastSubstantiveChange?: string | null;
    stale?: boolean;
    delayNotice?: string | null;
  };
}

export interface ApiEnvelope<T> {
  data: T;
  meta: ApiMeta;
}

export interface SourceRecord {
  sourceId?: string;
  publisher?: string;
  title?: string;
  permanentUrl?: string | null;
  url?: string | null;
}

export interface EventRecord {
  eventId: string;
  headline: string;
  summary?: string | null;
  section?: string | null;
  significance?: string;
  eventTime?: string | null;
  publicDisclosureTime: string;
  ingestionTime?: string;
  url?: string | null;
  level?: { id: string; label: string } | null;
  intelligence?: { summary?: string | null } | null;
  facts?: Array<{ label: string; value: number | null; unit?: string | null; missingReason?: string | null }>;
  sources?: SourceRecord[];
  coverage?: Array<{ publisher?: string; url?: string }>;
}

export interface SeriesSummary {
  id: string;
  metric: string;
  provider?: string;
  currency?: string | null;
  unit?: string | null;
  frequency?: string;
  restricted?: boolean;
  observationCount?: number;
  latestObservation?: {
    periodDate: string;
    value: number | null;
    missingReason?: string | null;
    publicDisclosureTime?: string;
  } | null;
}

export interface NextResultsInfo {
  status: "scheduled" | "not_found" | "unknown";
  date: string | null;
  period?: string | null;
  gives?: "results" | "call" | null;
  source?: { kind?: string; url?: string } | null;
  checkedAt?: string | null;
}

export interface CompanyDossierData {
  company: {
    id: string;
    slug: string;
    displayName: string;
    shortName?: string;
    tickers?: Array<{ symbol: string; exchange?: string }>;
    country?: string;
    segment?: string | null;
    secCik?: string | null;
    companiesHouseNumber?: string | null;
  };
  nextResults?: NextResultsInfo | null;
  whatChanged?: unknown[];
  events: EventRecord[];
  relatedDevelopments: EventRecord[];
  facts: unknown[];
  series: SeriesSummary[];
  stories: Array<{ slug: string; title: string; storyType?: string }>;
}

export interface EventsListData {
  items: EventRecord[];
  totalCount: number;
  nextCursor: string | null;
}

export class BeamedtoApiError extends Error {
  statusCode: number | null;
  errorCode: string | null;
  retryAfter: number | null;

  constructor(
    message: string,
    options: { statusCode?: number | null; errorCode?: string | null; retryAfter?: number | null } = {},
  ) {
    super(message);
    this.name = "BeamedtoApiError";
    this.statusCode = options.statusCode ?? null;
    this.errorCode = options.errorCode ?? null;
    this.retryAfter = options.retryAfter ?? null;
  }
}

function loadDotenvIfPresent(): void {
  const currentDir = path.dirname(fileURLToPath(import.meta.url));
  const candidates = [
    path.resolve(currentDir, "../.env"),
    path.resolve(currentDir, "../../.env"),
    path.resolve(process.cwd(), ".env"),
  ];
  for (const candidate of candidates) {
    if (!existsSync(candidate)) continue;
    const lines = readFileSync(candidate, "utf8").split(/\r?\n/);
    for (const rawLine of lines) {
      const line = rawLine.trim();
      if (!line || line.startsWith("#") || !line.includes("=")) continue;
      const idx = line.indexOf("=");
      const key = line.slice(0, idx).trim();
      const value = line.slice(idx + 1).trim().replace(/^['"]|['"]$/g, "");
      if (!(key in process.env)) process.env[key] = value;
    }
    break;
  }
}

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export class BeamedtoRestClient {
  baseUrl: string;
  apiKey: string | null;
  timeoutMs: number;
  maxRetries: number;
  lastRateLimit: RateLimitInfo | null = null;
  lastQuota: QuotaInfo | null = null;

  constructor(options: { baseUrl?: string; apiKey?: string; timeoutMs?: number; maxRetries?: number } = {}) {
    loadDotenvIfPresent();
    this.baseUrl = (options.baseUrl ?? process.env.BEAMEDTO_BASE_URL ?? DEFAULT_BASE_URL).replace(/\/+$/, "");
    const rawKey = options.apiKey ?? process.env.BEAMEDTO_API_KEY ?? "";
    this.apiKey = rawKey.trim() || null;
    const envTimeoutSec = Number(process.env.BEAMEDTO_TIMEOUT_SECONDS);
    this.timeoutMs =
      options.timeoutMs ?? (Number.isFinite(envTimeoutSec) && envTimeoutSec > 0 ? envTimeoutSec * 1000 : DEFAULT_TIMEOUT_MS);
    this.maxRetries = options.maxRetries ?? 2;
  }

  async get<T>(
    endpointPath: string,
    params?: Record<string, string | number | boolean | string[] | null | undefined>,
  ): Promise<ApiEnvelope<T>> {
    const url = new URL(`${this.baseUrl}${endpointPath}`);
    if (params) {
      for (const [key, value] of Object.entries(params)) {
        if (value === undefined || value === null) continue;
        url.searchParams.set(key, Array.isArray(value) ? value.join(",") : String(value));
      }
    }

    const headers: Record<string, string> = {
      Accept: "application/json",
      "User-Agent": "beamedto-financial-intelligence-api-js/0.1.0",
    };
    if (this.apiKey) {
      headers.Authorization = `Bearer ${this.apiKey}`;
    }

    for (let attempt = 0; attempt <= this.maxRetries; attempt += 1) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), this.timeoutMs);
      let response: Response;
      try {
        response = await fetch(url, {
          method: "GET",
          headers,
          signal: controller.signal,
        });
      } catch (err) {
        clearTimeout(timer);
        const reason = err instanceof Error ? err.message : String(err);
        throw new BeamedtoApiError(`Network error contacting ${url.toString()}: ${reason}`);
      }
      clearTimeout(timer);

      this.captureLimits(response.headers);

      if (response.ok) {
        return (await response.json()) as ApiEnvelope<T>;
      }

      const raw = await response.text();
      let errorCode: string | null = null;
      let errorMessage: string | null = null;
      try {
        const parsed = JSON.parse(raw) as { error?: { code?: string; message?: string } };
        errorCode = parsed.error?.code ?? null;
        errorMessage = parsed.error?.message ?? null;
      } catch {
        // Non-JSON error body
      }

      const retryAfterRaw = response.headers.get("retry-after");
      const retryAfter = retryAfterRaw && /^\d+$/.test(retryAfterRaw) ? Number(retryAfterRaw) : null;

      // Retry short per-minute burst limits, but fail immediately on daily/monthly quotas.
      const shouldRetry =
        response.status === 429 &&
        attempt < this.maxRetries &&
        errorCode !== "QUOTA_EXCEEDED" &&
        (retryAfter === null || retryAfter <= 30);
      if (shouldRetry) {
        await sleep((retryAfter ?? 5) * 1000);
        continue;
      }

      throw new BeamedtoApiError(`HTTP ${response.status} on ${endpointPath}: ${errorMessage ?? raw}`, {
        statusCode: response.status,
        errorCode,
        retryAfter,
      });
    }

    throw new BeamedtoApiError(`Exceeded retries after HTTP 429 on ${endpointPath}.`, {
      statusCode: 429,
      errorCode: "RATE_LIMITED",
    });
  }

  private captureLimits(headers: Headers): void {
    const parseIntOrNull = (name: string): number | null => {
      const val = headers.get(name);
      return val && /^\d+$/.test(val) ? Number(val) : null;
    };
    const rateLimit: RateLimitInfo = {
      limit: parseIntOrNull("x-ratelimit-limit"),
      remaining: parseIntOrNull("x-ratelimit-remaining"),
      reset: parseIntOrNull("x-ratelimit-reset"),
    };
    if (rateLimit.limit !== null || rateLimit.remaining !== null || rateLimit.reset !== null) {
      this.lastRateLimit = rateLimit;
    }

    const quota: QuotaInfo = {
      limit: parseIntOrNull("x-quota-limit"),
      remaining: parseIntOrNull("x-quota-remaining"),
      reset: headers.get("x-quota-reset"),
    };
    if (quota.limit !== null || quota.remaining !== null || quota.reset !== null) {
      this.lastQuota = quota;
    }
  }

  search(query: string, limit = 10) {
    return this.get<{
      query: string;
      count: number;
      results: Array<{ slug: string; ticker: string | null; displayName: string; segment: string | null }>;
      events: EventRecord[];
    }>("/api/v1/search", { q: query, limit });
  }

  getCompany(identifier: string, options: { asOf?: string; timeAxis?: string } = {}) {
    return this.get<CompanyDossierData>(`/api/v1/companies/${encodeURIComponent(identifier)}`, {
      as_of: options.asOf,
      time_axis: options.timeAxis,
    });
  }

  getSeriesObservations(seriesId: string, options: { asOf?: string } = {}) {
    return this.get<{
      series: { id: string; metric: string; unit?: string | null; currency?: string | null };
      observations: Array<{ periodDate: string; value: number | null; publicDisclosureTime: string }>;
    }>(`/api/v1/series/${encodeURIComponent(seriesId)}/observations`, { as_of: options.asOf });
  }

  listEvents(params: Record<string, string | number | boolean | undefined> = {}) {
    return this.get<EventsListData>("/api/v1/events", params);
  }

  getEvent(eventId: string, options: { asOf?: string } = {}) {
    return this.get<{ event: EventRecord }>(`/api/v1/events/${encodeURIComponent(eventId)}`, {
      as_of: options.asOf,
    });
  }

  listStories(params: Record<string, string | undefined> = {}) {
    return this.get<{ count: number; items: Array<{ slug: string; title: string; storyType?: string }> }>(
      "/api/v1/stories",
      params,
    );
  }

  getStory(slug: string, options: { asOf?: string } = {}) {
    return this.get<{
      story: { slug: string; title: string; storyType?: string };
      position?: { statusLabel?: string; status?: string } | null;
      events: EventRecord[];
    }>(`/api/v1/stories/${encodeURIComponent(slug)}`, { as_of: options.asOf });
  }

  async *paginateEvents(
    params: Record<string, string | number | boolean | undefined> = {},
    options: { maxPages?: number; limit?: number } = {},
  ): AsyncGenerator<EventRecord> {
    const maxPages = options.maxPages ?? 2;
    const limit = options.limit ?? 10;
    let cursor: string | undefined;

    for (let pageIndex = 0; pageIndex < maxPages; pageIndex += 1) {
      const page = await this.listEvents({ ...params, limit, cursor });
      for (const item of page.data.items) {
        yield item;
      }
      if (!page.data.nextCursor) break;
      cursor = page.data.nextCursor;
    }
  }
}
