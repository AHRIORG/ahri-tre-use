"""End-to-end workstation fixture. Run only in tests/tre-use-workspace.sh."""
import hashlib
import json
import os
from pathlib import Path
import pty
import subprocess
import shutil
import signal
import sys
import unittest

HOME = Path('/home/test user')
SITE = HOME / '.config/ahri-tre-use/deployments/research'
PROJECT = HOME / 'visit summary'
PACKAGE = HOME / 'Client package'
DEP = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'
STORE = 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb'
LOGIN = 'cccccccc-cccc-4ccc-8ccc-cccccccccccc'
REF = dict(deployment_id=DEP, runtime_login_id=LOGIN, session_id='dddddddd-dddd-4ddd-8ddd-dddddddddddd')
CREDENTIAL = Path('/run/ahri-tre/client/credential')
SOCKET = HOME / 'native.sock'
SESSION = dict(session=REF, name='example', availability='live', execution_profile='standard',
               datastore_key='key', datastore_id=STORE)
CONNECT = ['connect', 'research', '--datastore', 'key', '--execution-profile', 'standard']
STATUS = ['session', 'status', 'research', '--format', 'json']


def native(args):
    assert args[:2] == ['--config', str(SITE / 'client.toml')]
    args = args[2:]
    if args[:1] == ['--non-interactive']:
        args = args[1:]
    if args[:1] == ['--session']:
        assert json.loads(args[1]) == {'ref': REF}
        args = args[2:]
    # These are canned stream/exit fixtures, NOT a disclosure policy or proof of admission.
    if args[:1] == ['query']:
        assert args[-4:] == ['--format', 'csv', '--to', '-']
        if len(json.loads(args[2])) > 1:
            print('native admission refused', file=sys.stderr)
            sys.exit(5)
        print('count\n2')
        return
    if args[:4] == ['--study', 'Example', 'dataset', 'export']:
        if args[5] != 'summary':
            print('native admission refused', file=sys.stderr)
            sys.exit(5)
        sys.stdout.buffer.write(b'fictional\n1\n2\n')
        return
    if args[:1] == ['--source-file']:
        assert args[2:6] == ['--study', 'Output', 'dataset', 'transform']
        assert subprocess.check_output(['git', 'show', 'HEAD:' + args[1]]).decode() == args[args.index('--sql') + 1]
        assert json.loads(args[args.index('--inputs') + 1])[0]['version'] == '1.0.0'
        with (HOME / 'submissions').open('a') as f:
            f.write('submitted\n')
        if (HOME / 'lost').exists():
            sys.exit(3)
        print('synthetic registration and lineage')
        return
    if args == ['wait']:
        print('ready', flush=True)
        sys.stdin.buffer.read()
        return
    if args[:1] == ['transfer']:
        assert '--session' in sys.argv and '--non-interactive' in sys.argv
        sys.stdout.buffer.write(Path(args[1]).read_bytes() + sys.stdin.buffer.read())
        print(args[2], file=sys.stderr)
        sys.exit(17)
    if args == ['--help']:
        assert '--session' not in sys.argv and '--non-interactive' not in sys.argv
        print('native help')
        return
    assert args[-2:] == ['--format', 'json']
    args = args[:-2]
    command = '.'.join(args[:2]).replace('-', '_')
    if args == ['version']:
        data = dict(program='ahri-tre', version='0.19.0', target_platform='x86_64-linux-unix')
    elif args == ['doctor', '--strict']:
        data = dict(strict_mode=True, runtime_context='local_only', overall_status='ok')
    elif args[:1] == ['daemon']:
        if args[1] == 'start':
            import socket
            with socket.socket(socket.AF_UNIX) as sock:
                sock.bind(str(SOCKET))
        if args[1] == 'stop':
            assert not CREDENTIAL.exists()
            SOCKET.unlink()
        running = SOCKET.exists()
        data = dict(status='running' if running else 'stopped', running=running,
                    action='started' if args[1] == 'start' else 'status', socket=dict(path=str(SOCKET)),
                    pid=1 if args[1] == 'start' else None)
    elif args[:1] == ['auth']:
        if args[1] == 'status' and (HOME / 'expired').exists():
            print(json.dumps(dict(ok=False, error=dict(error_type='authentication_rejected'))))
            sys.exit(6)
        if args[1] == 'login':
            assert sys.stderr.isatty()
            assert not CREDENTIAL.exists()
            CREDENTIAL.write_text('fake-secret')
        assert CREDENTIAL.exists()
        if args[1] == 'logout':
            assert not (HOME / 'opening').exists()
            CREDENTIAL.unlink()
            if (HOME / 'lost').exists():
                sys.exit(3)
            data = dict(revoked=True)
        else:
            data = dict(deployment_id=DEP, runtime_login_id=STORE if (HOME / 'new-login').exists() else LOGIN,
                        issuer='example', subject='fictional')
    elif args == ['execution-profile', 'list']:
        data = dict(execution_profiles=[dict(identifier='standard', datastore='key')])
    elif args[:2] == ['session', 'open']:
        assert args[3:] == ['--execution-profile', 'standard']
        (HOME / 'opening').write_text(json.dumps(dict(SESSION, name=args[2])))
        if (HOME / 'interrupt').exists():
            sys.exit(3)
        data = dict(session=json.loads((HOME / 'opening').read_text()))
    elif args in (['session', 'status'], ['datastore', 'ping']):
        assert '--session' in sys.argv
        data = dict(session=json.loads((HOME / 'opening').read_text()), datastore=dict(id=STORE),
                    metadata=dict(ready=True), lake=dict(ready=True))
    elif args == ['session', 'list']:
        sessions = [json.loads((HOME / 'opening').read_text())] if (HOME / 'opening').exists() else []
        if (HOME / 'shared').exists():
            sessions.append(dict(SESSION, session=dict(REF, session_id=DEP)))
        data = dict(sessions=sessions)
    elif args[:2] == ['session', 'close']:
        assert json.loads(args[2]) == {'ref': REF}
        (HOME / 'opening').unlink()
        data = dict(session=dict(SESSION, availability='closed'))
    elif args == ['study', 'list']:
        assert '--session' in sys.argv
        data = dict(studies=[dict(study=dict(study=dict(kind='study', id=DEP, datastore_id=STORE)))])
    elif args[:1] == ['--study']:
        assert json.loads(args[1]) == dict(kind='study', id=DEP, datastore_id=STORE)
        assert args[2:] == ['dataset', 'list', '--include-versions']
        data = dict(datasets=[dict(versions=[dict(description='full metadata', classification='High')])])
    else:
        raise AssertionError(args)
    if args[0] in ('execution-profile', 'session', 'datastore', 'study', '--study'):
        print(json.dumps(dict(ok=True, kind=command, data=data, warnings=[], protocol_version='2.2.0', request_id=DEP)))
    else:
        print(json.dumps(dict(ok=True, command=command, data=data)))


