# Public release catalogue v1

**Distribution contract, not proof of current availability.** The first
[signed catalogue](../../../releases/catalogue-v1.json) lists only Linux Client
0.19.0 for WSL2 AMD64. Require a fresh verified selection for the exact target;
a committed snapshot is not installation authority. The
[installer](../../../install.py) pins the catalogue verification
public key. The pin alone does not approve a catalogue, Client or connection. The
[example](catalogue.example.json) is synthetic, expired and deliberately unsigned.
Do not publish it or use it as an allowlist.

Client versions are independent of Server, administration and workstation tools.
Equal numbers imply neither common source, timing nor compatibility. Client
0.19.1 is reserved for Apple Silicon, **not approved by this reservation**.
If qualified, add it under its own revision and `per-target` tag without
changing Linux 0.19.0, its revision, tag, eligibility or bytes. A workflow run
is build evidence, not a Client version or a catalogue sequence.

## Two independent decisions

The [connection package](../connection-v1/README.md) can request a specific
Client version. Only this catalogue can authorize the corresponding bytes for
installation. Neither supplies executable instructions or an arbitrary URL.
Installing workstation scripts needs no Deployment, Client, login or GitHub
account. Selecting a Client is a separate operation requiring explicit consent.

## Bootstrap and trust

1. Release owners review the exact `install.py` bytes and independently
   confirm its dedicated RSA-3072 public key (PEM SubjectPublicKeyInfo).
   Protect the signing key
   outside the public workflow. Never reuse a Deployment, TLS or connection
   package key. Never take a verification key from an asset or CLI argument.
2. Publish an immutable installer URL and supply its SHA-256 through an
   **independently authenticated** channel. Download with HTTPS `curl` to a
   file. Check the exact digest **before** starting Python. Never pipe network
   input to a shell. A checksum beside the download is not independent trust.
3. Fetch `releases/catalogue-v1.json` and `releases/catalogue-v1.json.sig`
   from `https://raw.githubusercontent.com/AHRIORG/ahri-tre-use/main/`.
   The signature is binary RSA PKCS#1 v1.5 with SHA-256 over the exact JSON
   bytes, including any final newline, verified with `openssl dgst -sha256
   -verify`. No JSON reserialization. Maximum sizes: 1 MiB and 1 KiB. Reject
   any failed request, signature or schema check. No unsigned or cached fallback.
4. A key change requires a newly reviewed bootstrap, a new independent digest
   and explicit user verification. In an incident, stop promotion, notify
   users and revoke the old bootstrap via that trusted channel. A compromised
   key cannot be safely replaced solely by publishing a new catalogue.

## Exact JSON shape

UTF-8, one JSON object, no unknown or duplicate keys. See the
[complete synthetic example](catalogue.example.json).

| Field | Required meaning |
| --- | --- |
| `schema` | `ahri-tre.releases.v1` |
| `sequence` | Positive integer, increasing for every new signed document, including renewals |
| `issued`, `expires` | Integer Unix seconds, `issued <= now < expires`, `expires - issued <= 7862400` (at most 91 days) |
| `workstation` | Reviewed public Git `revision` and one `asset` for both systems |
| `clients` | Object keyed by exact numeric `MAJOR.MINOR.PATCH`, no `v` prefix. Empty is valid for scripts-only distribution. |
| Each Client | One immutable producer `revision` for the version, `targets`, and optionally `tag_layout` |
| `targets` | Nonempty object mapping `x86_64-unknown-linux-gnu`, `aarch64-apple-darwin` or both to assets. No other keys. |
| `tag_layout` | Omit for a shared version tag (as in the example). The only explicit value is `"per-target"` for independent tags. |
| Each `revision` | 40 lowercase hex characters, identifying the full source commit |
| Each asset | `size` in bytes (positive integer, at most 1 GiB), `sha256` (64 lowercase hex characters) |

For every `--apply`, under an exclusive per-user lock, retain the highest
verified sequence and SHA-256 of its document, even if selection or download
then fails. Refuse a lower sequence or different bytes at the same sequence.
Preview checks saved state without advancing it. Only a listed target is
approved. To withdraw one platform, omit its target in a higher sequence;
remove the version when no targets remain. **This is not immediate
revocation:** a first-use or previously offline machine that has not recorded
the withdrawal can accept an older signed catalogue until its expiry, up to
91 days after issuance. Use a shorter lifetime when a shorter withdrawal
window is needed. Renew before expiry with a higher sequence. A withdrawal
does not uninstall software or change live access. Preserve sequence history
across renewals and key rotations.

## Immutable assets

Construct paths only under `https://github.com/AHRIORG/ahri-tre-use/releases/download/`:

| Role | Relative path |
| --- | --- |
| Scripts | `workstation-REVISION/ahri-tre-use-REVISION.tar` |
| Client, shared tag | `client-vVERSION/ahri-tre-VERSION-TARGET.tar` |
| Client, `"tag_layout": "per-target"` | `client-vVERSION-TARGET/ahri-tre-VERSION-TARGET.tar` |

