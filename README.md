# BoundRelay

> Learn and build bounded, observable agent orchestration from first principles across TypeScript, Python, and Go.

## Project status

**Phase:** v1.0 track (P1–P5) implemented on top of certified M0–M8; certify the checked-out revision with `python scripts/verify_m8.py` (M8→M0 chain) and the P5 mapping suites per [mappings/README.md](mappings/README.md).

The v1.0 baseline is the six runtime lessons (00–05) plus M6–M8 and P1–P5, as defined by owner-approved [D-021](docs/decisions/D-021-v1-baseline-scope-and-trace-source-compatibility.md), which supersedes the original "lessons 00–10" target (lessons 06–10 were never specified in the foundation documents and are deferred, with their cross-cutting objectives absorbed by P1–P5). Baseline status is layered, per D-021: implemented and certified per revision; learner acceptance and a versioned release are still pending (tracked in [docs/release-evidence.md](docs/release-evidence.md)).

M8 adds the first framework mapping per D-008: a non-authoritative LangGraph (Python) rebuild of the M3 `order-brief` fan-out/fan-in under `mappings/langgraph-m3/`, with an exactly-pinned dependency (langgraph 1.2.20), business-result parity for all six M3 cases against the unchanged goldens, dependency isolation proven by a fail-closed scan, and D-008's four questions (provided / retained / hidden / exit) answered with executable proof — including the centerpiece finding that bounded admission is not a first-class LangGraph primitive. The mapping suite runs inside the M8 authority, which chains M7→M0.

