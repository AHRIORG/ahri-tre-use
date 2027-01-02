"""Offline maintainer preflight. Never extract, run or publish a candidate."""

import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import re
import runpy
import stat
import sys
import tarfile

TARGETS = ('x86_64-unknown-linux-gnu', 'aarch64-apple-darwin')
CLIENT = {'bin/ahri-tre', 'bin/ahri-tred'}
SHARE = 'share/ahri-tre/'
MANIFEST = SHARE + 'manifest.json'
REQUIRED = CLIENT | {'install.sh', MANIFEST, SHARE + 'licenses/LICENSE', SHARE + 'sbom.spdx.json'}

# The producer must announce any new support file before it can be considered.
SUPPORT = re.compile(
    r'include/ahri_tre_ffi_c\.h|lib/lib(?:ahri_tre_ffi_c|duckdb|ssl|crypto)(?:\.[0-9]+)*\.(?:so|dylib)(?:\.[0-9]+)*|'
    r'share/ahri-tre/(?:README\.md|RELEASE_NOTES\.md|client-credential-directory\.sh|installer\.json|'
    r'macos-runtime-dependencies\.json|licenses/[\w.-]+-LICENSE\.txt|schemas/[\w.-]+\.json|'
    r'dependency-audit/(?:bin-ahri-tred?|lib-ffi|lib-duckdb|lib-runtime-[0-9]+)\.txt)')


WORKFLOW = 'AHRIORG/ahri-tre-rs/.github/workflows/workstation-client.yml'
MAC_WORKFLOW = 'AHRIORG/ahri-tre-rs/.github/workflows/macos-client-rehearsal.yml'
MAC_IMAGES = CLIENT | {'lib/libcrypto.3.dylib', 'lib/libssl.3.dylib', 'lib/libduckdb.dylib',
                       'lib/libahri_tre_ffi_c.dylib'}


class Refusal(ValueError):
    """Only fixed public messages may cross the CLI boundary."""


def require(condition, message):
    if not condition:
        raise Refusal(message)


def regular(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, 'expected one regular file')
    return info.st_size


def limited(path, limit):
    require(0 < regular(path) <= limit, 'invalid metadata size')
    with path.open('rb') as stream:
        raw = stream.read(limit + 1)
    require(len(raw) <= limit, 'oversized metadata')
    return raw


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), 'duplicate JSON field')
    return obj


def published(directory, version, names):
    require(not any(p.name.startswith('workstation-') for p in directory.iterdir()),
            'mixed release inputs')
    raw = limited(directory / 'source.json', 1024**2)
    release = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    require(release['tag_name'] == 'v' + version and release['draft'] is False
            and release['prerelease'] is False, 'expected the specified published stable release')
    assets = {}
    for name in names:
        matches = [a for a in release['assets'] if a['name'] == name]
        require(len(matches) == 1, 'expected one release asset')
        entry = matches[0]
        require(entry['digest'].startswith('sha256:'), 'expected a GitHub SHA-256 digest')
        assets[name] = (entry['size'], entry['digest'][7:])
    return assets


