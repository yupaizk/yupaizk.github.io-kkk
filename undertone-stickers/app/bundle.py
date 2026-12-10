# 把後台資料、素材、字型全部打包成一個 HTML 檔：undertone-stickers/undertone.html
#
#   python3 admin/build.py      # 先更新 catalog.json（後台推算）
#   python3 app/bundle.py       # 再打包
#
# 檔案可以直接雙擊開啟（不需要伺服器、不需要網路）。
# 網頁本身不做任何 AI 或推算：心理測驗的計分表、風格提案都在這裡先算好，網頁只查表和合成圖層。
# 字型：標題用像素字（Silkscreen／DotGothic16），其餘用 Noto Sans TC，只保留頁面用到的字。
import base64, io, json, os, re, sys
from PIL import Image, ImageFilter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NAILS = os.path.join(ROOT, 'nails')
ADMIN = os.path.join(ROOT, 'admin')
FONTS = os.environ.get('FONTS', os.path.join(HERE, 'fonts'))  # 放 @fontsource 解開的資料夾
OUT = os.path.join(ROOT, 'undertone.html')

C = json.load(open(os.path.join(ADMIN, 'catalog.json'), encoding='utf-8'))
N = json.load(open(os.path.join(NAILS, 'nails.json'), encoding='utf-8'))
BY = {i['id']: i for i in C['items']}

# ---------------------------------------------------------------- 素材
A = {}

def uri(data, mime):
    return f'data:{mime};base64,' + base64.b64encode(data).decode()

def webp(im, **kw):
    b = io.BytesIO(); im.save(b, 'WEBP', method=6, **kw); return b.getvalue()

def alpha_img(a):
    """灰階 → 白色＋透明度（canvas 用 destination-in／source-in 時只看透明度）"""
    w = Image.new('RGBA', a.size, (255, 255, 255, 0)); w.putalpha(a); return w

def add(key, im, kind, q=None):
    if kind == 'rgb':
        A[key] = uri(webp(im.convert('RGB'), quality=q or 82), 'image/webp')
    elif kind == 'alpha':
        A[key] = uri(webp(im, quality=80, alpha_quality=90), 'image/webp')
    else:
        A[key] = uri(webp(im, quality=80, alpha_quality=85), 'image/webp')

# ---------------------------------------------------------------- 心理測驗計分表（建置時算好）
FIELD = {'feel': ('name', 'palette', 'material', 'elements', 'shape'), 'color': ('palette',), 'finish': ('material',),
         'amount': ('elements',), 'item': ('elements',), 'pattern': ('elements', 'palette')}
def corpus(s, fields):
    r = s['raw']; t = '；'.join(str(r.get(k, '')) for k in fields)
    if 'material' in fields and s.get('styleFinish'): t += '；' + '、'.join(s['styleFinish'])
    return t
CORP = {f: {s['name']: corpus(s, fl) for s in C['styles']} for f, fl in FIELD.items()}
SHAPEF = {s['name']: s['raw'].get('shape', '') for s in C['styles']}

def feel(name):
    f = next(x for x in C['feelings'] if x['name'] == name)
    kws = [w for w in re.split('[、；]', f['text']) if w and len(w) >= 2]
    return f, kws

# icon：st:/fin:/pat:/shape: 是素材圖；sw: 是色票；svg: 是內建小圖示
Q = []
def q(key, title, sub, opts): Q.append({'key': key, 'title': title, 'sub': sub, 'opts': opts})

# 感覺題的圖示：從該感覺自己的素材裡挑最好認的一個（可上色的用該感覺的顏色上色）
ICON_PICK = {'甜甜的': 'st:gel-cherry', '乾乾淨淨的': 'st:pearl-pearlstrand', '酷酷的': 'st:silver-gothcross', '閃閃的': 'st:gem-heart',
             '軟軟的': 'st:satin-ribbonbow', '暗暗的': 'st:silver-moon', '透明的': 'st:clear-bubbles', '金屬感的': 'st:silver-drip'}
