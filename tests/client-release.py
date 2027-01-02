"""Synthetic offline checks for the maintainer release preflight."""

import hashlib
import io
import json
import runpy
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

from installer import candidate_files, SHARE

CHECK = Path(__file__).resolve().parents[1] / 'tools/review-client-release.py'
LINUX = 'x86_64-unknown-linux-gnu'
MAC = 'aarch64-apple-darwin'
COMMIT = 'b' * 40


class ReleaseReview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.stage = Path(temp.name)
        self.release = dict(tag_name='v1.2.3', draft=False, prerelease=False, assets=[])
        self.package(MAC)

    def package(self, target, *, extra=None, omit=None, override=None):
        path = self.stage / f'ahri-tre-1.2.3-{target}.tar'
        files = candidate_files(target, COMMIT, override=override)
        if extra:
            files[extra] = b'fixture'
        files.pop(omit, None)
        if not override and extra and extra.startswith('bin/'):
            manifest = json.loads(files[SHARE + 'manifest.json'])
            manifest['staged_binaries'].append({'path': extra})
            files[SHARE + 'manifest.json'] = json.dumps(manifest).encode()
        with tarfile.open(path, 'w') as tar:
            for name in sorted(files):
                data = files[name]
                member = tarfile.TarInfo(f'{path.stem}/{name}')
                member.size = len(data)
                tar.addfile(member, io.BytesIO(data))
        sidecar = self.stage / (path.name + '.sha256')
        sidecar.write_text(f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n')
        for asset in (path, sidecar):
            self.release['assets'].append(dict(name=asset.name, size=asset.stat().st_size,
                digest='sha256:' + hashlib.sha256(asset.read_bytes()).hexdigest()))
        return path

    def review(self, reason=None):
        (self.stage / 'source.json').write_text(json.dumps(self.release))
        result = subprocess.run([sys.executable, CHECK, self.stage, '1.2.3', COMMIT],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, int(reason is not None), result.stderr)
        if reason:
            self.assertIn(reason, result.stderr)
        else:
            self.assertIn('Both targets passed offline preflight only', result.stdout)

    def test_pair(self):
        self.package(LINUX)
        self.review()

    def test_missing_platform(self):
        self.review('expected one release asset')

    def test_unpublished(self):
        self.package(LINUX)
        self.release['draft'] = True
        self.review('published stable release')

    def test_tampering(self):
        path = self.package(LINUX)
        path.write_bytes(b'x' * path.stat().st_size)
        self.review('asset digest mismatch')

    def test_sidecar_names_another_file(self):
        path = self.package(LINUX)
        sidecar = path.with_suffix('.tar.sha256')
        sidecar.write_bytes(sidecar.read_bytes().replace(b'linux', b'other'))
        self.release['assets'][-1]['digest'] = 'sha256:' + hashlib.sha256(sidecar.read_bytes()).hexdigest()
        self.review('checksum or filename mismatch')

    def test_wrong_target(self):
        self.package(LINUX, override={'target': MAC})
        self.review('manifest mismatch: target')

    def test_wrong_revision(self):
        self.package(LINUX, override={'source_revision': 'a' * 40})
        self.review('manifest mismatch: source_revision')

    def test_mixed_role(self):
        self.package(LINUX, extra='bin/ahri-tre-runtime')
        self.review('non-Client binaries')

    def test_undeclared_worker(self):
        self.package(LINUX, extra='bin/ahri-tre-query-worker',
                     override={'staged_binaries': [{'path': 'bin/ahri-tre'}, {'path': 'bin/ahri-tred'}]})
        self.review('manifest and archive binaries differ')

    def test_private_config(self):
        self.package(LINUX, extra='share/ahri-tre/client.toml')
        self.review('unexpected support files')

    def test_missing_notice(self):
        self.package(LINUX, omit='share/ahri-tre/licenses/LICENSE')
        self.review('missing files')

    def test_invalid_path(self):
        self.package(LINUX, extra='../file')
        self.review('unsafe or duplicate archive path')


class CandidateReview(unittest.TestCase):
    version = '1.2.3'

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.stage = Path(temp.name)
        self.private = self.stage / 'pair'
        self.flat = self.stage / 'published'
        self.flat.mkdir()
        self.report = self.stage / 'PRIVATE-report.json'
        self.doc = dict(revision=COMMIT, version='1.2.3', promotion_authorized=False,
                        workflow='AHRIORG/ahri-tre-rs/.github/workflows/workstation-client.yml',
                        invocation='PRIVATE-invocation', assets=[])
        self.files = {t: candidate_files(t, COMMIT) for t in (MAC, LINUX)}
        self.write_assets()

    def write_assets(self, change_sidecar=None):
        self.doc['assets'] = []
        release = dict(tag_name='v' + self.version, draft=False, prerelease=False, assets=[])
        for target, files in self.files.items():
            folder = self.private / ('workstation-' + target)
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / f'ahri-tre-{self.version}-{target}.tar'
            with tarfile.open(path, 'w') as tar:
                for name, data in files.items():
                    item = tarfile.TarInfo(path.stem + '/' + name)
                    item.size = len(data)
                    tar.addfile(item, io.BytesIO(data))
            sidecar = path.with_suffix('.tar.sha256')
            line = f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n'
            sidecar.write_bytes((change_sidecar(line) if change_sidecar and target == MAC else line).encode())
            for asset in (path, sidecar):
                raw = asset.read_bytes()
                (self.flat / asset.name).write_bytes(raw)
                digest = hashlib.sha256(raw).hexdigest()
                self.doc['assets'].append(dict(name=asset.name, size=len(raw), sha256=digest))
                release['assets'].append(dict(name=asset.name, size=len(raw), digest='sha256:' + digest))
        (self.flat / 'source.json').write_text(json.dumps(release))

    def arguments(self, raw=None):
        if raw is None:
            raw = json.dumps(self.doc).encode()
        self.report.write_bytes(raw)
        return ['--handoff', self.report, '--report-sha256', hashlib.sha256(raw).hexdigest(),
                '--expected-invocation', 'PRIVATE-invocation']

    def command(self, folder, *args, success=False):
        result = subprocess.run([sys.executable, '-I', CHECK, folder, self.version, COMMIT, *args],
                                cwd=self.stage, capture_output=True, text=True)
        self.assertNotIn('PRIVATE', result.stdout + result.stderr)
        self.assertNotIn(str(self.stage), result.stdout + result.stderr)
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('not authorized', result.stdout)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, '')
            self.assertTrue(result.stderr.startswith('BLOCKED:'), result.stderr)
        return result

    def reject_both(self):
        self.command(self.private, *self.arguments())
        self.command(self.flat)

    def single_target(self, target):
        self.files = {target: candidate_files(target, COMMIT, version=self.version)}
        self.private = self.stage / target
        self.flat = self.stage / ('published-' + target)
        self.flat.mkdir()
        self.write_assets()

    def test_single_target_requires_explicit_selection_in_both_modes(self):
        for target, other in ((LINUX, MAC), (MAC, LINUX)):
            with self.subTest(target=target):
                self.single_target(target)
                for folder, args in ((self.private, self.arguments()), (self.flat, [])):
                    result = self.command(folder, '--target', target, *args, success=True)
                    self.assertIn(target, result.stdout)
                    self.assertNotIn('Both targets', result.stdout)
                    self.command(folder, *args)
                    self.command(folder, '--target', other, *args)
                    self.command(folder, '--target', 'PRIVATE', *args)
                    self.command(folder, '--target', target, '--target', other, *args)

    def test_single_target_handoff_requires_exact_report_and_directory(self):
        args = ['--target', LINUX]
        pair = json.dumps(self.doc).encode()
        self.command(self.private, *args, *self.arguments())
        self.single_target(LINUX)
        self.command(self.private, *args, *self.arguments(pair))
        handoff = self.arguments()
        self.command(self.private, *args, *handoff[:-1], 'other-invocation')
        self.report.write_bytes(self.report.read_bytes() + b' ')
        self.command(self.private, *args, *handoff)
        archive, sidecar = self.doc['assets']
        for assets in ([archive], [archive, archive], [archive, sidecar, archive],
                       [archive, dict(sidecar, name=sidecar['name'].replace(LINUX, MAC))]):
            doc = json.dumps(dict(self.doc, assets=assets)).encode()
            self.command(self.private, *args, *self.arguments(doc))
        (self.private / ('workstation-' + MAC)).mkdir()
        self.command(self.private, *args, *self.arguments())

    def test_single_target_checks_sidecar_bytes_and_candidate(self):
        self.single_target(MAC)
        args = ['--target', MAC]

        def reject():
            self.command(self.private, *args, *self.arguments())
            self.command(self.flat, *args)

        self.write_assets(lambda s: s.replace(MAC, LINUX))
        reject()
        self.files[MAC] = candidate_files(MAC, COMMIT, override={'target': LINUX})
        self.write_assets()
        reject()
        self.files[MAC] = candidate_files(MAC, COMMIT, override={'source_revision': 'c' * 40})
        self.write_assets()
        reject()
        self.files[MAC] = candidate_files(MAC, COMMIT)
        self.write_assets()
        for folder, options in ((self.private, self.arguments()), (self.flat, [])):
            for name in (row['name'] for row in self.doc['assets']):
                path = (folder / ('workstation-' + MAC) if options else folder) / name
                data = path.read_bytes()
                path.write_bytes(b'!' + data[1:])
                self.command(folder, *args, *options)
                path.write_bytes(data)
                if name.endswith('.sha256'):
                    path.unlink()
                    self.command(folder, *args, *options)
                    path.write_bytes(data)

    def test_owner_signed_pair_requires_distinct_authenticated_verification(self):
        self.version = self.doc['version'] = '0.19.1'
        self.single_target(MAC)
        run = 'https://github.com/AHRIORG/ahri-tre-rs/actions/runs/42/attempts/1'
        flags = ['--mac-policy-sha256', 'a' * 64, '--mac-owner-sha256', 'b' * 64]
        target = ['--target', MAC]
        self.doc['invocation'] = run
        build = self.doc.copy()
        images = ['bin/ahri-tre', 'bin/ahri-tred', 'lib/libcrypto.3.dylib', 'lib/libssl.3.dylib',
                  'lib/libduckdb.dylib', 'lib/libahri_tre_ffi_c.dylib']
        self.doc.update(workflow='AHRIORG/ahri-tre-rs/.github/workflows/macos-client-rehearsal.yml',
                        verification='owner-signed', cdhashes=dict.fromkeys(images, 'c' * 40),
                        policy_sha256=flags[1], owner_record_sha256=flags[3])

        def inputs(doc, expected=run):
            return self.arguments(json.dumps(doc).encode())[:-1] + [expected]

        args = inputs(self.doc)
        result = self.command(self.private, *target, *args, *flags, success=True)
        self.assertIn('owner-built, hosted compatibility review', result.stdout)
        for partial in ([], flags[:2], flags[2:], flags + flags[:2]):
            self.command(self.private, *target, *args, *partial)
        self.command(self.private, *target, *args[2:], *flags)
        self.command(self.private, *target, *args[:2], *args[4:], *flags)
        self.command(self.flat, *target, *flags)
        self.command(self.private, *args, *flags)
        self.command(self.private, '--target', LINUX, *args, *flags)
        self.command(self.private, *target, *inputs(build), *flags)
        for change in (dict(workflow=build['workflow']), dict(workflow='other'), dict(verification='rehearsal'),
                       dict(revision='c' * 40), dict(policy_sha256='0' * 64), dict(owner_record_sha256='0' * 64),
                       dict(invocation=run.replace('42', '43')), dict(cdhashes={}), dict(promotion_authorized=True)):
            self.command(self.private, *target, *inputs(dict(self.doc, **change)), *flags)
        for wrong in (run[:-1] + '2', run.replace('ahri-tre-rs', 'other')):
            self.command(self.private, *target, *inputs(dict(self.doc, invocation=wrong), wrong), *flags)
        args = inputs(self.doc)
        for path in (self.private / ('workstation-' + MAC)).iterdir():
            raw = path.read_bytes()
            path.write_bytes(b'!' + raw[1:])
            self.command(self.private, *target, *args, *flags)
            path.write_bytes(raw)
        files = self.files[MAC]
        manifest = json.loads(files[SHARE + 'manifest.json'])
        manifest['compatibility']['rehearsal'] = True
        files[SHARE + 'manifest.json'] = json.dumps(manifest).encode()
        self.write_assets()
        self.command(self.private, *target, *inputs(self.doc), *flags)

    def test_independent_inputs_and_no_staging_import(self):
        (self.stage / 'install.py').write_text('raise AssertionError("PRIVATE")')
        self.command(self.private, *self.arguments(), success=True)
        self.command(self.flat, success=True)
        args = self.arguments()
        for i in (0, 2, 4):
            self.command(self.private, *args[:i], *args[i+2:])
        self.command(self.private, *args[:-1], 'other')
        self.command(self.private, *args, *args[-2:])
        self.command(self.private, *args, '--PRIVATE-unknown')
        self.command(self.flat, *args)
        (self.private / 'source.json').write_bytes((self.flat / 'source.json').read_bytes())
        self.command(self.private, *args)
        self.command(self.private)

    def test_report_bytes_checked_first_and_strict_json(self):
        args = self.arguments()
        raw = self.report.read_bytes()
        self.report.write_bytes(raw + b'\n')
        self.assertIn('digest mismatch', self.command(self.private, *args).stderr)
        self.report.write_bytes(b'not JSON')
        self.assertIn('digest mismatch', self.command(self.private, *args).stderr)
        for bad in (raw + b' ' * 65536, raw + b'{}', b'\xff', b'{"extra":true,' + raw[1:],
                    b'{"promotion_authorized":false,' + raw[1:],
                    raw.replace(b'"size":', b'"size":1,"size":', 1)):
            self.command(self.private, *self.arguments(bad))

    def test_wrong_handoff_identity_or_asset(self):
        rows = self.doc['assets']
        for key, value in [('promotion_authorized', True), ('promotion_authorized', 0), ('version', '1.2.4'),
                           ('revision', 'c' * 40), ('workflow', 'other'), ('invocation', ''), ('invocation', None),
                           ('assets', rows[:-1]), ('assets', rows + rows[:1]), ('assets', rows[:-1] + rows[:1])]:
            with self.subTest(field=key):
                self.command(self.private, *self.arguments(json.dumps(dict(self.doc, **{key: value})).encode()))
        for change in (dict(size=True), dict(size=0), dict(size=rows[0]['size'] + 1), dict(target=MAC),
                       dict(name='../PRIVATE'), dict(sha256='sha256:' + rows[0]['sha256']), dict(sha256='a' * 64)):
            doc = dict(self.doc, assets=[dict(rows[0], **change)] + rows[1:])
            self.command(self.private, *self.arguments(json.dumps(doc).encode()))
        del self.doc['promotion_authorized']
        self.command(self.private, *self.arguments())

    def test_wrong_layout_and_tampered_files(self):
        args = self.arguments()
        folder = self.private / ('workstation-' + LINUX)
        for path in list(folder.iterdir()):
            raw = path.read_bytes()
            path.write_bytes(b'!' + raw[1:])
            self.command(self.private, *args)
            path.write_bytes(raw)
            moved = path.rename(self.stage / path.name)
            self.command(self.private, *args)
            path.symlink_to(moved)
            self.command(self.private, *args)
            path.unlink()
            moved.rename(path)
        extra = folder / 'PRIVATE'
        extra.touch()
        self.command(self.private, *args)
        extra.unlink()
        moved = folder.rename(self.stage / 'moved')
        folder.symlink_to(moved)
        self.command(self.private, *args)

    def test_swapped_targets_and_linked_report(self):
        args = self.arguments()
        saved = self.report.rename(self.stage / 'saved')
        self.report.symlink_to(saved)
        self.command(self.private, *args)
        self.report.unlink()
        saved.rename(self.report)
        first = self.private / ('workstation-' + LINUX)
        second = self.private / ('workstation-' + MAC)
        old = first.rename(self.stage / 'old')
        second.rename(first)
        old.rename(second)
        self.command(self.private, *args)

    def test_duplicate_candidate_metadata_refused(self):
        for name in ('manifest.json', 'installer.json', 'sbom.spdx.json'):
            files = self.files[MAC]
            raw = files[SHARE + name]
            files[SHARE + name] = b'{"PRIVATE":0,"PRIVATE":0,' + raw[1:]
            self.write_assets()
            self.reject_both()
            files[SHARE + name] = raw

    def test_sidecar_exact_bytes_even_with_matching_digests(self):
        for edit in (lambda s: s.replace('  ', ' '), lambda s: s.replace('\n', '\r\n'),
                     lambda s: s.replace(MAC, LINUX), lambda s: '0' * 64 + s[64:]):
            self.write_assets(edit)
            self.reject_both()

    def test_rehearsal_only_in_structural_api(self):
        inspection = runpy.run_path(str(CHECK))['inspect_archive']
        files = self.files[LINUX]
        manifest = json.loads(files[SHARE + 'manifest.json'])
        for flag in (True, 0, 'false', None, 'missing'):
            if flag == 'missing':
                del manifest['compatibility']['rehearsal']
            else:
                manifest['compatibility']['rehearsal'] = flag
            files[SHARE + 'manifest.json'] = json.dumps(manifest).encode()
            self.write_assets()
            if flag is True:
                inspection(self.flat / f'ahri-tre-1.2.3-{LINUX}.tar', '1.2.3', LINUX, COMMIT)
            self.reject_both()

    def test_inconsistent_candidate_evidence(self):
        for target, name, edit in [
            (LINUX, 'manifest.json', lambda m: m['compatibility'].update(client_bootstrap=True)),
            (MAC, 'manifest.json', lambda m: m['compatibility']['c_abi'].update(current=2)),
            (LINUX, 'manifest.json', lambda m: m.update(archive_path='other.tar')),
            (MAC, 'manifest.json', lambda m: m['installer']['roles'].update(all={})),
            (LINUX, 'installer.json', lambda m: m.update(default_role='all')),
            (MAC, 'manifest.json', lambda m: m['staged_libraries'].pop()),
            (LINUX, 'manifest.json', lambda m: m['dependency_reports'].pop()),
            (MAC, 'macos-runtime-dependencies.json', lambda m: m[0].update(license_sha256='0' * 64)),
            (MAC, 'macos-runtime-dependencies.json', lambda m: m[0].update(sha256='0' * 64)),
            (LINUX, 'sbom.spdx.json', lambda m: m.update(packages=[])),
            (MAC, 'sbom.spdx.json', lambda m: m.update(spdxVersion='SPDX-2.2')),
            (LINUX, 'sbom.spdx.json', lambda m: m.update(documentNamespace=m['documentNamespace'].replace('candidate', 'rehearsal'))),
        ]:
            with self.subTest(target=target, field=name):
                files = self.files[target]
                original = files[SHARE + name]
                doc = json.loads(original)
                edit(doc)
                files[SHARE + name] = json.dumps(doc).encode()
                self.write_assets()
                self.reject_both()
                files[SHARE + name] = original

    def test_missing_or_empty_target_materials(self):
        for target, name in [(LINUX, 'include/ahri_tre_ffi_c.h'), (MAC, 'lib/libduckdb.dylib'),
                             (LINUX, SHARE + 'licenses/OpenSSL-LICENSE.txt'),
                             (MAC, SHARE + 'licenses/libcrypto.3.dylib-LICENSE.txt'),
                             (MAC, SHARE + 'macos-runtime-dependencies.json'),
                             (MAC, SHARE + 'licenses/PostgreSQL-LICENSE.txt'),
                             (LINUX, SHARE + 'licenses/DUCKDB-LICENSE.txt'),
                             (LINUX, SHARE + 'client-credential-directory.sh'),
                             (MAC, SHARE + 'dependency-audit/lib-runtime-1.txt')]:
            with self.subTest(target=target, name=name):
                files = self.files[target]
                data = files.pop(name)
                self.write_assets()
                self.reject_both()
                files[name] = b''
                self.write_assets()
                self.reject_both()
                files[name] = data


if __name__ == '__main__':
    unittest.main()
