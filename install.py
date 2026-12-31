"""Preview or install one verified workstation release. Run with python3 -I."""

import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time

# Dedicated catalogue verification key. Never accept a replacement from a
# download, Deployment, command line or environment variable.
RELEASE_KEY = b"""-----BEGIN PUBLIC KEY-----
MIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEAs6DjLjGkmCqxGdWt5AvN
MuVlQZlPGiLWH/w2OGbh97Dg+oRZB+ZyhHYcbxlwft0FJspKUlZxvc9S1oZ2TxQq
4bQl1rxV9Hi1aOe5RC84tffogxyPKmgGoW2yG+b55EEZ84PEI7sw7bUz8dVazqDt
NeRpfeS/FbInX/hY1pMBM3jssj9H0FfweTa0WzhUvIoo3FzQw0qlbOvlaPDOG24f
tRoZtPCGDRZQM8peC1lgpwrvGkGkaaxU+WPJiaAvarVRqclyEe76BJX3T3KSI0NO
jE6O/esXwNlsEl5JkpHwppeFGnJ4L2yREge0yCEv7RDyRI61minQg8EGBeiVhj93
hgL6MQLWH2J2dIeV5qnqbGSdvgXcSTN811tkv47xuSMb7KCpt8f/Xbtr/XHFDFT0
V9IigPgr3KnlI0M4oPgYPlPfoWwLCwfwfo2srcFpgWR53bea5tjq/DJxuTKe8gno
jVI1w3XLmfUsG62sJD7TxE0Osp2vLcKSDoeRBSsDNEN9AgMBAAE=
-----END PUBLIC KEY-----
"""
CATALOGUE = 'https://raw.githubusercontent.com/AHRIORG/ahri-tre-use/main/releases/catalogue-v1.json'
DOWNLOAD = 'https://github.com/AHRIORG/ahri-tre-use/releases/download'
TARGETS = {('Linux', 'x86_64'): 'x86_64-unknown-linux-gnu',
           ('Darwin', 'arm64'): 'aarch64-apple-darwin'}
ROOT = '.local/share/ahri-tre-use/installer'
TOOLS = set('''LICENSE VERSION scripts/tre-use scripts/tre scripts/isolated-client scripts/inventory.jq
scripts/check-connection.sh scripts/check-datastores.sh scripts/check-session.sh
scripts/list-datasets.sh scripts/server-status.sh scripts/lib/bound-bin/ahri-tre
scripts/lib/check.sh scripts/lib/client-idle.sh scripts/lib/client.sh scripts/lib/doctor.sh
scripts/lib/qualify.sh scripts/lib/run.sh scripts/lib/shell.rc scripts/lib/shell.sh
scripts/lib/status.sh scripts/lib/connection.py scripts/lib/handoff.py scripts/lib/native.py'''.split())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def prerequisites():
    require(sys.version_info >= (3, 9), 'Use Python 3.9 or newer.')
    target = TARGETS.get((platform.system(), platform.machine()))
    require(target, 'Use WSL2 AMD64 or a native Apple Silicon terminal.')
    require(os.geteuid() != 0, 'Run as your ordinary user, without sudo.')
    commands = ['curl', 'openssl', 'bash', 'tar', 'awk', 'jq']
    if target.startswith('x86_64'):
        commands += ['bwrap', 'sha256sum', 'readlink']
        hint = 'On Ubuntu: sudo apt install bubblewrap coreutils curl openssl tar jq'
    else:
        commands.append('shasum')
        hint = 'On macOS check your system tools and install jq (brew install jq).'
    missing = [cmd for cmd in commands if not shutil.which(cmd)]
    require(not missing, f'Missing: {", ".join(missing)}. {hint}')
    print(f'{target}: installer prerequisites found.')
    return target


def fetch(url, path, limit):
    # Ignore personal curl settings and never send credentials. GitHub assets
    # redirect to HTTPS object storage. Only the signature/digest grants trust.
    subprocess.run(['curl', '-q', '--fail', '--silent', '--show-error', '--location',
                    '--proto', '=https', '--proto-redir', '=https', '--max-redirs', '5',
                    '--connect-timeout', '15', '--max-time', '1200', '--max-filesize', str(limit),
                    '--output', path, url], check=True)
    require(0 < path.stat().st_size <= limit, 'Invalid download size.')


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'Duplicate JSON field.')
    return result


def fields(obj, names):
    require(isinstance(obj, dict) and set(obj) == set(names.split()), 'Unexpected catalogue fields.')


def hex_id(value, length):
    require(isinstance(value, str) and len(value) == length and re.fullmatch('[a-f0-9]+', value),
            'Invalid source revision or digest.')


