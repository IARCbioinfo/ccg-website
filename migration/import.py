"""One-off import of the public WordPress backup into typed content.
Run: uv run --with beautifulsoup4 --with pillow --with pyyaml python -I migration/import.py <backup-dir>
Pages come from the captured live HTML, because the REST API also returns sections that are disabled on the live site.
Overwrites src/content, src/data/*.yaml and src/assets/media: re-run only before launch, never after editing content."""
import sys, os, re, json, html, subprocess, urllib.parse as up, shutil
from pathlib import Path
from bs4 import BeautifulSoup
from PIL import Image, ImageOps
import urllib.request, yaml
from concurrent.futures import ThreadPoolExecutor

B = Path(sys.argv[1]); R = Path(__file__).resolve().parent.parent
MAN = {up.unquote(up.urlsplit(u).path): v['file'] for u, v in json.load(open(B/'manifest.json'))['files'].items() if 'rarecancersgenomics.com' in u}
HOST = re.compile(r'^https?://(www\.)?rarecancersgenomics\.com')
media = {}; problems = []

def asset(src):
    """Copy an image at full size (max 2000 px, no metadata); return its file name in src/assets/media."""
    path = up.unquote(up.urlsplit(HOST.sub('', html.unescape(src))).path)
    full = re.sub(r'-\d+x\d+(xc?)?(?=\.\w+$)', '', path)
    path = full if full in MAN else path
    if path in media: return media[path]
    if path not in MAN: problems.append(f'image not in backup: {src}'); return None
    im = ImageOps.exif_transpose(Image.open(B/MAN[path])); alpha = 'A' in im.mode or 'transparency' in im.info
    if 'RCGftCCG' in path: im = im.convert('RGBA'); im = im.crop(im.getchannel('A').getbbox())
    im = im.convert('RGBA' if alpha else 'RGB'); im.thumbnail((2000, 2000))
    y, m, name = path.split('/')[-3:]; stem = re.sub(r'[^a-z0-9]+', '-', name.rsplit('.', 1)[0].lower()).strip('-')
    photo = not alpha and (name.lower().endswith(('jpg', 'jpeg')) or (B/MAN[path]).stat().st_size > 1_500_000)
    out = f'{y}-{m}-{stem}.{"jpg" if photo else "png"}'
    while out in media.values(): out = out.replace('.', '-b.', 1)
    im.save(R/'src/assets/media'/out, **(dict(quality=88, optimize=True) if photo else dict(optimize=True)))
    media[path] = out; return out

def thumb(url):
    vid = re.search(r'(?:youtu\.be/|embed/|v=)([\w-]{11})', url).group(1); out = f'youtube-{vid}.jpg'; f = R/'src/assets/media'/out
    if not f.exists():
        for q in ('maxresdefault', 'hqdefault'):
            try: f.write_bytes(urllib.request.urlopen(f'https://i.ytimg.com/vi/{vid}/{q}.jpg', timeout=20).read()); break
            except Exception: pass
        else: problems.append(f'no thumbnail: {url}'); return None, vid
    return out, vid

ALIAS = {'/team/': '/team-collaborators/', '/people/': '/team-collaborators/', '/rationale-aims/': '/', '/lungnenomics/': '/projects/lungnenomics/', '/mesomics/': '/projects/mesomics/',
         '/image-based-ai/': '/projects/image-based-ai/', '/cancer-ecology-and-evolution/': '/projects/evolution-of-cancer-ecosystems/', '/category/news/': '/news/'}
def link(h):
    h = h.strip()
    if HOST.match(h): h = HOST.sub('', h) or '/'
    if h.startswith('/wp-content/'):
        p = up.unquote(up.urlsplit(h).path)
        if p in MAN: d = R/('public'+p); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(B/MAN[p], d)
        else: problems.append(f'file not in backup: {h}')
    return ALIAS.get(h, h)

