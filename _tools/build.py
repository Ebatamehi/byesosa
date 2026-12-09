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
                + ''.join(f'<div class="jitem" style="--r:{i["r"]:.4f}">{media(i, pre)}</div>' for i in r['items'])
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

def cover(p, pre):
    it = p['cover']
    tags = ''.join(f'<li>{E(t)}</li>' for t in p['tags'])
    fit = 'wide' if it['r'] >= 1.2 else ('tall' if it['r'] < 0.7 else 'mid')
    status = f'<span class="cover-status mono">{E(p["status"])}</span>' if p.get('status') else ''
    return (f'<a class="cover" href="{pre}work/{p["slug"]}/index.html" style="{skin_style(p)}">'
            f'<div class="cover-frame {fit}">{media(it, pre, "media real cover-media", f"aspect-ratio:{it["r"]:.4f}")}</div>'
            f'<div class="cover-meta"><h3 class="cover-name">{title_html(p)}</h3>'
            f'<ul class="cover-tags mono">{tags}</ul>{status}</div></a>')

def covers(ps, pre):
    return '<div class="covers">' + ''.join(cover(p, pre) for p in ps) + '</div>'

def build():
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
    new = '<!--covers-->' + covers([p for p in ps if p['featured']], './') + '<!--/covers-->'
    h, n = re.subn(r'<!--covers-->.*?<!--/covers-->', lambda m: new, h, flags=re.S)
    assert n == 1, 'homepage covers marker missing'
    open('index.html', 'w', encoding='utf-8').write(h)
    # /work/: all covers
    w = open('work/index.html', encoding='utf-8').read()
    new = '<!--covers-->' + covers(ps, '../') + '<!--/covers-->'
    w, n = re.subn(r'<!--covers-->.*?<!--/covers-->', lambda m: new, w, flags=re.S)
    assert n == 1, '/work/ covers marker missing'
    open('work/index.html', 'w', encoding='utf-8').write(w)
    subprocess.run(['python3', '_tools/bust.py'], check=True, stdout=subprocess.DEVNULL)
    print('built', len(ps), 'projects')

DOODLE = open('_tools/doodle.svg', encoding='utf-8').read() if os.path.exists('_tools/doodle.svg') else ''
UPNEXT_ARROW = open('_tools/upnext-arrow.svg', encoding='utf-8').read() if os.path.exists('_tools/upnext-arrow.svg') else ''

if __name__ == '__main__':
    build()
