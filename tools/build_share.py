# Ҳар бир мақола учун /m/<id>/ улашиш саҳифаси ва sitemap.xml ни яратади.
# GitHub Actions ҳар соатда ишга туширади. Қўлда ўзгартириш шарт эмас.
import json, os, re, html, urllib.request, urllib.parse, datetime, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ogimg import local, meta

API = 'https://bankchi.pythonanywhere.com'
SITE = 'https://bmaslahatchi.uz'
OUT = 'm'

def get(path):
    # API баъзан секин жавоб беради — 3 марта уриниб кўрамиз
    import time
    for i in range(3):
        try:
            req = urllib.request.Request(API + path, headers={'User-Agent': 'bmaslahatchi-build'})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as ex:
            print('API хато', path, ex)
            if i == 2: raise SystemExit('API жавоб бермади — бу сафар ўтказиб юборилди')
            time.sleep(10 * (i + 1))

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

def body_of(i, a):
    """Мақола матни (HTML). Рўйхатда бўлмаса, алоҳида сўраймиз."""
    h = a.get('html')
    if not h:
        try:
            h = get(f'/api/news/{i}').get('html') or ''
        except Exception:
            h = ''
    h = re.sub(r'(?is)<(script|style|iframe|object|embed)\b.*?</\1\s*>', '', h)
    h = re.sub(r'(?i)\son\w+\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+)', '', h)
    return h

def human_date(ms):
    try:
        d = datetime.datetime.fromtimestamp(int(ms) / 1000, datetime.timezone(datetime.timedelta(hours=5)))
        return f'{d.day:02d}.{d.month:02d}.{d.year}'
    except Exception:
        return ''

HEADER = ('<header class="top"><div class="wrap bar"><a class="brand" href="/"><svg width="38" height="38" viewBox="0 0 40 40" aria-hidden="true">'
          '<rect x="3" y="22" width="9" height="15" rx="3" fill="#1C3F7A"/><rect x="15.5" y="13" width="9" height="24" rx="3" fill="#8A6420"/>'
          '<rect x="28" y="4" width="9" height="33" rx="3" fill="#E6C47A"/></svg><span><b>bmaslahatchi.uz</b><small>Шахсий молия ва банк маслаҳатлари</small></span></a>'
          '<a class="tg" href="https://t.me/bankchimaslahati" target="_blank" rel="noopener">Каналга обуна бўлинг</a></div></header>')

