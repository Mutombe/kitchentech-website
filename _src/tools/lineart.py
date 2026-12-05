"""Generates the decorative interiors line art as seamless, horizontally tiling SVGs.

  assets/img/lineart-site.svg   pencil-sketch interiors panorama: walls, windows and cabinetry (back),
                                islands, bar stools, pendants and furniture (middle), floor and plants (front)
  assets/img/lineart-tools.svg  row of outlined kitchen and joinery icons with soft brand-colour offset fills
  assets/img/pat-*.svg          corner motifs for the How-we-deliver cards (kitchen plan, cabinet elevation, gauge)

Usage: python _src/tools/lineart.py
Every stroke is jittered and drawn twice at different weights to read as pencil, not vector.
"""
import math, os, random

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'img')


class Sketch:
    """Collects line segments and emits them as jittered quadratic paths."""

    def __init__(self, seed, jitter=0.7):
        self.segs, self.circles, self.R, self.j = [], [], random.Random(seed), jitter

    # primitives -------------------------------------------------------------
    def line(self, x1, y1, x2, y2):
        self.segs.append((x1, y1, x2, y2))

    def poly(self, pts, close=False):
        for a, b in zip(pts, pts[1:] + (pts[:1] if close else [])):
            self.line(*a, *b)

    def rect(self, x, y, w, h):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True)

    def circle(self, cx, cy, r):
        self.circles.append((cx, cy, r))

    def hatch(self, x, y, w, h, gap=4, ang=45):
        """Diagonal hatching clipped analytically to a rectangle."""
        t = math.tan(math.radians(ang))
        c = -h / t if ang < 90 else 0
        k = c
        while k < w:
            x1, y1 = x + k, y + h
            x2, y2 = x + k + h / t, y
            if x1 < x: y1 = y + h - (x - x1) * t; x1 = x
            if x2 > x + w: y2 = y + (x2 - (x + w)) * t; x2 = x + w
            if y1 >= y and y2 <= y + h and x2 > x1:
                self.line(x1, y1, x2, y2)
            k += gap

    def lattice(self, x1, y1, x2, y2, width, step):
        """Two parallel chords with zig-zag web (crane masts and jibs)."""
        L = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        nx, ny = -uy * width / 2, ux * width / 2
        a = [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny)]
        b = [(x1 - nx, y1 - ny), (x2 - nx, y2 - ny)]
        self.line(*a[0], *a[1]); self.line(*b[0], *b[1])
        n = max(2, int(L / step))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            p = (x1 + (x2 - x1) * t0 + (nx if i % 2 else -nx), y1 + (y2 - y1) * t0 + (ny if i % 2 else -ny))
            q = (x1 + (x2 - x1) * t1 + (-nx if i % 2 else nx), y1 + (y2 - y1) * t1 + (-ny if i % 2 else ny))
            self.line(*p, *q)

    # output -----------------------------------------------------------------
    def _d(self, R, j):
        out = []
        for x1, y1, x2, y2 in self.segs:
            mx, my = (x1 + x2) / 2 + R.uniform(-j, j), (y1 + y2) / 2 + R.uniform(-j, j)
            out.append(f'M{x1 + R.uniform(-j, j):.1f} {y1 + R.uniform(-j, j):.1f}Q{mx:.1f} {my:.1f} {x2 + R.uniform(-j, j):.1f} {y2 + R.uniform(-j, j):.1f}')
        for cx, cy, r in self.circles:
            rr = r + R.uniform(-j, j) * .4
            out.append(f'M{cx - rr:.1f} {cy:.1f}a{rr:.1f} {rr:.1f} 0 1 0 {2 * rr:.1f} 0a{rr:.1f} {rr:.1f} 0 1 0 {-2 * rr:.1f} 0')
        return ''.join(out)

    def svg(self, color, width, opacity):
        a = self._d(random.Random(self.R.random()), self.j)
        b = self._d(random.Random(self.R.random()), self.j * 1.6)   # second, lighter pencil pass
        return (f'<path d="{a}" stroke="{color}" stroke-width="{width}" opacity="{opacity}"/>'
                f'<path d="{b}" stroke="{color}" stroke-width="{width * .55:.2f}" opacity="{opacity * .55:.2f}"/>')


# =============================================================================
# INTERIORS PANORAMA
# =============================================================================
W, H, G = 1800, 340, 318          # tile width, height, floor line
CEIL = 16                         # ceiling line
CT = 206                          # wall-run worktop height
WASH = []


