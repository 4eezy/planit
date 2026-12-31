"""Renders the 3D phones: python3 tools/phones.py <folder of 1320x2868 screens>. Needs Pillow and Playwright."""
import sys, io, base64, pathlib
from PIL import Image, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).parent; OUT = HERE.parent / 'img'; SRC = pathlib.Path(sys.argv[1])
# name: (screen, pitch, yaw, roll)
POSES = {
  'hero-front': ('discover', 6, -20, 5), 'hero-back': ('feed', 6, 20, -5),
  'plan': ('plan-forty', 6, 22, -4), 'search': ('search', 6, -22, 4),
  'builder': ('builder', 6, 22, -4), 'map': ('map', 6, -22, 4),
}
ONLY = sys.argv[2:]
def screen(n):
    im = Image.open(SRC / f'{n}.png').convert('RGB'); assert im.size == (1320, 2868)
    if n == 'builder':  # this capture has no Dynamic Island
        k = 4; m = Image.new('L', (376*k, 111*k)); ImageDraw.Draw(m).rounded_rectangle((0, 0, 376*k-1, 111*k-1), 55.5*k, fill=255)
        im.paste((0, 0, 0), (472, 41), m.resize((376, 111), Image.LANCZOS))
    b = io.BytesIO(); im.save(b, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist']); pg = b.new_page()
    pg.goto((HERE / 'phone.html').resolve().as_uri())
    for name, (scr, *rot) in POSES.items():
        if ONLY and name not in ONLY: continue
        W, H = 1500, 2550
        u = pg.evaluate('([s,W,H,r,v])=>render(s,W,H,r,v)', [screen(scr), W, H, rot, [-60, 102, 120, 620]])
        im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA')
        bb = im.getchannel('A').getbbox(); im = im.crop(bb); print(name, bb, im.size, im.size[1]/im.size[0])
        for w in (480, 720, 1000):
            o = im.resize((w, round(w*im.height/im.width)), Image.LANCZOS)
            o.save(OUT / f'{name}-{w}.avif', quality=62, speed=3); o.save(OUT / f'{name}-{w}.webp', quality=82, method=6)
        # shadow: padded 30% of the phone's width on every side
        w = 200; a = im.getchannel('A').resize((w, round(w*im.height/im.width))); pad = 60
        def layer(blur, dy, k):
            s = Image.new('L', (w+2*pad, a.height+2*pad)); s.paste(a, (pad, pad+dy)); return s.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v*k))
        from PIL import ImageChops
        s = ImageChops.lighter(layer(17, 20, .42), layer(5, 5, .30))
        sh = Image.new('RGBA', s.size, (10, 16, 34, 0)); sh.putalpha(s); sh.save(OUT / f'{name}-shadow.webp', quality=70)
    b.close()
