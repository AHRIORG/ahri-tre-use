"""Run the CLI with synthetic releases, no network, no live Client or persistent key."""

import hashlib
import io
import json
import os
import platform
import shutil
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / 'docs/contracts/releases-v1/catalogue.example.json'
LINUX = 'x86_64-unknown-linux-gnu'
MAC = 'aarch64-apple-darwin'
HOST_TARGET = MAC if platform.system() == 'Darwin' else LINUX
INSTALLER = (ROOT / 'install.py').read_text()


def description(path):
    return {'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'size': path.stat().st_size}


class ReleaseFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.private = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.private.cleanup)
        cls.key = Path(cls.private.name) / 'test.pem'
        subprocess.run(['openssl', 'genrsa', '-out', cls.key, '3072'], check=True, capture_output=True)
        cls.public = subprocess.check_output(['openssl', 'rsa', '-in', cls.key, '-pubout'], stderr=subprocess.PIPE)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.stage = Path(temp.name).resolve()
        self.home = self.stage / 'test home'
        self.home.mkdir()
        self.command = self.home / '.local/bin/tre-use'
        self.cat = self.stage / 'catalogue-v1.json'
        self.env = dict(HOME=str(self.home), PATH=f'{self.stage}:/usr/bin:/bin', TMPDIR=str(self.stage))
        for name in ('bwrap', 'jq', 'shasum'):
            tool = shutil.which(name)
            if tool:
                (self.stage / name).symlink_to(tool)
        self.script = self.stage / 'installer.py'
        # Inject only into the disposable copy. No test key or override in the product.
        self.script.write_text(INSTALLER.replace('RELEASE_KEY = None', f'RELEASE_KEY = {self.public!r}'))
        curl = self.stage / 'curl'
        curl.write_text('''#!/bin/bash
set -eu
while [[ $1 != --output ]]; do shift; done
printf '%s\\n' "$3" >> requests
cp -- "${3##*/}" "$2"
''')
        curl.chmod(0o700)
        self.doc = json.loads(EXAMPLE.read_text())
        now = int(time.time())
        self.doc.update(issued=now-60, expires=now+3600)
        self.client = self.doc['clients']['1.2.3']
        tools = self.doc['workstation']
        self.tools = self.stage / f"ahri-tre-use-{tools['revision']}.tar"
        with tarfile.open(self.tools, 'w') as tar:
            for name in ['LICENSE', 'VERSION', 'scripts']:
                tar.add(ROOT / name, arcname=f'{self.tools.stem}/{name}',
                        filter=lambda entry: None if '__pycache__' in entry.name else entry)
        tools['asset'] = description(self.tools)
        self.native(LINUX)
        self.native(MAC)

    def native(self, target, *, extra=None, worker=False, escape=False, symlink=False, fail=False, version='1.2.3'):
        path = self.stage / f'ahri-tre-1.2.3-{target}.tar'
        manifest = dict(schema_version='ahri-tre.package.v1', package_name='ahri-tre',
                        workspace_version=version, source_revision=self.client['revision'],
                        target=target, build_profile='release',
                        staged_binaries=[{'path': 'bin/ahri-tre'}, {'path': 'bin/ahri-tred'}])
        installer = '''#!/bin/bash
set -eu
[[ $# == 3 && $1 == --role && $2 == client && $3 == "$HOME/.local/share/ahri-tre-use/installer/native" ]]
touch "$HOME/called"
mkdir -p "$3/current"
cp -R bin share "$3/current/"
'''
        files = {'bin/ahri-tre': 'fake', 'bin/ahri-tred': 'fake',
                 'share/ahri-tre/manifest.json': json.dumps(manifest),
                 'share/ahri-tre/licenses/LICENSE': 'synthetic notice',
                 'share/ahri-tre/sbom.spdx.json': '{}',
                 'install.sh': 'exit 19' if fail else installer}
        if extra:
            files.update(extra)
        if worker:
            files['bin/ahri-tre-query-worker'] = 'private'
        if escape:
            files['../outside'] = 'unexpected'
        with tarfile.open(path, 'w') as tar:
            for name, content in files.items():
                item = tarfile.TarInfo(path.stem + '/' + name)
                if isinstance(content, str):
                    content = content.encode()
                item.size = len(content)
                item.mode = 0o755
                tar.addfile(item, io.BytesIO(content))
            if symlink:
                link = tarfile.TarInfo(path.stem + '/link')
                link.type = tarfile.SYMTYPE
                link.linkname = '/tmp'
                tar.addfile(link)
        self.client['targets'][target] = description(path)

    def sign(self):
        self.cat.write_text(json.dumps(self.doc))
        subprocess.run(['openssl', 'dgst', '-sha256', '-sign', self.key, '-out',
                        str(self.cat) + '.sig', self.cat], check=True)

    def cli(self, *args, error=None, sign=True):
        if sign:
            self.sign()
        result = subprocess.run([sys.executable, '-I', self.script, *args], cwd=self.stage,
                                env=self.env, text=True, capture_output=True)
        self.assertEqual(result.returncode, int(error is not None), result.stdout + result.stderr)
        if error:
            self.assertIn(error, result.stderr)
        return result.stdout


