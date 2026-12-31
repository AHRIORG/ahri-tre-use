"""Check the public handbook offline. Never execute commands from Markdown."""

from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BOOK = Path(os.environ.get('HANDBOOK_SOURCE', ROOT / 'docs/book'))
SRC = BOOK / 'src'
# The release workflow also builds older handbooks from a separate checkout.
CURRENT_BOOK = BOOK.resolve() == (ROOT / 'docs/book').resolve()
# Tripwires for known private material, not a substitute for publication review.
PRIVATE = re.compile(
    r'/Users/|/home/|/mnt/[a-z]/|'
    r'-----BEGIN .*PRIVATE KEY|\b(?:\d{1,3}\.){3}\d{1,3}\b|'
    r'\b(?!aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa|cccccccc-cccc-4ccc-8ccc-cccccccccccc)'
    r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}\b', re.I)


def check_public(path):
    text = path.read_text(encoding='utf-8')
    if PRIVATE.search(text):
        raise SystemExit(f'Review possible private content in {path.name}')
    return text


def check_settings_examples(text):
    # Check the published examples as text. In particular, never let a test
    # invoke a network command or feed answers to an interactive prompt.
    sections = re.split(r'^## (.+)$', text, flags=re.M)
    by_heading = dict(zip(sections[1::2], sections[2::2]))
    expected = {
        'Import settings': '"$TRE_USE" import example "$file" --origin https://browser.example.test',
        'Refresh settings': '"$TRE_USE" refresh example "$file"',
    }
    for heading, example in expected.items():
        section = by_heading.get(heading, '')
        if 'conditional development' not in section.lower() or 'v0.19.0' not in section:
            raise SystemExit(f'Missing development boundary: {heading}')
        commands = [block.strip() for block in re.findall(r'```bash\n(.*?)```', section, re.S)]
        if commands != [example]:
            raise SystemExit(f'Check signed command and synthetic origin: {heading}')
    manual = by_heading.get('Administrator settings', '')
    if 'v0.19.0' not in manual or 'v0.19.1' not in text:
        raise SystemExit('Distinguish the administrator baseline from upcoming downloads.')
    records = re.findall(r'```json\n(.*?)```', manual, re.S)
    if not records or any(json.loads(record).get('schema_version') != 1 for record in records):
        raise SystemExit('Expected a manual v1 inventory example.')
    if re.search(r'(?:tre-use|TRE_USE")\s+(?:import|refresh)\b', manual):
        raise SystemExit('Keep manual inventory v1 separate from signed commands.')


def check_sources(home):
    inputs = {BOOK / 'book.toml', BOOK / 'theme/ahri-tre.css', *SRC.glob('*.md')}
    for directory in (BOOK, SRC, BOOK / 'theme'):
        if directory.is_symlink():
            raise SystemExit(f'Linked handbook directory: {directory}')
    for path in [*SRC.iterdir(), *(BOOK / 'theme').iterdir(), BOOK / 'book.toml']:
        if path.is_symlink() or path not in inputs or not path.is_file():
            raise SystemExit(f'Unexpected handbook input: {path}')

    chapters = set(re.findall(r'\]\(([^)]+\.md)\)', (SRC / 'SUMMARY.md').read_text()))
    if chapters != {p.name for p in SRC.glob('*.md')} - {'SUMMARY.md'}:
        raise SystemExit('Check chapter names in SUMMARY.md')
    if CURRENT_BOOK:
        skill = check_public(ROOT / 'scripts/skills/ahri-tre/SKILL.md')
        shared = check_public(SRC / 'shared.md')
        for form in ('connect', 'session status', 'exec', 'disconnect'):
            for text in (skill, shared):
                if f'"$TRE_USE" {form} ' not in text or '--native --' not in text:
                    raise SystemExit(f'Missing shared workspace guidance: {form}')
    entry = home / '.config/ahri-tre-use/deployments/example'
    entry.mkdir(parents=True)
    for path in sorted(inputs):
        text = check_public(path)
        if CURRENT_BOOK and path == SRC / 'inventory.md':
            check_settings_examples(text)
        if '{{#' in text:
            raise SystemExit(f'External includes are not allowed in {path.name}')
        for block in re.findall(r'```bash\n(.*?)```', text, re.S):
            subprocess.run(['bash', '-n'], input=block, text=True, check=True)
        for block in re.findall(r'```json\n(.*?)```', text, re.S):
            (entry / 'deployment.json').write_text(block)
            # The real inventory parser can validate each example without a Client.
            listing = subprocess.check_output([ROOT / 'scripts/tre-use', 'list'], text=True,
                                              env={**os.environ, 'HOME': str(home)})
            if CURRENT_BOOK and path == SRC / 'inventory.md':
                examples = re.findall(r'```text\n(.*?)```', (SRC / 'check.md').read_text(), re.S)
                if not any(listing.split() == example.split() for example in examples):
                    raise SystemExit('Check the list output against the manual inventory example.')
    return chapters


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(check_public(path))

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == 'id':
                self.ids.add(value)
            elif key in ('src', 'href') and tag != 'base':
                self.links.append(value)


