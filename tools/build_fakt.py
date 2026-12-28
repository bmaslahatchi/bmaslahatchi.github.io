# Ҳар бир қизиқарли факт учун улашиш саҳифалари: /f/<id>/ (ўзбекча), /f/<id>/ru/, /f/<id>/en/.
# Ҳар бир тилнинг ўз сарлавҳаси, тавсифи ва расми бор — LinkedIn/Telegram/Facebook
# инглизча ҳаволани олса, превью ҳам инглизча чиқади.
# GitHub Actions ҳар 15 дақиқада ишга туширади.
import json, os, re, html, urllib.request, urllib.parse, shutil, time, datetime, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ogimg import local, meta

API = 'https://bankchi.pythonanywhere.com'
SITE = 'https://bmaslahatchi.uz'
OUT = 'f'
TG = 'https://t.me/bankchimaslahati'

def get(path):
    for i in range(3):
        try:
            req = urllib.request.Request(API + path, headers={'User-Agent': 'bmaslahatchi-build'})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as ex:
            print('API хато', path, ex)
            if i == 2: raise SystemExit('API жавоб бермади — фактлар ўтказиб юборилди')
            time.sleep(10 * (i + 1))

facts, off = {}, 0
while off < 2000:
    d = get(f'/api/news?type=fakt&limit=50&offset={off}')
    part = d if isinstance(d, list) else (d.get('items') or [])
    if not part: break
    for a in part:
        if a.get('id') is not None: facts[a['id']] = a
    off += len(part)
    if isinstance(d, dict) and not d.get('more'): break
if not facts:
    raise SystemExit('Фактлар йўқ — ҳеч нарса ўзгартирилмади')

e = lambda s: html.escape(str(s or ''), quote=True)
q = lambda s: urllib.parse.quote(s, safe='')

def clean(h):
    h = re.sub(r'(?is)<(script|style|iframe|object|embed)\b.*?</\1\s*>', '', h or '')
    return re.sub(r'(?i)\son\w+\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+)', '', h)

def plain(h):
    t = re.sub(r'<[^>]+>', ' ', h or '')
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()

L = {
  'uz': dict(path='', html='uz-Cyrl', faktlar='/faktlar/', og='og-fakt.jpg', tease='💡 Билармидингиз?',
             more='Яна кўплаб қизиқарли фактлар', all='← Барча фактлар', share='Улашиш:', copy='Матнни нусхалаш',
             copied='Нусхаланди ✓', sub='Каналга обуна бўлинг', site='Сайт', other='Бошқа тилда:', brand='Шахсий молия ва банк маслаҳатлари'),
  'ru': dict(path='ru/', html='ru', faktlar='/faktlar/?lang=ru', og='og-fakt-ru.jpg', tease='💡 А вы знали?',
             more='Ещё больше интересных фактов', all='← Все факты', share='Поделиться:', copy='Скопировать текст',
             copied='Скопировано ✓', sub='Подписаться на канал', site='Сайт', other='На другом языке:', brand='Личные финансы и банковские советы'),
  'en': dict(path='en/', html='en', faktlar='/faktlar/?lang=en', og='og-fakt-en.jpg', tease='💡 Did you know?',
             more='Many more fun facts', all='← All facts', share='Share:', copy='Copy text',
             copied='Copied ✓', sub='Join the channel', site='Website', other='Other languages:', brand='Personal finance and banking advice'),
}
NAMES = {'uz': 'Ўзбекча', 'ru': 'Русский', 'en': 'English'}

def version(a, lang):
    if lang == 'uz':
        return a.get('title'), a.get('summary'), a.get('html')
    t = (a.get('tr') or {}).get(lang) or {}
    if t.get('title') and t.get('html'):
        return t.get('title'), t.get('summary'), t.get('html')
    return None

def share_text(lang, title, url):
    c = L[lang]
    return (f"{c['tease']}\n{title}\n\n{url}\n\n{c['more']} → {SITE}{c['faktlar']}\n"
            f"🌐 bmaslahatchi.uz\n📲 Telegram: @bankchimaslahati")