opts = []
for n in ['甜甜的', '乾乾淨淨的', '酷酷的', '閃閃的', '軟軟的', '暗暗的', '透明的', '金屬感的']:
    f, kws = feel(n)
    pick = ICON_PICK.get(n)
    st = pick if pick in f['stickers'] else (f['stickers'] or ['fin:gloss'])[0]
    it = BY.get(st, {})
    col = next((p['hex'] for p in f['palette'] if p['hex'].upper() not in ('#FAFAF7', '#FFFFFF')), None)
    icon = st + ('@' + col if it.get('tint') and col else '')
    opts.append({'label': n, 'icon': icon, 'kws': kws, 'feeling': n})
q('feel', '今天想要什麼感覺？', '選最接近的一個，用的是後台的感覺用語表', opts)
def sw(*hx): return 'sw:' + ','.join(hx)
q('color', '打開衣櫃，最常穿的顏色是？', '配色會直接影響推算的系列', [
    {'label': '粉嫩糖果', 'icon': sw('#F6CFD6', '#F4B6C6', '#FAFAF7'), 'kws': ['淡粉', '粉', '粉彩', '糖', '奶粉'], 'pal': ['#F6CFD6', '#F4B6C6', '#FAFAF7']},
    {'label': '裸色奶茶', 'icon': sw('#E6C3B3', '#EADBC8', '#8A5A3C'), 'kws': ['裸', '膚色', '米', '奶', '棕'], 'pal': ['#E6C3B3', '#EADBC8', '#8A5A3C']},
    {'label': '黑白分明', 'icon': sw('#1E1E22', '#FAFAF7', '#1E1E22'), 'kws': ['黑', '白', '黑白'], 'pal': ['#1E1E22', '#FAFAF7']},
    {'label': '銀色金屬', 'icon': sw('#C9CCD3', '#D4B06A', '#E3B5A4'), 'kws': ['銀', '金', '鉻', '金屬', '玫瑰金'], 'pal': ['#C9CCD3', '#D4B06A']},
    {'label': '低飽和莫蘭迪', 'icon': sw('#C9B8E0', '#8FA1B5', '#A3A5AA'), 'kws': ['低飽和', '薰衣草', '灰藍', '灰粉', '鼠尾草', '天藍'], 'pal': ['#C9B8E0', '#8FA1B5', '#F3E3C3']},
    {'label': '寶石深色', 'icon': sw('#6E1A2C', '#1F6B4E', '#4A2B4F'), 'kws': ['酒紅', '祖母綠', '寶藍', '深紫', '墨藍', '寶石色'], 'pal': ['#6E1A2C', '#1F6B4E', '#4A2B4F']},
    {'label': '霓虹螢光', 'icon': sw('#FF4FA3', '#C6FF3A', '#1E1E22'), 'kws': ['霓虹', '螢光', '熱粉'], 'pal': ['#FF4FA3', '#C6FF3A', '#1E1E22']},
])
q('finish', '摸起來想要哪種質感？', '會決定底色材質', [
    {'label': '透明果凍', 'icon': 'fin:jelly', 'kws': ['果凍', '透明', '糖漿', '透光'], 'fin': 'jelly'},
    {'label': '奶油霧霧', 'icon': 'fin:cream', 'kws': ['奶油', '霧面', '雲霧', '奶白'], 'fin': 'cream'},
    {'label': '鏡面金屬', 'icon': 'fin:chrome', 'kws': ['鏡面', '鉻', '金屬', '液態'], 'fin': 'chrome'},
    {'label': '珍珠水光', 'icon': 'fin:pearly', 'kws': ['珍珠', '水光', '柔和', '光澤'], 'fin': 'pearly'},
    {'label': '絲絨貓眼', 'icon': 'fin:cateye', 'kws': ['絲絨', '絨', '貓眼', '光暈'], 'fin': 'cateye'},
    {'label': '亮亮的亮片', 'icon': 'fin:glitter', 'kws': ['亮片', '碎', '閃', '水鑽'], 'fin': 'glitter'},
])
q('amount', '飾品要放多少？', '照後台的比例表：點綴、主角、滿版', [
    {'label': '一個都不要', 'icon': 'svg:0', 'kws': ['不放', '極簡', '留白', '簡約', '幾乎不放'], 'amount': 0},
    {'label': '一兩顆點綴', 'icon': 'svg:1', 'kws': ['點綴', '一小顆', '簡單', '一兩', '單顆'], 'amount': 1},
    {'label': '每根一個主角', 'icon': 'svg:2', 'kws': ['每根一個', '主角', '每根', '每根做法不同'], 'amount': 2},
    {'label': '越多越好', 'icon': 'svg:3', 'kws': ['越多越好', '必放', '大寶石', '吊飾', '滿'], 'amount': 3},
])
q('item', '只能選一個小東西放上去？', '會優先挑這個元素', [
    {'label': '蝴蝶結', 'icon': 'st:satin-bow-white', 'kws': ['蝴蝶結', '緞帶', '芭蕾', '蕾絲'], 'els': ['bow', 'ribbonbow', 'ribbon']},
    {'label': '星星', 'icon': 'st:gold-star', 'kws': ['星星', '星', '閃光', '八芒星'], 'els': ['star', 'sparkle', 'twinkles', 'starframe', 'gemstar']},
    {'label': '櫻桃', 'icon': 'st:gold-cherry', 'kws': ['櫻桃', '水果', '糖果'], 'els': ['cherry', 'strawberry']},
    {'label': '十字・鍊條', 'icon': 'st:silver-cross', 'kws': ['十字', '鍊條', '鉚釘', '尖刺', '荊棘', '鋼珠'], 'els': ['cross', 'fleurcross', 'chain', 'stud', 'bead']},
    {'label': '珍珠', 'icon': 'st:pearl-pearl', 'kws': ['珍珠'], 'els': ['pearl', 'pearlstrand', 'pearlrow', 'pearlcluster']},
    {'label': '花', 'icon': 'st:gel-sakura', 'kws': ['花', '玫瑰', '雛菊', '小花'], 'els': ['rose', 'flower', 'daisy', 'sakura', 'tulip']},
    {'label': '愛心', 'icon': 'st:clear-heart', 'kws': ['愛心', '泡泡', '水滴'], 'els': ['heart', 'heartframe', 'bubbles', 'dewdrops']},
    {'label': '寶石', 'icon': 'st:gem-round', 'kws': ['寶石', '水鑽', '鑽'], 'els': ['gem', 'gemrow', 'marquise', 'pear', 'squaregem']},
])
q('pattern', '甲面想要什麼圖樣？', '', [
    {'label': '法式甲尖', 'icon': 'pat:french', 'kws': ['法式', '甲尖'], 'pats': ['french', 'microfrench', 'vfrench']},
    {'label': '暈染漸層', 'icon': 'pat:ombre', 'kws': ['暈染', '漸層', '水彩', '煙燻'], 'pats': ['ombre', 'blush', 'aura', 'smoky']},
    {'label': '格紋條紋', 'icon': 'pat:checker', 'kws': ['格', '條紋'], 'pats': ['checker', 'gingham', 'plaid', 'stripes']},
    {'label': '動物紋', 'icon': 'pat:leopard', 'kws': ['豹紋', '斑馬', '玳瑁', '動物紋'], 'pats': ['leopard', 'zebra', 'tortoise']},
    {'label': '點點小圖', 'icon': 'pat:dots', 'kws': ['波點', '圓點', '小黑點', '小星星'], 'pats': ['dots', 'jpdots', 'stars', 'hearts']},
    {'label': '細線條', 'icon': 'pat:linesw', 'kws': ['細線', '線', '漩渦', '描邊'], 'pats': ['linesw', 'vlines', 'outline']},
    {'label': '素色就好', 'icon': 'fin:gloss', 'kws': ['素色', '極簡', '不放裝飾', '留白'], 'pats': []},
])
SH_ZH = {i['key']: i['name'] for i in C['items'] if i['kind'] == 'shape'}
SH_KW = {'round': ['圓'], 'oval': ['橢圓'], 'almond': ['杏仁'], 'squoval': ['方圓'], 'square': ['方'], 'coffin': ['棺材', '芭蕾'], 'stiletto': ['尖錐']}
def shape_hit(style, kw):
    toks = [re.sub('^(超長|中長|短|中|長)', '', t.strip()) for t in re.split('[、；～;（）():]', SHAPEF[style])]
    return any(t == kw or (len(kw) > 1 and kw in t) for t in toks if t)
