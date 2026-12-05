# «Банк луғати» саҳифаларини lugat/terms.json дан яратади.
# Янги атама қўшиш учун фақат lugat/terms.json ни таҳрирланг — саҳифалар ўзи пайдо бўлади.
import json, os, html, shutil

SITE = 'https://bmaslahatchi.uz'
DIR = 'lugat'
terms = json.load(open(f'{DIR}/terms.json', encoding='utf-8'))
ABC = 'абвгдеёжзийклмнопрстуфхцчшъыьэюяўқғҳ'
def key(x):
    t = x['t'].lower()
    return [ABC.index(c) if c in ABC else 100 + ord(c) for c in t]
terms.sort(key=key)
by = {x['slug']: x for x in terms}
e = lambda s: html.escape(str(s or ''), quote=True)

UI = '''<script>
var LX = { cyr:{ g:'Банк луғати', h:'Бош саҳифа', s:'Атамани қидиринг…', all:'Ҳаммаси', rel:'Боғлиқ атамалар', ex:'Мисол', back:'← Барча атамалар', none:'Ҳеч нарса топилмади', lead:'Банк, кредит, омонат ва бизнес молиясидаги атамалар — оддий тилда.', note:'' },
  ru:{ g:'Банковский словарь', h:'Главная', s:'Поиск термина…', all:'Все', rel:'Связанные термины', ex:'Пример', back:'← Все термины', none:'Ничего не найдено', lead:'Термины банка, кредита, вкладов и финансов бизнеса — простым языком.', note:'Объяснения пока на узбекском языке.' },
  en:{ g:'Banking glossary', h:'Home', s:'Search a term…', all:'All', rel:'Related terms', ex:'Example', back:'← All terms', none:'Nothing found', lead:'Banking, credit, deposit and business finance terms in plain language.', note:'Explanations are in Uzbek for now.' } };
function lx(k){ var l = BM.lang(), v = (LX[l === 'lat' ? 'cyr' : l] || LX.cyr)[k]; return l === 'lat' ? BM.toLat(v) : v; }
var ORIG = {};
function ui(){ document.querySelectorAll('[data-t]').forEach(function(el){ el.textContent = BM.t(el.getAttribute('data-t')); });
  document.querySelectorAll('[data-x]').forEach(function(el){ var k = el.getAttribute('data-x'); if (el.tagName === 'INPUT') el.placeholder = lx(k); else el.textContent = lx(k); });
  document.querySelectorAll('[data-tx]').forEach(function(el, i){ if (!(i in ORIG)) ORIG[i] = el.innerHTML; el.innerHTML = BM.latHtml(ORIG[i]); });
  var n = document.getElementById('note'); if (n){ n.hidden = !lx('note'); n.textContent = lx('note'); }
  var l = BM.lang(); document.documentElement.lang = { cyr:'uz-Cyrl', lat:'uz-Latn', ru:'ru', en:'en' }[l] || 'uz';
  document.querySelectorAll('[data-lang]').forEach(function(b){ b.setAttribute('aria-pressed', String(b.getAttribute('data-lang') === l)); }); }
document.querySelectorAll('[data-lang]').forEach(function(b){ b.addEventListener('click', function(){ BM.setLang(b.getAttribute('data-lang')); ui(); if (window.onLang) onLang(); }); });
</script>'''

CSS = '''<style>
.lg-search{ width:100%; min-height:50px; border:1.5px solid #E2D8C3; border-radius:14px; padding:0 16px; font:500 17px inherit; font-family:inherit; margin:6px 0 14px; background:#fff; }
.lg-letter{ font-size:22px; font-weight:800; color:#0E2A5C; margin:22px 0 8px; }
.lg-list{ display:grid; grid-template-columns:repeat(auto-fill, minmax(280px, 1fr)); gap:10px; }
.lg-item{ display:block; background:#fff; border:1px solid #ECE6D8; border-radius:14px; padding:14px 16px; text-decoration:none; color:#0F2346; }
.lg-item:hover{ border-color:#0E2A5C; }
.lg-item b{ display:block; font-size:17px; margin-bottom:4px; }
.lg-item span{ display:block; font-size:14px; color:#55657C; line-height:1.45; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }
.lg-term{ max-width:760px; margin:0 auto; }
.lg-tr{ color:#55657C; font-size:15px; margin:-4px 0 18px; }
.lg-def{ font-size:19px; line-height:1.7; color:#1B2B44; }
.lg-ex{ background:#FFF8E1; border:1px solid #F6DF9A; border-radius:14px; padding:14px 16px; margin:18px 0; font-size:17px; line-height:1.6; }
.lg-ex b{ display:block; margin-bottom:4px; }
.lg-rel{ display:flex; flex-wrap:wrap; gap:8px; margin:8px 0 22px; }
.lg-rel a{ background:#F3ECDC; color:#0E2A5C; border-radius:999px; padding:8px 14px; font-weight:600; text-decoration:none; font-size:15px; }
.lg-note{ color:#8A5A00; font-size:14px; }
.crumbs.wide{ max-width:none; margin-left:0 !important; }
.lg-term .lg-sub{ display:inline-flex; align-items:center; min-height:46px; padding:0 20px; border-radius:13px; background:#8A6420; color:#fff; font-weight:700; text-decoration:none; margin:6px 0 4px; }
</style>'''