def handoff(directory, version, revision, pairs, report, report_sha256, invocation, mac_policy, mac_owner):
    # This compares an independently authenticated verifier report. It
    # cannot authenticate a digest supplied alongside an untrusted download.
    require(directory.resolve() not in report.resolve().parents, 'report must be separate')
    raw = limited(report, 65536)
    require(hashlib.sha256(raw).hexdigest() == report_sha256, 'handoff digest mismatch')
    doc = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    fields = {'revision', 'version', 'workflow', 'invocation', 'assets', 'promotion_authorized'}
    workflow = WORKFLOW
    if mac_policy is not None:
        workflow = MAC_WORKFLOW
        fields |= {'verification', 'policy_sha256', 'owner_record_sha256', 'cdhashes'}
        require(re.fullmatch(r'https://github\.com/AHRIORG/ahri-tre-rs/actions/runs/[1-9][0-9]*/attempts/1', invocation)
                and doc['verification'] == 'owner-signed' and doc['policy_sha256'] == mac_policy
                and doc['owner_record_sha256'] == mac_owner and isinstance(doc['cdhashes'], dict)
                and doc['cdhashes'].keys() == MAC_IMAGES
                and all(re.fullmatch('[a-f0-9]{40}', h) for h in doc['cdhashes'].values()),
                'incorrect Mac verification evidence')
    require(isinstance(doc, dict) and set(doc) == fields, 'invalid handoff fields')
    require(doc['revision'] == revision and doc['version'] == version and doc['workflow'] == workflow
            and invocation.strip() and invocation.isprintable() and doc['invocation'] == invocation
            and doc['promotion_authorized'] is False, 'incorrect handoff identity or authority')
    require(isinstance(doc['assets'], list) and len(doc['assets']) == 2 * len(pairs),
            'wrong handoff asset count')
    assets = {}
    for row in doc['assets']:
        require(isinstance(row, dict) and set(row) == {'name', 'size', 'sha256'}
                and row['name'] not in assets, 'invalid handoff asset')
        assets[row['name']] = (row['size'], row['sha256'])
    require(set(assets) == {n for pair in pairs.values() for n in pair}, 'wrong handoff asset names')
    require(set(directory.iterdir()) == {directory / ('workstation-' + t) for t in pairs},
            'mixed or incomplete handoff')
    for target, names in pairs.items():
        folder = directory / ('workstation-' + target)
        require(not folder.is_symlink() and set(folder.iterdir()) == {folder / n for n in names},
                'wrong target directory contents')
    return assets


@contextmanager
def verified_asset(path, identity, limit):
    size, expected = identity
    require(type(size) is int and 0 < size <= limit and regular(path) == size, 'asset size mismatch')
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
        require(digest.hexdigest() == expected, 'asset digest mismatch')
        stream.seek(0)
        yield stream


def inspect_archive(path, version, target, revision):
    # Structural-only interface retained for the producer's offline rehearsals.
    with path.open('rb') as stream:
        _inspect(stream, path.stem, version, target, revision, candidate=None)


def _inspect(stream, stem, version, target, revision, *, candidate):
    prefix = stem + '/'
    members = {}
    seen = set()
    with tarfile.open(fileobj=stream, mode='r:') as archive:
        for item in archive:
            name = item.name.removeprefix(prefix)
            require(item.name not in seen, 'unsafe or duplicate archive path')
            seen.add(item.name)
            if item.isdir() and item.name == stem:
                continue
            require(item.name.startswith(prefix) and not {'', '.', '..'}.intersection(name.split('/'))
                    and '\\' not in name and name.isprintable(), 'unsafe or duplicate archive path')
            if item.isdir():
                continue
            require(item.isreg() and not item.issparse(), 'link or special archive member')
            require(item.size > 0 or (candidate is None and name not in REQUIRED), 'empty required file')
            members[name] = item
        files = members.keys()
        require(REQUIRED <= files, 'missing files')
        require(members[MANIFEST].size <= 1024**2, 'oversized manifest')

        def open_member(name):
            return archive.extractfile(members[name])

        if candidate is None:
            with open_member(MANIFEST) as member:
                manifest = json.loads(member.read().decode('utf-8'), object_pairs_hook=unique)
        else:
            manifest = candidate['metadata'](open_member, MANIFEST)
        expected = {'schema_version': 'ahri-tre.package.v1', 'package_name': 'ahri-tre',
                    'workspace_version': version, 'target': target, 'source_revision': revision,
                    'build_profile': 'release'}
        for field, value in expected.items():
            require(manifest[field] == value, f'manifest mismatch: {field}')
        binaries = {name for name in files if name.startswith('bin/')}
        declared = [entry['path'] for entry in manifest['staged_binaries']]
        require(sorted(binaries) == sorted(declared), 'manifest and archive binaries differ')
        require(binaries == CLIENT, 'non-Client binaries')
        require(all(SUPPORT.fullmatch(name) for name in files - REQUIRED), 'unexpected support files')
        if candidate is not None:
            candidate['candidate_materials'](manifest, files, open_member, version, revision, target)


