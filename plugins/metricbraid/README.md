# MetricBraid for Claude Code

MetricBraid adds evidence-aware wearable data analysis, running performance
assessment and training planning to your agent. It routes overlapping sensor
records, preserves provenance, checks relevant history and personal context,
and validates recommendations and plan arithmetic before presenting them.
Quick factual lookups stay brief.

After installing this plugin, run `/reload-plugins`, then run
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

The plugin is self-contained. For the manual authentication steps, see
[`SETUP.md`](SETUP.md). The Oura OAuth helper is at
[`scripts/oura_auth.py`](scripts/oura_auth.py).

MetricBraid does not upload health data or pull any health records during
setup. It adds rules for deciding which source governs each measurement,
preserving provenance, and reporting unresolved conflicts rather than silently
averaging sensors.

For running assessments, the skill includes guidance for completed training,
continuous-running evidence, race results, existing plans, recovery and travel.
Missing observations and uncertainty stay explicit. Calendar publication needs
explicit authorisation and compatible host/provider tools; a generated plan
does not confirm watch delivery. Current research and official race checks
depend on the host agent's browsing capabilities.

See the [plugin manifest](.claude-plugin/plugin.json) for the source version and
[GitHub Releases](https://github.com/drleahzou/MetricBraid/releases) for published
tags and release notes. Refresh the marketplace cache before updating an
existing install, following the
[update guide](https://github.com/drleahzou/MetricBraid/blob/main/docs/2026-08-31-claude-code-quick-start.md#updating-an-existing-install).
