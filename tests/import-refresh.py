"""Drive the installed CLI with private fake releases, a tty and no network."""
import base64
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pty
import select
import shlex
import signal
import subprocess
import sys
import time
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from installer import HOST_TARGET, INSTALLER, MAC, ROOT, SHARE, ReleaseFixture, installer_with_key

ISSUER = 'https://browser.example.test'
DEPLOYMENT = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'
X = dict(datastore_id='bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', display_name='Equal',
         datastore_key='first', execution_profiles=['read', 'write'])
Y = dict(datastore_id='cccccccc-cccc-4ccc-8ccc-cccccccccccc', display_name='Equal',
         datastore_key='second', execution_profiles=['other'])
BOOTSTRAP = f'''version = 1
deployment_id = "{DEPLOYMENT}"
trusted_runtime_origin = "https://service.example.test"
deployment_ca_certificates = ["""-----BEGIN CERTIFICATE-----
ZmFrZQ==
-----END CERTIFICATE-----"""]
'''.replace('\n', '\r\n')

# The synthetic installer emulates only activation and exact-tree verify. No
# privileged helper, registration, real receipt, daemon or native credentials.
# Bash 3.2 on macOS does not apply errexit to failed [[ ... ]] commands.
PRODUCER = '''#!/bin/bash
set -eu
[[ $1 == --role && $2 == client && $3 == "$HOME/.local/share/ahri-tre-use/installer/native" ]] || exit 1
root=versions/0123456789abcdef0123456789abcdef
if [[ $# == 3 ]]; then
  mkdir -p "$3/$root"
  cp -R install.sh bin lib include share "$3/$root/"
  ln -s "$root" "$3/current"
  exit
fi
[[ $# == 4 && $4 == verify && $(readlink "$3/current") == "$root" ]] || exit 1
for dir in bin lib share; do diff -r "$dir" "$3/$root/$dir"; done
[[ ! -e $HOME/busy ]] || exit 1
echo verified >> "$HOME/verified"
'''
CLIENT = '''#!/bin/bash
set -eu
[[ $1 == --config && -r $2 && $3 == --non-interactive ]] || exit 1
case "${*:4}" in
  'version --format json') echo '{"ok":true,"data":{"program":"ahri-tre","version":"1.2.3","target_platform":"PLATFORM"}}' ;;
  'doctor --strict --format json')
    if grep -q fail-doctor "$2"; then echo PRIVATE >&2; exit 1; fi
    echo '{"ok":true,"data":{"strict_mode":true,"runtime_context":"local_only","overall_status":"ok"}}' ;;
  *) exit 77 ;;
esac
'''
# Exercise the ABI call and error path, NOT actual TOML or CA acceptance.
LIBRARY = r'''
#include <stdio.h>
#include <string.h>
typedef struct { size_t size; unsigned flags; const char *path; } Config;
const char *ahri_tre_abi_version(void) { return "2"; }
int ahri_tre_client_create(Config *c, void **handle) {
    if (c->size != sizeof(Config) || c->flags) return 1;
    FILE *f = fopen(c->path, "r");
    char buf[1024] = {0};
    if (!f || !fread(buf, 1, 1023, f)) return 1;
    fclose(f);
    if (strstr(buf, "fail-native")) { fprintf(stderr, "PRIVATE"); return 1; }
    *handle = c;
    return 0;
}
void ahri_tre_client_free(void *handle) {}
'''
# Substitute the transport only in the disposable copy. Assert the request,
# including the absence of any authentication or request parameters.
TRANSPORT = '''
import io, email.message, time, os
real_clock = time.time
time.time = lambda: real_clock() + (3700 if os.path.exists('later') else 0)
class HTTPS:
    def __init__(self, host, port, timeout):
        assert host == 'browser.example.test' and port is None and timeout == 15
    def request(self, method, path, headers):
        assert (method, path) == ('GET', '/.well-known/ahri-tre-workstation-v1.json')
        assert headers == {'Accept':'application/json', 'Cache-Control':'no-cache, no-store'}
    def getresponse(self):
        with open('reads', 'a') as log:
            log.write('read\\n')
        with open('trust', 'rb') as f:
            r = io.BytesIO(f.read())
        r.status = 200
        r.headers = email.message.Message()
        r.headers['Content-Type'] = 'application/json'
        r.getheader = r.headers.get
        return r
    def close(self): pass
http.client.HTTPSConnection = HTTPS
'''


