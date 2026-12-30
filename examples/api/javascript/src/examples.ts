import { BeamedtoApiError, BeamedtoRestClient } from "./client.ts";

async function main(): Promise<void> {
  const client = new BeamedtoRestClient();

  // 1. Search companies and developments
  const search = await client.search("NVDA", 3);
  console.log(`1) Search 'NVDA' -> ${search.data.results.length} entity match(es)`);
  for (const entity of search.data.results) {
    console.log(`   - ${entity.ticker ?? entity.slug}: ${entity.displayName} (${entity.segment ?? "N/A"})`);
  }

  // 2. Company dossier and SEC XBRL revenue observations
  const dossier = await client.getCompany("NVDA");
  console.log(`\n2) Company financial data: ${dossier.data.company.displayName} (CIK ${dossier.data.company.secCik})`);
  if (dossier.data.nextResults?.status === "scheduled" && dossier.data.nextResults.date) {
    const label = dossier.data.nextResults.gives === "call" ? "Confirmed results call" : "Confirmed next results";
    console.log(
      `   ${label} (${dossier.data.nextResults.period ?? "upcoming"}): ${dossier.data.nextResults.date}`,
    );
  }
  for (const series of dossier.data.series.slice(0, 4)) {
    const latest = series.latestObservation;
    console.log(
      `   - ${series.metric} (${series.id}): ${latest?.value ?? "null"} ${series.unit ?? ""} [period ${latest?.periodDate ?? "N/A"}]`,
    );
  }

  const rev = await client.getSeriesObservations("ser_nvda_revenue_q");
  console.log("   Latest 3 revenue quarters (USD millions):");
  for (const obs of rev.data.observations.slice(-3)) {
    console.log(`     ${obs.periodDate}: ${obs.value} (disclosed ${obs.publicDisclosureTime.slice(0, 10)})`);
  }

  // 3. Latest news events across 2 cursor-paginated pages
  console.log("\n3) Latest news events (2 pages x 3 items via cursor pagination):");
  let count = 0;
  for await (const event of client.paginateEvents({ kind: "news", order: "desc" }, { maxPages: 2, limit: 3 })) {
    count += 1;
    const label = event.level?.label ?? "Record";
    console.log(`   ${count}. [${event.publicDisclosureTime.slice(0, 10)}] (${label}) ${event.headline}`);
  }

  // 4. Single event detail with facts and primary SEC EDGAR source
  const detail = await client.getEvent("evt_nvda_20250415_h20_8k");
  const ev = detail.data.event;
  console.log(`\n4) Event detail: ${ev.headline}`);
  console.log(`   Event time: ${ev.eventTime} | Public disclosure: ${ev.publicDisclosureTime}`);
  for (const fact of (ev.facts ?? []).slice(0, 2)) {
    console.log(`   Fact: ${fact.label} = ${fact.value} ${fact.unit ?? ""}`.trimEnd());
  }
  for (const src of (ev.sources ?? []).slice(0, 2)) {
    console.log(`   Source: ${src.title ?? src.publisher} -> ${src.permanentUrl ?? src.url}`);
  }

  // 5. Connected stories and historical cut-off timeline
  const stories = await client.listStories();
  console.log(`\n5) Connected stories (${stories.data.count} active timelines):`);
  for (const story of stories.data.items.slice(0, 3)) {
    console.log(`   - ${story.slug} (${story.storyType ?? "story"}): ${story.title}`);
  }

  const timeline = await client.getStory("us-chip-export-restrictions", { asOf: "2025-04-16" });
  console.log(
    `   Story 'us-chip-export-restrictions' as_of=2025-04-16: ${timeline.data.events.length} event(s), status=${timeline.data.position?.statusLabel ?? "N/A"}`,
  );

  if (client.lastQuota) {
    console.log(
      `\nAccount quota remaining: ${client.lastQuota.remaining}/${client.lastQuota.limit} calls (resets ${client.lastQuota.reset}).`,
    );
  } else if (client.lastRateLimit) {
    console.log(
      `\nDemo burst limit remaining: ${client.lastRateLimit.remaining}/${client.lastRateLimit.limit} requests in current 60s window.`,
    );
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