def review(directory, version, revision, *, target=None, report=None, report_sha256=None, invocation=None,
           mac_policy=None, mac_owner=None):
    require(re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version), 'expected an exact stable version')
    require(re.fullmatch('[0-9a-f]{40}', revision), 'expected the full source commit')
    require(not directory.is_symlink() and directory.is_dir(), 'expected a staging directory')
    inputs = (report, report_sha256, invocation)
    private = report is not None
    require(all(x is not None for x in inputs) or all(x is None for x in inputs), 'incomplete handoff options')
    require(target is None or target in TARGETS, 'unknown review target')
    if mac_policy is not None or mac_owner is not None:
        require(private and target == TARGETS[1] and all(re.fullmatch('[a-f0-9]{64}', h or '')
                for h in (mac_policy, mac_owner)), 'expected independent Mac handoff inputs')
    targets = TARGETS if target is None else (target,)
    pairs = {}
    for platform in targets:
        name = f'ahri-tre-{version}-{platform}.tar'
        pairs[platform] = (name, name + '.sha256')
    if private:
        assets = handoff(directory, version, revision, pairs, *inputs, mac_policy, mac_owner)
    else:
        assets = published(directory, version, [n for pair in pairs.values() for n in pair])
    # Resolve from the trusted checkout, never the candidate or current directory.
    policy = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'install.py'))
    for platform, (name, sidecar) in pairs.items():
        folder = directory / ('workstation-' + platform) if private else directory
        with verified_asset(folder / name, assets[name], 1024**3) as stream:
            with verified_asset(folder / sidecar, assets[sidecar], 1024) as checksum:
                require(checksum.read(1025) == f'{assets[name][1]}  {name}\n'.encode(), 'checksum or filename mismatch')
            _inspect(stream, name[:-4], version, platform, revision, candidate=policy)
    scope = 'Both targets' if target is None else target
    if mac_policy is not None:
        scope += ' (owner-built, hosted compatibility review)'
    print(f'{scope} passed offline preflight only. Redistribution and promotion are not authorized.')
    return 0


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, 'BLOCKED: invalid review arguments\n')


if __name__ == '__main__':
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument('directory', type=Path, help='staging directory')
    parser.add_argument('version', help='independently verified exact stable version without v')
    parser.add_argument('revision', help='independently verified full Git commit')
    parser.add_argument('--target', choices=TARGETS, action='append', help='review only this target (default: both)')
    parser.add_argument('--handoff', type=Path, action='append', help='private report outside the staging directory')
    parser.add_argument('--report-sha256', action='append', help='independently authenticated digest of the exact report bytes')
    parser.add_argument('--expected-invocation', action='append', help='independently verified producer invocation')
    parser.add_argument('--mac-policy-sha256', action='append', help='reviewed Developer ID policy digest')
    parser.add_argument('--mac-owner-sha256', action='append', help='authenticated owner provenance digest')
    args = parser.parse_args()
    options = (args.target, args.handoff, args.report_sha256, args.expected_invocation,
               args.mac_policy_sha256, args.mac_owner_sha256)
    if any(value and len(value) != 1 for value in options):
        parser.error('repeated option')
    try:
        sys.exit(review(args.directory, args.version, args.revision,
                        target=args.target and args.target[0], report=args.handoff and args.handoff[0],
                        report_sha256=args.report_sha256 and args.report_sha256[0],
                        invocation=args.expected_invocation and args.expected_invocation[0],
                        mac_policy=args.mac_policy_sha256 and args.mac_policy_sha256[0],
                        mac_owner=args.mac_owner_sha256 and args.mac_owner_sha256[0]))
    except Refusal as error:
        sys.exit(f'BLOCKED: {error}')
    except (ValueError, KeyError, TypeError, AttributeError, IndexError, OSError, RuntimeError,
            OverflowError, tarfile.TarError):
        sys.exit('BLOCKED: invalid release input or missing Client evidence')
