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

## Native Client candidates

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
python3 tools/review-client-release.py "$stage" "$version" "$revision"
```

The [offline preflight](../tools/review-client-release.py) needs Python 3.9+.
It checks the exact pair against GitHub sizes and SHA-256 digests, then checks
the upstream checksum files, manifest identity, required notices and `bin/`
contents. It reads tar members without extracting or running them. A nonzero
exit blocks **both** targets. Run `python3 tests/client-release.py` to exercise
these checks with synthetic fixtures.

Only `ahri-tre` and `ahri-tred` are expected in `bin/`. An installer that
selects a Client role at install time does **not** make a mixed archive suitable
for publication: every member would already be public. Request dedicated
Client-only builds from the producer. Do not strip files, reuse an old checksum,
or publish an administration installer to work around the packaging boundary.
The producer must support the Client install, registration, upgrade and removal
procedures with the approved distribution channel.

## Separate publication decision

1. Review **every** file, not just `bin/`: installer behaviour, libraries,
   schemas, licences, dependency notices, SBOM, build paths and private material.
   The preflight checks structure, not software behaviour or legal clearance.
   The workstation CC licence does not relicense the native Client. Obtain
   explicit redistribution approval for each component and preserve notices.
2. Verify build provenance independently. Two checksums from one GitHub release
   detect changed bytes against a captured snapshot; they do not prove who built
   them. Record the exact source revision, release and asset IDs, targets, sizes,
   digests, verification evidence and approval privately. Recheck the source
   release and asset identities before promotion; restart review on any change.
3. Qualify both supported platforms natively. Publish only explicitly approved,
   unchanged files with a verifiable release catalogue binding each exact version
   and target to its digest. Never accept a download URL from a connection
   package. Do not enable unattended installation without an independently
   trusted catalogue and a way to withdraw a release.
4. After separate approval and publication, verify anonymous downloads on both
   platforms against trusted digests. Check refusal for a changed byte, missing
   build or withdrawn version. Never replace bytes under an approved version.

See the [release catalogue contract](contracts/releases-v1/README.md) for the
proposed signed metadata, immutable asset names and withdrawal rules.

## First release decisions

- Keep the Python installer for now. Investigate a small, independently
  verifiable bootstrap for machines without a suitable Python interpreter.
- Offer missing dependencies with an explicit review and consent step. Never
  silently elevate privileges or change host security settings. The prototype
  currently reports missing tools; it does not install them.
- Keep the release signing key in institutional custody, outside the public
  repository and ordinary CI. A named custodian and recovery procedure still
  need to be established.
- Start with a workstation-only release (`clients: {}`) after verifying bootstrap
  trust, signing arrangements and platform readiness. No native artefact or
  Deployment settings belong in it. Add Client versions only after the separate
  checks above. These decisions do not enable the production key or publish assets.
