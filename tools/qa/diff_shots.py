# Before/after screenshots of one block: production vs stage, at 1440 RU, 1440 EN and 390 RU (dark theme).
# Usage: python3 diff_shots.py <page> "<JS expression returning the element>" <out.png>
#   e.g. python3 diff_shots.py / "[...document.querySelectorAll('.row')].find(r=>r.textContent.includes('Lab4U'))" row.png
# A page that is not on production yet (a draft case) shows «404 on production» in its top half.
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import C
from PIL import Image, ImageDraw, ImageFont

PAGE, EXPR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
F = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 24)
INIT = "localStorage.setItem('theme','dark');localStorage.setItem('lang','{lang}');sessionStorage.setItem('pre','1')"
port = 10600 + (sum(map(ord, OUT)) % 40) * 8
blocks = []
for w, h, lang in ((1440, 900, 'ru'), (1440, 900, 'en'), (390, 844, 'ru')):
    pair = []
    for name, base in (('Бой сейчас', 'https://andrewkuznetsov.com'), ('Стенд (после «катим»)', 'https://stage.andrewkuznetsov.com')):
        c = C(port=port, gl=True); port += 1
        try:
            c.size(w, h, dpr=2, mobile=w < 768)
            c.go(base + PAGE + f'?d={w}{lang}', init=INIT.format(lang=lang)); time.sleep(3)
            c.js("document.documentElement.style.scrollBehavior='auto'")
            found = c.js(f"!!({EXPR})")
            if not found:
                img = Image.new('RGB', (w * 2, 120), (40, 10, 10)); ImageDraw.Draw(img).text((20, 40), 'нет на этой площадке (404 или блок не найден)', fill=(255, 120, 120), font=F)
            else:
                y = c.js(f"({EXPR}).getBoundingClientRect().top+scrollY")
                c.js(f'scrollTo(0,{y - 200})'); time.sleep(3)  # let lazy images and reveals settle
                b = c.js(f"(()=>{{const r=({EXPR}).getBoundingClientRect();return [r.top,Math.min(r.height,{h - 40})]}})()")
                p = OUT + f'.{port}.png'; c.shot(p, clip={'x': 0, 'y': b[0] - 16, 'width': w, 'height': b[1] + 32}); img = Image.open(p); os.remove(p)
        finally:
            c.close()
        pair.append((name, img))
    blocks.append((f'{w}px · {lang.upper()}', pair))
W = max(im.width for _, p in blocks for _, im in p)
H = sum(sum(im.height + 56 for _, im in p) + 40 for _, p in blocks)
o = Image.new('RGB', (W, H), (10, 10, 10)); d = ImageDraw.Draw(o); y = 0
for title, p in blocks:
    d.text((20, y + 8), title, fill=(0, 170, 204), font=F); y += 40
    for name, im in p:
        d.text((20, y + 14), name, fill=(255, 255, 255), font=F); o.paste(im, (0, y + 50)); y += im.height + 56
o.save(OUT); print(OUT, o.size)