def wash(x, y, w, h, c='#ecebe8'):
    WASH.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{c}"/>')


def door(s, x, y, w, h, hinge='l', glass=False, knob='v'):
    s.rect(x, y, w, h)
    if glass:
        s.rect(x + 5, y + 5, w - 10, h - 10)
        s.line(x + 9, y + h - 12, x + w - 12, y + 9)
    hx = x + w - 6 if hinge == 'l' else x + 6
    if knob == 'v':
        s.line(hx, y + h * .35 if y > CT else y + h - 22, hx, (y + h * .35 if y > CT else y + h - 22) + 14)
    else:
        s.line(x + w / 2 - 8, y + 6, x + w / 2 + 8, y + 6)


def base_run(s, R, x, w, hob=None, sink=None):
    """worktop + base units, plinth, optional hob and sink with gooseneck tap"""
    s.rect(x, CT, w, 8); wash(x, CT, w, G - CT, '#e9e7e3')
    s.line(x, G - 9, x + w, G - 9)
    xx = x + 2
    while xx < x + w - 24:
        uw = min(R.choice([40, 50, 60]), x + w - 2 - xx)
        if uw < 24:
            break
        if R.random() < .45:                                              # drawer stack
            ys = [CT + 10, CT + 36, CT + 66, G - 10]
            for y0, y1 in zip(ys, ys[1:]):
                s.rect(xx, y0, uw - 2, y1 - y0 - 2); s.line(xx + uw / 2 - 9, y0 + 7, xx + uw / 2 + 7, y0 + 7)
        else:
            door(s, xx, CT + 10, uw - 2, G - CT - 20, hinge=R.choice('lr'), knob='h')
        xx += uw
    if hob is not None:
        s.line(hob - 26, CT - 2, hob + 26, CT - 2)
        for k in (-14, 0, 14):
            s.circle(hob + k, CT + 18, 2.4)
    if sink is not None:
        s.line(sink - 22, CT - 1, sink + 22, CT - 1)
        tap = [(sink + 10 + 12 * math.cos(math.pi * t / 10), CT - 30 - 12 * math.sin(math.pi * t / 10)) for t in range(11)]
        s.line(sink + 22, CT - 2, sink + 22, CT - 30); s.poly(tap); s.line(sink - 2, CT - 30, sink - 2, CT - 22)


def uppers(s, R, x, n, w=40, glass=()):
    y, h = 64, 82
    wash(x, y, n * w, h)
    for i in range(n):
        door(s, x + i * w, y, w - 2, h, hinge='l' if i % 2 else 'r', glass=i in glass)
    s.line(x - 4, y + h + 6, x + n * w + 4, y + h + 6)                   # under-cabinet light rail


def hood(s, cx):
    s.poly([(cx - 36, 150), (cx + 36, 150), (cx + 30, 134), (cx - 30, 134)], close=True)
    s.rect(cx - 12, CEIL, 24, 118)
    s.line(cx - 28, 146, cx + 28, 146)


def shelves(s, R, x, w, rows=(84, 126)):
    for y in rows:
        s.line(x, y, x + w, y); s.line(x, y + 4, x + w, y + 4)
        xx = x + 6
        while xx < x + w - 10:
            k = R.random()
            if k < .35:                                                       # jar
                h = R.randint(12, 20); s.rect(xx, y - h, 10, h); s.line(xx - 1, y - h - 3, xx + 11, y - h - 3); xx += 16
            elif k < .6:                                                      # books
                for _ in range(R.randint(3, 5)):
                    h = R.randint(14, 22); s.rect(xx, y - h, 4, h); xx += 5
                xx += 6
            elif k < .8:                                                      # trailing plant
                s.poly([(xx, y), (xx + 3, y - 10), (xx + 13, y - 10), (xx + 16, y)]); s.poly([(xx + 4, y - 10), (xx - 2, y + 8), (xx - 4, y + 20)])
                s.poly([(xx + 8, y - 10), (xx + 4, y - 22), (xx + 12, y - 28)]); s.poly([(xx + 12, y - 10), (xx + 18, y + 6)]); xx += 24
            else:                                                             # bowl
                s.poly([(xx, y - 8), (xx + 4, y), (xx + 16, y), (xx + 20, y - 8)]); s.line(xx, y - 8, xx + 20, y - 8); xx += 26


