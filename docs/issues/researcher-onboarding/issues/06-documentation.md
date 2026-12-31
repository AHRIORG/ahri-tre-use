# USE-6 — Complete and validate the researcher handbook

Status: needs-triage

[Handbook PRD](../PRD.md) · P0 · Use documentation maintainer · Depends on
[USE-1](01-navigation.md), [USE-2](02-software.md), [USE-3](03-access.md),
[USE-4](04-settings.md), [USE-5](05-recovery.md) and WEB-1–4
· Estimate: 2–4 hours excluding live acceptance

## Acceptance criteria

- [ ] Align README, navigation, glossary, platform tables, contracts, examples,
  CLI quick reference, `check`, `qualify`, shell, automation, governed work,
  troubleshooting and cleanup. Correct obsolete guidance. Link to authoritative
  Rust CLI, system integrator, Governance and Provenance and Browser guidance.
- [ ] Trace first login, Session, Study listing, permitted work and sign-out.
  Point to supported R/Python workflows only where verified. Explain WSL2
  temporary homes versus Mac persistent state and single-workflow constraints.
  Distinguish access withdrawal from file expiry and ordinary cleanup.
- [ ] Test no setup, returning manual user, creator with no Studies, multiple
  Datastores, disabled service and eligible signed route. Record each missing
  instruction or intervention. Support requests must exclude private identifiers,
  connection files, credentials, raw reports and login links.
- [ ] Follow [contributor checks](../../../../CONTRIBUTING.md). Run
  `python3 tests/handbook.py` with mdBook 0.5.4, validate rendered links and
  anchors from Profile and back, check command syntax and synthetic inventory
  examples. Run relevant offline connection checks. Report unavailable checks.
- [ ] Check stable and development independently, including stale handbook and
  absent catalogue target. Supply chapter destinations, versions and unresolved
  platform gaps to WEB-5 and RS-2. Require zero undocumented interventions
  before claiming success. Publication and live qualification remain separate.
