# 把 nails/ 和 stickers/ 的素材合成成指甲（後台預覽圖用；生成器在網頁上用同一套公式）
#
# 一根指甲的公式（每個像素）：
#   α   = 底色材質的透明度（alpha.png），圖樣蓋到的地方變成 1
#   顏色 = 使用者挑的底色；圖樣遮罩的地方換成圖樣的顏色
#   結果 = 甲床色 ×(1−α) ＋ 顏色 × shade × α ＋ light
#   再乘上甲型的邊緣陰影（shapes/<甲型>-edge.png），用甲型遮罩（shapes/<甲型>.png）裁切
# 貼圖：tint＝true 的白色貼圖可以上色（multiply），貼圖本體約佔圖寬 67%
import json, os
from functools import lru_cache
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # undertone-stickers/
NAILS = os.path.join(ROOT, 'nails')
M = json.load(open(os.path.join(NAILS, 'nails.json'), encoding='utf-8'))
BED = '#F2D0C6'  # 甲床（自然指甲）的顏色

@lru_cache(maxsize=None)
def _load(path, mode):
    a = np.asarray(Image.open(path).convert(mode), dtype=np.float32) / 255
    if mode == 'RGB' and os.sep + 'finishes' + os.sep in path:
        # 3D 打光在 shade／light 留下的直條（兩條亮線、兩條暗線）只跟 x 有關：換成大範圍平滑後的值
        from scipy.ndimage import gaussian_filter, median_filter
        prof = np.median(a, 0)
        base = gaussian_filter(median_filter(prof, size=(181, 1), mode='nearest'), (25, 0), mode='nearest')
        a = np.clip(a - prof[None] + base[None], 0, 1)
    return a

def L(p, mode='RGB'):
    return _load(os.path.join(NAILS, p), mode)

def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255

def tint(img, col):
    """白色貼圖上色：明暗乘上顏色，透明度不變"""
    a = np.asarray(img, dtype=np.float32) / 255
    rgb = a[..., :3] * hexc(col)
    return Image.fromarray((np.dstack([rgb, a[..., 3:]]) * 255).astype(np.uint8), 'RGBA')

def nail(shape, fin, col, pats=(), stickers=(), bed=BED):
    """pats：[(圖樣key, [每層顏色…]), …]；stickers：[(檔名, 中心x比例, 中心y比例, 直徑比例, 上色或None), …]"""
    f = M['finishes'][fin]; A = L(f['shade']); B = L(f['light'])
    alb = np.ones_like(A) * hexc(col)
    a = L(f['alpha'], 'L').copy() if 'alpha' in f else np.ones(A.shape[:2], np.float32)
    for key, cols in pats:
        p = M['patterns'][key]; lay = p['layers'][shape] if p['perShape'] else p['layers']
        for fl, c in zip(lay, cols):
            m = L(fl, 'RGBA')[..., 3:4]; alb = alb * (1 - m) + hexc(c) * m; a = np.maximum(a, m[..., 0])
    a3 = a[..., None]
    rgb = np.clip(hexc(bed) * (1 - a3) + alb * A * a3 + B, 0, 1)
    mask = L(M['shapes'][shape]['mask'], 'L'); edge = L(M['shapes'][shape]['edge'], 'RGBA')[..., 3:4]
    rgb = rgb * (1 - edge)
    im = Image.fromarray((np.clip(np.dstack([rgb, mask[..., None]]), 0, 1) * 255).astype(np.uint8), 'RGBA')
    W, H = im.size
    for fn, cx, cy, d, tc in stickers:
        st = Image.open(os.path.join(ROOT, 'stickers', fn)).convert('RGBA')
        if tc: st = tint(st, tc)
        size = int(W * d / 0.67); st = st.resize((size, size), Image.LANCZOS)
        im.alpha_composite(st, (int(W * cx - size / 2), int(H * cy - size / 2)))
    # 飾品超出甲面的部分保留（立體飾品本來就會凸出），但甲面外的落影裁掉
    return im

def hand(nails, bg=(246, 241, 236), scale=.34):
    """五根並排（拇指略寬）"""
    sizes = [1.12, 1, 1.05, 1, .86]
    ims = [n.resize((int(400 * scale * s), int(800 * scale * s)), Image.LANCZOS) for n, s in zip(nails, sizes)]
    gap = 18; W = sum(i.width for i in ims) + gap * 6; H = max(i.height for i in ims) + 40
    out = Image.new('RGBA', (W, H), bg + (255,)); x = gap
    for i in ims:
        out.alpha_composite(i, (x, H - 20 - i.height)); x += i.width + gap
    return out.convert('RGB')