q('shape', '最喜歡哪種甲型？', '', [{'label': SH_ZH[k], 'icon': 'shape:' + k, 'kws': SH_KW[k], 'shape': k} for k in SH_KW])

# 每個選項對每個風格的分數（0～1）和命中的字；越少風格寫到的字越有分量（idf）
import math
def idf(field, k):
    df = sum(1 for t in CORP[field].values() if k in t)
    return math.log(1 + len(C['styles']) / (1 + df))
for qq in Q:
    for o in qq['opts']:
        sc, hit = {}, {}
        for s in C['styles']:
            n = s['name']
            if qq['key'] == 'shape':
                h = [k for k in o['kws'] if shape_hit(n, k)]
                v = 1.0 if h else 0
            else:
                cp = CORP[qq['key']]
                h = [k for k in o['kws'] if k in cp[n]]
                tot = sum(idf(qq['key'], k) for k in o['kws'])
                v = min(1.0, sum(idf(qq['key'], k) for k in h) / max(1.2, .45 * tot))
            if v: sc[n] = round(v, 2); hit[n] = h
        o['score'] = sc; o['hit'] = hit
W = {'feel': 1.4, 'color': 1.2, 'finish': 1.0, 'amount': .8, 'item': 1.0, 'pattern': 1.0, 'shape': .5}
for qq in Q: qq['w'] = W[qq['key']]

