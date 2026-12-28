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

# Populated only when a release owner approves a pinned bootstrap. No key from
# the network, command line, Deployment or environment may replace this anchor.
RELEASE_KEY = None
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
    require(doc['issued'] <= time.time() < doc['expires'] <= doc['issued'] + 604800,
            'Catalogue expired, not yet valid or valid too long. Check your clock.')
    tools = doc['workstation']
    fields(tools, 'revision asset')
    hex_id(tools['revision'], 40)
    check_asset(tools['asset'])
    require(isinstance(doc['clients'], dict), 'Invalid Client list.')
    for version, client in doc['clients'].items():
        require(re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version), 'Invalid stable Client version.')
        fields(client, 'revision targets')
        hex_id(client['revision'], 40)
        fields(client['targets'], ' '.join(TARGETS.values()))
        for asset in client['targets'].values():
            check_asset(asset)
    return doc, [doc['sequence'], hashlib.sha256(raw).hexdigest()]


def select(doc, target, version):
    if version is None:
        tools = doc['workstation']
        revision = tools['revision']
        return f'workstation-{revision}', f'ahri-tre-use-{revision}', tools['asset'], revision
    require(version in doc['clients'], 'Client version unavailable or withdrawn. No substitution.')
    client = doc['clients'][version]
    return f'client-v{version}', f'ahri-tre-{version}-{target}', client['targets'][target], client['revision']


def digest(path):
    result = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024**2), b''):
            result.update(block)
    return result.hexdigest()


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
    require(files == TOOLS and os.access(tree / 'scripts/tre-use', os.X_OK), 'Unexpected workstation archive.')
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


def check_client(root, version, revision, target):
    manifest = json.loads((root / 'share/ahri-tre/manifest.json').read_text(), object_pairs_hook=unique)
    expected = dict(schema_version='ahri-tre.package.v1', package_name='ahri-tre', target=target,
                    build_profile='release', source_revision=revision, workspace_version=version)
    require(all(manifest[k] == v for k, v in expected.items()), 'Incorrect Client manifest.')
    binaries = {'ahri-tre', 'ahri-tred'}
    require(sorted(entry['path'] for entry in manifest['staged_binaries']) == ['bin/ahri-tre', 'bin/ahri-tred'],
            'Manifest must declare only the Client and daemon.')
    require({p.name for p in (root / 'bin').iterdir()} == binaries and
            all((root / 'bin' / n).is_file() and os.access(root / 'bin' / n, os.X_OK) for n in binaries),
            'Expected only the Client and daemon executables.')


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
    _, _, asset, revision = selected
    tree, files = verified_asset(stage, selected, expires)
    if version is None:
        activate_tools(stage, tree, files, home, base, asset['sha256'])
        return
    require({'install.sh', 'share/ahri-tre/licenses/LICENSE', 'share/ahri-tre/sbom.spdx.json'} <= files,
            'Missing installer, licence or SBOM.')
    check_client(tree, version, revision, target)
    prefix = base / 'native'
    require(not prefix.is_symlink(), 'Linked native prefix refused.')
    # Only the trusted producer owns the registration, receipt and recovery.
    subprocess.run(['/bin/bash', './install.sh', '--role', 'client', prefix], cwd=tree, check=True)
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
            apply(stage, base, home, selected, target, args.client, doc['expires'])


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
    except KeyboardInterrupt:
        sys.exit('Cancelled. If a native job started, check its receipt before resuming.')
