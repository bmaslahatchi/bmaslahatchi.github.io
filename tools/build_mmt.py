"""Микромолия ташкилотлари рўйхати: /nobank/mmt/ (МБ рўйхати + ойлик NPL файли).

Манбалар: data/nobank/mmt-royxat.xlsx (лицензия, СТИР, манзил) ва data/nobank/mmt-npl.xlsx (портфель ва NPL).
"""
import datetime
import difflib
import html
import json
import re
import urllib.parse
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://bmaslahatchi.uz'
D = ROOT / 'data' / 'nobank'
C = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюяўқғҳ', ['a', 'b', 'v', 'g', 'd', 'e', 'yo', 'j', 'z', 'i', 'y', 'k', 'l', 'm', 'n', 'o', 'p', 'r', 's', 't', 'u', 'f', 'x', 'ts', 'ch', 'sh', 'sh', '', 'i', '', 'e', 'yu', 'ya', 'o', 'q', 'g', 'h']))
# NPL файлидаги кирилл номи → рўйхатдаги лотин номининг боши (автоматик топилмайдиганлар)
FIX = {'ИЗИ ФИНАНС': 'EASY FINANS', 'КЕШ Ю': 'CASH U', 'НЕО СОЛУШЕН': 'NEO SOLUTION', 'БРАЙТ ФЮЧЕР ФИНАНСИНГ': 'BRIGHT FUTURE',
       'ЛАЙМ': 'LIME', 'ПЕЙЛЕЙТЕР': 'PAYLATER', 'ИНТЕРПРАЙС ФИНАНС': 'ENTERPRICE', 'ФИНАНС ПАРТНЁР': 'FINANCE PARTNER',
       'ФЛЕШ МОНИЙ ФИНАНС': 'FLASH MONEY', 'ИМПЕКТ ФИНАНС ЛИДЕРС': 'IMPACT FINANCE', 'ТЕЗКОЙН': 'TEZCOIN', 'КОММУНИТИЙ МИКРОФИНАНС': 'COMMUNITY',
       'УРБАН ФИНАНС СОЛУШНС': 'URBAN', 'ФАНДФЛОУВ': 'FUNDFLOW', 'ЗУДПЕЙ': 'ZOODPAY'}
# Рўйхатда мос номи топилмаганлар — тахмин қилинмайди
NOMATCH = {'ТАСФИНАНС', 'МЕЗОН БИЗНЕС', 'МИКРОФИНАНС СЕРВИС', 'АМАЛ', 'КАМКАМ ИНВЕСТ', 'РАВОН FINANCE'}
SKIP_SCORE = 0.84


def e(v):
    return html.escape(str(v if v is not None else ''), quote=True)


def norm(s):
    s = s.lower()
    s = ''.join(C.get(c, c) for c in s)
    s = re.sub(r'mikromoliya|tashkiloti|mchj|microfinance|organization|masʼuliyati|mas\'uliyati|cheklangan|chaklangan|jamiyati|aksiyadorlik', '', s)
    s = s.replace('ks', 'x').replace('c', 'k').replace('w', 'v').replace('kh', 'x').replace('y', 'i').replace('ee', 'i').replace('oo', 'u')
    return re.sub(r'[^a-z0-9]', '', s)


def brand(r):
    m = re.search(r'"([^"]+)"', (r[5] or r[4] or '').replace('\n', ' '))
    b = m.group(1) if m else (r[5] or '')
    b = re.sub(r'\s*MIKROMOLIYA TASHKILOTI\s*', ' ', b, flags=re.I).strip()
    return re.sub(r'\s+', ' ', b)


def clean(s):
    return re.sub(r'\s+', ' ', str(s or '').replace('\xa0', ' ')).strip()


def fmt(v):
    return f'{v:,.1f}'.replace(',', ' ').replace('.', ',') if v < 100 else f'{v:,.0f}'.replace(',', ' ')