if '--quiz' in sys.argv:  # 檢查用：印出每個選項推到的風格
    for qq in Q:
        print('==', qq['title'])
        for o in qq['opts']:
            print('  ', o['label'], sorted(o['score'].items(), key=lambda x: -x[1])[:6])
    sys.exit()

# ---------------------------------------------------------------- 打包素材

SOFT = {'gloss', 'cream', 'jelly', 'glass', 'milky', 'satin', 'matte', 'frost'}

def topcoat(m):
    """亮油高光（灰階）：左上一顆橢圓反光、右下一點小亮點、甲尖和甲根各一點柔光。
    用到邊緣的距離（distance transform）讓反光跟著甲型的弧度彎。"""
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    H, W = m.shape; d = distance_transform_edt(m)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rows = np.where(m.any(1))[0]; top, bot = rows.min(), rows.max()
    cols = [np.where(r)[0] for r in m]; cxr = np.array([(c.min() + c.max()) / 2 if len(c) else W / 2 for c in cols], np.float32)[:, None]
    hw = np.array([(c.max() - c.min()) / 2 if len(c) else 1 for c in cols], np.float32)[:, None]
    u = (xx - cxr) / np.maximum(hw, 1)                          # 每一列 -1（左緣）～1（右緣）
    t = (yy - top) / max(bot - top, 1)                          # 0 甲尖 ～ 1 甲根
    ss = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    # 凝膠表面像一面彎的鏡子：反光是幾個「長橢圓窗戶」的倒影，邊緣清楚、兩端圓，跟著甲面弧度彎
    def oval(u0, t0, a, b, soft=.22, k=1.0):
        r = np.sqrt(((u - u0) / a) ** 2 + ((t - t0) / b) ** 2)
        inside = 1 - ss(1 - soft, 1.0, r)
        along = 1 - .35 * np.clip((t - t0) / b, 0, 1) ** 2      # 靠甲根那端稍微淡一點
        return inside * along * k
    sw = .02 * np.sin(t * 3.1)                                  # 微微的弧度，像彎曲的倒影
    main = oval(-.40 + sw, .30, .17, .15, .25, .85)           # 主反光：左上一顆橢圓（不拉成長直條）
    main = np.maximum(main, oval(.42, .66, .07, .06, .45, .35))   # 右下一點小亮點
    main = np.maximum(main, oval(-.08, .13, .34, .022, .5, .32))  # 甲尖附近一小段橫向反光
    main *= m
    glow = np.exp(-((d - 60) / 34) ** 2) * ss(.2, -.4, u) * ss(.02, .2, t) * (1 - ss(.7, .95, t)) * .14   # 柔和的大片光暈
    root = np.exp(-((t - .9) / .05) ** 2 - (u / .5) ** 2) * .08
    rim = np.exp(-((d - 5) / 3.5) ** 2) * .16 * (1 - ss(.85, 1, t))    # 邊緣一圈細亮邊（厚凝膠的邊）
    g = gaussian_filter(main, 1.1) + gaussian_filter(glow + root, 10) + gaussian_filter(rim, 1.2)
    g = np.clip(g, 0, 1) * m
    # 鏡面金屬的環境倒影：跟著甲面弧度的寬亮帶＋暗帶，柔和、沒有硬直條
    env = .62 * np.exp(-((u + .36) / .24) ** 2) + .30 * np.exp(-((u - .5) / .2) ** 2) + .10
    env *= .8 + .2 * np.cos(t * 3.0)
    env = np.clip(gaussian_filter(env * m, 4), 0, 1) * m
    return (Image.fromarray((g * 255).astype(np.uint8)).convert('RGB'),
            Image.fromarray((env * 255).astype(np.uint8)).convert('RGB'))

