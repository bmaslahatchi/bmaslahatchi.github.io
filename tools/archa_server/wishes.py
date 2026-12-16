# -*- coding: utf-8 -*-
"""Тилаклар арчаси (bmaslahatchi.uz) учун сервер қисми.

PythonAnywhere'даги Flask иловасига уланади:
    from wishes import bp as wishes_bp
    app.register_blueprint(wishes_bp)

Шу файл ёнида archa_key.txt бўлиши керак: ичида админ пароли (битта қатор).
Маълумотлар шу файл ёнидаги wishes.db (SQLite) га ёзилади.

Йўллар:
  GET  /api/wishes             — тасдиқланган тилаклар ва умумий сон
  POST /api/wishes             — янги тилак (текширувга тушади)
  GET/POST /api/wishes/admin   — модерация саҳифаси (парол билан)
"""
import hashlib
import hmac
import html
import json
import os
import re
import sqlite3
import time
import unicodedata

from flask import Blueprint, Response, jsonify, request

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'wishes.db')
KEY_FILE = os.path.join(HERE, 'archa_key.txt')

MIN_LEN, MAX_LEN = 3, 80
DAY = 24 * 3600
HOUR_CAP = 120          # бир соатда жами янги тилаклар чегараси (спамга қарши)
SHOW = 60               # арчага бериладиган энг охирги тасдиқланган тилаклар

# Сўкиниш ва реклама сўзлари (кичик ҳарфда, ўзакнинг бир қисми). Керак бўлса қўшинг.
BAD = [
    'хуй', 'хуё', 'хуе', 'пизд', 'ебат', 'ебан', 'ёбан', 'ебал', 'бля', 'сука', 'мудак', 'гандон',
    'xuy', 'pizd', 'blya', 'suka', 'jalab', 'жалаб', 'qanjiq', 'қанжиқ', 'skam', 'casino', 'казино',
    'kazino', '1xbet', 'mostbet', 'bet', 'порно', 'porno', 'sex', 'секс', 'onlyfans',
]
LINK = re.compile(r'(https?://|www\.|t\.me|@\w{3,}|\.(com|uz|ru|net|org|me|io)\b|\d{7,})', re.I)

bp = Blueprint('wishes', __name__)


def db():
    c = sqlite3.connect(DB, timeout=10)
    c.row_factory = sqlite3.Row
    c.execute('''CREATE TABLE IF NOT EXISTS wishes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        text TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',
        lang TEXT, who TEXT, cid TEXT, created INTEGER, decided INTEGER)''')
    c.execute('CREATE INDEX IF NOT EXISTS w_status ON wishes(status, id)')
    c.execute('CREATE INDEX IF NOT EXISTS w_who ON wishes(who, created)')
    return c


def admin_key():
    try:
        with open(KEY_FILE, encoding='utf-8') as f:
            return f.read().strip()
    except OSError:
        return ''


def visitor():
    ip = request.headers.get('X-Real-IP') or (request.headers.get('X-Forwarded-For') or '').split(',')[0].strip() or request.remote_addr or ''
    salt = admin_key() or 'archa'
    return hashlib.sha256((salt + '|' + ip).encode()).hexdigest()[:24]


def clean(t):
    t = unicodedata.normalize('NFC', str(t or ''))
    t = ''.join(ch for ch in t if unicodedata.category(ch)[0] != 'C')
    return re.sub(r'\s+', ' ', t).strip()


def bad(t):
    low = t.lower()
    if LINK.search(t):
        return True
    words = re.findall(r'\w+', low)
    for b in BAD:
        if b == 'bet':
            if 'bet' in words:
                return True
        elif b in low:
            return True
    if re.search(r'(.)\1{6,}', low):
        return True
    return False


def cors(resp):
    resp.headers['Access-Control-Allow-Origin'] = '*'
    resp.headers['Cache-Control'] = 'no-store'
    return resp


def out(obj, code=200):
    return cors(jsonify(obj)), code


