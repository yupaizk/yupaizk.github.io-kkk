"""水彩插畫產生器：每張圖都用程式畫（不使用任何現成素材）。
執行：python3 art/paint.py，輸出到 images/art/*.webp"""
import math, random, pathlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur, map_coordinates, zoom

OUT = pathlib.Path(__file__).resolve().parent.parent / 'images' / 'art'
ROSE, PLUM = (178, 84, 98), (128, 52, 74)          # 石花菜
AMBER, HONEY, CREAM = (226, 184, 104), (199, 142, 62), (243, 224, 178)   # 洋菜膜
LEAF, FOREST = (128, 160, 98), (62, 104, 78)
SEA, DEEP = (122, 172, 184), (66, 122, 140)
GREY, STONE, INK = (190, 198, 196), (142, 152, 152), (38, 66, 56)
SOIL, WHITE = (142, 104, 76), (253, 252, 247)
SS = 2

class Sheet:
    def __init__(s, w=200, h=200, k=2.6, seed=1, z=1):
        s.z = z  # 濃淡暈染的大小
        s.w, s.h, s.k = w, h, k; s.W, s.H = int(w * k), int(h * k)
        s.rng = np.random.default_rng(seed); s.rgb = np.ones((s.H, s.W, 3)); s.a = np.zeros((s.H, s.W))
        g = np.mgrid[0:s.H, 0:s.W].astype(float)
        s.warp = [g[0] + s.noise(9) * 1.5 * k / 2.6 * 2 + s.noise(38) * 3, g[1] + s.noise(9) * 3 * k / 2.6 + s.noise(38) * 3]
        s.grain = s.noise(1.1) * .6 + s.noise(2.6) * .4
    def noise(s, sig):
        """平滑雜訊，大約落在 -1 到 1"""
        f = max(1, int(sig / 2)); n = s.rng.normal(size=(s.H // f + 3, s.W // f + 3)); n = blur(n, sig / f); n = (n - n.mean()) / (n.std() * 2.2)
        return (zoom(n, f, order=1) if f > 1 else n)[:s.H, :s.W]
    def mask(s, draw):
        m = Image.new('L', (s.W * SS, s.H * SS), 0); draw(ImageDraw.Draw(m), s.k * SS)
        m = np.asarray(m.resize((s.W, s.H), Image.LANCZOS), float) / 255
        return np.clip(map_coordinates(m, s.warp, order=1, mode='constant'), 0, 1)
    def paint(s, m, c, c2=None, body=.86, cover=True, edge=.3, pool=.17):
        """一層水彩：顏料聚在邊緣、中間有濃淡、紙紋顆粒"""
        if callable(m): m = s.mask(m)
        c = np.array(c) / 255; c2 = np.array(c2 if c2 else [v * .82 for v in c * 255]) / 255
        t = np.clip(.38 + s.noise(30 * s.z * s.k / 2.6) * .55, 0, 1)[..., None]; col = c * (1 - t) + c2 * t
        rim = np.clip(m - blur(m, 3.2 * s.k / 2.6), 0, 1) * 1.6
        d = np.clip(body + s.noise(24 * s.z * s.k / 2.6) * pool + rim * edge * 1.5 + s.grain * .09, .22, 1.12)
        shade = np.clip(d - .9, 0, .3)[..., None]; col = col * (1 - shade * .7)
        if cover: s._over(np.broadcast_to(np.array(WHITE) / 255, s.rgb.shape), m)
        s._over(col, m * np.clip(d, 0, 1)); return m
    def _over(s, col, a):
        A = a + s.a * (1 - a); n = np.maximum(A, 1e-6)[..., None]
        s.rgb = (col * a[..., None] + s.rgb * (s.a * (1 - a))[..., None]) / n; s.a = A
    def lift(s, draw, f=.8):
        """留白：把顏料提掉"""
        s._over(np.broadcast_to(np.array(WHITE) / 255, s.rgb.shape), s.mask(draw) * f * (s.a > .05))
    def save(s, name, q=86):
        im = np.dstack([s.rgb, s.a]); Image.fromarray((np.clip(im, 0, 1) * 255).astype('uint8'), 'RGBA').save(OUT / f'{name}.webp', quality=q, method=6)

# ── 形狀 ──
def curve(p, closed=True, n=12):
    q = []; N = len(p); g = (lambda i: p[i % N]) if closed else (lambda i: p[max(0, min(N - 1, i))])
    for i in range(N if closed else N - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(n):
            t = j / n; q.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return q if closed else q + [p[-1]]
def poly(*shapes): return lambda d, k: [d.polygon([(x * k, y * k) for x, y in p], fill=255) for p in shapes]
def blob(*shapes): return poly(*[curve(p) for p in shapes])
def ell(*es): return lambda d, k: [d.ellipse([(x - a) * k, (y - b) * k, (x + a) * k, (y + b) * k], fill=255) for x, y, a, b in es]
def stroke(lines, w):
    """w 可以是數字，或 (起點粗, 終點粗)"""
    def f(d, k):
        for p in lines:
            q = p if len(p) == 2 else curve(p, False)
            for i in range(len(q) - 1):
                t = i / max(1, len(q) - 1); r = (w if isinstance(w, (int, float)) else w[0] + (w[1] - w[0]) * t) * k / 2
                (x, y), (X, Y) = q[i], q[i + 1]; n = max(1, int(math.dist(q[i], q[i + 1]) * k / max(1, r * .5)))
                for j in range(n + 1):
                    a, b = (x + (X - x) * j / n) * k, (y + (Y - y) * j / n) * k; d.ellipse([a - r, b - r, a + r, b + r], fill=255)
    return f
def disc(x, y, r, wob=.06, seed=0, n=11):
    R = random.Random(seed); return [(x + r * (1 + R.uniform(-wob, wob)) * math.cos(i / n * 6.283), y + r * (1 + R.uniform(-wob, wob)) * math.sin(i / n * 6.283)) for i in range(n)]
def dashes(x, y, w, h, n, seed=0, L=7):
    R = random.Random(seed); return stroke([[(a, b), (a + L * .35, b - L)] for a, b in ((x + R.random() * w, y + R.random() * h) for _ in range(n))], 1.5)

# ── 石花菜：扁平的羽狀分枝，主軸兩側對生小枝，小枝再分一次 ──
def frond(x, y, h, lean, seed, w=3.4):
    R = random.Random(seed); axis = curve([(x, y), (x + lean * .15 + R.uniform(-3, 3), y - h * .35), (x + lean * .55, y - h * .7), (x + lean, y - h)], False, 14)
    main, side, tip = [axis], [], []; N = len(axis)
    for i in range(int(N * .16), N - 1, 3):
        t = i / N; bx, by = axis[i]; tx, ty = axis[i + 1][0] - axis[i - 1][0], axis[i + 1][1] - axis[i - 1][1]; base = math.atan2(ty, tx)
        for sgn in (-1, 1):
            L = h * .34 * (1 - t) ** .8 * (.55 + .55 * math.sin(t * 3.1)) * R.uniform(.75, 1.15) + h * .03
            a = base + sgn * R.uniform(.7, .95); e = (bx + math.cos(a) * L, by + math.sin(a) * L)
            m = (bx + math.cos(a + sgn * .15) * L * .5, by + math.sin(a + sgn * .15) * L * .5); side.append([(bx, by), m, e])
            for u in (.35, .55, .75, .92):
                if L < h * .07: break
                px, py = bx + (e[0] - bx) * u, by + (e[1] - by) * u
                for g in (-1, 1):
                    l = L * .3 * (1.1 - u * .7); b = a + g * R.uniform(.6, .9); tip.append([(px, py), (px + math.cos(b) * l, py + math.sin(b) * l)])
    def f(d, k): stroke(main, (w, w * .45))(d, k); stroke(side, (w * .62, w * .4))(d, k); stroke(tip, w * .46)(d, k)
    return f
def weed(name='weed', seed=4, w=200, h=200, fr=None):
    s = Sheet(w, h, seed=seed)
    fr = fr or [(100, 190, 120, -52, 3, ROSE, PLUM), (104, 190, 128, 50, 5, ROSE, PLUM), (100, 192, 172, -6, 1, PLUM, ROSE), (96, 192, 78, -66, 8, PLUM, ROSE), (108, 192, 74, 66, 9, PLUM, ROSE)]
    for x, y, H, l, sd, c, c2 in fr: s.paint(frond(x, y, H, l, sd), c, c2, cover=False, body=.9)
    s.save(name)

def bottle():
    s = Sheet(seed=11)
    s.paint(blob([(66, 74), (84, 56), (88, 40), (112, 40), (116, 56), (134, 74), (138, 110), (132, 124), (138, 140), (136, 178), (124, 188), (76, 188), (64, 178), (62, 140), (68, 124), (62, 110)]), (188, 206, 208), GREY, body=.62)
    s.paint(poly([(63, 98), (137, 98), (135, 132), (65, 132)]), STONE, GREY, body=.8); s.paint(poly([(86, 22), (114, 22), (115, 40), (85, 40)]), DEEP, body=.9)
    s.lift(stroke([[(78, 76), (74, 92)], [(76, 142), (77, 172)]], 4)); s.lift(stroke([[(90, 146), (90, 176)]], 2)); s.save('bottle')
def trash():
    s = Sheet(320, 200, seed=12)
    s.paint(blob([(30, 180), (34, 120), (58, 96), (52, 78), (68, 86), (84, 74), (82, 96), (108, 118), (116, 180), (72, 188)]), GREY, (214, 220, 218), body=.8)       # 塑膠袋
    s.paint(stroke([[(66, 98), (58, 130), (62, 164)], [(76, 98), (88, 128), (84, 168)]], 2), STONE, cover=False)
    s.paint(poly([(236, 92), (292, 92), (284, 186), (246, 186)]), WHITE, GREY, body=.7); s.paint(poly([(230, 80), (298, 80), (296, 94), (232, 94)]), STONE, body=.9); s.paint(stroke([[(262, 82), (274, 34), (290, 30)]], 5), DEEP)
    s.paint(poly([(240, 120), (289, 120), (286, 148), (243, 148)]), SEA, body=.8)
    s.paint(blob([(128, 78), (146, 60), (150, 40), (176, 40), (180, 60), (198, 78), (204, 130), (200, 178), (186, 188), (140, 188), (126, 178), (122, 130)]), (188, 206, 208), SEA, body=.72); s.paint(poly([(148, 22), (178, 22), (179, 42), (147, 42)]), DEEP)
    s.paint(poly([(125, 104), (202, 104), (203, 140), (123, 140)]), STONE, GREY); s.lift(stroke([[(138, 80), (134, 98)], [(136, 150), (138, 176)]], 4)); s.save('trash')
def mushroom():
    s = Sheet(seed=13)
    for x, y, r, h, q in [(74, 96, 50, 92, 1), (136, 126, 36, 62, 2)]:
        s.paint(blob([(x - r * .2, y), (x + r * .22, y), (x + r * .2, y + h * .6), (x + r * .32, y + h), (x - r * .3, y + h), (x - r * .18, y + h * .6)]), CREAM, (226, 206, 168), body=.9)
        s.paint(blob([(x - r, y + 4), (x - r * .84, y - r * .5), (x, y - r * .92), (x + r * .84, y - r * .5), (x + r, y + 4), (x + r * .4, y + 12), (x - r * .4, y + 12)]), (190, 146, 104), (158, 108, 76)); s.lift(dashes(x - r * .55, y - r * .4, r, r * .4, 7, q, 6), .7)
    s.save('mushroom')
def oil():
    s = Sheet(seed=14); s.paint(poly([(48, 44), (152, 44), (152, 178), (48, 178)]), (96, 112, 112), (70, 86, 88)); s.paint(ell((100, 178, 52, 11)), (70, 86, 88), cover=False); s.paint(ell((100, 44, 52, 12)), STONE, GREY)
    s.paint(poly([(46, 84), (154, 84), (154, 91), (46, 91)], [(46, 132), (154, 132), (154, 139), (46, 139)]), (56, 70, 72)); s.paint(ell((122, 43, 9, 3.5)), (40, 50, 52)); s.lift(stroke([[(60, 62), (60, 78)], [(60, 98), (60, 126)], [(60, 146), (60, 166)]], 4), .55); s.save('oil')
def strips():
    s = Sheet(seed=15); R = random.Random(2)
    for i in range(13):
        x = 46 + i * 9; t = R.uniform(-16, 16); p = [(x + t * .3, 180 + R.uniform(-6, 4)), (x + R.uniform(-4, 4), 128), (x + t * .6, 74), (x + t, 24 + R.uniform(-6, 14))]; s.paint(stroke([p], 7), (246, 232, 196), (222, 196, 140), body=.82, edge=.6)
    s.paint(poly([(38, 104), (164, 100), (165, 114), (39, 118)]), ROSE, PLUM); s.save('strips')
def pot():
    s = Sheet(seed=16)
    s.paint(blob([(70, 194), (76, 176), (84, 186), (92, 168), (100, 184), (108, 168), (117, 186), (124, 176), (131, 194)]), HONEY, (214, 112, 62), body=.9)
    s.paint(stroke([[(38, 100), (20, 100), (20, 118), (40, 120)], [(162, 100), (180, 100), (180, 118), (160, 120)]], 7), FOREST)
    s.paint(blob([(36, 84), (164, 84), (162, 130), (154, 160), (128, 170), (72, 170), (46, 160), (38, 130)]), (92, 130, 104), FOREST); s.paint(ell((100, 84, 66, 15)), FOREST); s.paint(ell((100, 85, 57, 10.5)), AMBER, HONEY)
    s.lift(stroke([[(52, 108), (54, 142)]], 5), .5); s.lift(ell((84, 84, 9, 2), (112, 87, 6, 1.6)), .6)
    s.paint(stroke([[(74, 60), (66, 48), (78, 36), (70, 20)], [(100, 58), (92, 42), (106, 28), (98, 8)], [(126, 60), (118, 48), (130, 36), (122, 20)]], 4), GREY, cover=False, body=.6); s.save('pot')
def sheetfilm(name, c, c2, seed, mold=False, r=84):
    s = Sheet(seed=seed, z=2); R = random.Random(seed); p = disc(100, 102, r, .055, seed, 17); m = s.mask(blob(p)); s.paint(m, c, c2, body=.5, pool=.12, edge=1.5)
    for i in range(7):
        a = R.uniform(-.5, .3); x, y, L = 100 + R.uniform(-34, 34), 102 + (i - 3) * 19, R.uniform(34, 62); q = [(x - L * math.cos(a), y - L * math.sin(a)), (x, y + R.uniform(-5, 5)), (x + L * math.cos(a), y + L * math.sin(a))]
        s.paint(blur(s.mask(stroke([q], (5, 2))), 3) * m, c2, cover=False, body=.42); s._over(np.broadcast_to(np.array(WHITE) / 255, s.rgb.shape), s.mask(stroke([[(u + 1, v - 3.4) for u, v in q]], (2.4, .6))) * m * .75)
    if mold:
        R = random.Random(4); s.a *= 1 - s.mask(stroke([[(20, 86), (78, 96), (104, 90), (186, 60)], [(104, 90), (112, 140), (102, 194)], [(78, 96), (60, 150), (40, 176)]], 5))
        for _ in range(17):
            a, q = R.uniform(0, 6.28), R.uniform(.1, .84) * r; x, y, z = 100 + q * math.cos(a), 102 + q * math.sin(a), R.uniform(3, 7); ok = s.a > .3
            m = s.mask(ell((x, y, z * 1.5, z * 1.5))) * ok; s.paint(blur(m, 2.4), (128, 146, 130), cover=False, body=.6); s.paint(s.mask(ell((x, y, z * .7, z * .7))) * ok, (62, 82, 70), cover=False)
    s.save(name)
def yarn():
    s = Sheet(seed=21); L = [[(100 + (62 - i * 3) * math.cos(t / 14 * 6.283 + i), 104 + (56 - i * 3.4) * math.sin(t / 14 * 6.283 + i) + (i % 3) * 2) for t in range(15)] for i in range(9)]
    for i, l in enumerate(L): s.paint(stroke([l], 4), [AMBER, HONEY, CREAM][i % 3], HONEY, body=.9, edge=.6)
    s.paint(stroke([[(150, 136), (172, 152), (166, 176), (186, 188)]], 4), HONEY); s.save('yarn')
def dropper():
    s = Sheet(seed=22); s.paint(blob([(62, 94), (76, 80), (124, 80), (138, 94), (140, 176), (130, 188), (70, 188), (60, 176)]), (168, 190, 178), (120, 150, 134), body=.8); s.paint(poly([(80, 60), (120, 60), (120, 82), (80, 82)]), INK); s.paint(blob([(88, 60), (86, 34), (92, 16), (108, 16), (114, 34), (112, 60)]), ROSE, PLUM)
    s.paint(poly([(66, 112), (134, 112), (134, 158), (66, 158)]), WHITE, CREAM, body=.8); s.paint(blob([(100, 120), (112, 138), (108, 150), (92, 150), (88, 138)]), AMBER, HONEY); s.lift(stroke([[(74, 96), (74, 106)]], 4)); s.save('dropper')
def dish():
    s = Sheet(seed=23); s.paint(ell((100, 110, 90, 78)), (206, 222, 222), SEA, body=.6); s.paint(ell((100, 104, 90, 76)), (232, 240, 238), (204, 222, 222), body=.7, edge=.9); s.paint(ell((100, 104, 78, 65)), CREAM, AMBER, body=.6, edge=.6)
    s.lift(stroke([[(40, 84), (52, 62), (76, 48)]], 5)); s.lift(stroke([[(140, 154), (156, 140)]], 4)); s.save('dish')
def machine():
    """成形裝置的示意：漏斗倒入熱膠 → 滾筒壓平 → 送出薄膜"""
    s = Sheet(330, 230, seed=24)
    s.paint(poly([(226, 150), (318, 176), (318, 214), (226, 196)]), CREAM, AMBER, body=.7); s.paint(stroke([[(240, 166), (312, 188)], [(240, 182), (312, 204)]], 1.6), HONEY, cover=False, body=.5)
    s.paint(poly([(40, 112), (214, 112), (214, 206), (40, 206)]), (112, 148, 118), FOREST); s.paint(poly([(30, 204), (226, 204), (226, 216), (30, 216)]), INK); s.paint(poly([(50, 216), (68, 216), (66, 226), (52, 226)], [(190, 216), (208, 216), (206, 226), (192, 226)]), INK)
    s.paint(poly([(66, 30), (150, 30), (124, 82), (124, 114), (92, 114), (92, 82)]), (206, 216, 210), STONE); s.paint(ell((108, 30, 43, 9)), STONE); s.paint(ell((108, 31, 36, 6)), AMBER, HONEY)
    s.paint(blob([(204, 128), (232, 126), (236, 134), (236, 164), (230, 170), (204, 168), (200, 160), (200, 136)]), GREY, STONE, edge=.7); s.paint(blob([(204, 176), (232, 176), (236, 184), (236, 208), (230, 214), (204, 212), (200, 204), (200, 184)]), GREY, STONE, edge=.7); s.lift(stroke([[(208, 137), (228, 136)], [(208, 185), (228, 185)]], 4), .7)
    s.paint(ell((82, 158, 25, 25)), WHITE, CREAM, edge=.8); s.paint(stroke([[(82, 158), (95, 144)]], 3.4), PLUM); s.paint(ell((82, 158, 4, 4)), PLUM)
    s.paint(ell((134, 144, 7, 7)), ROSE, PLUM); s.paint(ell((158, 144, 7, 7)), AMBER, HONEY); s.paint(poly([(124, 166), (170, 166), (170, 186), (124, 186)]), INK); s.lift(stroke([[(130, 176), (138, 172), (146, 180), (154, 172), (163, 177)]], 2), .9)
    s.paint(stroke([[(98, 18), (92, 10), (102, 2)], [(120, 18), (114, 10), (124, 2)]], 3), GREY, cover=False, body=.6); s.save('machine')
def pouch():
    s = Sheet(seed=31); s.paint(poly([(54, 36), (146, 34), (156, 186), (46, 188)]), AMBER, HONEY, body=.76, pool=.35); s.paint(poly([(52, 20), (148, 18), (148, 38), (52, 40)]), HONEY, body=.9)
    s.paint(blob(disc(100, 118, 34, .05, 2)), WHITE, CREAM, body=.6); s.paint(frond(100, 146, 52, 0, 6, 2.2), PLUM, ROSE); s.lift(stroke([[(64, 54), (62, 92)]], 4), .6); s.lift(stroke([[(62, 29), (138, 28)]], 1.4), .7); s.save('pouch')
def cushion():
    s = Sheet(seed=32); s.paint(poly([(16, 104), (100, 70), (184, 104), (100, 142)]), CREAM, AMBER); s.paint(poly([(16, 104), (100, 142), (100, 192), (16, 150)]), AMBER, HONEY); s.paint(poly([(184, 104), (100, 142), (100, 192), (184, 150)]), HONEY, (182, 126, 56))
    s.paint(ell((100, 106, 40, 15)), HONEY); s.paint(blob([(68, 92), (74, 52), (100, 28), (126, 52), (132, 92), (118, 108), (82, 108)]), (238, 226, 214), (214, 190, 172)); R = random.Random(5); s.lift(ell(*[(R.uniform(24, 92), R.uniform(132, 158), 2.2, 1.6) for _ in range(12)], *[(R.uniform(110, 176), R.uniform(130, 156), 2.2, 1.6) for _ in range(12)]), .8); s.save('cushion')
def sequin():
    s = Sheet(seed=33)
    for i, (x, y, r, c, e) in enumerate([(60, 62, 34, AMBER, HONEY), (132, 72, 38, CREAM, AMBER), (78, 134, 38, ROSE, PLUM), (148, 142, 28, AMBER, HONEY), (32, 112, 15, CREAM, AMBER), (112, 184, 13, HONEY, AMBER)]): s.paint(ell((x, y, r, r)), c, e, body=.8, edge=.8); s.lift(ell((x, y, r * .11, r * .11)), 1); s.lift(stroke([[(x - r * .62, y - r * .2), (x - r * .4, y - r * .55), (x, y - r * .7)]], r * .1), .75)
    s.save('sequin')
def shirt():
    s = Sheet(seed=34); s.paint(poly([(66, 34), (134, 34), (178, 76), (156, 104), (140, 90), (144, 186), (56, 186), (60, 90), (44, 104), (22, 76)]), AMBER, HONEY, body=.78, pool=.4); s.paint(poly([(66, 34), (86, 26), (100, 50), (114, 26), (134, 34), (122, 74), (100, 58), (78, 74)]), CREAM, AMBER)
    s.paint(stroke([[(100, 60), (101, 184)]], 1.8), HONEY, (150, 100, 44)); s.paint(ell((110, 90, 3.4, 3.4), (110, 118, 3.4, 3.4), (110, 146, 3.4, 3.4)), PLUM); s.paint(stroke([[(74, 120), (84, 146), (76, 172)], [(124, 104), (130, 138), (122, 168)]], 2), HONEY, cover=False, body=.6); s.save('shirt')
def sensor():
    s = Sheet(seed=35); s.paint(poly([(26, 38), (172, 32), (176, 166), (30, 172)]), CREAM, AMBER, body=.76); s.paint(stroke([[(28 + i * 13, 172), (26 + i * 13, 186)] for i in range(12)], 2), HONEY)
    s.paint(stroke([[(34, 66), (120, 63)], [(120, 63), (121, 96)], [(121, 96), (66, 98)], [(66, 98), (68, 136)], [(68, 136), (174, 133)]], 5), PLUM, ROSE); s.paint(ell((120, 63, 11, 11), (68, 136, 11, 11)), HONEY); s.save('sensor')
def plinth():
    s = Sheet(seed=36); s.paint(poly([(52, 98), (148, 98), (148, 188), (52, 188)]), AMBER, HONEY, body=.78, pool=.36); s.paint(poly([(40, 82), (160, 80), (160, 98), (40, 100)]), CREAM, AMBER)
    s.paint(blob([(78, 82), (68, 54), (86, 40), (90, 18), (112, 16), (118, 42), (136, 56), (124, 82)]), ROSE, PLUM); s.lift(stroke([[(84, 60), (96, 48), (100, 28)]], 4), .55); s.lift(stroke([[(66, 114), (66, 160)]], 4), .5); s.save('plinth')
def dry():
    s = Sheet(seed=37); s.paint(ell((152, 42, 20, 20)), AMBER, HONEY); s.paint(stroke([[(152 + 27 * math.cos(a), 42 + 27 * math.sin(a)), (152 + 35 * math.cos(a), 42 + 35 * math.sin(a))] for a in [i * .785 for i in range(8)]], 3), HONEY)
    s.paint(poly([(18, 176), (56, 112), (186, 112), (172, 176)]), (222, 204, 166), (196, 170, 126)); s.paint(stroke([[(34, 150), (178, 150)], [(46, 130), (182, 130)]], 1.5), SOIL, cover=False, body=.5)
    for i, (x, y) in enumerate([(66, 134), (102, 130), (142, 136), (56, 166), (96, 168), (138, 168)]): s.paint(frond(x, y + 6, 34, (-1) ** i * 12, i + 3, 3), PLUM, ROSE, cover=False)
    s.save('dry')
def sprout():
    s = Sheet(seed=38); s.paint(blob([(14, 160), (54, 142), (100, 136), (148, 142), (186, 160), (170, 184), (100, 192), (30, 184)]), SOIL, (112, 78, 56)); s.paint(blob(disc(58, 164, 13, .1, 3), disc(142, 166, 11, .1, 4)), AMBER, HONEY)
    s.paint(stroke([[(100, 146), (97, 108), (102, 62)]], 5), FOREST); s.paint(blob([(101, 74), (118, 44), (152, 34), (148, 62), (128, 78)]), LEAF, FOREST); s.paint(blob([(98, 100), (80, 72), (46, 66), (54, 92), (76, 106)]), (156, 184, 112), LEAF); s.lift(stroke([[(106, 70), (138, 46)], [(92, 96), (62, 76)]], 1.5), .7); s.save('sprout')
def samples():
    s = Sheet(seed=39)
    for x, y, r, c, e, q in [(62, 70, 44, CREAM, AMBER, 1), (134, 84, 46, AMBER, HONEY, 2), (82, 144, 44, HONEY, (164, 104, 44), 3)]: s.paint(blob(disc(x, y, r, .05, q, 15)), c, e, cover=q == 1, body=.58, pool=.12, edge=1.4); s.lift(stroke([[(x - r * .5, y - r * .3), (x - r * .1, y - r * .5), (x + r * .3, y - r * .4)]], 2.6), .7)
    s.save('samples')

# ── 地圖底圖 ──
def scene(name, w, h, land, sea, hills, k, dash, waves):
    s = Sheet(w, h, k, seed=50, z=6); s.paint(blob(sea), (164, 200, 206), (134, 182, 192), body=.72, pool=.3, cover=False); s.paint(blob(land), (212, 222, 186), (192, 208, 164), body=.84, pool=.2)
    for p, c, c2 in hills: s.paint(blob(p), c, c2, body=.8)
    s.lift(dashes(*dash), .75); s.lift(stroke(waves, 2.2), .85); s.save(name, 80)

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    wv = lambda l: [[(x, y), (x + 18, y - 4), (x + 36, y), (x + 54, y - 4), (x + 72, y)] for x, y in l]
    wide = ('map-wide', 1020, 700, [(330, 700), (338, 560), (300, 470), (352, 352), (470, 262), (560, 130), (700, 62), (880, 56), (1010, 96), (1060, 300), (1060, 740), (600, 760)], [(-60, 420), (80, 372), (220, 404), (340, 380), (460, 440), (520, 760), (-60, 780)],
            [([(610, 128), (660, 66), (724, 84), (762, 40), (840, 58), (888, 30), (960, 64), (1012, 92), (1000, 112), (800, 104)], (150, 178, 118), (112, 150, 100))], 1.7, (650, 70, 320, 34, 22, 6, 8), wv([(230, 440), (20, 640), (190, 672), (14, 450)]))
    tall = ('map-tall', 390, 690, [(-30, 345), (90, 330), (210, 322), (262, 262), (300, 190), (430, 170), (440, 720), (-40, 720)], [(-30, 170), (90, 186), (210, 172), (420, 190), (420, 360), (-30, 370)],
            [([(-20, 690), (60, 652), (150, 668), (250, 648), (410, 664), (410, 720), (-20, 720)], (150, 178, 118), (112, 150, 100))], 2.6, (10, 668, 370, 16, 16, 6, 7), wv([(112, 196), (14, 320)]))
    jobs = [(f, ()) for f in (weed, trash, bottle, mushroom, oil, strips, pot, yarn, dropper, dish, machine, pouch, cushion, sequin, shirt, sensor, plinth, dry, sprout, samples)]
    jobs += [(sheetfilm, a) for a in (('film', AMBER, HONEY, 17), ('film-a', CREAM, (222, 194, 136), 18), ('film-c', HONEY, (160, 100, 42), 19), ('mold', CREAM, AMBER, 20, True))] + [(scene, wide), (scene, tall)]
    from multiprocessing import Pool
    with Pool() as p: [x.get() for x in [p.apply_async(f, a) for f, a in jobs]]
