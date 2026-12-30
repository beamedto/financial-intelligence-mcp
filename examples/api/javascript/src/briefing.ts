import { BeamedtoApiError, BeamedtoRestClient } from "./client.ts";
import type { EventRecord } from "./client.ts";

function parseArgs(argv: string[]): { identifier: string; asOf?: string; limit: number; asJson: boolean } {
  let identifier = "NVDA";
  let asOf: string | undefined;
  let limit = 6;
  let asJson = false;

  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--as-of" && argv[i + 1]) {
      asOf = argv[i + 1];
      i += 1;
    } else if (arg === "--limit" && argv[i + 1]) {
      limit = Math.max(1, Math.min(50, Number(argv[i + 1]) || 6));
      i += 1;
    } else if (arg === "--json") {
      asJson = true;
    } else if (!arg.startsWith("-")) {
      identifier = arg;
    }
  }

  return { identifier, asOf, limit, asJson };
}

function formatFinancialValue(value: number | null | undefined, unit?: string | null, currency?: string | null): string {
  if (value === null || value === undefined) return "Not available";
  if (unit?.endsWith("_millions")) {
    const symbol = currency === "USD" ? "$" : currency === "GBP" ? "£" : currency === "EUR" ? "€" : "";
    if (Math.abs(value) >= 1000) {
      return `${symbol}${(value / 1000).toFixed(2)}bn (${value}m ${currency ?? ""})`.trim();
    }
    return `${symbol}${value}m`;
  }
  if (unit === "USD_per_share") return `$${value}/share`;
  return `${value} ${unit ?? ""}`.trim();
}

function extractSources(event: EventRecord): Array<{ label: string; url: string }> {
  const links: Array<{ label: string; url: string }> = [];
  for (const src of event.sources ?? []) {
    const url = src.permanentUrl ?? src.url;
    if (url) links.push({ label: src.publisher ?? src.title ?? "Primary source", url });
  }
  for (const cov of event.coverage ?? []) {
    if (cov.url && links.length < 3) {
      links.push({ label: cov.publisher ?? "Report", url: cov.url });
    }
  }
  if (links.length === 0 && event.url) {
    links.push({ label: "Beamedto record", url: event.url });
  }
  return links.slice(0, 3);
}

async function main(): Promise<void> {
  const { identifier, asOf, limit, asJson } = parseArgs(process.argv.slice(2));
  const client = new BeamedtoRestClient();

  const dossierResp = await client.getCompany(identifier, { asOf });
  const { company, nextResults, series, stories } = dossierResp.data;

  const feedResp = await client.listEvents({
    entity_id: company.slug,
    include_related: true,
    order: "desc",
    limit,
    as_of: asOf,
  });

  const briefing = {
    company: {
      displayName: company.displayName,
      ticker: company.tickers?.[0]?.symbol ?? null,
      exchange: company.tickers?.[0]?.exchange ?? null,
      country: company.country ?? null,
      segment: company.segment ?? null,
      secCik: company.secCik ?? null,
      url: `${client.baseUrl}/stocks/${company.slug}`,
    },
    nextResults: nextResults ?? null,
    asOf: dossierResp.meta.asOf ?? null,
    freshness: dossierResp.meta.freshness ?? null,
    financialContext: series.map((s) => ({
      seriesId: s.id,
      metric: s.metric,
      frequency: s.frequency ?? null,
      currency: s.currency ?? null,
      unit: s.unit ?? null,
      periodDate: s.latestObservation?.periodDate ?? null,
      value: s.latestObservation?.value ?? null,
      publicDisclosureTime: s.latestObservation?.publicDisclosureTime ?? null,
    })),
    recentDevelopments: feedResp.data.items.map((event) => ({
      eventId: event.eventId,
      headline: event.headline,
      summary: event.intelligence?.summary ?? event.summary ?? null,
      publicDisclosureTime: event.publicDisclosureTime,
      level: event.level?.label ?? null,
      significance: event.significance ?? null,
      beamedtoUrl: event.url ?? null,
      sources: extractSources(event),
    })),
    connectedStories: stories.map((st) => ({
      slug: st.slug,
      title: st.title,
      storyType: st.storyType ?? null,
      url: `${client.baseUrl}/stories/${st.slug}`,
    })),
  };

  if (asJson) {
    console.log(JSON.stringify(briefing, null, 2));
    return;
  }

  console.log(`BEAMEDTO RESEARCH BRIEFING: ${briefing.company.displayName} (${briefing.company.ticker ?? "N/A"})`);
  console.log(
    `Sector: ${briefing.company.segment ?? "N/A"} | Country: ${briefing.company.country ?? "N/A"} | URL: ${briefing.company.url}`,
  );
  if (briefing.nextResults?.status === "scheduled" && briefing.nextResults.date) {
    const label = briefing.nextResults.gives === "call" ? "Confirmed results call" : "Confirmed next results";
    const sourceUrl = briefing.nextResults.source?.url;
    const suffix = sourceUrl ? ` (${sourceUrl})` : "";
    console.log(
      `${label} (${briefing.nextResults.period ?? "upcoming"}): ${briefing.nextResults.date}${suffix}`,
    );
  }
  if (briefing.asOf) console.log(`Historical cut-off (as_of): ${briefing.asOf}`);
  if (briefing.freshness?.lastSuccessfulCheck) {
    console.log(`Dataset last checked: ${briefing.freshness.lastSuccessfulCheck}`);
  }

  console.log("\nFinancial context (latest reported filings):");
  for (const row of briefing.financialContext) {
    const formatted = formatFinancialValue(row.value, row.unit, row.currency);
    console.log(`  - ${row.metric} (${row.frequency ?? "n/a"}): ${formatted} [period ${row.periodDate ?? "unknown"}]`);
  }

  console.log(`\nRecent developments (${briefing.recentDevelopments.length} shown, filings + related news):`);
  briefing.recentDevelopments.forEach((dev, idx) => {
    console.log(`  ${idx + 1}. [${dev.publicDisclosureTime.slice(0, 10)}] (${dev.level ?? "Record"}) ${dev.headline}`);
    if (dev.summary) console.log(`     ${dev.summary}`);
    for (const src of dev.sources) {
      console.log(`     Source (${src.label}): ${src.url}`);
    }
  });

  if (briefing.connectedStories.length > 0) {
    console.log("\nConnected stories and timelines:");
    for (const st of briefing.connectedStories.slice(0, 5)) {
      console.log(`  - ${st.title} (${st.url})`);
    }
  }
}

main().catch((err) => {
  if (err instanceof BeamedtoApiError) {
    console.error(`API error (${err.errorCode ?? err.statusCode ?? "unknown"}): ${err.message}`);
  } else {
    console.error(err);
  }
  process.exitCode = 1;
});