@bp.route('/api/wishes', methods=['GET'])
def list_wishes():
    c = db()
    try:
        rows = c.execute("SELECT id, text FROM wishes WHERE status='approved' ORDER BY id DESC LIMIT ?", (SHOW,)).fetchall()
        n = c.execute("SELECT COUNT(*) FROM wishes WHERE status IN ('approved','pending')").fetchone()[0]
    finally:
        c.close()
    return out({'count': n, 'items': [{'id': r['id'], 't': r['text']} for r in rows]})


@bp.route('/api/wishes', methods=['POST'])
def add_wish():
    try:
        data = json.loads(request.get_data(as_text=True) or '{}')
    except ValueError:
        return out({'err': 'bad'}, 400)
    if not isinstance(data, dict):
        return out({'err': 'bad'}, 400)
    if data.get('hp'):            # бот тўлдирадиган яширин майдон
        return out({'ok': 1, 'status': 'pending'})
    t = clean(data.get('t'))
    if len(t) < MIN_LEN or len(t) > MAX_LEN:
        return out({'err': 'len'}, 400)
    if bad(t):
        return out({'err': 'bad'}, 400)
    lang = str(data.get('lang') or '')[:4]
    cid = re.sub(r'[^\w-]', '', str(data.get('c') or ''))[:40]
    who, now = visitor(), int(time.time())
    c = db()
    try:
        q = "SELECT MAX(created) FROM wishes WHERE created > ? AND (who = ?" + (" OR cid = ?)" if cid else ")")
        args = (now - DAY, who, cid) if cid else (now - DAY, who)
        last = c.execute(q, args).fetchone()[0]
        if last:
            return out({'err': 'limit', 'wait': DAY - (now - last)}, 429)
        if c.execute('SELECT COUNT(*) FROM wishes WHERE created > ?', (now - 3600,)).fetchone()[0] >= HOUR_CAP:
            return out({'err': 'busy'}, 503)
        cur = c.execute('INSERT INTO wishes(text, status, lang, who, cid, created) VALUES (?,?,?,?,?,?)',
                        (t, 'pending', lang, who, cid, now))
        c.commit()
        wid = cur.lastrowid
        n = c.execute("SELECT COUNT(*) FROM wishes WHERE status IN ('approved','pending')").fetchone()[0]
    finally:
        c.close()
    return out({'ok': 1, 'id': wid, 'status': 'pending', 'count': n})


PAGE = '''<!doctype html><html lang="uz"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Тилаклар арчаси — модерация</title>
<style>body{font:15px system-ui,sans-serif;margin:0;background:#FBF8F1;color:#0F2346}main{max-width:760px;margin:auto;padding:16px}
h1{font-size:20px}h2{font-size:16px;margin-top:26px}.w{display:flex;gap:10px;align-items:center;background:#fff;border:1px solid #ECE6D8;border-radius:12px;padding:10px 12px;margin:8px 0}
.w p{flex:1;margin:0;word-break:break-word}.w small{color:#8a8f99;display:block}button{font:600 14px system-ui;border:0;border-radius:9px;padding:9px 12px;cursor:pointer}
.ok{background:#1f7a3a;color:#fff}.no{background:#eee;color:#7a1f1f}input{font:16px system-ui;padding:10px;border:1px solid #ccc;border-radius:9px}
.m{background:#0E2A5C;color:#E6C47A;border-radius:10px;padding:8px 12px;display:inline-block}</style><main>%s</main></html>'''


def form(key, wid, act, label, cls):
    return ('<form method="post" style="margin:0"><input type="hidden" name="key" value="%s">'
            '<input type="hidden" name="id" value="%d"><input type="hidden" name="a" value="%s">'
            '<button class="%s">%s</button></form>') % (html.escape(key), wid, act, cls, label)