def head(title, desc, url):
    return f'''<!doctype html>
<html lang="uz-Cyrl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/bankchivoy.webp">
<meta property="og:url" content="{e(url)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="bmaslahatchi.uz">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0E2A5C">
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="/icon-180.png?v=2">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/news.css">
{CSS}
'''

TOP = '''</head>
<body class="pg">
<header class="top"><div class="wrap bar">
  <a class="brand" href="/"><svg width="38" height="38" viewBox="0 0 40 40" aria-hidden="true"><rect x="3" y="22" width="9" height="15" rx="3" fill="#1C3F7A"/><rect x="15.5" y="13" width="9" height="24" rx="3" fill="#8A6420"/><rect x="28" y="4" width="9" height="33" rx="3" fill="#E6C47A"/></svg><span><b>bmaslahatchi.uz</b><small data-t="brandTag"></small></span></a>
  <div class="langs" role="group" aria-label="Тил / Language"><button type="button" data-lang="cyr">Ўзб</button><button type="button" data-lang="lat">O'zb</button><button type="button" data-lang="ru">Рус</button><button type="button" data-lang="en">Eng</button></div>
  <a class="tg" href="https://t.me/bankchimaslahati" target="_blank" rel="noopener" data-t="channel"></a>
</div></header>
<main class="wrap">
'''
BOTTOM = '''</main>
<footer><div class="wrap"><span>© 2026 bmaslahatchi.uz</span><a href="/privacy.html" data-t="privacy"></a></div></footer>
<script src="/assets/news.js"></script>
''' + UI + '''
%s
<script>ui();</script>
<script src="/assets/stat.js" defer></script>
<script src="/assets/nav.js?v=1" defer></script>
<script src="/assets/newyear.js?v=4" defer></script>
</body>
</html>
'''

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>\n'

# эски атама саҳифаларини тозалаш (terms.json ва index.html дан бошқа ҳаммаси)
for n in os.listdir(DIR):
    p = os.path.join(DIR, n)
    if os.path.isdir(p): shutil.rmtree(p)

# --- атама саҳифалари
for x in terms:
    url = f'{SITE}/lugat/{x["slug"]}/'
    desc = x['d'][:155]
    rel = [by[s] for s in x.get('see', []) if s in by]
    body = f'''<nav class="crumbs" aria-label="breadcrumb"><a href="/" data-x="h"></a><span aria-hidden="true">›</span><a href="/lugat/" data-x="g"></a></nav>
<article class="lg-term">
<h1 class="pt" data-tx>{e(x["t"])}</h1>
<p class="lg-tr">Рус: <b>{e(x.get("ru"))}</b> · Eng: <b>{e(x.get("en"))}</b></p>
<p class="lg-note" id="note" hidden></p>
<p class="lg-def" data-tx>{e(x["d"])}</p>
''' + (f'<div class="lg-ex"><b data-x="ex"></b><span data-tx>{e(x["ex"])}</span></div>\n' if x.get('ex') else '') + \
    (f'<h2 data-x="rel" style="font-size:20px;margin:24px 0 6px"></h2><div class="lg-rel" data-tx>' + ''.join(f'<a href="/lugat/{r["slug"]}/">{e(r["t"])}</a>' for r in rel) + '</div>\n' if rel else '') + \
    '''<a class="lg-sub" href="https://t.me/bankchimaslahati" target="_blank" rel="noopener" data-t="channel"></a>
<p><a class="back" href="/lugat/" data-x="back"></a></p>
</article>
'''
    schema = ld({'@context': 'https://schema.org', '@graph': [
        {'@type': 'DefinedTerm', 'name': x['t'], 'alternateName': [v for v in (x.get('ru'), x.get('en')) if v], 'description': x['d'], 'url': url,
         'inDefinedTermSet': {'@type': 'DefinedTermSet', 'name': 'Банк луғати', 'url': SITE + '/lugat/'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Бош саҳифа', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Банк луғати', 'item': SITE + '/lugat/'},
            {'@type': 'ListItem', 'position': 3, 'name': x['t'], 'item': url}]}]})
    os.makedirs(f'{DIR}/{x["slug"]}', exist_ok=True)
    with open(f'{DIR}/{x["slug"]}/index.html', 'w', encoding='utf-8') as f:
        f.write(head(f'{x["t"]} нима? — Банк луғати | bmaslahatchi.uz', desc, url) + schema + TOP + body + BOTTOM % '')

