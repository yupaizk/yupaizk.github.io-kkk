"""手繪風插畫產生器：畫出 index.html 裡的地圖、物件和頁尾剪影。
改完執行：python3 art/make_art.py（會直接更新 index.html 兩個 ART 標記之間的內容）"""
import math, random, re, pathlib

B, R, A, W = 'var(--deep)', 'var(--leaf)', 'var(--kraft)', 'var(--paper)'
rnd = random.Random(7)

def dense(pts, closed=False, step=4):
    """通過所有點的平滑曲線"""
    n = len(pts); out = []
    for i in range(n if closed else n - 1):
        g = lambda k: pts[k % n] if closed else pts[max(0, min(n - 1, k))]
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        m = max(2, int(math.dist(b, c) / step))
        for j in range(m):
            t = j / m
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    if not closed: out.append(pts[-1])
    return out

def straight(pts, closed=False, step=16):
    n = len(pts); out = []
    for i in range(n if closed else n - 1):
        a, b = pts[i], pts[(i + 1) % n]; m = max(1, int(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m) for j in range(m)]
    if not closed: out.append(pts[-1])
    return out

def d(pts, closed=False, amp=.7):
    k = amp * (.45 if len(pts) > 1 and math.dist(pts[0], pts[1]) < 6 else 1)
    q = [(x + rnd.uniform(-k, k), y + rnd.uniform(-k, k)) for x, y in pts]
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q) + ('Z' if closed else '')

def line(pts, c=B, w=2.6, curve=False, amp=.7, extra=''):
    return f'<path d="{d(dense(pts) if curve else straight(pts), amp=amp)}" fill="none" stroke="{c}" stroke-width="{w}"{extra}/>'
def fill(pts, c, curve=False, off=(3, 2.5), amp=.7, extra=''):
    p = [(x + off[0], y + off[1]) for x, y in pts]
    return f'<path d="{d(dense(p, True) if curve else straight(p, True), True, amp)}" fill="{c}"{extra}/>'
def shape(pts, c=None, s=B, w=2.6, curve=False, off=(3, 2.5)):
    """色塊和線稿故意對不準，像雙色印刷"""
    q = dense(pts, True) if curve else straight(pts, True)
    return (fill(pts, c, curve, off) if c else '') + f'<path d="{d(q, True)}" fill="none" stroke="{s}" stroke-width="{w}"/>'
def ell(x, y, rx, ry=None, n=14): 
    ry = ry or rx
    return [(x + rx * math.cos(i / n * 6.2832), y + ry * math.sin(i / n * 6.2832)) for i in range(n)]
def rect(x, y, w, h): return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
def g(s, x=0, y=0, k=1, cls=''): return f'<g transform="translate({x} {y}) scale({k})"{" class=" + chr(34) + cls + chr(34) if cls else ""}>{s}</g>'

# ── 小圖 ────────────────────────────────────────────
def weed(h=70, c=R, lean=0):
    """石花菜：羽狀分枝"""
    s = line([(0, 0), (lean * .4 - 3, -h * .4), (lean, -h)], c, 4, True)
    for t, side, l in [(.25, -1, .30), (.38, 1, .36), (.52, -1, .34), (.64, 1, .28), (.78, -1, .2), (.86, 1, .16)]:
        x, y = lean * t - 2, -h * t; L = h * l
        ex, ey = x + side * L * .8, y - L * .75
        s += line([(x, y), (x + side * L * .5, y - L * .25), (ex, ey)], c, 3.2, True)
        s += line([(x + side * L * .45, y - L * .22), (x + side * L * .85, y - L * .2)], c, 2.6)
        s += line([(x + side * L * .6, y - L * .4), (x + side * L * .4, y - L * .8)], c, 2.6)
    return s
def wave(n=3, w=22):
    p = []
    for i in range(n * 2 + 1): p.append((i * w / 2, -5 if i % 2 else 3))
    return line(p, B, 2.4, True, .4)

def kitchen():
    s = fill(rect(-62, -70, 124, 70), W, off=(0, 0)) + shape(rect(-62, -70, 124, 70))
    s += shape([(-76, -68), (-52, -108), (56, -108), (76, -68)], R)
    for i in range(-3, 4): s += line([(i * 17, -106), (i * 20, -70)], B, 1.8)
    s += shape(rect(-50, -54, 34, 54), A) + line([(-24, -28), (-23, -26)], B, 4)
    s += shape(rect(0, -54, 48, 28), '#fff') + line([(24, -54), (24, -26)], B, 2) + line([(0, -40), (48, -40)], B, 2)
    s += shape(rect(26, -128, 16, 22), '#fff')
    s += line([(34, -134), (28, -146), (40, -156), (32, -170)], B, 2.4, True)
    return s
