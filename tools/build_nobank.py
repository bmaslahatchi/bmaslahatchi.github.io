"""«Нобанк сектор рақамларда» саҳифаси: /nobank/ ва data/nobank.json.

Манба: МБнинг «Бошқа молиявий ташкилотлар шарҳи» (xlsx, чоракда бир марта).
Янгилаш: янги файлни data/nobank/ папкасига ташлаш кифоя — энг янги файл ўқилади.
"""
import datetime
import html
import json
import re
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://bmaslahatchi.uz'
OY = ['январ', 'феврал', 'март', 'апрел', 'май', 'июн', 'июл', 'август', 'сентябр', 'октябр', 'ноябр', 'декабр']

# (калит, жадвалдаги сатр боши, номи, изоҳ)
ROWS = [
    ('econ', 'Бошқа секторларга бўлган талаблар', 'Иқтисодиётга берилган маблағлар', 'Корхона ва аҳолига берилган кредит, лизинг, факторинг ва бошқа молиявий талаблар'),
    ('priv', 'Хусусий секторга', 'Шундан хусусий секторга', ''),
    ('loans', 'Кредитлар', 'Нобанк ташкилотлар олган кредитлар', 'Асосан банклардан жалб қилинган қарз маблағлари'),
    ('bonds', 'Қимматли қоғозлар', 'Чиқарилган облигациялар', ''),
    ('ins', 'Суғурта техник', 'Суғурта захиралари', 'Суғурта компаниялари мижозлар олдидаги мажбуриятлар учун сақлайдиган маблағ'),
    ('equity', 'Акциялар ва капитал', 'Капитал', 'Устав капитали ва тақсимланмаган фойда'),
    ('banks', 'Депозит ташкилотларига', 'Банклардаги маблағлар', 'Депозит ва ҳисобварақлардаги пул'),
    ('gov', 'Марказий ҳукуматга бўлган соф', 'Ҳукуматга соф талаблар', 'Давлат қимматли қоғозлари минус ҳукумат олдидаги мажбуриятлар'),
]
CHARTS = ['econ', 'loans', 'ins', 'equity']


def e(v):
    return html.escape(str(v if v is not None else ''), quote=True)


def read():
    files = sorted((ROOT / 'data' / 'nobank').glob('boshqa*.xlsx'), key=lambda p: p.stat().st_mtime)
    if not files:
        raise SystemExit('xlsx йўқ')
    ws = openpyxl.load_workbook(files[-1], data_only=True).worksheets[0]
    rows = [r for r in ws.iter_rows(values_only=True)]
    head = next(r for r in rows if any(isinstance(c, datetime.datetime) for c in r))
    cols = [i for i, c in enumerate(head) if isinstance(c, datetime.datetime)]
    dates = [head[i].date() for i in cols]
    out = {}
    for key, start, _, _ in ROWS:
        r = next((r for r in rows if isinstance(r[0], str) and r[0].strip().startswith(start)), None)
        if r is None:
            continue
        out[key] = [float(r[i] or 0) for i in cols]
    return dates, out


def balans(name):
    """Жамланма баланс: (ўтган йил, жорий сана сарлавҳаси, {кўрсаткич: (ўтган йил, жорий)})."""
    f = ROOT / 'data' / 'nobank' / name
    if not f.exists():
        return None
    rows = [r for r in openpyxl.load_workbook(f, data_only=True).worksheets[0].iter_rows(values_only=True) if any(c is not None for c in r)]
    head = next(r for r in rows if r[0] and str(r[0]).startswith('Кўрсаткич'))
    dates = [str(c).replace(' й.', '').strip() for c in head[1:] if c and re.match(r'\d', str(c))]
    out = {}
    for r in rows:
        if isinstance(r[0], str) and isinstance(r[1], (int, float)) and isinstance(r[3], (int, float)):
            out[r[0].strip()] = (float(r[1]), float(r[3]))
    return dates, out


