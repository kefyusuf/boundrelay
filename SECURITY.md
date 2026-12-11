# Security Policy

## Supported versions

BoundRelay is an educational, offline-first codebase; there is no hosted
service and no long-term support branch. Security fixes land on `main` and
are covered by the next release candidate's evidence set
([docs/release-evidence.md](docs/release-evidence.md)).

| Version | Supported |
|---|---|
| `main` (latest revision) | ✅ |
| Older revisions / untagged snapshots | ❌ — upgrade to a certified revision |

## Reporting a vulnerability

Please report suspected vulnerabilities **privately** through GitHub's
[private vulnerability reporting](https://github.com/kefyusuf/boundrelay/security/advisories/new)
for this repository. Do not open a public issue for a suspected security
problem, and do not include secrets, credentials, or traces containing
non-public payloads in reports.

Please include: affected component (lesson/mapping/tool), revision SHA,
a minimal local reproduction (the lessons run offline; a small JSONL trace
or fixture case is usually enough), and the impact you could demonstrate.

## Response targets

- Acknowledgement: within 7 days.
- Triage and severity assessment: within 14 days.
- Fix or documented mitigation plan: severity-dependent; high/critical
  findings on `main` are prioritized over curriculum work.

These are targets for a volunteer-maintained educational project, not an SLA.

## Scope notes

- The lessons are deterministic, offline teaching implementations. Findings
  that require modifying the code locally, or that only affect the reporter's
  own machine under their own control, are generally out of scope unless
  they cross a documented trust boundary (e.g. trace/result parsing in
  `tools/inspector.py` or `tools/evaluate.py` accepting untrusted files).
- Dependency advisories are tracked via Dependabot alerts; the pinned
  lockfiles in each TypeScript lesson/mapping and Go module are the
  supported dependency surface.
- The trace inspector is a strict envelope validator for teaching (issue
  #48); it is not a certification authority — milestone verifiers remain
  authoritative for run semantics.
