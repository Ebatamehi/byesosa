"""Build every work page, the homepage Work section and /work/ from content/work/*.json.

Usage:  python3 _tools/build.py
Edit a project:  content/work/<slug>.json  (headline, challenge, approach, pull, parts, result)
"""
import glob, html, json, os, re, subprocess

os.chdir(os.path.join(os.path.dirname(__file__), '..'))
E = html.escape
SHELL = '_tools/shell.html'  # case-page shell: head + top bar ... {{MAIN}} ... footer

def load():
    ps = [json.load(open(f, encoding='utf-8')) for f in glob.glob('content/work/*.json')]
    return sorted(ps, key=lambda p: p['order'])

def media(it, pre, cls='media fill real', extra=''):
    r = it['r']
    if it['type'] == 'video':
        sm = f' data-src-sm="{pre}media/{it["key"]}-sm.mp4"' if it.get('sm') else ''
        inner = (f'<video data-src="{pre}media/{it["key"]}.mp4"{sm} poster="{pre}media/{it["key"]}.webp" '
                 f'muted loop playsinline preload="none" aria-label="{E(it["alt"])}"></video>')
    else:
        inner = (f'<img src="{pre}media/{it["key"]}.webp" alt="{E(it["alt"])}" width="{it["w"]}" height="{it["h"]}" '
                 f'loading="lazy" decoding="async">')
    return f'<figure class="{cls}" style="{extra}" data-ratio="{r:.4f}">{inner}</figure>'

def rows(rs, pre):
    out = ''
    for r in rs:
        out += (f'<div class="jrow" data-targets="{r["targets"]}" data-tm="{r["tm"]}" style="--max:{r["max"]}">'
                + ''.join(f'<div class="jitem{" cut" if i.get("cut") else ""}" style="--r:{i["r"]:.4f}">{media(i, pre)}</div>' for i in r['items'])
                + '</div>')
    return out

