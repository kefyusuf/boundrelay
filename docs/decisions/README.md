# Decision Index

Accepted decisions are not edited to change their meaning. A later decision supersedes an earlier one and records the relationship explicitly.

| ID | Decision | Status | Date |
|---|---|---|---|
| [D-001](D-001-project-positioning.md) | Teach architecture selection and orchestration fundamentals, not framework syntax | Accepted | 2026-09-02 |
| [D-002](D-002-canonical-behavior-contract.md) | Language-neutral scenarios and behavioral contracts are canonical | Accepted | 2026-09-02 |
| [D-003](D-003-language-rollout.md) | Start with TypeScript and Python; add Go after contract stability | Accepted | 2026-09-02 |
| [D-004](D-004-lesson-centered-architecture.md) | Organize the repository by lessons, not languages | Accepted | 2026-09-02 |
| [D-005](D-005-teaching-method.md) | Use baseline → naive → failure → correction → evidence | Accepted | 2026-09-02 |
| [D-006](D-006-deterministic-offline-baseline.md) | Every lesson must run offline with a deterministic fake model | Accepted | 2026-09-02 |
| [D-007](D-007-common-trace-contract.md) | All implementations emit a shared JSONL event contract | Accepted | 2026-09-02 |
| [D-008](D-008-framework-policy.md) | Framework-free canonical core; frameworks remain optional mappings | Accepted | 2026-09-02 |
| [D-009](D-009-verification-and-parity.md) | Completion requires revision-bound evidence and behavioral parity | Accepted | 2026-09-02 |
| [D-010](D-010-initial-scope-boundary.md) | First implementation is M0 only | Accepted | 2026-09-02 |
| [D-011](D-011-project-name-and-family.md) | Use BoundRelay as the umbrella brand and `boundrelay` as the initial repository slug | Accepted | 2026-09-02 |
| [D-012](D-012-m1-bounded-single-agent-tool-loop.md) | Bound M1 to an offline read-only single-agent tool loop with hard budgets | Accepted | 2026-09-15 |
| [D-013](D-013-m2-typed-support-handoff-boundary.md) | Bound M2 to typed support handoff with deterministic confidence fallback and receivers | Accepted | 2026-09-30 |
| [D-014](D-014-m3-bounded-read-only-fanout-fanin.md) | Bound M3 to read-only fan-out/fan-in with explicit partial results and deterministic synthesis | Accepted | 2026-10-05 |
| [D-015](D-015-m4-durable-state-and-recovery.md) | Bound M4 to file-backed run state with fail-closed checkpoints, resume, cancellation, and replay | Accepted | 2026-11-01 |
| [D-016](D-016-m5-idempotent-approved-effects.md) | Bound M5 to approved, idempotent effects with audit records and an explicit UNKNOWN outcome | Accepted | 2026-11-02 |
| [D-017](D-017-m6-observability-evaluation-faults.md) | Bound M6 to deterministic attribution, golden trajectories, a regression evaluator, and a proven failure matrix | Accepted | 2026-11-03 |
| [D-018](D-018-m7-go-parity-stable-lessons.md) | Bound M7 to Go parity for the contract-stable showcase pair (M0 + M3) with zero dependencies | Accepted | 2026-11-04 |
| [D-019](D-019-m8-langgraph-m3-mapping.md) | Bound M8 to a single non-authoritative LangGraph mapping of M3 with dependency isolation | Accepted | 2026-11-05 |
| [D-020](D-020-v1-track-go-parity-and-mapping-set.md) | Record the v1.0 track's P4 (full Go parity, M7 authority extension to 38 keys) and P5 (four-mapping framework set) | Accepted | 2026-11-18 |
| [D-021](D-021-v1-baseline-scope-and-trace-source-compatibility.md) | Define the v1.0 baseline as six runtime lessons (00–05) + P1–P5, superseding the original 00–10 target; widen the trace `source` enum additively in 1.0 to admit `go` | Accepted | 2026-12-11 |
