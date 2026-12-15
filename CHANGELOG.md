# Changelog

All notable changes to BoundRelay are recorded here, following
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Semantic Versioning](https://semver.org/). BoundRelay has no tagged
releases yet; everything below is on the unreleased `main` line and is
certified per revision (see `docs/release-evidence.md`, D-021).

## [Unreleased]

### Added

- Apache-2.0 `LICENSE`, `SECURITY.md`, `CONTRIBUTING.md` (owner-approved
  2026-12-11, D-021).
- `.github/dependabot.yml` covering npm, pip, gomod, and GitHub Actions
  ecosystems; GitHub Actions workflows are now pinned by full commit SHA.
- Ruff quality gate (`quality.yml`: errors+pyflakes, py314) and a CI
  hygiene check that fails on any tag-pinned action reference.
- `docs/release-evidence.md`: same-revision release evidence set (rows A–D),
  learner quickstart, and maintainer full-verification path (issue #50).
- D-021 decision record: six-lesson v1.0 baseline and trace-source
  compatibility (issue #49).
- Post-v1.0 roadmap stance recorded in `ROADMAP.md`: BoundRelay is a
  personal tool outside the company AI plan; no findings in the December
  2026 review, so keep as is and work on it only when it helps day-to-day
  development (issue #88).

### Changed

- Canonical event schema admits `source: "go"` additively within
  `schema_version` 1.0; the evaluator validates raw TS/PY/Go envelopes
  before normalization (issue #46).
- Trace inspector is now a strict envelope validator (closed enums, field
  types, RFC 3339 timestamps, no additional properties), labels partial
  traces and unverified result companions, and writes no output on failure
  (issue #48).
- Production checklist proof references use an explicit
  `inv:`/`fail:`/`probe:` convention with gate-ownership enforcement;
  inspector claim moved to its real P5 gate (issue #47).
- Dependabot no longer auto-bumps the exact-pinned framework SDKs
  (langgraph, openai-agents, google-adk, @mastra/core, eino), the
  setuptools build floor, or node-tooling majors (@types/node, vitest,
  typescript); library minor/patch and transitive security updates still
  flow (#66, #84, #85).
- CI check names are unique per workflow (`verify-m0`…`verify-p5`), and
  `main` branch protection requires all verification + quality checks.

### Security

- Bumped `ws` 8.22.1 → 8.23.2 in `mappings/mastra-m3/typescript`
  (PR #51; GHSA-rx28-c24h-x234, GHSA-w7p6-25gg-jppr).
- Bumped `cross-spawn` 7.0.6 → 7.1.2 in `mappings/mastra-m3/typescript`
  (GHSA-m6qr-m48x-3xhh and related advisories).
- Bumped `github.com/buger/jsonparser` v1.1.1 → v1.1.2 in
  `mappings/eino-m3/go` (GHSA-6g7g-w4f8-9c9x / CVE-2026-32285).
