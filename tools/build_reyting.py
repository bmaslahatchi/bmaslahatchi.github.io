"""Ойлик ставкалар рейтинги: /reyting/ саҳифасини /api/rates асосида ясайди.

Омонатлар — муддат гуруҳлари бўйича энг юқори ставкалар; кредитлар — маҳсулот бўйича энг паст ставкалар.
Бу баҳо эмас, фақат эълон қилинган ставкалар тартиби. API ишламаса, саҳифа ўзгармайди.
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
OYLAR = ['январ', 'феврал', 'март', 'апрел', 'май', 'июн', 'июл', 'август', 'сентябр', 'октябр', 'ноябр', 'декабр']


def e(v):
    return html.escape(str(v if v is not None else ''), quote=True)


def pct(x):
    if x.get('rate_text'):
        return x['rate_text']
    r = x.get('rate')
    return '' if r is None else f"{round(float(r), 2):g}%"


def months(x):
    if x.get('months'):
        try:
            return int(x['months'])
        except (TypeError, ValueError):
            pass
    t = str(x.get('term') or '').lower()
    m = re.search(r'(\d+)\s*(oy|ой|мес)', t)
    if m:
        return int(m.group(1))
    m = re.search(r'(\d+)\s*(kun|кун|дн)', t)
    if m:
        return max(1, round(int(m.group(1)) / 30))
    m = re.search(r'(\d+)\s*(yil|йил|год)', t)
    if m:
        return int(m.group(1)) * 12
    return None


def table(rows, kind):
    if not rows:
        return '<p class="rnote">Бу гуруҳда ҳозирча таклиф йўқ.</p>'
    color = 'g' if kind == 'dep' else 'b'
    head = '<tr><th>#</th><th>Банк ва маҳсулот</th><th>Ставка</th><th>Шарт</th></tr>'
    body = ''
    for i, x in enumerate(rows):
        cond = (x.get('term') if kind == 'dep' else x.get('cond')) or ''
        prod = f"«{x.get('name')}»" if x.get('name') else ''
        body += (f'<tr><td>{i + 1}</td><td><b>{e(x.get("bank"))}</b><small>{e(prod)}</small></td>'
                 f'<td class="{color}"><b>{e(pct(x))}</b></td><td class="c">{e(cond)}</td></tr>')
    return f'<div class="tw"><table class="rt"><thead>{head}</thead><tbody>{body}</tbody></table></div>'


def main():
    try:
        req = urllib.request.Request(API, headers={'User-Agent': 'bmaslahatchi-build'})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
    except Exception as err:
        print('API олинмади, рейтинг ўзгармайди:', err)
        return 0
    deps = [x for x in (data.get('deposits') or []) if x.get('rate') is not None and not x.get('restricted')]
    if not deps:
        print('Омонатлар йўқ, рейтинг ўзгармайди')
        return 0
    num = lambda x: float(x.get('rate') or 0)
    groups = [('12 ойгача', lambda m: m is not None and m <= 12), ('13–24 ой', lambda m: m is not None and 13 <= m <= 24),
              ('25 ой ва ундан кўп', lambda m: m is not None and m >= 25)]
    dep_html = ''
    for title, f in groups:
        rows = sorted([x for x in deps if f(months(x))], key=num, reverse=True)[:10]
        dep_html += f'<h3>{e(title)}</h3>' + table(rows, 'dep')
    val = sorted([x for x in (data.get('valyuta') or []) if x.get('rate') is not None], key=num, reverse=True)[:10]
    cr_html = ''
    by_prod = {}
    for x in data.get('credits') or []:
        if x.get('mb') or x.get('rate') is None or x.get('kind') == 'yuridik':
            continue
        by_prod.setdefault(x.get('product') or 'Бошқа', []).append(x)
    for prod, lst in sorted(by_prod.items(), key=lambda kv: -len(kv[1]))[:6]:
        cr_html += f'<h3>{e(prod)}</h3>' + table(sorted(lst, key=num)[:5], 'cr')
    mb_html = ''
    try:
        R = json.loads((ROOT / 'data' / 'mb-reyting.json').read_text(encoding='utf-8'))
        lnk = lambda bid, n: f'<a href="/banklar/{e(bid)}/">{e(n)}</a>'
        segs = ''
        for g in R['segments']:
            top = ''.join(f'<li><b>{i + 1}</b>{lnk(b, n)}</li>' for i, (b, n) in enumerate(g['top']))
            blk = ''.join(f'<span><small>{e(a)}</small>{e(b)}</span>' for a, b in g['blocks'])
            drs = ''.join(f'<tr><td>{e(a)}</td><td>{lnk(b, n)}</td></tr>' for a, b, n in g['dirs'])
            segs += (f'<div class="mbseg"><h3>{e(g["name"])} <small>{g["banks"]} та банк</small></h3><ol class="mbtop">{top}</ol>'
                     f'<div class="mbblk"><em>Блоклар бўйича биринчи ўрин</em>{blk}</div>'
                     f'<table class="mbdir"><tr><th>Йўналиш</th><th>Етакчи банк</th></tr>{drs}</table></div>')
        facts = ''.join(f'<div><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in R['facts'])
        mb_html = (f'<section class="rsec mb" id="mb"><span class="mbtag">Марказий банк · пилот нашр · {e(R["asof"])} ҳолатига</span>'
                   f'<h2>{e(R["title"])}</h2><p class="mbnote">⚠ {e(R["note"])}</p><div class="mbsegs">{segs}</div>'
                   f'<h3>Рақамлар нимани кўрсатди?</h3><div class="mbfacts">{facts}</div>'
                   f'<details class="mbm"><summary>Рейтинг қандай тузилган?</summary><p>{e(R["method"])}</p></details>'
                   f'<p class="rnote">Манба: {e(R["source"])}.</p></section>')
    except Exception as err:
        print('МБ рейтинги ўқилмади:', err)
    dates = sorted(d for d in (x.get('date') for x in deps) if d)
    last = dates[-1] if dates else ''
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5)))
    month = f'{OYLAR[now.month - 1].capitalize()} {now.year}'
    title = f'Энг юқори омонат ва энг паст кредит ставкалари — {month}'
    desc = f'Ўзбекистон банклари: {month} учун омонатлар бўйича энг юқори ва кредитлар бўйича энг паст эълон қилинган ставкалар. Манба ва сана кўрсатилган, ҳар куни янгиланади.'
    url = SITE + '/reyting/'
    src = (ROOT / 'haqida' / 'index.html').read_text(encoding='utf-8')
    header = re.search(r'<header class="top">.*?</div></header>', src, re.S).group(0)
    header = re.sub(r'<div class="langs".*?</div>', '', header, flags=re.S)
    header = header.replace('data-t="channel"></a>', '>Каналга обуна бўлинг</a>').replace('<small data-t="brandTag"></small>', '<small>Шахсий молия ва банк маслаҳатлари</small>')
    ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': title, 'description': desc, 'dateModified': now.isoformat(),
          'mainEntityOfPage': url, 'inLanguage': 'uz-Cyrl', 'author': {'@type': 'Organization', 'name': 'Банкчи маслаҳатчи'},
          'publisher': {'@type': 'Organization', 'name': 'Банкчи маслаҳатчи', 'logo': {'@type': 'ImageObject', 'url': SITE + '/icon-512.png'}},
          'image': [SITE + '/bankchivoy.webp']}
    page = f'''<!doctype html>
<html lang="uz-Cyrl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)} | bmaslahatchi.uz</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/bankchivoy.webp">
<meta property="og:url" content="{url}">
<meta property="og:type" content="article">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0E2A5C">
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="/icon-180.png?v=2">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/news.css">
<style>
.rsec{{ margin:26px 0 0; }} .rsec h2{{ font-size:24px; margin:0 0 6px; }} .rsec h3{{ font-size:17px; margin:18px 0 8px; color:#2E4462; }}
.tw{{ overflow-x:auto; background:#fff; border:1px solid #ECE6D8; border-radius:16px; }}
.rt{{ width:100%; border-collapse:collapse; font-size:14.5px; }} .rt small{{ display:block; color:#55657C; font-size:13px; }} .rt td.c{{ font-size:13px; color:#2E4462; }} .rt td:nth-child(3){{ min-width:64px; }}
.rt th,.rt td{{ padding:10px 12px; border-bottom:1px solid #F0E9DA; text-align:left; vertical-align:top; }}
.rt th{{ font-size:12.5px; color:#55657C; font-weight:600; background:#FBF8F1; }}
.rt td.g b{{ color:#1E8E3E; }} .rt td.b b{{ color:#0E2A5C; }} .rt tr:last-child td{{ border-bottom:0; }}
.note{{ background:#FFF4D6; color:#5C4300; border-radius:14px; padding:12px 14px; font-size:14px; margin:18px 0 0; }}
.alert{{ display:flex; flex-wrap:wrap; gap:12px; align-items:center; justify-content:space-between; background:#0E2A5C; color:#fff; border-radius:18px; padding:16px 18px; margin:22px 0 0; }}
.alert a{{ background:#E6C47A; color:#0E2A5C; font-weight:800; text-decoration:none; border-radius:12px; padding:12px 16px; }}
.mb{{ background:#fff; border:1px solid #ECE6D8; border-radius:20px; padding:22px 22px 14px; }}
.mbtag{{ display:inline-block; background:#0E2A5C; color:#F3D58A; border-radius:999px; padding:5px 12px; font-size:12.5px; font-weight:700; }}
.mb h2{{ margin:12px 0 6px; }} .mbnote{{ background:#FFF4D6; color:#5C4300; border-radius:12px; padding:10px 12px; font-size:14px; }}
.mbsegs{{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:16px; margin-top:12px; }}
.mbseg{{ border:1px solid #F0E9DA; border-radius:16px; padding:14px 16px; }} .mbseg h3{{ margin:0 0 8px; font-size:17px; }} .mbseg h3 small{{ color:#6B7689; font-weight:600; font-size:13px; }}
.mbtop{{ list-style:none; margin:0; padding:0; }} .mbtop li{{ display:flex; gap:10px; align-items:center; padding:7px 10px; border-radius:10px; margin:0 0 4px; background:#F6F1E4; }}
.mbtop li:first-child{{ background:linear-gradient(90deg,#E6C47A,#D9B25C); }} .mbtop b{{ width:18px; color:#7A5A12; }} .mbtop li:first-child b{{ color:#0E2A5C; }} .mbtop a{{ color:#0E2A5C; font-weight:700; text-decoration:none; }}
.mbblk{{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:6px; margin:10px 0; }} .mbblk em{{ grid-column:1/-1; font-style:normal; font-size:12px; color:#6B7689; font-weight:700; text-transform:uppercase; letter-spacing:.03em; }}
.mbblk span{{ border:1px solid #ECE6D8; border-radius:10px; padding:6px 8px; font-size:13px; font-weight:700; color:#0E2A5C; }} .mbblk small{{ display:block; font-weight:500; color:#6B7689; font-size:11.5px; }}
.mbdir{{ width:100%; border-collapse:collapse; font-size:13.5px; }} .mbdir th{{ text-align:left; font-size:12px; color:#6B7689; padding:4px 0; }} .mbdir td{{ padding:6px 0; border-top:1px solid #F3EEE2; }} .mbdir td:last-child{{ text-align:right; font-weight:700; }} .mbdir a{{ color:#0E2A5C; text-decoration:none; }}
.mbfacts{{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:10px; }} .mbfacts div{{ background:#F6F1E4; border-radius:14px; padding:12px 14px; }} .mbfacts b{{ display:block; font-size:22px; color:#0E2A5C; }} .mbfacts span{{ font-size:13px; color:#2E3A4D; }}
.mbm{{ margin:12px 0 0; }} .mbm summary{{ cursor:pointer; font-weight:700; color:#0E2A5C; }}
@media (max-width:760px){{ .mbsegs,.mbfacts{{ grid-template-columns:minmax(0,1fr); }} .mb{{ padding:16px 14px 10px; }} }}
</style>
</head>
<body class="pg">
{header}
<main class="wrap">
<a class="back" href="/stavkalar/">← Барча ставкалар</a>
<h1 class="pt">{e(title)}</h1>
<p class="lead">Банкларнинг расмий сайтларида эълон қилинган ставкалар тартиби. Бу банкка баҳо эмас: шартлар (минимал сумма, тўлдириш, муддатидан олдин ечиш) ҳам муҳим.</p>
<div class="alert"><span><b>Ставка ошса, хабар олинг.</b> Telegram ботимиз ҳар куни текшириб, сизга ёзади.</span><a href="https://t.me/BankchiTanlovBot" target="_blank" rel="noopener">Ботда обуна бўлиш →</a></div>
{mb_html}
<section class="rsec"><h2>Сўмдаги омонатлар — энг юқори ставкалар</h2>{dep_html}</section>
<section class="rsec"><h2>Валютадаги омонатлар</h2>{table(val, 'dep')}</section>
<section class="rsec"><h2>Жисмоний шахсларга кредитлар — энг паст ставкалар</h2>{cr_html or '<p class="rnote">Ҳозирча маълумот йўқ.</p>'}</section>
<p class="note">Манба: банкларнинг расмий сайтлари («Bankchi Tanlov» жадвали){', охирги маълумот ' + e(last) + ' ҳолатига' if last else ''}. Саҳифа ҳар куни ўзи янгиланади. Кредит бўйича «…дан» — энг паст ставка; тўлиқ қийматни (суғурта ва комиссия билан) банкдан сўранг. Ҳамма учун очиқ бўлмаган омонатлар рейтингга киритилмаган.</p>
<p style="margin-top:18px"><a class="rcta" href="/omonat-hisoblagich/">Омонатдан қанча даромад? Ҳисоблаш →</a></p>
</main>
<footer><div class="wrap"><span>© {now.year} bmaslahatchi.uz · Банкчи маслаҳатчи</span><a href="/privacy.html">Махфийлик сиёсати</a></div></footer>
<script src="/assets/nav.js?v=1" defer></script>
<script src="/assets/newyear.js?v=6" defer></script>
</body>
</html>
'''
    out = ROOT / 'reyting' / 'index.html'
    out.parent.mkdir(exist_ok=True)
    old = out.read_text(encoding='utf-8') if out.exists() else ''
    strip = lambda s: re.sub(r'"dateModified": "[^"]*"', '', s)
    if strip(old) != strip(page):
        out.write_text(page, encoding='utf-8')
        print('Рейтинг янгиланди')
    else:
        print('Ўзгариш йўқ')
    return 0


if __name__ == '__main__':
    sys.exit(main())
