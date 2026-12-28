# Улашиш превьюси учун расмларни сайтнинг ўзига (GitHub Pages CDN) кўчиради.
# Facebook/LinkedIn расмни секин PythonAnywhere'дан эмас, тез CDN'дан олади ва
# og:image:width/height берилгани учун превьюни дарҳол чизади.
import hashlib, os, urllib.request, io

DIR = 'og'
SITE = 'https://bmaslahatchi.uz'

def local(src, fallback):
    """src — расм URL. Қайтаради: (url, width, height). Хато бўлса fallback."""
    if not src:
        return fallback
    os.makedirs(DIR, exist_ok=True)
    name = hashlib.sha1(src.encode()).hexdigest()[:16] + '.jpg'
    path = f'{DIR}/{name}'
    try:
        from PIL import Image
        if not os.path.exists(path):
            req = urllib.request.Request(src, headers={'User-Agent': 'bmaslahatchi-build'})
            with urllib.request.urlopen(req, timeout=60) as r:
                im = Image.open(io.BytesIO(r.read()))
            im = im.convert('RGB')
            if im.width > 1200:
                im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
            im.save(path, 'JPEG', quality=85, optimize=True, progressive=True)
        with Image.open(path) as im:
            return f'{SITE}/{path}', im.width, im.height
    except Exception as ex:
        print('Расм кўчирилмади', src, ex)
        return src, None, None

def meta(url, w, h):
    s = f'<meta property="og:image" content="{url}">\n<meta property="og:image:secure_url" content="{url}">\n<meta property="og:image:type" content="image/jpeg">'
    if w and h:
        s += f'\n<meta property="og:image:width" content="{w}">\n<meta property="og:image:height" content="{h}">'
    return s
