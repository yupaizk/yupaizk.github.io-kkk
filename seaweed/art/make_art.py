"""產生 index.html 裡的地圖路線和六個替代物件（細線、平塗）。
改完執行：python3 art/make_art.py（會更新 index.html 兩個標記之間的內容）"""
import math, re, pathlib

def smooth(pts, closed=False):
    """通過所有點的平滑曲線（Catmull-Rom 轉貝茲）"""
    n = len(pts); g = lambda k: pts[k % n] if closed else pts[max(0, min(n - 1, k))]
    s = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    for i in range(n if closed else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        s += 'C' + ' '.join(f'{v:.1f}' for v in (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, *c))
    return s + ('Z' if closed else '')
def poly(pts, closed=False): return 'M' + 'L'.join(f'{x:g} {y:g}' for x, y in pts) + ('Z' if closed else '')
def line(pts, c, curve=False): return f'<path d="{(smooth if curve else poly)(pts)}" fill="none" stroke="{c}" stroke-width="1.3" vector-effect="non-scaling-stroke"/>'
def shape(pts, f, c, curve=False): return f'<path d="{(smooth if curve else poly)(pts, True)}" fill="{f}" stroke="{c}" stroke-width="1.3" vector-effect="non-scaling-stroke"/>'
def ell(x, y, rx, ry=None, n=12): return [(x + rx * math.cos(i / n * 6.2832), y + (ry or rx) * math.sin(i / n * 6.2832)) for i in range(n)]
def rect(x, y, w, h): return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]

# ── 六個替代物件：顏色由 CSS 決定 ─────────────────────
F, S, H = 'var(--f)', 'var(--s)', 'var(--h)'
def obj():
    o = {}
    o['bag'] = shape([(32, 36), (88, 36), (92, 116), (28, 116)], F, S) + shape([(32, 36), (36, 20), (84, 20), (88, 36)], H, S) + ''.join(line([(x, 21), (x, 35)], S) for x in (46, 60, 74)) + shape(ell(60, 74, 15, 17, 10), H, S, True) + line([(48, 100), (72, 100)], S)
    o['foam'] = shape([(14, 54), (60, 32), (106, 54), (60, 78)], H, S) + shape([(14, 54), (60, 78), (60, 116), (14, 92)], F, S) + shape([(60, 78), (106, 54), (106, 92), (60, 116)], F, S) + shape(ell(60, 40, 15, 19, 12), H, S, True) + ''.join(line([(x, y), (x + 2, y + 1)], S) for x, y in [(26, 74), (38, 88), (48, 100), (76, 92), (88, 78), (96, 88), (30, 90)])
    o['sequin'] = ''.join(shape(ell(x, y, r, r, 12), c, S, True) + shape(ell(x, y, 3, 3, 6), 'var(--p)', S) for x, y, r, c in [(40, 40, 21, F), (80, 50, 21, H), (50, 82, 22, H), (88, 92, 17, F)]) + line([(18, 104), (26, 112)], S) + line([(26, 104), (18, 112)], S) + line([(104, 24), (104, 36)], S) + line([(98, 30), (110, 30)], S)
    o['cloth'] = shape([(38, 24), (52, 20), (60, 28), (68, 20), (82, 24), (106, 50), (92, 64), (84, 56), (86, 114), (34, 114), (36, 56), (28, 64), (14, 50)], F, S) + shape([(52, 20), (60, 28), (68, 20), (78, 44), (60, 60), (42, 44)], H, S) + line([(60, 60), (60, 113)], S) + ''.join(line([(65, y), (67, y)], S) for y in (72, 86, 100))
    o['sense'] = shape(rect(18, 26, 84, 84), F, S) + line([(18, 46), (74, 46), (74, 64), (38, 64), (38, 84), (84, 84), (84, 110)], S) + shape(ell(74, 46, 7), H, S) + shape(ell(38, 84, 7), H, S) + ''.join(line([(x, 110), (x, 118)], S) for x in range(24, 102, 11)) + line([(88, 34), (94, 40), (90, 46), (96, 54)], S)
    o['plinth'] = shape(rect(32, 60, 56, 58), F, S) + shape([(22, 50), (98, 50), (98, 60), (22, 60)], H, S) + shape(ell(60, 32, 18, 16, 9), H, S, True) + line([(52, 32), (60, 27), (68, 33)], S, True) + line([(44, 80), (76, 80)], S) + line([(44, 92), (68, 92)], S)
    return ''.join(f'<g id="o-{k}">{v}</g>' for k, v in o.items())