def check_asset(asset):
    fields(asset, 'size sha256')
    hex_id(asset['sha256'], 64)
    require(type(asset['size']) is int and 0 < asset['size'] <= 1024**3, 'Invalid asset size.')


def catalogue(stage):
    require(RELEASE_KEY, 'No production release key approved. No download or installation performed.')
    key, data, sig = (stage / name for name in ('release.pem', 'catalogue.json', 'catalogue.sig'))
    key.write_bytes(RELEASE_KEY)
    fetch(CATALOGUE, data, 1024**2)
    fetch(CATALOGUE + '.sig', sig, 1024)
    verified = subprocess.run(['openssl', 'dgst', '-sha256', '-verify', key, '-signature', sig, data],
                              capture_output=True)
    require(verified.returncode == 0, 'Catalogue signature verification failed.')
    raw = data.read_bytes()
    doc = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    fields(doc, 'schema sequence issued expires workstation clients')
    require(doc['schema'] == 'ahri-tre.releases.v1', 'Unknown release catalogue.')
    require(all(type(doc[k]) is int for k in ('sequence', 'issued', 'expires')) and doc['sequence'] > 0,
            'Invalid catalogue sequence or timestamps.')
    require(doc['issued'] <= time.time() < doc['expires'] <= doc['issued'] + 91 * 86_400,
            'Catalogue expired, not yet valid or valid too long. Check your clock.')
    tools = doc['workstation']
    fields(tools, 'revision asset')
    hex_id(tools['revision'], 40)
    check_asset(tools['asset'])
    require(isinstance(doc['clients'], dict), 'Invalid Client list.')
    for version, client in doc['clients'].items():
        require(re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version), 'Invalid stable Client version.')
        if isinstance(client, dict) and 'tag_layout' in client:
            fields(client, 'revision targets tag_layout')
            require(client['tag_layout'] == 'per-target', 'Unknown Client tag layout.')
        else:
            fields(client, 'revision targets')
        hex_id(client['revision'], 40)
        targets = client['targets']
        require(isinstance(targets, dict) and targets and set(targets) <= set(TARGETS.values()),
                'Invalid Client targets.')
        for asset in targets.values():
            check_asset(asset)
    return doc, [doc['sequence'], hashlib.sha256(raw).hexdigest()]


def select(doc, target, version):
    if version is None:
        tools = doc['workstation']
        revision = tools['revision']
        return f'workstation-{revision}', f'ahri-tre-use-{revision}', tools['asset'], revision
    require(version in doc['clients'], 'Client version unavailable or withdrawn. No substitution.')
    client = doc['clients'][version]
    require(target in client['targets'], 'Client target unavailable or withdrawn. No substitution.')
    # Keep the signed layout stable as platforms are added or withdrawn.
    tag = f'client-v{version}'
    if client.get('tag_layout') == 'per-target':
        tag += '-' + target
    return tag, f'ahri-tre-{version}-{target}', client['targets'][target], client['revision']


def stream_digest(stream):
    result = hashlib.sha256()
    for block in iter(lambda: stream.read(1024**2), b''):
        result.update(block)
    return result.hexdigest()


def digest(path):
    with path.open('rb') as stream:
        return stream_digest(stream)


def unpack(archive, root):
    # Copy only regular files into a new private tree. Never apply archive
    # ownership or special bits, follow links, or invoke an external extractor.
    root.mkdir()
    seen = set()
    with tarfile.open(archive, 'r:') as tar:
        for item in tar:
            if item.isdir() and item.name == root.name:
                continue
            prefix = root.name + '/'
            name = item.name.removeprefix(prefix)
            require(item.name.startswith(prefix) and not {'', '.', '..'}.intersection(name.split('/'))
                    and '\\' not in name and item.name.isprintable(), 'Invalid archive path.')
            if item.isdir():
                continue
            require(item.isreg() and not item.issparse() and name not in seen, 'Unsafe archive member.')
            seen.add(name)
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with tar.extractfile(item) as source, path.open('xb') as output:
                shutil.copyfileobj(source, output)
            path.chmod(0o700 if item.mode & 0o111 else 0o600)
    return seen


def launcher(sha):
    return f'#!/bin/bash\nexec "$HOME/{ROOT}/tools-{sha}/scripts/tre-use" "$@"\n'.encode()


