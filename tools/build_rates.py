"""Ставкалар саҳифасига статик (Google кўра оладиган) рўйхат ёзади.

API'дан /api/rates олинади ва stavkalar/index.html ичидаги
<!--STATIC-RATES--> ... <!--/STATIC-RATES--> оралиғига HTML қўйилади.
Браузерда JavaScript ишга тушгач, бу рўйхат одатдагидек интерактив рўйхат билан алмашади.
API ишламаса, файл ўзгармайди.
"""
import datetime
import html
import json
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import rates_src
import re
import sys
import urllib.request
from pathlib import Path

API = 'https://bankchi.pythonanywhere.com/api/rates'
PAGE = Path(__file__).resolve().parent.parent / 'stavkalar' / 'index.html'
START, END = '<!--STATIC-RATES-->', '<!--/STATIC-RATES-->'


def e(v):
    return html.escape(str(v if v is not None else ''), quote=True)


def pct(x):
    if x.get('rate_text'):
        return x['rate_text']
    r = x.get('rate')
    return '' if r is None else f"{round(float(r), 2):g}%"


def notes():
    try:
        d = json.loads((Path(__file__).resolve().parent.parent / 'data' / 'eslatma.json').read_text(encoding='utf-8'))
        if datetime.date.today().isoformat() >= d.get('until', '9999'):
            return {}
        return d.get('cr', {})
    except Exception:
        return {}


NOTES = None


def card(x, i, kind):
    global NOTES
    if NOTES is None:
        NOTES = notes()
    lng = ' lng' if len(pct(x)) > 10 else ''
    color = 'b' if kind == 'cr' else 'g'
    title = x.get('bank', '')
    sub = x.get('product') if kind == 'cr' else ''
    name = x.get('name')
    sub = ' · '.join(s for s in [sub, f'«{name}»' if name else ''] if s)
    details = []
    if kind != 'cr':
        if x.get('term') and x['term'] != '—':
            details.append(x['term'])
        if x.get('cur') and x['cur'] != 'UZS':
            details.append(x['cur'])
    extra = x.get('cond') if kind == 'cr' else x.get('note')
    date = x.get('date')
    out = [f'<div class="rcard{" top" if i < 3 else ""}"><span class="n">{i + 1}</span>',
           f'<span class="t"><b>{e(title)}</b>' + (f'<span>{e(sub)}</span>' if sub else '') + '</span>',
           f'<span class="r {color}{lng}">{e(pct(x))}</span>']
    if details:
        out.append('<div class="d">' + ''.join(f'<span>{e(d)}</span>' for d in details) + '</div>')
    if extra:
        out.append(f'<p class="x">{e(extra)}</p>')
    if kind == 'cr' and title in NOTES:
        out.append(f'<p class="x" style="color:#9A5B00;font-weight:600">{e(NOTES[title]["cyr"])}</p>')
    if date:
        out.append(f'<p class="x">{e(date)} ҳолатига</p>')
    out.append('</div>')
    return ''.join(out)


def section(title, items, kind):
    if not items:
        return ''
    cards = ''.join(card(x, i, kind) for i, x in enumerate(items))
    return f'<h2 class="rsh" style="grid-column:1/-1;margin:18px 0 4px;font-size:20px">{e(title)}</h2>{cards}'


def build(data):
    num = lambda x: float(x.get('rate') or 0)
    dep = sorted(data.get('deposits') or [], key=num, reverse=True)[:20]
    val = sorted(data.get('valyuta') or [], key=num, reverse=True)[:10]
    cr = sorted([x for x in (data.get('credits') or []) if not x.get('mb')], key=num)[:20]
    return (section('Сўмда омонатлар — энг юқори ставкалар', dep, 'dep')
            + section('Валютада омонатлар', val, 'val')
            + section('Кредитлар — энг паст ставкалар', cr, 'cr'))


def main():
    try:
        data = rates_src.load()
    except Exception as err:  # API ишламаса — саҳифага тегмаймиз
        print('API олинмади, ўзгариш йўқ:', err)
        return 0
    block = build(data)
    if not block:
        print('Маълумот бўш, ўзгариш йўқ')
        return 0
    page = PAGE.read_text(encoding='utf-8')
    if START not in page:
        print('Белги топилмади:', START)
        return 1
    new = re.sub(re.escape(START) + '.*?' + re.escape(END), lambda m: START + block + END, page, flags=re.S)
    if new != page:
        PAGE.write_text(new, encoding='utf-8')
        print('Ставкалар саҳифаси янгиланди')
    else:
        print('Ўзгариш йўқ')
    return 0


if __name__ == '__main__':
    sys.exit(main())
