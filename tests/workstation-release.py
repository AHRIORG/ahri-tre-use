"""Check release validation offline with an isolated checkout fixture."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class WorkstationRelease(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ['tools/workstation-release.py', 'scripts/tre-use']:
            (self.root / name).parent.mkdir()
            shutil.copy(ROOT / name, self.root / name)
        (self.root / 'VERSION').write_text('1.2.3\n')
        (self.root / 'CHANGELOG.md').write_text(
            '# Notes\n## Unreleased\n\n## 1.2.3\nnew feature\n## 1.2.2\nold fix\n')

    def check_release(self, tag):
        return subprocess.run(['python3', self.root / 'tools/workstation-release.py', tag],
                              capture_output=True, text=True)

    def test_current_notes_only(self):
        result = self.check_release('v1.2.3')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('new feature', result.stdout)
        self.assertNotIn('old fix', result.stdout)

    def test_bad_tag_or_version(self):
        for tag in ['1.2.3', 'v1.2.4', 'v1.2.3-rc.1']:
            self.assertNotEqual(self.check_release(tag).returncode, 0)
        for version in ['01.2.3', '1.2', '1.2.3\nextra']:
            (self.root / 'VERSION').write_text(version + '\n')
            self.assertIn('VERSION must', self.check_release('v' + version).stderr)

    def test_missing_notes(self):
        for section in ['## 1.2.3\n', '## 1.2.2\nold fix\n']:
            (self.root / 'CHANGELOG.md').write_text('# Notes\n## Unreleased\n\n' + section)
            self.assertNotEqual(self.check_release('v1.2.3').returncode, 0)


if __name__ == '__main__':
    unittest.main()