class Workspace(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(HOME / '.config', ignore_errors=True)
        for folder in [SITE, PROJECT, PACKAGE / 'bin', PACKAGE / 'share/ahri-tre', CREDENTIAL.parent]:
            folder.mkdir(parents=True, exist_ok=True)
        for file in HOME.iterdir():
            if not file.is_dir():
                file.unlink()
        CREDENTIAL.unlink(missing_ok=True)
        for tool in ('ahri-tre', 'ahri-tred'):
            binary = PACKAGE / 'bin' / tool
            if binary.exists():
                continue
            binary.write_text('#!/bin/bash\nexec python3 -IB /test.py native "$@"\n')
            binary.chmod(0o700)
        (PACKAGE / 'share/ahri-tre/client-credential-directory.sh').write_text('''
[[ $1 == check && $2 == "$(id -un)" && $3 == "$HOME/Client package" && ! -e $HOME/unregistered ]]
''')
        bootstrap = f'deployment_id = "{DEP}"\n'.encode()
        (SITE / 'client.toml').write_bytes(bootstrap)
        client = dict(root=str(PACKAGE), version='0.19.0', bootstrap_sha256=hashlib.sha256(bootstrap).hexdigest())
        (SITE / 'deployment.json').write_text(json.dumps(dict(schema_version=1, client=client, deployment_id=DEP,
            datastores=[dict(key='key', id=STORE, execution_profiles=['standard'])])))

    def call(self, args, terminal=False, code=0, **kw):
        master, slave = pty.openpty()
        try:
            streams = dict(stdin=slave, stdout=slave, stderr=slave) if terminal else dict(capture_output=True)
            p = subprocess.run(['/tools/scripts/tre-use', *args], cwd=PROJECT, timeout=12, **streams, **kw)
            if terminal:
                os.set_blocking(master, False)
                try:
                    p.stderr = os.read(master, 4096)
                except BlockingIOError:
                    p.stderr = b''
            self.assertEqual(p.returncode, code, p.stderr)
            return p
        finally:
            os.close(master)
            os.close(slave)

    def test_connect_once(self):
        self.call(CONNECT, terminal=True)
        self.assertEqual(json.loads(self.call(STATUS).stdout)['data']['session']['session'], REF)
        self.call(CONNECT, terminal=True)

    def test_independent_calls(self):
        self.call(CONNECT, terminal=True)
        call = ['exec', 'research', '--']
        reply = self.call(call + ['study', 'list', '--format', 'json'])
        study = json.loads(reply.stdout)['data']['studies'][0]['study']['study']
        reply = self.call(call + ['--study', json.dumps(study), 'dataset', 'list', '--include-versions', '--format', 'json'])
        self.assertIn(b'full metadata', reply.stdout)
        self.assertIn(b'High', reply.stdout)
        (PROJECT / 'an input').write_bytes(b'\xff')
        result = self.call(call + ['transfer', 'an input', '$(echo bad)'], input=b'\x00\x80', code=17)
        self.assertEqual((result.stdout, result.stderr), (b'\xff\x00\x80', b'$(echo bad)\n'))
        for option in ['--session', '--non-interactive', '--config=/bad']:
            self.assertFalse(self.call(call + [option], code=1).stdout)
        (HOME / 'opening').unlink()
        self.assertFalse(self.call(call + ['study', 'list'], code=1).stdout)
        self.assertEqual(self.call(['exec', 'research', '--native', '--', '--help']).stdout, b'native help\n')

    def test_disconnect(self):
        self.call(CONNECT, terminal=True)
        shared = HOME / 'shared'
        shared.touch()
        self.assertIn(b'shared', self.call(['disconnect', 'research'], code=1).stderr)
        self.assertTrue((HOME / 'opening').exists())
        shared.unlink()
        self.call(['disconnect', 'research'])
        self.assertFalse(CREDENTIAL.exists() or SOCKET.exists() or (HOME / 'opening').exists())
        self.call(STATUS, code=1)

    def test_uncertain_logout(self):
        self.call(CONNECT, terminal=True)
        (HOME / 'lost').touch()
        for _ in range(2):
            self.assertIn(b'unconfirmed', self.call(['disconnect', 'research'], code=1).stderr)
        self.assertFalse(CREDENTIAL.exists())
        self.call(CONNECT, terminal=True, code=1)
        self.call(['disconnect', 'research', '--forget'], code=1)
        self.call(CONNECT, terminal=True)

    def test_registration_idle_and_private_login(self):
        self.call(CONNECT, code=1)
        self.call(CONNECT[:-1] + ['different'], terminal=True, code=1)
        marker = HOME / 'unregistered'
        marker.touch()
        self.call(CONNECT, terminal=True, code=1)
        marker.unlink()
        CREDENTIAL.write_text('busy')
        self.call(CONNECT, terminal=True, code=1)
        self.assertEqual(CREDENTIAL.read_text(), 'busy')
        self.assertFalse(SOCKET.exists())

    def test_rotation_renewal_and_replacement(self):
        self.call(CONNECT, terminal=True)
        record = HOME / '.config/ahri-tre-use/workspace/connection.json'
        self.assertEqual(record.stat().st_mode & 0o777, 0o600)
        for private in ['fake-secret', 'fictional', 'issuer']:
            self.assertNotIn(private, record.read_text())
        CREDENTIAL.write_text('rotated')
        self.call(STATUS)
        (HOME / 'expired').touch()
        self.assertIn(b'authentication_rejected', self.call(STATUS, code=1).stderr)
        (HOME / 'expired').unlink()
        (HOME / 'new-login').touch()
        self.call(STATUS, code=1)
        self.call(['disconnect', 'research'], code=1)
        self.assertTrue(CREDENTIAL.exists() and SOCKET.exists())

    def test_never_adopt_replacement(self):
        self.call(CONNECT, terminal=True)
        opening = HOME / 'opening'
        actual = json.loads(opening.read_text())
        for mismatch in [dict(datastore_id=DEP), dict(datastore_key='other'), dict(execution_profile='other'),
                         dict(availability='persisted_only'), dict(session=dict(REF, session_id=STORE))]:
            opening.write_text(json.dumps({**actual, **mismatch}))
            self.call(STATUS, code=1)
        self.call(['disconnect', 'research'], code=1)
        self.assertTrue(opening.exists())
        opening.write_text(json.dumps(actual))
        import socket
        SOCKET.unlink()
        with socket.socket(socket.AF_UNIX) as sock:
            sock.bind(str(SOCKET))
        self.call(STATUS, code=1)
        self.call(['exec', 'research', '--native', '--', '--help'], code=1)
        self.call(['disconnect', 'research'], code=1)
        self.assertTrue(SOCKET.exists() and CREDENTIAL.exists())

    def test_interrupt_after_open(self):
        (HOME / 'interrupt').touch()
        error = self.call(CONNECT, terminal=True, code=1).stderr
        self.assertIn(b'cleanup unconfirmed', error)
        self.call(STATUS, code=1)
        self.call(['disconnect', 'research'], code=1)
        self.assertTrue((HOME / 'opening').exists())
        self.call(['exec', 'research', '--native', '--', 'session', 'list', '--format', 'json'])

    def test_streaming_lock_and_signal(self):
        self.call(CONNECT, terminal=True)
        with subprocess.Popen(['/tools/scripts/tre-use', 'exec', 'research', '--', 'wait'], cwd=PROJECT,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE) as child:
            self.assertEqual(child.stdout.readline(), b'ready\n')
            self.assertIn(b'busy', self.call(['disconnect', 'research'], code=1).stderr)
            child.terminate()
            self.assertEqual(child.wait(timeout=3), -signal.SIGTERM)
        self.call(['disconnect', 'research'])

    def test_invalid_saved_binding(self):
        self.call(CONNECT, terminal=True)
        file = HOME / '.config/ahri-tre-use/workspace/connection.json'
        record = json.loads(file.read_text())
        record['ref']['runtime_login_id'] = DEP
        file.write_text(json.dumps(record))
        self.assertIn(b'identity', self.call(STATUS, code=1).stderr)

    def test_native_stream_parity_and_no_mutation_replay(self):
        self.call(CONNECT, terminal=True)
        native = [PACKAGE / 'bin/ahri-tre', '--config', SITE / 'client.toml', '--non-interactive',
                  '--session', json.dumps({'ref': REF})]
        call = ['exec', 'research', '--']
        inputs = [dict(alias=name, asset=dict(kind='name', study=dict(kind='name', name='Example'),
                      name=name, asset_type='dataset'), version='1.0.0') for name in ['summary', 'protected']]
        examples = [['--study', 'Example', 'dataset', 'export', '--dataset', name, '--format', 'csv', '--to', '-']
                    for name in ['summary', 'protected', 'unauthorized']]
        examples += [['query', '--inputs', json.dumps(rows), '--sql', 'SELECT count(*) FROM summary',
                      '--format', 'csv', '--to', '-'] for rows in [inputs[:1], inputs]]
        for args, expected in zip(examples, [0, 5, 5, 0, 5]):
            direct = subprocess.run(native + args, capture_output=True, cwd=PROJECT)
            actual = self.call(call + args, code=expected)
            self.assertEqual((actual.returncode, actual.stdout, actual.stderr),
                             (direct.returncode, direct.stdout, direct.stderr))
        sql = 'SELECT count(*) AS n FROM protected'
        (PROJECT / 'example.sql').write_text(sql)
        for args in [['init', '-q'], ['add', 'example.sql'], ['commit', '-qm', 'Synthetic fixture']]:
            subprocess.run(['git', '-c', 'user.email=fixture@example.test', '-c', 'user.name=Fixture', *args],
                           cwd=PROJECT, check=True)
        transform = ['--source-file', 'example.sql', '--study', 'Output', 'dataset', 'transform',
                     '--dataset', 'counts', '--inputs', json.dumps(inputs[1:]), '--sql', sql,
                     '--description', 'Example counts', '--format', 'json']
        self.assertIn(b'lineage', self.call(call + transform).stdout)
        (HOME / 'lost').touch()
        self.call(call + transform, code=3)
        self.assertEqual((HOME / 'submissions').read_text().splitlines(), ['submitted', 'submitted'])

    def test_signed_inventory_and_changed_settings(self):
        path = SITE / 'deployment.json'
        entry = json.loads(path.read_text())
        entry.update(schema_version=2, issuer='https://example.test', revision=1, signer='A' * 43 + '=',
                     bindings={'b' * 64: STORE}, revision_bindings={STORE: 'c' * 64})
        entry['datastores'][0].update(display_name='Example')
        path.write_text(json.dumps(entry))
        self.call(CONNECT, terminal=True)
        self.call(STATUS)
        entry['datastores'][0].update(id=DEP)
        entry['revision_bindings'][DEP] = 'a' * 64
        path.write_text(json.dumps(entry))
        self.assertFalse(self.call(STATUS, code=1).stdout)
        (SITE / 'client.toml').write_text('changed')
        self.assertFalse(self.call(['exec', 'research', '--native', '--', '--help'], code=1).stdout)


if __name__ == '__main__':
    assert Path(__file__) == Path('/test.py') and Path.home() == HOME
    if sys.argv[1:2] == ['native']:
        native(sys.argv[2:])
    else:
        unittest.main()
