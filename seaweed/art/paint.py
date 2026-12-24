"""插畫產生器：單色平塗，只有石花菜和洋菜（作品的材料）是橘的。每張圖都用程式畫，不使用任何現成素材。
執行：python3 art/paint.py，輸出到 images/art/*.webp"""
import math, random, pathlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur

OUT = pathlib.Path(__file__).resolve().parent.parent / 'images' / 'art'
INK, FILM = np.array((30, 50, 230)), np.array((255, 152, 20))      # 介面的藍、洋菜與石花菜的橘
def ink(t): return tuple(255 - (255 - INK) * t)
def agar(t): return tuple(255 - (255 - FILM) * t)
RED = RED2 = NAVY = MOSS2 = GREEN2 = DARK = ink(1)
MOSS = TAN = GREEN = ink(1); BLUE = GREY2 = (142, 184, 255); GREY = PALE = (218, 231, 252); WHITE = (255, 255, 255)
AGAR, AGAR2, AGAR3, CREAM, CREAM2 = agar(.85), (244, 112, 0), (214, 88, 0), agar(.4), agar(.62)
SS = 3

class Sheet:
    def __init__(s, w=200, h=200, k=2.6, seed=1):
        s.k, s.W, s.H = k, int(w * k), int(h * k); s.rgb = np.ones((s.H, s.W, 3)); s.a = np.zeros((s.H, s.W))
    def mask(s, *draws):
        m = Image.new('L', (s.W * SS, s.H * SS), 0); d = ImageDraw.Draw(m)
        for f in draws: f(d, s.k * SS)
        return np.asarray(m.resize((s.W, s.H), Image.LANCZOS), float) / 255
    def over(s, c, a):
        A = a + s.a * (1 - a); n = np.maximum(A, 1e-6)[..., None]
        s.rgb = (np.array(c) / 255 * a[..., None] + s.rgb * (s.a * (1 - a))[..., None]) / n; s.a = A
    def fill(s, draw, c, gap=1.6):
        """平塗一塊；gap 是跟下面色塊之間留的白縫"""
        m = s.mask(draw)
        if gap: s.over(WHITE, np.clip((blur(m, gap * s.k / 2) - .06) * 6, 0, 1) * s.a)
        s.over(c, m)
    def save(s, name):
        im = np.dstack([s.rgb, s.a]); Image.fromarray((np.clip(im, 0, 1) * 255).astype('uint8'), 'RGBA').save(OUT / f'{name}.webp', quality=92, method=6)

