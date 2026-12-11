# Production Checklist

Every claim below is linked to the gate and the concrete proof identifiers that prove it for the current revision; the linkage is enforced by `tools/contracts/test_v1_checklist.py`. The test rejects free-form or range proof references, duplicate claim IDs, unresolved identifiers, and proofs attached to a gate that does not execute them — a row passes only when every proof resolves *and* its owning gate is the listed gate or in its chain. Residual gaps — the things a real production deployment would still need beyond BoundRelay's offline, deterministic scope — are listed at the end and are deliberately not claimed as proven.

Proof reference convention (the `Proof ids` cell is a comma-separated list of tokens in exactly these forms; no prose, no ranges):

- `inv:<ID>` — an invariant from the owning lesson's `invariants.yaml` (`M0-I01` style for lessons 00–02, `M4-01` style for lessons 03–05). Owning gate: `scripts/verify_m<N>.py` for lesson `<N>`; a higher milestone gate covers it only through the verify chain (each `verify_m<N>.py` runs `verify_m<N-1>.py`).
- `fail:<ID>` — a row of `fixtures/failure-matrix.yaml`. Owning gate: `scripts/verify_m6.py`, whose chaos replay proves every matrix row live; milestone gates M6+ cover it through the chain.
- `probe:<dotted.path>` — an existing unittest class or method that acts as the probe. The test imports and resolves the dotted path, and the owning gate must actually execute that module (the owning-gate map lives in the linkage test).

`Gate` = the `scripts/verify_m*.py` authority (or, for the inspector probes, `.github/workflows/p5.yml`) whose PASSED evidence covers the claim.

## State

| ID | Claim | Gate | Proof ids |
|---|---|---|---|
| V1-S1 | Run state is a closed, schema-validated document with SHA-256 digest and atomic writes; truncated files never load | scripts/verify_m6.py | inv:M4-02, inv:M4-03, fail:M4-F3 |
| V1-S2 | Run state is the only recovery authority; user-facing history is never read back | scripts/verify_m4.py | inv:M4-01 |
| V1-S3 | State loading fails closed on version/schema/binding/digest mismatch with zero worker invocations | scripts/verify_m6.py | inv:M4-04, fail:M4-F3, fail:M4-F5 |
| V1-S4 | Cancellation is a domain outcome (result line, exit 0, no failure code) and remains resumable | scripts/verify_m6.py | inv:M4-11, inv:M4-12, fail:M4-F4 |

## Recovery

| ID | Claim | Gate | Proof ids |
|---|---|---|---|
| V1-R1 | A crash loses at most the in-flight step, never a recorded terminal (write-ahead checkpoints) | scripts/verify_m6.py | inv:M4-02, fail:M4-F1 |
| V1-R2 | Recorded outcomes are never re-executed on resume; in-flight re-executes exactly once | scripts/verify_m6.py | inv:M4-05, inv:M4-06, inv:M4-07, fail:M4-F1, fail:M4-F2 |
| V1-R3 | Replay seeds a new run from a validated checkpoint and never mutates the source | scripts/verify_m4.py | inv:M4-14 |
| V1-R4 | An unprovable side effect keeps the run UNKNOWN — never flattened into success or failure | scripts/verify_m6.py | inv:M5-10, inv:M5-11, fail:M5-F3 |

## Side effects

| ID | Claim | Gate | Proof ids |
|---|---|---|---|
| V1-E1 | Effects are submitted at most once per deterministic idempotency key; duplicates adopt the original outcome | scripts/verify_m6.py | inv:M5-01, inv:M5-02, inv:M5-12, fail:M5-F4 |
| V1-E2 | The submit→confirm window is the only unsafe window, guarded by a write-ahead submit marker | scripts/verify_m6.py | inv:M5-06, inv:M5-07, fail:M5-F2 |
| V1-E3 | A submit-window crash resolves by key lookup without re-submission (reconciled) | scripts/verify_m6.py | inv:M5-08, inv:M5-09, fail:M5-F2 |
| V1-E4 | Audit is append-only and never consulted for recovery decisions | scripts/verify_m5.py | inv:M5-13 |

## Permissions

| ID | Claim | Gate | Proof ids |
|---|---|---|---|
| V1-P1 | No effect submission without a granted approval bound to (operation, order, payload digest) | scripts/verify_m6.py | inv:M5-03, fail:M5-F1 |
| V1-P2 | Approval rejection terminates with zero submissions and an audit record | scripts/verify_m6.py | inv:M5-04, fail:M5-F1 |
| V1-P3 | Irreversible actions are gated before execution, not reconciled after | scripts/verify_m5.py | inv:M5-03, inv:M5-07 |

