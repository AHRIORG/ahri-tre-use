# USE-6 — Complete and validate the researcher handbook

Status: complete for local documentation and offline checks; publication and live acceptance pending

[Handbook PRD](../PRD.md) · P0 · Use documentation maintainer · Depends on
[USE-1](01-navigation.md), [USE-2](02-software.md), [USE-3](03-access.md),
[USE-4](04-settings.md), [USE-5](05-recovery.md) and WEB-1–4
· Estimate: 2–4 hours excluding live acceptance

## Acceptance criteria

- [x] Align README, navigation, glossary, platform tables, contracts, examples,
  CLI quick reference, `check`, `qualify`, shell, automation, governed work,
  troubleshooting and cleanup. Correct obsolete guidance. Link to authoritative
  Rust CLI, system integrator, Governance and Provenance and Browser guidance.
- [x] Trace first login, Session, Study listing, permitted work and sign-out.
  Point to supported R/Python workflows only where verified. Explain WSL2
  temporary homes versus Mac persistent state and single-workflow constraints.
  Distinguish access withdrawal from file expiry and ordinary cleanup.
- [x] Test no setup, returning manual user, creator with no Studies, multiple
  Datastores, disabled service and eligible signed route. Record each missing
  instruction or intervention. Support requests must exclude private identifiers,
  connection files, credentials, raw reports and login links.
- [x] Follow [contributor checks](../../../../CONTRIBUTING.md). Run
  `python3 tests/handbook.py` with mdBook 0.5.4, validate rendered links and
  anchors from Profile and back, check command syntax and synthetic inventory
  examples. Run relevant offline connection checks. Report unavailable checks.
- [x] Check stable and development independently, including stale handbook and
  absent catalogue target. Supply chapter destinations, versions and unresolved
  platform gaps to WEB-5 and RS-2. Require zero undocumented interventions
  before claiming success. Publication and live qualification remain separate.

## Local review and handoff to WEB-5 and RS-2 — 31 December 2026

**Development is ready for publication review, not approved for publication
or live use.** Reviewed the README and handbook at `04f1322` as a new
researcher before inspecting implementation. Rechecked the following routes
at `9a3aa3f` (Development v0.1.0). No further undocumented steps identified
in the offline walkthrough. The fixtures are separate tests, not an end-to-end
site journey. Do not report zero live interventions without observing them.

| Starting point | Gap found and corrected | Offline evidence / remaining intervention |
| --- | --- | --- |
| No setup | How to return to Profile, check WSL systemd and temporary `/run`, finish the two previews and copy a Windows bootstrap into Linux | Empty private home: `doctor` passed with no Client, `list` header only. Site supplies trusted addresses, independent digests and approved software; IT resolves missing prerequisites. |
| Returning manual user | Discovery can miss standalone `native/current`; distinguish a pinned physical root, operator-only entry and zero Datastores | Manual JSON parsed and displayed as documented. Use existing name and verified pair, never refresh v1. Owner resolves an untrusted change or missing Client settings. |
| Creation approval, no Studies | No next action after an empty list; missing distinction between Profile relationships and visible catalogue | Browser approval and empty-state tests, synthetic empty workflow. Verify current grant and admission; site supplies registration details before any write. |
| Several Datastores | Match UUID before selecting key and profile, not Browser context or label | Synthetic two-row selection in one Deployment: wrong profile refused, correct pair advanced to missing-bootstrap refusal. Separate fixtures cover duplicate labels, Session mismatch and cleanup. |
| Disabled or unavailable service | Missing action could lead a returning signed user to overwrite settings | Browser tests distinguish hidden, empty, delayed and unavailable states. Keep existing entries; administrator handoff for new manual setup. No bypass. |
| Eligible signed route | Prepare independent review information, distinguish cancellation, preview sample, one-hour expiry and interrupted switch | Browser offer and download tests plus separate simulated import/refresh tests, including target withdrawal. No sample was imported as a site file. An approved site, issuer trust and actual matching installer/Client are still needed. |
| First login through exit | Missing concrete login checks, authorized read, partial-start cleanup and return to Profile | Compared CLI and Rust manual: login → daemon → profile → named Session identity → ping → Study list → authorized Dataset version listing → close, logout, stop, exit; Browser sign-out separate. Synthetic workflows test through listing and cleanup, not a real Dataset read. No R/Python compatibility inferred. |