def pot():
    s = shape([(-36, -40), (36, -40), (31, -6), (-31, -6)], R) + shape(ell(0, -40, 36, 9, 16), A)
    s += line([(-37, -32), (-47, -32), (-46, -22), (-35, -22)]) + line([(37, -32), (47, -32), (46, -22), (35, -22)])
    for x in (-14, 2, 17): s += line([(x, -54), (x - 5, -63), (x + 5, -71), (x, -82)], B, 2.4, True)
    for x in (-20, -7, 6, 19): s += fill([(x - 5, 6), (x, -7), (x + 5, 6)], A, off=(0, 0))
    return s
def clothesline():
    s = line([(-88, 0), (-86, -92)], B, 3.4) + line([(88, 0), (86, -92)], B, 3.4)
    s += line([(-86, -86), (0, -72), (86, -86)], B, 2.2, True)
    for x, w, h, c in [(-66, 36, 46, A), (-20, 38, 52, '#fff'), (28, 34, 44, R)]:
        s += shape([(x, -78), (x + w, -76), (x + w - 2 + rnd.uniform(-4, 4), -76 + h), (x + w * .55, -72 + h), (x + 3, -78 + h)], c)
        s += line([(x + 5, -82), (x + 5, -72)], B, 4) + line([(x + w - 5, -81), (x + w - 5, -71)], B, 4)
    return s

def dump():
    s = shape([(-74, 0), (-60, -30), (-30, -36), (-14, -62), (16, -66), (34, -40), (60, -32), (76, 0)], '#D5D8D2', curve=False)
    s += shape([(-48, -2), (-52, -28), (-40, -38), (-36, -46), (-30, -38), (-18, -28), (-20, -2)], '#fff', curve=True)
    s += shape(rect(10, -30, 34, 28), '#fff') + line([(10, -30), (27, -18), (44, -30)], B, 2)
    s += shape([(-6, -40), (4, -44), (5, -58), (12, -58), (13, -44), (20, -40), (16, -26), (-3, -26)], '#fff')
    s += line([(50, -44), (56, -56)], B, 2) + line([(60, -40), (70, -50)], B, 2)
    return s
def shop():
    s = fill(rect(-66, -74, 132, 74), W, off=(0, 0)) + shape(rect(-66, -74, 132, 74))
    s += shape(rect(-56, -100, 112, 26), R)
    n = 8
    for i in range(n):
        x = -72 + i * 18
        s += shape([(x, -74), (x + 18, -74), (x + 18, -56), (x + 9, -50), (x, -56)], A if i % 2 else '#fff', B, 2.2, off=(0, 0))
    s += shape(rect(-54, -42, 62, 30), '#fff') + shape(rect(22, -44, 32, 44), B)
    s += g(use('o-bag', .24), -52, -43) + g(use('o-sequin', .24), -24, -41)
    return s
def bench():
    s = line([(-60, -34), (-64, 0)], B, 3.4) + line([(60, -34), (64, 0)], B, 3.4) + shape([(-76, -42), (76, -42), (76, -33), (-76, -33)], '#fff')
    for x, c in [(-48, '#fff'), (-8, A), (32, R)]: s += shape(ell(x + 4, -49, 18, 6, 12), c)
    s += line([(-60, -120), (-60, -58)], B, 2.6) + line([(-60, -120), (-34, -128)], B, 2.6) + shape([(-40, -134), (-26, -128), (-20, -112), (-46, -114)], A)
    s += shape([(56, -44), (56, -76), (61, -82), (61, -92), (69, -92), (69, -82), (74, -76), (74, -44)], '#fff')
    return s
def garden():
    s = shape([(-72, 0), (-62, -20), (-20, -28), (24, -26), (62, -18), (74, 0)], B, curve=True)
    s += line([(-58, -6), (-30, -12), (-6, -6)], W, 2.4, True) + line([(8, -8), (30, -14), (56, -6)], W, 2.4, True)
    for x, h in [(-40, 34), (0, 52), (40, 30)]:
        s += line([(x, -22), (x + 2, -22 - h)], B, 3)
        s += shape([(x + 2, -22 - h * .6), (x + 14, -32 - h * .6), (x + 24, -28 - h * .6), (x + 14, -20 - h * .6)], R, curve=True) + shape([(x + 1, -22 - h * .9), (x - 10, -34 - h * .9), (x - 21, -30 - h * .9), (x - 11, -21 - h * .9)], A, curve=True)
    return s
