"""Банклардаги бўш иш ўринлари саҳифаси (/vakansiyalar/).
Сонлар hh.uz очиқ API'сидан олинади; API ишламаса, data/vakansiya.json'даги охирги сонлар қолади."""
import json
import re
import time
import urllib.request
from datetime import date
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data' / 'vakansiya.json'
SITE = 'https://bmaslahatchi.uz'
OY = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentyabr', 'oktyabr', 'noyabr', 'dekabr']
OYC = ['январ', 'феврал', 'март', 'апрел', 'май', 'июн', 'июл', 'август', 'сентябр', 'октябр', 'ноябр', 'декабр']


UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'


def found_api(emp, extra=''):
    url = f'https://api.hh.ru/vacancies?employer_id={emp}&area=97&per_page=0&host=hh.uz{extra}'
    req = urllib.request.Request(url, headers={'User-Agent': 'bmaslahatchi-site/1.0 (bankchivoy@bmaslahatchi.uz)'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return int(json.load(r)['found'])


def found_html(emp, extra=''):
    # API ёпиқ бўлса — hh.uz'нинг оддий қидирув саҳифасидаги «Найдено N вакансий» сони
    url = f'https://hh.uz/search/vacancy?area=97&items_on_page=1&employer_id={emp}{extra}'
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'ru-RU,ru;q=0.9'})
    with urllib.request.urlopen(req, timeout=30) as r:
        h = r.read().decode('utf-8', 'replace')
    m = re.search(r'Найден[оа]?\s*([\d\s\u00a0\u202f]+)\s*ваканс', h)
    if m:
        return int(re.sub(r'\D', '', m.group(1)))
    if re.search(r'ничего не найдено|не найдено ни одной', h, re.I):
        return 0
    raise ValueError('hh.uz саҳифасидан сон топилмади')


def refresh(d):
    t = date.today()
    today = f'{t.day}-{OY[t.month - 1]} {t.year}'
    if d.get('date') == today:
        return False  # кунига бир марта янгилаймиз
    for found in (found_api, found_html):
        try:
            new = []
            for b in d['banks']:
                tot = found(b['id'])
                nx = found(b['id'], '&experience=noExperience') if tot else 0
                new.append(dict(b, total=tot, noexp=nx))
                time.sleep(0.5 if found is found_api else 1.5)
        except Exception as ex:
            print(found.__name__, 'ишламади:', ex)
            continue
        d['banks'] = new
        d['date'] = today
        print('Вакансиялар янгиланди:', found.__name__)
        return True
    print('hh.uz ишламади, эски сонлар қолди')
    return False


def cyr_date(s):
    m = re.match(r'(\d+)-([a-z]+) (\d{4})', s)
    return f'{int(m.group(1))} {OYC[OY.index(m.group(2))]} {m.group(3)}' if m else s


def link(emp, extra=''):
    return f'https://tashkent.hh.uz/search/vacancy?employer_id={emp}&area=97{extra}'


