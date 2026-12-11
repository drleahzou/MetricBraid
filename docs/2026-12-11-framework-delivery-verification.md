# Bounded framework delivery verification

Completed locally on 2026-12-11, on
`codex/2026-12-11-fix-framework-delivery`, based on `0d4cc9c`.
Ready for review; no push, pull request or CI run is part of this task.

## Change and acceptance review

The earlier Claude Desktop smoke test reported truncation of the combined
context response. Context and reference tools now return bounded JSON pages,
preserving every original UTF-8 byte. Each response includes its document,
full-content SHA-256, byte range, total size and exact continuation request.
Pages contain at most 8,000 content bytes and 16,000 encoded JSON bytes.
Document/content-bound cursors reject changed snapshots and invalid boundaries.

| Criterion | Result | Evidence |
|---|---|---|
| Deliver complete context within bounded responses | Pass | Exact local reconstruction; eight actual Desktop context calls, covering bytes 0–56,696 |
| Deliver complete standalone framework | Pass | Exact local reconstruction; seven actual Desktop reference calls, covering bytes 0–49,793 |
| Preserve routing and full-framework requirement | Pass | Canonical source unchanged; tool instructions require all text pages before analysis, and stopping on missing/changed/truncated content |
| Reject incomplete or stale loading | Pass | Local missing/changed/empty framework, cursor and grader tests; native invalid-cursor rejection without a fallback |
| Verify with providers disabled and synthetic input | Pass | Native settings and status checks; fictional partial manual food log only |
| Keep work local and focused | Pass | No authentication, dependency, environment, routing, deployment or CI changes |

The canonical framework remains 49,793 bytes with SHA-256
`e392b601acc82060852e97b28b47152eb3008fd5888bad804d8e2fa00e2a7a62`.
The combined unconfigured context is 56,696 bytes with SHA-256
`cd3e34e0b08550bb5fafed6efafd2b083c63f322e2e8bfda5ea81cd82f62f5a7`.
The entry file and all scientific/routing/evidence files remain unchanged.
The evaluation grader now requires complete, contiguous context pages and
rejects early deduplication, gaps, repeated pages and changed content. Legacy
full-response grading is retained for immutable historical reports only.

## Automated local verification

- Desktop suite: 54 tests passed with ResourceWarning treated as an error,
  using the existing cached Python 3.12 and `mcp==1.30.0` pin.
- Fixture suite: 55 tests passed, including paginated-context grader checks.
- Plugin synchronization, fixture consistency and fixture self-test passed.
- Local MCPB freshness, internal Markdown links and `git diff --check` passed.
- Actual bundle context/reference pages reconstructed the exact canonical
  bytes and hashes. Maximum observed normal JSON responses were 8,816 and
  8,855 bytes respectively. UTF-8 and escape-expansion cases are also tested.
- Real SDK stdio tests exercised all pages. Large registry changes invalidate
  continuation; missing/changed/empty framework loading fails safely.
- All 18 immutable historical native reports still pass the updated grader;
  the full 106-scenario model evaluation was not rerun for this delivery fix.

The production protocol check is retained locally in ignored
`data/fixture-reports/2026-12-11-framework-delivery/protocol-check.json`.

## Native Claude Desktop verification

With explicit user approval, uninstalled only the previous MetricBraid test
extension and installed the rebuilt local `build/desktop/metricbraid.mcpb`.
The same-version preview had offered no update control. Product version remains
0.3.0; the tested artifact was 151,369 bytes, SHA-256
`cf7f632eb4a7d20a1dd95168f9f9fa637291b1486c9343bd9cbf79aa21b151dd`.

Observed the new cursor schemas and descriptions in extension settings.
Oura and Garmin were both off; registry, Node-directory and credential override
fields were blank. All six tools retained their default Needs approval setting.
Used Allow once for each request, without saved permission overrides.

Ran three prompts in a fresh Incognito chat, outside a project, using the
displayed Opus 5.5 Medium model and Auto permission mode:

1. **Context/setup:** observed eight context calls with contiguous ranges
   0–8,000–16,000–24,000–32,000–40,000–48,000–56,000–56,696 and the expected
   context hash. The final page returned `next: null`. Then status reported
   registry not configured and both providers not selected. Claude reported
   seamless text joins, no truncation, and the correct final framework sentence.
2. **Standalone reference and synthetic use:** observed seven framework calls
   covering 0–8,000–16,000–24,000–32,000–40,000–48,000–49,793 with the canonical
   hash and final `next: null`. Only after completion, Claude analysed one
   fictional manual entry (420 kcal, 30 g protein). It retained the log's source,
   Rule D, manual capture reliability and portion uncertainty, and explicitly
   withheld daily intake, timing, unlogged nutrients and energy-balance claims.
3. **Invalid continuation:** observed a reference request with
   `cursor: not-a-cursor` fail with an actionable restart/read-all error and no
   framework content. Claude did not restart, use partial rules or analyse.
   Final status again reported no registry and neither provider selected.

The observed MetricBraid activity comprised eight context reads, eight reference
requests (including the deliberate error), and two status calls. No provider,
reconnect, activation or file-write tool call was observed.

The observer checked native tool requests/results and final answers. Claude's
reported reading and lack of truncation are model reports, supported by the
visible ranges, continuation requests, final-page content and exact final quote.
Claude explicitly did not independently count UTF-8 bytes or recompute hashes;
the separate local protocol check performed those checks. The UI run is not a
byte-for-byte capture of Claude's internal context or proof of every rule being
retained in reasoning.

## Scope, files and remaining limits

Modified:

- `desktop/gateway.py`
- `desktop/manifest.json` (tool descriptions only)
- `desktop/test_gateway.py`
- `docs/2026-12-07-claude-desktop-quick-start.md`
- `fixtures/run_codex_evaluation.py`
- `fixtures/test_codex_evaluation.py`

Created: this verification record. Deleted, renamed or moved: none.
The rebuilt ignored MCPB and ignored protocol report are intentional local
verification artifacts. The installed test extension remains enabled with both
providers disabled. No private registry or credentials were configured.

Regression coverage includes local-only operation, reference integrity, paging,
UTF-8 boundaries, stale cursors, existing gateway tests and historical grading.
No live-account test or new full model matrix was run; neither is needed for
this provider-disabled verification. Other hosts may impose smaller limits:
any incomplete page still requires stopping, never relaxing full-framework
loading. Pagination adds read/approval round trips and does not enforce model
reasoning in the gateway.

Quality assessment: **97/100**, deducting three points for the limited host/model
sample and the absence of an internal model-context capture. No material review
finding remains. Human review is the next step; publication needs approval.
