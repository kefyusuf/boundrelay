# Current Delivery Scope

## Active phase

v1.0 track (P1–P5) implemented on top of certified M0–M8; the milestone chain stays revision-verifiable via `python scripts/verify_m8.py`, and the P5 mapping suites run per `mappings/README.md` with CI wiring in `.github/workflows/p5.yml`.

Accepted scope: D-019 for M8 and [D-020](../../docs/decisions/D-020-v1-track-go-parity-and-mapping-set.md) for the P4/P5 record (owner-approved 2026-11-18). The v1.0 track shipped as single reviewed PRs (#32–#42): P1 production checklist + executable linkage test, P2 trace inspector, P3 fault-injection labs, P4 Go runtimes for M1/M2/M4/M5 with the M7 authority extended to all 38 case keys three-language, and P5 the four-mapping framework set (OpenAI Agents SDK×M1, Google ADK×M2, Mastra×M3 (TS), Eino×M3 (Go)) under D-008 isolation. Certification, review, CI, merge and release are separate observed states; inspect candidate evidence rather than inferring success from this scope record.

Post-baseline governance (2026-12-11, PRs #51/#54/#66/#83–#86): [D-021](../../docs/decisions/D-021-v1-baseline-scope-and-trace-source-compatibility.md) defines the v1.0 baseline as the six runtime lessons (00–05) + M6–M8 + P1–P5, superseding the original lessons 00–10 target (06–10 deferred, never specified); issues #46–#50 closed — canonical event schema admits Go `source` (additive in 1.0) with pre-normalization raw validation in the evaluator, the trace inspector is a strict envelope validator, the production checklist uses an enforced `inv:`/`fail:`/`probe:` convention, and [docs/release-evidence.md](../../docs/release-evidence.md) defines the same-revision release evidence set with learner acceptance explicitly PENDING and no version tag/release yet. Repository standards now include the Apache-2.0 LICENSE, SECURITY.md/CONTRIBUTING.md, SHA-pinned GitHub Actions with a CI hygiene check, a ruff quality gate, branch protection on main (required: verify-m0…m8, verify-p5, ruff, workflow-hygiene), and a Dependabot policy that never auto-bumps the exact-pinned framework SDKs, the setuptools build floor, or node-tooling majors (@types/node, vitest, typescript) (library minor/patch and transitive security updates still flow).

## Preserved M2 boundary

M2 adds exactly five offline support-handoff cases in TypeScript and Python, a fixed confidence threshold of 0.80, a typed sender-intent/receiver-input boundary, three deterministic receivers, and context-loss/unavailable-receiver rejection without dispatch or retry. Receiver input contains only ticket_id and request_text. M0 and M1 remain regression authorities.

## Next milestone design

The owner accepted [the written M8 LangGraph mapping design](../../docs/superpowers/specs/2026-11-05-m8-framework-mapping-design.md), D-019, and the [implementation plan](../../docs/superpowers/plans/2026-11-05-m8-langgraph-m3.md) on 2026-11-05, selecting Native execution. Rulings recorded in the plan ledger: Ruling 7 — the corrected graph's bounded wrapper enforces canonical-priority slot admission plus completion-order release gates (mirroring M3's executor + ScriptedWorkers pair) rather than a bare semaphore, making peak_concurrency deterministic; the fake-model turns live in the mapping as test-pinned literals. The complete authority must be rerun on every changed candidate. With M8, all planned milestones (M0–M8) are complete, and the v1.0 exit criteria shipped through packages P1–P5 (PRs #32–#42), recorded in D-020.

## Verification authority

- Local gate: `python scripts/verify_m8.py` (runs M7, which runs M6→M0)
- CI workflow: `.github/workflows/m8.yml`
- P5 suites: `tools/contracts/test_p5*_contracts.py` + the per-mapping unittest/vitest/go-test suites (see `mappings/README.md`); CI workflow: `.github/workflows/p5.yml`
- Runtime floor: Node.js 24, Python 3.14, Go >= 1.25, LangGraph 1.2.20 (pinned)
- CI artifact: `m8-verification-<revision>`
- Evidence root: `.boundrelay/m8/`

M8 captures the candidate revision before the regression chain and rechecks clean worktree plus unchanged HEAD before publishing evidence: the 38-test mapping suite, isolation scan, canonical-tree snapshot validation, and probe identities. It requires lower PASSED proofs on the same revision. Generated evidence remains ignored. Run the gate again after any affected change; a status description is not certification evidence.

## Preserved M0 baseline

The gate requires a clean Git worktree and binds its evidence to the checked-out revision. It captures the starting revision, reruns the clean-worktree check immediately before publishing PASSED evidence, and refuses certification if `HEAD` moved during verification. Each passing record includes `scenario_id`, revision, runtime versions, verification command, seven requested case/mode combinations, and fourteen language-specific traces. Any affected implementation, contract, fixture, dependency, test, verifier, or workflow change makes earlier evidence stale and requires a fresh run.

## Completed controls

- canonical route order and support-triage scenario validation;
- exactly one canonical success fixture for each `billing`, `technical`, and `general` route plus one invalid-route failure fixture;
- deterministic baseline and bounded scripted-model decision;
- complete decision-schema validation before dispatch;
- non-finite and oversized Python confidence rejection without unsafe numeric conversion;
- strict JSON event serialization without `NaN` or infinity literals;
- oversized Python integers canonicalized before event storage so traces remain serializable;
- lone-surrogate code points remain writable as escaped JSON during UTF-8 trace output;
- JSONL verification rejects non-standard `NaN`, `Infinity`, and `-Infinity` constants;
- JSONL records are split only on LF, preserving U+0085/U+2028/U+2029 inside JSON strings while still rejecting blank physical records;
- invalid-route fail-closed behavior with no specialist invocation;
- successful runs prove one actual specialist dispatcher invocation for the selected route, while rejection proves zero dispatches;
- all seven canonical scenario/mode executions are exercised with network access denied;
- TypeScript network guards are installed before application module import and proved by an import-time network probe;
- Python network guards are installed before runner import and independently proved in a fresh interpreter;
- schema-valid JSONL events with monotonic sequences;
- exact canonical lifecycle event sequence for deterministic success, model success, and model rejection;
- `run.created`, `run.started`, model events, and classify lifecycle bound to the requested scenario/case/mode;
- `model.completed` decision data bound to the routed outcome;
- classify completion/failure payloads bound to the selected route or failure code;
- exactly one nonblank JSON result line from each verified CLI invocation;
- exact TypeScript CLI option consumption with unknown, positional, and duplicate argument rejection;
- result-to-trace `run_id` binding;
- requested `case_id`, `mode`, and `trace_path` binding;
- exactly one terminal event whose type and payload match the reported result;
- `route.selected`, `route.rejected`, and specialist step payloads bound to the selected route or failure code;
- normalized TypeScript/Python result and trace parity;
- prior evidence removal before the first local gate step;
- starting revision captured before execution and rechecked with a clean worktree immediately before PASSED evidence publication;
- exact PR-head checkout and hidden artifact upload in CI.

## Completed implementation boundary

- support-triage scenario with `billing`, `technical`, and `general` routes;
- TypeScript and Python implementations;
- shared JSON Schema and JSONL event contracts;
- offline scenario execution without API keys;
- one documented local authority;
- revision-bound GitHub Actions evidence;
- no real provider, Go, persistence, UI, MCP, queue, framework adapter, plugin system, or reusable runtime extraction.

## Completion semantics

M0 completion is bounded to the implementation and verification scope defined in `ROADMAP.md`, the foundation design, and the accepted implementation plan. Repository merge and release remain separate governance decisions.
