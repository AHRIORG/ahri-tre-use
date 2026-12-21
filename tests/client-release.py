"""Synthetic offline checks for the maintainer release preflight."""

import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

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
        files = {'bin/ahri-tre', 'bin/ahri-tred', 'install.sh', 'share/ahri-tre/licenses/LICENSE',
                 'share/ahri-tre/sbom.spdx.json', 'share/ahri-tre/manifest.json'}
        if extra:
            files.add(extra)
        files.discard(omit)
        manifest = dict(schema_version='ahri-tre.package.v1', package_name='ahri-tre',
                        workspace_version='1.2.3', target=target, source_revision=COMMIT,
                        build_profile='release', staged_binaries=[{'path': name} for name in files
                                                                  if name.startswith('bin/')])
        manifest.update(override or {})
        with tarfile.open(path, 'w') as tar:
            for name in sorted(files):
                data = json.dumps(manifest).encode() if name.endswith('manifest.json') else b'fixture'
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
            self.assertEqual(result.stdout.count('structural checks passed'), 2)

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
        self.review('GitHub digest mismatch')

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


if __name__ == '__main__':
    unittest.main()
