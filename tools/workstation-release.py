"""Check the workstation release and print release notes. No network or publication."""

from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def release_notes(root, tag):
    raw = (root / 'VERSION').read_text()
    number = r'(?:0|[1-9][0-9]*)'
    if not re.fullmatch(fr'{number}\.{number}\.{number}\n', raw):
        raise SystemExit('VERSION must contain one MAJOR.MINOR.PATCH line.')
    version = raw.strip()
    if tag != 'v' + version:
        raise SystemExit(f'Expected tag v{version}.')
    output = subprocess.check_output([root / 'scripts/tre-use', '--version'], text=True)
    if output != 'tre-use ' + raw:
        raise SystemExit('CLI version differs from VERSION.')
    sections = (root / 'CHANGELOG.md').read_text().split('\n## ')
    if len(sections) < 3 or not sections[1].startswith('Unreleased\n'):
        raise SystemExit('Expected Unreleased followed by a version in CHANGELOG.md.')
    heading, _, notes = sections[2].partition('\n')
    if heading != version or not notes.strip():
        raise SystemExit(f'Add release notes under ## {version} after Unreleased.')
    return notes.strip()


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 tools/workstation-release.py vMAJOR.MINOR.PATCH')
    print(release_notes(ROOT, sys.argv[1]))
    print('\n[AHRI-TRE Workstation](https://github.com/AHRIORG/ahri-tre-use) by Africa Health Research Institute · '
          '[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).')
