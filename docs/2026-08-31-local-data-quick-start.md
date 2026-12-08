# Local files and pasted data quick start

**Paste an export, ask a question.** No Garmin or Oura login, MCP server, or
exporter purchase is required. Start with the fictional example below if you
have no wearable account or data yet. Any agent that can read the MetricBraid
framework can use this route.

## 1. Try one question

The framework must be available to your agent before you paste data. If you
already opened this repository, go straight to the example. Otherwise:

- **Codex or another file-reading agent:** run
  `git clone https://github.com/drleahzou/MetricBraid.git` and open the
  `MetricBraid` folder in your agent. `CLAUDE.md` requires the complete
  `spec/2026-12-08-routing-framework.md` before analysis, including pasted data.
- **Claude Code plugin:** follow steps 1–2 in the
  [Claude Code quick start](2026-08-31-claude-code-quick-start.md#1-install).
  When `/metricbraid:metricbraid-init` asks which sources to use, select
  **pasted or local exports only**. For this fictional intake example, tell
  init that no wearable hardware is being used. Do not configure live
  providers for this route.

Paste this **fictional, partial food log**, followed by the question:

```csv
Date,Total_Calories,Protein_g,Carbs_g,Fat_g,Source,Notes
2026-07-13,420,30,48,12,manual,fictional partial log
```

> Read `devices.yaml` first, then apply `CLAUDE.md` (or the installed
> MetricBraid skill). Using only this fictional example, what intake is
> logged, which source governs it, and what does it not establish? Keep
> provenance and source reliability visible. Do not connect live services,
> infer wearable hardware, or treat this as my health history.

A successful answer identifies Rule D's supplied self-reported log as the
governing intake source: 420 kcal, 30 g protein, 48 g carbs and 12 g fat logged
for 2026-07-13. It names `manual` as the capture method, explains estimated
portions, and keeps the partial-log limitation visible. It cannot establish
whole-day intake, energy balance or a health conclusion. This is a
documentation example, not a measured result or a test of all routing rules.
Self-reported intake needs no wearable declaration; leave the empty device
registry empty for this example.

**Safety boundary:** Routing does not make consumer measurements clinical-grade.
MetricBraid is not a diagnostic instrument and does not provide medical advice.
Absent, stale, provisional and device-specific evidence must remain explicit;
never average away a conflict or silently substitute a missing source.
Symptoms, diagnoses and medication decisions require a clinician.

## 2. Use your own observations

Replace the fictional example with a small CSV, JSON, screenshot, provider
export, or structured observation. For wearable data, first tell the agent
which devices actually produced it and have it configure `devices.yaml`.
Use a manual draft for local-only data, review the exact proposed diff, and
confirm it explicitly before it is saved. No live discovery is needed; an
unconfirmed proposal never becomes routing input. Existing configuration and
known defects must be preserved unless you approve their change.

List only the hardware that produced the observations. Include sensor
placement and any external heart-rate monitor when relevant. Leave a tiebreak
unset unless you intentionally prefer one source for reporting.

The supplied `devices.yaml` starts empty so no example hardware can be mistaken
for yours. For self-reported intake alone, identify the logger and capture
method; do not invent hardware. The
[Codex](2026-08-31-codex-quick-start.md) and
[other-agent](2026-08-31-other-agents-quick-start.md) guides provide fuller
setup instructions when needed.

Use whichever input is easiest:

- attach a CSV, JSON, screenshot, or provider export to the chat;
- paste a small structured observation directly;
- place private files under `data/` or `exports/` in the cloned repository;
- copy `food-log.example.csv` to the ignored `food-log.csv` and fill in your
  own nutrition totals (the template contains no populated intake example).

**Privacy:** Check your AI host's data handling before sharing real records.
Using local files avoids provider authentication; it does not guarantee
on-device inference or prevent the host from sending those files to a model.

In the cloned MetricBraid repository, the supplied `.gitignore` excludes
`data/`, `exports/`, common export names, and `food-log.csv`. If you installed
the Claude plugin into another project, confirm that project's `.gitignore`
has equivalent rules before saving files there. Do not commit personal health
data.

Tell the agent which file belongs to which device and what date range it
covers. MetricBraid can route only the observations you actually provide; it
must say when a configured source is absent.

## 3. Verify your own inputs, then ask

Ask:

> Verify my local-data MetricBraid setup. Read `devices.yaml`, identify each
> file or pasted observation I provided and its source, flag any configured
> device with no observations, and tell me whether I am ready to ask an
> analysis question. Do not analyse the measurements yet.

You are ready when the agent correctly names your actual devices (if any),
files, sources, dates and missing inputs. Then ask, for example:

> Apply MetricBraid to the observations I supplied. Which source governs each
> claim, are any records duplicates, and what can these records support?
> Keep routing confidence separate from measurement confidence, preserve
> provenance, and flag missing data and unresolved conflicts.

No provider authentication or live-service restart is needed for pasted data.

## Optional later: exports or live connections

Use an export you already have before buying anything. If you choose **Health
Auto Export** for Apple Health, Basic manual exports cost **US$2.99 one-time**;
Premium background exports offer **US$6.99/year** or **US$24.99 lifetime**.
These are user-side costs, not MetricBraid charges. Prices were checked on
2026-12-07 in the [US App Store listing](https://apps.apple.com/us/app/health-auto-export-json-csv/id1115567069);
regions and prices can differ. Neither this app nor its paid tiers are needed
for the example above.

If repeated exports become inconvenient, add live Oura or Garmin access using
your agent's quick start and the selected provider's section of
[`SETUP.md`](../SETUP.md). Follow its authentication and reconnect/restart
instructions at that point. The same routing and safety rules apply with or
without a live connection.