shutil.rmtree(OUT, ignore_errors=True)
for i, a in arts.items():
    can = f'{SITE}/m/{i}/'
    shr = can + '?v=' + (lambda n: ''.join('0123456789abcdefghijklmnopqrstuvwxyz'[n//36**k%36] for k in range(6,-1,-1)).lstrip('0') or '0')(int(a.get('updated') or a.get('created') or 0)//1000) + (re.sub(r'[^A-Za-z0-9]', '', str(a.get('image')).split('/')[-1])[-6:] if a.get('image') else '')
    live = f'{SITE}/maqola/?id={i}'
    title = a.get('title') or 'bmaslahatchi.uz'
    desc = (a.get('summary') or '')[:300]
    author = '' if a.get('type') == 'news' else (a.get('author') or '').strip()
    ogdesc = (('✍️ ' + author + '. ') if author else '') + desc
    stxt = ('📰 ' if a.get('type') == 'news' else '📘 ') + title + '\n\n' + (('✍️ Муаллиф: ' + author + '\n\n') if author else '') + \
        ((desc + '\n\n') if desc else '') + ('📚 Барча янгиликлар → bmaslahatchi.uz/yangiliklar/' if a.get('type') == 'news' else '📚 Яна кўплаб мақолалар → bmaslahatchi.uz/maqolalar/') + \
        '\n📲 Telegram: @bankchimaslahati'
    src = urllib.parse.urljoin(SITE + '/', a['image']) if a.get('image') else None
    img, iw, ih = local(src, (SITE + '/og-site.jpg', 1200, 630))
    is_news = a.get('type') == 'news'
    body = body_of(i, a)
    pub = iso(a.get('created')); mod = iso(a.get('updated') or a.get('created'))
    sec_url, sec_name = ('/yangiliklar/', 'Янгиликлар') if is_news else ('/maqolalar/', 'Мақолалар')
    ld = {'@context': 'https://schema.org', '@type': 'NewsArticle' if is_news else 'Article', 'headline': title[:110],
          'description': desc or None, 'image': [img], 'datePublished': pub, 'dateModified': mod, 'inLanguage': 'uz-Cyrl',
          'mainEntityOfPage': can, 'author': {'@type': 'Organization' if is_news else 'Person', 'name': 'Банкчи маслаҳатчи' if is_news else (a.get('author') or 'Банкчивой')},
          'publisher': {'@type': 'Organization', 'name': 'Банкчи маслаҳатчи', 'logo': {'@type': 'ImageObject', 'url': SITE + '/icon-512.png'}}}
    ld = {k: v for k, v in ld.items() if v}
    page = f'''<!doctype html><html lang="uz-Cyrl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} — bmaslahatchi.uz</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(can)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="bmaslahatchi.uz">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(ogdesc[:300])}">
{meta(e(img), iw, ih)}
<meta property="og:url" content="{e(can)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0E2A5C">
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="/icon-180.png?v=2">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/news.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head><body class="pg">
{HEADER}
<main class="wrap"><article class="art">
<p><a class="back" href="{sec_url}">← {sec_name}</a></p>
<h1 class="pt">{e(title)}</h1>
{f'<p class="alead">{e(desc)}</p>' if desc else ''}
<div class="meta">{f'<span><b>Муаллиф:</b> {e(author)}</span>' if author else ''}<span>{e(human_date(a.get('created')))}</span></div>
{f'<figure class="hero-img" style="margin:0 0 20px"><img src="{e(img)}" alt="{e(title)}"></figure>' if a.get('image') else ''}
<div class="txt">{body}</div>
<div class="share"><a href="https://t.me/share/url?url={urllib.parse.quote(shr)}&text={urllib.parse.quote(stxt)}" target="_blank" rel="noopener">Telegram'да улашиш</a> <a href="https://www.linkedin.com/sharing/share-offsite/?url={urllib.parse.quote(shr)}" target="_blank" rel="noopener">LinkedIn</a>
<a href="{e(live)}">Бошқа тилларда ўқиш</a></div>
<div class="share"><a class="sub" href="https://t.me/bankchimaslahati" target="_blank" rel="noopener">Каналга обуна бўлинг</a></div>
</article></main>
<footer><div class="wrap"><span>© {datetime.date.today().year} bmaslahatchi.uz</span><a href="/privacy.html">Махфийлик сиёсати</a></div></footer>
<script src="/assets/nav.js?v=5" defer></script>
<script src="/assets/newyear.js?v=6" defer></script>
</body></html>
'''
    os.makedirs(f'{OUT}/{i}', exist_ok=True)
    with open(f'{OUT}/{i}/index.html', 'w', encoding='utf-8') as f: f.write(page)

static = [('/', '1.0', 'daily'), ('/yangiliklar/', '0.9', 'hourly'), ('/maqolalar/', '0.9', 'daily'), ('/stavkalar/', '0.8', 'daily'), ('/banklar/', '0.8', 'weekly'), ('/faktoring/', '0.7', 'monthly'), ('/haqida/', '0.6', 'monthly'), ('/ipoteka/', '0.7', 'monthly'), ('/biznes/', '0.7', 'monthly'),
          ('/hisoblagich/', '0.7', 'monthly'), ('/omonat-hisoblagich/', '0.8', 'monthly'), ('/valyuta/', '0.8', 'daily'), ('/reyting/', '0.9', 'daily'), ('/nobank/', '0.7', 'monthly'), ('/biznes-reja/', '0.8', 'monthly'), ('/nobank/mmt/', '0.7', 'monthly'), ('/skoring/', '0.7', 'monthly'), ('/privacy.html', '0.2', 'yearly')]
rows = [f'  <url><loc>{SITE}{u}</loc><changefreq>{c}</changefreq><priority>{p}</priority></url>' for u, p, c in static]
# ?lang= вариантлари sitemap'га қўшилмайди: улар canonical орқали асосий саҳифага боғланган
if os.path.exists('banklar/banks.json'):
    for b in json.load(open('banklar/banks.json', encoding='utf-8')).get('banks', []):
        if os.path.exists(f"banklar/{b['id']}/index.html"):
            rows.append(f'  <url><loc>{SITE}/banklar/{e(b["id"])}/</loc><changefreq>weekly</changefreq><priority>0.7</priority></url>')
rows.append(f'  <url><loc>{SITE}/faktlar/</loc><changefreq>weekly</changefreq><priority>0.6</priority></url>')
rows.append(f'  <url><loc>{SITE}/vakansiyalar/</loc><changefreq>daily</changefreq><priority>0.7</priority></url>')
if os.path.exists('lugat/terms.json'):
    rows.append(f'  <url><loc>{SITE}/lugat/</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>')
    for t in json.load(open('lugat/terms.json', encoding='utf-8')):
        rows.append(f'  <url><loc>{SITE}/lugat/{e(t["slug"])}/</loc><changefreq>monthly</changefreq><priority>0.6</priority></url>')
for i, a in sorted(arts.items(), key=lambda x: -int(x[1].get('created') or 0)):
    lm = iso(a.get('updated') or a.get('created'))
    rows.append(f'  <url><loc>{e(SITE)}/m/{e(i)}/</loc>' + (f'<lastmod>{lm}</lastmod>' if lm else '') + '</url>')
with open('sitemap.xml', 'w', encoding='utf-8') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(rows) + '\n</urlset>\n')
print('Тайёр:', len(arts), 'та мақола')