def farm():
    s = ''
    for k, y in enumerate((0, 24)):
        s += line([(-90 + k * 12, y), (0 + k * 12, y + 7), (90 + k * 12, y)], B, 2.4, True)
        for i in range(6):
            x = -76 + i * 30 + k * 12
            s += shape(ell(x, y + 1, 6), A, B, 2, off=(1, 1)) + g(weed(20), x + 14, y + 26, 1)
    return s

def use(i, k=1): return f'<use href="#{i}" transform="scale({k})"/>'

# ── 六個替代物件：顏色由 CSS 決定 ─────────────────────
F, S, H = 'var(--f)', 'var(--s)', 'var(--h)'
def obj():
    o = {}
    o['bag'] = shape([(32, 36), (88, 36), (92, 116), (28, 116)], F, S, 2.4) + shape([(32, 36), (36, 20), (84, 20), (88, 36)], H, S, 2.4) + ''.join(line([(x, 21), (x, 35)], S, 1.8) for x in (46, 60, 74)) + shape(ell(60, 74, 15, 17, 10), H, S, 2.2, True) + line([(48, 100), (72, 100)], S, 2.2)
    o['foam'] = shape([(14, 54), (60, 32), (106, 54), (60, 78)], H, S, 2.4) + shape([(14, 54), (60, 78), (60, 116), (14, 92)], F, S, 2.4) + shape([(60, 78), (106, 54), (106, 92), (60, 116)], F, S, 2.4) + shape(ell(60, 40, 15, 19, 12), H, S, 2.4, True) + ''.join(line([(x, y), (x + 2, y + 1)], S, 4) for x, y in [(26, 74), (38, 88), (48, 100), (76, 92), (88, 78), (96, 88), (30, 90)])
    o['sequin'] = ''.join(shape(ell(x, y, r, r, 12), c, S, 2.4, True) + shape(ell(x, y, 3, 3, 6), '#fff', S, 1.8, off=(0, 0)) for x, y, r, c in [(40, 40, 21, F), (80, 50, 21, H), (50, 82, 22, H), (88, 92, 17, F)]) + line([(18, 104), (26, 112)], S, 2.4) + line([(26, 104), (18, 112)], S, 2.4) + line([(104, 24), (104, 36)], S, 2.4) + line([(98, 30), (110, 30)], S, 2.4)
    o['cloth'] = shape([(38, 24), (52, 20), (60, 28), (68, 20), (82, 24), (106, 50), (92, 64), (84, 56), (86, 114), (34, 114), (36, 56), (28, 64), (14, 50)], F, S, 2.4) + shape([(52, 20), (60, 28), (68, 20), (78, 44), (60, 60), (42, 44)], H, S, 2.2) + line([(60, 60), (60, 113)], S, 2) + ''.join(line([(65, y), (67, y)], S, 4) for y in (72, 86, 100))
    o['sense'] = shape(rect(18, 26, 84, 84), F, S, 2.4) + line([(18, 46), (74, 46), (74, 64), (38, 64), (38, 84), (84, 84), (84, 110)], S, 2.6) + shape(ell(74, 46, 7), H, S, 2.2) + shape(ell(38, 84, 7), H, S, 2.2) + ''.join(line([(x, 110), (x, 118)], S, 2) for x in range(24, 102, 11)) + line([(88, 34), (94, 40), (90, 46), (96, 54)], S, 2.2)
    o['plinth'] = shape(rect(32, 60, 56, 58), F, S, 2.4) + shape([(22, 50), (98, 50), (98, 60), (22, 60)], H, S, 2.4) + shape(ell(60, 32, 18, 16, 9), H, S, 2.4, True) + line([(52, 32), (60, 27), (68, 33)], S, 2, True) + line([(44, 80), (76, 80)], S, 2) + line([(44, 92), (68, 92)], S, 2)
    return ''.join(f'<g id="o-{k}">{v}</g>' for k, v in o.items())

# ── 地圖 1080 × 660 ─────────────────────────────────
STOPS = [(150, 462, '什麼是生物材料', 0), (408, 470, '熬成一鍋膠', 0), (478, 262, '它的個性', 0), (690, 196, '塑膠的問題', 0),
         (905, 258, '可以替代什麼', 0), (884, 440, '我正在測', 0), (650, 452, '幫助世界', 0), (820, 604, '接下來', 0)]
