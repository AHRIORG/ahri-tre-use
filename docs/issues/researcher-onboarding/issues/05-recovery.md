# USE-5 — Refresh a signed entry and recover from interruption

Status: needs-triage

[Handbook PRD](../PRD.md) · P0 · Use inventory maintainer · Depends on
[USE-4](04-settings.md) · Estimate: 3–5 hours

## Acceptance criteria

- [ ] Explain `tre-use refresh NAME FILE` using the stored issuer. Stop other
  callers first. Review additions, removals and binding changes before replacing
  the selected set. An identical verified refresh does not rewrite settings.
- [ ] Exercise same-revision subsets, lower revision, unexpected identity,
  changed trust, withdrawn Client, reassigned key/profile and tampering. Never
  merge stale grants or use refresh to convert manual entries. Direct identity
  changes and damaged entries to separate supported recovery.
- [ ] Document private staging, busy refusal, cancellation, interruption before
  and after the atomic switch and unsupported atomic exchange. Check `list`
  and `check NAME` before retrying. Expect a complete old or new pair, never
  a mixed pair. Do not delete locks, credentials or inventory to force progress.
- [ ] Distinguish a settings interruption from an installer job or a lost
  Session. Direct users to original-job recovery and sign-out instructions.
  Test against disposable fixtures and keep platform results separate.
