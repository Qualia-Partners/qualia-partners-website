#!/usr/bin/env python3
"""Stage the Qualia website and the old book URL redirect."""
import argparse
from pathlib import Path
import shutil
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links = set(), []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        for key in ('href', 'src'):
            if key in attrs:
                self.links.append(attrs[key])


def validate(output):
    output = output.resolve()
    pages = {p: Page(p.read_text()) for p in output.rglob('*.html')}
    for path, page in pages.items():
        for link in page.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = (output / unquote(url.path).lstrip('/') if url.path.startswith('/')
                      else path.parent / unquote(url.path)) if url.path else path
            if target.is_dir():
                target /= 'index.html'
            target = target.resolve()
            if not target.is_relative_to(output) or not target.is_file():
                raise ValueError(f'Broken local link in {path.name}: {link}')
            if url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                raise ValueError(f'Broken section link in {path.name}: {link}')
    print(f'Validated {len(pages)} pages and all local links')


def build(output):
    output = output.resolve()
    # Refuse to mix generated output with sources or a previous build.
    output.mkdir(parents=True, exist_ok=False)
    # Explicit public site files only: never publish Git data, build tools or working notes.
    for name in ('index.html', 'people.html', 'case-studies.html', 'agentic.html', 'style.css', 'script.js', 'CNAME'):
        shutil.copy2(ROOT / name, output / name)
    shutil.copytree(ROOT / 'assets', output / 'assets')
    (output / 'peopling').mkdir()
    (output / 'peopling/index.html').write_text('''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Peopling has moved</title>
<link rel="canonical" href="https://peopling.vanderwel.au/">
<script>location.replace("https://peopling.vanderwel.au/" + location.search + location.hash);</script>
<meta http-equiv="refresh" content="0; url=https://peopling.vanderwel.au/">
</head>
<body><p>Peopling has moved to <a href="https://peopling.vanderwel.au/">peopling.vanderwel.au</a>.</p></body>
</html>
''')
    # Analytics belongs only to the Qualia pages, not the book redirect.
    analytics = (ROOT / 'scripts/plausible.html').read_text().strip()
    if '<script' in analytics:
        shutil.copy2(ROOT / 'analytics.js', output / 'analytics.js')
        for page in output.glob('*.html'):
            content = page.read_text()
            if content.count('</head>') != 1:
                raise ValueError(f'Expected one head in {page}')
            content = content.replace('</head>', analytics + '\n<script defer src="/analytics.js"></script>\n</head>', 1)
            page.write_text(content)
    else:
        print('Plausible is not configured; analytics disabled')
    validate(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='New, empty output directory')
    args = parser.parse_args()
    build(args.output.resolve())
