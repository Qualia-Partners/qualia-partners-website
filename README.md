# Qualia Partners website

Live: https://qualiapartners.com.au/

The **Deploy to GitHub Pages** workflow publishes on pushes to `main` and on
manual runs. It builds only this website; there is no book checkout or schedule.

## Local build

Use Python 3.12, as in CI. No third-party Python packages are required.

```sh
python3 scripts/build_site.py --output /tmp/qualia-site
python3 -m http.server 8769 --directory /tmp/qualia-site
```

Use a new output directory for each build. The builder copies only explicit
public files and assets, then validates local links. Source files, Git metadata
and build tools are excluded from the deployment artifact.

## Agentic AI

Old bookmarks for `/agentic.html` lead to Qualia’s ontology article.

## Peopling has moved

Peopling is independently published at https://peopling.vanderwel.au/ from
[Dixie-Flatl1ne/peopling-book](https://github.com/Dixie-Flatl1ne/peopling-book).
It is no longer promoted or hosted on this website. The old `/peopling/` page
redirects readers to the new domain. JavaScript preserves query strings and chapter
anchors; a meta refresh and visible link provide fallbacks without JavaScript.

## Analytics & search indexing

The Google Analytics 4 tag (`G-Q7TR3SSMLC`) lives in `scripts/gtag.html` and the
Plausible snippet lives in `scripts/plausible.html`. The build injects both once
into each Qualia page, excluding redirects. Never put an API key here.

`robots.txt` and `sitemap.xml` are copied directly to the site root by
`scripts/build_site.py`.

`analytics.js` tracks `Contact click` for mail and phone links. The supplied
tracker also enables `File Download` and `Outbound Link: Click`. These measure
clicks, not completed enquiries or downloads. Custom events only run on Qualia
production hostnames. Blocked analytics cannot stop navigation.