def activate_tools(stage, tree, files, home, base, sha):
    # Preserve earlier exact archive layouts; the shared route ships with its skill.
    skill = TOOLS | {'scripts/skills/ahri-tre/SKILL.md'}
    expected = (TOOLS, skill, skill | {'scripts/lib/workspace.py'})
    require(files in expected and os.access(tree / 'scripts/tre-use', os.X_OK), 'Unexpected workstation archive.')
    # Keep the independently authenticated bootstrap with this immutable toolset.
    # Never take an installer or catalogue verification key from the Deployment.
    (tree / 'install.py').write_bytes(Path(__file__).read_bytes())
    files = files | {'install.py'}
    bindir = home / '.local/bin'
    require(not bindir.is_symlink(), 'Refusing a linked local bin directory.')
    bindir.mkdir(exist_ok=True)
    command = bindir / 'tre-use'
    require(not command.is_symlink(), 'Refusing to replace a linked tre-use command.')
    if command.exists():
        pattern = re.escape(launcher('DIGEST')).replace(b'DIGEST', b'[a-f0-9]{64}')
        require(command.is_file() and re.fullmatch(pattern, command.read_bytes()),
                'An unmanaged tre-use command exists. It was not replaced.')
    installed = base / ('tools-' + sha)
    require(not installed.is_symlink(), 'Linked installation refused.')
    if installed.exists():
        for name in files:
            path = installed / name
            require(not path.is_symlink() and path.is_file() and digest(path) == digest(tree / name)
                    and os.access(path, os.X_OK) == os.access(tree / name, os.X_OK),
                    'Existing tools differ from the verified release. Not overwritten.')
    else:
        tree.rename(installed)
    new = stage / 'launcher'
    new.write_bytes(launcher(sha))
    new.chmod(0o700)
    new.replace(command)
    print(f'Workstation ready. Run "{command}" doctor. Add ~/.local/bin to PATH if needed.')


SHARE = 'share/ahri-tre/'
MANIFEST = SHARE + 'manifest.json'


def metadata(open_member, name, limit=1024**2):
    with open_member(name) as stream:
        raw = stream.read(limit + 1)
    require(0 < len(raw) <= limit, 'Invalid Client metadata size.')

    def invalid(_):
        raise ValueError('Invalid Client metadata.')

    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique, parse_constant=invalid)


def check_client(root, version, revision, target):
    manifest = metadata(lambda name: (root / name).open('rb'), MANIFEST)
    expected = dict(schema_version='ahri-tre.package.v1', package_name='ahri-tre', target=target,
                    build_profile='release', source_revision=revision, workspace_version=version)
    require(all(manifest[k] == v for k, v in expected.items()), 'Incorrect Client manifest.')
    binaries = {'ahri-tre', 'ahri-tred'}
    require(sorted(entry['path'] for entry in manifest['staged_binaries']) == ['bin/ahri-tre', 'bin/ahri-tred'],
            'Manifest must declare only the Client and daemon.')
    require({p.name for p in (root / 'bin').iterdir()} == binaries and
            all((root / 'bin' / n).is_file() and os.access(root / 'bin' / n, os.X_OK) for n in binaries),
            'Expected only the Client and daemon executables.')
    return manifest


def check_apple_runtime(files, open_member):
    imports = metadata(open_member, SHARE + 'macos-runtime-dependencies.json')
    require(isinstance(imports, list) and imports, 'Missing Apple runtime evidence.')
    libraries, notices = set(), set()
    for row in imports:
        lib = row['path']
        require(re.fullmatch(r'lib/lib(?:ssl|crypto)\.[0-9]+\.dylib', lib) and lib not in libraries,
                'Unexpected Apple library.')
        notice = SHARE + 'licenses/' + Path(lib).name + '-LICENSE.txt'
        require(row['license'] == 'Apache-2.0' and row['license_path'] == notice,
                'Incorrect Apple runtime notice.')
        hex_id(row['source_sha256'], 64)
        for name, field in ((lib, 'sha256'), (notice, 'license_sha256')):
            require(name in files, 'Missing Apple runtime file.')
            with open_member(name) as stream:
                require(stream_digest(stream) == row[field], 'Incorrect Apple runtime digest.')
        libraries.add(lib)
        notices.add(notice)
    return libraries, notices