def npl(name):
    f = ROOT / 'data' / 'nobank' / name
    if not f.exists():
        return None
    rows = [r for r in openpyxl.load_workbook(f, data_only=True).worksheets[0].iter_rows(values_only=True) if any(c is not None for c in r)]
    date = next((re.search(r'\d\d\.\d\d\.\d{4}', str(c)).group(0) for r in rows for c in r if c and re.search(r'\d\d\.\d\d\.\d{4}', str(c))), '')
    total = next(r for r in rows if any(isinstance(c, str) and c.strip().startswith('Жами') for c in r))
    label = next(c for c in total if isinstance(c, str))
    nums = [float(c) for c in total if isinstance(c, (int, float))]
    orgs = [(str(r[1]).strip(), float(r[2] or 0), float(r[3] or 0)) for r in rows if isinstance(r[0], int) and r[1]]
    cnt = re.search(r'(\d+)', label)
    return {'date': date, 'loans': nums[0], 'npl': nums[1], 'n': int(cnt.group(1)) if cnt else len(orgs), 'orgs': orgs}


def bln(v):
    return f'{v:,.0f}'.replace(',', ' ')


def pchg(a, b):
    return ch(a, b) if b else ''


def qname(d):
    q = (d.month - 2) // 3 + 1 if d.month > 1 else 4
    y = d.year if d.month > 1 else d.year - 1
    return f'{y} йил {q}-чорак'


def trln(v):
    return f'{v / 1000:,.1f}'.replace(',', ' ').replace('.', ',')


def ch(a, b):
    if not b:
        return ''
    if (a > 0) != (b > 0):
        return 'мусбатга ўтди' if a > 0 else 'манфийга ўтди'
    p = (a / b - 1) * 100
    return f'{"+" if p >= 0 else "−"}{abs(p):.1f}%'.replace('.', ',')


