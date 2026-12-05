"""Марказий банкнинг расмий валюта курсларини data/kurs.json файлига ёзади.

Манба: https://cbu.uz/uz/arkhiv-kursov-valyut/json/
Сайт (бош саҳифа ва валюта конвертери) шу файлдан ўқийди: манба ва сана билан.
Манба ишламаса, эски файл ўзгармайди.
"""
import datetime
import json
import sys
import urllib.request
from pathlib import Path

SRC = 'https://cbu.uz/uz/arkhiv-kursov-valyut/json/'
OUT = Path(__file__).resolve().parent.parent / 'data' / 'kurs.json'
TOP = ['USD', 'EUR', 'RUB', 'GBP', 'CNY', 'KZT', 'TRY', 'AED', 'JPY', 'CHF', 'KRW', 'TJS', 'KGS']


def num(v):
    try:
        return float(str(v).replace(',', '.').replace(' ', ''))
    except ValueError:
        return None


def main():
    try:
        req = urllib.request.Request(SRC, headers={'User-Agent': 'bmaslahatchi-build'})
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = json.load(r)
    except Exception as err:
        print('Курслар олинмади, ўзгариш йўқ:', err)
        return 0
    items = []
    for x in raw:
        rate, nom = num(x.get('Rate')), num(x.get('Nominal')) or 1
        if not x.get('Ccy') or not rate:
            continue
        items.append({'ccy': x['Ccy'], 'uzc': x.get('CcyNm_UZC') or x.get('CcyNm_UZ') or x['Ccy'],
                      'uz': x.get('CcyNm_UZ') or x['Ccy'], 'ru': x.get('CcyNm_RU') or x['Ccy'], 'en': x.get('CcyNm_EN') or x['Ccy'],
                      'nominal': nom, 'rate': rate, 'diff': num(x.get('Diff')) or 0})
    if len(items) < 5:
        print('Маълумот кам, ўзгариш йўқ')
        return 0
    order = {c: i for i, c in enumerate(TOP)}
    items.sort(key=lambda x: (order.get(x['ccy'], 999), x['ccy']))
    date = raw[0].get('Date', '')
    data = {'source': 'Ўзбекистон Республикаси Марказий банки', 'source_url': 'https://cbu.uz/uz/arkhiv-kursov-valyut/',
            'date': date, 'items': items}
    old = None
    if OUT.exists():
        try:
            old = json.loads(OUT.read_text(encoding='utf-8'))
        except Exception:
            old = None
    if old and old.get('date') == date and old.get('items') == items:
        print('Ўзгариш йўқ')
        return 0
    data['updated'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('Курслар янгиланди:', date, len(items), 'та валюта')
    return 0


if __name__ == '__main__':
    sys.exit(main())
