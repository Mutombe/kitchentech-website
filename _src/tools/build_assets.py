"""Convert Kitchen Tech source photos and the logo into web assets.

Usage:  python -P _src/tools/build_assets.py <raw_photo_folder> <logo.png>
Output: assets/img/*.webp, assets/img/mark.png, favicon.png (project root)

The photos are the company's own project photos from the kitchentech.co.zw media library.
PHOTOS maps an output name to (source file, max width). Edit it to swap an image, then re-run.
"""
import os, sys
from PIL import Image, ImageOps

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
OUT = os.path.join(ROOT, 'assets', 'img')

PHOTOS = {
    # kitchens
    'k-ebony-slats':       ('20241210_204359-scaled.jpg', 1800),
    'k-ebony-slats-2':     ('20241210_204413-scaled.jpg', 1400),
    'k-ebony-hob':         ('20241210_204426-scaled.jpg', 1400),
    'k-sage-marble':       ('20250531_145621-scaled.jpg', 1800),
    'k-sage-island':       ('20250531_145630-scaled.jpg', 1400),
    'k-sage-wide':         ('20250531_145636-scaled.jpg', 1400),
    'k-sage-open':         ('20250531_145643-scaled.jpg', 1400),
    'k-graphite-glow':     ('20241029_095706-scaled.jpg', 1800),
    'k-graphite-glow-2':   ('20241029_095713-scaled.jpg', 1400),
    'k-midnight-gloss':    ('20230802_124019-scaled.jpg', 1800),
    'k-midnight-gloss-2':  ('20230802_124005-scaled.jpg', 1400),
    'k-midnight-hob':      ('20230802_124032-scaled.jpg', 1400),
    'k-midnight-led':      ('20230802_124047-scaled.jpg', 1400),
    'k-waterfall':         ('20221028_124228-scaled.jpg', 1400),
    'k-waterfall-2':       ('20221028_124242-scaled.jpg', 1400),
    'k-marble-island':     ('20221025_175719-scaled.jpg', 1400),
    'k-tall-ovens':        ('20221025_175813-scaled.jpg', 1400),
    'k-corner-carousel':   ('20221025_175836-scaled.jpg', 1000),
    'k-herringbone':       ('20240524_091218-scaled.jpg', 1400),
    'k-herringbone-2':     ('20240524_090434-scaled.jpg', 1400),
    'k-herringbone-tall':  ('20240524_091228-scaled.jpg', 1200),
    'k-slatted-island':    ('20241031_093548-scaled.jpg', 1400),
    'k-slatted-island-2':  ('20241031_093614-scaled.jpg', 1400),
    'k-slatted-pendants':  ('20241031_093804-scaled.jpg', 1400),
    'k-slatted-galley':    ('20241031_093736-scaled.jpg', 1400),
    'k-white-gloss':       ('20240114_144245-scaled.jpg', 1400),
    'k-white-gloss-2':     ('20240114_144257-scaled.jpg', 1400),
    'k-timber-island':     ('20231103_145113-scaled.jpg', 1400),
    'k-timber-island-2':   ('20231103_145128-scaled.jpg', 1400),
    'k-concrete-island':   ('20231103_145106-scaled.jpg', 1400),
    'k-grey-gloss':        ('20241111_191130-scaled.jpg', 1400),
    'k-grey-gloss-2':      ('20241111_191205-scaled.jpg', 1400),
    'k-black-granite':     ('20240718_154445-scaled.jpg', 1400),
    'k-black-granite-2':   ('20240718_154519-scaled.jpg', 1400),
    'k-black-granite-3':   ('20240718_154542-scaled.jpg', 1400),
    'k-copper-pendants':   ('20240103_162848-scaled.jpg', 1400),
    'k-navy-bar':          ('20240717_152238-scaled.jpg', 1200),
    'k-fluted-grey':       ('20240508_144917-scaled.jpg', 1400),
    'k-fluted-grey-2':     ('20240508_144931-scaled.jpg', 1400),
    'k-slatted-classic':   ('20230524_140202-scaled.jpg', 1400),
    'k-u-shape':           ('20211216_121104-scaled.jpg', 1400),
    'k-galley-window':     ('20211216_121019-scaled.jpg', 1400),
    'k-sand-island':       ('20230820_150831-scaled.jpg', 1200),
    'k-steel-handles':     ('SmartSelect_20231004_204223_Gallery.jpg', 1080),
    # bedrooms, closets, studies
    'c-walkin-corridor':   ('IMG-20230204-WA0005.jpg', 1024),
    'c-walkin-island':     ('IMG-20230204-WA0002.jpg', 1024),
    'c-walkin-shelves':    ('IMG-20230204-WA0004.jpg', 1024),
    'c-walkin-vanity':     ('IMG-20230204-WA0007.jpg', 1024),
    'c-shoe-wall':         ('SmartSelect_20190904-124007_Gallery.jpg', 1079),
    'c-wardrobe-diagonal': ('20240502_180430-scaled.jpg', 1400),
    'c-wardrobe-mirror':   ('20240502_180443-scaled.jpg', 1400),
    'c-study-wall':        ('20240302_143119-scaled.jpg', 1400),
    'c-sliding-mirror':    ('20240302_143159-scaled.jpg', 1400),
    'c-dresser-niche':     ('20240719_090500-scaled.jpg', 1400),
    'c-white-wardrobe':    ('20250523_155751-scaled.jpg', 1400),
    'c-ebony-wardrobe':    ('20220218_123438-scaled.jpg', 1400),
    'c-library-wall':      ('20240607_171858-scaled.jpg', 1400),
    'c-oak-corner':        ('SmartSelect_20200121-110845_Gallery.jpg', 1075),
    'c-oak-sliding':       ('SmartSelect_20200506-182024_Gallery.jpg', 1072),
    'c-ebony-full':        ('IMG-20230109-WA0019.jpg', 750),
    # bathrooms
    'b-fluted-vanity':     ('20201118_162026-scaled.webp', 1800),
    'b-marble-vanity':     ('20210309_100352-scaled.webp', 1400),
    'b-stone-wall':        ('20210813_143622-scaled.webp', 1400),
    'b-laundry-vanity':    ('20230906_140927-scaled.webp', 1400),
    'b-laundry-open':      ('20230906_140937-scaled.webp', 1400),
    'b-twin-basin':        ('20240125_112356-scaled.webp', 1400),
    'b-oak-vanity':        ('20240124_123459-scaled.webp', 1400),
    'b-white-twin':        ('20241218_100153-scaled.webp', 1400),
    'b-grey-twin':         ('20220224_094646-scaled.webp', 1400),
    'b-single-basin':      ('20240502_180117-scaled.webp', 1400),
    # TV stands and wall units
    'tv-marble-lit':       ('slcfs4dcqypp5czeqvoo-scaled.webp', 1800),
    'tv-slat-wall':        ('asxyhig5cnmfvya0xoy0-scaled.webp', 1400),
    'tv-gallery-wall':     ('t9hpk8dcw3q37ezzjpnr-scaled.webp', 1400),
    'tv-floating':         ('hh53pkts57wrx2uc8ekr-scaled.webp', 1400),
    'tv-panelled':         ('rudkpe81gul3q9tsxou5-scaled.webp', 1400),
    'tv-timber-frame':     ('eltvavgwz3ev3jd1nsfo-scaled.webp', 1400),
    'tv-stone-wall':       ('ibrkkw38nw08ujl0sxft.webp', 1074),
    'tv-fluted-shelf':     ('otiwo0htw3i17pdgyovq.webp', 1069),
}