def svg(dates, vals, label):
    W, H, L, B, T = 560, 230, 44, 26, 14
    n = len(vals)
    mx = max(vals) or 1
    step = 10 ** len(str(int(mx / 1000))) / 10 if mx >= 10000 else 1
    top = ((mx / 1000) // step + 1) * step
    bw = (W - L - 6) / n
    g = []
    for k in range(5):
        v = top * k / 4
        y = H - B - (H - B - T) * k / 4
        g.append(f'<line x1="{L}" x2="{W}" y1="{y:.1f}" y2="{y:.1f}" stroke="#ECE6D8" stroke-width="1"/>'
                 f'<text x="{L - 6}" y="{y + 4:.1f}" text-anchor="end" font-size="11" fill="#6B7689">{v:g}</text>')
    for i, (d, v) in enumerate(zip(dates, vals)):
        h = max(0.0, (H - B - T) * (v / 1000) / top)
        x = L + i * bw + 1
        w = max(2.0, bw - 2)
        y = H - B - h
        last = i == n - 1
        r = min(4, w / 2, h)
        path = f'M{x:.1f},{H - B} V{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} H{x + w - r:.1f} Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f} V{H - B}Z'
        g.append(f'<path d="{path}" fill="{"#C9A24A" if last else "#0E2A5C"}"><title>{qname(d)} якуни: {trln(v)} трлн сўм</title></path>')
        g.append(f'<rect x="{L + i * bw:.1f}" y="{T}" width="{bw:.1f}" height="{H - B - T}" fill="transparent"><title>{qname(d)} якуни: {trln(v)} трлн сўм</title></rect>')
        if d.month == 1:
            g.append(f'<text x="{x + w / 2:.1f}" y="{H - 8}" text-anchor="middle" font-size="11" fill="#6B7689">{d.year}</text>')
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{e(label)}" style="width:100%;height:auto">{"".join(g)}</svg>'


def main():
    dates, d = read()
    last, prev, yago = -1, -2, -5
    asof = dates[-1]
    asof_t = f'{asof.day} {OY[asof.month - 1]} {asof.year}'
    q = qname(asof)
    card = lambda k: {'v': trln(d[k][last]), 'q': ch(d[k][last], d[k][prev]), 'y': ch(d[k][last], d[k][yago])}
    summary = {'asof': asof.isoformat(), 'asof_t': asof_t, 'quarter': q, 'econ': card('econ'), 'loans': card('loans'), 'ins': card('ins')}
    (ROOT / 'data' / 'nobank.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')

    names = {k: (n, h) for k, _, n, h in ROWS}
    tiles = ''.join(f'<div class="tile"><span>{e(names[k][0])}</span><b>{trln(d[k][last])} <small>трлн сўм</small></b>'
                    f'<em>3 ойда {ch(d[k][last], d[k][prev])} · йилда {ch(d[k][last], d[k][yago])}</em></div>' for k in ('econ', 'loans', 'ins'))
    charts = ''.join(f'<figure class="chart"><figcaption><b>{e(names[k][0])}, трлн сўм</b><small>{e(names[k][1])}</small></figcaption>'
                     f'{svg(dates, d[k], names[k][0])}</figure>' for k in CHARTS if k in d)
    sel = list(range(len(dates)))[-5:]
    th = ''.join(f'<th>{asof_d.day:02d}.{asof_d.month:02d}.{asof_d.year}</th>' for asof_d in (dates[i] for i in sel))
    trs = ''.join(f'<tr><td>{e(n)}</td>' + ''.join(f'<td>{trln(d[k][i])}</td>' for i in sel) + f'<td class="c">{ch(d[k][last], d[k][yago])}</td></tr>'
                  for k, _, n, _ in ROWS if k in d)
    econ_q = ch(d['econ'][last], d['econ'][prev])
    loans_y = ch(d['loans'][last], d['loans'][yago])
    gov_pos = d['gov'][last] > 0 and all(v <= 0 for v in d['gov'][:-1])
    facts = [f'Нобанк ташкилотларнинг иқтисодиётга берган маблағлари {trln(d["econ"][last])} трлн сўмга етди: 3 ойда {econ_q}, бир йилда {ch(d["econ"][last], d["econ"][yago])}.',
             f'Улар ўзлари олган кредитлар {trln(d["loans"][last])} трлн сўм, бир йилда {loans_y}. Сектор асосан қарз маблағи ҳисобига ўсмоқда.',
             f'Суғурта захиралари {trln(d["ins"][last])} трлн сўм, бир йилда {ch(d["ins"][last], d["ins"][yago])}.']
    if gov_pos:
        facts.append('Ҳукуматга соф талаблар 2019 йилдан бери илк бор мусбат бўлди: нобанк ташкилотлар давлат қимматли қоғозларига кўпроқ маблағ жойлаштирмоқда.')
    mb, nb, lb = balans('mmt-balans.xlsx'), npl('mmt-npl.xlsx'), balans('lombard-balans.xlsx')
    monthly = ''
    if mb and nb:
        md, m = mb
        g = lambda k: next((v for kk, v in m.items() if kk.startswith(k)), (0, 0))
        A, L, D, C, P = g('Жами активлар'), g('Кредитлар'), g('Тўланиши лозим бўлган кредит'), g('Жами капитал'), g('Жорий йил фойдаси')
        share = nb['npl'] / nb['loans'] * 100 if nb['loans'] else 0
        top = sorted(nb['orgs'], key=lambda o: -o[1])[:10]
        top1 = top[0][1] / nb['loans'] * 100 if top else 0
        top5 = sum(o[1] for o in top[:5]) / nb['loans'] * 100 if top else 0
        mx = top[0][1] if top else 1
        trs2 = ''.join(f'<tr><td>{i + 1}</td><td>{e(o[0].title())}</td><td><span class="bar" style="--w:{o[1] / mx * 100:.1f}%"></span>{bln(o[1])}</td><td>{(o[2] / o[1] * 100 if o[1] else 0):.1f}%</td></tr>'.replace('.', ',', 1) if False else
                       f'<tr><td>{i + 1}</td><td>{e(o[0])}</td><td><div class="bw"><i style="width:{o[1] / mx * 100:.1f}%"></i><span>{bln(o[1])}</span></div></td><td>{str(round(o[2] / o[1] * 100, 1)).replace(".", ",") if o[1] else "0"}%</td></tr>' for i, o in enumerate(top))
        mtiles = (f'<div class="tile"><span>Микромолия: кредит портфели</span><b>{trln(L[1])} <small>трлн сўм</small></b><em>йилда {pchg(L[1], L[0])}</em></div>'
                  f'<div class="tile"><span>Муаммоли кредитлар (NPL)</span><b>{str(round(share, 1)).replace(".", ",")}% <small>{bln(nb["npl"])} млрд</small></b><em>{nb["n"]} та ташкилот бўйича</em></div>'
                  f'<div class="tile"><span>Микромолия: жалб қилинган қарзлар</span><b>{trln(D[1])} <small>трлн сўм</small></b><em>йилда {pchg(D[1], D[0])} · капитал {trln(C[1])} трлн</em></div>')
        mfacts = [f'Микромолия ташкилотлари активлари бир йилда {pchg(A[1], A[0])} ўсиб, {trln(A[1])} трлн сўмга етди.',
                  f'Ўсиш асосан қарз ҳисобига: жалб қилинган кредитлар {pchg(D[1], D[0])}, капитал эса {pchg(C[1], C[0])} ўсди.',
                  f'Бозор жуда жамланган: энг йирик ташкилот портфелнинг {str(round(top1)).replace(".", ",")}%ига, биринчи бешталик {str(round(top5)).replace(".", ",")}%ига эга.',
                  f'Жорий йил фойдаси: {bln(P[1])} млрд сўм (ўтган йил шу пайтда {bln(P[0])} млрд).']
        lomb = ''
        if lb:
            ld_, l = lb
            gl = lambda k: next((v for kk, v in l.items() if kk.startswith(k)), (0, 0))
            LA, LL, LC = gl('Жами активлар'), gl('Кредитлар'), gl('Жами капитал')
            lomb = (f'<h2 class="h2">Ломбардлар</h2><div class="tiles">'
                    f'<div class="tile"><span>Жами активлар</span><b>{bln(LA[1])} <small>млрд сўм</small></b><em>йилда {pchg(LA[1], LA[0])}</em></div>'
                    f'<div class="tile"><span>Берилган қарзлар</span><b>{bln(LL[1])} <small>млрд сўм</small></b><em>йилда {pchg(LL[1], LL[0])}</em></div>'
                    f'<div class="tile"><span>Капитал</span><b>{bln(LC[1])} <small>млрд сўм</small></b><em>йилда {pchg(LC[1], LC[0])}</em></div></div>')
        monthly = (f'<h2 class="h2">Микромолия ташкилотлари — {e(nb["date"])} ҳолатига</h2><p class="lead">Ойлик маълумот, ҳар ой 25-санада янгиланади. Ўзгариш — ўтган йилнинг шу санасига нисбатан.</p>'
                   f'<div class="tiles">{mtiles}</div><ul class="facts">{"".join(f"<li>{e(x)}</li>" for x in mfacts)}</ul>'
                   f'<h3 class="h3">Кредит портфели бўйича энг йирик 10 та микромолия ташкилоти, млрд сўм · <a href="/nobank/mmt/">Барча {nb["n"]} та ташкилот: манзил ва лицензия →</a></h3>'
                   f'<div class="tw"><table class="rt mt"><thead><tr><th>№</th><th>Ташкилот</th><th>Кредит портфели</th><th>NPL улуши</th></tr></thead><tbody>{trs2}</tbody></table></div>{lomb}')
        summary['mmt'] = {'date': nb['date'], 'loans': trln(L[1]), 'y': pchg(L[1], L[0]), 'npl': str(round(share, 1)).replace('.', ',')}
        (ROOT / 'data' / 'nobank.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
    title = f'Нобанк молия сектори рақамларда — {q}'
    desc = f'Суғурта, лизинг, микромолия, ломбард ва факторинг ташкилотлари: иқтисодиётга берилган маблағлар {trln(d["econ"][last])} трлн сўм ({asof_t} ҳолатига). Чизмалар ва жадвал, манба — Марказий банк.'
    url = SITE + '/nobank/'
    src = (ROOT / 'haqida' / 'index.html').read_text(encoding='utf-8')
    header = re.search(r'<header class="top">.*?</div></header>', src, re.S).group(0)
    header = re.sub(r'<div class="langs".*?</div>', '', header, flags=re.S)
    header = header.replace('data-t="channel"></a>', '>Каналга обуна бўлинг</a>').replace('<small data-t="brandTag"></small>', '<small>Шахсий молия ва банк маслаҳатлари</small>')
    ld = {'@context': 'https://schema.org', '@type': 'Dataset', 'name': title, 'description': desc, 'url': url, 'inLanguage': 'uz-Cyrl',
          'temporalCoverage': f'{dates[0].isoformat()}/{asof.isoformat()}', 'creator': {'@type': 'Organization', 'name': 'Банкчи маслаҳатчи', 'url': SITE},
          'isBasedOn': 'https://cbu.uz/', 'license': 'https://cbu.uz/'}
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
.tiles{{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; margin:22px 0 0; }}
.tile{{ background:#fff; border:1px solid #ECE6D8; border-radius:18px; padding:16px 18px; }}
.tile span{{ display:block; font-size:13.5px; color:#55657C; }} .tile b{{ display:block; font-size:30px; color:#0E2A5C; margin:6px 0 4px; font-variant-numeric:tabular-nums; }}
.tile b small{{ font-size:14px; color:#55657C; font-weight:600; }} .tile em{{ font-style:normal; font-size:13px; color:#1F2F48; }}
.facts{{ background:#0E2A5C; color:#fff; border-radius:18px; padding:18px 22px; margin:18px 0 0; }} .facts li{{ margin:6px 0; line-height:1.5; }}
.charts{{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:14px; margin:18px 0 0; }}
.chart{{ margin:0; background:#fff; border:1px solid #ECE6D8; border-radius:18px; padding:14px 14px 6px; }}
.chart figcaption b{{ display:block; font-size:15px; color:#0E2A5C; }} .chart figcaption small{{ display:block; color:#6B7689; font-size:12.5px; margin:2px 0 8px; }}
.tw{{ overflow-x:auto; background:#fff; border:1px solid #ECE6D8; border-radius:16px; margin:18px 0 0; }}
.rt{{ width:100%; border-collapse:collapse; font-size:14px; font-variant-numeric:tabular-nums; }}
.rt th,.rt td{{ padding:9px 12px; border-bottom:1px solid #F0E9DA; text-align:right; white-space:nowrap; }} .rt td:first-child,.rt th:first-child{{ text-align:left; white-space:normal; min-width:180px; }}
.rt th{{ font-size:12.5px; color:#55657C; font-weight:600; background:#FBF8F1; }} .rt td.c{{ font-weight:700; color:#0E2A5C; }} .rt tr:last-child td{{ border-bottom:0; }}
.h2{{ margin:30px 0 4px; font-size:22px; }} .h3{{ margin:18px 0 0; font-size:16px; color:#2E4462; }}
.mt td:nth-child(2){{ text-align:left; white-space:normal; }} .mt td:first-child,.mt th:first-child{{ min-width:0; width:28px; color:#6B7689; }} .mt td:nth-child(2){{ min-width:120px; }} .mt th:nth-child(2){{ text-align:left; }}
.bw{{ position:relative; min-width:110px; height:22px; }} .bw i{{ position:absolute; left:0; top:3px; bottom:3px; background:#E8DDC3; border-radius:0 4px 4px 0; }} .bw span{{ position:relative; line-height:22px; }}
.note{{ background:#FFF4D6; color:#5C4300; border-radius:14px; padding:12px 14px; font-size:14px; margin:18px 0 0; }}
@media (max-width:800px){{ .tiles,.charts{{ grid-template-columns:minmax(0,1fr); }} }}
</style>
</head>
<body class="pg">
{header}
<main class="wrap">
<a class="back" href="/">← Бош саҳифа</a>
<h1 class="pt">Нобанк молия сектори рақамларда</h1>
<p class="lead">Суғурта, лизинг, микромолия, ломбард, факторинг ва бошқа нобанк молия ташкилотлари. {e(q)} якуни ({e(asof_t)} ҳолатига). Рақамлар трлн сўмда.</p>
<div class="tiles">{tiles}</div>
<ul class="facts">{''.join(f'<li>{e(f)}</li>' for f in facts)}</ul>
<div class="charts">{charts}</div>
<h2 class="h2">Охирги 5 чорак, трлн сўм</h2>
<div class="tw"><table class="rt"><thead><tr><th>Кўрсаткич</th>{th}<th>Йиллик ўзгариш</th></tr></thead><tbody>{trs}</tbody></table></div>
{monthly}
<p class="note">Манба: Ўзбекистон Республикаси Марказий банки — «Бошқа молиявий ташкилотлар шарҳи» (чоракда бир марта), микромолия ташкилотлари ва ломбардлар жамланма баланслари ва NPL маълумоти (ҳар ой). Ҳисоб-китоблар (ўзгариш фоизлари) — bmaslahatchi.uz. Охирги устун олтин рангда.</p>
</main>
<footer><div class="wrap"><span>© {datetime.date.today().year} bmaslahatchi.uz · Банкчи маслаҳатчи</span><a href="/privacy.html">Махфийлик сиёсати</a></div></footer>
<script src="/assets/nav.js?v=1" defer></script>
<script src="/assets/newyear.js?v=5" defer></script>
<script src="/assets/stat.js" defer></script>
</body>
</html>
'''
    out = ROOT / 'nobank' / 'index.html'
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding='utf-8')
    print('nobank:', q, asof_t)


if __name__ == '__main__':
    main()
