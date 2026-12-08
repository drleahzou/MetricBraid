# Claude Code quick start

This is the easiest and most complete MetricBraid setup. Use it if you work in
Claude Code. You do not need to clone this repository.

## 1. Install

In Claude Code, add the MetricBraid marketplace:

```text
/plugin marketplace add drleahzou/MetricBraid
```

Open the plugin browser and install `metricbraid`.

## 2. Activate and open setup

Run:

```text
/reload-plugins
/metricbraid:metricbraid-init
```

Run init inside the project where you want to use MetricBraid.

Init installs the `CLAUDE.md` entry file and its matching
`spec/2026-12-08-routing-framework.md` companion. The entire companion is
required before analysis. Missing or conflicting copies block analysis until
resolved; existing project files are never silently replaced.

## 3. Authenticate selected data sources when needed

Choose only the sources you use. Init checks their prerequisites and walks you
through the relevant steps in `SETUP.md`:

- Oura uses OAuth2 and the included `scripts/oura_auth.py` helper, with hidden
  terminal prompts and saved credentials outside your project. The bundled
  launcher renews tokens before API requests; no profile exports are needed.
- Garmin uses the interactive `garmin-mcp-auth` flow.
- Local or pasted data needs no authentication.

Enter passwords, secrets, tokens, and MFA codes only in your terminal or the
provider's website, never in chat.

After first Oura login, reconnect Oura through `/mcp` if it was disconnected.
Saved OAuth credential changes and automatic renewal need no full restart.
After changing inherited environment variables or MCP configuration, start a
fresh Claude Code session in the same project.

## 4. Review and confirm your device draft

Init installs project files without silently overwriting existing work, then
uses only selected, connected providers' hardware metadata to suggest device
candidates. No health observations are retrieved. Choose what you actually
use now; account devices may be retired or unrelated. If metadata is missing
or you chose local-only data, use the manual interview.

Confirm capabilities, sensor placement, external monitors and when they are
worn, and optional reporting preferences. Init shows the exact registry diff
and waits for explicit confirmation before writing `devices.yaml`. Corrections
need another review. Existing IDs, known defects and preferences are preserved
unless you explicitly change them; an unconfirmed draft never routes data.
See the [shared workflow](../SETUP.md#1-configure-your-devices-required).

Declaring capabilities does not claim accuracy. Tiebreaks are preferences,
not evidence. Self-reported food logs alone require no wearable hardware.

## 5. Verify

Ask this after connecting, removing any provider you did not configure:

> Verify my MetricBraid setup. Pull yesterday's sleep from Oura and
> yesterday's stats from Garmin, then report each connection as ready or
> explain the exact remaining setup step. Do not combine or analyse the
> measurements yet.

You are done when every selected provider returns real data and
`devices.yaml` lists only your actual hardware. For local-only data, you are
done when init reports the project files and device registry ready.

For provider-specific authentication and troubleshooting, use
[`SETUP.md`](../SETUP.md).

## Updating an existing install

Claude Code compares plugin versions using its locally cached marketplace.
Refresh that cache before updating:

```text
/plugin marketplace update metricbraid
/plugin update metricbraid@metricbraid
```

If `/plugin` is unavailable in your environment, use the terminal commands:

```bash
claude plugin marketplace update metricbraid
claude plugin update metricbraid@metricbraid
```

Restart Claude Code afterwards so the new skill and MCP definitions load.

> **Installed before v0.2.0?** Releases through `0.1.0` reused one version
> number, so a normal update can incorrectly report that it is current.
> Reinstall once, then use normal updates for later versions:
>
> ```bash
> claude plugin uninstall metricbraid@metricbraid
> claude plugin install metricbraid@metricbraid
> ```