def photos(raw):
    for name, (src, w) in PHOTOS.items():
        p = os.path.join(raw, src)
        if not os.path.exists(p):
            print('MISSING', src); continue
        im = ImageOps.exif_transpose(Image.open(p)).convert('RGB')
        if im.width > w:
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(os.path.join(OUT, name + '.webp'), 'WEBP', quality=78, method=6)
    print('photos:', len(PHOTOS))


def is_red(p):
    r, g, b, a = p
    return a > 200 and r > 170 and g < 90 and b < 90


def logos(src):
    logo = Image.open(src).convert('RGBA')
    logo = logo.crop(logo.getchannel('A').getbbox())
    logo.save(os.path.join(OUT, 'logo.webp'), 'WEBP', quality=92, method=6)
    # light version for dark grounds: charcoal (low-saturation dark) pixels become white, red stays red
    px = logo.load()
    light = logo.copy(); lp = light.load()
    for y in range(logo.height):
        for x in range(logo.width):
            r, g, b, a = px[x, y]
            if a and max(r, g, b) - min(r, g, b) < 40 and max(r, g, b) < 200:
                lp[x, y] = (255, 255, 255, a if a > 200 else a // 4)   # soft drop-shadow stays faint
    light.save(os.path.join(OUT, 'logo-light.webp'), 'WEBP', quality=92, method=6)
    # mark: the red house roundel. Fit a circle to the red disc (the "Tech" letters sit further right)
    W, H = logo.size
    cols = [sum(is_red(px[x, y]) for y in range(H)) for x in range(W)]
    x0 = next(x for x in range(W) if cols[x] > H * 0.25)
    x1 = x0
    while x1 < W - 1 and cols[x1 + 1] > 0:
        x1 += 1
    pts = [(x, y) for x in range(x0, x1 + 1) for y in range(H) if is_red(px[x, y])]
    cx = (x0 + x1) / 2
    ys = [y for x, y in pts if abs(x - cx) < 3]
    cy = (min(ys) + max(ys)) / 2
    r = max(x1 - x0, max(ys) - min(ys)) / 2 + 2
    side = int(2 * r) + 8
    sq = Image.new('RGBA', (side, side))
    sq.alpha_composite(logo.crop((int(cx - side / 2), int(cy - side / 2), int(cx - side / 2) + side, int(cy - side / 2) + side)))
    # keep only the disc (drops the outer swoosh and the tagline)
    from PIL import ImageDraw
    m = Image.new('L', (side * 4, side * 4)); ImageDraw.Draw(m).ellipse((16, 16, side * 4 - 16, side * 4 - 16), fill=255)
    m = m.resize((side, side), Image.LANCZOS)
    a = sq.getchannel('A'); a = Image.fromarray(__import__('numpy').minimum(__import__('numpy').array(a), __import__('numpy').array(m)))
    sq.putalpha(a)
    sq.resize((168, 168), Image.LANCZOS).save(os.path.join(OUT, 'mark.png'))
    sq.resize((64, 64), Image.LANCZOS).save(os.path.join(ROOT, 'favicon.png'))
    box = (cx, cy, r)
    print('logos:', logo.size, 'mark box', box)


if __name__ == '__main__':
    raw, logo_src = sys.argv[1], sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    logos(logo_src)
    photos(raw)