# --- луғат бош саҳифаси
cats = []
for x in terms:
    if x['cat'] not in cats: cats.append(x['cat'])
groups = {}
for x in terms: groups.setdefault(x['t'][0].upper(), []).append(x)
lst = ''.join(f'<div class="lg-grp"><div class="lg-letter" data-tx>{e(L)}</div><div class="lg-list">' +
              ''.join(f'<a class="lg-item" href="/lugat/{x["slug"]}/" data-cat="{e(x["cat"])}" data-q="{e((x["t"] + " " + (x.get("ru") or "") + " " + (x.get("en") or "")).lower())}"><b data-tx>{e(x["t"])}</b><span data-tx>{e(x["d"])}</span></a>' for x in g) +
              '</div></div>' for L, g in groups.items())
chips = '<button type="button" data-c="" aria-pressed="true" data-x="all"></button>' + ''.join(f'<button type="button" data-c="{e(c)}" aria-pressed="false" data-tx>{e(c)}</button>' for c in cats)
body = f'''<nav class="crumbs wide" aria-label="breadcrumb"><a href="/" data-x="h"></a><span aria-hidden="true">›</span><span data-x="g"></span></nav>
<h1 class="pt" data-x="g"></h1>
<p class="lead" data-x="lead"></p>
<p class="lg-note" id="note" hidden></p>
<input class="lg-search" id="q" type="search" data-x="s" autocomplete="off">
<div class="chips" id="cats" role="group">{chips}</div>
<div id="list">{lst}</div>
<p class="nmsg" id="none" hidden data-x="none"></p>
'''
script = '''<script>
(function(){ var cur = '';
function filt(){ var q = (document.getElementById('q').value || '').toLowerCase().trim(), any = false;
  document.querySelectorAll('.lg-grp').forEach(function(g){ var vis = 0;
    g.querySelectorAll('.lg-item').forEach(function(a){ var ok = (!cur || a.dataset.cat === cur) && (!q || a.dataset.q.indexOf(q) >= 0 || a.textContent.toLowerCase().indexOf(q) >= 0); a.hidden = !ok; if (ok) vis++; });
    g.hidden = !vis; if (vis) any = true; });
  document.getElementById('none').hidden = any; }
document.getElementById('q').addEventListener('input', filt);
document.getElementById('cats').addEventListener('click', function(ev){ var b = ev.target.closest('[data-c]'); if (!b) return; cur = b.dataset.c;
  document.querySelectorAll('#cats [data-c]').forEach(function(x){ x.setAttribute('aria-pressed', String(x === b)); }); filt(); });
})();
</script>'''
schema = ld({'@context': 'https://schema.org', '@type': 'DefinedTermSet', 'name': 'Банк луғати', 'url': SITE + '/lugat/',
             'hasDefinedTerm': [{'@type': 'DefinedTerm', 'name': x['t'], 'url': f'{SITE}/lugat/{x["slug"]}/'} for x in terms]})
with open(f'{DIR}/index.html', 'w', encoding='utf-8') as f:
    f.write(head('Банк луғати — кредит, омонат ва молия атамалари оддий тилда | bmaslahatchi.uz',
                 'Аннуитет, КАТМ, овердрафт, факторинг ва бошқа банк атамалари нима? Оддий тилда тушунтириш ва мисоллар.', SITE + '/lugat/') + schema + TOP + body + BOTTOM % script)
print('Луғат:', len(terms), 'та атама')
