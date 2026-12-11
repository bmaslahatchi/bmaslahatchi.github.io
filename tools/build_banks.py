"""Ҳар бир банк учун /banklar/<id>/ статик саҳифа ясайди (Google учун).

Манбалар: banklar/banks.json (Марказий банк рўйхати) ва /api/rates (банкларнинг расмий сайтларидан олинган таклифлар).
API ишламаса, таклифларсиз саҳифалар ёзилади ёки мавжудлари ўзгармайди.
"""
import datetime
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = 'https://bankchi.pythonanywhere.com/api/rates'
SITE = 'https://bmaslahatchi.uz'
CYR = {'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'ғ': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo', 'ж': 'j', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k',
       'қ': 'q', 'л': 'l', 'м': 'm', 'н': 'n', 'о': 'o', 'ў': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u', 'ф': 'f', 'х': 'x',
       'ҳ': 'h', 'ц': 's', 'ч': 'ch', 'ш': 'sh', 'ъ': '', 'ы': 'i', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya'}
COL = ['#0E2A5C', '#8A6420', '#0E7C86', '#7A3FB8', '#C2410C', '#0F2346', '#B4237A', '#3B6D11']


def e(v):
    return html.escape(str(v if v is not None else ''), quote=True)


def norm(s):
    s = ''.join(CYR.get(c, c) for c in str(s or '').lower())
    s = re.sub(r'[^a-z0-9]', '', s)
    s = re.sub(r'(atib|atb|aj|aitb|jsc)$', '', s)
    return re.sub(r'(banki|bank)', '', s)


def bank_of(name, banks):
    key = norm(name)
    if not key:
        return None
    for b in banks:
        if key in b['a'] or norm(b['l']) == key:
            return b
    for b in banks:
        if any(len(a) >= 4 and key.startswith(a) for a in b['a']):
            return b
    return None


def col(b):
    h = 0
    for ch in b['id']:
        h = (h * 31 + ord(ch)) % 997
    return COL[h % len(COL)]


def pct(x):
    if x.get('rate_text'):
        return x['rate_text']
    r = x.get('rate')
    return '' if r is None else f"{round(float(r), 2):g}%"


def money(v, cur):
    try:
        s = f"{float(v):,.0f}".replace(',', ' ')
    except (TypeError, ValueError):
        return ''
    return s + (' $' if cur == 'USD' else ' €' if cur == 'EUR' else ' сўм')


def card(x, i, kind, cur='UZS'):
    lng = ' lng' if len(pct(x)) > 10 else ''
    if kind == 'cr':
        title = x.get('product') or x.get('name') or ''
        sub = ('Юридик шахслар' if x.get('kind') == 'yuridik' else 'Жисмоний шахслар') + (f" · «{x['name']}»" if x.get('name') and x.get('product') else '')
        color = 'b'
        details = []
        extra = x.get('cond')
    else:
        title = f"«{x.get('name') or ''}»"
        sub = cur if cur and cur != 'UZS' else ''
        color = 'g'
        details = []
        if x.get('months'):
            details.append(f"Муддат: {x['months']} ой")
        elif x.get('term') and x['term'] != '—':
            details.append(x['term'])
        if x.get('min') not in (None, ''):
            details.append('Минимал: ' + money(x['min'], cur))
        if x.get('topup') and x['topup'] != '—':
            details.append('Тўлдириш: ' + x['topup'])
        extra = x.get('note')
    out = f'<div class="rcard{"" if i else " top"}"><span class="n">{i + 1}</span><span class="t"><b>{e(title)}</b>'
    out += (f'<span>{e(sub)}</span>' if sub else '') + f'</span><span class="r {color}{lng}">{e(pct(x))}</span>'
    if details:
        out += '<div class="d">' + ''.join(f'<span>{e(d)}</span>' for d in details) + '</div>'
    if extra:
        out += f'<p class="x">{e(extra)}</p>'
    if x.get('date'):
        out += f'<p class="x">{e(x["date"])} ҳолатига</p>'
    return out + '</div>'


WARN = {}
MBR = {}


def page(b, o, header, updated):
    url = f"{SITE}/banklar/{b['id']}/"
    n = o['n']
    best_dep = o['dep'][0] if o['dep'] else None
    best_cr = o['cr'][0] if o['cr'] else None
    bits = []
    if best_dep:
        bits.append(f"омонатлар {pct(best_dep)} гача")
    if best_cr:
        bits.append(f"кредитлар {pct(best_cr)} дан")
    desc = f"{b['n']} ({b['l']}): " + (', '.join(bits) + f'. Жами {n} та таклиф, ' if bits else '') + 'расмий сайт ва шартлар. Манба ва сана кўрсатилган.'
    title = f"{b['n']} — омонат ва кредит ставкалари | bmaslahatchi.uz"
    secs = ''
    if o['dep']:
        secs += '<section class="bsec"><h2>Сўмда омонатлар</h2><div class="rlist">' + ''.join(card(x, i, 'dep') for i, x in enumerate(o['dep'])) + '</div></section>'
    if o['val']:
        secs += '<section class="bsec"><h2>Валютада омонатлар</h2><div class="rlist">' + ''.join(card(x, i, 'val', x.get('cur')) for i, x in enumerate(o['val'])) + '</div></section>'
    if o['cr']:
        secs += '<section class="bsec"><h2>Кредитлар</h2><div class="rlist">' + ''.join(card(x, i, 'cr') for i, x in enumerate(o['cr'])) + '</div></section>'
    if o.get('mb'):
        secs += ('<section class="bsec"><h2>Марказий банк маълумоти: ўртача ставкалар</h2><div class="rlist">' + ''.join(card(x, i, 'cr') for i, x in enumerate(o['mb'])) +
                 '</div><p class="rnote">ℹ️ Бу Марказий банк эълон қилган, амалда берилган кредитлар бўйича ўртача фоиз (охирги 10 иш куни). Аниқ таклифни банкдан сўранг.</p></section>')
    if not n:
        secs = '<p class="rnote">ℹ️ Бу банк таклифлари ҳали жадвалимизга киритилмаган. Шартларни банкнинг расмий сайтида кўринг.</p>'
    summ = ''
    if n:
        cells = []
        if best_dep:
            cells.append(f'<div><span>Энг юқори омонат</span><b class="g">{e(pct(best_dep))}</b></div>')
        if best_cr:
            cells.append(f'<div><span>Энг арзон кредит</span><b class="b">{e(pct(best_cr))}</b></div>')
        cells.append(f'<div><span>Жами таклифлар</span><b>{n}</b></div>')
        summ = '<div class="bsum">' + ''.join(cells) + '</div>'
    site = f'<a href="{e(b["site"])}" target="_blank" rel="noopener nofollow">Расмий сайт →</a>' if b.get('site') else ''
    sysb = '<span>⭐ Тизимли аҳамиятга молик банк</span>' if b.get('sys') else ''
    ini = re.sub(r'[^A-Za-z0-9]', '', b['l'])[:2].upper()
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'BankOrCreditUnion', 'name': b['n'], 'alternateName': b['l'], 'url': b.get('site') or url},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Бош саҳифа', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Банклар каталоги', 'item': SITE + '/banklar/'},
            {'@type': 'ListItem', 'position': 3, 'name': b['n'], 'item': url}]}]}
    return f'''<!doctype html>
<html lang="uz-Cyrl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc[:300])}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc[:300])}">
<meta property="og:image" content="{SITE}/bankchivoy.webp">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Банкчи маслаҳатчи">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0E2A5C">
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="/icon-180.png?v=2">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/news.css">
<style>
.bav{{ width:64px; height:64px; border-radius:18px; display:grid; place-items:center; color:#fff; font-weight:800; font-size:24px; }}
.bhead{{ display:grid; grid-template-columns:64px minmax(0,1fr); gap:6px 16px; align-items:center; margin:8px 0 18px; }}
.bhead h1.pt{{ margin:0; }}
.bl{{ display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-top:6px; }}
.bl a{{ display:inline-flex; align-items:center; min-height:44px; padding:0 14px; border-radius:12px; background:#0E2A5C; color:#fff; font-weight:700; text-decoration:none; font-size:14px; }}
.bl span{{ font-size:13px; background:#FFF4D6; color:#7A5600; border-radius:8px; padding:4px 10px; }}
.bsec{{ margin:22px 0 0; }} .bsec h2{{ font-size:20px; margin:0 0 10px; }}
.bsum{{ display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:10px; margin:0 0 6px; }}
.bsum div{{ background:#fff; border:1px solid #ECE6D8; border-radius:16px; padding:12px 14px; }}
.bsum span{{ display:block; font-size:13px; color:#55657C; }}
.bsum b{{ font-size:22px; font-variant-numeric:tabular-nums; }} .bsum b.g{{ color:#1E8E3E; }} .bsum b.b{{ color:#0E2A5C; }}
.bsrc{{ font-size:13px; color:#55657C; margin:20px 0 0; }}
.more{{ display:flex; flex-wrap:wrap; gap:10px; margin:18px 0 0; }}
.more a{{ font-weight:700; color:#0E2A5C; }}
</style>
</head>
<body class="pg">
{header}
<main class="wrap">
<a class="back" href="/banklar/">← Банклар каталоги</a>
<div class="bhead"><span class="bav" style="background:{col(b)}" aria-hidden="true">{e(ini)}</span><div><h1 class="pt">{e(b['n'])}</h1><div class="bl">{site}{sysb}</div></div></div>
{('<p style="background:#FFF6E0;border:1px solid #E6C47A;border-radius:14px;padding:12px 14px;color:#7A4A00;font-weight:600;margin:14px 0">' + e(WARN[b['id']]) + '</p>') if b['id'] in WARN else ''}{MBR.get(b['id'], '')}{summ}{secs}
<div class="more"><a href="/stavkalar/">Барча банклар ставкаларини солиштириш →</a><a href="/omonat-hisoblagich/">Омонат ҳисоблагичи →</a><a href="/hisoblagich/">Кредит ҳисоблагичи →</a></div>
<p class="bsrc">Манба: банклар рўйхати — Марказий банк (cbu.uz){', ' + e(updated) if updated else ''}; таклифлар — банкларнинг расмий сайтлари («Bankchi Tanlov» жадвали). Шартларни банк билан аниқлаштиринг. Бу саҳифа банкка тегишли эмас.</p>
<a class="rcta" href="https://t.me/BankchiTanlovBot" target="_blank" rel="noopener">Telegram ботда солиштириш →</a>
</main>
<footer><div class="wrap"><span>© 2026 bmaslahatchi.uz · Банкчи маслаҳатчи</span><a href="/privacy.html">Махфийлик сиёсати</a></div></footer>
<script src="/assets/nav.js?v=1" defer></script>
<script src="/assets/newyear.js?v=5" defer></script>
</body>
</html>
'''


