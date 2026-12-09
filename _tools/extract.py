"""One-off: pull every case page (and homepage card info) into content/work/<slug>.json."""
import json, os, re
from bs4 import BeautifulSoup

os.chdir(os.path.join(os.path.dirname(__file__), '..'))
os.makedirs('content/work', exist_ok=True)

def item(fig):
    v = fig.find('video'); im = fig.find('img')
    r = float(fig.get('data-ratio'))
    if v:
        key = re.search(r'media/([\w-]+)\.mp4', v['data-src']).group(1)
        return {'type': 'video', 'key': key, 'r': r, 'sm': bool(v.get('data-src-sm')), 'alt': v.get('aria-label', '')}
    key = re.search(r'media/([\w-]+)\.webp', im['src']).group(1)
    return {'type': 'image', 'key': key, 'r': r, 'w': int(im['width']), 'h': int(im['height']), 'alt': im.get('alt', '')}

def rows(container):
    out = []
    for jr in container.find_all('div', class_='jrow', recursive=False):
        m = re.search(r'--max:([\w.]+)', jr.get('style', ''))
        out.append({'targets': jr['data-targets'], 'tm': jr['data-tm'], 'max': m.group(1) if m else '80svh',
                    'items': [item(f) for f in jr.find_all('figure')]})
    return out

def skin(style):
    d = dict(re.findall(r'--s-(bg|ink|ac):\s*([^;"]+)', style))
    return {'bg': d['bg'].strip(), 'ink': d['ink'].strip(), 'ac': d['ac'].strip()}

home = BeautifulSoup(open('index.html', encoding='utf-8').read(), 'html.parser')
wall = BeautifulSoup(open('work/index.html', encoding='utf-8').read(), 'html.parser')
featured = [re.search(r'work/([\w-]+)/', a['href']).group(1) for a in home.select('.cards > a.card')]
tags = {}
for a in wall.select('a.tile'):
    tags[re.search(r'work/([\w-]+)/', a['href']).group(1)] = a['data-d'].split()
order = [re.search(r'work/([\w-]+)/', a['href']).group(1) for a in wall.select('a.tile')]
for a in home.select('.cards > a.card'):
    slug = re.search(r'work/([\w-]+)/', a['href']).group(1)
    tags.setdefault(slug, [li.get_text() for li in a.select('.card-tags li')])

for slug in order:
    soup = BeautifulSoup(open(f'work/{slug}/index.html', encoding='utf-8').read(), 'html.parser')
    art = soup.select_one('article.case')
    h1 = art.select_one('.case-title')
    sub = h1.find('span')
    subtitle = sub.get_text() if sub else ''
    if sub: sub.extract()
    d = {
        'slug': slug, 'order': order.index(slug) + 1, 'featured': slug in featured,
        'title': h1.get_text(), 'subtitle': subtitle,
        'type': (art.select_one('.slate-type').get_text() if art.select_one('header .slate-type') else ''),
        'label': (art.select_one('.case-label').get_text() if art.select_one('.case-label') else ''),
        'note': '', 'skin': skin(art['style']), 'tags': tags.get(slug, []),
        'credits': [[dv.dt.get_text(), dv.dd.get_text()] for dv in art.select('header .slate-credits > div')],
        'cover': None,
        'intro': [],
        'hero': rows(art.select_one('.case-hero')) if art.select_one('.case-hero') else [],
        'sections': [],
    }
    if slug == 'decks':
        d['note'] = art.select_one('header p.mono').get_text()
        for sec in art.select('section.deck'):
            d['sections'].append({'id': sec['id'], 'kicker': sec.select_one('.slate-type').get_text(),
                                  'heading': sec.select_one('.deck-name').get_text(), 'body': [],
                                  'credits': [[dv.dt.get_text(), dv.dd.get_text()] for dv in sec.select('.slate-credits > div')],
                                  'rows': rows(sec)})
    else:
        g = art.select_one('.case-gallery')
        d['sections'] = [
            {'id': 'brief', 'heading': 'Brief', 'body': [], 'rows': []},
            {'id': 'idea', 'heading': 'Idea', 'body': [], 'rows': []},
            {'id': 'work', 'heading': 'Work', 'body': [], 'rows': rows(g) if g else []},
            {'id': 'result', 'heading': 'Result', 'body': [], 'rows': []},
        ]
    allitems = [i for r in d['hero'] for i in r['items']] + [i for s in d['sections'] for r in s['rows'] for i in r['items']]
    d['cover'] = allitems[0]
    json.dump(d, open(f'content/work/{slug}.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(slug, d['title'], '|', d['subtitle'], '|', d['tags'], '| cover', d['cover']['key'], d['cover']['r'], '| items', len(allitems))
