# USE-4 — Configure a Deployment by the appropriate route

Status: needs-triage

[Handbook PRD](../PRD.md) · P0 · Use inventory maintainer · Depends on
[USE-1](01-navigation.md) and [USE-2](02-software.md) · Estimate: 4–6 hours

## Acceptance criteria

- [ ] Keep [manual inventory](../../../book/src/inventory.md) available:
  administrator-issued `client.toml`, verified Deployment and Datastore
  identifiers, keys and Execution profiles. No personal download or automatic
  conversion of v1 entries. Explain what to ask support for if export is absent.
- [ ] On an approved enabled site only, describe Profile → Workstation
  configuration, eligible choices, equal names and UUIDs, explicit offer renewal
  after 120 seconds and separate Download. A private `workstation.tre` must be
  imported within one hour of issue; a new file, not a clock change, cures expiry.
- [ ] Show `tre-use import NAME FILE --origin HTTPS_ORIGIN` with safe examples.
  Choose a unique local alias, confirm the independently known Browser origin
  rather than the Runtime address or file contents, and explain the consent
  for public verification requests before the separate save decision.
- [ ] Review Deployment identity, Runtime, signer, exact active Client, bootstrap,
  complete selection and profiles. Never install implicitly. Explain `tre-use list`,
  `tre-use check NAME`, then `tre-use qualify NAME DATASTORE_KEY` with explicit
  profile where needed. Authentication and a Session are separate from import.
- [ ] Verify safe cancellation, wrong origin, invalid file, duplicate alias and
  already configured Deployment. Explain deletion of the download and trash
  after success. Give WEB-4 stable chapter anchors and mark unsupported routes.
