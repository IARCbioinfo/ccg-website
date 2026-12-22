"""Compare the built site with the captured WordPress site: text, outgoing links, addresses, internal links.
Run after a build: uv run --with beautifulsoup4 python -I migration/verify.py <backup-dir>"""
import sys, re, json, urllib.parse as up
from pathlib import Path
from bs4 import BeautifulSoup as S
B, D = Path(sys.argv[1]), Path(__file__).resolve().parent.parent/'dist'
norm = lambda t: re.sub(r'\W+', '', t).lower()
soup = lambda f: S(Path(f).read_text(), 'html.parser')
new = {f.relative_to(D).as_posix(): soup(f) for f in D.rglob('*.html')}
def words(paths): return ' '.join(norm(new[p].get_text(' ')) for p in paths)
projects = [p for p in new if p.startswith('projects/')]
MAP = {'': ['index.html'], 'projects': projects, 'publications': ['publications/index.html'], 'team-collaborators': ['team-collaborators/index.html'], 'vacancies': ['vacancies/index.html'], 'tools': ['tools/index.html'], 'datasets': ['datasets/index.html']}
def blocks(root):
    for x in root.find_all(['p', 'li', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
        if not x.find(['p', 'li']) and len(norm(x.get_text())) > 2: yield x.get_text(' ', strip=True)
bad = 0
def compare(name, root, paths):
    global bad
    hay = words(paths); hrefs = {up.unquote(a['href']) for p in paths for a in new[p]('a', href=True)}
    miss = [t for t in blocks(root) if norm(t) not in hay]
    links = [a['href'] for a in root('a', href=True) if a['href'].startswith('http') and 'rarecancersgenomics.com' not in a['href'] and a.get_text(strip=True) and up.unquote(a['href']) not in hrefs]
    if miss or links: bad += 1; print('DIFF', name, '\n   text:', [m[:140] for m in miss], '\n   links:', links)
for slug, paths in MAP.items():
    s = soup(B/'site'/slug/'index.html'); r = S('<div></div>', 'html.parser')
    for x in s(['script', 'style']): x.decompose()
    for e in s.select('.kc_row, .kc-row-container'):
        if not e.find_parent(class_=['kc_row', 'kc-row-container']): r.div.append(e.extract())
    compare('/' + slug, r, paths)
for x in json.load(open(B/'rest/posts.json')):
    p = up.unquote(up.urlsplit(x['link']).path).strip('/') + '/index.html'
    if p not in new: print('MISSING ADDRESS', p); bad += 1; continue
    compare(p, S(x['title']['rendered'] + x['content']['rendered'], 'html.parser'), [p])
for p, s in new.items():
    ids = {e['id'] for e in s.select('[id]')}
    for el, at in [(a, 'href') for a in s('a', href=True)] + [(i, 'src') for i in s('img', src=True)]:
        u = up.unquote(el[at])
        if u.startswith('#') and u[1:] and u[1:] not in ids: print('BROKEN ANCHOR', p, u); bad += 1
        if u.startswith('/') and not (D/u.strip('/')).is_file() and not (D/u.split('#')[0].strip('/')/'index.html').is_file(): print('BROKEN', p, u); bad += 1
print('pages', len(new), 'problems', bad)
sys.exit(bool(bad))
