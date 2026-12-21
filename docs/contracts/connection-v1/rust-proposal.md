# Issue signed workstation configuration for admitted Browser visitors

Status: needs-triage

**Target:** `ahri-tre-rs` · `docs/issues/workstation-connection/PRD.md`.
**Contract:** `AHRIORG/ahri-tre-use`, `docs/contracts/connection-v1/`.
Use the same reviewed revision as the Browser consumer.

## Problem and outcome

An admitted visitor needs to configure a workstation without receiving
Application configuration, editing files or asking an operator to assemble
settings. Discovery indicates readiness, not admission. A person granted Study
creation permission may have no accessible Studies. Do not derive eligibility
from My Studies, Study access history or a Browser-selected Datastore.

Provide the two authenticated operations in section 1 of the contract and a
separately published current trust document (section 2). A successful download
prepares a future connection; it must not open a Session, mint a Runtime login,
change permissions or require custodian mode.

## Proposed implementation sequence

1. **Agree authority and publication.** Apply ADR-0006 and ADR-0015. Web owns
   same-origin HTTP, protected visitor identity and request checks. Add narrow
   stable-protocol operations to the Trusted runtime; do not give Web direct
   PostgreSQL, Lake or signer access. Agree protocol negotiation, disabled-site
   behaviour and HTTP error mapping with the Browser owner. Review what the
   public trust endpoint will disclose before enabling export at a site.
2. **Offer eligible choices.** Implement `GET /browser/workstation/datastores`.
   Derive the visitor from the protected session, not the Web service identity.
   Keep admission reads behind `ahri_tre_pgmeta` and policy in the application
   workflow. Intersect ready Datastores, current admission, export policy and
   applicable Execution profiles. Return only UUID and Browser name per choice.
   Distinguish an empty result from unavailable authority.
3. **Issue one signed file.** Implement `POST /browser/workstation/connection`.
   Accept UUIDs only; reauthorize the entire selection at issuance. Resolve
   authoritative key, UUID, display name and allowed profile bindings from the
   same configuration revision. Use the exact accepted bootstrap bytes, not
   a reconstruction or the original installer handoff after trust rotation.
   Use `ahri_tre_config` validation, a dedicated signing capability through
   `ahri_tre_secrets` and a maintained Ed25519 library. Never log the payload.
   Fail closed if the accepted revision changes or any selected binding fails.
4. **Publish and rotate trust.** Serve the allowlisted, non-cacheable JSON at
   `/.well-known/ahri-tre-workstation-v1.json` on the Browser origin, without
   authentication or redirects. Coordinate the signer, bootstrap digest, one
   exact approved Client release and revision. Disable issuance on divergence.
   Test withdrawal, CA rotation, key rotation and restoration without revision
   rollback. Never reuse the release, TLS or recovery signing key.
5. **Document and hand off** after steps 1–4. Update the protocol inventory,
   Browser HTTP contract, governance guide, integrator Client handoff and
   operator rotation/recovery guidance. Provide pinned consumer fixtures and
   safe errors; confirm the workstation and Browser owners agree before release.
   Run `scripts/check-ticket.sh docs` for documentation and the repository's
   required code and integration checks for implementation work.

## Acceptance

- Exercise the shared `cases.json` **offer** and **issue** cases through HTTP
  and the Trusted runtime, including two visitors and two Datastores. One lost
  admission between requests denies the entire download. Unknown and forbidden
  selections are indistinguishable. No secret, personal or Study fields leak.
- Match `choices.example.json` and `selection.example.json`. Verify the shared
  `package.example.json` using `trust.example.json` at the fixture clock.
  For producer tests use fresh test-only keys; compare decoded fields and verify
  signatures, not equality to a signature produced by another key.
- Cover **verify** cases for exact bytes, one-hour validity, malformed fields,
  trust changes and cross-Deployment mismatches. Check admission loss at
  **qualify** still denies live access. No changes to ordinary Discovery,
  My Studies, admission grants or existing manual handoff.