### Destination map

Append each target to the reviewed edition's root. Local renders only:
`/dev/book/` candidate **7/7**, `/stable/book/` from Use tag `v0.1.0`
(`56ddb91`, 20 chapters) **0/7**. Both show version 0.1.0; do not use the
number alone. A stale chapter or missing fragment blocks that link. Do not
redirect Production to Development. Keep text guidance and ask the site for
the matching guide until published targets are verified.

- `index.html#workstation-setup`
- `access.html#after-approval`
- `access.html#current-permissions`
- `inventory.html#administrator-settings`
- `inventory.html#import-settings`
- `inventory.html#refresh-settings`
- `help.html#configuration-recovery`

Web `e1c84ca` (Browser 0.7.0 candidate) links both approvals to Profile,
not directly to the handbook. Profile setup is text, including **Already set
up?**; return via **Signed-in account → Profile**. WEB-5: the candidate
now has full conditional procedures, not just stops. Recheck the public link
map, build/rollback and real accessibility separately. For publication, Browser guidance now stays inside the public handbook
rather than linking to a private candidate revision.

### Compatibility and checks

- Compared Rust v0.19.0 (`3b153df`), RS-1 `9e5273bdbc` and updated release
  requirement `beef8ebbb5`. Local mdBook renders of the tag and updated tree
  resolved all 11 distinct Development Rust destinations. Four distinct RS-1
  return targets resolve in both Use renders; Rust links point at stable,
  so keep the original edition open. Tagged Rust's suggestion of a personal
  file is not applicable: **v0.19.0 is administrator-only**.
- Sequence 1 lists `x86_64-unknown-linux-gnu` Client 0.19.0 only, producer
  `324b0b9dd65cdf3886dad8933812f20a828064c1`. Installer `b213b2e` matches
  local installer bytes; catalogue scripts `9d95f15` match local scripts.
  This is not a fresh catalogue or archive verification. Missing, withdrawn
  or unverified target means stop. No Apple Silicon approval.
- Web's four connection-v1 fixture files match Use byte-for-byte (Web pin
  `c4f08e25`). Its ordinary contract pin `615a7917` and separate My Studies
  evidence `e7b1c046` still require Rust/Web reconciliation per RS-1. Keep
  `/session` at 2.0.0 and protected export operations at 2.2.0. No pins changed.
- `python3 tests/handbook.py` with mdBook 0.5.4 passed separately for
  Development (21 chapters) and archived Production, including Bash syntax,
  inventory parsing, public-content checks and rendered local links. Added
  regression checks for onward navigation, version labels and CLI listing.
  All ten `tests/*.sh` suites and Python connection (3), import-refresh (14),
  installer (26), client-release (25) and workstation-release (3) tests passed.
  A detached run timed out at simulated Ctrl+C; reran import-refresh in the
  foreground without changing the fixture. Web archive on Node 24: contract
  check (132 fixtures) and 413 tests passed; DOM canvas warnings are not
  screen-reader evidence.
- **Personalised downloads are mandatory for v0.19.1**, with default availability for admitted researchers unless disabled by the administrator (1 January product decision). Neither administrator setup nor disabled-site tests replace
  packaged and installed proof. RS-2 still needs published navigation,
  approved builds, current trust and catalogue, clean native WSL2 AMD64 and
  separately approved Apple Silicon checks, two identities and two Datastores
  on each required layout/site. Record timings, interventions, real CLI/C
  reads, revocation, recovery and sign-out independently. No live access,
  publication, native installation or companion checkout changes here.
