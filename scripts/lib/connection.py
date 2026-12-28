"""Interactive workstation.tre import/refresh. Run only through tre-use, in isolated Python."""
import ctypes as c
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / 'lib'), str(SCRIPTS.parent)]
import install

if not install.RELEASE_KEY:
    sys.exit('No production catalogue key approved. Import is not enabled.')

try:
    from handoff import LIMIT, current_trust, document, origin, verify
except ImportError:
    sys.exit('Import requires Python 3.9+, cryptography and (before Python 3.11) tomli.')


class Stop(Exception):
    pass


def check(condition, message='Unsafe workstation storage. Check ownership and links.'):
    if not condition:
        raise Stop(message)


def approve(message):
    check(input(message + ' Type yes to continue: ') == 'yes', 'Cancelled.')


def private(path):
    info = path.lstat()
    check(info.st_uid == os.getuid() and not info.st_mode & 0o077)


def read(path, size=LIMIT, personal=True):
    check(path.absolute() == path.resolve(strict=True))
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        info = os.fstat(stream.fileno())
        check(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid())
        if personal:
            check(not info.st_mode & 0o077)
        raw = stream.read(size + 1)
        check(0 < len(raw) <= size, 'Invalid file size.')
        return raw


def write(path, data):
    with path.open('xb') as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())


def inventory(root):
    records = {}
    for path in root.iterdir():
        if path.name.startswith('.'):
            continue
        check(not path.is_symlink() and path.is_dir() and re.fullmatch('[A-Za-z0-9][A-Za-z0-9._-]*', path.name))
        validate(path)
        item = document(read(path / 'deployment.json', 16 * LIMIT, personal=False), 16 * LIMIT)
        uid = item['deployment_id']
        check(uid not in records, 'Duplicate Deployment identity.')
        records[uid] = (path.name, item)
    return records


def validate(path):
    result = subprocess.check_output(['jq', '-ecs', '--arg', 'name', path.name, '--arg', 'selected', path.name,
                                      '-f', SCRIPTS / 'inventory.jq'], input=read(path / 'deployment.json',
                                      16 * LIMIT, personal=False), stderr=subprocess.DEVNULL)
    check('error' not in json.loads(result), 'Invalid inventory. Run tre-use list.')


def previous(root, name, refresh):
    path = root / name
    check(not path.is_symlink() and path.exists() == refresh,
          'Use import for a new name or refresh for an existing signed entry.')
    if not refresh:
        return None
    private(path)
    check(path.is_dir() and {p.name for p in path.iterdir()} == {'deployment.json', 'client.toml'})
    old = document(read(path / 'deployment.json', 16 * LIMIT), 16 * LIMIT)
    check(old['schema_version'] == 2, 'Manual inventory entries require separate migration.')
    check(hashlib.sha256(read(path / 'client.toml')).hexdigest() == old['client']['bootstrap_sha256'],
          'Existing bootstrap changed. Recover the entry separately.')
    return old


def remember(history, rows):
    # Keep only conflict detectors for removed selectors, never usable old grants.
    for row in rows:
        for selector in ['key:' + row['key']] + ['profile:' + p for p in row['execution_profiles']]:
            digest = hashlib.sha256(selector.encode()).hexdigest()
            check(history.setdefault(digest, row['id']) == row['id'],
                  'A key or profile changed Datastore identity. Separate recovery required.')


def plan(data, old):
    result = {key: data[key] for key in ('issuer', 'deployment_id', 'revision', 'signer', 'datastores')}
    result.update(schema_version=2, client=dict(version=data['client_version'],
                  bootstrap_sha256=data['bootstrap_sha256']), bindings={}, revision_bindings={})
    if old:
        check(all(old[k] == result[k] for k in ('deployment_id', 'issuer')),
              'Deployment identity or issuer changed. Separate recovery required.')
        check(result['revision'] >= old['revision'], 'Older revision refused.')
        if old['revision'] == result['revision']:
            check(old['signer'] == result['signer'] and
                  all(old['client'][k] == v for k, v in result['client'].items()),
                  'Trust or software changed without a revision change.')
            result['revision_bindings'].update(old['revision_bindings'])
        for key in ('description', 'server'):
            if key in old:
                result[key] = old[key]
        result['bindings'].update(old['bindings'])
        remember(result['bindings'], old['datastores'])
    # Subsets may shrink and expand without a revision bump. Retain only a
    # fingerprint per UUID until that revision changes, not removed grants.
    for row in result['datastores']:
        digest = hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()
        check(result['revision_bindings'].setdefault(row['id'], digest) == digest,
              'Binding changed without a revision change.')
    remember(result['bindings'], result['datastores'])
    return result