def main():
    d = json.loads(DATA.read_text(encoding='utf-8'))
    if refresh(d):
        DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    banks = sorted(d['banks'], key=lambda b: (-b['total'], b['name']))
    tot = sum(b['total'] for b in banks)
    ne = sum(b['noexp'] for b in banks)
    asof = cyr_date(d['date'])
    rows = ''.join(
        f'<tr data-e="{b["id"]}"><td>{e(b["name"])}</td><td class="c">{b["total"]}</td><td>{b["noexp"] or "—"}</td>'
        f'<td class="l"><a class="vb" href="{link(b["id"])}" target="_blank" rel="noopener">Барчаси →</a>'
        + (f' <a class="vb g" href="{link(b["id"], "&experience=noExperience")}" target="_blank" rel="noopener">Тажрибасиз →</a>' if b['noexp'] else '')
        + '</td></tr>' for b in banks if b['total'])
    opts = ''.join(f'<option value="{",".join(map(str, a))}">{e(n)}</option>' for n, a in d['regions'])
    title = f'Банклардаги бўш иш ўринлари — {tot} та вакансия ({asof})'
    desc = f'Ўзбекистон банкларидаги {tot} та бўш иш ўрни, шундан {ne} таси тажриба талаб қилмайди. Банклар ва вилоятлар бўйича hh.uz ҳаволалари.'
    url = SITE + '/vakansiyalar/'
    src = (ROOT / 'haqida' / 'index.html').read_text(encoding='utf-8')
    header = re.search(r'<header class="top">.*?</div></header>', src, re.S).group(0)
    header = re.sub(r'<div class="langs".*?</div>', '', header, flags=re.S)
    header = header.replace('data-t="channel"></a>', '>Каналга обуна бўлинг</a>').replace('<small data-t="brandTag"></small>', '<small>Шахсий молия ва банк маслаҳатлари</small>')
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
<meta property="og:image" content="https://bmaslahatchi.uz/bankchivoy.webp">
<meta property="og:url" content="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0E2A5C">
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="/icon-180.png?v=2">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/news.css">
<style>
.tiles{{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; margin:22px 0 0; }}
.tile{{ background:#fff; border:1px solid #ECE6D8; border-radius:18px; padding:16px 18px; }}
.tile span{{ display:block; font-size:13.5px; color:#55657C; }} .tile b{{ display:block; font-size:30px; color:#0E2A5C; margin:6px 0 2px; }}
.flt{{ display:flex; gap:10px; align-items:center; flex-wrap:wrap; margin:22px 0 0; }}
.flt select{{ font:600 15px Inter,system-ui,sans-serif; padding:10px 12px; border:1px solid #D9CFBA; border-radius:12px; background:#fff; color:#0E2A5C; }}
.flt label{{ font-size:14px; color:#55657C; }}
.tw{{ overflow-x:auto; background:#fff; border:1px solid #ECE6D8; border-radius:16px; margin:14px 0 0; }}
.rt{{ width:100%; border-collapse:collapse; font-size:14.5px; }}
.rt th,.rt td{{ padding:10px 12px; border-bottom:1px solid #F0E9DA; text-align:right; white-space:nowrap; }}
.rt td:first-child,.rt th:first-child{{ text-align:left; font-weight:600; color:#0E2A5C; }} .rt td.l,.rt th.l{{ text-align:left; }}
.rt th{{ font-size:12.5px; color:#55657C; font-weight:600; background:#FBF8F1; }} .rt td.c{{ font-weight:800; color:#0E2A5C; }} .rt tr:last-child td{{ border-bottom:0; }}
.vb{{ display:inline-block; text-decoration:none; font-weight:700; font-size:13px; padding:6px 10px; border-radius:9px; background:#0E2A5C; color:#fff; }}
.vb.g{{ background:#E8F3E8; color:#1F6B2E; }}
.tips{{ background:#0E2A5C; color:#fff; border-radius:18px; padding:18px 22px; margin:22px 0 0; }} .tips h2{{ margin:0 0 8px; font-size:18px; color:#E6C47A; }} .tips li{{ margin:6px 0; line-height:1.5; }}
.note{{ background:#FFF4D6; color:#5C4300; border-radius:14px; padding:12px 14px; font-size:14px; margin:18px 0 0; }}
.rg .cnt{{ color:#8A94A6; }}
@media (max-width:800px){{ .tiles{{ gap:8px; }} .tile{{ padding:10px 12px; }} .tile span{{ font-size:12px; }} .tile b{{ font-size:22px; }} .rt th:nth-child(3),.rt td:nth-child(3){{ display:none; }} }}
</style>
</head>
<body class="pg">
{header}
<main class="wrap">
<h1>Банклардаги бўш иш ўринлари</h1>
<p class="lead">Ўзбекистон банклари hh.uz сайтида эълон қилган вакансиялар. Банкни танланг — ҳавола тўғридан-тўғри шу банкнинг вакансияларига олиб боради. {e(asof)} ҳолатига.</p>
<div class="tiles"><div class="tile"><span>Жами вакансиялар</span><b>{tot}</b></div><div class="tile"><span>Тажриба талаб қилинмайди</span><b>{ne}</b></div><div class="tile"><span>Банклар</span><b>{sum(1 for b in banks if b["total"])}</b></div></div>
<div class="flt"><label for="rg">Ҳудуд:</label><select id="rg"><option value="">Бутун Ўзбекистон</option>{opts}</select></div>
<div class="tw"><table class="rt"><thead><tr><th>Банк</th><th>Вакансия</th><th>Тажрибасиз</th><th class="l">hh.uz'да кўриш</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="note" id="rgn" hidden>Ҳудуд танланганда сонлар бутун Ўзбекистон бўйича қолади, ҳаволалар эса фақат шу ҳудуддаги вакансияларни очади. Ҳудудда вакансия бўлмаса, hh.uz бўш рўйхат кўрсатади.</p>
<div class="tips"><h2>Банкчи маслаҳати</h2><ul>
<li>Тажрибангиз бўлмаса, «Тажрибасиз» тугмасини босинг — бу вакансияларда илк иш учун имконият бор.</li>
<li>Резюмени hh.uz'да тўлиқ тўлдиринг: таълим, тиллар, компьютер кўникмалари ва қисқа «ўзим ҳақимда» қисми.</li>
<li>Эълондаги маош кўпинча солиқдан олдинги сумма — қўлга тегадигани тахминан 12% кам бўлади.</li>
<li>«Тажриба талаб қилинмайди» дегани бошқа талаб йўқ дегани эмас: ариза беришдан олдин шартларни тўлиқ ўқинг.</li>
</ul></div>
<p class="note">Манба: <a href="https://hh.uz/" target="_blank" rel="noopener">hh.uz</a> даги эълонлар; сонлар юқорида кўрсатилган сана ҳолатига, ҳаволалар эса доим жорий рўйхатни очади. Ҳудудлар бўйича ҳаволалар асосий шаҳарлар орқали тузилган. Вакансия шартлари ва маошни банкнинг эълонидан аниқланг.</p>
</main>
<footer><div class="wrap"><span>© 2026 bmaslahatchi.uz · Банкчи маслаҳатчи</span><a href="/privacy.html">Махфийлик сиёсати</a></div></footer>
<script>
(function(){{
  var s = document.getElementById('rg'), n = document.getElementById('rgn');
  s.addEventListener('change', function(){{
    var a = s.value ? s.value.split(',').map(function(x){{ return '&area=' + x; }}).join('') : '&area=97';
    n.hidden = !s.value;
    document.querySelectorAll('tr[data-e] a.vb').forEach(function(l){{ l.href = l.href.replace(/(&area=\\d+)+/, a); }});
  }});
}})();
</script>
<script src="/assets/nav.js?v=5" defer></script>
<script src="/assets/newyear.js?v=6" defer></script>
<script src="/assets/stat.js" defer></script>
</body>
</html>
'''
    out = ROOT / 'vakansiyalar' / 'index.html'
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding='utf-8')
    print('Вакансиялар саҳифаси:', tot, 'та')


if __name__ == '__main__':
    main()