def candidate_materials(manifest, files, open_member, version, revision, target):
    # Shared by the offline reviewer and authenticated installer. Callers check
    # identity and supply only nonempty regular files; read no code from them.
    compatibility = manifest['compatibility']
    bootstrap = compatibility['client_bootstrap']
    require(manifest['archive_path'] == f'ahri-tre-{version}-{target}.tar' and
            compatibility['rehearsal'] is False and type(bootstrap) is int and bootstrap == 1 and
            compatibility['c_abi']['current'] == '2', 'A released ABI 2 Client is required.')
    installer = manifest['installer']
    require(installer['schema_version'] == 'ahri-tre.installer.v1' and installer['default_role'] == 'client' and
            isinstance(installer['roles'], dict) and set(installer['roles']) == {'client'} and
            installer == metadata(open_member, SHARE + 'installer.json'),
            'Expected only the Client installer role.')
    mac = target == 'aarch64-apple-darwin'
    suffix = 'dylib' if mac else 'so'
    libraries = {f'lib/lib{name}.{suffix}' for name in ('duckdb', 'ahri_tre_ffi_c')}
    notices = {SHARE + 'licenses/' + name for name in ('LICENSE', 'DUCKDB-LICENSE.txt', 'PostgreSQL-LICENSE.txt')}
    reports = {'bin-ahri-tre', 'bin-ahri-tred', 'lib-ffi', 'lib-duckdb'}
    if mac:
        imported, terms = check_apple_runtime(files, open_member)
        libraries.update(imported)
        notices.update(terms)
        reports.update(f'lib-runtime-{i}' for i in range(1, len(imported) + 1))
    else:
        notices.add(SHARE + 'licenses/OpenSSL-LICENSE.txt')
    reports = {SHARE + 'dependency-audit/' + name + '.txt' for name in reports}
    role = installer['roles']['client']
    require(all(isinstance(items, list) for items in (role['binaries'], role['libraries'],
                                                       manifest['staged_libraries'], manifest['dependency_reports'])) and
            sorted(role['binaries']) == ['ahri-tre', 'ahri-tred'] and
            sorted(role['libraries']) == sorted(Path(lib).name for lib in libraries) and
            sorted(row['path'] for row in manifest['staged_libraries']) == sorted(libraries) and
            sorted(manifest['dependency_reports']) == sorted(reports), 'Incorrect Client declarations.')
    required = libraries | notices | reports | {
        'bin/ahri-tre', 'bin/ahri-tred', 'install.sh', 'include/ahri_tre_ffi_c.h', MANIFEST,
        SHARE + 'client-credential-directory.sh', SHARE + 'installer.json', SHARE + 'sbom.spdx.json'}
    if mac:
        required.add(SHARE + 'macos-runtime-dependencies.json')
    optional = {SHARE + 'README.md', SHARE + 'RELEASE_NOTES.md'}
    require(required <= files and all(re.fullmatch(r'share/ahri-tre/schemas/[\w.-]+\.json', name)
                                      for name in files - required - optional),
            'Missing or unexpected Client evidence.')
    sbom = metadata(open_member, SHARE + 'sbom.spdx.json', 16 * 1024**2)
    namespace = f'https://github.com/AHRIORG/ahri-tre-rs/spdx/{version}/{target}/workstation/{revision}/candidate'
    require(sbom['spdxVersion'] == 'SPDX-2.3' and sbom['documentNamespace'] == namespace and
            isinstance(sbom['packages'], list) and sbom['packages'] and
            all(isinstance(row, dict) and isinstance(row.get('name'), str) and row['name'].strip()
                for row in sbom['packages']), 'Incorrect Client SPDX inventory.')


def check_candidate(root, version, revision, target):
    # Retain the verified snapshot for comparison with the activated tree.
    files = {}
    pending = [root]
    while pending:
        for path in pending.pop().iterdir():
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode):
                pending.append(path)
            else:
                require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size > 0,
                        'Invalid Client file.')
                files[path.relative_to(root).as_posix()] = digest(path)
    manifest = check_client(root, version, revision, target)
    candidate_materials(manifest, files.keys(), lambda name: (root / name).open('rb'), version, revision, target)
    return files


def active_root(base):
    prefix = base / 'native'
    current = prefix / 'current'
    require(prefix.resolve() == prefix and current.is_symlink(),
            'Install the exact Client separately with the authenticated installer.')
    link = os.readlink(current)
    require(re.fullmatch('versions/[0-9a-f]{32}', link) and current.resolve(strict=True) == prefix / link,
            'Unexpected Client activation.')
    return prefix / link


def verified_asset(stage, selected, expires):
    tag, name, asset, revision = selected
    archive = stage / 'asset.tar'
    fetch(f'{DOWNLOAD}/{tag}/{name}.tar', archive, asset['size'])
    require(archive.stat().st_size == asset['size'] and digest(archive) == asset['sha256'],
            'Release size or SHA-256 mismatch.')
    tree = stage / name
    files = unpack(archive, tree)
    require(time.time() < expires, 'Catalogue expired during download. Retry.')
    return tree, files


