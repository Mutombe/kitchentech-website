"""Ray-marched brand objects for Kitchen Tech (cabinet hardware, tapware, joinery, lighting).

Every object is a signed distance function (SDF). For each pixel a ray leaves a
virtual camera and steps forward by the SDF value until it touches the surface.
Materials are assigned by surface position, lit by a fake photo studio
(environment reflections + key / rim / top / fill lights), tone-mapped, rendered
at 2x and downsampled with premultiplied alpha so edges blend on any background.

Usage:  python _src/tools/render3d.py            (renders all objects)
        python _src/tools/render3d.py knob tap   (renders only those)
Output: assets/img/obj-<name>.webp  (transparent, 480x480)
"""
import os, sys
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'img')
SIZE = 600            # final canvas before crop
SS = 2                # supersampling factor

# ---------- brand palette (linear-ish rgb) ----------
RED = np.array([0.95, 0.045, 0.05])      # anodised red metal F0 (logo #E30613)
CHAR = np.array([0.030, 0.030, 0.034])   # charcoal lacquer     (logo #303030)
WHITE = np.array([0.93, 0.93, 0.92])     # porcelain / stone
CHROME = np.array([0.80, 0.81, 0.83])    # polished steel F0


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def rot(rx, ry, rz):
    rx, ry, rz = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, np.cos(rx), -np.sin(rx)], [0, np.sin(rx), np.cos(rx)]])
    Y = np.array([[np.cos(ry), 0, np.sin(ry)], [0, 1, 0], [-np.sin(ry), 0, np.cos(ry)]])
    Z = np.array([[np.cos(rz), -np.sin(rz), 0], [np.sin(rz), np.cos(rz), 0], [0, 0, 1]])
    return Z @ Y @ X