The v1.0 track delivered the five sequenced packages (PRs #32–#42): P1 the production checklist with an executable linkage test, P2 the trace inspector, P3 the fault-injection labs, P4 the remaining Go ports (M1/M2/M4/M5 per [D-020](docs/decisions/D-020-v1-track-go-parity-and-mapping-set.md) — all 38 canonical case keys now reach three-language golden parity), and P5 the framework mapping set (OpenAI Agents SDK×M1, Google ADK×M2, Mastra×M3 (TS), Eino×M3 (Go), each isolated per D-008 with D-019's pattern). See [ROADMAP.md](ROADMAP.md) for the package table.

M7 adds Go as the third language per D-003: a zero-dependency Go module (`go/`, stdlib only) implements the M0 (`support-triage`) and M3 (`order-brief`) runtimes idiomatically — strict JSON decoding, sentinel failure codes, `context.Context` fatal-drain, bounded semaphore admission with instrumented overlap proof. At M7 time the 13 M0/M3 case keys reached three-language golden parity (TS == PY == Go against the unchanged goldens); the M6 evaluator gained `--languages`, the failure matrix gained Go proof identities, and `verify_m7.py` chains M6→M0 plus `go vet`/`go test`/`gofmt` gates. The M1/M2/M4/M5 Go ports D-018 deferred landed as P4 (recorded in D-020), extending the M7 authority to all 38 case keys.

M6 is the first cross-cutting milestone: it adds deterministic attribution (clock-injected latency, fixture-priced cost, multi-phase attempt reconciliation) to every lesson's run results, language-agnostic golden trajectories for all 38 canonical cases, the independent fail-closed regression evaluator `tools/evaluate.py`, the machine-readable failure matrix `fixtures/failure-matrix.yaml` (21 declared failure classes), and `tools/chaos.py` which replays every declared fault live through the lessons' scripted controls. M6 certification invokes M5 once, retaining the M5→M4→M3→M2→M1→M0 chain.

M5 adds the project's first mutating operation: the `order-closure` scenario runs the three M3 workers as read-only preconditions, gates one idempotent `cancel-and-refund` effect behind a payload-digest-bound approval, enforces once-per-key through a scripted file-backed ledger, records append-only audit, and terminates `UNKNOWN` when reality cannot be proven. Six paired multi-phase cases cover effect-once, rejection, pre-submit retry, submit-window crash reconciliation, unprovable UNKNOWN, and duplicate-key suppression. M5 certification invokes M4 once, retaining the M4→M3→M2→M1→M0 chain.

M4 adds a typed run-state document, write-ahead atomic checkpoints, fail-closed resume/replay, and deterministic cancellation on top of the M3 order-brief workers. Six paired multi-phase cases cover clean completion, crash-resume (full and partial), cancel-resume, replay-from-checkpoint, and corrupt-state rejection. Recorded outcomes are never re-executed; a crash can lose at most the in-flight step; traces gain `checkpoint.saved`, `checkpoint.restored`, and `run.cancelled`. M4 certification invokes M3 once, retaining the M3→M2→M1→M0 chain.

M3 adds three independent offline order-brief workers, sequential limit 1 and parallel limit 2, typed partial/all-failed outcomes, complete canonical fan-in and one deterministic synthesizer. Six paired cases demonstrate bounded overlap, out-of-order completion, declared failures and invalid output. Independent worker-body probes prove real overlap and once-only invocation; raw-first trace validation preserves failure evidence. M3 certification invokes M2 once, retaining the M2→M1→M0 chain.

M2 adds an offline support-router → deterministic specialist handoff in TypeScript and Python. Route decisions are validated before a fixed `0.80` confidence policy; sender intent remains separate from the receiver's minimum `ticket_id + request_text` context. Five canonical cases cover code/model routing, low-confidence fallback, context loss, and unavailable receivers. Success invokes exactly one receiver; rejection invokes none and never retries. M2 certification retains M1 as the lower-milestone authority.

M0 remains the deterministic-vs-model routing baseline. M1 adds an offline, deterministic, read-only single-agent tool loop for the canonical `order-investigation` scenario: a direct function-call baseline, a bounded model–tool–observation loop, two typed read-only tools, hard model-step/token budgets, fail-closed validation, explicit timeout/execution failures, strict JSONL traces, and TypeScript/Python behavioral parity.

The M1 certification gate runs the existing M0 authority first, then validates all eight M1 canonical cases in both languages. Passing evidence is bound to the exact Git revision and written under `.boundrelay/m1/`; GitHub Actions runs the same authority command on Node.js 24 and Python 3.14 and uploads `m1-verification-<revision>`.

## Quickstart (one offline lesson)

New learners need only Python 3.14 — no API key, no Node, no Go for this path. Network is used once to install the pinned packages; the lesson itself runs fully offline:

```bash
git clone https://github.com/kefyusuf/boundrelay.git
cd boundrelay
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install -r requirements-dev.txt
python -m pip install -e lessons/00-workflow-or-agent/python
python -m boundrelay_m0 --mode deterministic --case billing-duplicate-charge --trace trace.jsonl > result.json
python tools/inspector.py --trace trace.jsonl --result result.json
```

You should see a result with `"status": "SUCCEEDED"` and `"selected_route": "billing"`, and `trace.html` rendering the complete event timeline. Then continue with [Lesson 00](lessons/00-workflow-or-agent/README.md). Maintainers: certify a revision with `python scripts/verify_m8.py` plus the P5 suites (below); CI additionally runs the ruff quality gate, all actions are SHA-pinned, `main` is branch-protected, and framework SDK pins are deliberate exact pins that Dependabot does not auto-bump (see [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/release-evidence.md](docs/release-evidence.md)).

## Verify M0 locally

Requirements: Node.js 24 and Python 3.14. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m pip install -e lessons/00-workflow-or-agent/python
npm ci --prefix lessons/00-workflow-or-agent/typescript
python scripts/verify_m0.py
```

The M0 gate runs contract tests, both language test suites, verification-safety tests, and seven parity cases. Because evidence is bound to `HEAD`, the certification gate requires a clean Git worktree. See [Lesson 00](lessons/00-workflow-or-agent/README.md) for the complete walkthrough.

## Verify M1 locally

Install both lessons because M1 intentionally keeps M0 as a regression authority:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m pip install -e lessons/00-workflow-or-agent/python
python -m pip install -e lessons/01-bounded-tool-loop/python
npm ci --prefix lessons/00-workflow-or-agent/typescript
npm ci --prefix lessons/01-bounded-tool-loop/typescript
python scripts/verify_m1.py
```

The M1 gate clears previous M1 evidence, runs the M0 authority, runs M1 contracts and both language test suites, validates verifier safety, executes all eight canonical cases through both CLIs, and compares normalized results and traces. A passing run writes revision-bound evidence to `.boundrelay/m1/verification-evidence.json`.

M1 remains deliberately offline and read-only. It does not add real model providers, retries, mutating tools, persistence, approval/idempotency, Go parity, MCP/framework adapters, or a shared general-purpose runtime. See [Lesson 01](lessons/01-bounded-tool-loop/README.md).

## Verify M2 locally

After installing M0 and M1 as above, install Lesson 02:

```bash
python -m pip install -e lessons/02-routing-handoff/python
npm ci --prefix lessons/02-routing-handoff/typescript
python scripts/verify_m2.py
```

The gate requires a clean Git worktree, runs M1 (including M0), verifies both M2 implementations and five paired CLI cases, and publishes `.boundrelay/m2/verification-evidence.json` only if HEAD remains unchanged. GitHub Actions runs the same command and uploads `m2-verification-<revision>`. See [Lesson 02](lessons/02-routing-handoff/README.md) for setup, lifecycle, failure semantics, and exercises. M2 keeps receivers deterministic and read-only; real providers, retries, persistence, side effects, Go, parallelism, and framework adapters remain deferred.

## Verify M4 locally

After installing M0–M2 as above, install Lessons 03 and 04:

```bash
python -m pip install -e lessons/03-parallel-fanout-fanin/python
python -m pip install -e lessons/04-durable-state-recovery/python
npm ci --prefix lessons/03-parallel-fanout-fanin/typescript
npm ci --prefix lessons/04-durable-state-recovery/typescript
python scripts/verify_m4.py
```

The gate requires a clean Git worktree, runs M3 (including M2→M0), verifies both M4 implementations and six multi-phase CLI case flows with real subprocess exits, validates traces, state documents, and digests, and publishes `.boundrelay/m4/verification-evidence.json` only if HEAD remains unchanged. GitHub Actions runs the same command and uploads `m4-verification-<revision>`. See [Lesson 04](lessons/04-durable-state-recovery/README.md) for the history/state boundary, checkpoint/resume/replay/cancel semantics, and exercises.

## Verify M5 locally

After installing M0–M3 as above, install Lessons 04 and 05:

```bash
python -m pip install -e lessons/04-durable-state-recovery/python
python -m pip install -e lessons/05-side-effects-approval/python
npm ci --prefix lessons/04-durable-state-recovery/typescript
npm ci --prefix lessons/05-side-effects-approval/typescript
python scripts/verify_m5.py
```

The gate requires a clean Git worktree, runs M4 (including M3→M0), verifies both M5 implementations and six multi-phase case flows with real subprocess exits, validates traces, state documents, ledgers, and audit logs, and publishes `.boundrelay/m5/verification-evidence.json` only if HEAD remains unchanged. GitHub Actions runs the same command and uploads `m5-verification-<revision>`. See [Lesson 05](lessons/05-side-effects-approval/README.md) for approval binding, idempotency keys, the UNKNOWN boundary, and exercises.

## Verify M6 locally

The M6 authority requires the lessons of M0–M5 installed (see the sections above), then:

```bash
python tools/evaluate.py --all          # 38 canonical cases × 2 languages vs goldens
python tools/chaos.py --all             # 21 failure-matrix rows replayed live
python scripts/verify_m6.py             # full authority: M5 chain + evaluator + chaos + safety
```

The gate requires a clean Git worktree, runs M5 (including M4→M0), audits every case's event surface, evaluates all 38 canonical cases against goldens in both languages, replays all 21 failure-matrix rows, runs the verifier-safety suite (normal and `python -O`), and publishes `.boundrelay/m6/verification-evidence.json` only if HEAD remains unchanged. GitHub Actions runs the same command and uploads `m6-verification-<revision>`. See [docs/observability.md](docs/observability.md) for attribution semantics, golden mechanics, and the failure matrix.

## Verify M7 locally

The M7 authority requires the lessons of M0–M5 installed (see the sections above) plus a Go toolchain >= 1.25 (`go version`), then:

```bash
cd go && go vet ./... && go test ./... && cd ..
python tools/evaluate.py --all --languages ts,py,go   # 38 cases; all three-language
python scripts/verify_m7.py                           # full authority: M6 chain + Go gates + 38 Go flows
```

The gate requires a clean Git worktree, runs M6 (including M5→M0), validates the JSON projections against their YAML sources, runs `go vet`/`go test`/`gofmt` gates, evaluates all 38 case keys in three languages against the unchanged goldens, replays the 21 failure-matrix rows, and publishes `.boundrelay/m7/verification-evidence.json` only if HEAD remains unchanged. GitHub Actions runs the same command and uploads `m7-verification-<revision>`. See [D-018](docs/decisions/D-018-m7-go-parity-stable-lessons.md) for the original showcase-pair scope and [D-020](docs/decisions/D-020-v1-track-go-parity-and-mapping-set.md) for the P4 extension to all 38 keys.

## Verify M8 locally

The M8 authority requires the lessons of M0–M5 installed (see the sections above) plus the mapping dependency (LangGraph, exactly pinned):

```bash
python -m pip install -r mappings/langgraph-m3/python/requirements-dev.txt
python scripts/verify_m8.py   # full authority: M7 chain + the mapping suite + isolation
```

The gate requires a clean Git worktree, runs M7 (including M6→M0), snapshots the canonical tree (13,000+ files) and re-validates it after the mapping suite, proves dependency isolation (zero `langgraph` references outside `mappings/`), runs the 38-test mapping suite (six parity cases against the unchanged M3 goldens, taxonomy preservation, the naive-mode teaching regression), and publishes `.boundrelay/m8/verification-evidence.json` only if HEAD remains unchanged. GitHub Actions runs the same command and uploads `m8-verification-<revision>`. See [mappings/langgraph-m3/README.md](mappings/langgraph-m3/README.md) for D-008's four questions (provided / retained / hidden / exit) with the proving tests.

## Verify the v1.0 track locally

P4 verification runs inside the existing M7 authority: `scripts/verify_m7.py` now requires all 38 case keys three-language (D-020). The P1–P3 linkage tests (`tools/contracts/test_v1_checklist.py`, `tools/parity/test_v1_inspector.py`, `tools/contracts/test_v1_labs.py`) run standalone and are wired into CI by the P5 workflow. The P5 mapping suites run fully offline against the canonical fixtures — install the exactly-pinned mapping dependencies first, then:

```bash
python -m pip install -r mappings/openai-m1/python/requirements-dev.txt
python -m pip install -r mappings/adk-m2/python/requirements-dev.txt
python -m unittest tools.contracts.test_v1_checklist tools.parity.test_v1_inspector tools.contracts.test_v1_labs -v
python -m unittest tools.contracts.test_p5_contracts tools.contracts.test_p5b_contracts \
  tools.contracts.test_p5c_contracts tools.contracts.test_p5d_contracts -v
PYTHONPATH=mappings/openai-m1/python/src python -m unittest discover -s mappings/openai-m1/python/tests -t mappings/openai-m1/python/tests
PYTHONPATH=mappings/adk-m2/python/src python -m unittest discover -s mappings/adk-m2/python/tests -t mappings/adk-m2/python/tests
npm ci --prefix mappings/mastra-m3/typescript && npm test --prefix mappings/mastra-m3/typescript
cd mappings/eino-m3/go && go test ./... && cd ..
```

The Python contracts tests assert the installed framework version against the exact pin, so the two `requirements-dev.txt` installs above must precede them. GitHub Actions runs the same suites via `.github/workflows/p5.yml`. See [mappings/README.md](mappings/README.md) for each mapping's D-008 four-questions record and exact commands.

## Verify M3 locally

After installing M0/M1/M2 as above, install Lesson 03:

```bash
python -m pip install -e lessons/03-parallel-fanout-fanin/python
npm ci --prefix lessons/03-parallel-fanout-fanin/typescript
python scripts/verify_m3.py
```

The authority runs both implementations, independent concurrency probes, offline guards, safety tests, six paired cases and twelve raw traces. It requires clean unchanged HEAD and matching lower-milestone proofs before publishing `.boundrelay/m3/verification-evidence.json`. CI runs the same authority on the exact candidate revision and uploads `m3-verification-<revision>`. See [Lesson 03](lessons/03-parallel-fanout-fanin/README.md) for execution, failure policy and exercises. This lesson remains finite and offline; real providers, dynamic topology, runtime deadlines/cancellation, persistence/recovery and external business writes remain deferred.

## Project identity

**BoundRelay** is the umbrella name. The initial repository slug is `boundrelay`. The name combines:

- **Bound:** explicit contracts, budgets, permissions, stop conditions, and failure boundaries;
- **Relay:** routing, delegation, handoffs, fan-out/fan-in, and cross-language coordination.

The initial repository remains one focused learning system. Names such as **BoundRelay Learn**, **BoundRelay Protocol**, **BoundRelay Runtime**, **BoundRelay CLI**, and **BoundRelay Inspector** are reserved as future product-family labels and will only be created when independent artifacts genuinely exist.

## The problem

Most agent tutorials optimize for the first successful demo. They rarely teach:

- when a deterministic workflow is better than an agent;
- what an orchestrator actually owns;
- how state, handoffs, retries, timeouts, budgets, approvals, and failure recovery interact;
- how to test nondeterministic systems through deterministic invariants;
- how the same orchestration concepts map across languages without becoming framework-specific.

This project teaches those boundaries explicitly.

## Core promise

Every lesson follows the same sequence:

1. Define the problem and success criteria.
2. Build the deterministic baseline first.
3. Introduce the smallest agentic mechanism that might help.
4. Run an intentionally naive implementation.
5. Inject a realistic failure.
6. Correct the design with explicit contracts and controls.
7. Verify observable invariants across supported languages.
8. Explain when the agentic version should not be used.

## Canonical source of truth

No programming language is canonical. The canonical artifacts are:

- the scenario specification;
- input and output schemas;
- observable event contracts;
- golden fixtures;
- failure cases;
- verification invariants.

Language implementations are expected to be idiomatic, not line-by-line translations.

## Initial language rollout

- **v0.1:** TypeScript and Python, lessons 00–05.
- **v0.2:** Go parity for the stable lessons.
- **v0.3:** Optional framework mappings and adapters.
- **v1.0:** Production track, complete fault-injection labs, and a trace inspector — delivered as the six-lesson baseline defined in [D-021](docs/decisions/D-021-v1-baseline-scope-and-trace-source-compatibility.md) (the original 00–10 lesson target is superseded there).

## What this project is not

- It is not another general-purpose agent framework.
- It is not a no-code automation platform.
- It is not a collection of provider-specific snippets.
- It does not treat an LLM response as proof that a workflow succeeded.
- It does not expose or require private chain-of-thought.
- It does not add multi-agent topology when named functions or a deterministic workflow are sufficient.

## Foundation documents

- [Foundation design](docs/design/2026-09-02-foundation-design.md)
- [Roadmap](ROADMAP.md)
- [Decision index](docs/decisions/README.md)
- [Release evidence and onboarding](docs/release-evidence.md)
- [Changelog](CHANGELOG.md)
- [Turkish overview](README.tr.md)

## License

Licensed under the [Apache License, Version 2.0](LICENSE). Contributions are submitted under the same license (see [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md)).