def check_output(site, chapters):
    pages = {path: Page(path) for path in site.glob('*.html')}
    for name in chapters:
        if (site / name).with_suffix('.html') not in pages:
            raise SystemExit(f'Missing chapter: {name}')
    # Browser links are external to the book. Renaming a heading and all its
    # internal links must not silently break Profile or approval guidance.
    # Production can be built from a tag that predates these destinations.
    if CURRENT_BOOK:
        destinations = (
            'index.html#workstation-setup',
            'access.html#after-approval',
            'access.html#current-permissions',
            'inventory.html#administrator-settings',
            'inventory.html#import-settings',
            'inventory.html#refresh-settings',
            'help.html#configuration-recovery',
        )
        for destination in destinations:
            chapter, anchor = destination.split('#')
            page = pages.get(site / chapter)
            if page is None or anchor not in page.ids:
                raise SystemExit(f'Missing Browser destination: {destination}')
        # Arrival isn't enough: keep the setup choices and the way back to
        # current permissions reachable even if other chapter links change.
        for chapter, targets in {
            'index.html': destinations[1:],
            'access.html': (destinations[0], 'shell.html#choose-permitted-work'),
            'inventory.html': ('check.html', 'qualify.html'),
            'qualify.html': ('shell.html', 'automation.html#list-visible-studies-once'),
            'shell.html': ('cleanup.html',),
            'cleanup.html': ('access.html#current-permissions',),
        }.items():
            for target in targets:
                if target not in pages[site / chapter].links:
                    raise SystemExit(f'Missing researcher route: {chapter} → {target}')
    check_public(next(site.glob('searchindex-*.js')))
    for path, page in pages.items():
        for link in page.links:
            url = urlsplit(link)
            if url.scheme == 'https':
                # Public product guides are on Pages, not in companion source trees.
                if CURRENT_BOOK and url.hostname in ('github.com', 'raw.githubusercontent.com') and re.match(
                        r'/ahriorg/ahri-tre-(web|rs)(?:/|$)', url.path, re.I):
                    raise SystemExit(f'Use public handbook guidance in {path.name}: {link}')
                continue
            target = (site / unquote(url.path)).resolve() if url.path else path
            if (url.scheme or url.netloc or not target.is_relative_to(site) or not target.is_file()
                    or (url.fragment and unquote(url.fragment) not in pages[target].ids)):
                raise SystemExit(f'Broken local link in {path.name}: {link}')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        chapters = check_sources(work / 'home')
        site = work / 'ahri-tre-use'
        version = (BOOK.parents[1] / 'VERSION').read_text().strip()
        channel = os.environ.get('HANDBOOK_CHANNEL', 'Development')
        title = f'AHRI-TRE Workstation Handbook — {channel} v{version}'
        subprocess.run(['mdbook', 'build', BOOK, '--dest-dir', site], check=True,
                       env={**os.environ, 'MDBOOK_BOOK__TITLE': title})
        if title not in (site / 'index.html').read_text():
            raise SystemExit('Missing workstation version in the rendered handbook.')
        check_output(site, chapters)
        if destination := os.environ.get('HANDBOOK_OUTPUT'):
            shutil.copytree(site, destination)
        print(f'Checked {len(chapters)} chapters, examples, rendered links and public content.')
