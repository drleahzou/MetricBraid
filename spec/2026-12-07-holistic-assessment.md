# Proportional assessment checklist

This is a working checklist in conversation, separate from the
[routed observation](routed-observation.md). It is not a schema, new confidence
axis, persistent profile or requirement to print the agent's working notes.

## Choose the depth

| Request | Required work |
|---|---|
| Factual lookup: “What distance did I record yesterday?” | Retrieve that window, route/deduplicate, state source and material limits. Stop. |
| Interpretation: “How is my training going?” | Identify the decision, retrieve relevant history and context, establish baseline, explain uncertainty. |
| Forecast: “What could I run?” | Interpretation plus demonstrated performance, model assumptions, horizon and scenarios. |
| Plan: “Prepare me for this race.” | Assessment plus constraints, individual sessions and validation. |
| Publication: “Put this agreed plan on my calendar.” | Validate the plan plus the publication preflight below. A plan request alone does not authorise writes. |

## Retrieve before asking the user to do the retrieval

1. Read the user's device declarations and known defects. Identify the decision,
   relevant dates and required precision. Discover relevant capabilities across
   **all configured integrations**, including activity detail, scheduled
   workouts, workout libraries and providers, rather than relying on a single
   tool name. Capabilities locate information; brands never decide authority.
2. Make a compact retrieval plan: question → capability/source → window →
   detail needed. Bound it to the decision; avoid indiscriminate health-data
   collection and full tool/payload dumps. Include relevant supplied exports.
3. Keep a coverage ledger: source/capability, requested and returned dates,
   timezone, retrieval time/latest observation, pagination cursor or completion,
   summary/detail level, unavailable/defective fields and material omissions.
   Follow pages to the required boundary; an empty page, truncated response,
   stale cache or missing permission is not proof of no activity or no plan.
   Distinguish not yet queried from unavailable: query relevant discovered
   capabilities before reporting missing context or asking the user for it.
4. Retrieve detail selectively when classification, effort, times, splits or
   plan origin cannot be established from summaries. Stop when the decision has
   sufficient coverage, or disclose the bounded limitation. Never invent a
   missing observation. Tell the user about unavailable configured sources
   **before** interpreting; explain what remains possible using partial data.
5. Apply existing routing, channel arbitration, deduplication and provenance.
   Withhold defect-covered claims. A source outage must not silently change
   authority. Single-device assessments are valid with their evidence limits.

## Establish context once

Maintain a compact conversation record with separate entries for **confirmed
user facts**, **sourced observations** (including dates), **assumptions**,
**constraints** and **prior decisions**. Refresh stale facts when material;
do not silently treat prior-session observations as current or write a health
profile to disk by default.

After checking sources, ask **one concise bundle** of only the unknowns that
could materially change the recommendation: current recovery/limitations,
unexplained gaps, available days, competing sports, existing coaching and
travel. Do not ask again for known facts or ask the user to locate data the
connected sources can supply. Continue independent analysis while awaiting
answers; leave dependent recommendations conditional until answered.

Symptoms and limitations are constraints, even when a readiness score is high.
Do not infer illness, injury or full recovery from a training gap or score.
Retain the existing medical boundary; consumer metrics cannot diagnose.

## Validate the assessment

- State the baseline window, coverage and why it represents this decision.
  Separate recent change from established tolerance; one strong week is not
  proof of sustainable training. The passive-signal baseline parameters in the
  core spec are not a running progression rule or a race uncertainty interval.
- Distinguish **observations** (sourced), **assumptions** (unconfirmed),
  **calculations** (inputs, units and method), **judgment** (why a course of
  action fits), and **uncertainty** (what could change it). Keep this compact.
- Grade each measurement's intended use against applicable validation. Keep
  the existing two confidence axes; do not turn assessment completeness into
  measurement confidence or assign a universal score to a whole plan.
- For important recommendations, name supporting evidence, its applicability
  to this person/conditions and where coaching judgment begins. Use
  [claim-appropriate evidence](../evidence/2026-12-07-running-guidance.md).
  An agent without working browsing cannot claim to have checked current
  research or race information; use verified local material within its scope,
  name stale/unverified points, and keep dependent conclusions provisional.

## Publication preflight — only when explicitly requested

1. Confirm the agreed plan version, target calendar/provider, date range,
   timezone and scope of write authorisation. Read existing entries for the
   whole affected range, including relevant recurring entries and workouts.
2. Compare date/time, session identity and any provider IDs against existing
   entries. Reuse read-back IDs for retries; avoid duplicates even after a
   partial failure. Do not overwrite/delete/move unrelated or existing work
   without user-authorised conflict handling. Report conflicts and wait when
   that policy is missing; offer a concrete resolution for approval.
3. Check provider support for structured repeats, timed/distance steps,
   recoveries, pace targets, timezone handling and updates. Show any lossy
   conversion and obtain agreement before publishing a materially different
   workout. Do not promise support that has not been verified in current docs.
4. Write only the authorised entries, record IDs/results in conversation,
   and read back dates and workout steps. Reconcile failed/partial writes
   before retrying. Report actual success and failures separately.
5. A calendar entry is not proof of a structured workout, delivery to a watch
   or watch sync. State what was verified and any remaining app/device sync
   step or provider limitation. Never claim watch delivery without evidence.
