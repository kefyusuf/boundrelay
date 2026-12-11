# D-021 — v1.0 Baseline Scope (Six Runtime Lessons) and Trace-Source Compatibility

- **Status:** Accepted
- **Date:** 2026-12-11

## Context

The ROADMAP's original v1.0 exit criteria included "Lessons 00–10 complete in TypeScript and Python", while the delivered and certified curriculum is the six runtime lessons 00–05 (M0–M5) plus the cross-cutting/plumbing packages M6 (observability, evaluation, fault injection), M7 (Go parity), M8 (LangGraph mapping) and the v1.0 track P1–P5 (production checklist, trace inspector, fault-injection labs, remaining Go ports, framework mapping set; D-020). No foundation document ever specified lessons 06–10: the 00–10 figure was an aspiration in the exit-criteria list, not a designed curriculum. The roadmap therefore claimed an exit boundary the tree never defined, and issue #49 required an explicit owner decision rather than a silent redefinition. Separately, issue #46 found that the canonical event schema still restricted `source` to `typescript`/`python` although D-018/D-020 require Go traces to carry `source: "go"` in the same 1.0 envelope.

## Decision

**1. The v1.0 baseline is six runtime lessons.** Lessons 00–05 in TypeScript and Python, with Go parity for the stable lessons (all 38 canonical case keys, D-020), offline deterministic mode for every lesson, the shared trace inspector, the fault-injection labs, cross-language parity CI, the production checklist, and the framework mapping set constitute the v1.0 baseline. The original "lessons 00–10" exit criterion is superseded: five additional standalone lessons are **deferred**, not built and not silently absorbed. Their would-be cross-cutting objectives were absorbed by named packages — production readiness → P1 checklist, observability tooling → P2 inspector + M6, fault-injection pedagogy → P3 labs + the M6 failure matrix, additional languages/frameworks → P4/P5 + M8 — so no objective is lost, but no lesson-shaped artifact exists for 06–10. Building any of them later requires its own design document and milestone decision; extracting a general runtime to serve hypothetical lessons remains out of scope (D-001, D-004, D-008).

Status of the baseline is stated in four distinct layers, never conflated:

- **Implemented:** lessons 00–05, M6–M8, and P1–P5 are implemented on main.
- **Certified (per revision):** the M8→M0 authority chain (`scripts/verify_m8.py`) plus the separate P5 workflow suites certify the checked-out revision; this is revision-bound CI evidence, not a release.
- **Learner acceptance:** pending — no independent learner walkthrough has been recorded yet (tracked in issue #50; adoption is not claimed without evidence).
- **Released:** no version tag or release artifact exists yet; defining the auditable release evidence set is issue #50.

**2. Trace `source` enum widened additively within schema_version 1.0.** `contracts/events/run-event.schema.json` now admits `typescript`, `python`, and `go` (issue #46). The envelope version stays `1.0` because no field, type, or semantic changed — only the closed source domain grew to match the emitters D-018/D-020 already standardized. Existing TypeScript/Python emitters, normalized traces, and goldens are unaffected (source is a volatile field in normalization). Readers must reject sources outside the closed set; the M6/M7 evaluator now validates raw envelopes for every language before normalization so a contract violation cannot be hidden by normalization, with negative controls for unknown sources and malformed envelopes.

## Consequences

- ROADMAP's v1.0 exit criteria are rewritten to the baseline above; README's status section points at this decision. The superseded 00–10 target remains visible in git history and in this record, per the decision-index rule that accepted decisions are superseded explicitly, never edited.
- v1.0 may be described as an implemented, per-revision-certified baseline; it may not be described as learner-accepted or released until issue #50's evidence gate closes.
- Older strict readers that only accept `typescript`/`python` will reject Go traces — that is the intended fail-closed behavior, and the schema description records the widening so consumers upgrade the schema, not the envelope version.

## Acceptance gate

The owner approved the six-lesson v1.0 baseline, the Apache-2.0 license, and the strict-inspector direction on 2026-12-11; this decision records that approval alongside the #46 compatibility decision.
