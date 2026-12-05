# Ҳар бир мақола учун /m/<id>/ улашиш саҳифаси ва sitemap.xml ни яратади.
# GitHub Actions ҳар соатда ишга туширади. Қўлда ўзгартириш шарт эмас.
import json, os, html, urllib.request, urllib.parse, datetime, shutil

API = 'https://bankchi.pythonanywhere.com'
SITE = 'https://bmaslahatchi.uz'
OUT = 'm'

def get(path):
    req = urllib.request.Request(API + path, headers={'User-Agent': 'bmaslahatchi-build'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def items_of(d):
    if isinstance(d, list): return d
    return d.get('items') or d.get('news') or []

arts = {}
for kind in ('news', 'article'):
    off = 0
    while off < 2000:
        part = items_of(get(f'/api/news?type={kind}&limit=50&offset={off}'))
        if not part: break
        for a in part:
            if a.get('id') is not None: arts[a['id']] = a
        off += len(part)

if not arts:
    raise SystemExit('API бўш жавоб берди — ҳеч нарса ўзгартирилмади')

def iso(ms):
    try: return datetime.datetime.fromtimestamp(int(ms) / 1000, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    except Exception: return None

e = lambda s: html.escape(str(s or ''), quote=True)
shutil.rmtree(OUT, ignore_errors=True)
for i, a in arts.items():
    url = f'{SITE}/maqola/?id={i}'
    title = a.get('title') or 'bmaslahatchi.uz'
    desc = (a.get('summary') or '')[:300]
    img = urllib.parse.urljoin(SITE + '/', a['image']) if a.get('image') else SITE + '/bankchivoy.webp'
    page = f'''<!doctype html><html lang="uz-Cyrl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} — bmaslahatchi.uz</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="bmaslahatchi.uz">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{e(img)}">
<meta property="og:url" content="{e(SITE)}/m/{e(i)}/">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="noindex,follow">
<script>location.replace({json.dumps(url)});</script>
</head><body><p><a href="{e(url)}">{e(title)}</a></p></body></html>
'''
    os.makedirs(f'{OUT}/{i}', exist_ok=True)
    with open(f'{OUT}/{i}/index.html', 'w', encoding='utf-8') as f: f.write(page)

static = [('/', '1.0', 'daily'), ('/yangiliklar/', '0.9', 'hourly'), ('/maqolalar/', '0.9', 'daily'), ('/stavkalar/', '0.8', 'daily'), ('/banklar/', '0.8', 'weekly'), ('/faktoring/', '0.7', 'monthly'), ('/haqida/', '0.6', 'monthly'), ('/ipoteka/', '0.7', 'monthly'), ('/biznes/', '0.7', 'monthly'),
          ('/hisoblagich/', '0.7', 'monthly'), ('/skoring/', '0.7', 'monthly'), ('/privacy.html', '0.2', 'yearly')]
rows = [f'  <url><loc>{SITE}{u}</loc><changefreq>{c}</changefreq><priority>{p}</priority></url>' for u, p, c in static]
if os.path.exists('lugat/terms.json'):
    rows.append(f'  <url><loc>{SITE}/lugat/</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>')
    for t in json.load(open('lugat/terms.json', encoding='utf-8')):
        rows.append(f'  <url><loc>{SITE}/lugat/{e(t["slug"])}/</loc><changefreq>monthly</changefreq><priority>0.6</priority></url>')
for i, a in sorted(arts.items(), key=lambda x: -int(x[1].get('created') or 0)):
    lm = iso(a.get('updated') or a.get('created'))
    rows.append(f'  <url><loc>{e(SITE)}/maqola/?id={e(i)}</loc>' + (f'<lastmod>{lm}</lastmod>' if lm else '') + '</url>')
with open('sitemap.xml', 'w', encoding='utf-8') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(rows) + '\n</urlset>\n')
print('Тайёр:', len(arts), 'та мақола')
