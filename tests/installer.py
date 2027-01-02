"""Run the CLI with synthetic releases, no network, no live Client or persistent key."""

import hashlib
import io
import json
import os
import platform
import runpy
import shutil
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest
from contextlib import redirect_stdout

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / 'docs/contracts/releases-v1/catalogue.example.json'
LINUX = 'x86_64-unknown-linux-gnu'
MAC = 'aarch64-apple-darwin'
HOST_TARGET = MAC if platform.system() == 'Darwin' else LINUX
INSTALLER = (ROOT / 'install.py').read_text()
PINNED_KEY = runpy.run_path(str(ROOT / 'install.py'))['RELEASE_KEY']


def installer_with_key(key):
    # Only rewrite the disposable fixture; the product has no key override.
    declaration = 'RELEASE_KEY = b"""' + PINNED_KEY.decode('ascii') + '"""'
    if INSTALLER.count(declaration) != 1:
        raise AssertionError('Expected exactly one embedded release key')
    return INSTALLER.replace(declaration, f'RELEASE_KEY = {key!r}')


def description(path):
    return {'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'size': path.stat().st_size}


SHARE = 'share/ahri-tre/'


def candidate_files(target, revision, *, version='1.2.3', override=None):
    """Minimal synthetic Client contract, shared with the offline reviewer tests."""
    suffix = 'dylib' if target == MAC else 'so'
    libraries = [f'lib/lib{name}.{suffix}' for name in ('duckdb', 'ahri_tre_ffi_c')]
    reports = ['bin-ahri-tre', 'bin-ahri-tred', 'lib-ffi', 'lib-duckdb']
    files = {'install.sh': b'fixture', 'bin/ahri-tre': b'fake', 'bin/ahri-tred': b'fake',
             'include/ahri_tre_ffi_c.h': b'header', SHARE + 'client-credential-directory.sh': b'helper',
             **{name: b'library' for name in libraries}}
    for name in ('LICENSE', 'DUCKDB-LICENSE.txt', 'PostgreSQL-LICENSE.txt'):
        files[SHARE + 'licenses/' + name] = b'notice'
    if target == MAC:
        entries = []
        for i, name in enumerate(('libssl.3.dylib', 'libcrypto.3.dylib'), 1):
            lib = 'lib/' + name
            notice = SHARE + 'licenses/' + name + '-LICENSE.txt'
            files[lib], files[notice] = b'Apple library', b'Apple notice'
            entries.append(dict(path=lib, sha256=hashlib.sha256(files[lib]).hexdigest(), source_sha256='c' * 64,
                                license='Apache-2.0', license_path=notice,
                                license_sha256=hashlib.sha256(files[notice]).hexdigest()))
            libraries.append(lib)
            reports.append('lib-runtime-' + str(i))
        files[SHARE + 'macos-runtime-dependencies.json'] = json.dumps(entries).encode()
    else:
        files[SHARE + 'licenses/OpenSSL-LICENSE.txt'] = b'Linux notice'
    reports = [SHARE + 'dependency-audit/' + name + '.txt' for name in reports]
    files.update({name: b'dependency summary' for name in reports})
    role = dict(binaries=['ahri-tre', 'ahri-tred'], libraries=[Path(name).name for name in libraries])
    installer = dict(schema_version='ahri-tre.installer.v1', default_role='client', roles=dict(client=role))
    files[SHARE + 'installer.json'] = json.dumps(installer).encode()
    manifest = dict(schema_version='ahri-tre.package.v1', package_name='ahri-tre', workspace_version=version,
                    target=target, source_revision=revision, build_profile='release', installer=installer,
                    archive_path=f'ahri-tre-{version}-{target}.tar', dependency_reports=reports,
                    compatibility=dict(rehearsal=False, client_bootstrap=1, c_abi=dict(current='2')),
                    staged_binaries=[{'path': 'bin/' + name} for name in role['binaries']],
                    staged_libraries=[{'path': name} for name in libraries])
    manifest.update(override or {})
    files[SHARE + 'manifest.json'] = json.dumps(manifest).encode()
    namespace = f'https://github.com/AHRIORG/ahri-tre-rs/spdx/{version}/{target}/workstation/{revision}/candidate'
    files[SHARE + 'sbom.spdx.json'] = json.dumps(dict(spdxVersion='SPDX-2.3', documentNamespace=namespace,
                                                      packages=[dict(name='libduckdb')])).encode()
    return files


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
        self.script.write_text(installer_with_key(self.public))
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

    def native(self, target, *, extra=None, worker=False, escape=False, symlink=False, fail=False,
               version='1.2.3', override=None, omit=None):
        path = self.stage / f'ahri-tre-1.2.3-{target}.tar'
        files = candidate_files(target, self.client['revision'], version=version, override=override)
        files['install.sh'] = 'exit 19' if fail else '''#!/bin/bash
set -eu
[[ $# == 3 && $1 == --role && $2 == client && $3 == "$HOME/.local/share/ahri-tre-use/installer/native" ]]
touch "$HOME/called"
root=versions/0123456789abcdef0123456789abcdef
mkdir -p "$3/$root"
cp -R install.sh bin lib include share "$3/$root/"
ln -s "$root" "$3/current"
'''
        files.pop(omit, None)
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
    def test_pinned_public_key(self):
        der = subprocess.check_output(['openssl', 'pkey', '-pubin', '-outform', 'DER'], input=PINNED_KEY)
        self.assertEqual(hashlib.sha256(der).hexdigest(),
                         'edcb5bc949308d59f7ab5d133fc3d659c41ca04f1d7588a28d96b511b5d823be')
        self.assertEqual(subprocess.check_output(['openssl', 'pkey', '-pubin', '-inform', 'DER'], input=der),
                         PINNED_KEY)

    def test_pinned_installer_rejects_fixture_signer(self):
        self.script.write_text(INSTALLER)
        self.cli('--check', sign=False)
        self.assertFalse((self.stage / 'requests').exists())
        self.cli(error='signature verification failed')
        self.cli('--apply', '--client', '1.2.3', error='signature verification failed')
        self.assertEqual(list(self.home.iterdir()), [])
        names = [url.rsplit('/', 1)[-1] for url in (self.stage / 'requests').read_text().splitlines()]
        self.assertEqual(names, ['catalogue-v1.json', 'catalogue-v1.json.sig'] * 2)

    def test_unconfigured_installer(self):
        self.script.write_text(installer_with_key(None))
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

    def test_approve_host_then_add_other_target_without_moving_asset(self):
        self.client['tag_layout'] = 'per-target'
        other = MAC if HOST_TARGET == LINUX else LINUX
        additional = self.client['targets'].pop(other)
        self.cli('--apply', '--client', '1.2.3')
        name = f'ahri-tre-1.2.3-{HOST_TARGET}.tar'
        self.assertIn(f'/client-v1.2.3-{HOST_TARGET}/{name}', (self.stage / 'requests').read_text())
        select = runpy.run_path(str(ROOT / 'install.py'))['select']
        first = select(self.doc, HOST_TARGET, '1.2.3')
        self.client['targets'][other] = additional
        self.doc['sequence'] += 1
        self.assertIn(name, self.cli('--client', '1.2.3'))
        self.assertEqual(select(self.doc, HOST_TARGET, '1.2.3'), first)
        self.assertEqual(select(self.doc, other, '1.2.3')[0], f'client-v1.2.3-{other}')

    def test_independent_client_versions_do_not_replace_or_substitute(self):
        select = runpy.run_path(str(ROOT / 'install.py'))['select']
        assets = self.client['targets']
        self.doc['clients'] = {'0.19.0': dict(revision='b' * 40, tag_layout='per-target',
                                             targets={LINUX: assets[LINUX]})}
        linux = select(self.doc, LINUX, '0.19.0')
        tools = select(self.doc, LINUX, None)
        self.doc['sequence'] += 1
        self.doc['clients']['0.19.1'] = dict(revision='c' * 40, tag_layout='per-target', targets={MAC: assets[MAC]})
        self.assertEqual(select(self.doc, LINUX, None), tools)
        self.assertEqual(select(self.doc, LINUX, '0.19.0'), linux)
        for target, version, revision, other in [(LINUX, '0.19.0', 'b' * 40, '0.19.1'),
                                                  (MAC, '0.19.1', 'c' * 40, '0.19.0')]:
            self.assertEqual(select(self.doc, target, version),
                             (f'client-v{version}-{target}', f'ahri-tre-{version}-{target}', assets[target], revision))
            with self.assertRaisesRegex(ValueError, 'No substitution'):
                select(self.doc, target, other)
            if target == HOST_TARGET:
                self.assertIn(f'ahri-tre-{version}-{target}.tar', self.cli('--client', version))
                self.cli('--client', other, error='No substitution')

    def test_target_withdrawal_prevents_download_and_rollback(self):
        removed = self.client['targets'].pop(HOST_TARGET)
        self.doc['sequence'] = 2
        self.cli('--client', '1.2.3', error='withdrawn')
        self.cli('--client', '1.2.3', '--apply', error='withdrawn')
        self.client['targets'][HOST_TARGET] = removed
        self.doc['sequence'] = 1
        self.cli('--client', '1.2.3', '--apply', error='Old or conflicting')
        self.assertNotIn('/client-v', (self.stage / 'requests').read_text())
        self.assertFalse((self.home / 'called').exists())

    def test_single_target_cannot_substitute_other_platform_bytes(self):
        other = MAC if HOST_TARGET == LINUX else LINUX
        host_asset = self.client['targets'][HOST_TARGET]
        self.client['targets'] = {HOST_TARGET: dict(host_asset, sha256=self.client['targets'][other]['sha256'])}
        self.cli('--apply', '--client', '1.2.3', error='SHA-256 mismatch')
        self.assertFalse((self.home / 'called').exists())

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
        self.client['targets'].pop(HOST_TARGET)
        self.cli('--apply', '--client', '1.2.3')
        self.assertIn(f'/client-v1.2.3/ahri-tre-1.2.3-{target}.tar', (self.stage / 'requests').read_text())

    def test_refuse_archive(self):
        for case, error in [({'worker': True}, 'only the Client'), ({'escape': True}, 'archive path'),
                            ({'symlink': True}, 'Unsafe archive'), ({'version': '1.2.4'}, 'manifest')]:
            with self.subTest(case=case):
                self.doc['sequence'] += 1
                self.native(HOST_TARGET, **case)
                self.cli('--apply', '--client', '1.2.3', error=error)
                self.assertFalse((self.home / 'called').exists())

    def test_candidate_required_before_execution(self):
        compatibility = dict(rehearsal=False, client_bootstrap=1, c_abi=dict(current='2'))
        for case in [dict(override=dict(compatibility=dict(compatibility, rehearsal=True))),
                     dict(override=dict(compatibility=dict(compatibility, rehearsal=0))),
                     dict(override=dict(compatibility=dict(compatibility, c_abi=dict(current='1')))),
                     dict(override=dict(compatibility=dict(compatibility, client_bootstrap=True))),
                     dict(override=dict(installer=dict(default_role='all', roles={}))),
                     dict(omit=SHARE + 'licenses/DUCKDB-LICENSE.txt'),
                     dict(omit=SHARE + 'licenses/PostgreSQL-LICENSE.txt'),
                     dict(extra={SHARE + 'sbom.spdx.json': b'{}'}),
                     dict(extra={SHARE + 'client.toml': b'unexpected'}),
                     dict(extra={SHARE + 'installer.json': b'{"roles":{},"roles":{}}'})]:
            with self.subTest(case=case):
                self.doc['sequence'] += 1
                self.native(HOST_TARGET, **case)
                self.cli('--apply', '--client', '1.2.3', error='Installation stopped')
                self.assertFalse((self.home / 'called').exists())

    def test_activated_bytes_must_match(self):
        self.native(HOST_TARGET, extra={'install.sh': '''set -eu
root=versions/0123456789abcdef0123456789abcdef
mkdir -p "$3/$root"
cp -R install.sh bin lib include share "$3/$root/"
ln -s "$root" "$3/current"
echo changed > "$3/current/bin/ahri-tre"
'''})
        self.cli('--apply', '--client', '1.2.3', error='Activated Client differs')

    def test_workspace_without_matching_skill_is_not_an_installable_layout(self):
        with tarfile.open(self.tools, 'w') as tar:
            for name in ['LICENSE', 'VERSION', 'scripts']:
                tar.add(ROOT / name, arcname=f'{self.tools.stem}/{name}',
                        filter=lambda entry: None if '__pycache__' in entry.name or
                        entry.name.endswith('/SKILL.md') else entry)
        self.doc['workstation']['asset'] = description(self.tools)
        self.cli('--apply', error='Unexpected workstation archive')
        self.assertFalse(self.command.exists())

    def test_scripts_only_no_native_asset(self):
        self.doc['clients'] = {}
        self.cli('--apply')
        self.assertTrue(self.command.is_file())
        project = self.home / 'project'
        project.mkdir()
        subprocess.run([self.command, 'install-skill'], cwd=project, env=self.env, check=True)
        helper = next(self.home.glob('.local/share/ahri-tre-use/installer/tools-*/scripts/lib/workspace.py'))
        self.assertEqual(helper.read_bytes(), (ROOT / 'scripts/lib/workspace.py').read_bytes())
        skill = 'skills/ahri-tre/SKILL.md'
        self.assertEqual((project / '.agents' / skill).read_bytes(), (ROOT / 'scripts' / skill).read_bytes())
        self.cli('--client', '1.2.3', '--apply', error='withdrawn')
        self.assertNotIn('/client-v', (self.stage / 'requests').read_text())
        self.assertFalse((self.home / 'called').exists())

    def test_producer_positional_rehearsal_interface(self):
        import time
        from unittest.mock import patch
        self.native(HOST_TARGET, override={'compatibility': dict(rehearsal=True)})
        api = runpy.run_path(str(ROOT / 'install.py'))
        selected = api['select'](self.doc, HOST_TARGET, '1.2.3')
        base = self.home / api['ROOT']
        stage = base / 'exercise'
        stage.mkdir(parents=True)
        archive = self.stage / (selected[1] + '.tar')
        bad = (*selected[:2], dict(selected[2], sha256='0' * 64), selected[3])
        with patch.dict(os.environ, self.env, clear=True), patch.dict(api['apply'].__globals__, {
                'fetch': lambda url, dest, limit: shutil.copyfile(archive, dest)}):
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                api['apply'](stage, base, self.home, bad, HOST_TARGET, '1.2.3', time.time() + 300)
            self.assertFalse((self.home / 'called').exists())
            with redirect_stdout(io.StringIO()):
                api['apply'](stage, base, self.home, selected, HOST_TARGET, '1.2.3', time.time() + 300)
            self.assertTrue((self.home / 'called').exists())
            with self.assertRaisesRegex(ValueError, 'manifest'):
                api['check_client'](stage / selected[1], '1.2.3', '0' * 40, HOST_TARGET)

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
        for bad in ('latest', True, None, '../other'):
            self.client['tag_layout'] = bad
            self.cli(error='layout')
        del self.client['tag_layout']
        valid = self.client['targets']
        for bad in ({}, None, [LINUX], {'other': valid[MAC]}, {**valid, 'other': valid[MAC]}):
            self.client['targets'] = bad
            self.cli(error='target')
        self.client['targets'] = {MAC: dict(valid[MAC], revision='c' * 40)}
        self.cli(error='Unexpected catalogue fields')

    def test_exact_or_nothing(self):
        self.cli('--client', 'latest', error='unavailable')
        self.doc.update(sequence=2, clients={})
        self.cli('--client', '1.2.3', '--apply', error='withdrawn')
        self.doc.update(sequence=1, clients={'1.2.3': self.client})
        self.cli('--client', '1.2.3', '--apply', error='Old or conflicting')
        self.assertFalse((self.home / 'called').exists())

    def test_catalogue_lifetime_limit(self):
        self.doc['expires'] = self.doc['issued'] + 7_862_401
        self.cli('--apply', error='valid too long')
        self.assertEqual(list(self.home.iterdir()), [])

        self.doc['expires'] -= 1
        self.assertIn('Preview only', self.cli())
        self.cli('--apply')
        self.cli('--apply', '--client', '1.2.3')
        self.assertTrue(self.command.is_file())
        self.assertTrue((self.home / 'called').exists())

    def test_future_and_invalid_catalogue_times(self):
        now = int(time.time())
        self.doc.update(issued=now + 3600, expires=now + 7200)
        self.cli(error='not yet valid')
        self.doc.update(issued=now - 60, expires=now - 60)
        self.cli(error='expired')
        self.doc.update(expires=now + 3600.5)
        self.cli(error='timestamps')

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
