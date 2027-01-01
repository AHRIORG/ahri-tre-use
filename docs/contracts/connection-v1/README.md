# Deployment connection package v1 — workstation agreement

The [shared host route](../shared-workspace.md) uses this inventory after verification.
Import and refresh do not establish a Runtime login. Disconnect before changing
settings or Client installations; no Session reference belongs in the handoff.

**Development agreement; cross-project qualification pending.** Personalised
Browser downloads are mandatory for the upcoming v0.19.1 release, defaulting to available for
authenticated, admitted researchers unless disabled by an administrator. They are unavailable in v0.19.0: use
[administrator settings](../../book/src/inventory.md#administrator-settings).

The installer pins a catalogue verification key. That key does not authorize
live imports, a Client or a Deployment. This is a contract for implementers, not
installation instructions. Keep using the [current handoff](../../book/src/inventory.md).

An admitted person chooses Datastores in the TRE Browser and downloads one
private file for one [Deployment](../../../GLOSSARY.md). The workstation can
then prepare an inventory entry without SSH, GitHub credentials or manual edits.
The file is **not** a login, a portable grant, an installer or an inventory.
A signature authenticates the contents; it does not hide them.

## Agreed scope

- **Profile → Workstation configuration** is available to signed-in visitors
  on enabled sites, even without a selected Datastore. Setup help remains
  independent of download availability.
- One download covers one Deployment and a non-empty subset chosen by the user.
- Verify independently against the known Browser HTTPS origin. Publication of
  verification metadata requires the Deployment owner's disclosure approval.
- A download is valid for one hour from issuance. Expiry prevents import, not
  continued use of a previously installed configuration.
- Pin one exact Client version per Deployment, shared across platforms. This
  pin does not approve either build. Import and refresh require the exact local
  target in the signed [release catalogue](../releases-v1/README.md).
- Coordinate the [Rust exporter](rust-proposal.md) and [Browser Profile download](browser-proposal.md)
  against this contract and the same fixtures. Neither proposal schedules a release.

## 1. Offer and issue the download

For the conditional Rust producer contract (reviewed at `beef8ebbb5`),
ordinary `/session` stays at 2.0.0. Only the two protected same-origin export
operations below use 2.2.0. Require the current login context and capability;
POST also echoes the offer and revision in headers. The offer lasts 120 seconds;
renewal never submits a selection. This comparison is not a new contract pin.

| Operation | Contract |
| --- | --- |
| `GET /browser/workstation/datastores` | Return [eligible choices](choices.example.json) for the current visitor. No eligible choices is a successful empty list, not an outage. |
| `POST /browser/workstation/connection` | Accept only [a selection](selection.example.json) of 1–128 distinct Datastore UUIDs. Return the [signed file](package.example.json) as `application/json`, attachment `workstation.tre`. No partial success. |

- **`ahri-tre-rs`** derives identity solely from the protected Browser session.
  The Trusted runtime checks readiness, **current Datastore admission**, export
  policy and at least one allowed profile bound to that Datastore. Study access
  and Study creation approval may each provision admission. Neither approval
  history, public Study visibility, My Studies nor ordinary Discovery proves it.
  Leave those existing operations unchanged.
- **`ahri-tre-web`** offers the action after either admission route and later
  for another computer or refresh. Show **Datastore names**, disambiguating
  identical names with UUIDs. Send only the selected UUIDs. Do not send an
  identity, key, profile, origin or trust settings. Save response bytes unchanged;
  do not construct or persist the package in Browser storage.
- **`ahri-tre-rs`** rechecks every selection on POST, including after an earlier
  successful GET. Admission is checked separately for each Datastore, not
  in a shared snapshot. A denial at a final check rejects the whole selection;
  later withdrawal may not stop delivery. Resolve all bindings and the **current accepted** Client
  bootstrap in one consistent Deployment revision. Refuse changed or incomplete
  state. Use 400 for malformed selection, 401 for expired login, the same 403
  for unknown or ineligible choices, 404 for disabled, 429 for rate limiting,
  503 for unavailable authority. Never return
  a package on error. Both operations use `Cache-Control: private, no-store`;
  keep bodies, identifiers, credentials and certificates out of diagnostics.

## 2. Establish trust independently

**First use:** the person supplies their known HTTPS TRE
Browser origin, e.g. `https://tre.example.org`, independently of the file.
The workstation explains and requests approval for a metadata fetch from
`/.well-known/ahri-tre-workstation-v1.json` at that origin. Use system HTTPS
trust, no redirects, cookies, Client credentials or parameters. Never derive a
network destination or a verification key from an unverified file. This assumes
the institution controls that HTTPS origin; it does not defend against its
compromise. Do not bypass certificate checks for a private site.

The Deployment owner publishes only [current trust metadata](trust.example.json):
`issuer` (canonical Browser origin), `deployment_id`, `revision`, `signer` (32 raw
Ed25519 public-key bytes in standard padded Base64), `bootstrap_sha256` and
`client_version`. No Datastore list, personal identity or Runtime endpoint. This
**unauthenticated** read is part of the default design, subject to institutional
Governance and Security review. If this disclosure is unacceptable, disable downloads.
Never use trust-on-first-use from the download.

Require a fresh, non-cached response at import and refresh. Match the known
origin and, for refresh, the pinned Deployment and issuer. Fail closed on
unavailable or withdrawn metadata. The signing key is dedicated to this purpose,
held by the trusted exporter, never the Browser, Client, TLS CA or release signer.
Coordinate publication and issuance. Increment the positive revision when
signer, bootstrap, Client pin or authoritative bindings change, **not** for each
visitor or subset. Publish only the current key and revision. Retire the previous
key on rotation; require a new download. Never roll back a revision after restore.

## 3. File and signed fields

One UTF-8 JSON object, at most 1 MiB; no archive or extraction. Reject duplicate
members, unknown or missing fields, wrong types and trailing documents throughout.
Use canonical lowercase non-nil UUIDs. Integers are exact JSON integers up to
`2^53−1`. Base64 means standard alphabet with required padding and no whitespace.

The outer object has **only** `payload` and `signature`, both Base64. Verify the
64-byte Ed25519 signature over the **exact decoded payload bytes** using the
independent public key and a supported library. Do not reserialize JSON, sign a
checksum or negotiate algorithms. Parse the verified UTF-8 JSON object:

| Required fields | Owner and rules |
| --- | --- |
| `kind` | Exactly `ahri-tre.connection.v1`. Independent of Client, inventory and Web protocol versions. |
| `issuer`, `deployment_id`, `revision` | Exporter; match all three against current metadata. Browser and Trusted runtime origins may differ. |
| `issued_at`, `expires_at` | UTC Unix seconds. Require `0 <= issued_at <= now < expires_at` and `expires_at == issued_at + 3600`. The one-hour window limits import, not Session duration. |
| `client_version` | Exact approved native Client version, no `v` prefix, matching metadata. No release range, URL, command or implicit `latest`. |
| `client_toml`, `bootstrap_sha256` | Exact UTF-8 string of the accepted `client.toml`; lowercase hex SHA-256 over its UTF-8 bytes after JSON decoding. Keep line endings and final newline. Match both signed and independent digests, not a normalized configuration fingerprint. |
| `datastores` | Trusted runtime: 1–128 records, one per selected UUID. See below. |

Use native bootstrap validation, not a shell approximation. Allow only `version`
(integer 1), matching `deployment_id`, canonical HTTPS `trusted_runtime_origin`
and non-empty `deployment_ca_certificates` of public PEM CAs. Never export
Application `config.toml`, keys for signing or login, tokens, personal or Study
data, administration settings, paths or executable instructions.

Each record has **only** `datastore_id` (UUID), `display_name` (Browser label),
`datastore_key` (configuration identifier), and `execution_profiles` (non-empty
array of allowed profile identifiers). Names are nonblank, without control
characters; duplicates are valid. Keys and profiles are non-empty, without
whitespace, controls or a leading `-`. IDs and keys are each unique across the
file. A profile occurs once across all records. The exporter resolves bindings
from effective configuration, never from the label. Do not infer a key from a
profile listing or an observed Session.

## 4. Import and refresh (`ahri-tre-use` prototype)

The CLI syntax is `tre-use import NAME FILE --origin HTTPS_ORIGIN` or
`tre-use refresh NAME FILE`. Use a private terminal. Import takes the known
Browser origin separately; refresh uses the saved issuer and cannot change
it. Neither command installs software. They require the authenticated
[installer](../releases-v1/README.md), the exact separately installed and
active Client, and Python 3.9+ with `cryptography` and (before 3.11) `tomli`
available to `python3 -I`. Manual v1 settings require neither import module.

The first prompt authorizes public trust and release requests. Review the
Runtime, Deployment, signer, bootstrap digest, version and **entire** selection.
Compare UUIDs for duplicate labels; later use the key and, if necessary, an
explicit Execution profile. Consent is conditional on a current signed
catalogue, the authenticated archive's `verify` action, offline C ABI 2
bootstrap parsing, staged `check` and fresh origin trust. The Client path is
the verified physical version, not `current`. No automatic migration of v1.
A matching refresh still verifies, but does not rewrite either file.

The v2 record adds `issuer`, `revision`, `signer`, each Datastore's
`display_name`, `bindings` (selector digest to UUID) and `revision_bindings`
(UUID to current-revision record digest). These private conflict checks do
not authorize removed selections. Keep both files private. Do not edit them
during use. The installer and inventory locks coordinate these tools, not
other native callers; stop those first. Unsupported atomic directory exchange
fails closed. After interruption check `tre-use list` and `tre-use check NAME`
before retrying. A hard stop can leave private hidden staging files. Delete
the downloaded file and empty the trash after success.

### Acceptance rules

1. Validate the file and current trust as above before using its settings.
   Check the exact Client version against the independently verified release
   catalogue for the local platform. Reuse only a verified installation or ask
   separately before installing. Never execute discovered paths on trust alone.
2. Show the Deployment identity, Runtime origin, release and named Datastores
   with profiles. Require an explicit choice for duplicate labels or multiple
   profiles. Keep existing key selectors unambiguous. The user supplies the
   local Deployment name; the workstation resolves `client.root`.
3. Propose inventory **v2**, retaining v1 reads unchanged. Map `client_version`
   and `bootstrap_sha256` into `client.version` and `client.bootstrap_sha256`;
   map `datastore_id → id`, `datastore_key → key`, retaining `display_name` and
   `execution_profiles`. Store issuer and revision locally. Keep `deployment_id`
   and the exact `client.toml` alongside the record. Preserve local description
   and `server` settings. Do not feed the download into the [v1 parser](../../../scripts/inventory.jq).
4. Match by Deployment UUID, not name. Reject lower revisions, changed issuer,
   changed trust at equal revision, key reuse for a different UUID or a profile
   silently reassigned to another Datastore. A different subset at the same
   revision is valid. Show additions, removals, changed bindings, trust and
   software before replacing the selected set; never silently merge stale grants.
   An identical refresh is a no-op. Require separate recovery for identity changes.
5. Stage files privately (directories 0700, files 0600), refuse links and busy
   workflows, run the equivalent of local `check` on the staged pair and commit
   atomically after confirmation. Preserve the previous entry until the switch.
   An interruption after the switch can leave the complete replacement visible
   without a success message; inspect the saved pair before retrying. Don't
   retarget a managed Client during a trust change. Prompt to remove the private download after successful import.
6. No login on import. A later `qualify` needs a fresh Client login and Session.
   Enforce current admission even after successful import. Compare Deployment ID,
   Datastore key and UUID against independent expectations before catalogue access.
   Expiry does not log anyone out; revocation cannot be undone by reimporting.

## 5. Shared review and acceptance

Use the [synthetic cases](cases.json) at the fixed test clock, not wall time.
The example issuer, CA and signer are test-only; **never install or trust them**.
Inspect the signed contents without executing them (decoding is not verification):

```bash
jq -r .payload docs/contracts/connection-v1/package.example.json | openssl base64 -d -A | jq .
```

For the upstream handoff, pin the same reviewed `ahri-tre-use` commit and
`docs/contracts/connection-v1/` path in both proposals before filing. Do not
use a floating branch or copy private examples. The successful sequence is
`choices.example.json` → `selection.example.json` → `package.example.json`;
`trust.example.json` is acquired separately, not inside the download.
`cases.json` describes expected behaviour, not an executable test suite.

Before release, agree a single revision across all three projects.
Rust owners confirm export authority, accepted bootstrap source,
key custody and binding policy; Browser owners confirm placement and response
handling; workstation and release owners confirm first-use trust, rotation,
validity, Client catalogue and refresh semantics. Pin fixtures in each project's
contract tests after review. Synthetic agreement alone does not qualify the release.
