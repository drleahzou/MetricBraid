# MetricBraid for Claude Code

MetricBraid adds evidence-aware wearable data analysis, running performance
assessment and training planning to your agent. It routes overlapping sensor
records, preserves provenance, checks relevant history and personal context,
and validates recommendations and plan arithmetic before presenting them.
Quick factual lookups stay brief.

## Check the routing rules

The [conformance guide](https://github.com/drleahzou/MetricBraid/blob/main/fixtures/README.md#check-your-checkout)
provides 12 synthetic routing cases, free offline grader checks, and separate
model/prose evaluation instructions. The latest
[recorded routing evaluation](https://github.com/drleahzou/MetricBraid/blob/main/fixtures/README.md#2026-12-07-provenance-follow-up)
passed 24/24 cases across two entry points on 2026-12-07, using a single-sample
synthetic Codex evaluation. This is a historical result, not proof that your
current model or installation passes.

The runner requires a full repository checkout; it is not included in the
installed plugin. Offline self-tests check the fixtures and grader, and model
evaluations read the skill file in that checkout. Neither verifies your
installed marketplace cache, live providers or native host setup. Follow the
[Claude Code verification prompt](https://github.com/drleahzou/MetricBraid/blob/main/docs/2026-08-31-claude-code-quick-start.md#5-verify)
for your installation.

## Platform support

The skill loads in chat, Cowork and Claude Code. In chat, the init command
loads as a skill; its local terminal/browser setup flow is not verified there.
The bundled local MCP servers are ignored in chat. Cowork supports local MCP
servers in sessions running on your computer, but this bundle's Cowork setup
and credential access have not been tested. Claude Code is the documented
setup route below. These component limits follow the official
[plugin loading guide](https://claude.com/docs/plugins/build#check-what-each-app-loads).

For Claude Code setup, run `/reload-plugins`, then run
`/metricbraid:metricbraid-init` inside the project where you want to use
MetricBraid.

The init command:

1. checks only the prerequisites for the data sources you use;
2. installs the routing rules, a safe device registry, this plugin's setup
   guide, and the Oura OAuth helper into your project;
3. asks which devices you actually wear;
4. walks you through authentication without asking you to paste secrets into
   chat; and
5. gives you the exact connection action and verification prompt. Managed Oura
   OAuth tokens renew during requests; environment and MCP definition changes
   still need a new client session.

The project entry `CLAUDE.md` and its
`spec/2026-12-08-routing-framework.md` companion are installed together. The
skill also carries the matching full reference under `references/`. Read it
in full before analysis; entry summaries are not substitutes. Missing or
conflicting files block analysis, and existing project copies are preserved
until you approve a reviewed update.

The plugin is self-contained. For the manual authentication steps, see
[`SETUP.md`](SETUP.md). The Oura OAuth helper is at
[`scripts/oura_auth.py`](scripts/oura_auth.py).

## Local integrations and data handling

Garmin runs a third-party server through `uvx` from
`github.com/Taxuspt/garmin_mcp`. Oura's Python launcher starts the third-party
`oura-ring-mcp` package through `npx`; a Node preload resolves credentials
before Oura API requests. Package launchers download code from GitHub or
package registries and execute it locally. These services use the permissions
of the account running them.

Oura client credentials and tokens are saved in `~/.oura-mcp/`; Garmin's token
cache is in `~/.garminconnect/`. Optional credential environment overrides are
also supported. Setup does not pull health records. When you request a live
query, the selected provider's server returns observations to your Claude
session. MetricBraid has no maintainer-run health-data backend; the selected
provider and Claude host have their own data-handling policies. The setup
guide explains authentication and recovery. Never paste credentials into chat.

MetricBraid adds rules for deciding which source governs each measurement,
preserving provenance, and reporting unresolved conflicts rather than silently
averaging sensors.

To propose device validation evidence, use the
[contribution guide and reviewer checklist](skills/health-data-routing/references/2026-12-08-contribution-guide.md).
The [dossier template](skills/health-data-routing/references/devices/TEMPLATE.md)
keeps primary-source methods, applicability, conflicts and gaps explicit.
Contributions require maintainer review and do not configure hardware or
automatically change routing or confidence.

This is consumer data-quality guidance, not a diagnostic instrument or medical
advice. Do not use it to diagnose illness or make treatment decisions. The
[security and safety guidance](https://github.com/drleahzou/MetricBraid/blob/main/SECURITY.md)
explains the existing boundary.

For running assessments, the skill includes guidance for completed training,
continuous-running evidence, race results, existing plans, recovery and travel.
Missing observations and uncertainty stay explicit. Calendar publication needs
explicit authorisation and compatible host/provider tools; a generated plan
does not confirm watch delivery. Current research and official race checks
depend on the host agent's browsing capabilities.

Example requests, after supplying your actual device registry and observations:

- Explain the source and confidence for last night's sleep duration and stages.
- Route these overlapping workout records separately for event data and heart
  rate, showing which records were absorbed.
- Summarise this pasted food log using its entry-source labels, without using
  wearable calorie estimates to infer an energy deficit.

See the [plugin manifest](.claude-plugin/plugin.json) for the source version and
[GitHub Releases](https://github.com/drleahzou/MetricBraid/releases) for published
tags and release notes. Refresh the marketplace cache before updating an
existing install, following the
[update guide](https://github.com/drleahzou/MetricBraid/blob/main/docs/2026-08-31-claude-code-quick-start.md#updating-an-existing-install).
