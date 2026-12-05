"""Янги ёки ўзгарган саҳифаларни Яндекс ва Bing'га IndexNow орқали хабар қилади.

Калит файли: /82af55ebb7db20599296af463611d6f0.txt (сайт илдизида). Аккаунт керак эмас.
Фойдаланиш: python tools/indexnow.py URL1 URL2 ...  (ёки аргументсиз — sitemap'даги барча манзиллар)
"""
import json
import re
import sys
import urllib.request

KEY = '82af55ebb7db20599296af463611d6f0'
HOST = 'bmaslahatchi.uz'


def main():
    urls = sys.argv[1:]
    if not urls:
        urls = re.findall(r'<loc>([^<]+)</loc>', open('sitemap.xml', encoding='utf-8').read())
    urls = [u.replace('&amp;', '&') for u in urls if HOST in u][:10000]
    if not urls:
        print('Юбориладиган манзил йўқ')
        return 0
    body = json.dumps({'host': HOST, 'key': KEY, 'keyLocation': f'https://{HOST}/{KEY}.txt', 'urlList': urls}).encode()
    for api in ('https://yandex.com/indexnow', 'https://api.indexnow.org/indexnow'):
        try:
            req = urllib.request.Request(api, data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
            with urllib.request.urlopen(req, timeout=30) as r:
                print(api, r.status, len(urls), 'та манзил')
        except Exception as err:
            print(api, 'хато:', err)
    return 0


if __name__ == '__main__':
    sys.exit(main())