## Observability

| ID | Claim | Gate | Proof ids |
|---|---|---|---|
| V1-O1 | Every canonical case's event surface matches its declared contract (fail-closed audit) | scripts/verify_m6.py | probe:tools.contracts.test_m6_contracts.M6EventSurfaceAuditTests.test_event_surface_audit |
| V1-O2 | Deterministic attribution (clock-injected latency, fixture-priced cost, attempt reconciliation) on every run result | scripts/verify_m6.py | probe:tools.contracts.test_m6_contracts.M6AttributionContractTests.test_attribution_schema_and_tables, probe:tools.contracts.test_m6_contracts.M6EventSurfaceAuditTests.test_result_schemas_embed_the_canonical_attribution_block |
| V1-O3 | Golden trajectories pin behavior for all cases; three languages where ported | scripts/verify_m7.py | probe:tools.parity.test_m6_evaluation.M7LanguageExtensionTests.test_all_scenarios_run_three_language |
| V1-O4 | Shared JSONL traces are schema-valid raw envelopes for every supported source and normalized for cross-language comparison | scripts/verify_m6.py | probe:tools.contracts.test_m6_contracts.M6EventSurfaceAuditTests.test_event_surface_audit, probe:tools.parity.test_trace_contract.RawEventSchemaTests |
| V1-O5 | Traces are inspectable via the offline trace inspector, which fails closed on contract violations | .github/workflows/p5.yml | probe:tools.parity.test_v1_inspector.InspectorCliTests |

## Evaluation

| ID | Claim | Gate | Proof ids |
|---|---|---|---|
| V1-V1 | An independent evaluator compares every case against goldens and fails closed on divergence | scripts/verify_m6.py | probe:tools.parity.test_m6_evaluation.M6EvaluationSafetyTests |
| V1-V2 | Every declared failure class is proven live (chaos replay) with stable identifiers | scripts/verify_m6.py | fail:M0-F1, fail:M1-F1, fail:M1-F2, fail:M1-F3, fail:M1-F4, fail:M2-F1, fail:M2-F2, fail:M2-F3, fail:M3-F1, fail:M3-F2, fail:M3-F3, fail:M3-F4, fail:M4-F1, fail:M4-F2, fail:M4-F3, fail:M4-F4, fail:M4-F5, fail:M5-F1, fail:M5-F2, fail:M5-F3, fail:M5-F4 |
| V1-V3 | Regressions are reviewable as diffs (goldens regenerate only via a reviewed command) | scripts/verify_m6.py | probe:tools.parity.test_m6_evaluation.M6EvaluationSafetyTests.test_regenerate_refuses_behavior_bearing_changes, probe:tools.parity.test_m6_evaluation.M6EvaluationSafetyTests.test_regenerate_tolerates_harness_only_changes |

## Cost controls

| ID | Claim | Gate | Proof ids |
|---|---|---|---|
| V1-C1 | Per-step cost and latency are attributed deterministically from fixture tables; totals equal the sum | scripts/verify_m6.py | probe:tools.contracts.test_m6_contracts.M6AttributionContractTests.test_attribution_schema_and_tables, probe:tools.parity.test_m6_evaluation.M6EvaluationSafetyTests.test_attribution_totals_drift_is_a_tooling_error |
| V1-C2 | Model-step and token budgets are hard limits that fail closed | scripts/verify_m1.py | inv:M1-I08, inv:M1-I09 |
| V1-C3 | Cost visibility is offline and deterministic; no real-cost APIs are claimed | scripts/verify_m6.py | probe:tools.contracts.test_m6_contracts.M6AttributionContractTests.test_attribution_schema_and_tables |

## Residual gaps (deliberately unproven in this scope)

- Multi-process coordination, distributed locking, and real storage engines (single-run, file-backed only).
- Real providers and real cost APIs (D-006 keeps every lesson offline with deterministic fakes).
- Network-level retries and timeouts (deferred with M5's exclusions; scripted controls only).
- Go parity beyond the shipped lessons and framework mappings beyond the shipped set (LangGraph×M3 under M8 plus the four P5 mappings, per D-020): unmapped lesson/framework combinations are not claimed.
- Human-in-the-loop approval services (the approver is a scripted fixture decision).
- Hosted trace inspection (the inspector renders a local, self-contained HTML file only).