# ── 形狀 ──
def curve(p, closed=True, n=16):
    q = []; N = len(p); g = (lambda i: p[i % N]) if closed else (lambda i: p[max(0, min(N - 1, i))])
    for i in range(N if closed else N - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(n):
            t = j / n; q.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return q if closed else q + [p[-1]]
def poly(p, r=5):
    """圓角多邊形"""
    q = []
    for i in range(len(p)):
        a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
        u, v = [(b[0] + (e[0] - b[0]) * min(r / math.dist(b, e), .5), b[1] + (e[1] - b[1]) * min(r / math.dist(b, e), .5)) for e in (a, c)]
        q += [tuple((1 - t) ** 2 * u[k] + 2 * t * (1 - t) * b[k] + t * t * v[k] for k in (0, 1)) for t in [j / 8 for j in range(9)]]
    return lambda d, k: d.polygon([(x * k, y * k) for x, y in q], fill=255)
def blob(p): return lambda d, k: d.polygon([(x * k, y * k) for x, y in curve(p)], fill=255)
def ell(*es): return lambda d, k: [d.ellipse([(x - a) * k, (y - b) * k, (x + a) * k, (y + b) * k], fill=255) for x, y, a, b in es]
def line(w, *ls):
    def f(d, k):
        for p in ls:
            q = [(x * k, y * k) for x, y in (p if len(p) == 2 else curve(p, False))]; r = w * k / 2
            d.line(q, fill=255, width=int(w * k))
            for x, y in q: d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return f
def disc(x, y, r, seed=1, wob=.05, n=9):
    R = random.Random(seed); return blob([(x + r * (1 + R.uniform(-wob, wob)) * math.cos(i / n * 6.283), y + r * (1 + R.uniform(-wob, wob)) * math.sin(i / n * 6.283)) for i in range(n)])

def drop(x, y, h):
    """水滴：x 中心、y 頂端、h 高"""
    w = h * .33; return blob([(x, y), (x + w * .5, y + h * .36), (x + w, y + h * .68), (x + w * .62, y + h * .94), (x, y + h), (x - w * .62, y + h * .94), (x - w, y + h * .68), (x - w * .5, y + h * .36)])
# ── 石花菜：一根主枝，兩側幾根短枝 ──
def frond(x, y, h, lean, w, pairs=4):
    ls = [[(x, y), (x + lean * .3, y - h * .5), (x + lean, y - h)]]; tilt = math.atan2(lean, h)
    for i in range(pairs):
        t = .3 + .55 * i / max(1, pairs - 1); bx, by = x + lean * (t * .6 + (t > .5) * (t - .5) * .8), y - h * t; L = h * .3 * (1.15 - t)
        for g in (-1, 1):
            a = tilt + g * .85; ls.append([(bx, by), (bx + math.sin(a) * L, by - math.cos(a) * L)])
    return line(w, *ls)
def feather(x, y, h, lean, seed, w=4):
    R = random.Random(seed); ax = curve([(x, y), (x + lean * .15, y - h * .35), (x + lean * .55, y - h * .7), (x + lean, y - h)], False, 14); N = len(ax); main, side, tip = [ax], [], []
    for i in range(int(N * .2), N - 1, 4):
        t = i / N; bx, by = ax[i]; base = math.atan2(ax[i + 1][1] - ax[i - 1][1], ax[i + 1][0] - ax[i - 1][0])
        for g in (-1, 1):
            L = h * (.36 * (1 - t) ** .8 * (.55 + .5 * math.sin(t * 3.1)) * R.uniform(.85, 1.1) + .035); a = base + g * .82; side.append([(bx, by), (bx + math.cos(a) * L, by + math.sin(a) * L)])
            if L > h * .1:
                for u in (.5, .78):
                    for q in (-1, 1): l = L * .3; tip.append([(bx + math.cos(a) * L * u, by + math.sin(a) * L * u), (bx + math.cos(a) * L * u + math.cos(a + q * .75) * l, by + math.sin(a) * L * u + math.sin(a + q * .75) * l)])
    return lambda d, k: [line(w, *main)(d, k), line(w * .7, *side)(d, k), line(w * .58, *tip)(d, k)]
def weed():
    s = Sheet(seed=4)
    for x, h, l, q, c, e in [(94, 124, -54, 3, (255, 218, 128), 0), (106, 128, 54, 5, (255, 218, 128), 0), (100, 170, -4, 1, (255, 172, 0), 0)]: s.fill(feather(x, 188, h, l, q, 4.6), c)
    s.save('weed')

def bottle_on(s, x, y, z=1):
    P = lambda *p: [(x + a * z, y + b * z) for a, b in p]
    s.fill(blob(P((-32, -96), (-15, -122), (-13, -138), (13, -138), (15, -122), (32, -96), (34, -50), (33, -8), (22, 0), (-22, 0), (-33, -8), (-34, -50))), BLUE)
    s.fill(poly(P((-33, -76), (33, -76), (33, -40), (-33, -40)), 2), WHITE); s.fill(poly(P((-15, -156), (15, -156), (15, -136), (-15, -136)), 4), NAVY)
def bottle(): s = Sheet(seed=11); bottle_on(s, 100, 186, 1.05); s.save('bottle')
def trash():
    s = Sheet(320, 200, seed=12)
    s.fill(poly([(56, 96), (44, 72), (66, 82), (76, 66), (86, 82), (106, 72), (94, 96), (118, 130), (112, 184), (38, 184), (32, 130)], 12), PALE); s.fill(line(5, [(56, 97), (94, 97)]), GREY2)
    bottle_on(s, 164, 186, 1.02)
    s.fill(line(6, [(262, 90), (270, 40), (288, 34)]), RED); s.fill(poly([(226, 94), (294, 94), (284, 186), (236, 186)], 6), PALE); s.fill(poly([(229, 116), (291, 116), (287, 150), (233, 150)], 2), BLUE); s.fill(poly([(220, 80), (300, 80), (300, 96), (220, 96)], 5), GREY2); s.save('trash')
def mushroom():
    s = Sheet(seed=13)
    for x, y, r, h in [(134, 130, 36, 52), (80, 100, 56, 82)]:
        s.fill(poly([(x - r * .26, y - 6), (x + r * .26, y - 6), (x + r * .34, y + h), (x - r * .34, y + h)], 9), BLUE); s.fill(poly([(x - r, y + 8), (x - r * .82, y - r * .7), (x + r * .82, y - r * .7), (x + r, y + 8)], r * .62), TAN)
    s.save('mushroom')
def oil():
    s = Sheet(seed=14); C = INK; s.fill(poly([(46, 40), (154, 40), (154, 184), (46, 184)], 9), C); s.fill(ell((100, 42, 54, 13)), BLUE); s.fill(poly([(42, 82), (158, 82), (158, 91), (42, 91)], 4), C); s.fill(poly([(42, 132), (158, 132), (158, 141), (42, 141)], 4), C)
    s.fill(drop(100, 97, 30), WHITE); s.save('oil')
def strips():
    s = Sheet(seed=15)
    for i, t in enumerate([-20, -13, -6, 0, 7, 14, 21]): s.fill(line(11, [(100 + t * 1.7, 182 - abs(t) * .3), (100 + t * 1.25, 104), (100 + t * 2.3, 24 + abs(t) * .8)]), CREAM if i % 2 else CREAM2)
    s.fill(poly([(64, 96), (136, 96), (136, 113), (64, 113)], 5), RED); s.save('strips')
def pot():
    s = Sheet(seed=16)
    [s.fill(blob([(x + u * z, 198 - v * z) for u, v in ((2, 42), (10, 28), (15, 13), (9, 2), (-5, 1), (-14, 10), (-12, 21), (-7, 17), (-5, 28))]), BLUE) for x, z in ((68, .8), (134, .8), (101, 1))]
    s.fill(line(9, [(38, 100), (20, 102), (20, 120), (40, 122)], [(162, 100), (180, 102), (180, 120), (160, 122)]), MOSS2); s.fill(poly([(34, 78), (166, 78), (160, 154), (40, 154)], 24), MOSS); s.fill(ell((100, 80, 67, 17)), MOSS2); s.fill(ell((100, 82, 57, 12)), AGAR)
    s.fill(line(6, [(82, 52), (76, 40), (88, 28), (82, 14)], [(116, 52), (110, 40), (122, 28), (116, 14)]), GREY); s.save('pot')
def film_on(s, x, y, r, c, seed):
    """一片透亮的圓薄膜：半透明，疊在一起看得到後面"""
    s.over(c, s.mask(disc(x, y, r, seed, .05, 11)) * .82)
    arc = lambda q, a, b: [(x + r * q * math.cos(a + (b - a) * i / 6), y + r * q * math.sin(a + (b - a) * i / 6)) for i in range(7)]
    s.over(WHITE, s.mask(line(r * .07, arc(.76, 3.5, 4.5))))
def film(name, c, seed): s = Sheet(); film_on(s, 98, 98, 82, c, seed); s.save(name)
def mold():
    s = Sheet(seed=20); film_on(s, 98, 98, 82, CREAM2, 8); s.a *= 1 - s.mask(poly([(10, 78), (92, 98), (186, 58), (186, 70), (102, 108), (122, 190), (106, 190), (88, 108), (10, 92)], 1))
    s.fill(ell((62, 60, 10, 10), (124, 52, 7, 7), (54, 124, 7, 7), (84, 146, 9, 9), (138, 108, 11, 11), (134, 144, 6, 6)), GREEN2); s.fill(ell((62, 60, 4, 4), (84, 146, 3.6, 3.6), (138, 108, 4.4, 4.4)), WHITE); s.save('mold')
def yarn():
    s = Sheet(seed=21); s.fill(line(5, [(150, 138), (174, 152), (164, 174), (188, 186)]), AGAR2)
    for i in range(8): s.fill(line(5, [(98 + (68 - i * 4.6) * math.cos(t / 14 * 6.283 + i), 100 + (60 - i * 4.6) * math.sin(t / 14 * 6.283 + i) + (i % 3) * 2) for t in range(15)]), [AGAR, CREAM2, AGAR2][i % 3])
    s.save('yarn')
def dropper():
    s = Sheet(seed=22); s.fill(poly([(56, 84), (144, 84), (144, 186), (56, 186)], 16), BLUE); s.fill(poly([(78, 62), (122, 62), (122, 86), (78, 86)], 4), DARK); s.fill(poly([(86, 14), (114, 14), (114, 64), (86, 64)], 14), RED)
    s.fill(poly([(70, 108), (130, 108), (130, 164), (70, 164)], 4), WHITE); s.fill(drop(100, 117, 38), INK); s.save('dropper')
def dish():
    s = Sheet(seed=23); s.fill(ell((98, 100, 92, 78)), PALE); s.fill(ell((98, 97, 78, 64)), AGAR); s.fill(line(6, [(38, 82), (52, 60), (78, 47)]), WHITE); s.save('dish')
def machine():
    """成形裝置的示意：倒入熱膠 → 送出薄膜"""
    s = Sheet(330, 230, seed=24)
    s.fill(poly([(216, 150), (312, 178), (312, 206), (216, 180)], 5), AGAR); s.fill(poly([(74, 26), (174, 26), (142, 78), (142, 106), (106, 106), (106, 78)], 6), GREY); s.fill(ell((124, 27, 50, 10)), AGAR)
    s.fill(poly([(34, 100), (222, 100), (222, 212), (34, 212)], 14), MOSS); s.fill(ell((78, 156, 24, 24)), WHITE); s.fill(line(4.5, [(78, 156), (90, 144)]), RED); s.fill(ell((134, 156, 11, 11)), WHITE); s.fill(ell((168, 156, 11, 11)), WHITE); s.fill(ell((220, 144, 18, 18), (220, 186, 18, 18)), DARK); s.save('machine')
def pouch():
    s = Sheet(seed=31); s.fill(poly([(46, 36), (154, 36), (158, 188), (42, 188)], 8), AGAR); s.fill(poly([(46, 14), (154, 14), (154, 40), (46, 40)], 5), AGAR2); s.fill(ell((100, 116, 36, 36)), WHITE); s.fill(frond(100, 142, 52, 0, 5, 3), RED); s.save('pouch')
def cushion():
    s = Sheet(seed=32); s.fill(poly([(12, 112), (100, 148), (100, 194), (12, 156)], 4), AGAR); s.fill(poly([(188, 112), (100, 148), (100, 194), (188, 156)], 4), AGAR2); s.fill(poly([(10, 110), (100, 76), (190, 110), (100, 148)], 5), CREAM); s.fill(ell((100, 110, 42, 15)), AGAR2)
    s.fill(blob([(66, 90), (76, 48), (100, 24), (124, 48), (134, 90), (120, 112), (80, 112)]), PALE); s.save('cushion')
def sequin():
    s = Sheet(seed=33)
    for x, y, r, c, e in [(62, 62, 42, AGAR, 0), (142, 76, 38, CREAM2, 0), (92, 142, 44, AGAR2, 0)]: s.fill(ell((x, y, r, r)), c); s.fill(ell((x, y, r * .13, r * .13)), WHITE); s.fill(line(r * .11, [(x - r * .66, y - r * .2), (x - r * .46, y - r * .5), (x - r * .12, y - r * .66)]), WHITE)
    s.save('sequin')
def shirt():
    s = Sheet(seed=34); s.fill(poly([(64, 28), (136, 28), (190, 78), (162, 108), (144, 92), (144, 188), (56, 188), (56, 92), (38, 108), (10, 78)], 7), AGAR); s.fill(ell((100, 28, 25, 19)), WHITE); s.a *= 1 - s.mask(ell((100, 26, 22, 17))); s.fill(ell((100, 74, 4.5, 4.5), (100, 108, 4.5, 4.5), (100, 142, 4.5, 4.5)), RED); s.save('shirt')
def sensor():
    s = Sheet(seed=35); s.fill(poly([(20, 36), (180, 36), (180, 168), (20, 168)], 9), CREAM); s.fill(line(8, [(28, 72), (122, 72)], [(122, 72), (78, 132)], [(78, 132), (172, 132)]), RED); s.fill(ell((122, 72, 14, 14), (78, 132, 14, 14)), NAVY); s.save('sensor')
def plinth():
    s = Sheet(seed=36); s.fill(poly([(50, 96), (150, 96), (150, 190), (50, 190)], 4), AGAR); s.fill(poly([(36, 82), (164, 82), (164, 102), (36, 102)], 5), CREAM2); s.fill(poly([(84, 14), (116, 14), (112, 36), (138, 60), (124, 84), (76, 84), (62, 60), (88, 36)], 12), RED); s.save('plinth')
def sprout():
    s = Sheet(seed=38); s.fill(line(8, [(100, 150), (98, 108), (102, 66)]), GREEN2); s.fill(blob([(102, 78), (116, 42), (160, 26), (156, 62), (132, 82)]), GREEN); s.fill(blob([(98, 108), (80, 74), (38, 64), (46, 96), (72, 112)]), GREEN); s.fill(poly([(12, 188), (34, 142), (166, 142), (188, 188)], 26), TAN); s.save('sprout')
def samples():
    s = Sheet(seed=39)
    for x, y, c, e, q in [(60, 64, CREAM2, 0, 1), (138, 74, AGAR, 0, 5), (92, 138, AGAR2, 0, 3)]: film_on(s, x, y, 45, c, q)
    s.save('samples')

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(f, ()) for f in (weed, trash, bottle, mushroom, oil, strips, pot, yarn, dropper, dish, machine, pouch, cushion, sequin, shirt, sensor, plinth, sprout, samples, mold)]
    jobs += [(film, a) for a in (('film', AGAR, 17), ('film-a', CREAM2, 18), ('film-c', AGAR2, 19))]
    from multiprocessing import Pool
    with Pool() as p: [x.get() for x in [p.apply_async(f, a) for f, a in jobs]]