PAT = {}
def build_assets():
    for s, f in N['shapes'].items():
        add('sh/' + s, alpha_img(Image.open(os.path.join(NAILS, f['mask'])).split()[3]), 'alpha')
        e = Image.open(os.path.join(NAILS, f['edge'])).convert('RGBA')
        blk = Image.new('RGBA', e.size, (0, 0, 0, 0)); blk.putalpha(e.split()[3])
        add('ed/' + s, blk, 'alpha')
    for s, f in N['shapes'].items():   # 亮油高光：沿著甲型邊緣走的柔和反光（每種甲型一張）
        g, env = topcoat(np.asarray(Image.open(os.path.join(NAILS, f['mask'])).split()[3]) > 127)
        add('mt/' + s, env, 'rgb'); add('gl/' + s, g, 'rgb'); add('gs/' + s, g.filter(ImageFilter.GaussianBlur(16)), 'rgb')
    ref = np.asarray(Image.open(os.path.join(NAILS, N['shapes']['almond']['mask'])).split()[3]) > 127
    # 貓眼的「中間材質」：很細的磁粉，順著磁力方向排列，看起來像絲綢的細閃
    rng = np.random.default_rng(7)
    from scipy.ndimage import gaussian_filter as gf
    n0 = rng.random((800, 400)).astype(np.float32)
    fine = np.clip((n0 - .82) * 6, 0, 1)                      # 細亮點
    silk = gf(rng.random((800, 400)).astype(np.float32), (0.6, 3.5))   # 橫向拉長的絲光
    silk = np.clip((silk - silk.mean()) * 9 + .5, 0, 1)
    tex = np.clip(fine * .9 + silk * .55, 0, 1)
    add('ey/silk', Image.fromarray((tex * 255).astype(np.uint8)).convert('RGB'), 'rgb', 60)
    from scipy.ndimage import median_filter
    def flatten(a):
        # 3D 打光留下的直條（亮條和暗條都有）只跟 x 有關：每欄中位數是直條，換成大範圍平滑後的值
        prof = np.median(a, 0)
        base = gf(median_filter(prof, size=(181, 1), mode='nearest'), (25, 0), mode='nearest')
        return a - prof[None] + base[None]
    for k, f in N['finishes'].items():
        sh = np.asarray(Image.open(os.path.join(NAILS, f['shade'])).convert('RGB'), np.float32) / 255
        # 明暗層也有兩條直的暗線（燈光的陰影面）：把比寬的明暗變化更暗的窄條補平
        sh = np.clip(flatten(sh), 0, 1)
        p92 = np.percentile(sh[ref].mean(-1), 92)        # 提亮：明暗層最亮的地方拉到接近 1，顏色不再偏暗
        sh = np.clip(sh * min(1.35, .97 / max(p92, 1e-3)), 0, 1) ** .9
        add('fs/' + k, Image.fromarray((sh * 255).astype(np.uint8)), 'rgb')
        li = np.asarray(Image.open(os.path.join(NAILS, f['light'])).convert('RGB'), np.float32)
        # 去掉 3D 燈光留下的兩條直條反光：每欄取中位數當成直條，只扣掉比寬柔光多出來的窄條部分，亮片等細節保留
        li = Image.fromarray(np.clip(flatten(li), 0, 255).astype(np.uint8))
        if k in SOFT: li = li.filter(ImageFilter.GaussianBlur(12))
        add('fl/' + k, li, 'rgb')
        add('fb/' + k, li.filter(ImageFilter.GaussianBlur(14)), 'rgb')   # 霧面／緞光用的柔光
        add('fa/' + k, alpha_img(Image.open(os.path.join(NAILS, f['alpha'])).convert('L')), 'alpha')
    for k, p in N['patterns'].items():
        def one(fl):
            key = 'pt/' + fl.split('patterns/')[1].rsplit('.', 1)[0]
            add(key, alpha_img(Image.open(os.path.join(NAILS, fl)).split()[3]), 'alpha'); return key
        PAT[k] = {s: [one(x) for x in l] for s, l in p['layers'].items()} if p['perShape'] else [one(x) for x in p['layers']]
    for i in C['items']:
        if i['kind'] == 'sticker':
            st = Image.open(os.path.join(ROOT, 'stickers', os.path.basename(i['file']))).convert('RGBA').resize((256, 256), Image.LANCZOS)
            add('st/' + i['id'][3:], st, 'rgba')
        else:
            A['th/' + i['id']] = uri(open(os.path.join(ADMIN, i['thumb']), 'rb').read(), 'image/webp')
    # 風格提案的五片在網頁上即時合成，不再內嵌預覽圖