shutil.rmtree(OUT, ignore_errors=True)
count = 0
for i, a in facts.items():
    langs = {l: v for l in L if (v := version(a, l))}
    if 'uz' not in langs: continue
    urls = {l: f"{SITE}/f/{i}/{L[l]['path']}" for l in langs}
    for lang, (title, summary, body) in langs.items():
        c = L[lang]; url = urls[lang]
        title = title or 'bmaslahatchi.uz'
        body = clean(body)
        desc = (summary or plain(body))[:280]
        src = urllib.parse.urljoin(SITE + '/', a['image']) if a.get('image') else None
        img, iw, ih = local(src, (f"{SITE}/{c['og']}", 1200, 630))
        txt = share_text(lang, title, url)
        alts = ''.join(f'<link rel="alternate" hreflang="{L[l]["html"]}" href="{e(u)}">' for l, u in urls.items())
        others = ' '.join(f'<a href="{e(u)}">{NAMES[l]}</a>' for l, u in urls.items() if l != lang)
        page = f'''<!doctype html><html lang="{c['html']}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(c['tease'])} {e(title)} — bmaslahatchi.uz</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">{alts}
<meta property="og:type" content="article">
<meta property="og:site_name" content="bmaslahatchi.uz">
<meta property="og:locale" content="{ {'uz':'uz_UZ','ru':'ru_RU','en':'en_US'}[lang] }">
<meta property="og:title" content="{e(c['tease'])} {e(title)}">
<meta property="og:description" content="{e(desc)}">
{meta(e(img), iw, ih)}
<meta property="og:image:alt" content="{e(title)}">
<meta property="og:url" content="{e(url)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0E2A5C">
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="/icon-180.png?v=2">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/news.css">
<style>.fmore{{margin:26px 0 0;padding:18px 20px;border-radius:16px;background:#0E2A5C;color:#fff}}.fmore a{{color:#E6C47A;font-weight:800;text-decoration:none;font-size:18px}}.fmore p{{margin:6px 0 0;color:#C9D6EA}}.fmore p a{{font-size:inherit}}</style>
</head><body class="pg">
<header class="top"><div class="wrap bar"><a class="brand" href="/"><svg width="38" height="38" viewBox="0 0 40 40" aria-hidden="true"><rect x="3" y="22" width="9" height="15" rx="3" fill="#1C3F7A"/><rect x="15.5" y="13" width="9" height="24" rx="3" fill="#8A6420"/><rect x="28" y="4" width="9" height="33" rx="3" fill="#E6C47A"/></svg><span><b>bmaslahatchi.uz</b><small>{e(c['brand'])}</small></span></a><a class="tg" href="{TG}" target="_blank" rel="noopener">{e(c['sub'])}</a></div></header>
<main class="wrap"><article class="art">
<p><a class="back" href="{e(c['faktlar'])}">{e(c['all'])}</a></p>
<p class="alead" style="margin:0 0 6px;font-weight:700">{e(c['tease'])}</p>
<h1 class="pt">{e(title)}</h1>
{f'<figure class="hero-img" style="margin:0 0 20px"><img src="{e(img)}" alt="{e(title)}"></figure>' if a.get('image') else ''}
<div class="txt">{body}</div>
<div class="fmore"><a href="{e(c['faktlar'])}">{e(c['more'])} →</a><p>🌐 <a href="/">bmaslahatchi.uz</a> · 📲 <a href="{TG}" target="_blank" rel="noopener">@bankchimaslahati</a></p></div>
<div class="share"><span class="sl">{e(c['share'])}</span>
<a href="https://t.me/share/url?url={q(url)}&text={q(txt.replace(url + chr(10) + chr(10), ''))}" target="_blank" rel="noopener">Telegram</a>
<a class="li" data-li="{e(c["tease"] + chr(10) + title + chr(10) + chr(10) + url + chr(10) + chr(10) + "📲 Telegram: @bankchimaslahati")}" href="https://www.linkedin.com/sharing/share-offsite/?url={q(url)}" target="_blank" rel="noopener">LinkedIn</a>
<a class="fb" href="https://www.facebook.com/sharer/sharer.php?u={q(url)}" target="_blank" rel="noopener">Facebook</a>
<a class="wa" href="https://wa.me/?text={q(txt)}" target="_blank" rel="noopener">WhatsApp</a>
<button type="button" id="cp">{e(c['copy'])}</button></div>
{f'<p style="margin:16px 0 0;color:#5A6B84">{e(c["other"])} {others}</p>' if others else ''}
</article></main>
<footer><div class="wrap"><span>© {datetime.date.today().year} bmaslahatchi.uz</span><a href="/privacy.html">Privacy</a></div></footer>
<script>document.getElementById('cp').onclick=function(){{var t={json.dumps(txt, ensure_ascii=False)},b=this,ok=function(){{b.textContent={json.dumps(c['copied'], ensure_ascii=False)};}};if(navigator.clipboard)navigator.clipboard.writeText(t).then(ok,function(){{}});}};</script>
<script src="/assets/newyear.js?v=6" defer></script>
<script src="/assets/lishare.js?v=1" defer></script>
</body></html>
'''
        d = f"{OUT}/{i}/{c['path']}"
        os.makedirs(d, exist_ok=True)
        with open(d + 'index.html', 'w', encoding='utf-8') as fh: fh.write(page)
        count += 1

# sitemap.xml'га ўзбекча саҳифаларни қўшамиз (build_share.py ундан олдин ёзади)
if os.path.exists('sitemap.xml'):
    sm = open('sitemap.xml', encoding='utf-8').read()
    sm = re.sub(r'\n  <url><loc>https://bmaslahatchi\.uz/f/[^<]*</loc></url>', '', sm)
    add = ''.join(f'\n  <url><loc>{SITE}/f/{i}/</loc></url>' for i in sorted(facts, key=lambda x: -int(x)))
    sm = sm.replace('\n</urlset>', add + '\n</urlset>')
    open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print('Фактлар тайёр:', count, 'та саҳифа')