def review(title, item):
    print(title, 'Deployment', item['deployment_id'], 'revision', item['revision'], 'Client', item['client']['version'])
    print('Signer:', item['signer'], 'Bootstrap SHA-256:', item['client']['bootstrap_sha256'])
    for row in item['datastores']:
        print(' ', ascii(row['display_name']), row['id'], 'key:', ascii(row['key']),
              'profiles:', ascii(row['execution_profiles']))


def active_root(base):
    prefix = base / 'native'
    current = prefix / 'current'
    check(prefix.resolve() == prefix and current.is_symlink(),
          'Install the exact Client separately with the authenticated installer.')
    link = os.readlink(current)
    check(re.fullmatch('versions/[0-9a-f]{32}', link) and current.resolve(strict=True) == prefix / link)
    return prefix / link


def verify_client(base, target, version, client, path, encoded):
    # Only after confirmation: no interactive wait between authenticating the
    # archive, checking registration and idle state, and using the Client.
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        stage = Path(tmp)
        doc, stamp = install.catalogue(stage)
        install.record_sequence(stage, base / 'catalogue.json', stamp)
        check(version in doc['clients'], 'Required Client unavailable or withdrawn. No substitution.')
        selected = install.select(doc, target, version)
        tree, files = install.verified_asset(stage, selected, doc['expires'])
        install.check_client(tree, version, selected[3], target)
        compatibility = document((tree / 'share/ahri-tre/manifest.json').read_bytes())['compatibility']
        suffix = 'dylib' if sys.platform == 'darwin' else 'so'
        check(compatibility['rehearsal'] is False and compatibility['c_abi']['current'] == '2' and
              {'install.sh', 'lib/libduckdb.' + suffix, 'lib/libahri_tre_ffi_c.' + suffix} <= files,
              'A released ABI 2 Client is required.')
        check(active_root(base) == client, 'Client changed. Start again.')
        verified = subprocess.run(['/bin/bash', './install.sh', '--role', 'client', base / 'native', 'verify'],
                                  cwd=tree, stdin=subprocess.DEVNULL, capture_output=True, timeout=180)
        check(verified.returncode == 0, 'Client busy or verification failed. Check the installation separately.')
        check(active_root(base) == client and time.time() < doc['expires'], 'Client or approval changed. Retry.')
        stage_check(path, tree, encoded)
        return doc['expires']


def stage_check(path, tree, encoded):
    validate(path)
    # Never load Client dependencies into the process holding signing/trust
    # state. No inherited Client configuration, loader overrides or diagnostics.
    with tempfile.TemporaryDirectory(dir=tree.parent) as home:
        parsed = subprocess.run([sys.executable, '-IS', SCRIPTS / 'lib/native.py', tree / 'lib', path / 'client.toml'],
                                env={'HOME': home, 'PATH': '/usr/bin:/bin'}, cwd=home,
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, timeout=30)
        check(parsed.returncode == 0, 'Native Client refused the bootstrap.')
    # Same check as `tre-use check`, with a private staging root and no environment override.
    script = '''set -euo pipefail
scripts=$1; root=$2; selected=$3
IFS= read -r result
source "$scripts/lib/check.sh"
check_local'''
    report = subprocess.check_output(['/bin/bash', '-c', script, 'check', SCRIPTS, path.parent, path.name],
                                     env={'HOME': str(tree.parent), 'PATH': os.environ['PATH']},
                                     stderr=subprocess.DEVNULL, input=encoded + b'\n', timeout=90)
    check(json.loads(report)['ok'] is True, 'Staged Client check failed.')


def check_stage(stage, encoded, bootstrap):
    private(stage)
    check({p.name for p in stage.iterdir()} == {'deployment.json', 'client.toml'} and
          read(stage / 'deployment.json', 16 * LIMIT) == encoded and
          read(stage / 'client.toml') == bootstrap, 'Staged settings changed. Start again.')


def publish(stage, destination, refresh):
    # Atomic directory exchange leaves the entire old pair in the private
    # staging directory. Never fall back to two renames or a partial write.
    libc = c.CDLL(None, use_errno=True)
    if sys.platform == 'darwin':
        status = libc.renamex_np(os.fsencode(stage), os.fsencode(destination), 2 if refresh else 4)
    else:
        status = libc.renameat2(-100, os.fsencode(stage), -100, os.fsencode(destination), 2 if refresh else 1)
    check(status == 0, 'Atomic inventory update unavailable. Existing settings unchanged.')