def to_md(node, up_dir):
    s = BeautifulSoup(str(node), 'html.parser')
    for x in s(['script', 'style', 'noscript']): x.decompose()
    for x in s.select('.kc_tabs_nav, .kc_button_nav'): x.decompose()
    def mark(el, text): p = s.new_tag('p'); p.string = text; el.replace_with(p)
    for t in s.select('.kc_tab'): p = s.new_tag('p'); p.string = f'@@TAB {t["id"]}@@'; t.insert_before(p)
    for v in s.select('[data-video]'): mark(v, f'@@VIDEO {v["data-video"]}@@')
    for f in s('iframe'): mark(f, f'@@{"VIDEO" if "youtu" in f.get("src","") else "FRAME"} {f.get("src","")}@@')
    for a in s('a'):
        if a.find('img') and re.search(r'\.(jpe?g|png|gif)$', a.get('href', ''), re.I): a.unwrap(); continue
        if not a.get_text(strip=True) and not a.find('img'): a.unwrap(); continue
        if a.get('href', '').startswith('#') and a.find_parent(re.compile('^h[1-6]$')): a.unwrap(); continue
        a.attrs = {'href': link(a.get('href', ''))}
    for i in s('img'):
        n = asset(i.get('src', '')) if i.get('src') and not i['src'].endswith('.docx') else None
        if n: i.attrs = {'src': f'{up_dir}/assets/media/{n}', 'alt': i.get('alt', '') if i.get('alt') not in ('Image', 'Awesome Image') else ''}
        else: i.decompose()
    for x in s(True):
        if x.name not in ('a', 'img'): x.attrs = {}
    hs = s(re.compile('^h[1-6]$'))
    for h in hs:
        if not h.get_text(strip=True) and not h.find('img'): h.decompose()
    hs = s(re.compile('^h[1-6]$')); lv = {n: f'h{min(i+2, 6)}' for i, n in enumerate(sorted({h.name for h in hs}))}
    for h in hs: h.name = lv[h.name]
    md = subprocess.run(['pandoc', '-f', 'html-native_divs-native_spans', '-t', 'gfm-raw_html', '--wrap=none'], input=str(s), text=True, capture_output=True, check=True).stdout
    md = md.replace('\u00a0', ' ').replace('\\@\\@', '@@').replace('@\\@', '@@')
    md = re.sub(r'(?m)^(\s*)- +(?:– *)?', r'\1- ', md); md = re.sub(r'(?m)^\s*-\s*\\?$', '\n<!-- -->\n', md); md = md.replace('*.*', '.'); md = re.sub(r'(?m)^[ \t]+$|\\$(?=\n\n|\n- |\n*\Z)', '', md); md = re.sub(r'(?m)^ {4,}(?=\S)', '', md)
    def vid(m):
        n, v = thumb(m[1].replace('\\', '')); u = html.unescape(m[1].replace('\\', '')); t = re.search(r'start=(\d+)', u)
        u = f'https://www.youtube.com/watch?v={v}' + (f'&t={t[1]}s' if t else ''); return f'[![Watch the video on YouTube]({up_dir}/assets/media/{n})]({u})' if n else f'[Watch the video on YouTube]({u})'
    md = re.sub(r'@@VIDEO (.+?)@@', vid, md)
    md = re.sub(r'@@FRAME (.+?)@@', lambda m: f'<iframe src="{m[1].replace(chr(92), "")}" title="{"Tumor map" if "tumormap" in m[1] else "EPIC Rare Cancers Explorer" if "epic" in m[1] else "Video"}" loading="lazy"></iframe>', md)
    return re.sub(r'\n{3,}', '\n\n', re.sub(r'(?m)^<!-- -->$', '', md)).strip() + '\n'

def write(rel, fm, body): (R/'src/content'/rel).write_text('---\n' + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=10**6) + '---\n\n' + body)
def dump(name, d): (R/'src/data'/name).write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=10**6))
def page(slug):
    s = BeautifulSoup((B/'site'/slug/'index.html').read_text(), 'html.parser'); els = s.select('.kc_row, .kc-row-container'); top = [e for e in els if not any(p in els for p in e.parents)]
    assert top, slug; w = s.new_tag('div'); [w.append(e.extract()) for e in top]; return w
def tabs(md):
    parts = re.split(r'(?m)^@@TAB (.+?)@@$', md); return parts[0].strip(), list(zip(parts[1::2], [p.strip() + '\n' for p in parts[2::2]]))
PIC = r'!\[[^\]]*\]\(\.\./(assets/media/[^)]+)\)\s+#+ (.+)\n'

URL = r'((?:[^()\s]|\([^()\s]*\))+)'  # an address may contain (balanced) brackets
def inline(t):
    t = re.sub(r'\\([*_\[\]<>])', lambda m: f'&#{ord(m[1])};', t); t = re.sub(rf'\[(.+?)\]\({URL}\)', r'<a href="\2">\1</a>', t)
    return re.sub(r'\*(.+?)\*', r'<em>\1</em>', re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t))
