## What and why

<!-- One logical change. Link the issue it closes (e.g. Closes #NN). -->

## Gates run

<!-- List every verify authority / suite you ran and its outcome, e.g.
- python scripts/verify_m8.py — PASSED at <sha>
- python -m unittest tools.contracts.test_v1_checklist — OK
Mention any gate NOT run and why. -->

- [ ] Relevant `scripts/verify_m*.py` authority passes on this exact revision (clean worktree)
- [ ] No golden/fixture edited by hand (`tools/evaluate.py --regenerate` only)
- [ ] README / ROADMAP / decision docs updated if claims changed
- [ ] No new secrets, tokens, or non-public payloads in traces/fixtures

## Notes for reviewers

<!-- Compatibility impact, residual gaps, follow-up issues. -->