For independent publication, choose `per-target` from the first approval.
Publish each tar and its `.sha256` together under its own immutable tag. Add
another approved target at a higher sequence without moving the first. Never
infer the layout from the target count or probe a second URL. A shared tag
must already contain every asset to be listed from it. Do not append to it.

Before signing, compare with the full release history, including withdrawals.
Keep the same source revision and layout per version and identical bytes per
version and target. For a different revision, layout or replacement build,
use a new version. The installer checks the current signed document and
sequence, not the publisher's history. Existing paired entries remain valid.
Older paired-only installers reject a catalogue containing a subset or the new
field, even for scripts. Distribute the independently authenticated updated
bootstrap before using those features.

Never choose `latest`, a nearby version, an administration bundle or a
cross-platform fallback. Verify size and SHA-256 before unpacking anything.
Use plain tar with one directory matching the filename without `.tar`; no
links, devices, sparse members, duplicate files or path traversal. Do not
reuse a published tag, version or filename for different bytes.

Before signing, follow [release review](../../release-review.md) for the
workstation and each included Client target. Scripts-only `clients: {}` does not
require or approve a Client. The published snapshot and private verifier
handoff are alternative maintainer inputs, never catalogue fields. Preflight
cannot authorize redistribution. Require separate approval of unchanged final
bytes and anonymous checks of each archive and sidecar before listing its target.
Retain provenance, redistribution approval and the complete file review privately.
Public release entries must include no credentials, Deployment details or
private build paths. Publish the approved
assets before advancing the catalogue; update catalogue and signature together.
If the network serves mismatched revisions, fail closed and retry later.

## Shared-workspace delivery

The immutable installer at Use `87c0143ef14f782c90262c73bef46e5177c7e8da`
accepts both historical layouts and the workspace layout. The old `b213b2e1`
installer rejects the latter. Authenticate the new bootstrap independently;
no compatibility fallback or in-place script edits. The matching tools archive
contains `LICENSE`, `VERSION` and the tracked `scripts/` tree from the reviewed
revision, including the workspace module and project skill. Test the actual
archive with the matching bootstrap in a clean account. Verify both the installed
helper and the copied project skill against that revision.

Catalogue 1 still selects earlier tools. Before claiming delivery, publish the
reviewed tools and sidecar, advance the signed catalogue without changing the
Linux Client 0.19.0 identity, and verify a fresh preview and installation. Retain
the exact new catalogue digest with each Server generation. Publish the matching
handbook including the seven Browser headings, shared route and recovery before
exposing Production Browser links. A local build proves none of those public steps.

## Prototype and restart rules

Run `python3 -I install.py --check` from a trusted checkout for a local tool
check. This checks command availability, not Client registration or isolation.
The prototype requires Python 3.9+, curl, OpenSSL and the normal workstation
prerequisites. It does not install system dependencies or run `sudo`.

Unlike `--check`, preview and apply request a catalogue and fail closed
without a valid signature. After bootstrap and catalogue approval,
`python3 -I install.py` previews the scripts; `--client VERSION` selects only the exact native Client.
`--apply` explicitly authorizes that operation using the current catalogue.
Preview is not a reservation: the catalogue is fetched again. The offline tests use synthetic inputs.

- **Scripts:** stage under `~/.local/share/ahri-tre-use/installer`, use a
  digest-named tree and atomically replace only the managed `~/.local/bin/tre-use`
  launcher. The launcher invokes the real script by path so relative helpers
  still work. For shared-workspace delivery include `scripts/lib/workspace.py`
  and `scripts/skills/ahri-tre/SKILL.md` together in the reviewed file set.
  The installer also recognizes older exact layouts. A launcher or previous
  project copy alone does not prove the new commands or skill are available.
  The archive contains the reviewed scripts, not `install.py`;
  the installer copies its own authenticated bytes into that tool tree for
  later catalogue checks by `tre-use import` and `refresh`. Both use the same
  91-day maximum. The separate connection download still expires after one hour.
  Old releases stay on disk. Retry an interrupted download; never overwrite an
  unrelated launcher. Run `tre-use doctor` after activation.
- **Client:** the producer-owned `install.sh --role client ABSOLUTE_PREFIX`
  owns registration, any foreground elevation, receipts, idempotent reuse and
  recovery. Before installer or import verification code runs, check the
  catalogue-authenticated archive for non-rehearsal Client identity, ABI 2,
  bootstrap v1, platform libraries, notices, dependency reports and candidate
  SPDX metadata. After installation require the active files under `current`
  to match the approved archive. On interruption check the native
  receipt before retrying. The workstation does not repair or roll back native
  state, replace another installation or edit Deployment settings. Retry only
  the same pending action with the same verified bytes. Escalate conflicts or
  a withdrawn recovery build; do not edit receipts, locks or activation links.

Run `python3 tests/installer.py` on a Linux development host. It generates an
expendable RSA key in a temporary directory, signs fixture catalogues and
substitutes a local curl stand-in and synthetic native installer. No key is
retained. Native lifecycle tests on clean WSL2 and Apple Silicon hosts, review
of bootstrap prerequisites, signing custody and anonymous download verification
remain release gates. Do not publish a copy of a test installer.