def label(n, x, y, t):
    w = len(t) * 21 + 48; l = x - w / 2
    return f'<rect class="pill" x="{l:.0f}" y="{y}" width="{w}" height="34" rx="17"/><circle class="num" cx="{l + 17:.0f}" cy="{y + 17}" r="13"/><text class="n" x="{l + 17:.0f}" y="{y + 23}">{n}</text><text class="t" x="{l + 36:.0f}" y="{y + 24}">{t}</text>'
def world():
    land = [(330, 250), (388, 190), (470, 128), (590, 84), (730, 72), (880, 92), (990, 150), (1036, 260), (1010, 380), (950, 470), (840, 512), (720, 530), (610, 566), (480, 560), (384, 528), (326, 440), (306, 340)]
    s = ''
    for x, y in [(60, 330), (210, 270), (300, 600), (1000, 570)]: s += g(wave(3), x, y)
    s += fill(land, B, True, (4, 20), 1) + fill(land, 'var(--land)', True, (0, 0), 1)
    s += line(land + [land[0]], B, 3, True, .8)
    road = [(204, 468), (262, 512), (330, 500), (408, 508), (470, 440), (392, 368), (410, 300), (478, 292), (570, 262), (690, 232), (790, 262), (905, 296), (972, 352), (930, 446), (850, 482), (760, 446), (650, 490), (700, 548), (770, 590)]
    dd = d(dense(road), amp=.2)
    s += f'<path d="{dd}" fill="none" stroke="{B}" stroke-width="9"/><path d="{dd}" fill="none" stroke="{W}" stroke-width="5" stroke-dasharray="12 12"/>'
    s += f'<path d="{d(dense([(700, 616), (560, 604), (400, 640), (240, 632), (160, 580), (140, 520)]), amp=.2)}" fill="none" stroke="{R}" stroke-width="3.4" stroke-dasharray="3 11" stroke-linecap="round" marker-end="url(#ar)"/>'
    art = [g(weed(92, R, -8), 146, 452) + g(weed(66, R, 8), 184, 454) + g(weed(52), 116, 454),
           g(kitchen(), 390, 466, .82) + g(pot(), 470, 466, .62), g(clothesline(), 482, 256, .92), g(dump(), 690, 190, 1),
           g(shop(), 905, 252, 1), g(bench(), 890, 434, .84), g(garden(), 650, 446, .84), g(farm(), 838, 552, .86)]
    for i, (x, y, t, _) in enumerate(STOPS):
        s += f'<a class="stop" href="#s{i + 1}" data-go="{i + 1}" aria-label="第 {i + 1} 站，{t}"><rect x="{x - 105}" y="{y - 95}" width="210" height="135" fill="transparent"/><g class="spot">{art[i]}</g>{label(i + 1, x, y, t)}</a>'
    return s
def title():
    return '<text class="ttl" x="33" y="84">石花菜</text><text class="ttl" x="33" y="148">不只是石花凍</text><text class="sub" x="37" y="186">從海裡來，用完可以回去的材料</text>'

# ── 頁尾剪影：東北角的岬角 ──────────────────────────
def coast(seed, col, base):
    r = random.Random(seed); y = base; p = []
    for i in range(0, 1101, 11):
        y += r.uniform(-7, 7) + (base - y) * .06; p.append((i - 10, y + 13 * math.sin(i / 90 + seed) + 8 * math.sin(i / 37 + seed * 2)))
    return f'<path d="M-10 90L' + 'L'.join(f'{x:.0f} {v:.1f}' for x, v in p) + f'L1100 90Z" fill="{col}"/>'
def shore(seed): return coast(seed + 5, B, 62)

art = f'''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<marker id="ar" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M1 1L8 5L1 9" fill="none" stroke="{R}" stroke-width="2"/></marker>
{obj()}
</defs></svg>'''
mapsvg = f'<svg class="map" viewBox="0 0 1080 660" role="group" aria-label="石花菜的旅程地圖，共八站">{world()}{title()}</svg>'
shores = f'<svg class="shore" viewBox="0 0 1080 90" preserveAspectRatio="none" aria-hidden="true">{shore(2)}</svg>'

f = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
h = f.read_text()
for name, body in (('ART', art), ('MAP', mapsvg), ('SHORE', shores)):
    h, n = re.subn(rf'(<!--{name}-->).*?(<!--/{name}-->)', lambda m: m[1] + '\n' + body + '\n' + m[2], h, flags=re.S)
    assert n, name
f.write_text(h); print(len(art) // 1024, len(mapsvg) // 1024, 'KB')
