"""Exercise Mac serialization with a fake Client, not /run, login or a daemon."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import tempfile
import unittest


class MacWorkspace(unittest.TestCase):
    def test_signalled_native_command_releases_only_its_own_lock(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name).resolve()
        root = home / '.config/ahri-tre-use'
        site = root / 'deployments/trial'
        package = home / 'Client package'
        for directory in (site, package / 'bin', package / 'share/ahri-tre', root / 'workspace'):
            directory.mkdir(mode=0o700, parents=True)
        (package / 'share/ahri-tre/client-credential-directory.sh').write_text('[[ $1 == check && $3 == "$HOME/Client package" ]]\n')
        binary = package / 'bin/ahri-tre'
        binary.write_text('''#!/bin/bash
case "${*:3}" in
  '--non-interactive version --format json') echo '{"ok":true,"data":{"program":"ahri-tre","version":"1.2.3","target_platform":"aarch64-macos-unix"}}' ;;
  '--non-interactive doctor --strict --format json') echo '{"ok":true,"data":{"strict_mode":true,"runtime_context":"local_only","overall_status":"ok"}}' ;;
  interrupt) kill -TERM "$$" ;;
  probe) exit 17 ;;
  *) exit 99 ;;
esac
''')
        binary.chmod(0o700)
        shutil.copy(binary, package / 'bin/ahri-tred')
        deployment = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'
        bootstrap = f'deployment_id = "{deployment}"\n'.encode()
        (site / 'client.toml').write_bytes(bootstrap)
        client = dict(root=str(package), version='1.2.3', bootstrap_sha256=hashlib.sha256(bootstrap).hexdigest())
        store = dict(key='key', id='bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', execution_profiles=['standard'])
        record = dict(schema_version=1, client=client, deployment_id=deployment, datastores=[store])
        (site / 'deployment.json').write_text(json.dumps(record))
        info = package.stat()
        target = dict(name='trial', client=client, deployment_id=deployment, installation=[info.st_dev, info.st_ino])
        saved = root / 'workspace/connection.json'
        saved.write_text(json.dumps(dict(phase='authenticating', target=target)))
        saved.chmod(0o600)
        lock = root / '.qualify.lock'

        def call(command):
            script = Path(__file__).resolve().parents[1] / 'scripts/tre-use'
            return subprocess.run([script, 'exec', 'trial', '--native', '--', command], cwd=home,
                                  env={'HOME': str(home), 'PATH': os.environ['PATH']},
                                  timeout=10, capture_output=True)

        lock.mkdir()
        self.assertIn(b'Mac Client busy', call('probe').stderr)
        lock.rmdir()
        interrupted = call('interrupt')
        self.assertEqual(interrupted.returncode, -signal.SIGTERM, interrupted.stderr)
        self.assertFalse(lock.exists())
        self.assertEqual(call('probe').returncode, 17)
        self.assertFalse(lock.exists())


if __name__ == "__main__":
    unittest.main()
