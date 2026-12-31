"""Build every work page, the homepage Work section and /work/ from content/work/*.json.

Usage:  python3 _tools/build.py
Edit a project:  content/work/<slug>.json  (text goes in "intro" and each section's "body"; empty = hidden)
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
    s = p['skin']; return f'--s-bg:{s["bg"]};--s-ink:{s["ink"]};--s-ac:{s["ac"]}'

def title_html(p):
    return E(p['title']) + (f'<span>{E(p["subtitle"])}</span>' if p['subtitle'] else '')

def case_main(p, nxt, doodle):
    pre = '../../'
    head = '<header class="slate-block">'
    if p['type']: head += f'<p class="mono slate-type">{E(p["type"])}</p>'
    head += f'<h1 class="case-title">{title_html(p)}</h1>'
    if p['note']: head += f'<p class="mono">{E(p["note"])}</p>'
    if p['credits']: head += credits(p['credits'])
    if p['label']: head += f'<p class="mono case-label">{E(p["label"])}</p>'
    head += (doodle if p['credits'] else '') + '</header>'
    body = head
    if p['hero']: body += f'<div class="case-hero">{rows(p["hero"], pre)}</div>'
    if p['intro']: body += f'<section class="case-intro">{paras(p["intro"])}</section>'
    for s in p['sections']:
        if p['slug'] == 'decks':
            body += (f'<section class="case-gallery deck" id="{s["id"]}"><p class="mono slate-type">{E(s["kicker"])}</p>'
                     f'<h2 class="deck-name">{E(s["heading"])}</h2>{credits(s["credits"])}'
                     + (f'<div class="deck-body">{paras(s["body"])}</div>' if s['body'] else '')
                     + rows(s['rows'], pre) + '</section>')
            continue
        if s['body']:
            body += (f'<section class="chapter" id="{s["id"]}"><h2 class="chapter-big">{E(s["heading"])}</h2>'
                     f'<div class="chapter-body">{paras(s["body"])}</div></section>')
        if s['rows']:
            body += f'<div class="case-gallery">{rows(s["rows"], pre)}</div>'
    body += (f'<a class="upnext" href="{pre}work/{nxt["slug"]}/index.html"><span class="mono">Up next</span>'
             f'<span class="upnext-t">{title_html(nxt)}</span>{UPNEXT_ARROW}</a>')
    return f'<main id="top"><article class="case" style="{skin_style(p)}">{body}</article></main>'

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
        m += '<section class="me-who"><div class="me-who-pin"><p class="me-kicker mono">Who am I</p><div class="me-lines">' + ''.join(f'<p class="me-line" data-i="{i}">{gold(t)}</p>' for i, t in enumerate(a['who'])) + '</div></div></section>'
    def numbered(title, items, cls):
        return (f'<section class="me-list {cls}"><h2 class="big">{title}</h2><ol>' + ''.join(
            f'<li><span class="me-card-n">{i:02d}</span><h3>{E(x["title"])}</h3><p>{E(x["text"])}</p></li>' for i, x in enumerate(items, 1)) + '</ol></section>') if items else ''
    m += numbered('What I do', a['do'], 'do')
    if a['quote']: m += f'<section class="me-list"><p class="me-quote">{E(a["quote"])}</p></section>'
    m += numbered('What matters to me', a['matters'], 'matters')
    if a['approach']:
        m += '<section class="me-approach"><h2 class="big">Approach</h2><ol class="me-cards">' + ''.join(
            f'<li class="me-card" style="--t:{tilt[i % 4]}"><span class="me-card-n">{i+1:02d}</span><h3>{E(x["title"])}</h3><p>{E(x["text"])}</p></li>' for i, x in enumerate(a['approach'])) + '</ol></section>'
    if a['numbers']:
        m += '<section class="me-nums">' + ''.join(f'<p><b>{E(x["n"])}</b><span class="mono">{E(x["label"])}</span></p>' for x in a['numbers']) + '</section>'
    if a['books']:
        m += '<section class="me-list books"><h2 class="big">Books</h2><ol>' + ''.join(
            f'<li><h3>{E(x["title"])}</h3><p class="mono">{E(x["author"])}</p><p>{E(x.get("note", ""))}</p></li>' for x in a['books']) + '</ol></section>'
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
        page = page.replace('{{MAIN}}', case_main(p, nxt, DOODLE))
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

DOODLE = open('_tools/doodle.svg', encoding='utf-8').read() if os.path.exists('_tools/doodle.svg') else ''
UPNEXT_ARROW = open('_tools/upnext-arrow.svg', encoding='utf-8').read() if os.path.exists('_tools/upnext-arrow.svg') else ''

if __name__ == '__main__':
    build()