for x in json.load(open(B/'rest/posts.json')):
    body = to_md(x['content']['rendered'], '../..'); m = re.search(r'!\[[^\]]*\]\((\.\./\.\./assets/media/(?!youtube)[^)]+)\)', body)
    fm = dict(title=html.unescape(x['title']['rendered']), date=x['date'][:10]); 
    if m: fm['cover'] = m[1]
    y, mo, d = x['date'][:10].split('-'); slug = up.unquote(x['link']).rstrip('/').split('/')[-1]; write(f'news/{y}-{mo}-{d}-{slug}.md', fm, body)

PROJ = {'lungnenomics': 'LungNENomics', 'mesomics': 'MESOMICS', 'image-based-ai': 'Image-based AI', 'evolution-of-cancer-ecosystems': 'Evolution of Cancer Ecosystems', 'genesis': 'GENESIS'}
_, ts = tabs(to_md(page('projects'), '../..'))
for i, (k, b) in enumerate(ts):
    fm = dict(title=PROJ[k], order=i+1); b = re.sub(r'^!\[\]\(\S+mosaic-1\S+\)\s*', '', b)  # the mosaic is the project's header picture
    if k in ('lungnenomics', 'mesomics'): m = re.match(r'\s*!\[\]\((\S+)\)\s*', b); fm['logo'] = m[1]; b = b[m.end():]  # the logo stands in the title band
    write(f'projects/{k}.md', fm, b)
PUB = {'latest-highlights': 'Latest Highlights', 'lungnenomics': 'LungNENomics', 'mesomics': 'Mesomics', 'image-based-ai': 'Image-based AI', 'evolution-of-cancer-ecosystems': 'Evolution of Cancer Ecosystems', 'other-publications': 'Other publications', 'other-scientific-contributions': 'Other scientific contributions'}
pre, ts = tabs(to_md(page('publications'), '../..')); print('PUB INTRO', pre)
ts = [(k, re.sub(r'(?m)^\[Check all our publications.*$\n?', '', b).lstrip()) for k, b in ts]
pubs, photos = {}, {}
for k, b in ts:
    if k == 'other-scientific-contributions': contrib = b; continue
    for p in filter(None, (re.sub(r'^- ', '', x.strip()) for x in b.split('\n\n'))):
        if p.startswith('!'): photos[k] = p; continue
        t, u, c = re.match(rf'(?s)\[(.+?)\]\({URL}\)[. ]*(.*)$', p).groups(); pm = re.search(r'PMID:?\s*(\d+)', c)
        rec = pubs.setdefault(pm[1] if pm else t, dict(title=inline(t), url=u, citation=inline(c), year=int(re.search(r'\b20[012]\d\b', c)[0]), groups=[]))
        if k == 'latest-highlights': rec['highlight'] = True
        else: rec['groups'].append(k)
dump('publications.yaml', [dict(id=re.sub(r'\W+', '-', i.lower())[:60].strip('-'), order=n+1, **v) for n, (i, v) in enumerate(pubs.items())])
for h, k in (('LungNENomics', 'lungnenomics'), ('Imaged-based AI', 'image-based-ai')): contrib = re.sub(rf'(?m)^(#+ *{h}.*)$', lambda m: m[1] + '\n\n' + photos[k], contrib)
write('pages/contributions.md', dict(title='Other scientific contributions'), contrib)
DS = {'raw-data': 'Raw Data', 'data-notes-processed-data': 'Data Notes & Processed Data', 'epic-rare-cancers-explorer': 'EPIC Rare Cancers Explorer', 'tumor-maps': 'Tumor Maps'}
pre, ts = tabs(to_md(page('datasets'), '../..'))
write('pages/datasets.md', dict(title='Datasets'), pre + '\n\n' + '\n'.join(f'## {DS[k]}\n\n' + re.sub(r'(?m)^##', '###', b) for k, b in ts))
write('pages/tools.md', dict(title='Tools'), to_md(page('tools'), '../..'))

md = to_md(page('team-collaborators'), '..'); people = []; col = md.index('Collaborators\n', md.index('Lynnette'))
def role(t):
    if not t: return {}
    links = [dict(label=a, url=u) for a, u in re.findall(r'\[([^\]]+)\]\((.*?)\)(?=[,)]|$)', t)]
    return dict(role=re.sub(r'\s*\(\[.*$', '', t).strip(), **({'links': links} if links else {}))
