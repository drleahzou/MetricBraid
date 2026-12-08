# MetricBraid for Codex

These instructions apply when a user asks Codex to set up MetricBraid or to
analyse wearable, health, activity, nutrition, or sensor observations with
MetricBraid. They do not require loading the health-routing framework for
ordinary repository maintenance.

## Setup requests

1. Read `docs/2026-08-31-codex-quick-start.md`, `SETUP.md`, and
   `devices.yaml` before changing anything.
2. Do not pull or analyse health data during setup.
3. Ask which devices and data sources the user actually uses. Never infer
   hardware from examples or from whichever server happens to respond.
   For selected, connected providers, offer hardware metadata discovery using
   `get_devices` (Garmin) or `get_ring_info` (Oura), following the draft/confirm
   workflow in `SETUP.md`. Query no observations or personal profile for setup.
4. Show an unconfirmed device proposal and the exact diff against
   `devices.yaml`. Ask about current use, capability classes, sensor placement,
   external monitors and their use, and optional tiebreak preferences. Preserve
   existing IDs, known defects and unrelated settings. Write only after the
   user confirms that exact completed proposal; corrections require a new
   review. Until then leave the active registry unchanged and never route
   from the draft. Use the same confirmation gate for manual setup.
5. Guide authentication only for selected providers. Never ask the user to
   paste passwords, client secrets, access tokens, refresh tokens, or MFA
   codes into chat.
6. Claude's `.mcp.json` is not Codex configuration. If the user wants live
   Garmin or Oura access, explain the proposed project-scoped Codex MCP change
   and get approval before creating or editing `.codex/config.toml`. Reuse the
   selected server definition from `.mcp.json`, forward secrets by environment
   variable name, and never write secret values into the repository.
7. End with the exact verification prompt from the Codex quick start and state
   whether setup is ready, pending a restart, or missing a specific step.

## Analysis requests

1. Read `devices.yaml` first.
2. Read `CLAUDE.md`, then the entire canonical operating specification at
   `spec/2026-12-08-routing-framework.md` before any analysis. If the full
   reference is unavailable, stop rather than routing from the entry file.
   Follow its routing, arbitration,
   deduplication, confidence, provenance, evidence, and reporting rules.
3. Read only the relevant material under `spec/` and `evidence/` for the
   question being answered.
4. If a configured source is unavailable, say so before analysing. Do not
   silently substitute another source or infer missing observations.
5. Never average competing sensors or hide an unresolved conflict.