build_assets()

# ---------------------------------------------------------------- 給網頁的資料
DATA = dict(C)
DATA['quiz'] = Q
DATA['pat'] = PAT
DATA['fin'] = {k: v['zh'] for k, v in N['finishes'].items()}
DATA['size'] = N['size']
# 每張預先算好的飾品用了哪些 3D 選項（第二材質、刻面數…），即時改材質、顏色、厚度時沿用
JOBS = json.load(open(os.path.join(ROOT, 'studio', 'jobs.json'), encoding='utf-8'))
DATA['stOpt'] = {j[2]: {k: v for k, v in (j[3] if len(j) > 3 else {}).items() if k not in ('col', 'flat', 'k')} for j in JOBS}
DATA['stOpt'] = {k: v for k, v in DATA['stOpt'].items() if v}

tpl = open(os.path.join(HERE, 'app.html'), encoding='utf-8').read()

# ---------------------------------------------------------------- 字型（只留用到的字）
def chars_of(s): return set(s)
used = chars_of(tpl) | chars_of(json.dumps(DATA, ensure_ascii=False))
title_chars = set()
for m in re.finditer(r'data-px[^>]*>([^<]*)<', tpl): title_chars |= set(m.group(1))
for m in re.finditer(r'PX\(([^)]*)\)', tpl): title_chars |= set(m.group(1))
title_chars |= set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!?%+-✦★/.:·・#&') | set(''.join(s['name'] for s in C['styles']))
title_chars |= set(''.join(q['title'] for q in Q))
title_chars |= set('心理測驗換裝搭配後台你的系列結果美甲生成器指甲人格素材圖庫風格提案參考圖感覺用語規則推算對照表配對排行為什麼是五指一覽')

def parse_ranges(s):
    out = set()
    for part in s.split(','):
        part = part.strip().replace('U+', '')
        if '-' in part:
            a, b = part.split('-'); out |= set(range(int(a, 16), int(b, 16) + 1))
        elif '?' in part:
            out |= set(range(int(part.replace('?', '0'), 16), int(part.replace('?', 'F'), 16) + 1))
        else:
            out.add(int(part, 16))
    return out

def faces(pkg, weight, chars, family):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    base = os.path.join(FONTS, pkg, 'package')
    css = open(os.path.join(base, f'{weight}.css'), encoding='utf-8').read()
    need = {ord(c) for c in chars}
    res = []
    for blk in re.findall(r'@font-face\s*{[^}]*}', css):
        f = re.search(r"url\(\./files/([^)]+\.woff2)\)", blk).group(1)
        ur = re.search(r'unicode-range:\s*([^;]+);', blk)
        rng = parse_ranges(ur.group(1)) if ur else need
        cps = need & rng
        if not cps: continue
        font = TTFont(os.path.join(base, 'files', f))
        cmap = font.getBestCmap() or {}
        cps = {c for c in cps if c in cmap}
        if not cps: continue
        opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']; opt.notdef_outline = True
        sub = subset.Subsetter(opt); sub.populate(unicodes=cps); sub.subset(font)
        b = io.BytesIO(); font.flavor = 'woff2'; font.save(b)
        res.append(f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;font-display:block;"
                   f"src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()}) format('woff2');"
                   f"unicode-range:{','.join('U+%X' % c for c in sorted(cps))}}}")
    return res