def b64(raw):
    return base64.b64encode(raw).decode()


class Connection(ReleaseFixture):
    def setUp(self):
        super().setUp()
        # A symlink outside a venv loses pyvenv.cfg and its isolated dependencies.
        python = self.stage / 'python3'
        python.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} "$@"\n')
        python.chmod(0o700)
        suffix, platform = ('dylib', 'aarch64-macos-unix') if HOST_TARGET == MAC else ('so', 'x86_64-linux-unix')
        lib = self.stage / 'fake'
        subprocess.run(['cc', '-shared', '-fPIC', '-x', 'c', '-', '-o', lib], input=LIBRARY, text=True, check=True)
        self.native(HOST_TARGET, extra={'install.sh': PRODUCER, 'bin/ahri-tre': CLIENT.replace('PLATFORM', platform),
                    'lib/libahri_tre_ffi_c.' + suffix: lib.read_bytes(), 'lib/libduckdb.' + suffix: lib.read_bytes()})
        self.cli('--apply')
        self.cli('--apply', '--client', '1.2.3')
        self.base = self.home / '.local/share/ahri-tre-use/installer'
        tools = next(self.base.glob('tools-*'))
        self.assertEqual((tools / 'install.py').read_bytes(), self.script.read_bytes())
        with (tools / 'scripts/lib/handoff.py').open('a') as module:
            module.write(TRANSPORT)
        self.entry = self.home / '.config/ahri-tre-use/deployments/trial'
        self.download = self.stage / 'workstation.tre'
        self.trust = self.stage / 'trust'
        self.signer = Ed25519PrivateKey.generate()
        self.issue()

    def issue(self, rows=(X, Y), revision=7, bootstrap=BOOTSTRAP, issued=None):
        pub = self.signer.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        trust = dict(issuer=ISSUER, deployment_id=DEPLOYMENT, revision=revision, client_version='1.2.3',
                     bootstrap_sha256=hashlib.sha256(bootstrap.encode()).hexdigest())
        self.trust.write_text(json.dumps(dict(trust, signer=b64(pub))))
        now = issued or int(time.time()) - 10
        body = json.dumps(dict(trust, kind='ahri-tre.connection.v1', issued_at=now, expires_at=now+3600,
                               datastores=rows, client_toml=bootstrap), indent=1).encode()
        self.download.write_text(json.dumps(dict(payload=b64(body), signature=b64(self.signer.sign(body)))))

    def invoke(self, action='refresh', *, ok=True, review=None, answer='yes', name='trial'):
        args = [self.command, action, name, self.download]
        if action == 'import':
            args.extend(['--origin', ISSUER])
        master, slave = pty.openpty()
        output = b''
        try:
            with subprocess.Popen(args, cwd=self.stage, env=self.env, stdin=slave, stdout=slave, stderr=slave) as p:
                try:
                    deadline = time.monotonic() + 25
                    while p.poll() is None or select.select([master], [], [], 0)[0]:
                        self.assertLess(time.monotonic(), deadline, output)
                        if select.select([master], [], [], .1)[0]:
                            output += os.read(master, 65536)
                            if output.endswith(b'Type yes to continue: '):
                                save = b'Save these settings' in output
                                if save and review:
                                    review()
                                if save and answer is None:
                                    p.send_signal(signal.SIGINT)
                                else:
                                    os.write(master, ((answer if save else 'yes') + '\n').encode())
                finally:
                    if p.poll() is None:
                        p.kill()
        finally:
            os.close(master)
            os.close(slave)
        self.assertEqual(p.returncode, 0 if ok else 1, output)
        self.assertNotIn(b'PRIVATE', output)
        return output.decode()

    def snapshot(self):
        return self.entry.stat().st_ino, {p.name: p.read_bytes() for p in self.entry.iterdir()}

    def test_staging_failure_and_cancellation(self):
        self.invoke('import')
        before = self.snapshot()
        for case in ('fail-native', 'fail-doctor'):
            self.issue([X], 8, BOOTSTRAP + '# ' + case)
            self.invoke(ok=False)
            self.assertEqual(before, self.snapshot())
        self.issue([X])
        self.assertIn('Cancelled', self.invoke(ok=False, answer='no'))
        self.assertEqual(before, self.snapshot())

        def damage():
            staged = next(self.entry.parent.glob('.import-*/trial'))
            (staged / 'client.toml').write_text('not reviewed')

        self.invoke(ok=False, review=damage)
        self.assertEqual(before, self.snapshot())
        self.assertEqual(list(self.entry.parent.iterdir()), [self.entry])

    def test_no_release_key(self):
        requests = (self.stage / 'requests').read_bytes()
        next(self.base.glob('tools-*/install.py')).write_text(installer_with_key(None))
        self.assertIn('No production catalogue key', self.invoke('import', ok=False))
        self.assertFalse((self.stage / 'reads').exists())
        self.assertEqual((self.stage / 'requests').read_bytes(), requests)
        self.assertFalse(self.entry.exists())

    def test_pinned_installer_rejects_fixture_signer(self):
        next(self.base.glob('tools-*/install.py')).write_text(INSTALLER)
        state = self.base / 'catalogue.json'
        before = state.read_bytes()
        self.doc['sequence'] += 1
        self.sign()
        requests = self.stage / 'requests'
        downloads = requests.read_text().count('/client-v')
        self.invoke('import', ok=False)
        self.assertTrue(requests.read_text().endswith('catalogue-v1.json.sig\n'))
        self.assertEqual(requests.read_text().count('/client-v'), downloads)
        self.assertEqual(state.read_bytes(), before)
        self.assertFalse((self.home / 'verified').exists())
        self.assertFalse(self.entry.exists())

    def check_catalogue_lifetime_limit(self, action):
        state = self.base / 'catalogue.json'
        requests = self.stage / 'requests'
        before = self.snapshot() if action == 'refresh' else None
        saved = state.read_bytes()
        downloads = requests.read_text().count('/client-v')
        self.doc['sequence'] += 1
        self.doc['expires'] = self.doc['issued'] + 7_862_401
        self.sign()
        self.invoke(action, ok=False)
        self.assertTrue(requests.read_text().endswith('catalogue-v1.json.sig\n'))
        self.assertEqual(state.read_bytes(), saved)
        self.assertEqual(requests.read_text().count('/client-v'), downloads)
        if action == 'import':
            self.assertFalse(self.entry.exists())
        else:
            self.assertEqual(self.snapshot(), before)

        self.doc['expires'] -= 1
        self.sign()
        self.assertIn('Settings saved', self.invoke(action))
        self.assertEqual(json.loads(state.read_bytes())[0], self.doc['sequence'])
        self.assertEqual(requests.read_text().count('/client-v'), downloads + 1)

    def test_catalogue_lifetime_limit_on_import(self):
        self.check_catalogue_lifetime_limit('import')

    def test_catalogue_lifetime_limit_on_refresh(self):
        self.invoke('import')
        self.issue([X], 8)
        self.check_catalogue_lifetime_limit('refresh')

    def test_expired_review(self):
        requests = (self.stage / 'requests').read_bytes()
        output = self.invoke('import', review=(self.stage / 'later').touch, ok=False)
        self.assertIn('Download expired', output)
        self.assertFalse(self.entry.exists())
        self.assertEqual((self.stage / 'requests').read_bytes(), requests)

    def test_interrupt_during_review_preserves_existing_entry(self):
        self.invoke('import')
        before = self.snapshot()
        self.issue([X])
        self.assertIn('Cancelled. Check tre-use list', self.invoke(ok=False, answer=None))
        self.assertEqual(before, self.snapshot())

    def test_revalidate_after_review(self):
        self.invoke('import')
        before = self.snapshot()
        self.issue([X])
        self.invoke(ok=False, review=lambda: self.trust.write_text('{}'))
        self.issue([X])
        busy = self.home / 'busy'
        self.invoke(ok=False, review=busy.touch)
        busy.unlink()

        def withdraw():
            self.doc['sequence'] += 1
            self.doc['clients'] = {}
            self.sign()

        self.assertIn('withdrawn', self.invoke(ok=False, review=withdraw))
        self.assertEqual(before, self.snapshot())

    def test_target_only_import_and_platform_withdrawal(self):
        assets = self.client['targets']
        other = next(target for target in assets if target != HOST_TARGET)
        requests = self.stage / 'requests'
        verified = self.home / 'verified'

        def approve_only(target):
            self.doc['sequence'] += 1
            self.client['targets'] = {target: assets[target]}
            self.sign()

        approve_only(other)
        downloads = requests.read_text().count('/client-v')
        self.assertIn('withdrawn', self.invoke('import', ok=False))
        self.assertEqual(requests.read_text().count('/client-v'), downloads)
        self.assertFalse(self.entry.exists())
        self.assertFalse(verified.exists())

        approve_only(HOST_TARGET)
        self.invoke('import')
        verified.unlink()
        before = self.snapshot()
        self.issue([X], 8)
        self.assertIn('withdrawn', self.invoke(ok=False, review=lambda: approve_only(other)))
        self.assertEqual(requests.read_text().count('/client-v'), downloads + 1)
        self.assertFalse(verified.exists())
        self.assertEqual(self.snapshot(), before)

    def test_replacement_rotation_and_history(self):
        self.invoke('import')
        record = self.entry / 'deployment.json'
        local = json.loads((ROOT / 'examples/deployment.example.json').read_bytes())
        settings = json.loads(record.read_bytes())
        settings.update(description=local['description'], server=local['server'])
        record.write_text(json.dumps(settings))
        self.issue([X])
        self.assertIn('Removed:', self.invoke())
        after = json.loads(record.read_bytes())
        self.assertEqual(after['server'], local['server'])
        self.assertEqual(after['description'], local['description'])
        self.assertEqual([r['id'] for r in after['datastores']], [X['datastore_id']])
        before = self.snapshot()
        # Removing a selection must not erase the revision's binding history.
        self.issue([dict(Y, execution_profiles=['different'])])
        self.invoke(ok=False)
        for change in [dict(datastore_key='second'), dict(execution_profiles=['other'])]:
            self.issue([dict(X, **change)], 8)
            self.invoke(ok=False)
        self.signer = Ed25519PrivateKey.generate()
        self.issue([Y])
        self.invoke(ok=False)
        self.assertEqual(self.snapshot(), before)
        self.issue([Y], 8)
        self.invoke()
        self.assertEqual(json.loads(record.read_bytes())['revision'], 8)
        before = self.snapshot()
        self.issue([Y], 7)
        self.assertIn('Older revision', self.invoke(ok=False))
        self.assertEqual(self.snapshot(), before)

    def test_busy_links_and_duplicates(self):
        self.invoke('import')
        before = self.snapshot()
        self.invoke('import', name='duplicate', ok=False)
        self.assertFalse((self.entry.parent / 'duplicate').exists())
        self.issue([X])
        fd = os.open(self.entry.parent, os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_SH)
            self.assertIn('busy', self.invoke(ok=False))
        finally:
            os.close(fd)
        with (self.base / 'lock').open() as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIn('busy', self.invoke(ok=False))

        def check_locked():
            result = subprocess.run([self.command, 'check', 'trial'], env=self.env, capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn(b'busy', result.stderr)

        self.invoke(review=check_locked, answer='no', ok=False)
        saved = self.download.rename(self.stage / 'saved')
        self.download.symlink_to(saved)
        self.invoke(ok=False)
        self.download.unlink()
        saved.rename(self.download)
        os.link(self.base / 'lock', self.stage / 'extra')
        self.invoke(ok=False)
        self.assertEqual(before, self.snapshot())

    def test_download_and_catalogue_fail_closed(self):
        self.issue([X, dict(Y, execution_profiles=['read'])])
        self.invoke('import', ok=False)
        self.issue([X], issued=int(time.time())-3601)
        self.invoke('import', ok=False)
        self.issue([X])
        self.trust.unlink()
        self.invoke('import', ok=False)
        self.issue([X])
        self.cat.write_bytes(self.cat.read_bytes() + b' ')
        self.invoke('import', ok=False)
        self.sign()
        binary = self.base / 'native/current/bin/ahri-tre'
        binary.write_text('#!/bin/bash\ntouch "$HOME/unverified"\n')
        self.invoke('import', ok=False)
        self.assertFalse((self.home / 'unverified').exists())
        self.assertFalse(self.entry.exists())

    def test_candidate_refusal_before_verification_or_load(self):
        # Instrument only the disposable interpreter helper, never a real Client.
        helper = next(self.base.glob('tools-*/scripts/lib/native.py'))
        marker = self.stage / 'loaded'
        helper.write_text(f'from pathlib import Path\nPath({str(marker)!r}).touch()\n' + helper.read_text())
        self.invoke('import')
        self.assertTrue(marker.exists())
        marker.unlink()
        verified = self.home / 'verified'
        verified.unlink()
        before = self.snapshot()
        for case in [dict(override={'compatibility': dict(rehearsal=True, client_bootstrap=1, c_abi={'current': '2'})}),
                     dict(omit=SHARE + 'licenses/DUCKDB-LICENSE.txt')]:
            with self.subTest(case=case):
                self.doc['sequence'] += 1
                self.native(HOST_TARGET, extra={'install.sh': 'touch "$HOME/verified"; exit 1'}, **case)
                self.sign()
                self.issue([X], 8)
                self.invoke(ok=False)
                self.assertEqual(self.snapshot(), before)
                self.assertFalse(verified.exists())
                self.assertFalse(marker.exists())

    def test_import_refuses_incomplete_candidate(self):
        self.doc['sequence'] += 1
        self.native(HOST_TARGET, omit=SHARE + 'licenses/PostgreSQL-LICENSE.txt',
                    extra={'install.sh': 'touch "$HOME/verified"; exit 1'})
        self.sign()
        self.invoke('import', ok=False)
        self.assertFalse(self.entry.exists())
        self.assertFalse((self.home / 'verified').exists())

    def test_install_check_and_noop(self):
        out = self.invoke('import')
        self.assertIn('Settings saved', out)
        for row in (X, Y):
            self.assertIn(row['datastore_id'], out)
        self.assertEqual((self.entry / 'client.toml').read_bytes(), BOOTSTRAP.encode())
        for path in [self.entry, *self.entry.iterdir()]:
            self.assertEqual(path.stat().st_mode & 0o777, 0o700 if path.is_dir() else 0o600)
        before = self.entry.stat().st_ino
        self.assertIn('Already current', self.invoke())
        self.assertEqual(self.entry.stat().st_ino, before)
        self.assertEqual((self.stage / 'reads').read_text().splitlines(), ['read']*4)
        subprocess.run([self.command, 'check', 'trial'], env=self.env, check=True, capture_output=True)
        selection = subprocess.run([self.command, 'qualify', 'trial', 'first'], env=self.env, capture_output=True)
        self.assertEqual(selection.returncode, 1)
        self.assertIn(b'multiple approved profiles', selection.stderr)


if __name__ == '__main__':
    unittest.main()
