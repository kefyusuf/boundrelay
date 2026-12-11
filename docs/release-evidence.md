# Release Evidence and Onboarding

This document defines the minimal auditable evidence set for a v1-baseline
release (D-021) and the two onboarding paths: a learner quickstart and the
maintainer full-verification path. It introduces **no new authority**: it
reuses the existing verification commands and records their outcomes against
one immutable revision. CI evidence recorded here is coordinates-based
(workflow run + artifact names on a named SHA), which is weaker than a
cryptographic external attestation; no signing, provenance (e.g. SLSA), or
third-party attestation is claimed.

## Learner quickstart (one offline lesson, ~5 minutes)

Prerequisites: Python 3.14 (`python --version`). Network is needed once to
install the pinned Python packages; the lesson itself runs fully offline
with deterministic fakes (D-006). Node.js, Go, and the lessons beyond 00 are
not needed for this path.

```bash
git clone https://github.com/kefyusuf/boundrelay.git
cd boundrelay
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip install -e lessons/00-workflow-or-agent/python

# Run the M0 support-triage lesson (deterministic mode, no API key):
python -m boundrelay_m0 --mode deterministic --case billing-duplicate-charge --trace trace.jsonl > result.json

# View the run in the offline trace inspector (strict envelope validation):
python tools/inspector.py --trace trace.jsonl --result result.json
```

You should see a JSON result line with `"status": "SUCCEEDED"` and
`"selected_route": "billing"`, a `trace.jsonl` of canonical 1.0 events, and
`trace.html` rendering the event timeline (labelled complete, since the run
reached `run.completed`). Try `--mode model`, another case id from
`fixtures/scenarios/support-triage.yaml`, or an invalid mode to watch the
fail-closed behavior; then continue with
[Lesson 00](../lessons/00-workflow-or-agent/README.md).

## Maintainer full-verification path

Prerequisites: Node.js 24 (`.nvmrc`), Python 3.14 (`.python-version`), and
Go >= 1.25 for the M7+ authorities. Install every lesson and mapping
dependency exactly as documented per milestone in the
[README](../README.md) verification sections (M0–M8 and the v1.0 track),
then certify the exact revision:

```bash
python scripts/verify_m8.py   # M8 -> M0 chain incl. P4 three-language parity (D-020)
```

The M8 authority requires a clean Git worktree and publishes
`.boundrelay/m8/verification-evidence.json` bound to `HEAD`. The P1–P3
linkage tests and P5 mapping suites are **not** part of the M8 chain; they
run in the P5 workflow (`.github/workflows/p5.yml`) with the exact commands
documented in the README's "Verify the v1.0 track locally" section.

## Release evidence set (per candidate revision)

A release candidate is one immutable commit SHA on `main`. Evidence is
complete when every row below is recorded for that same SHA:

| # | Component | Existing command / workflow | Recorded identity |
|---|---|---|---|
| A | Canonical M0–M7 behavior + P4 Go parity (38 keys, three languages) | `python scripts/verify_m8.py` (inside the M8 authority) / `m8.yml` + `m0.yml`–`m7.yml` workflows | `m8-verification-<sha>` artifact; M8/M7 workflow run IDs |
| B | Framework mapping isolation + LangGraph×M3 parity (M8) | M8 authority mapping suite (inside row A) | covered by the `m8-verification-<sha>` artifact |
| C | v1 linkage: production checklist, inspector, labs (P1–P3) | `python -m unittest tools.contracts.test_v1_checklist tools.parity.test_v1_inspector tools.contracts.test_v1_labs` / `p5.yml` step "v1-track linkage tests" | `p5.yml` run ID for the SHA |
| D | Framework mappings P5 (OpenAI×M1, ADK×M2, Mastra×M3, Eino×M3) | mapping suites per README / `p5.yml` | `p5.yml` run ID for the SHA (same run as row C, distinct steps) |

Rules:

- **Same revision.** Rows A–D must name the same SHA; a green run on a
  different commit is not evidence for this candidate.
- **No rerun-the-chain shortcut.** Row A already executes M0–M7; do not
  re-execute them separately for the release record. Rows C/D are separate
  because the M8 authority deliberately does not include them.
- **Mappings stay separate.** Mapping verification (rows B/D) is reported
  distinctly from canonical behavior (row A); a mapping failure never
  invalidates canonical evidence and vice versa.
- **CI evidence ≠ attestation.** Run IDs and artifact names are
  coordinates for retrieval, not signatures. External attestation can be
  layered later without changing this set.

### Release log

Append one row per release candidate **before** tagging; tag only when rows
A–D are recorded for the tagged SHA.

| Date | SHA | M8 run / artifact | P5 run | Learner acceptance | Tag |
|---|---|---|---|---|---|
| 2026-12-11 | (baseline definition, D-021) | n/a — definition only | n/a | **Pending** (see below) | none |

## Learner acceptance

**Status: PENDING.** No independent learner walkthrough has been collected
yet, so no adoption or learnability claim is made. To close this, record at
least one walkthrough by someone other than the implementer:

| Date | Learner | Path taken (quickstart / lesson) | Outcome & friction notes |
|---|---|---|---|
| — | — | — | pending |

Minimum bar for the entry: fresh clone, quickstart above completed without
implementer assistance, one failure case reproduced, and friction noted.
Until then, README/ROADMAP status wording must keep learner acceptance
explicitly pending (D-021).