# ── 地圖：底下的島是 WebGL 薄膜，這裡只畫路線和站名 ──
NAMES = ['什麼是生物材料', '塑膠的問題', '熬成一鍋膠', '它的個性', '目前的成果', '展覽實驗', '接下來的計畫', '可能的產品', '幫助世界']
# 每站：x, y, 文字靠齊（s 右邊、e 左邊、c 置中）, dx, dy
WIDE = dict(size=(1080, 720), font=21, cls='wide',
    stops=[(132, 486, 'c', 0, 38), (424, 440, 's', 20, 12), (508, 312, 's', 20, 7), (652, 186, 'c', 0, -22), (786, 278, 's', 20, 7), (806, 392, 's', 20, 7), (700, 478, 's', 20, 14), (560, 548, 'e', -20, 7), (900, 654, 's', 20, 7)],
    extra={1: [(280, 500)], 8: [(700, 640)]}, back=[(880, 664), (640, 702), (360, 692), (180, 620), (134, 552)],
    words=[('ttl', 32, 122, 'Shihua'), ('ttl', 32, 226, 'Plasticity'), ('sub', 38, 282, '石花菜，不只是石花凍')])
TALL = dict(size=(390, 660), font=17, cls='tall',
    stops=[(46, 212, 's', 14, 6), (118, 284, 's', 14, -4), (232, 322, 's', 14, 4), (190, 366, 'e', -14, 6), (222, 408, 's', 14, 6), (156, 442, 'e', -14, 6), (204, 488, 's', 14, 6), (128, 528, 's', 14, 6), (86, 606, 's', 14, 6)],
    extra={}, back=[(74, 604), (22, 520), (16, 380), (30, 270), (42, 226)],
    words=[('ttl', 18, 68, 'Shihua'), ('ttl', 18, 126, 'Plasticity'), ('sub', 22, 160, '石花菜，不只是石花凍')])

def world(m):
    pts = []
    for i, st in enumerate(m['stops']): pts += m['extra'].get(i, []) + [st[:2]]
    k = m['font']; route = smooth(pts); back = smooth(m['back'])
    s = f'<path class="way" pathLength="1" d="{route}"/><path class="way back" d="{back}"/>'
    s += f'<circle class="drop" r="{k * .24:.1f}"><animateMotion dur="26s" repeatCount="indefinite" path="{route}L{back[1:]}"/></circle>'
    for i, ((x, y, a, dx, dy), t) in enumerate(zip(m['stops'], NAMES), 1):
        w = len(t) * k + k * 1.2; l = {'c': x - w / 2, 's': x + dx, 'e': x + dx - w}[a]
        x0, x1 = min(l, x - 14) - 8, max(l + w, x + 14) + 8; y0, y1 = min(y - 20, y + dy - k - 6), max(y + 20, y + dy + 12)
        s += f'<a class="stop" style="--i:{i}" href="#s{i}" data-go="{i}" data-x="{x / m["size"][0]:.3f}" data-y="{y / m["size"][1]:.3f}" aria-label="第 {i} 站，{t}"><rect x="{x0:.0f}" y="{y0:.0f}" width="{x1 - x0:.0f}" height="{y1 - y0:.0f}" fill="transparent"/><circle class="dot" cx="{x}" cy="{y}" r="{k * .29:.1f}"/><text class="n" x="{l:.0f}" y="{y + dy}">{i}</text><text class="t" x="{l + k:.0f}" y="{y + dy}">{t}</text></a>'
    return s

art = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{obj()}</defs></svg>'
def svg(m, body, attr): return f'<svg class="map {m["cls"]}" viewBox="0 0 {m["size"][0]} {m["size"][1]}" {attr}>{body}</svg>'
words = ''.join(svg(m, ''.join(f'<text class="{c}" x="{x}" y="{y}">{t}</text>' for c, x, y, t in m['words']), 'aria-hidden="true"') for m in (WIDE, TALL))
route = ''.join(svg(m, world(m), 'role="group" aria-label="石花菜的旅程地圖，共九站"') for m in (WIDE, TALL))

f = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
h = f.read_text()
for name, body in (('ART', art), ('WORDS', words), ('MAP', route)):
    h, n = re.subn(rf'(<!--{name}-->).*?(<!--/{name}-->)', lambda m: m[1] + '\n' + body + '\n' + m[2], h, flags=re.S)
    assert n, name
f.write_text(h)
