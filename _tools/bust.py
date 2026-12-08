"""Run after editing assets/site.css or assets/site.js: stamps a content hash on their links
so browsers always fetch the new version.  Usage: python3 _tools/bust.py"""
import hashlib, re, glob, os
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
h = {f: hashlib.sha1(open(f'assets/{f}', 'rb').read()).hexdigest()[:8] for f in ('site.css', 'site.js')}
for p in glob.glob('**/*.html', recursive=True):
    s = open(p, encoding='utf-8').read()
    for f, v in h.items():
        s = re.sub(rf'(assets/{re.escape(f)})(\?v=\w+)?"', rf'\1?v={v}"', s)
    open(p, 'w', encoding='utf-8').write(s)
print(h)