css = []
if os.path.isdir(FONTS):
    body = ''.join(sorted(used))
    for w in (400, 500, 700, 900):
        css += faces('fontsource-noto-sans-tc', w, body, 'Noto Sans TC')
    css += faces('fontsource-silkscreen', 400, ''.join(title_chars), 'PX')
    css += faces('fontsource-silkscreen', 700, ''.join(title_chars), 'PX')
    css += faces('fontsource-dotgothic16', 400, ''.join(title_chars), 'PXZH')
else:
    print('沒有字型資料夾，改用系統字型：', FONTS)

# ---------- 即時 3D 飾品：把 three.js、studio 的模型和材質包成一般 <script> ----------
STUDIO = os.path.join(ROOT, 'studio')
def es_to_script(src, name):
    """把 ES module 改成一般 script：import {..} from 'three' → 從 THREE 取；export {..} → 放到 THREE_ADD"""
    src = re.sub(r"import\s*\{([^}]*)\}\s*from\s*'three';", lambda m: 'const {' + m.group(1) + '}=THREE;', src)
    def ex(m):
        parts = [x.strip() for x in m.group(1).split(',') if x.strip()]
        kv = [(p.split(' as ')[1].strip() + ':' + p.split(' as ')[0].strip()) if ' as ' in p else p for p in parts]
        return 'Object.assign(THREE_ADD,{' + ','.join(kv) + '});'
    src = re.sub(r"export\s*\{([^}]*)\};?", ex, src)
    names = re.findall(r"^export\s+(?:function|class|const|let)\s+(\w+)", src, flags=re.M)
    src = re.sub(r"^export\s+(function|class|const|let)\s", r"\1 ", src, flags=re.M)
    if names: src += '\nObject.assign(THREE_ADD,{' + ','.join(names) + '});'
    return '(function(){' + src + '\n})();'
def studio_bundle():
    three = open(os.path.join(STUDIO, 'node_modules/three/build/three.module.min.js'), encoding='utf-8').read()
    i = three.rindex('export{'); ex = three[i + 7:three.rindex('}')]
    kv = [(q.split(' as ')[1] + ':' + q.split(' as ')[0]) if ' as ' in q else q + ':' + q for q in ex.split(',')]
    out = ['(function(){' + three[:i] + '\nwindow.THREE={' + ','.join(kv) + '};})();', 'window.THREE_ADD={};']
    J = 'node_modules/three/examples/jsm/'
    for f in ('environments/RoomEnvironment.js', 'geometries/ParametricGeometry.js', 'utils/BufferGeometryUtils.js'):
        out.append(es_to_script(open(os.path.join(STUDIO, J + f), encoding='utf-8').read(), f))
    more = open(os.path.join(STUDIO, 'els-more.js'), encoding='utf-8').read().replace('export default function more', 'function more')
    st = open(os.path.join(STUDIO, 'studio.html'), encoding='utf-8').read()
    st = st[st.index('<script type="module">') + 22:st.rindex('</script>')]
    st = re.sub(r"^import .*$", '', st, flags=re.M)
    rep = [("const S=768", "const S=SIZE"), ("document.body.appendChild(R.domElement);", ""),
           ("window.render=(el,mat,opt={})=>{", "const render=(el,mat,opt={})=>{"),
           ("return cv.toDataURL('image/png');};", "return cv;};"),
           ("grp.scale.setScalar(k);", "grp.scale.setScalar(k);grp.scale.z*=opt.th??1;"),
           ("window.ready=true;", "return {render,MATS:Object.keys(MATS),EL:Object.keys(EL)};")]
    for a, b in rep:
        assert a in st, a
        st = st.replace(a, b)
    out.append('window.STUDIO=function(SIZE){const {RoomEnvironment,ParametricGeometry,mergeVertices}=THREE_ADD;\n' + more + '\n' + st + '\n};')
    js = '\n'.join(out)
    assert '</script' not in js
    return js
STUDIO_JS = studio_bundle()

html = (tpl.replace('/*STUDIO*/', STUDIO_JS).replace('/*FONTS*/', '\n'.join(css))
           .replace('/*DATA*/null', json.dumps(DATA, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
           .replace('/*ASSETS*/null', json.dumps(A, separators=(',', ':'))))
open(OUT, 'w', encoding='utf-8').write(html)
print(f'{OUT}  {len(html)/1e6:.1f} MB  素材 {len(A)}  字型 {len(css)} 段')
