# Review a workstation release

For maintainers, **not** an installation procedure. The workstation scripts and
native Client have separate source revisions, licences and release decisions.
A successful check does not approve redistribution. Nothing here uploads files,
changes a Deployment or requires a public workflow to read a private repository.

## Workstation scripts

From the public repository, use a reviewed commit, not the working tree. Review
`git ls-tree -r "$revision" -- LICENSE VERSION scripts` for unexpected entries first.
Use a new private directory outside all checkouts. The following Bash example
uses a reviewed workstation release tag:

```bash
set -euo pipefail
umask 077
stage=$(mktemp -d)
tag=v0.1.0  # substitute the reviewed release tag
revision=$(git rev-parse --verify "refs/tags/$tag^{commit}")
test "v$(git show "$revision:VERSION")" = "$tag"
name=ahri-tre-use-$revision
git -c tar.umask=0022 archive --format=tar --prefix="$name/" "$revision" \
  -- LICENSE VERSION scripts > "$stage/$name.tar"
(cd "$stage" && sha256sum "$name.tar" > "$name.tar.sha256")
```

On a trusted Linux release machine, repeat the build and compare the bytes.
Check the embedded commit with `git get-tar-commit-id` and inspect the file list.
Smoke-test `./scripts/tre-use --version`, `./scripts/tre-use doctor` and `./scripts/tre-use list` from a fresh
unpacked copy with an empty home. Preserve [attribution](../README.md#licence-and-attribution)
in the release notes. Never publish a workstation directory or a wildcard of the
staging area.

The source release workflow does not publish these installer assets. A first
scripts-only catalogue (`clients: {}`) needs its own approved bootstrap, key
custody, installer digest and unchanged script asset. It needs no Client
and approves no Client or Deployment.

## Catalogue lifetime and installer handoff

Before issuing a catalogue valid for more than seven days, provide an immutable
URL for the revised `install.py` and its **new SHA-256 through an independently
authenticated channel**. Verify the exact bytes before running Python, even
though the catalogue public key is unchanged. Use this installer for the first
scripts installation: it copies itself into the installed tools for import and
refresh. Do not rebuild the scripts or Client archives for this change.

Older installers, including previously installed copies, reject lifetimes over
seven days. Reapplying the same scripts archive does not overwrite a different
embedded installer. Resolve any such conflict before rollout; do not edit the
installed tree or reset sequence history.

Choose the shortest practical validity period, at most 91 days (7,862,400
seconds). Renew before expiry with a higher sequence. A machine that has not
seen a withdrawal can still accept an older signed catalogue until it expires.

## Native Client candidates

Use the [offline preflight](../tools/review-client-release.py) from a trusted
checkout with its reviewed `install.py`, Python 3.9+ and a private, exclusive
staging directory. It reads archives without extracting or running them.
Choose **one** input below; never convert a workflow build into a fictitious
release snapshot. By default both targets must pass together. To review only
one, add `--target x86_64-unknown-linux-gnu` or `--target aarch64-apple-darwin`
to the reviewer command. A pass covers only the requested scope. It is not
provenance, a licence decision, or authority to publish or sign.

### Private post-attestation handoff

An authorized verifier must first verify the final archives **and** their
sidecars against the pinned producer workflow, approved main commit and one
attested invocation. The producer's pre-attestation build check is not enough.
Obtain the exact stable version, full source commit, invocation and SHA-256 of
the original report bytes independently through an authenticated channel.
Do not compute the expected digest from the copy under review. Stop on any
missing, stale or unconfirmed input. Keep the report, invocation and evidence
private; don't put them in public jobs, issues, logs or release assets.

Keep the report outside the staging directory. Preserve exactly one producer
folder `workstation-TARGET` per requested target, each with only its matching
`ahri-tre-VERSION-TARGET.tar` and `.tar.sha256`. No `source.json`.
Use a private terminal without tracing; the variables below are placeholders
for those independently reviewed inputs, not values to source from a file.

```bash
python3 -I tools/review-client-release.py "$stage" "$version" "$revision" \
  --handoff "$report" --report-sha256 "$expected_digest" \
  --expected-invocation "$expected_invocation"
```

The reviewer checks the raw report (at most 64 KiB) before parsing, requires
`promotion_authorized: false`, and matches exact names, sizes and hashes.
With `--target`, require a separately authenticated report with the same fields
and exactly two assets from one verified invocation. Never trim a paired report.
The default requires four assets from one invocation, not two combined reports.
The reviewer does not contact the producer or verify attestations itself.
Never retry a failed handoff as a published snapshot.

### Private owner-built Mac verification

The authorised Mac owner is trusted to build the reviewed source and sign
it. No second human observer is required. Obtain the owner's confirmation
through the existing authenticated private channel: independently approved
full candidate SHA on locked `refs/heads/release/client-macos-0.19.1`, clean
Client 0.19.1 checkout, build and signing invocation, seal, expected Developer ID leaf/team
and policy digest, accepted Apple job/ZIP/log, owner provenance digest and both
final names, sizes and SHA-256 values. Keep the evidence private. The unsigned
journal alone does not authenticate the builder.

Independently authenticate the private `macos-client-rehearsal.yml` dispatch
on that protected ref by the authorised owner. Recheck effective protection,
trusted workflow code, owner ID and restricted `MAC_CLIENT_CANDIDATE_SHA` against
independent records. Require branch tip, dispatch input, workflow and checkout
SHAs and signed source all equal, not the current main tip. Stop on movement or
uncertainty. Require **`owner-signed` mode only**, exact run
and attempt 1. The build job must be skipped. Match the successful
Ubuntu transfer's authenticated GHCR manifest and single immutable same-run
artifact ID to both receipts. These checks stay outside the common report.
Complete final review less than 24 hours after the original ACCEPT-LOG challenge;
SIGN to initial submission must still be under 24 hours. Apple may take days.
On expiry hold the original evidence; do not restart the journal. Both macos-15 and macos-26 must
pass signature, native compatibility, integrity and cleanup checks on this
pair. GitHub did not build it. Require both job summaries to give the same
report SHA-256 (`expected_digest`) before accepting the owner's reconciled
report. Confirm patch and update status separately. Do not take expectations
from the download or infer successful jobs from a digest.

Transfer the pair and report privately using the staging rules above. Use
this offline preflight and the producer's static archive audit on WSL:

```bash
python3 -I tools/review-client-release.py "$stage" "$version" "$revision" \
  --target aarch64-apple-darwin --handoff "$report" --report-sha256 "$expected_digest" \
  --expected-invocation "https://github.com/AHRIORG/ahri-tre-rs/actions/runs/$run_id/attempts/1" \
  --mac-policy-sha256 "$policy_sha" --mac-owner-sha256 "$proof_sha"
```

Both Mac flags are mandatory for this route. A build report, adjacent checksum,
rehearsal, draft or published snapshot cannot replace this check. Do not drop
flags on refusal. Require `owner-built, hosted compatibility review` in the result.
The native and publication gates below still apply.

### Published stable producer snapshot

Use a private, trusted release machine with GitHub CLI read access. Review the
exact stable tag and full commit independently in the upstream checkout. Stop
if a tag is missing, withdrawn, superseded for security reasons or moved. Do not
substitute the latest release. Use a fresh snapshot of the release metadata,
not a file from the archive. This example is for **inspection only**; it does
not designate a compatible or approved Client.

```bash
set -euo pipefail
umask 077
stage=$(mktemp -d)
repo=AHRIORG/ahri-tre-rs
version=0.18.2
revision=$(git -C ../ahri-tre-rs rev-parse --verify "v$version^{commit}")
test "$(gh api "repos/$repo/commits/v$version" --jq .sha)" = "$revision"
gh api "repos/$repo/releases/tags/v$version" \
  --jq '{id,tag_name,draft,prerelease,immutable,assets:[.assets[]|{id,name,size,digest}]}' \
  > "$stage/source.json"
for target in x86_64-unknown-linux-gnu aarch64-apple-darwin; do
  file=ahri-tre-$version-$target.tar
  gh release download "v$version" -R "$repo" --dir "$stage" \
    -p "$file" -p "$file.sha256"
done
python3 -I tools/review-client-release.py "$stage" "$version" "$revision"
```

For a single target, restrict the download loop to that target and pass the
same `--target` to the reviewer. The producer snapshot still identifies the
exact stable `vVERSION` release, not a workstation distribution tag.

### Common checks

Check each sidecar against its own authenticated identity and require the
lowercase tar digest, two spaces, exact tar basename and LF. The preflight
checks each selected candidate manifest, Client-only roles, ABI and bootstrap versions,
platform libraries, dependency reports, notices and candidate SPDX identity.
It rejects rehearsal packages even when the build profile is `release`. Retain
the full producer audit separately; these checks do not establish licence
coverage or prove runtime behaviour. Run `python3 tests/client-release.py`
with synthetic fixtures to exercise all input modes.

Only `ahri-tre` and `ahri-tred` are expected in `bin/`. An installer that
selects a Client role at install time does **not** make a mixed archive suitable
for publication: every member would already be public. Request dedicated
Client-only builds from the producer. Do not strip files, reuse an old checksum,
or publish an administration installer to work around the packaging boundary.
The producer must support the Client install, registration, upgrade and removal
procedures with the approved distribution channel.

## Apple Silicon acceptance boundary

**Policy:** Apple Silicon Macs running macOS 15 Sequoia or later, with current applicable security updates.

Record actual patch, build, architecture and applicable security update status
at qualification. The 15.0 deployment target is not proof of operation on that
patch. Private producer checks on macos-15 and macos-26 must compare the same
archive from one trusted source, run and attempt. The owner's macOS 27 check
is separate. Developer images and ad hoc rehearsals prove neither clean
consumer installation nor an eligible release. A separate fully patched clean macOS 15
consumer host is not required for release. This is not a clean-host pass or
an exemption from applicable security updates. Online Apple ticket verification
is sufficient; retain the public tar and checksum. Require Gatekeeper checks
on the actual quarantined download. Review the floor when security maintenance or test
infrastructure changes. Require independent final signed-byte verification,
clean lifecycle and interactive acceptance; record binding and agent results
separately. Do not select development artifacts or relax installer checks.

## Separate publication decision

The authorised release owner may also be the designated catalogue key
custodian. One explicit distribution decision can cover multiple qualified
platforms and the exact catalogue update. No second approver is required by
this process. Technical success, Apple signing and approval to distribute are
separate matters. This does not replace redistribution clearance or applicable
Governance and Security review.

Serialise catalogue updates with workstation and other Client publications.
Start from the latest independently verified signed state and history, not a
saved proposal. Preserve unrelated entries including Linux Client 0.19.0.
Reserve no sequence. Recheck immediately before signing; if the base changed,
stop, rebuild the proposal and renew exact approval. A Mac-only addition uses
`client-v0.19.1-aarch64-apple-darwin`, not a change to the Linux release.

1. Review **every** file, not just `bin/`: installer behaviour, libraries,
   schemas, licences, dependency notices, SBOM, build paths and private material.
   The preflight checks structure, not software behaviour or legal clearance.
   The workstation CC licence does not relicense the native Client. Obtain
   explicit redistribution approval for each component and preserve notices.
2. Verify build provenance independently. Two checksums from one GitHub release
   detect changed bytes against a captured snapshot; they do not prove who built
   them. Record the exact source revision, target, sizes and digests for each
   archive and sidecar. Bind them privately to the release and asset IDs or authenticated
   report digest and invocation, verification evidence and named approvals.
   Recheck these identities before promotion. Any changed bytes, including
   platform signing changes, require fresh audit, provenance and acceptance.
3. For each target, require native acceptance including registration and
   recovery on WSL2 AMD64 for Linux or Apple Silicon for macOS. For macOS also
   require Apple Developer ID signing, notarisation and Gatekeeper checks on
   the final build. **Stop** for any target without its results, current
   provenance and recorded redistribution and disclosure decisions for every
   shipped file. Before promotion record approval of the exact assets and
   proposed catalogue, including sequence and expiry. Any changed inputs
   require renewed review and approval.
4. For independent releases, publish each approved unchanged archive and
   sidecar under `client-vVERSION-TARGET`. Keep shared `client-vVERSION` for
   releases published together. Never amend an immutable release. Do not mark
   Client releases as GitHub's Latest: the handbook workflow expects the latest
   release to be a workstation `vVERSION` tag. Verify anonymous retrieval of
   every listed archive and sidecar against the reviewed identities. Only then
   may the custodian locally sign a higher-sequence catalogue with the
   exact producer revision and approved targets' tar sizes and digests. Keep
   the version's revision and tag layout fixed. No private evidence or sidecar
   fields belong in the catalogue. Publish the catalogue and signature together
   and verify the public result. Stop on any mismatch.
   Withdraw a target by omission at a higher sequence; omit the version if
   none remain. Test changed bytes, missing target, rollback and withdrawal
   refusals. Deployment trust, Client pins and connection export are separate
   decisions.

See the [release catalogue contract](contracts/releases-v1/README.md) for the
proposed signed metadata, immutable asset names and withdrawal rules.

## First release decisions

- Keep the Python installer for now. Investigate a small, independently
  verifiable bootstrap for machines without a suitable Python interpreter.
- Offer missing dependencies with an explicit review and consent step. Never
  silently elevate privileges or change host security settings. The prototype
  currently reports missing tools; it does not install them.
- Keep the release signing key in institutional custody, outside the public
  repository and ordinary CI. Confirm the named custodian, recovery procedure
  and independently authenticated public-key fingerprint before release.
- Start with a workstation-only release (`clients: {}`) after verifying bootstrap
  trust, signing arrangements and platform readiness. No native artefact or
  Deployment settings belong in it. Add Client versions only after the separate
  checks above. The embedded public key does not publish or approve assets.