def apply(stage, base, home, selected, target, version, expires):
    # Structural entry point for the producer's isolated rehearsal harness.
    # Never select this policy from a CLI option, catalogue field or environment.
    _apply(stage, base, home, selected, target, version, expires, candidate=False)


def _apply(stage, base, home, selected, target, version, expires, *, candidate):
    _, _, asset, revision = selected
    tree, files = verified_asset(stage, selected, expires)
    if version is None:
        activate_tools(stage, tree, files, home, base, asset['sha256'])
        return
    require({'install.sh', 'share/ahri-tre/licenses/LICENSE', 'share/ahri-tre/sbom.spdx.json'} <= files,
            'Missing installer, licence or SBOM.')
    if candidate:
        approved = check_candidate(tree, version, revision, target)
        require(time.time() < expires, 'Catalogue expired during verification. Retry.')
    else:
        check_client(tree, version, revision, target)
    prefix = base / 'native'
    require(not prefix.is_symlink(), 'Linked native prefix refused.')
    # Only the trusted producer owns the registration, receipt and recovery.
    subprocess.run(['/bin/bash', './install.sh', '--role', 'client', prefix], cwd=tree, check=True)
    if candidate:
        require(check_candidate(active_root(base), version, revision, target) == approved,
                'Activated Client differs from the approved archive.')
    else:
        check_client(prefix / 'current', version, revision, target)
    print(f'Client {version} installed. Run tre-use doctor --client-root "{prefix}/current".')


def private_file(info):
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid()
            and not info.st_mode & 0o077, 'Expected a private, unlinked installer file.')


@contextmanager
def installer_lock(base, *, create=False):
    flags = os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    fd = os.open(base / 'lock', flags | (os.O_CREAT if create else 0), 0o600)
    try:
        private_file(os.fstat(fd))
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def guard_sequence(state, stamp):
    if state.exists() or state.is_symlink():
        private_file(state.lstat())
        previous = json.loads(state.read_bytes())
        require(isinstance(previous, list) and len(previous) == 2 and type(previous[0]) is int
                and previous[0] > 0, 'Invalid catalogue history.')
        hex_id(previous[1], 64)
        require(stamp[0] > previous[0] or stamp == previous, 'Old or conflicting catalogue refused.')


def record_sequence(stage, state, stamp):
    guard_sequence(state, stamp)
    with (stage / 'stamp').open('x') as out:
        json.dump(stamp, out)
        out.flush()
        os.fsync(out.fileno())
    (stage / 'stamp').replace(state)


def run(args):
    target = prerequisites()
    if args.check:
        return
    home = Path.home()
    require(home.is_absolute(), 'An absolute home directory is required.')
    base = home / ROOT
    for path in (home / '.local', home / '.local/share', base.parent, base):
        require(not path.is_symlink(), 'Linked installation directories are not supported.')
    with tempfile.TemporaryDirectory() as temp:
        doc, stamp = catalogue(Path(temp))
    state = base / 'catalogue.json'
    if not args.apply:
        guard_sequence(state, stamp)
        _, name, asset, _ = select(doc, target, args.client)
        print(f'{name}.tar ({asset["size"]} bytes, SHA-256 {asset["sha256"]})')
        print('Preview only. Repeat with --apply to install.')
        return
    base.mkdir(parents=True, exist_ok=True)
    require(base.stat().st_uid == os.getuid() and not base.stat().st_mode & 0o077,
            'Installer storage must be private to your user.')
    with installer_lock(base, create=True):
        with tempfile.TemporaryDirectory(dir=base) as temp:
            stage = Path(temp)
            record_sequence(stage, state, stamp)
            # Persist an observed withdrawal even when the requested version is absent.
            selected = select(doc, target, args.client)
            print(f'Installing {selected[1]}', flush=True)
            _apply(stage, base, home, selected, target, args.client, doc['expires'], candidate=True)


if __name__ == '__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='only check local dependencies')
    mode.add_argument('--apply', action='store_true', help='install, rather than preview')
    parser.add_argument('--client', metavar='VERSION', help='select an exact native Client instead of the scripts')
    options = parser.parse_args()
    if options.check and options.client is not None:
        parser.error('--check takes no version')
    try:
        run(options)
    except (ValueError, OSError, TypeError, KeyError, IndexError, tarfile.TarError, subprocess.CalledProcessError) as err:
        sys.exit(f'Installation stopped: {err}')
    except (RuntimeError, OverflowError, AttributeError):
        sys.exit('Installation stopped: invalid release metadata or installation path.')
    except KeyboardInterrupt:
        sys.exit('Cancelled. If a native job started, check its receipt before resuming.')