class Install(ReleaseFixture):
    def test_unconfigured_installer(self):
        self.script.write_text(INSTALLER)
        self.cli('--check')
        self.cli('--apply', error='No production release key')
        self.assertFalse((self.stage / 'requests').exists())

    def test_preview(self):
        self.assertIn('Preview only', self.cli())
        self.assertEqual(list(self.home.iterdir()), [])
        self.assertEqual(len((self.stage / 'requests').read_text().splitlines()), 2)

    def test_tools_repeat_and_failed_update(self):
        self.cli('--apply')
        self.cli('--apply')
        self.assertEqual(subprocess.check_output([self.command, '--version'], env=self.env, text=True),
                         'tre-use ' + (ROOT / 'VERSION').read_text())
        self.assertIn('DEPLOYMENT', subprocess.check_output([self.command, 'list'], env=self.env, text=True))
        previous = self.command.read_bytes()
        self.tools.write_bytes(b'X' * self.tools.stat().st_size)
        self.cli('--apply', error='SHA-256 mismatch')
        self.assertEqual(previous, self.command.read_bytes())

    def test_linked_installer_state(self):
        self.cli('--apply')
        base = self.home / '.local/share/ahri-tre-use/installer'
        for name in ['lock', 'catalogue.json']:
            path = base / name
            original = path.rename(self.stage / name)
            path.symlink_to(original)
            self.cli('--apply', error='unlinked' if name != 'lock' else 'Installation stopped')
            path.unlink()
            original.rename(path)

    def test_unmanaged_launcher(self):
        self.command.parent.mkdir(parents=True)
        self.command.write_text('keep me')
        self.cli('--apply', error='unmanaged')
        self.assertEqual(self.command.read_text(), 'keep me')

    def test_candidates_pass_producer_checks(self):
        assets = []
        for path in self.stage.glob('ahri-tre-1.2.3-*.tar'):
            sidecar = path.with_suffix('.tar.sha256')
            sidecar.write_text(description(path)['sha256'] + '  ' + path.name + '\n')
            for item in (path, sidecar):
                asset = description(item)
                assets.append(dict(name=item.name, size=asset['size'], digest='sha256:' + asset['sha256']))
        release = dict(tag_name='v1.2.3', draft=False, prerelease=False, assets=assets)
        (self.stage / 'source.json').write_text(json.dumps(release))
        subprocess.run([sys.executable, ROOT / 'tools/review-client-release.py', self.stage,
                        '1.2.3', self.client['revision']], stdout=subprocess.DEVNULL, check=True)

    def test_exact_client(self):
        self.cli('--apply', '--client', '1.2.3')
        self.assertTrue((self.home / 'called').exists())
        self.assertFalse(self.command.exists())
        self.assertIn('/client-v1.2.3/ahri-tre-1.2.3-' + HOST_TARGET + '.tar', (self.stage / 'requests').read_text())

    def test_other_platform(self):
        if HOST_TARGET == MAC:
            target, host, tools = LINUX, "'Linux', 'x86_64'", ('bwrap', 'sha256sum')
        else:
            target, host, tools = MAC, "'Darwin', 'arm64'", ('shasum',)
        # Only discovery is expected for the simulated platform. Fail if invoked.
        for tool in tools:
            if not shutil.which(tool, path=self.env['PATH']):
                (self.stage / tool).symlink_to('/usr/bin/false')
        self.script.write_text(self.script.read_text().replace('platform.system(), platform.machine()', host))
        self.cli('--apply', '--client', '1.2.3')
        self.assertIn(target + '.tar', (self.stage / 'requests').read_text())

    def test_refuse_archive(self):
        for case, error in [({'worker': True}, 'only the Client'), ({'escape': True}, 'archive path'),
                            ({'symlink': True}, 'Unsafe archive'), ({'version': '1.2.4'}, 'manifest')]:
            with self.subTest(case=case):
                self.doc['sequence'] += 1
                self.native(HOST_TARGET, **case)
                self.cli('--apply', '--client', '1.2.3', error=error)
                self.assertFalse((self.home / 'called').exists())

    def test_failed_native_handoff(self):
        self.native(HOST_TARGET, fail=True)
        self.cli('--apply', '--client', '1.2.3', error='exit status 19')

    def test_tampering(self):
        self.sign()
        self.cat.write_bytes(self.cat.read_bytes() + b' ')
        self.cli('--apply', error='signature', sign=False)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_catalogue_fields(self):
        self.doc['url'] = 'https://example.invalid'
        self.cli(error='Unexpected catalogue fields')
        del self.doc['url']
        del self.client['targets'][MAC]
        self.cli(error='Unexpected catalogue fields')

    def test_exact_or_nothing(self):
        self.cli('--client', 'latest', error='unavailable')
        self.doc.update(sequence=2, clients={})
        self.cli('--client', '1.2.3', '--apply', error='withdrawn')
        self.doc.update(sequence=1, clients={'1.2.3': self.client})
        self.cli('--client', '1.2.3', '--apply', error='Old or conflicting')
        self.assertFalse((self.home / 'called').exists())

    def test_expiry(self):
        self.doc['expires'] = self.doc['issued'] + 1
        self.cli(error='expired')

    def test_rollback_and_conflict(self):
        self.doc['sequence'] = 2
        self.cli('--apply')
        self.doc['sequence'] = 1
        self.cli('--apply', error='Old or conflicting')
        self.doc.update(sequence=2, clients={})
        self.cli('--apply', error='Old or conflicting')


if __name__ == '__main__':
    unittest.main()
