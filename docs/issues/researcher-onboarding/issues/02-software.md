# USE-2 — Distinguish approved installation from a public clone

Status: ready-for-agent

[Handbook PRD](../PRD.md) · P0 · Use installer and handbook maintainers
· No dependencies · Estimate: 3–4 hours

## Acceptance criteria

- [ ] Correct [tools](../../../book/src/handoff.md), [Client](../../../book/src/client.md),
  [compatibility](../../../book/src/compatibility.md), WSL2 and Mac chapters.
  A clone can support manual workflows but is not an authenticated managed
  installation. Show how to identify the invoked tool when both are present.
- [ ] Link to the correct Rust standalone procedure, separate from an existing
  administrator-managed installation. Explain independent installer digest,
  `python3 -I install.py --check`, tools and exact Client previews, separate
  apply consent and revalidation. Refuse expired, withdrawn or absent targets;
  never infer a compatible Client from the scripts version or install latest.
- [ ] Include Python 3.9+, isolated `cryptography`, `tomli` before 3.11 for
  import, curl, OpenSSL and platform prerequisites. Distinguish WSL2 namespace
  isolation from native Apple Silicon registration and idle checks. Explain
  `doctor`, checking a trusted physical root and retaining the original receipt.
- [ ] Walk no Client, one trusted installation, multiple versions, missing
  dependencies and missing platform. Test with synthetic inputs; no real
  install, entitlement or Mac support claim from a dependency check.
