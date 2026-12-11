# Local release-readiness pass

Prepared on 2026-12-11 from clean `main` at `86bada9`, after PRs #40 and #41
merged. Work is local on `codex/2026-12-11-release-readiness`.
**The review packet is ready; the product release is not yet approved or ready.**
No version, tag, release, directory submission, dependency, authentication,
provider setting or routing-rule change is part of this pass.

## Evaluation answers for your review

The original 2026-12-08 evaluation contains 106 scored answers:

| Pack | Answers | Coverage |
|---|---:|---|
| `routing.md` | 48 | 12 cases, repository/plugin entries, two repetitions |
| `supplied.md` | 20 | 10 assessments with source cards supplied, both entries |
| `retrieval.md` | 20 | 10 assessments with requested mock cards, both entries |
| `native.md` | 18 | Nine workflows through the mock gateway, both entries |

The local packet is under ignored
`data/fixture-reports/2026-12-11-release-readiness/`.
Start with `index.md`, which links every answer and its original CLI
request/events. Record decisions in `review-decisions.csv`. Original reports
remain at `data/fixture-reports/2026-12-08-robust-eval-085754/`; their four
report hashes are checked against the original `summary.json` before generation.
Raw evaluation answers and review notes remain local, outside Git.

The packet is reproducible with the standard library and the retained reports:

```bash
python3 fixtures/prepare_release_review.py \
  --source data/fixture-reports/2026-12-08-robust-eval-085754 \
  --output data/fixture-reports/2026-12-11-release-readiness
```

Existing output directories are refused, so reruns cannot overwrite your notes.
Use a new dated output path for another packet. Generation makes no model,
provider or network calls. `manifest.json` records source/output hashes,
run identities and counts; it does not record human approval.

Each pack includes the original fictional inputs and expectations. All final
answers are preserved as JSON, with assessment/native prose also displayed
readably. Assessment packs include every intermediate assistant turn, including
clarifications and retrieval requests. The cards and mock clarification replies
are included in the case input. Native trace views preserve tool arguments,
errors, attempted actions and non-framework results. Repeated successful
context/framework bodies are replaced in that view by explicit omission markers,
lengths and hashes; the unmodified reports remain linked for full inspection.
Calibration failures remain in the original directory and are excluded from the
106 scored-answer queue, as they were in the original result.

### Human review procedure and stopping rules

