"""Offline maintainer preflight. Never extract, run or publish a candidate."""

import argparse
import hashlib
import json
from pathlib import Path
import re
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


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_asset(directory, assets, name):
    matches = [asset for asset in assets if asset['name'] == name]
    require(len(matches) == 1, f'expected one release asset: {name}')
    asset = matches[0]
    path = directory / name
    require(not path.is_symlink() and path.is_file(), f'not a regular file: {name}')
    require(path.stat().st_size == asset['size'], f'size mismatch: {name}')
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    require(asset['digest'] == 'sha256:' + digest.hexdigest(), f'GitHub digest mismatch: {name}')
    return digest.hexdigest()


def inspect_archive(path, version, target, revision):
    prefix = path.stem + '/'
    files = set()
    seen = set()
    with tarfile.open(path, 'r:') as archive:
        for item in archive:
            if item.isdir() and item.name == path.stem:
                continue
            name = item.name.removeprefix(prefix)
            require(item.name.startswith(prefix) and not {'', '.', '..'}.intersection(name.split('/'))
                    and '\\' not in name and name not in seen, 'unsafe or duplicate archive path')
            seen.add(name)
            if item.isdir():
                continue
            require(item.isreg() and not item.issparse(), 'link or special archive member')
            require(name not in REQUIRED or item.size > 0, 'empty required file')
            if name == MANIFEST:
                require(item.size <= 1024 * 1024, 'oversized manifest')
                manifest = json.load(archive.extractfile(item))
            files.add(name)
    require(REQUIRED <= files, f'missing files: {sorted(REQUIRED - files)}')
    expected = {'schema_version': 'ahri-tre.package.v1', 'package_name': 'ahri-tre',
                'workspace_version': version, 'target': target, 'source_revision': revision,
                'build_profile': 'release'}
    for field, value in expected.items():
        require(manifest[field] == value, f'manifest mismatch: {field}')
    binaries = {name for name in files if name.startswith('bin/')}
    declared = [entry['path'] for entry in manifest['staged_binaries']]
    require(sorted(binaries) == sorted(declared), 'manifest and archive binaries differ')
    require(binaries == CLIENT, f'non-Client binaries: {sorted(binaries - CLIENT)}')
    unexpected = sorted(name for name in files - REQUIRED if not SUPPORT.fullmatch(name))
    require(not unexpected, f'unexpected support files: {unexpected}')
    print(f'{target}: structural checks passed; review all {len(files)} files before approval')
    for name in sorted(files):
        print(f'  {name!r}')


def review(directory, version, revision):
    release = json.loads((directory / 'source.json').read_bytes())
    require(re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version), 'expected an exact stable version')
    require(re.fullmatch('[0-9a-f]{40}', revision), 'expected the full source commit')
    require(release['tag_name'] == 'v' + version and release['draft'] is False
            and release['prerelease'] is False, 'expected the specified published stable release')
    failed = False
    for target in TARGETS:
        name = f'ahri-tre-{version}-{target}.tar'
        sidecar = name + '.sha256'
        try:
            digest = verify_asset(directory, release['assets'], name)
            verify_asset(directory, release['assets'], sidecar)
            require((directory / sidecar).read_bytes() == f'{digest}  {name}\n'.encode(),
                    'checksum or filename mismatch')
            print(f'{target}: verified SHA-256 {digest}', flush=True)
            inspect_archive(directory / name, version, target, revision)
        except (ValueError, KeyError, TypeError, OSError, tarfile.TarError) as error:
            print(f'{target}: BLOCKED: {error}', file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='private staging directory containing source.json')
    parser.add_argument('version', help='exact stable version without v')
    parser.add_argument('revision', help='independently verified Git commit for the release tag')
    args = parser.parse_args()
    try:
        sys.exit(review(args.directory, args.version, args.revision))
    except (ValueError, KeyError, TypeError, OSError) as error:
        sys.exit(f'BLOCKED: {error}')
