"""Verify all internal links and references without making network requests."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree
import json

root = Path(__file__).resolve().parents[1]
base = 'https://hafidnes.github.io/dartpop-site/'
ids = {}
links = []
languages = set()


class Inspect(HTMLParser):
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if 'id' in d:
            assert d['id'] not in ids[file], (file,d['id'])
            ids[file].add(d['id'])
        if tag == 'html':
            languages.add(d['lang'])
        for key in ('href','src'):
            if d.get(key):
                url = d[key]
                if url.startswith(base):
                    target = root
                    url = url[len(base):]
                else:
                    target = file.parent
                parsed = urlsplit(url)
                if parsed.scheme or parsed.netloc:
                    assert key == 'href' and tag == 'a' and (url.startswith('mailto:') or url.startswith('https://apps.apple.com/')), url
                    continue
                dest = (target / unquote(parsed.path)).resolve()
                if dest.is_dir():
                    dest /= 'index.html'
                links.append((file, dest, parsed.fragment))


for file in root.rglob('*.html'):
    ids[file] = set()
    html = file.read_text(encoding='utf-8')
    Inspect().feed(html)
    if file.name == 'index.html':
        assert 'PostHog' in html and 'Sentry' in html
        assert ('RevenueCat' in html) == (file.parent.name == 'privacy')
        assert html.count('rel="alternate"') == 17
        if file.parent.name == 'privacy':
            assert all(k in html for k in ('iCloud','StoreKit','30','GitHub Pages','CSV'))
for source, dest, fragment in links:
    assert dest.is_file(), (source,dest)
    if fragment:
        assert fragment in ids[dest], (source,dest,fragment)
for path, anchors in json.loads((root/'_tools/legacy.json').read_text()).items():
    assert set(anchors) <= ids[root/path/'index.html'],path
urls = ElementTree.parse(root/'sitemap.xml').findall('.//{*}loc')
assert len(urls) == len(ids) == 49 and len(languages-{'fr'}) == 16
for loc in urls:
    assert loc.text.startswith(base)
    dest = root/loc.text[len(base):]
    assert (dest/'index.html' if dest.is_dir() else dest) in ids
assert len(list((root/'assets/v2').rglob('*.jpg'))) == 192
print(f'OK · {len(ids)} HTML · {len(links)} references · 192 JPEG')