def person(m):
    people.append(dict(id=re.sub(r'\W+', '-', m[2].lower()).strip('-'), name=m[2].strip(), order=len(people)+1, group='team' if m.start() < col else 'collaborator', **role(m[3]), **({} if 'collaborateurs' in m[1] else {'photo': '../' + m[1]}))); return ''
rest = re.sub(PIC + r'(?:\n(?!!\[|#)(.+)\n)?', person, md); dump('people.yaml', people); rest = re.sub(r'\n{3,}', '\n\n', rest.replace('](../assets', '](../../assets'))
intro, net = rest.split('### Networks'); intro = re.sub(r'(?m)^#+ (Team and Coll|The Comp|Collaborators).*$', '', intro).replace('####', '###').strip() + '\n'
write('pages/team.md', dict(title='Team and Collaborators'), intro); write('pages/networks.md', dict(title='Networks'), '## Networks' + net.replace('###', '##'))
md = to_md(page('vacancies'), '..'); gal = []
def pic(m): gal.append(dict(id=str(len(gal)+1), title=m[2].strip(), date=(m[3] or '').strip('() '), photo='../' + m[1])); return ''
rest = re.sub(PIC + r'(?:\n#+ (.+)\n)?', pic, md); dump('gallery.yaml', gal); write('pages/vacancies.md', dict(title='Vacancies'), rest.replace('## Vacancies', '').replace('## Social', '').strip() + '\n')
h = to_md(page(''), '..'); txt = lambda a, b: h.split(a, 1)[1].split(b, 1)[0].strip()
aim = txt('## Aim and Research Approach\n\nComputational Cancer Genomics', '### 1').split('\n\n')
dump('home.yaml', [dict(id='home', aim=aim[0], approachIntro=aim[1],
  approaches=[dict(text=inline(a.strip()), lead=inline(b.strip())) for a, b in re.findall(r'### \d\n\n(.+?)\n\n\*(.+?)\*\n', h)],
  openScience=txt('## Open Science Effort\n\nComputational Cancer Genomics', '[Read More]'),
  techniques=re.findall(r'(?m)^- (.+)$', txt('Techniques and analytical tools', 'Latest News')),
  videos=[dict(title=t, image='../'+i, url=u) for t, i, u in re.findall(r'(?m)^(.+)\n\n\[!\[.*?\]\(\.\./(.+?)\)\]\((.+?)\)', h.split('## Videos')[1])])])
SHORT = {'lungnenomics': 'Finding molecular links between lung carcinoids and high-grade neuroendocrine carcinomas',
         'mesomics': 'Mapping the molecular features of malignant pleural mesothelioma',
         'image-based-ai': 'Finding features in tissue images that pathologists can recognise',
         'evolution-of-cancer-ecosystems': 'Modelling how tumours form, evolve and interact with their environment'}
summ = {k: (i, t, x) for i, t, x, k in re.findall(r'!\[.*?\]\(\.\./(.+?)\)\n\n(.+)\n\n(.+)\n\n\[Read [Mm]ore\]\(/projects/()\)', h) for k in [t]}
for key, t in (('lungnenomics', 'lungNENomics'), ('mesomics', 'MESOMICS'), ('image-based-ai', 'Image-based AI'), ('evolution-of-cancer-ecosystems', 'Cancer Ecology and Evolution')):
    f = R/f'src/content/projects/{key}.md'; i, _, x = summ[t]
    # The home page shows one short line; the old paragraph opens the project's page unless it is already there.
    s = f.read_text(); intro = '' if re.sub('[*_]', '', x)[:200] in re.sub('[*_]', '', s) else x + '\n\n'
    s = s.replace('**cancer ecology and evolution project**', '**Evolution of Cancer Ecosystems project**')  # one name for the project, chosen by the team
    f.write_text(s.replace('---\n\n', yaml.safe_dump(dict(**({} if key == 'evolution-of-cancer-ecosystems' else {'homeTitle': t}), summary=SHORT[key]), allow_unicode=True, sort_keys=False, width=10**6) + '---\n\n' + intro, 1))
for n in ('2026/03/RCGftCCG-V2-PNG-transparent-02.png', '2026/03/RCGftCCG-V2-PNG-transparent-dark.png', '2019/08/favicon-1.png'): asset('/wp-content/uploads/' + n)
print(len(people), 'people', len(gal), 'photos', len(media), 'images'); print('\n'.join(problems))