# ---------- SDF primitives ----------
def sd_box(p, b, r=0.0):
    q = np.abs(p) - (np.asarray(b) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r


def extrude(d2, z, h):
    w = np.stack([d2, np.abs(z) - h], -1)
    return np.minimum(w.max(-1), 0) + np.linalg.norm(np.maximum(w, 0), axis=-1)


def sd_hex2(px, py, r):
    k = np.array([-0.8660254, 0.5, 0.57735])
    px, py = np.abs(px), np.abs(py)
    d = np.minimum(k[0] * px + k[1] * py, 0)
    px, py = px - 2 * d * k[0], py - 2 * d * k[1]
    cx = np.clip(px, -k[2] * r, k[2] * r)
    return np.hypot(px - cx, py - r) * np.sign(py - r)


# ---------- objects: return (distance, material id) ----------
# materials: 0 red metal, 1 charcoal lacquer, 2 marble / porcelain, 3 chrome, 4 warm bulb
def sd_ellipsoid(p, r):
    k0 = np.linalg.norm(p / r, axis=-1)
    k1 = np.linalg.norm(p / (np.asarray(r) ** 2), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)


def sd_capsule(p, a, b, r):
    pa = p - a; ba = np.asarray(b, float) - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - r


def sd_cyl_y(p, r, y0, y1, rr=0.0):
    """vertical cylinder from y0 to y1"""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    dr = np.hypot(x, z) - r + rr
    dy = np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + rr
    return np.minimum(np.maximum(dr, dy), 0) + np.hypot(np.maximum(dr, 0), np.maximum(dy, 0)) - rr


def obj_knob(p):
    head = sd_ellipsoid(p - [0, 0.42, 0], np.array([0.62, 0.36, 0.62]))
    neck = sd_cyl_y(p, 0.17, -0.30, 0.20, 0.02)
    rose = sd_cyl_y(p, 0.46, -0.42, -0.30, 0.04)
    d = np.minimum(np.minimum(head, neck), rose)
    mat = np.where(head <= np.minimum(neck, rose), 0, 3)
    return d, mat


def obj_handle(p):
    bar = sd_capsule(p, np.array([-1.15, 0.42, 0.0]), np.array([1.15, 0.42, 0.0]), 0.105)
    posts = np.minimum(sd_capsule(p, np.array([-0.78, -0.05, 0.0]), np.array([-0.78, 0.42, 0.0]), 0.075),
                       sd_capsule(p, np.array([0.78, -0.05, 0.0]), np.array([0.78, 0.42, 0.0]), 0.075))
    plates = np.minimum(sd_cyl_y(p - [-0.78, 0, 0], 0.17, -0.12, -0.04, 0.02), sd_cyl_y(p - [0.78, 0, 0], 0.17, -0.12, -0.04, 0.02))
    rest = np.minimum(posts, plates)
    return np.minimum(bar, rest), np.where(bar <= rest, 0, 3)


def obj_tap(p):
    base = sd_cyl_y(p, 0.34, -1.10, -1.00, 0.03)
    body = sd_cyl_y(p, 0.15, -1.02, 0.30, 0.0)
    q = p - [0.42, 0.30, 0.0]
    arc = np.hypot(np.hypot(q[..., 0], q[..., 1]) - 0.42, q[..., 2]) - 0.095
    arc = np.maximum(arc, -q[..., 1])                       # top half of the torus = gooseneck
    spout = sd_cyl_y(p - [0.84, 0, 0], 0.095, 0.08, 0.32, 0.0)
    tip = sd_cyl_y(p - [0.84, 0, 0], 0.11, 0.02, 0.10, 0.02)
    lever = sd_capsule(p, np.array([0.0, -0.40, 0.0]), np.array([-0.05, -0.18, 0.48]), 0.055)
    chrome = np.minimum(np.minimum(np.minimum(base, body), np.minimum(arc, spout)), tip)
    d = np.minimum(chrome, lever)
    return d, np.where(lever < chrome, 0, 3)


def obj_cabinet(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    carcass = sd_box(p, [0.92, 0.80, 0.62], 0.035)
    grooves = np.minimum(np.minimum(sd_box(p - [0, 0.27, 0.62], [1.0, 0.012, 0.03]), sd_box(p - [0, -0.27, 0.62], [1.0, 0.012, 0.03])),
                         sd_box(p - [0, -0.80, 0.62], [1.0, 0.05, 0.07]))   # plinth recess
    carcass = np.maximum(carcass, -grooves)
    top = sd_box(p - [0, 0.88, 0.02], [1.02, 0.075, 0.70], 0.025)
    handles = np.minimum(np.minimum(sd_capsule(p, np.array([-0.26, 0.56, 0.68]), np.array([0.26, 0.56, 0.68]), 0.032),
                                    sd_capsule(p, np.array([-0.26, 0.0, 0.68]), np.array([0.26, 0.0, 0.68]), 0.032)),
                         sd_capsule(p, np.array([-0.26, -0.52, 0.68]), np.array([0.26, -0.52, 0.68]), 0.032))
    d = np.minimum(np.minimum(carcass, top), handles)
    mat = np.where(top <= np.minimum(carcass, handles), 2, np.where(handles < carcass, 0, 1))
    return d, mat


def obj_pendant(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    r = np.linalg.norm(p, axis=-1)
    shell = np.maximum(np.abs(r - 0.82) - 0.03, -(y + 0.02))          # dome, open underneath
    rim = np.hypot(np.hypot(x, z) - 0.82, y + 0.02) - 0.045
    shade = np.minimum(shell, rim)
    bulb = np.linalg.norm(p - [0, 0.08, 0], axis=-1) - 0.24
    cap = sd_cyl_y(p, 0.13, 0.78, 0.98, 0.02)
    cord = sd_cyl_y(p, 0.022, 0.95, 2.2, 0.0)
    fit = np.minimum(cap, cord)
    d = np.minimum(np.minimum(shade, bulb), fit)
    inside = r < 0.82
    mat = np.where(shade <= np.minimum(bulb, fit), np.where(inside, 0, 1), np.where(bulb < fit, 4, 3))
    return d, mat


OBJECTS = {
    #           sdf           pose (x, y, z)     scale
    'knob':     (obj_knob,     (28, 0, -14),     1.00),
    'handle':   (obj_handle,   (24, -30, -16),   0.78),
    'tap':      (obj_tap,      (10, -38, -4),    0.86),
    'cabinet':  (obj_cabinet,  (18, -32, 0),     0.80),
    'pendant':  (obj_pendant,  (-22, 0, 8),      0.80),
}


# ---------- studio environment ----------
def env(d):
    y = d[..., 1]
    sky = np.array([0.95, 0.97, 1.0]); hor = np.array([0.30, 0.34, 0.42]); flo = np.array([0.10, 0.09, 0.10])
    t = np.clip(y, -1, 1)[..., None]
    c = np.where(t > 0, hor + (sky - hor) * np.sqrt(np.clip(t, 0, 1)), hor + (flo - hor) * np.sqrt(np.clip(-t, 0, 1)))
    c = c * (0.75 + 0.25 * np.clip(d[..., 0:1] + 0.6, 0, 1))          # darker on the left
    c = c * (0.65 + 0.35 * np.clip(d[..., 2:3] + 0.4, 0, 1))          # darker behind
    c = c + 1.6 * np.exp(-((y - 0.18) / 0.06) ** 2)[..., None]         # horizontal softbox
    c = c + 1.1 * np.exp(-((d[..., 0] - 0.75) / 0.08) ** 2)[..., None] * (y > -0.2)[..., None]
    return c


LIGHTS = [  # direction, sharpness, strength, colour
    (norm(np.array([-0.55, 0.75, 0.65])), 22, 4.2, np.array([1.0, 0.98, 0.95])),
    (norm(np.array([0.85, 0.25, -0.45])), 10, 1.6, np.array([0.75, 0.88, 1.0])),
    (norm(np.array([0.0, 1.0, 0.1])), 6, 0.6, np.array([1.0, 1.0, 1.0])),
    (norm(np.array([0.6, -0.4, 0.7])), 9, 0.5, np.array([1.0, 0.80, 0.55])),
]


def schlick(f0, ndv):
    return f0 + (1 - f0) * (1 - ndv)[..., None] ** 5


def shade(pos, n, v, mat, rotm):
    ndv = np.clip((n * v).sum(-1), 0, 1)
    refl = norm(2 * ndv[..., None] * n - v)
    envc = env(refl)
    diff = np.zeros_like(pos); spec = np.zeros_like(pos)
    for L, sharp, k, col in LIGHTS:
        ndl = np.clip((n * L).sum(-1), 0, 1)
        h = norm(L + v)
        ndh = np.clip((n * h).sum(-1), 0, 1)
        diff += (ndl * k / 4.2)[..., None] * col
        spec += (k / 4.2 * (ndh ** (sharp * 5.5)))[..., None] * col
    out = np.zeros_like(pos)

    # 0: anodised red metal
    m = mat == 0
    F = schlick(RED, ndv[m])
    out[m] = envc[m] * F * 0.9 + RED * 0.16 * diff[m] + 2.0 * spec[m] * [1, 0.9, 0.88]
    # 1: charcoal lacquer (satin)
    m = mat == 1
    F = schlick(np.full(3, 0.04), ndv[m])
    out[m] = CHAR * (0.4 + 0.9 * diff[m]) + envc[m] * F * 0.55 + 0.9 * spec[m]         + np.array([0.25, 0.25, 0.27]) * ((1 - ndv[m]) ** 3 * 0.25)[..., None]
    # 2: white marble with grey veins (object space)
    m = mat == 2
    if m.any():
        lp = pos[m] @ rotm
        v = np.sin(lp[:, 0] * 5.0 + 1.6 * np.sin(lp[:, 2] * 7.0 + lp[:, 1] * 3.0) + 0.8 * np.sin(lp[:, 0] * 13.0 + lp[:, 2] * 4.0))
        vein = np.exp(-(v / 0.10) ** 2)[:, None] * 0.55 + np.exp(-(v / 0.35) ** 2)[:, None] * 0.12
        stone = WHITE * (1 - vein) + np.array([0.35, 0.36, 0.38]) * vein
        F = schlick(np.full(3, 0.05), ndv[m])
        out[m] = stone * (0.32 + 0.72 * diff[m]) + envc[m] * F * 0.7 + 1.3 * spec[m]
    # 3: chrome
    m = mat == 3
    F = schlick(CHROME, ndv[m])
    out[m] = envc[m] * F * 0.95 + 0.04 * diff[m] + 2.4 * spec[m]
    # 4: warm glowing bulb
    m = mat == 4
    out[m] = np.array([1.6, 1.15, 0.62]) * (0.8 + 0.4 * ndv[m])[:, None] + 0.6 * spec[m]
    return out


def render(name):
    sdf, pose, scale = OBJECTS[name]
    R = rot(*pose)
    N = SIZE * SS
    u = (np.arange(N) + 0.5) / N * 2 - 1
    X, Y = np.meshgrid(u, -u)
    ro = np.array([0, 0, 5.0])
    rd = norm(np.stack([X * 0.33 * 1.0, Y * 0.33, -np.ones_like(X)], -1)).reshape(-1, 3)

    def field(p):
        d, m = sdf((p @ R) / scale)
        return d * scale, m

    t = np.full(len(rd), 2.5); hit = np.zeros(len(rd), bool); alive = np.ones(len(rd), bool)
    for _ in range(300):
        idx = np.nonzero(alive)[0]
        if len(idx) == 0:
            break
        d, _ = field(ro + rd[idx] * t[idx, None])
        t[idx] += d * 0.9
        h = d < 0.0008
        hit[idx[h]] = True
        alive[idx[h | (t[idx] > 7.5)]] = False

    idx = np.nonzero(hit)[0]
    pos = ro + rd[idx] * t[idx, None]
    _, mat = field(pos)
    e = 0.0015
    ks = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], float)
    n = sum(k * field(pos + k * e)[0][:, None] for k in ks)
    n = norm(n)
    v = -rd[idx]
    col = shade(pos, n, v, mat, R)
    ao = np.ones(len(idx))
    for i in range(1, 6):
        h = 0.06 * i
        ao -= (h - field(pos + n * h)[0]) * (0.5 ** i) * 2.4
    col *= np.clip(ao, 0.35, 1)[:, None]
    col = 1 - np.exp(-1.75 * np.clip(col, 0, None))     # tone map

    img = np.zeros((N * N, 4))
    img[idx, :3] = col; img[idx, 3] = 1
    img = img.reshape(N, N, 4)
    # premultiplied 2x2 downsample
    img = img.reshape(SIZE, SS, SIZE, SS, 4).mean((1, 3))
    a = img[..., 3:4]
    rgb = np.where(a > 0, img[..., :3] / np.maximum(a, 1e-6), 0)
    out = np.concatenate([rgb, a], -1)
    im = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), 'RGBA')
    bb = im.getchannel('A').getbbox()
    im = im.crop((bb[0] - 16, bb[1] - 16, bb[2] + 16, bb[3] + 16))
    side = max(im.size); sq = Image.new('RGBA', (side, side))
    sq.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
    sq = sq.resize((480, 480), Image.LANCZOS)
    path = os.path.join(OUT, f'obj-{name}.webp')
    sq.save(path, 'WEBP', quality=90, method=6)
    print('rendered', path)


if __name__ == '__main__':
    for nm in (sys.argv[1:] or OBJECTS):
        render(nm)