def credits(cs):
    return '<dl class="slate-credits mono">' + ''.join(f'<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in cs) + '</dl>'

def paras(ps):
    return ''.join(f'<p>{E(p)}</p>' for p in ps)

def skin_style(p):
    s = p['skin']; return f'--s-bg:{s["bg"]};--s-ink:{s["ink"]};--s-ac:{s["ac"]};--s-aci:{s["aci"]}'

def title_html(p):
    return E(p['title']) + (f'<span>{E(p["subtitle"])}</span>' if p['subtitle'] else '')

def case_main(p, nxt):
    """Case study flow: header, hero, challenge, approach, pull line, the work in parts, result, up next."""
    pre = '../../'
    fig = lambda it, cls='': (f'<div class="cs-pic {cls}" style="--r:{it["r"]}' + (f';background:{it["bg"]}' if it.get('bg') else '') + '">'
                              + media(it, pre, 'media fill real' + (' contain' if it.get('fit') or it.get('cut') else '')) + '</div>')
    nav = [('intro', 'Intro'), ('challenge', 'Challenge'), ('approach', 'Approach'), ('work', 'Work')] + ([('result', 'Result')] if p['result'] else [])
    h = (f'<header class="cs-head" id="intro"><p class="cs-name">{title_html(p)}</p><h1 class="cs-headline">{E(p["headline"])}</h1>'
         + (f'<p class="mono cs-note">{E(p["note"])}</p>' if p['note'] else '')
         + '<dl class="cs-meta">' + ''.join(f'<div><dt class="mono">{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in p['meta']) + '</dl></header>')
    h += '<nav class="cs-nav mono" aria-label="Chapters"><div>' + ''.join(f'<a href="#{i}">{t}</a>' for i, t in nav) + '</div></nav>'
    h += (f'<div class="cs-hero n{len(p["hero"])}"><div class="cs-stack">' + ''.join(fig(i) for i in p['hero']) + '</div>'
          + ('<ul class="cs-stats">' + ''.join(f'<li><b>{E(n)}</b><span>{E(t)}</span></li>' for n, t in p['stats']) + '</ul>' if p['stats'] else '') + '</div>')
    def chapter(key, label, c, flip):
        cols = ''.join(f'<p>{E(t)}</p>' for t in c['body'])
        return (f'<section class="cs-ch{" flip" if flip else ""}" id="{key}"><div class="cs-split"><div class="cs-say"><h2>{E(c["h"])}</h2><p class="cs-label">{label}</p></div>'
                + fig(c['media'], 'cs-side') + f'</div><div class="cs-copy">{cols}</div></section>')
    h += chapter('challenge', 'The challenge', p['challenge'], False) + chapter('approach', 'The approach', p['approach'], True)
    if p['pull']: h += f'<section class="cs-pull"><p>{E(p["pull"])}</p></section>'
    h += '<div id="work">'
    for i, w in enumerate(p['parts'], 1):
        h += (f'<section class="cs-part"><div class="cs-part-head"><span class="mono">{i:02d}</span><h3>{E(w["h"])}</h3><p>{E(w["t"])}</p></div>{rows(w["rows"], pre)}</section>')
    h += '</div>'
    if p['result']:
        h += (f'<section class="cs-end" id="result"><p class="cs-label">The result</p><h2>{E(p["result"]["h"])}</h2><div class="cs-copy">' + ''.join(f'<p>{E(t)}</p>' for t in p['result']['body']) + '</div></section>')
    h += (f'<a class="upnext" href="{pre}work/{nxt["slug"]}/index.html"><span class="mono">Up next</span>'
          f'<span class="upnext-t">{title_html(nxt)}</span>{UPNEXT_ARROW}</a>')
    return f'<main id="top"><article class="case cs" style="{skin_style(p)}">{h}</article></main>'

def tile(p, pre):
    """One project on the work wall: the work itself, uncropped, with a tilted name sticker."""
    it = p['cover']
    credit = ' · '.join(p['tags'])
    return (f'<a class="jitem wtile" href="{pre}work/{p["slug"]}/index.html" style="--r:{it["r"]:.4f};{skin_style(p)}">'
            f'{media(it, pre)}<h3 class="wname">{title_html(p)}</h3>'
            f'<span class="wcredit mono">{E(credit)}</span></a>')

# Row shapes for the wall. Each number is how much picture width a row needs before the next one starts:
# a small number = one big piece, a large number = several side by side. (desktop, phone)
WALL_HOME = ('2|1.7|2.5|1.7', '0.7|1|1.5|1|1.5|1.5')
WALL_ALL = ('2|2.5|2.8|3', '0.7|1|0.7|1.5|1|1.5|1|1.5')

def covers(ps, pre, shape):
    return (f'<div class="wwall jrow" data-targets="{shape[0]}" data-tm="{shape[1]}" style="--max:999svh">'
            + ''.join(tile(p, pre) for p in ps) + '</div>')

# Original cover drawings for the About shelf (not copies of the published covers)
BOOK_ART = [
    '<svg viewBox="0 0 200 290" aria-hidden="true">' + ''.join(f'<rect x="{18+i*24}" y="{235-h}" width="18" height="{h}" fill="{c}"/>' for i, (h, c) in enumerate([(26,'#f2e8d5'),(44,'#f2e8d5'),(38,'#f2e8d5'),(66,'#c9a24b'),(58,'#f2e8d5'),(92,'#f2e8d5'),(118,'#c9a24b')])) + '<path d="M12 235H188" stroke="#f2e8d5" stroke-width="2"/></svg>',
    '<svg viewBox="0 0 200 290" fill="none" stroke="#1f3d2e" stroke-width="2" aria-hidden="true">' + ''.join(f'<circle cx="{x}" cy="{y}" r="27"/>' for x, y in [(64,146),(100,146),(136,146),(82,177),(118,177),(64,208),(100,208),(136,208)]) + '<circle cx="100" cy="177" r="5" fill="#6e1f2a" stroke="none"/></svg>',
    '<svg viewBox="0 0 200 290" fill="none" stroke="#f2e8d5" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M24 226H176" stroke-width="1.5"/><path d="M142 226C142 214 143 206 142 196"/><path d="M142 208C132 208 127 201 127 194C137 194 142 200 142 208ZM142 202C151 202 156 195 156 188C147 188 142 194 142 202Z" fill="#c9a24b" stroke="#c9a24b" stroke-width="1"/></svg>',
]

def about():
    """/about/ from content/about.json. Every section stays hidden until it has text."""
    a = json.load(open('content/about.json', encoding='utf-8'))
    gold = lambda t: re.sub(r'\*(.+?)\*', r'<em>\1</em>', E(t))
    tilt = ['-2.5deg', '1.5deg', '-1deg', '2deg']
    m = ('<section class="me-hero" aria-label="Esosa"><h1 class="me-name" aria-label="Esosa"><span>Eso</span><span>sa</span></h1>'
         '<div class="me-portrait"><figure class="media real" style="aspect-ratio:.8" data-ratio=".8"><img src="../media/esosa.webp" alt="Esosa" width="1122" height="1402" fetchpriority="high"></figure>'
         '<span class="me-sticker s1 mono">Art direction</span><span class="me-sticker s2 mono">Design</span><span class="me-sticker s3 mono">Motion</span></div>'
         '<canvas class="sig-write me-sig" width="994" height="533" role="img" aria-label="byesosa" data-trigger="load"></canvas></section>')
    if a['who']:
        m += (f'<section class="me-story"><p class="me-open">{gold(a["who"][0])}</p><div class="me-text">'
              + ''.join(f'<p>{gold(t)}</p>' for t in a['who'][1:]) + '</div></section>')
    def numbered(title, items, cls):
        return (f'<section class="me-list {cls}"><h2 class="big">{title}</h2><ol>' + ''.join(
            f'<li><span class="me-card-n">{i:02d}</span><h3>{E(x["title"])}</h3><p>{E(x["text"])}</p></li>' for i, x in enumerate(items, 1)) + '</ol></section>') if items else ''
    if a['quote']: m += f'<section class="me-voice"><p>{E(a["quote"])}</p></section>'
    m += numbered('What I do', a['do'], 'do')
    if a['approach']:
        m += '<section class="me-how"><h2 class="big">How I work</h2><ol class="me-cards">' + ''.join(
            f'<li class="me-card" style="--t:{tilt[i % 4]}"><span class="me-card-n">{i+1:02d}</span><h3>{E(x["title"])}</h3><p>{E(x["text"])}</p></li>' for i, x in enumerate(a['approach'])) + '</ol></section>'
    if a['matters']:
        m += '<section class="me-firm"><h2 class="big">What I won\'t compromise on</h2><div>' + ''.join(
            f'<div><h3>{E(x["title"])}</h3><p>{E(x["text"])}</p></div>' for x in a['matters']) + '</div></section>'
    if a.get('away'): m += f'<section class="me-away"><h2 class="big">Away from the desk</h2><p>{E(a["away"])}</p></section>'
    if a['books']:
        m += '<section class="me-books"><h2 class="big">On the shelf</h2><ul class="bk-shelf">' + ''.join(
            f'<li class="bk bk{i+1}"><div class="bk-3d"><div class="bk-spine"><span>{E(x["title"])}</span></div><div class="bk-front">{BOOK_ART[i % 3]}<h3>{E(x["title"])}</h3><p>{E(x["author"])}</p></div><div class="bk-top"></div></div></li>' for i, x in enumerate(a['books'])) + '</ul></section>'
    m += f'<footer class="end me-end"><a class="me-next" href="../index.html#contact"><span class="me-next-t">Contact</span></a></footer>'
    page = open(SHELL, encoding='utf-8').read().replace('../../', '../').replace('{{TITLE}}', 'Esosa').replace('{{BODYSTYLE}}', '')
    page = page.replace('href="../work/index.html"><svg class="hand hand-back', 'href="../index.html"><svg class="hand hand-back').replace('</svg><span>Work</span>', '</svg><span>Home</span>', 1)
    os.makedirs('about', exist_ok=True)
    open('about/index.html', 'w', encoding='utf-8').write(page.replace('{{MAIN}}', '<main id="top">' + m + '</main>'))

def menu():
    """Rewrite the menu on every hand-edited page. About joins it when content/about.json says ready."""
    ready = json.load(open('content/about.json', encoding='utf-8'))['ready']
    links = [('Work', 'index.html#work')] + ([('About', 'about/index.html')] if ready else []) + [('Contact', 'index.html#contact')]
    for f, pre in (('index.html', './'), ('work/index.html', '../'), (SHELL, '../../')):
        x = open(f, encoding='utf-8').read()
        ul = '<ul class="menu-links">' + ''.join(f'<li style="--i:{i}"><a href="{pre}{u}"><span class="mono menu-n">{i+1:02d}</span>{t}</a></li>' for i, (t, u) in enumerate(links)) + '</ul>'
        x, n = re.subn(r'<ul class="menu-links">.*?</ul>', lambda m: ul, x, flags=re.S)
        assert n == 1, f
        open(f, 'w', encoding='utf-8').write(x)

def build():
    menu()
    ps = load()
    shell = open(SHELL, encoding='utf-8').read()
    for i, p in enumerate(ps):
        nxt = ps[(i + 1) % len(ps)]
        page = shell.replace('{{TITLE}}', E(p['title'] + (' — ' + p['subtitle'] if p['subtitle'] else '')))
        page = page.replace('{{BODYSTYLE}}', f'--skin-bg:{p["skin"]["bg"]};--skin-ink:{p["skin"]["ink"]};--skin-ac:{p["skin"]["ac"]}')
        page = page.replace('{{MAIN}}', case_main(p, nxt))
        os.makedirs(f'work/{p["slug"]}', exist_ok=True)
        open(f'work/{p["slug"]}/index.html', 'w', encoding='utf-8').write(page)
    # homepage: featured covers
    h = open('index.html', encoding='utf-8').read()
    new = '<!--covers-->' + covers([p for p in ps if p['featured']], './', WALL_HOME) + '<!--/covers-->'
    h, n = re.subn(r'<!--covers-->.*?<!--/covers-->', lambda m: new, h, flags=re.S)
    assert n == 1, 'homepage covers marker missing'
    open('index.html', 'w', encoding='utf-8').write(h)
    # /work/: all covers
    w = open('work/index.html', encoding='utf-8').read()
    new = '<!--covers-->' + covers(ps, '../', WALL_ALL) + '<!--/covers-->'
    w, n = re.subn(r'<!--covers-->.*?<!--/covers-->', lambda m: new, w, flags=re.S)
    assert n == 1, '/work/ covers marker missing'
    open('work/index.html', 'w', encoding='utf-8').write(w)
    about()
    subprocess.run(['python3', '_tools/bust.py'], check=True, stdout=subprocess.DEVNULL)
    print('built', len(ps), 'projects')

UPNEXT_ARROW = open('_tools/upnext-arrow.svg', encoding='utf-8').read() if os.path.exists('_tools/upnext-arrow.svg') else ''

def seo():
    """Titles, descriptions, canonical links, sitemap and robots so search engines can list every page."""
    site = 'https://www.byesosa.com/'
    ab = json.load(open('content/about.json', encoding='utf-8'))
    home = f'{ab["who"][0]} Art direction, design and motion.'
    pages = [('index.html', '', 'Esosa, Art Director | byesosa', home), ('work/index.html', 'work/', 'Work | byesosa', 'Campaigns, brand identities and motion by Esosa, an art director.'),
             ('about/index.html', 'about/', 'About Esosa, Art Director | byesosa', ab['quote'])]
    for p in load():
        name = p['title'] + (' ' + p['subtitle'] if p['subtitle'] else '')
        pages.append((f'work/{p["slug"]}/index.html', f'work/{p["slug"]}/', f'{name} | byesosa', p['headline'] + '. Case study by Esosa.' if not p['headline'].endswith('?') else p['headline'] + ' Case study by Esosa.'))
    for f, u, t, d in pages:
        x = open(f, encoding='utf-8').read()
        x = re.sub(r'<title>.*?</title>', f'<title>{E(t)}</title>', x, count=1)
        x = re.sub(r'<!--seo-->.*?<!--/seo-->', '', x, flags=re.S)
        x = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{E(t)}">', x, count=1)
        extra = ''
        if not u:
            extra = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [
                {"@type": "WebSite", "name": "byesosa", "url": site},
                {"@type": "Person", "name": "Esosa", "alternateName": "byesosa", "jobTitle": "Art Director", "url": site, "sameAs": ["https://instagram.com/by.esosa", "https://www.tiktok.com/@by.esosa", "https://www.youtube.com/@by-esosa", "https://x.com/by_esosa", "https://www.linkedin.com/in/byesosa"]}]}) + '</script>'
        tag = f'<!--seo--><meta name="description" content="{E(d)}"><meta property="og:description" content="{E(d)}"><meta property="og:url" content="{site}{u}"><meta property="og:site_name" content="byesosa"><link rel="canonical" href="{site}{u}">{extra}<!--/seo-->'
        x = x.replace('</title>', '</title>' + tag, 1)
        open(f, 'w', encoding='utf-8').write(x)
    open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{site}{u}</loc></url>\n' for _, u, _, _ in pages) + '</urlset>\n')
    open('robots.txt', 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {site}sitemap.xml\n')

if __name__ == '__main__':
    build()
    seo()
