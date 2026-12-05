"""Кунлик пост: data/kunlik.png (1080×1350) ва /kunlik/ саҳифаси.

Маълумот: data/kurs.json (Марказий банк курси) ва stavkalar/index.html'даги энг юқори омонатлар.
Telegram ёки Instagram'га қўйиш учун тайёр расм ва матн. Маълумот ўзгармаса, расм қайта ясалмайди.
"""
import html
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIRS = ['/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/dejavu', '/usr/share/fonts/TTF']
NAVY, NAVY2, GOLD, CREAM, WHITE, MUTED = (14, 42, 92), (10, 31, 69), (230, 196, 122), (251, 248, 241), (255, 255, 255), (201, 211, 230)


def font(bold, size):
    name = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    for d in FONT_DIRS:
        p = Path(d) / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    raise SystemExit('Шрифт топилмади (fonts-dejavu-core керак)')


def top_deposits():
    s = (ROOT / 'stavkalar' / 'index.html').read_text(encoding='utf-8')
    block = re.search(r'<!--STATIC-RATES-->(.*?)<!--/STATIC-RATES-->', s, re.S)
    if not block:
        return []
    first = block.group(1).split('<h2', 2)
    part = first[1] if len(first) > 1 else block.group(1)
    out = []
    for m in re.finditer(r'<b>([^<]+)</b>(?:<span>([^<]*)</span>)?</span><span class="r g[^"]*">([^<]+)</span>', part):
        out.append((html.unescape(m.group(1)), html.unescape(m.group(2) or ''), html.unescape(m.group(3))))
        if len(out) == 3:
            break
    return out


def fmt(v):
    return f'{v:,.2f}'.replace(',', ' ').replace('.', ',')


def main():
    kp = ROOT / 'data' / 'kurs.json'
    if not kp.exists():
        print('kurs.json йўқ')
        return 0
    k = json.loads(kp.read_text(encoding='utf-8'))
    cur = {x['ccy']: x for x in k['items']}
    deps = top_deposits()
    sig = json.dumps([k['date'], [(c, cur[c]['rate']) for c in ('USD', 'EUR', 'RUB') if c in cur], deps], ensure_ascii=False)
    meta = ROOT / 'data' / 'kunlik.json'
    if meta.exists() and json.loads(meta.read_text(encoding='utf-8')).get('sig') == sig and (ROOT / 'data' / 'kunlik.png').exists():
        print('Ўзгариш йўқ')
        return 0

    W, H = 1080, 1350
    im = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(H):  # юмшоқ вертикал градиент
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3)))
    d.text((70, 70), 'БУГУНГИ КУРСЛАР', font=font(True, 58), fill=WHITE)
    d.text((70, 145), f'Марказий банк расмий курси · {k["date"]}', font=font(False, 30), fill=MUTED)
    y = 230
    for c in ('USD', 'EUR', 'RUB'):
        if c not in cur:
            continue
        x = cur[c]
        d.rounded_rectangle([60, y, 650, y + 120], radius=26, fill=(26, 58, 114), outline=(58, 94, 158), width=2)
        d.text((95, y + 30), c, font=font(True, 48), fill=GOLD)
        d.text((230, y + 10), fmt(x['rate']) + ' сўм', font=font(True, 46), fill=WHITE)
        diff = x.get('diff') or 0
        arrow = '▲ +' if diff > 0 else '▼ ' if diff < 0 else ''
        d.text((232, y + 72), f'{arrow}{fmt(diff)}', font=font(False, 26), fill=(134, 214, 160) if diff > 0 else (255, 150, 140) if diff < 0 else MUTED)
        y += 140
    mascot = ROOT / 'bv-telefon.webp'
    if mascot.exists():
        m = Image.open(mascot).convert('RGBA')
        m.thumbnail((380, 450))
        im.paste(m, (W - m.width - 30, 210), m)
    y = max(y, 700) + 10
    d.text((70, y), 'ЭНГ ЮҚОРИ ОМОНАТЛАР (сўм)', font=font(True, 40), fill=GOLD)
    y += 70
    if deps:
        for i, (bank, name, rate) in enumerate(deps, 1):
            d.rounded_rectangle([60, y, W - 60, y + 100], radius=24, fill=CREAM)
            d.text((95, y + 27), f'{i}. {bank}', font=font(True, 38), fill=NAVY)
            d.text((W - 95, y + 25), rate[:16], font=font(True, 42), fill=(30, 122, 58), anchor='ra')
            y += 118
    else:
        d.text((70, y), 'Ставкалар: bmaslahatchi.uz/stavkalar', font=font(False, 34), fill=WHITE)
        y += 60
    d.text((70, H - 150), 'Шартларни банк билан аниқлаштиринг.', font=font(False, 28), fill=MUTED)
    d.text((70, H - 100), '@bankchimaslahati  ·  bmaslahatchi.uz', font=font(True, 36), fill=WHITE)
    (ROOT / 'data').mkdir(exist_ok=True)
    im.save(ROOT / 'data' / 'kunlik.png', optimize=True)

    lines = [f'💱 Бугунги курслар ({k["date"]}, Марказий банк):']
    for c in ('USD', 'EUR', 'RUB'):
        if c in cur:
            lines.append(f'▪️ {c}: {fmt(cur[c]["rate"])} сўм')
    if deps:
        lines.append('')
        lines.append('🏦 Энг юқори омонат ставкалари:')
        for i, (bank, name, rate) in enumerate(deps, 1):
            lines.append(f'{i}. {bank}{" «" + name.strip("«»") + "»" if name else ""} — {rate}')
    lines += ['', '📊 Барча ставкалар: bmaslahatchi.uz/stavkalar', '@bankchimaslahati']
    text = '\n'.join(lines)
    meta.write_text(json.dumps({'sig': sig, 'text': text}, ensure_ascii=False), encoding='utf-8')
    page = f'''<!doctype html><html lang="uz-Cyrl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Кунлик пост — bmaslahatchi.uz</title>
<meta name="robots" content="noindex">
<link rel="stylesheet" href="/assets/news.css">
<style>.kp img{{ width:100%; max-width:540px; height:auto; border-radius:18px; display:block; }} .kp textarea{{ width:100%; max-width:540px; min-height:260px; box-sizing:border-box; font:15px/1.5 Inter,sans-serif; padding:12px; border:1.5px solid #E2D8C3; border-radius:14px; }} .kp .rcta{{ margin:12px 10px 12px 0; }}</style>
</head><body class="pg"><main class="wrap kp">
<a class="back" href="/">← Бош саҳифа</a>
<h1 class="pt">Кунлик пост</h1>
<p class="lead">Ҳар куни ўзи янгиланади. Расмни юклаб олинг, матнни нусхаланг ва каналга қўйинг.</p>
<img src="/data/kunlik.png?v={html.escape(k['date'])}" alt="Бугунги курслар ва омонат ставкалари" width="1080" height="1350">
<p><a class="rcta" href="/data/kunlik.png" download="bankchi-kunlik.png">Расмни юклаб олиш</a></p>
<textarea id="tx" readonly>{html.escape(text)}</textarea>
<p><button class="rcta" type="button" onclick="var t=document.getElementById('tx');t.select();try{{navigator.clipboard.writeText(t.value)}}catch(e){{document.execCommand('copy')}};this.textContent='Нусхаланди ✓'">Матнни нусхалаш</button></p>
</main></body></html>
'''
    (ROOT / 'kunlik').mkdir(exist_ok=True)
    (ROOT / 'kunlik' / 'index.html').write_text(page, encoding='utf-8')
    print('Кунлик пост тайёр:', k['date'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