def main():
    meta = json.loads((ROOT / 'banklar' / 'banks.json').read_text(encoding='utf-8'))
    banks = meta.get('banks') or []
    rates = None
    try:
        req = urllib.request.Request(API, headers={'User-Agent': 'bmaslahatchi-build'})
        with urllib.request.urlopen(req, timeout=30) as r:
            rates = json.load(r)
    except Exception as err:
        print('Ставкалар олинмади:', err)
    if rates is None and any((ROOT / 'banklar' / b['id'] / 'index.html').exists() for b in banks):
        print('Мавжуд саҳифалар ўзгармайди')
        return 0
    src = (ROOT / 'haqida' / 'index.html').read_text(encoding='utf-8')
    header = re.search(r'<header class="top">.*?</div></header>', src, re.S).group(0)
    header = re.sub(r'<div class="langs".*?</div>', '', header, flags=re.S)
    header = header.replace('data-t="channel"></a>', '>Каналга обуна бўлинг</a>')
    header = header.replace('<small data-t="brandTag"></small>', '<small>Шахсий молия ва банк маслаҳатлари</small>')
    try:
        nd = json.loads((ROOT / 'data' / 'eslatma.json').read_text(encoding='utf-8'))
        if datetime.date.today().isoformat() < nd.get('until', '0'):
            for k, v in (nd.get('cr') or {}).items():
                bb = bank_of(k, banks)
                if bb:
                    WARN[bb['id']] = v['cyr']
    except Exception as err:
        print('Эслатмалар ўқилмади:', err)
    UZM = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr']

    def dkey(t):
        m = re.match(r'(\d+)-(\w+) (\d{4})', str(t or ''))
        return (int(m.group(3)), UZM.index(m.group(2)) + 1 if m.group(2) in UZM else 0, int(m.group(1))) if m else (0, 0, 0)
    local = None
    try:
        local = json.loads((ROOT / 'data' / 'mb-avg.json').read_text(encoding='utf-8'))
    except Exception:
        pass
    api_mb_date = max((dkey(x.get('date')) for x in (rates or {}).get('credits') or [] if x.get('mb')), default=(0, 0, 0))
    use_local = bool(local) and dkey(local.get('date')) >= api_mb_date
    try:
        R = json.loads((ROOT / 'data' / 'mb-reyting.json').read_text(encoding='utf-8'))
        acc = {}
        for g in R['segments']:
            for i, (bid, _) in enumerate(g['top']):
                acc.setdefault(bid, []).append(f'{g["name"]}: {i + 1}-ўрин ({g["banks"]} та банк орасида)')
            for d, bid, _ in g['dirs']:
                acc.setdefault(bid, []).append(f'{g["name"]} — «{d}» йўналишида 1-ўрин')
        for bid, items in acc.items():
            MBR[bid] = ('<div style="background:#fff;border:1px solid #E6C47A;border-radius:14px;padding:12px 14px;margin:14px 0">'
                        '<b style="color:#0E2A5C">🏅 Марказий банкнинг молиявий оммабоплик бўйича пилот рейтинги</b>'
                        '<ul style="margin:6px 0 4px;padding-left:20px;line-height:1.55">' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul>'
                        f'<small style="color:#6B7689">{e(R["asof"])} ҳолатига. Кредит рейтинги эмас. <a href="/reyting/#mb">Батафсил →</a></small></div>')
    except Exception as err:
        print('МБ рейтинги ўқилмади:', err)
    for b in banks:
        o = {'dep': [], 'val': [], 'cr': [], 'mb': []}
        if rates:
            for key, lst in (('deposits', 'dep'), ('valyuta', 'val'), ('credits', 'cr')):
                for x in rates.get(key) or []:
                    if bank_of(x.get('bank'), banks) is b:
                        if lst == 'cr' and x.get('mb') and use_local:
                            continue
                        o['mb' if lst == 'cr' and x.get('mb') else lst].append(x)
        if use_local:
            o['mb'] = [x for x in local['items'] if x['bank_id'] == b['id']]
        num = lambda x: float(x.get('rate') or 0)
        o['dep'].sort(key=num, reverse=True)
        o['val'].sort(key=num, reverse=True)
        o['cr'].sort(key=num)
        o['mb'].sort(key=num)
        o['n'] = len(o['dep']) + len(o['val']) + len(o['cr']) + len(o['mb'])
        d = ROOT / 'banklar' / b['id']
        d.mkdir(exist_ok=True)
        new = page(b, o, header, meta.get('updated'))
        f = d / 'index.html'
        if not f.exists() or f.read_text(encoding='utf-8') != new:
            f.write_text(new, encoding='utf-8')
    print('Банк саҳифалари тайёр:', len(banks))
    return 0


if __name__ == '__main__':
    sys.exit(main())
