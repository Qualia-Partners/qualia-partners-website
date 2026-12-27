#!/usr/bin/env python3
"""Stage the Qualia website and redirects for pages that have moved."""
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


def redirect(path, title, destination):
    path.write_text(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} has moved</title>
<link rel="canonical" href="{destination}">
<script>location.replace("{destination}" + location.search + location.hash);</script>
<meta http-equiv="refresh" content="0; url={destination}">
</head>
<body><p>{title} has moved to <a href="{destination}">{destination}</a>.</p></body>
</html>
''')


def build(output):
    output = output.resolve()
    # Refuse to mix generated output with sources or a previous build.
    output.mkdir(parents=True, exist_ok=False)
    # Explicit public site files only: never publish Git data, build tools or working notes.
    for name in ('index.html', 'people.html', 'case-studies.html', 'ontology.html',
                 'style.css', 'script.js', 'CNAME', 'robots.txt', 'sitemap.xml'):
        shutil.copy2(ROOT / name, output / name)
    shutil.copytree(ROOT / 'assets', output / 'assets')
    # Inject analytics before writing redirects so only Qualia pages are tracked.
    gtag = (ROOT / 'scripts/gtag.html').read_text().strip() if (ROOT / 'scripts/gtag.html').exists() else ''
    plausible = (ROOT / 'scripts/plausible.html').read_text().strip()
    if '<script' in plausible:
        shutil.copy2(ROOT / 'analytics.js', output / 'analytics.js')
    else:
        print('Plausible is not configured; Plausible analytics disabled')
    for page in output.glob('*.html'):
        content = page.read_text()
        if '<script' in gtag:
            if content.count('<head>') != 1:
                raise ValueError(f'Expected one head open tag in {page}')
            content = content.replace('<head>', '<head>\n' + gtag, 1)
        if '<script' in plausible:
            if content.count('</head>') != 1:
                raise ValueError(f'Expected one head in {page}')
            content = content.replace('</head>', plausible + '\n<script defer src="/analytics.js"></script>\n</head>', 1)
        page.write_text(content)
    (output / 'peopling').mkdir()
    redirect(output / 'peopling/index.html', 'Peopling', 'https://peopling.vanderwel.au/')
    redirect(output / 'agentic.html', 'Agentic AI', 'https://qualiapartners.com.au/ontology.html')
    validate(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='New, empty output directory')
    args = parser.parse_args()
    build(args.output.resolve())
