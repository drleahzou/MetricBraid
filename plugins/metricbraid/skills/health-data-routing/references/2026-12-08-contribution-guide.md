# Contributing device evidence

Use this guide with the [device dossier template](devices/TEMPLATE.md).
It makes the existing [source-quality bar](README.md#source-quality-bar)
reviewable; it adds no validation, confidence grade or source-selection rule.
A device needs no dossier to be used. A dossier supports only the measurement
claims its evidence actually covers, for the tested device and intended use.
These steps require a full MetricBraid repository checkout. Installed plugin
references are generated reading copies, not the place to author a proposal.

## Prepare one focused contribution

1. Start from a clean checkout on a local task branch from `main`. Check for
   an existing dossier under `evidence/devices/`; propose a focused addition
   there rather than creating a duplicate. For a new device, copy
   `devices/TEMPLATE.md` to a descriptive device filename in that directory.
2. Read the full primary source before proposing an accuracy claim. Record
   the date read, a stable citation/link, and the table, figure or passage
   supporting each finding. Paraphrase findings with their units and limits.
3. Complete the template's source records and claim table. Keep the proposal
   explicitly pending maintainer review; qualifying methodology alone does
   not make a contribution accepted repository evidence.
4. State what the evidence permits, what it does **not** establish, and which
   signals remain uncited. Explain the proposed per-metric confidence using
   the [observation contract](routed-observation.md). Do not fill gaps
   with another device's results or infer performance from capabilities.
5. Review the checklist below, regenerate plugin mirrors, and run local
   checks. Publish only when authorized and ready for review. A maintainer
   reviews the source and proposed interpretation before acceptance.

Keep changes about one clear evidence question. Leave actual device settings,
tiebreaks, monitor declarations, authentication and integrations unchanged.
Existing commented presets in `devices.yaml` are inactive examples; copying
one is not a declaration of what somebody owns or wears. A preset or routing
change belongs in a separately scoped proposal, not inside a dossier update.

Do not commit credentials, serial numbers, personal exports, raw account
payloads or private health screenshots. Published study results and methods
are evidence; a contributor's private sensor history is not an independent
validation study.

## Separate source handling from measurement confidence

These are review-process descriptions, not new observation-schema statuses.
Use the existing measurement-confidence vocabulary only for an explicitly
supported metric and use: `high`, `moderate`, `low`, `unvalidated`, `unusable`.
`unvalidated` means applicable validation is missing; it does not establish
known error or make the device ineligible for capability-based routing.

| Material available | How to record it | What it permits |
|---|---|---|
| Full-text peer-reviewed validation against a clinical reference, or an independent tester with published reference-device methodology | Propose findings in the validation table, with applicability, conflicts and limitations | Maintainer review of the proposed measurement interpretation; no automatic grade or routing change |
| Full-text manufacturer-led research with a reference-device protocol | Separate reviewed-candidate section, with methods, conflicts and limitations | Recording a candidate; it does not meet the independent-validation bar by itself |
| Abstract/search summary only, or unavailable full text | Separate pending-full-text section; say exactly what was and was not read | A review lead, with no accepted accuracy claim or confidence upgrade |
| Vendor marketing, spec sheets, press coverage or uncited recollection | Exclude as accuracy evidence | No validation claim |

The source-quality order remains clinical-reference peer review first, then
independent testers with published reference-device methods. Record funding,
employment, affiliate revenue and supplied hardware/data where reported; say
when a disclosure was not reported. Distinguish hardware provision from
manufacturer-led research rather than hiding either behind “independent.”

For every source, capture the exact model/generation and firmware/algorithm
version when reported, sample and number of observations, population, sensor
placement, reference device, protocol and conditions. Distinguish participants
from nights, sessions or epochs. Report the statistic the study actually used,
its units and uncertainty if given. Do not turn correlation into an error
bound or a small tester example into a population estimate. Mark omitted
details as not reported rather than guessing them.

## Reviewer checklist

- [ ] Each proposed accuracy finding is traceable to a full primary source,
      date read and specific locator; inaccessible or abstract-only material
      stays visibly pending.
- [ ] The source meets the stated methodology tier. Manufacturer-led
      candidates and excluded marketing have not entered accepted validation.
- [ ] Model/generation, firmware when reported, metric, intended use,
      population, sample counts, placement, conditions and reference standard
      are explicit, with missing details named.
- [ ] Quantitative findings retain their actual statistic, units, denominator
      and reported uncertainty. Limitations and conflicts of interest are
      visible alongside the finding.
- [ ] Each proposed measurement grade uses the existing vocabulary and is
      justified per metric/use. No device-wide grade, cross-generation
      transfer, borrowed device error, or preference-based confidence upgrade
      has been introduced.
- [ ] “What this evidence does NOT establish” and uncited signals are filled
      in, including unsupported comparisons or regimes. Conflicting findings
      and methodological critiques remain visible.
- [ ] The dossier changes no governing source, capability hierarchy, channel
      rule, deduplication behavior, user registry or monitor declaration.
- [ ] The source dossier, evidence index and proposed review outcome agree.
      Accepted findings or a review concluding “no change” are recorded in
      `evidence/CHANGELOG.md`; a routing edit requires a separate explicit
      proposal and maintainer decision.
- [ ] Only canonical files were hand-edited; plugin copies were generated.
      The diff contains no credentials, personal observations or unrelated
      configuration changes, and local checks passed.

## Local verification and publication

Run from the repository root after editing canonical files:

```bash
python3 scripts/sync_plugin.py
python3 scripts/sync_plugin.py --check
python3 fixtures/check_fixtures.py
python3 fixtures/run_fixtures.py --self-test
```

Also run the internal Markdown-link check in
[the checks workflow](https://github.com/drleahzou/MetricBraid/blob/main/.github/workflows/checks.yml). If Claude Code is
already installed, `claude plugin validate ./plugins/metricbraid --strict`
checks the packaged metadata. No model or provider calls are required for
these local checks. Do not install dependencies just to prepare a dossier.

These checks validate structure, vocabulary and packaging. They do **not**
read the paper, establish measurement accuracy or replace source review.
Keep the work local through review and correction. When publication is
authorized, use one focused PR with source locators, proposed interpretation,
limitations, local check results and the maintainer decision still required.
CI is structural; it does not approve scientific claims.
