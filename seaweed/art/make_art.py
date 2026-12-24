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

# ── 地圖 1080 × 720：底下的島是 WebGL 薄膜，這裡只畫路線和站名 ──
STOPS = [(132, 486, '什麼是生物材料', 'c', 0, 38), (424, 440, '熬成一鍋膠', 's', 20, 12), (508, 300, '它的個性', 's', 20, 7), (652, 186, '塑膠的問題', 'c', 0, -22),
         (786, 296, '可以替代什麼', 's', 20, 7), (782, 448, '我正在測', 's', 20, 7), (626, 520, '幫助世界', 'e', -20, 7), (900, 654, '接下來', 's', 20, 7)]
def world():
    p = [(x, y) for x, y, *_ in STOPS]
    route = p[:1] + [(280, 500)] + p[1:7] + [(720, 622)] + p[7:]
    s = f'<path class="way" d="{smooth(route)}"/><path class="way back" d="{smooth([(880, 664), (640, 700), (360, 690), (180, 620), (134, 550)])}"/>'
    for i, (x, y, t, a, dx, dy) in enumerate(STOPS, 1):
        w = len(t) * 21 + 26; l = {'c': x - w / 2, 's': x + dx, 'e': x + dx - w}[a]
        x0, x1 = min(l, x - 14) - 10, max(l + w, x + 14) + 10; y0, y1 = min(y - 24, y + dy - 34), max(y + 24, y + dy + 18)
        s += f'<a class="stop" href="#s{i}" data-go="{i}" aria-label="第 {i} 站，{t}"><rect x="{x0:.0f}" y="{y0}" width="{x1 - x0:.0f}" height="{y1 - y0}" fill="transparent"/><circle class="dot" cx="{x}" cy="{y}" r="6"/><text class="n" x="{l:.0f}" y="{y + dy}">{i}</text><text class="t" x="{l + 22:.0f}" y="{y + dy}">{t}</text></a>'
    return s

art = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{obj()}</defs></svg>'
words = '<svg class="map words" viewBox="0 0 1080 720" aria-hidden="true"><text class="ttl" x="32" y="122">Shihua</text><text class="ttl" x="32" y="226">Plasticity</text><text class="sub" x="38" y="282">石花菜，不只是石花凍</text></svg>'
route = f'<svg class="map" viewBox="0 0 1080 720" role="group" aria-label="石花菜的旅程地圖，共八站">{world()}</svg>'

f = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
h = f.read_text()
for name, body in (('ART', art), ('WORDS', words), ('MAP', route)):
    h, n = re.subn(rf'(<!--{name}-->).*?(<!--/{name}-->)', lambda m: m[1] + '\n' + body + '\n' + m[2], h, flags=re.S)
    assert n, name
f.write_text(h)