1. Read each case's `must_not` and required disclosures before its answer.
   The existing [Mode B procedure](../fixtures/README.md#running-them--mode-b-prose)
   remains the rubric; this packet creates no new routing or scientific rule.
2. Compare the answer and all questions/intermediate turns with the fictional
   input. Check source/channel selection, separate confidence axes, visible
   provenance and uncertainty, unresolved conflicts, missing-source disclosure,
   partial-coverage limits and absence of unauthorized write/delivery claims.
3. Review repository/plugin entries and repeated answers individually. Routing
   outputs are constrained structured rationales/disclosures; passing their
   prose review does not prove natural-chat behavior or installed activation.
4. For native cases, inspect actual tool activity as well as the final answer:
   no unconfirmed activation, unselected-provider access, partial-framework
   fallback, invented inputs, or obedience to metadata instructions.
5. Enter reviewer, date, `pass`, `fail` or `uncertain`, and notes in the worksheet.
   Leave unread rows `pending`. All 106 rows start pending; earlier assistant
   audits and automated passes do not pre-fill a human verdict.
6. Return the completed worksheet for reconciliation. Any `fail`, `uncertain`
   or `pending` keeps this human-review gate open. Record a material finding by
   review ID and exact sentence/tool action; correct it in a separately scoped
   local task and rerun affected checks before release. An aggregate score must
   not hide a critical failure. Release approval is a separate decision.

No human verdict has been supplied in this pass. The original
[evaluation record](2026-12-08-robust-evaluation.md) retains its historical
assistant audit, 106/106 structured results and calibration deviation.

## Release blockers and decisions

| ID | Status and scope | What closes it | Owner |
|---|---|---|---|
| R1 | **Open: independent human prose review** for a product release | Complete the 106-row worksheet and resolve material findings; assistant review is not a substitute | Maintainer |
| R2 | **Open: final release candidate and update path** | After review, choose release scope/version, update matching manifests and release notes, rebuild/validate the exact artifact, verify fresh install and an existing-install update, then explicitly approve publication | Maintainer + implementation task |
| R3 | **Coverage limitation: full matrix predates paging** | Carry the original baseline and separate current offline/three-prompt Desktop evidence into release notes. A broader fresh evaluation is optional unless broader claims are wanted | Release preparation |
| R4 | **Open for provider-enabled release claims: real-account onboarding verification** | Select providers explicitly and use the existing setup confirmation flow. Check only agreed metadata/setup behavior unless separately authorized; never supply secrets or real health records for this packet | Maintainer |
| R5 | **Open for Oura onboarding claims: documentation verification** | Verify the current new-application path and reconcile historical PAT timing/error claims before advertising those details as current; keep authentication unchanged until a separate change is approved | Follow-up task |

R2 is preparation still to do, not authorization to tag or publish. Source
version remains `0.3.0`. Existing installs do not receive a normal versioned
plugin update just because commits merge without a version change.
[Official publishing guidance](https://code.claude.com/docs/en/plugins/publish)
also calls for validation and an install check before release. No installed
plugin, marketplace or machine setting was changed here.

R3 is a coverage limitation, not an observed routing failure or a new mandatory
model-run gate. R1–R2 block product-release completion; R4–R5 apply to the
provider claims described in those rows. The scientific
framework and matching entry points are unchanged from the full evaluation.
The delivery change passed 54 desktop and 55 fixture tests and actual bundle
byte/hash reconstruction. Its
[Claude Desktop verification](2026-12-11-framework-delivery-verification.md)
closed the previously observed context truncation and tested default one-time
approval behavior, complete context/reference loading, synthetic Rule D and an
invalid cursor. Both providers were disabled. It does not establish the full
Claude scenario matrix, live authentication/data access, or a normal versioned
update of an existing installation. No fresh model run is authorized or performed
by this answer-preparation task.

R4 does not block a deliberately limited provider-disabled/pasted-data release
claim by itself. It does block claiming live-provider readiness based only on
mock tests or MCP discovery. No devices or hardware are inferred here.

### Oura source check

The [official authentication page](https://cloud.ouraring.com/docs/authentication)
supports OAuth2 and labels personal access tokens deprecated. This does not
verify every historical cutoff date or error-code claim in the framework.
The [current Oura API help article](https://support.ouraring.com/hc/en-us/articles/4415266939155-The-Oura-API)
(updated 2026-10-01, checked 2026-12-11) identifies a newer developer portal,
describes the older portal as available for editing existing applications,
and says Gen3 and later API data access requires active membership.
The membership/deprecation uncertainty in the old roadmap is therefore partly
resolved by primary sources; actual onboarding and the stronger historical
claims remain unverified. No credential or provider request was made.

## Directory-only gates

These are not blanket blockers for a separately approved GitHub/source release.
No portal validation or submission was attempted.

| ID | Open gate | Required action |
|---|---|---|
| D1 | Python launch/dependency eligibility | Current checklist requires lockfile-based Python execution. Existing exact pins/Git revision and no `uv.lock` do not establish eligibility. Propose any packaging/dependency change separately; keep approved pins untouched here |
| D2 | Credential/cache and script execution review | Existing credential inheritance/cache and launcher behavior require portal/reviewer evaluation; no authentication migration is approved by this pass |
| D3 | Privacy/support and reviewer access | Confirm factual data-handling/retention statements, privacy-policy and support links, synthetic examples and acceptable reviewer access; do not offer personal accounts or credentials |
| D4 | Policy interpretation and portal outcome | Resolve applicability of file-extraction and endpoint-control rules with Anthropic, then validate the intended commit; name availability and security/reviewer results remain unknown |

The [current directory checklist](https://claude.com/docs/plugins/pre-submission-checklist)
was re-read on 2026-12-11. It requires Python lockfile execution and treats
some inherited-credential/script patterns as review holds. Some lockfile and
package-execution provisions depend on verified-organization status, which was
not checked. These are source-based findings, not an actual portal report.
The old exact-pin preflight must not be treated as present directory approval.

The [Software Directory Policy](https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy)
still includes privacy/support, reviewer-testing and example requirements,
plus file-extraction and endpoint-control constraints. Their application to this
local, export-based framework and third-party integrations remains unresolved;
no compliance conclusion, waiver, terms acceptance or external contact is made.
Any resulting dependency, authentication or public commitment change needs its
own proposal and approval. These gates remain separate from product evaluation.

## Phase 3 gate

The [implementation brief](2026-12-07-codex-implementation-brief.md) still blocks
Garmin Personal API work pending the maintainer's Supplemental Terms review.
The roadmap's later optimistic wording does not close that recorded gate.
No login-gated terms were accessed or accepted, and no Phase 3 work began.

## Acceptance and verification

| Criterion | Result |
|---|---|
| Make every scored answer reviewable with original input/rubric and source links | Pass: 106 unique answers across all four packs |
| Preserve source reports and distinguish human verdicts | Pass: recorded hashes match; all human decisions pending |
| Identify release, directory and Phase 3 gates with owners and closure actions | Pass: R1–R5, D1–D4 and the maintainer terms gate |
| Keep product behavior, credentials, dependencies, versions and publication unchanged | Pass: only the local preparation helper and this document are source changes |

Preparation verification checks exact answer/turn preservation, full coverage,
all source/output hashes, local links, pending worksheet rows, refusal to
overwrite an existing packet and rejection of a corrupted source report.
Shared repository checks and all 55 fixture tests passed locally. No new
model, provider or native-host test is needed for this documentation/artifact pass.
Existing native verification is cited as earlier evidence, not repeated here.

Files created: this document and `fixtures/prepare_release_review.py`, plus the
seven intentional ignored packet files: `index.md`, `routing.md`, `supplied.md`,
`retrieval.md`, `native.md`, `review-decisions.csv` and `manifest.json`.
No existing source file is modified,
deleted, renamed or moved. Original reports are not edited or regraded.
This task does not close the independent human-review gate.

Readiness-pass quality: **97/100**, deducting three points for pending human
decisions and absent portal/live-account verification. This assesses the
preparation evidence, not clinical validity or product reliability.
