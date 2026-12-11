# Contributing to BoundRelay

BoundRelay is a public, Apache-2.0 teaching repository about bounded,
observable agent orchestration. Contributions must preserve its core
promise: offline, deterministic, fail-closed lessons with executable
evidence (see [README.md](README.md) and the
[foundation design](docs/design/2026-09-02-foundation-design.md)).

## Getting set up

- Prerequisites: Node.js 24 (`.nvmrc`), Python 3.14 (`.python-version`),
  Go >= 1.25 for the `go/` tree and Go mappings.
- A learner-sized path is in [docs/release-evidence.md](docs/release-evidence.md);
  full per-milestone setup lives in the README verification sections.

```bash
python -m venv .venv
python -m pip install -r requirements-dev.txt
python -m pip install -e lessons/00-workflow-or-agent/python   # repeat per lesson you touch
npm ci --prefix lessons/00-workflow-or-agent/typescript        # repeat per lesson you touch
```

## Development rules

- **Contracts are canonical, code follows.** Scenario specs, schemas,
  goldens, and invariants in `contracts/`, `fixtures/`, and each lesson's
  `invariants.yaml` are the source of truth — implementations in
  TypeScript, Python, and Go must agree behaviorally (D-002).
- **Fail closed.** Prefer an explicit tooling/validation error over a
  silently normalized or partial result; normalization must never hide a
  contract violation (issues #46/#48 set the precedent).
- **Goldens change only through the reviewed command**
  (`tools/evaluate.py --regenerate` refuses uncommitted behavior changes);
  never edit a golden by hand to make a test pass.
- **Evidence is revision-bound.** A milestone is complete only when its
  `scripts/verify_m*.py` authority passes on a clean worktree at the exact
  revision (D-009). Run the highest affected gate (e.g.
  `python scripts/verify_m8.py` for canonical changes).
- **Decisions are recorded.** Scope or contract changes need a new entry in
  [docs/decisions/](docs/decisions/) (accepted decisions are superseded,
  never edited). Governance audit trail: D-020 (v1 track), D-021 (baseline
  scope + trace-source compatibility).
- Keep lessons offline and framework-free at the core (D-006, D-008);
  framework code belongs under `mappings/` with its isolation tests.

## Pull requests

- One logical change per PR; reference the issue it closes
  (`Closes #NN`) and the gates you ran with their outcomes.
- Use conventional-style commits (`fix(contract): …`, `docs(release): …`).
- CI must be green on every workflow (M0–M8 + P5 + quality) before merge;
  `main` is branch-protected (required checks: `verify-m0`…`verify-m8`,
  `verify-p5`, `ruff`, `workflow-hygiene`) — do not push to it directly;
  the admin bypass exists for emergencies only and is not the workflow.
- Update README/ROADMAP/decision docs in the same PR when behavior or scope
  claims change.

## Reporting bugs and security issues

Use an issue template for bugs. For suspected vulnerabilities, follow
[SECURITY.md](SECURITY.md) (private reporting) instead of a public issue.