def tall_unit(s, x, kind):
    wash(x, 40, 70, G - 40)
    s.rect(x, 40, 70, G - 50); s.line(x, G - 9, x + 70, G - 9)
    if kind == 'ovens':
        for y in (110, 168):
            s.rect(x + 6, y, 58, 48); s.rect(x + 12, y + 12, 46, 28); s.line(x + 14, y + 6, x + 56, y + 6)
        door(s, x + 2, 44, 66, 60, glass=False); door(s, x + 2, 222, 66, G - 234)
    else:                                                                    # fridge
        s.rect(x + 3, 44, 64, 130); s.rect(x + 3, 176, 64, G - 188)
        s.line(x + 60, 120, x + 60, 160); s.line(x + 60, 184, x + 60, 230)
        s.rect(x + 12, 70, 18, 28)                                           # water dispenser


def window(s, x, w, y0=44, y1=176):
    s.rect(x, y0, w, y1 - y0); s.rect(x + 4, y0 + 4, w - 8, y1 - y0 - 8)
    s.line(x + w / 2, y0 + 4, x + w / 2, y1 - 4)
    for y in range(int(y0 + 12), int(y0 + (y1 - y0) * .45), 6):              # half-drawn blind
        s.line(x + 6, y, x + w - 6, y)
    s.line(x - 8, y1 + 4, x + w + 8, y1 + 4)


def pendant(s, cx, drop, r=16):
    s.line(cx, CEIL, cx, drop)
    pts = [(cx - r + 2 * r * i / 14, drop + 2 + math.sin(math.pi * i / 14) * -r * .9 + r * .9) for i in range(15)]
    s.poly([(cx - r, drop + r * .9 + 2), (cx - r * .3, drop), (cx + r * .3, drop), (cx + r, drop + r * .9 + 2)])
    s.line(cx - r, drop + r * .9 + 2, cx + r, drop + r * .9 + 2)
    s.circle(cx, drop + r * .9 + 6, 4)
    WASH.append(f'<path d="M{cx - r} {drop + r * .9 + 2}L{cx - r * .3} {drop}H{cx + r * .3}L{cx + r} {drop + r * .9 + 2}Z" fill="#f4cfcb"/>')
    WASH.append(f'<path d="M{cx - r * 1.4} {G}L{cx - r * .8} {drop + r + 6}H{cx + r * .8}L{cx + r * 1.4} {G}Z" fill="#fbecd9" opacity=".55"/>')


def island(s, R, x, w):
    top = 232
    s.rect(x - 6, top, w + 12, 9)
    for ex in (x - 6, x + w - 6):                                            # waterfall ends with veins
        s.rect(ex, top + 9, 12, G - top - 9)
        s.poly([(ex + 3, top + 16), (ex + 8, top + 34), (ex + 4, top + 52), (ex + 9, top + 70)])
    xx = x + 10
    while xx < x + w - 16:                                                   # fluted / slatted front
        s.line(xx, top + 13, xx, G - 6); xx += 6
    WASH.append(f'<rect x="{x - 6}" y="{top}" width="{w + 12}" height="{G - top}" fill="#efedea"/>')


def stool(s, cx):
    s.poly([(cx - 15, 262), (cx - 12, 256), (cx + 12, 256), (cx + 15, 262)], close=True)
    s.poly([(cx - 9, 256), (cx - 7, 236), (cx + 7, 236), (cx + 9, 256)])     # backrest
    s.line(cx, 262, cx, G - 3); s.line(cx - 13, G, cx + 13, G)
    s.line(cx - 8, 292, cx + 8, 292)


def tv_wall(s, R, x, w):
    wash(x, 34, w, G - 70)
    xx = x
    while xx <= x + w:
        s.line(xx, 34, xx, G - 36); xx += 7
    s.rect(x + w * .2, 104, w * .6, w * .32)                                # TV
    s.rect(x + w * .2 + 4, 108, w * .6 - 8, w * .32 - 8)
    s.rect(x + 10, G - 62, w - 20, 22)                                     # floating console
    for k in range(1, 4):
        s.line(x + 10 + k * (w - 20) / 4, G - 62, x + 10 + k * (w - 20) / 4, G - 40)
    s.circle(x + 36, G - 72, 6); s.rect(x + w - 50, G - 80, 10, 18)         # ornaments


def wardrobe(s, x, n=4, w=46):
    wash(x, 30, n * w, G - 30)
    for i in range(n):
        dx = x + i * w
        s.rect(dx, 30, w - 2, G - 40)
        if i == 2:                                                           # mirror door
            s.rect(dx + 8, 52, w - 18, G - 92); s.line(dx + 12, 90, dx + 24, 70); s.line(dx + 14, 110, dx + 30, 84)
        s.line(dx + (w - 8 if i % 2 == 0 else 6), 150, dx + (w - 8 if i % 2 == 0 else 6), 200)
    s.line(x, G - 9, x + n * w, G - 9)