def transact(root, base, name, download, issuer, target):
    refresh = issuer is None
    old = previous(root, name, refresh)
    records = inventory(root)
    if old:
        issuer = old['issuer']
    origin(issuer)
    raw = read(download, personal=False)
    approve(f'Fetch public verification metadata from {issuer} and verify the Client via the release catalogue?')
    data = verify(raw, current_trust(issuer), issuer, time.time())
    check(data['deployment_id'] not in records or records[data['deployment_id']][0] == name,
          'Deployment already configured under another name.')
    proposed = plan(data, old)
    if old:
        review('Before:', old)
    review('Replacement:' if old else 'New:', proposed)
    print('Runtime:', data['runtime'], 'Only the listed Datastores will be retained.')
    if old:
        before = {r['id']: r for r in old['datastores']}
        after = {r['id']: r for r in proposed['datastores']}
        print('Removed:', sorted(before.keys() - after.keys()), 'Added:', sorted(after.keys() - before.keys()))
        print('Changed:', sorted(uid for uid in before.keys() & after.keys() if before[uid] != after[uid]))
    client = active_root(base)
    proposed['client']['root'] = str(client)
    with tempfile.TemporaryDirectory(dir=root, prefix='.import-') as tmp:
        stage = Path(tmp) / name
        stage.mkdir()
        encoded = json.dumps(proposed, ensure_ascii=False, sort_keys=True).encode()
        write(stage / 'deployment.json', encoded)
        write(stage / 'client.toml', data['bootstrap'])
        if old and old['client']['root'] != str(client):
            print('The physical Client installation will change.')
        if proposed != old:
            approve(f'Save these settings for {name} after verification? No sign-in or software installation.')
        check(time.time() < data['expires_at'], 'Download expired. Request a new one.')
        check_stage(stage, encoded, data['bootstrap'])
        expires = verify_client(base, target, data['client_version'], client, stage, encoded)
        check(verify(raw, current_trust(issuer), issuer, time.time()) == data,
              'Trust changed. Retry with a fresh download.')
        check(previous(root, name, refresh) == old and inventory(root) == records,
              'Inventory changed during review. Start again.')
        check(active_root(base) == client, 'Client changed. Start again.')
        check_stage(stage, encoded, data['bootstrap'])
        check(time.time() < min(data['expires_at'], expires), 'Download or catalogue expired. Retry.')
        if proposed == old:
            print('Already current. No settings changed.')
            return
        publish(stage, root / name, refresh)
    print('Settings saved. Use tre-use qualify with a Datastore key to test access.')


def main(args):
    os.umask(0o077)
    check(sys.stdin.isatty() and sys.stdout.isatty() and sys.stderr.isatty(), 'Use a private interactive terminal.')
    action, name, filename, *options = args
    check(re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9._-]*', name) and
          ((action == 'import' and len(options) == 2 and options[0] == '--origin') or
           (action == 'refresh' and not options)), 'Invalid command.')
    # Do not forward proxy credentials, loader settings, shell startup files,
    # TLS overrides or Client options to the trust fetch or release tools.
    for key in list(os.environ):
        if key not in ('HOME', 'PATH', 'LANG', 'LC_CTYPE', 'XDG_CONFIG_HOME', 'TMPDIR'):
            del os.environ[key]
    target = install.prerequisites()
    home = Path.home()
    base = home / install.ROOT
    root = home / '.config/ahri-tre-use/deployments'
    check(base.resolve(strict=True) == base and root.resolve() == root)
    private(base)
    root.mkdir(parents=True, exist_ok=True)
    check(root.is_dir() and root.stat().st_uid == os.getuid() and not root.stat().st_mode & 0o022)
    with install.installer_lock(base):
        directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
            transact(root, base, name, Path(filename), options[-1] if options else None, target)
        finally:
            os.close(directory)
    print('Please delete the private download from Downloads and the trash.')


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except Stop as error:
        sys.exit(str(error))
    except BlockingIOError:
        sys.exit('Inventory or Client installer busy. Finish active work first.')
    except (KeyboardInterrupt, EOFError):
        sys.exit('Cancelled. Check tre-use list before retrying.')
    except Exception:
        # Do not disclose paths, identity, selections, native diagnostics or response bodies.
        sys.exit('Verification stopped. Check the origin, download, clock, Client installation and current trust.')