def main():
    if not (D / 'mmt-royxat.xlsx').exists():
        return
    rows = [r for r in list(openpyxl.load_workbook(D / 'mmt-royxat.xlsx', data_only=True).worksheets[0].iter_rows(values_only=True))[1:] if r and r[0]]
    orgs = []
    for r in rows:
        geo = clean(r[12])
        orgs.append({'b': brand(r), 'full': clean(r[4]), 'lic': clean(r[1]), 'date': clean(r[2]), 'inn': re.sub(r'\D', '', str(r[7] or '')),
                     'addr': clean(r[9]), 'reg': clean((r[9] or '').split(',')[0]), 'geo': geo if re.match(r'^-?\d+\.\d+,\s*-?\d+\.\d+$', geo) else '',
                     'k': norm(brand(r)), 'loans': None, 'npl': None})
    date = ''
    if (D / 'mmt-npl.xlsx').exists():
        nrows = [r for r in openpyxl.load_workbook(D / 'mmt-npl.xlsx', data_only=True).worksheets[0].iter_rows(values_only=True) if any(c is not None for c in r)]
        date = next((re.search(r'\d\d\.\d\d\.\d{4}', str(c)).group(0) for r in nrows for c in r if c and re.search(r'\d\d\.\d\d\.\d{4}', str(c))), '')
        used = set()
        for r in nrows:
            if not (isinstance(r[0], int) and r[1]):
                continue
            name, loans, bad = clean(r[1]), float(r[2] or 0), float(r[3] or 0)
            o = None
            if name in NOMATCH:
                continue
            if name in FIX:
                o = next((x for x in orgs if x['b'].upper().startswith(FIX[name])), None)
            else:
                k = norm(name)
                best = max(orgs, key=lambda x: difflib.SequenceMatcher(None, k, x['k']).ratio())
                if difflib.SequenceMatcher(None, k, best['k']).ratio() >= SKIP_SCORE:
                    o = best
            if o is not None and id(o) not in used:
                used.add(id(o))
                o['loans'], o['npl'], o['cyr'] = loans, bad, name
    orgs.sort(key=lambda o: (-(o['loans'] or -1), o['b']))
    regs = sorted({o['reg'] for o in orgs if o['reg']}, key=lambda x: (x != 'Тошкент шаҳри', x))
    items = []
    for o in orgs:
        share = (o['npl'] / o['loans'] * 100) if o['loans'] else None
        q = o['geo'].replace(' ', '') if o['geo'] else o['addr']
        maps = 'https://www.google.com/maps/search/?api=1&query=' + urllib.parse.quote(q)
        port = f'{fmt(o["loans"])} млрд' if o['loans'] is not None else '—'
        nplt = (f'{share:.1f}%'.replace('.', ',') if share is not None else '—')
        cls = ' hi' if share is not None and share >= 5 else ''
        items.append(f'''<details class="mo" data-r="{e(o['reg'])}" data-s="{e((o['b'] + ' ' + o.get('cyr', '') + ' ' + o['full'] + ' ' + o['inn'] + ' ' + o['addr']).lower())}">
<summary><b>{e(o['b'])}</b><span class="rg">{e(o['reg'])}</span><span class="pf">{port}</span><span class="np{cls}">{nplt}</span></summary>
<div class="dt"><p><i>Тўлиқ номи</i>{e(o['full'])}</p><p><i>Лицензия</i>№ {e(o['lic'])}, {e(o['date'])}</p><p><i>СТИР</i>{e(o['inn'])}</p>
<p><i>Манзил</i>{e(o['addr'])}</p><p><i>Кредит портфели</i>{port}{f" · муаммоли кредит {fmt(o['npl'])} млрд ({nplt})" if o['loans'] else ''}</p>
<a class="map" href="{e(maps)}" target="_blank" rel="noopener">📍 Харитада кўриш</a></div></details>''')
    n = len(orgs)
    title = f'Микромолия ташкилотлари рўйхати — {n} та ташкилот, манзил ва лицензия'
    desc = f'Ўзбекистондаги {n} та лицензияли микромолия ташкилоти: манзили, лицензия рақами, СТИР, кредит портфели ва муаммоли кредитлар улуши. Манба — Марказий банк.'
    url = SITE + '/nobank/mmt/'
    src = (ROOT / 'haqida' / 'index.html').read_text(encoding='utf-8')
    header = re.search(r'<header class="top">.*?</div></header>', src, re.S).group(0)
    header = re.sub(r'<div class="langs".*?</div>', '', header, flags=re.S)
    header = header.replace('data-t="channel"></a>', '>Каналга обуна бўлинг</a>').replace('<small data-t="brandTag"></small>', '<small>Шахсий молия ва банк маслаҳатлари</small>')
    opts = ''.join(f'<option>{e(r)}</option>' for r in regs)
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
<meta name="robots" content="index,follow">
<meta name="theme-color" content="#0E2A5C">
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="/icon-180.png?v=2">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/news.css">
<style>
.flt{{ display:flex; flex-wrap:wrap; gap:10px; margin:18px 0 12px; }}
.flt input,.flt select{{ font:inherit; font-size:15px; padding:11px 14px; border:1px solid #E2D9C6; border-radius:12px; background:#fff; }}
.flt input{{ flex:1 1 260px; }} .cnt{{ color:#55657C; font-size:14px; margin:0 0 8px; }}
.hd,.mo summary{{ display:grid; grid-template-columns:minmax(0,1.6fr) minmax(0,1fr) 110px 80px; gap:10px; align-items:center; }}
.hd{{ font-size:12.5px; color:#55657C; font-weight:600; padding:0 16px 6px; }} .hd span:nth-child(n+3){{ text-align:right; }}
.mo{{ background:#fff; border:1px solid #ECE6D8; border-radius:14px; margin:0 0 8px; }}
.mo summary{{ list-style:none; cursor:pointer; padding:13px 16px; }} .mo summary::-webkit-details-marker{{ display:none; }}
.mo summary b{{ color:#0E2A5C; }} .mo summary b::before{{ content:'›'; display:inline-block; width:14px; color:#B0852F; transition:transform .15s; }}
.mo[open] summary b::before{{ transform:rotate(90deg); }}
.rg{{ font-size:13.5px; color:#55657C; }} .pf,.np{{ text-align:right; font-variant-numeric:tabular-nums; font-size:14px; }} .np.hi{{ color:#B3261E; font-weight:700; }}
.dt{{ border-top:1px solid #F0E9DA; padding:10px 16px 14px 30px; font-size:14px; }} .dt p{{ margin:6px 0; }}
.dt i{{ font-style:normal; display:inline-block; min-width:130px; color:#6B7689; }}
.map{{ display:inline-block; margin-top:6px; background:#0E2A5C; color:#fff; border-radius:10px; padding:8px 12px; text-decoration:none; font-weight:600; font-size:14px; }}
.note{{ background:#FFF4D6; color:#5C4300; border-radius:14px; padding:12px 14px; font-size:14px; margin:18px 0 0; }}
@media (max-width:640px){{ .hd{{ display:none; }} .mo summary{{ grid-template-columns:minmax(0,1fr) auto; }} .mo summary .rg{{ grid-column:1; }} .mo summary .pf{{ grid-row:1; grid-column:2; }} .mo summary .np{{ grid-column:2; }} .dt i{{ display:block; min-width:0; }} }}
</style>
</head>
<body class="pg">
{header}
<main class="wrap">
<a class="back" href="/nobank/">← Нобанк сектор рақамларда</a>
<h1 class="pt">Микромолия ташкилотлари рўйхати</h1>
<p class="lead">Марказий банк лицензиясига эга {n} та микромолия ташкилоти. Номи устига босинг: манзил, лицензия, СТИР ва харита чиқади. Кредит портфели ва NPL — {e(date)} ҳолатига.</p>
<div class="flt"><input id="q" type="search" placeholder="Ном, СТИР ёки манзил бўйича қидириш" aria-label="Қидириш"><select id="r" aria-label="Ҳудуд"><option value="">Барча ҳудудлар</option>{opts}</select></div>
<p class="cnt" id="cnt">{n} та ташкилот</p>
<div class="hd"><span>Ташкилот</span><span>Ҳудуд</span><span>Кредит портфели</span><span>NPL улуши</span></div>
<div id="list">{''.join(items)}</div>
<p class="note">Манба: Ўзбекистон Республикаси Марказий банки — микромолия ташкилотлари рўйхати ва «Микромолия ташкилотларининг муаммоли кредитлари» ({e(date)}). Номлар икки ҳужжатда турлича ёзилгани учун айрим ташкилотларда портфель кўрсатилмаган бўлиши мумкин. Қизил — NPL 5% ва ундан юқори. Бу рўйхат реклама ёки тавсия эмас: қарз олишдан олдин шартларни ва тўлиқ харажатни ташкилотнинг ўзидан сўранг.</p>
</main>
<footer><div class="wrap"><span>© {datetime.date.today().year} bmaslahatchi.uz · Банкчи маслаҳатчи</span><a href="/privacy.html">Махфийлик сиёсати</a></div></footer>
<script>
(function(){{
  var q = document.getElementById('q'), r = document.getElementById('r'), all = [].slice.call(document.querySelectorAll('.mo')), cnt = document.getElementById('cnt');
  function go(){{ var s = q.value.trim().toLowerCase(), g = r.value, n = 0;
    all.forEach(function(d){{ var ok = (!s || d.getAttribute('data-s').indexOf(s) > -1) && (!g || d.getAttribute('data-r') === g); d.hidden = !ok; if (ok) n++; }});
    cnt.textContent = n + ' та ташкилот'; }}
  q.addEventListener('input', go); r.addEventListener('change', go);
}})();
</script>
<script src="/assets/nav.js?v=1" defer></script>
<script src="/assets/newyear.js?v=5" defer></script>
<script src="/assets/stat.js" defer></script>
</body>
</html>
'''
    out = ROOT / 'nobank' / 'mmt' / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf-8')
    print('mmt:', n, 'matched', sum(1 for o in orgs if o['loans'] is not None))


if __name__ == '__main__':
    main()