def row(r, key, acts):
    when = time.strftime('%d.%m %H:%M', time.gmtime((r['created'] or 0) + 5 * 3600))
    btns = ''.join(form(key, r['id'], a, l, c) for a, l, c in acts)
    return '<div class="w"><p>%s<small>№%d · %s · %s</small></p>%s</div>' % (
        html.escape(r['text']), r['id'], when, html.escape(r['lang'] or ''), btns)


@bp.route('/api/wishes/admin', methods=['GET', 'POST'])
def admin():
    key = admin_key()
    given = request.form.get('key', '')
    if not key:
        return Response(PAGE % '<h1>archa_key.txt топилмади</h1><p>wishes.py ёнида archa_key.txt файлини очиб, ичига парол ёзинг.</p>', mimetype='text/html')
    if request.method == 'GET' or not hmac.compare_digest(given, key):
        msg = '<p class="m">Парол нотўғри</p>' if request.method == 'POST' else ''
        return Response(PAGE % ('<h1>Тилаклар арчаси</h1>%s<form method="post"><input type="password" name="key" placeholder="Парол" autofocus> '
                                '<button class="ok">Кириш</button></form>' % msg), mimetype='text/html')
    c = db()
    note = ''
    try:
        a, wid = request.form.get('a'), request.form.get('id', '')
        if a in ('approve', 'reject', 'pending') and wid.isdigit():
            st = {'approve': 'approved', 'reject': 'rejected', 'pending': 'pending'}[a]
            c.execute('UPDATE wishes SET status=?, decided=? WHERE id=?', (st, int(time.time()), int(wid)))
            c.commit()
            note = '<p class="m">№%s → %s</p>' % (html.escape(wid), {'approved': 'арчага осилди', 'rejected': 'яширилди', 'pending': 'текширувга қайтди'}[st])
        if a == 'approve_all':
            c.execute("UPDATE wishes SET status='approved', decided=? WHERE status='pending'", (int(time.time()),))
            c.commit()
            note = '<p class="m">Барча кутаётган тилаклар арчага осилди</p>'
        pend = c.execute("SELECT * FROM wishes WHERE status='pending' ORDER BY id LIMIT 200").fetchall()
        appr = c.execute("SELECT * FROM wishes WHERE status='approved' ORDER BY id DESC LIMIT 100").fetchall()
        rej = c.execute("SELECT * FROM wishes WHERE status='rejected' ORDER BY id DESC LIMIT 30").fetchall()
        cnt = {s: c.execute('SELECT COUNT(*) FROM wishes WHERE status=?', (s,)).fetchone()[0] for s in ('pending', 'approved', 'rejected')}
    finally:
        c.close()
    body = ['<h1>Тилаклар арчаси</h1>', note,
            '<p>Кутмоқда: <b>%d</b> · Арчада: <b>%d</b> · Яширилган: <b>%d</b></p>' % (cnt['pending'], cnt['approved'], cnt['rejected']),
            '<form method="post"><input type="hidden" name="key" value="%s"><button class="no">Янгилаш</button></form>' % html.escape(key),
            '<h2>Текширувни кутаётганлар</h2>']
    body += [row(r, key, [('approve', 'Арчага', 'ok'), ('reject', 'Яшириш', 'no')]) for r in pend] or ['<p>Ҳозирча йўқ.</p>']
    if pend:
        body.append(form(key, 0, 'approve_all', 'Ҳаммасини арчага осиш', 'ok'))
    body.append('<h2>Арчада</h2>')
    body += [row(r, key, [('reject', 'Яшириш', 'no')]) for r in appr] or ['<p>Ҳозирча йўқ.</p>']
    body.append('<h2>Яширилганлар</h2>')
    body += [row(r, key, [('approve', 'Арчага', 'ok')]) for r in rej] or ['<p>Йўқ.</p>']
    resp = Response(PAGE % ''.join(body), mimetype='text/html')
    resp.headers['Cache-Control'] = 'no-store'
    resp.headers['X-Robots-Tag'] = 'noindex'
    return resp
