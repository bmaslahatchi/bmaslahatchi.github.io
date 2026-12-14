"""Ставкалар манбаи: data/rates.json (сайт репозиторийсида, Claude янгилайди).
Файл бўлмаса, бир марта API'дан олиб сақлайди."""
import json
import urllib.request
from pathlib import Path

API = 'https://bankchi.pythonanywhere.com/api/rates'
FILE = Path(__file__).resolve().parent.parent / 'data' / 'rates.json'


def load():
    if FILE.exists():
        return json.loads(FILE.read_text(encoding='utf-8'))
    req = urllib.request.Request(API, headers={'User-Agent': 'bmaslahatchi-build'})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    FILE.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    return data