def plant(s, R, cx, h=70):
    s.poly([(cx - 14, G), (cx - 18, G - 30), (cx + 18, G - 30), (cx + 14, G)], close=True)
    for k in range(7):
        a = math.radians(-160 + k * 23 + R.uniform(-6, 6))
        L = h * R.uniform(.6, 1)
        mx, my = cx + math.cos(a) * L * .5, G - 30 + math.sin(a) * L * .6
        s.poly([(cx, G - 30), (mx, my), (cx + math.cos(a) * L, G - 30 + math.sin(a) * L)])


def sofa(s, x, w):
    s.rect(x, G - 46, w, 30); s.rect(x - 10, G - 56, 14, 44); s.rect(x + w - 4, G - 56, 14, 44)
    s.rect(x + 4, G - 80, w - 8, 34)
    for k in range(1, 3):
        s.line(x + k * w / 3, G - 46, x + k * w / 3, G - 18); s.line(x + k * w / 3, G - 80, x + k * w / 3, G - 48)
    s.line(x, G - 12, x, G); s.line(x + w, G - 12, x + w, G)


def site_svg():
    R = random.Random(11)
    far, back, mid, front = Sketch(4, .5), Sketch(1, .6), Sketch(2, .8), Sketch(3, .7)
    WASH.clear()
    # far: ceiling, downlights, wall tiles
    far.line(0, CEIL, W, CEIL); far.line(0, CEIL + 8, W, CEIL + 8)
    for x in range(60, W, 150):
        far.circle(x, CEIL + 4, 3)
    for y in range(156, CT, 12):                                             # splashback tiles behind worktops
        for x0, x1 in ((0, 430), (560, 800), (1360, W)):
            far.line(x0, y, x1, y)
            off = 12 if (y // 12) % 2 else 0
            for xx in range(x0 + off, x1, 24):
                far.line(xx, y, xx, y + 12)
    # back: wall runs and full-height joinery
    base_run(back, R, 0, 430, hob=290)
    uppers(back, R, 24, 5, glass=(1, 3)); hood(back, 290); shelves(back, R, 340, 80)
    tall_unit(back, 440, 'ovens'); tall_unit(back, 512, 'fridge')
    base_run(back, R, 590, 210, sink=690); window(back, 620, 140)
    tv_wall(back, R, 830, 250)
    wardrobe(back, 1140, 4)
    base_run(back, R, 1360, W - 1360, hob=1720)
    uppers(back, R, 1380, 4, glass=(0, 3)); window(back, 1560, 110, 40, 150); hood(back, 1720); shelves(back, R, 1640, 50, rows=(96,))
    # middle: islands, stools, pendants, lounge
    island(mid, R, 120, 270)
    for cx in (150, 205, 260, 315, 370):
        stool(mid, cx)
    for cx in (180, 255, 330):
        pendant(mid, cx, 120 + (cx % 3) * 4)
    island(mid, R, 1430, 250)
    for cx in (1460, 1520, 1580, 1640):
        stool(mid, cx)
    for cx in (1490, 1555, 1620):
        pendant(mid, cx, 128)
    sofa(mid, 880, 150)
    # front: floor, tile joints, plants
    front.line(0, G, W, G)
    k = 0
    while k < W:
        d = R.choice([8, 14, 30, 60]); front.line(k, G + 9, k + d, G + 9); k += d + R.choice([10, 16, 26])
    for px in (560, 815, 1110, 1335):
        plant(front, R, px, R.randint(56, 86))
    wash_svg = f'<g opacity=".6">{"".join(WASH)}</g>'
    body = wash_svg + far.svg('#c3c3c6', .8, .4) + back.svg('#9d9fa4', 1.0, .6) + mid.svg('#7f8288', 1.25, .78) + front.svg('#7f8288', 1.2, .7)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round">{body}</svg>')


# =============================================================================
# KITCHEN & JOINERY ICON ROW
# =============================================================================
TW, TH, TG = 1500, 230, 214
FILLS = ['#f6c7c3', '#dcdcde', '#f0e2cc']      # red, charcoal, oak tints


def tools_svg():
    R = random.Random(5)
    s = Sketch(8, .45)
    fills = []

    def blob(kind, *a, c=None):
        c = c or R.choice(FILLS)
        if kind == 'r':
            x, y, w, h = a
            fills.append(f'<rect x="{x + 5:.1f}" y="{y - 5:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="{c}"/>')
        else:
            cx, cy, r = a
            fills.append(f'<circle cx="{cx + 4:.1f}" cy="{cy - 4:.1f}" r="{r:.1f}" fill="{c}"/>')

    def pot(x):
        s.rect(x - 34, TG - 50, 68, 50); s.line(x - 44, TG - 44, x - 34, TG - 44); s.line(x + 34, TG - 44, x + 44, TG - 44)
        s.poly([(x - 38, TG - 50), (x - 30, TG - 60), (x + 30, TG - 60), (x + 38, TG - 50)]); s.rect(x - 7, TG - 68, 14, 8)
        for k in range(3):
            s.poly([(x - 14 + k * 14, TG - 76), (x - 18 + k * 14, TG - 88), (x - 12 + k * 14, TG - 100)])
        blob('r', x - 34, TG - 50, 68, 50, c=FILLS[0])

    def kettle(x):
        s.poly([(x - 30, TG), (x - 24, TG - 58), (x + 24, TG - 58), (x + 30, TG)], close=True)
        s.poly([(x - 16, TG - 58), (x - 12, TG - 82), (x + 12, TG - 82), (x + 16, TG - 58)])
        s.poly([(x + 28, TG - 20), (x + 48, TG - 52), (x + 54, TG - 54)]); s.rect(x - 6, TG - 64, 12, 6)
        blob('r', x - 28, TG - 56, 56, 56)

    def whisk(x):
        s.rect(x - 4, TG - 150, 8, 56)
        for k in (-14, -7, 0, 7, 14):
            s.poly([(x, TG - 94), (x + k, TG - 60), (x + k * .4, TG - 30), (x, TG - 24)])
        s.line(x, TG - 24, x, TG)

    def spatula(x):
        s.rect(x - 3, TG - 160, 6, 90); s.rect(x - 14, TG - 70, 28, 40)
        for k in (-6, 0, 6):
            s.line(x + k, TG - 64, x + k, TG - 38)
        s.line(x, TG - 30, x, TG); blob('r', x - 14, TG - 70, 28, 40, c=FILLS[2])

    def knife(x):
        s.rect(x - 5, TG - 150, 10, 50)
        s.poly([(x - 6, TG - 100), (x - 6, TG - 18), (x + 8, TG - 40), (x + 6, TG - 100)], close=True)
        s.circle(x, TG - 136, 2); s.circle(x, TG - 114, 2); s.line(x, TG - 18, x, TG)
        blob('r', x - 5, TG - 150, 10, 50, c=FILLS[1])

    def pan(x):
        s.poly([(x - 40, TG - 30), (x - 34, TG), (x + 34, TG), (x + 40, TG - 30)], close=True)
        s.rect(x + 40, TG - 32, 60, 8); s.circle(x + 92, TG - 28, 2)
        blob('r', x - 38, TG - 30, 76, 30)

    def board(x):
        s.rect(x - 30, TG - 110, 60, 110); s.circle(x, TG - 96, 6)
        for k in range(3):
            s.line(x - 20, TG - 70 + k * 18, x + 18, TG - 74 + k * 18)
        blob('r', x - 30, TG - 110, 60, 110, c=FILLS[2])

    def mug(x):
        s.rect(x - 20, TG - 44, 40, 44); s.circle(x + 26, TG - 24, 10)
        s.poly([(x - 8, TG - 52), (x - 12, TG - 64), (x - 6, TG - 76)]); s.poly([(x + 6, TG - 52), (x + 2, TG - 66), (x + 8, TG - 78)])
        blob('r', x - 20, TG - 44, 40, 44, c=FILLS[0])

    def tap(x):
        s.rect(x - 22, TG - 8, 44, 8); s.rect(x - 7, TG - 90, 14, 82)
        arc = [(x + 22 + 29 * math.cos(math.pi * t / 12), TG - 90 - 29 * math.sin(math.pi * t / 12)) for t in range(13)]
        s.poly(arc); s.line(x + 51, TG - 90, x + 51, TG - 70); s.line(x - 7, TG - 50, x - 26, TG - 62)
        for k in range(3):
            s.line(x + 49 + k * 2, TG - 64, x + 48 + k * 2, TG - 50 + k * 4)
        blob('r', x - 7, TG - 90, 14, 82, c=FILLS[1])

    def lamp(x):
        s.line(x, 6, x, TG - 120)
        s.poly([(x - 34, TG - 86), (x - 10, TG - 120), (x + 10, TG - 120), (x + 34, TG - 86)], close=True)
        s.circle(x, TG - 80, 7)
        for k in (-1, 0, 1):
            s.line(x + k * 14, TG - 66, x + k * 22, TG - 44)
        fills.append(f'<polygon points="{x - 29},{TG - 91} {x - 5},{TG - 125} {x + 15},{TG - 125} {x + 39},{TG - 91}" fill="{FILLS[0]}"/>')

    def hinge(x):
        s.rect(x - 30, TG - 34, 60, 22); s.circle(x - 16, TG - 23, 8); s.circle(x - 16, TG - 23, 3)
        s.rect(x - 4, TG - 30, 30, 14); s.circle(x + 6, TG - 23, 2); s.circle(x + 18, TG - 23, 2)
        blob('c', x - 16, TG - 23, 12, c=FILLS[1])

    def pull(x):
        s.rect(x - 50, TG - 60, 100, 10); s.line(x - 38, TG - 50, x - 38, TG - 34); s.line(x + 38, TG - 50, x + 38, TG - 34)
        s.rect(x - 44, TG - 34, 12, 4); s.rect(x + 32, TG - 34, 12, 4)
        blob('r', x - 50, TG - 60, 100, 10, c=FILLS[0])

    def tape(x):
        s.rect(x - 34, TG - 62, 62, 62); s.circle(x - 3, TG - 31, 18); s.circle(x - 3, TG - 31, 6)
        s.rect(x + 28, TG - 10, 50, 10)
        for i in range(1, 10):
            s.line(x + 28 + i * 5, TG - 10, x + 28 + i * 5, TG - (6 if i % 2 else 2))
        blob('r', x - 34, TG - 62, 62, 62, c=FILLS[0])

    def square(x):
        s.poly([(x - 30, TG - 130), (x - 30, TG), (x + 60, TG), (x + 60, TG - 12), (x - 18, TG - 12), (x - 18, TG - 130)], close=True)
        for i in range(1, 12):
            s.line(x - 30, TG - i * 10, x - 24, TG - i * 10)
        blob('r', x - 30, TG - 130, 12, 130, c=FILLS[2])

    def saw(x):
        s.poly([(x - 50, TG - 24), (x + 26, TG - 60), (x + 26, TG - 20), (x - 50, TG - 10)], close=True)
        for k in range(14):
            s.line(x - 46 + k * 5.4, TG - 11 - k * .7, x - 44 + k * 5.4, TG - 7 - k * .7)
        s.rect(x + 26, TG - 70, 30, 54); s.rect(x + 34, TG - 60, 14, 30)
        blob('r', x + 26, TG - 70, 30, 54, c=FILLS[2])

    def drill(x):
        s.rect(x - 26, TG - 92, 52, 26); s.rect(x - 14, TG - 66, 22, 50); s.rect(x - 18, TG - 16, 30, 16)
        s.line(x + 26, TG - 79, x + 52, TG - 79); s.line(x + 26, TG - 83, x + 52, TG - 79)
        blob('r', x - 26, TG - 92, 52, 26, c=FILLS[1])

    def level(x):
        s.rect(x - 60, TG - 18, 120, 18); s.rect(x - 12, TG - 14, 24, 10); s.circle(x, TG - 9, 3)
        s.rect(x - 48, TG - 14, 8, 10); blob('r', x - 60, TG - 18, 120, 18, c=FILLS[2])

    def swatch(x):
        for k, a in enumerate((-28, -14, 0, 14)):
            ang = math.radians(a)
            pts = [(-9, 0), (9, 0), (9, -110), (-9, -110)]
            rp = [(x + px * math.cos(ang) - py * math.sin(ang), TG - 8 + px * math.sin(ang) + py * math.cos(ang)) for px, py in pts]
            s.poly(rp, close=True)
            fills.append(f'<polygon points="{" ".join(f"{px + 4:.1f},{py - 4:.1f}" for px, py in rp)}" fill="{FILLS[k % 3]}" opacity=".8"/>')
        s.circle(x, TG - 12, 4)

    def pencil(x):
        s.rect(x - 6, TG - 118, 12, 100); s.poly([(x - 6, TG - 18), (x, TG), (x + 6, TG - 18)])
        s.line(x - 6, TG - 106, x + 6, TG - 106); s.line(x - 2, TG - 118, x - 2, TG - 18)
        blob('r', x - 6, TG - 118, 12, 100)

    def plant(x):
        s.poly([(x - 18, TG), (x - 22, TG - 34), (x + 22, TG - 34), (x + 18, TG)], close=True)
        for k in range(6):
            a = math.radians(-150 + k * 24)
            s.poly([(x, TG - 34), (x + math.cos(a) * 30, TG - 34 + math.sin(a) * 40), (x + math.cos(a) * 46, TG - 34 + math.sin(a) * 66)])
        blob('r', x - 20, TG - 34, 40, 34, c=FILLS[2])

    def rolling(x):
        s.rect(x - 40, TG - 30, 80, 20); s.rect(x - 64, TG - 24, 24, 8); s.rect(x + 40, TG - 24, 24, 8)
        blob('r', x - 40, TG - 30, 80, 20, c=FILLS[2])

    seq = [tape, pot, whisk, hinge, lamp, kettle, square, spatula, pull, board, tap, knife, swatch, pan, level,
           mug, saw, drill, rolling, pencil, plant]
    widths = {pot: 90, kettle: 90, lamp: 70, hinge: 70, pull: 110, board: 66, tap: 90, tape: 110, square: 96,
              saw: 110, drill: 90, level: 130, swatch: 80, pan: 150, rolling: 130, mug: 60, plant: 70}
    x = 40
    for fn in seq:
        w = widths.get(fn, 40)
        fn(x + w / 2)
        x += w + 22
    scale = (TW - 40) / x
    for _ in range(26):                                                     # sparkles
        sx, sy = R.uniform(20, TW - 20), R.uniform(16, TG - 130)
        kind = R.random()
        if kind < .4:
            s.line(sx - 4, sy, sx + 4, sy); s.line(sx, sy - 4, sx, sy + 4)
        elif kind < .7:
            s.poly([(sx - 6, sy), (sx - 2, sy - 3), (sx + 2, sy + 1), (sx + 6, sy - 2)])
        else:
            s.circle(sx, sy, 2.2)
    k = 0
    while k < TW:                                                           # dashed worktop edge
        d = R.choice([10, 24, 50, 90]); s.line(k, TG + 6, k + d, TG + 6); k += d + R.choice([8, 14, 22])
    s.line(0, TG, TW, TG)
    body = (f'<g transform="scale({scale:.4f} 1)"><g opacity=".6">{"".join(fills)}</g></g>'
            f'<g transform="scale({scale:.4f} 1)" fill="none">{s.svg("#8c8e94", 1.6, .8)}</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TW} {TH}" width="{TW}" height="{TH}" '
            f'stroke-linecap="round" stroke-linejoin="round">{body}</svg>')


# =============================================================================
# CARD CORNER MOTIFS (How we deliver): white strokes, opacity set in CSS
# =============================================================================
def _svg(body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 260" width="260" height="260" fill="none" '
            'stroke="#fff" stroke-linecap="round" stroke-linejoin="round" font-family="monospace" font-size="8">' + body + '</svg>')


def pat_plan():
    """Kitchen floor plan: L-shaped walls, worktop runs, hob, double sink, island, door swing, dimension."""
    o = []
    o.append('<path d="M40 22H250M40 30H242V250M250 22V250" stroke-width="1.4"/>')            # walls
    o.append('<path d="M60 30V62H242M210 62V250" stroke-width=".9"/>')                          # worktop edges
    for x in range(90, 240, 30):
        o.append(f'<path d="M{x} 30V62" stroke-width=".5"/>')
    for y in range(92, 250, 30):
        o.append(f'<path d="M210 {y}H242" stroke-width=".5"/>')
    for cx, cy, r in ((112, 46, 6), (128, 46, 4.5), (112, 40, 0), (128, 40, 0)):
        pass
    for cx, cy, r in ((106, 40, 5.5), (124, 40, 4), (106, 54, 4), (124, 54, 5.5)):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke-width=".8"/>')                    # hob
    o.append('<rect x="215" y="120" width="22" height="18" rx="3" stroke-width=".8"/><rect x="215" y="141" width="22" height="18" rx="3" stroke-width=".8"/>')
    o.append('<circle cx="226" cy="129" r="1.6"/><circle cx="226" cy="150" r="1.6"/><path d="M240 132v18" stroke-width=".6"/>')   # sink
    o.append('<rect x="104" y="118" width="70" height="38" stroke-width="1"/><path d="M104 160H174" stroke-width=".5" stroke-dasharray="2 3"/>')
    for cx in (116, 139, 162):
        o.append(f'<circle cx="{cx}" cy="168" r="5" stroke-width=".7"/>')                         # stools
    o.append('<path d="M40 210H72" stroke-width="1.4"/><path d="M72 210A32 32 0 0 0 40 178" stroke-width=".7" stroke-dasharray="3 3"/><path d="M72 210V178" stroke-width=".7"/>')  # door
    o.append('<path d="M60 14H242M60 10v8M242 10v8" stroke-width=".7"/><text x="140" y="11" fill="#fff" stroke="none">3600</text>')
    o.append('<text x="110" y="141" fill="#fff" stroke="none">ISLAND</text>')
    return _svg(''.join(o))


def pat_build():
    """Cabinet elevation: wall units, base units with drawer stack, hinge-side triangles, dimensions."""
    o = []
    o.append('<path d="M36 128H250" stroke-width="1.2"/><path d="M36 136H250" stroke-width=".6"/>')             # worktop
    for i, x in enumerate((60, 110, 160, 210)):                                                                 # wall units
        o.append(f'<rect x="{x}" y="22" width="48" height="66" stroke-width=".9"/>')
        tri = f'M{x + 48} 22L{x} 55L{x + 48} 88' if i % 2 else f'M{x} 22L{x + 48} 55L{x} 88'
        o.append(f'<path d="{tri}" stroke-width=".5" stroke-dasharray="3 3"/>')
    for x in (60, 160, 210):                                                                                    # base doors
        o.append(f'<rect x="{x}" y="140" width="48" height="76" stroke-width=".9"/><path d="M{x + 6} 146h14" stroke-width=".8"/>')
    for y0, h in ((140, 18), (160, 26), (188, 28)):                                                             # drawer stack
        o.append(f'<rect x="110" y="{y0}" width="48" height="{h}" stroke-width=".9"/><path d="M126 {y0 + 6}h16" stroke-width=".8"/>')
    o.append('<path d="M36 222H250" stroke-width="1"/><path d="M60 228V236M108 228V236M60 232H108" stroke-width=".7"/><text x="74" y="244" fill="#fff" stroke="none">600</text>')
    o.append('<path d="M254 22V128M250 22h8M250 128h8" stroke-width=".7"/><text x="232" y="78" fill="#fff" stroke="none">720</text>')
    return _svg(''.join(o))


def pat_deliver():
    """Installation gauge: tick ring, arcs, needle and completion arc with a check."""
    cx, cy, out = 214, 46, []
    for i in range(72):
        a = math.radians(i * 5)
        r1, r2 = (100, 112) if i % 6 == 0 else (104, 110)
        out.append(f'<path d="M{cx + r1 * math.cos(a):.1f} {cy + r1 * math.sin(a):.1f}L{cx + r2 * math.cos(a):.1f} {cy + r2 * math.sin(a):.1f}" stroke-width="{1.2 if i % 6 == 0 else .7}"/>')
    for r, w, dash in ((40, 1, ''), (64, .8, ''), (86, 1.6, ' stroke-dasharray="2 5"')):
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke-width="{w}"{dash}/>')
    a0, a1 = math.radians(95), math.radians(200)
    out.append(f'<path d="M{cx + 74 * math.cos(a0):.1f} {cy + 74 * math.sin(a0):.1f}A74 74 0 0 1 {cx + 74 * math.cos(a1):.1f} {cy + 74 * math.sin(a1):.1f}" stroke-width="4" stroke-opacity=".6"/>')
    na = math.radians(150)
    out.append(f'<path d="M{cx} {cy}L{cx + 92 * math.cos(na):.1f} {cy + 92 * math.sin(na):.1f}" stroke-width="1.4"/><circle cx="{cx}" cy="{cy}" r="5" fill="#fff" fill-opacity=".6"/>')
    out.append(f'<path d="M{cx - 30} {cy + 4}l6 6 12-14" stroke-width="1.4"/>')
    return _svg(''.join(out))


if __name__ == '__main__':
    for name, fn in (('lineart-site.svg', site_svg), ('lineart-tools.svg', tools_svg),
                     ('pat-plan.svg', pat_plan), ('pat-build.svg', pat_build), ('pat-deliver.svg', pat_deliver)):
        p = os.path.join(OUT, name)
        open(p, 'w', encoding='utf8').write(fn())
        print(name, os.path.getsize(p) // 1024, 'KB')
