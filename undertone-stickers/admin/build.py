# 後台資料建置：python3 admin/build.py（在 undertone-stickers 資料夾）
# 讀 manifest.json、nails/nails.json、reference/backend.json，
# 1. 做縮圖（admin/thumbs/）
# 2. 幫每個素材分類
# 3. 用關鍵字對照表，把後台的文字（風格、參考圖、感覺、搭配）推算成實際的素材、顏色、甲型
# 4. 每個風格先算好一組提案和 5 指預覽圖
# 全部寫進 admin/catalog.json；後台網頁只讀這個檔，不呼叫 AI、也不即時運算。
import json, os, re, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose as C

ROOT = C.ROOT; ADM = os.path.join(ROOT, 'admin'); TH = os.path.join(ADM, 'thumbs')
J = lambda p: json.load(open(os.path.join(ROOT, p), encoding='utf-8'))
MAN = J('manifest.json'); NM = C.M; KB = J('reference/backend.json')
FORCE = '--force' in sys.argv

def save_thumb(im, rel, w):
    path = os.path.join(TH, rel); os.makedirs(os.path.dirname(path), exist_ok=True)
    if FORCE or not os.path.exists(path):
        im = im.copy(); im.thumbnail((w, w * 3)); im.save(path, 'WEBP', quality=86, method=5)
    return 'thumbs/' + rel

# ---------- 分類 ----------
EL_CAT = {
    '愛心': ['heart', 'pearlheart', 'heartframe', 'wingheart'],
    '星星與閃光': ['star', 'sharpstar', 'sparkle', 'twinkles', 'starframe'],
    '天空與天體': ['moon', 'moonstar', 'sun', 'planet', 'cloud', 'snowflake'],
    '花草植物': ['flower', 'daisy', 'sakura', 'rose', 'tulip', 'leaf', 'clover'],
    '蝴蝶與翅膀': ['butterfly', 'wings'],
    '蝴蝶結與緞帶': ['bow', 'ribbonbow', 'ribbon'],
    '水果與小可愛': ['cherry', 'strawberry', 'mushroom', 'lips', 'evileye', 'bunny', 'cat'],
    '水感與海洋': ['drop', 'dewdrops', 'bubble', 'bubbles', 'ripple', 'shell', 'starfish'],
    '珍珠': ['pearl', 'pearlrow', 'pearlstrand', 'pearlcluster'],
    '水鑽寶石': ['gem', 'marquise', 'pear', 'heartgem', 'squaregem', 'baguette', 'gemrow', 'gemstar', 'gemflower'],
    '金屬五金': ['bead', 'stud', 'spike', 'chain', 'safetypin', 'hoop', 'drip', 'swirl', 'key', 'lock'],
    '十字與酷感': ['cross', 'gothcross', 'fleurcross', 'bolt', 'flame', 'crown'],
    '音樂符號': ['note', 'trebleclef'],
}
EL2CAT = {e: c for c, es in EL_CAT.items() for e in es}
FIN_CAT = {'亮面與霧面': ['gloss', 'cream', 'matte', 'velvet', 'satin', 'sugar'], '金屬與珠光': ['chrome', 'glazed', 'pearly'],
           '閃粉': ['glitter', 'crushed', 'shimmer'], '光帶（貓眼、磁石）': ['cateye', 'cateye2', 'magnet'], '透明感': ['jelly', 'milky', 'glass', 'frost']}
PAT_CAT = {'經典法式': ['french', 'deepfrench', 'microfrench', 'vfrench', 'sidefrench', 'doublefrench', 'outlinefrench'],
           '創意法式': ['chromefrench', 'heartfrench', 'starfrench', 'tipdots', 'flametip'],
           '輪廓與分色': ['outline', 'cuticlemoon', 'halfmoon', 'halfhalf', 'diagonal'],
           '漸層暈染': ['ombre', 'ombrebase', 'blush', 'aura', 'smoky'],
           '點點': ['dots', 'jpdots', 'dots3', 'dewdrop'],
           '可愛小圖': ['hearts', 'stars', 'sparkles', 'daisy', 'ditsy', 'clouds'],
           '條紋': ['vlines', 'pinstripe', 'stripes', 'chevron', 'wave', 'retrowave'],
           '流動線條': ['swirl', 'linesw', 'abstract'],
           '格紋': ['checker', 'gingham', 'plaid', 'wavychecker', 'argyle'],
           '動物紋與天然石': ['leopard', 'zebra', 'cow', 'tortoise', 'marble']}
inv = lambda d: {k: c for c, ks in d.items() for k in ks}
FIN2CAT, PAT2CAT = inv(FIN_CAT), inv(PAT_CAT)
SHAPE_ZH = {'round': '圓', 'oval': '橢圓', 'almond': '杏仁', 'squoval': '方圓', 'square': '方', 'coffin': '棺材／芭蕾', 'stiletto': '尖錐'}

# ---------- 關鍵字對照（後台文字 → 素材）----------
# 依序比對；比對到的字會從文字裡拿掉，避免「法式」又被「細線法式」重複算
KW = [
    ('細線法式', {'pat': ['microfrench']}), ('描邊法式|只描甲尖', {'pat': ['outlinefrench']}), ('V 字', {'pat': ['vfrench']}),
    ('深色法式|黑色甲尖|深紫或黑色法式', {'pat': ['deepfrench']}), ('雙色甲尖|雙色對比', {'pat': ['doublefrench']}), ('亮片甲尖', {'pat': ['french'], 'fin': ['glitter']}),
    ('條紋法式', {'pat': ['stripes', 'french']}), ('鉻法式', {'pat': ['chromefrench']}), ('水鑽線|鑲一排水鑽', {'pat': ['french'], 'el': ['gemrow']}),
    ('法式', {'pat': ['french']}), ('甲根月牙|月牙', {'pat': ['cuticlemoon']}), ('半月', {'pat': ['halfmoon']}),
    ('甲緣外框|外框|描邊', {'pat': ['outline']}), ('三個小圓點', {'pat': ['dots3']}), ('上下兩顆小黑點|小黑點', {'pat': ['dots3']}),
    ('波點|圓點|點點', {'pat': ['dots', 'jpdots']}), ('黑白格|棋盤', {'pat': ['checker']}), ('格紋|格線|格子', {'pat': ['plaid', 'gingham']}),
    ('條紋', {'pat': ['stripes', 'pinstripe']}), ('細直線|直向細紋|細線', {'pat': ['vlines']}), ('豹紋', {'pat': ['leopard']}), ('斑馬', {'pat': ['zebra']}),
    ('乳牛', {'pat': ['cow']}), ('玳瑁', {'pat': ['tortoise']}), ('大理石', {'pat': ['marble']}), ('腮紅', {'pat': ['blush']}),
    ('漸層', {'pat': ['ombre', 'ombrebase']}), ('煙燻|墨暈|水彩', {'pat': ['smoky']}), ('暈染|暈開|光暈', {'pat': ['aura', 'blush']}),
    ('刷紋|波浪', {'pat': ['wave', 'retrowave']}), ('色塊|一半透明一半', {'pat': ['halfhalf', 'diagonal']}), ('蕾絲|巴洛克|捲紋', {'pat': ['linesw']}),
    ('貓眼', {'fin': ['cateye', 'cateye2']}), ('磁石', {'fin': ['magnet']}), ('甜甜圈|水光', {'fin': ['glazed']}), ('珍珠光|珍珠白鉻粉', {'fin': ['pearly']}),
    ('鉻|鏡面|液態銀|熔融|金屬', {'fin': ['chrome']}), ('絲絨|絨面', {'fin': ['velvet']}), ('霧面', {'fin': ['matte']}), ('緞面', {'fin': ['satin']}),
    ('奶油|奶白|雲霧感', {'fin': ['milky', 'cream']}), ('果凍|糖漿|軟糖|透光', {'fin': ['jelly']}), ('碎鑽|碎銀', {'fin': ['crushed']}),
    ('亮片|亮粉|箔', {'fin': ['glitter', 'shimmer']}), ('透明|玻璃', {'fin': ['glass', 'jelly']}), ('亮面|高光澤|超亮', {'fin': ['gloss']}),
    ('珍珠', {'el': ['pearl', 'pearlstrand', 'pearlrow', 'pearlcluster', 'pearlheart'], 'fin': ['pearly']}),
    ('大寶石', {'el': ['gem', 'heartgem']}), ('水鑽|寶石|鑽', {'el': ['gem', 'gemrow', 'marquise', 'pear', 'squaregem', 'baguette']}),
    ('蝴蝶結|緞帶', {'el': ['bow', 'ribbonbow', 'ribbon']}), ('蝴蝶', {'el': ['butterfly']}), ('翅膀|天使', {'el': ['wings', 'wingheart']}),
    ('愛心', {'el': ['heart', 'heartframe'], 'pat': ['hearts']}), ('四芒星|八芒星|閃光|放射', {'el': ['sparkle', 'twinkles'], 'pat': ['sparkles']}),
    ('小星月|星月', {'el': ['moonstar']}), ('月亮', {'el': ['moon']}), ('星', {'el': ['star', 'starframe'], 'pat': ['stars']}),
    ('花十字', {'el': ['fleurcross']}), ('哥德十字|十字', {'el': ['gothcross', 'cross']}), ('玫瑰', {'el': ['rose']}),
    ('雛菊', {'el': ['daisy']}), ('小花|花朵|立體花|碎花|花', {'el': ['flower', 'sakura', 'daisy'], 'pat': ['ditsy']}),
    ('櫻桃', {'el': ['cherry']}), ('草莓', {'el': ['strawberry']}), ('雲', {'el': ['cloud']}), ('雪', {'el': ['snowflake']}),
    ('水滴|水珠', {'el': ['drop', 'dewdrops'], 'pat': ['dewdrop']}), ('泡泡|圓頂', {'el': ['bubble', 'bubbles']}), ('水波|水紋', {'el': ['ripple']}),
    ('滴落|潑濺', {'el': ['drip']}), ('漩渦|捲圈|蛇形|S 線|彎線', {'el': ['swirl'], 'pat': ['linesw']}), ('火焰', {'el': ['flame'], 'pat': ['flametip']}),
    ('閃電', {'el': ['bolt']}), ('鍊', {'el': ['chain']}), ('鉚釘|鉚珠|圓釘|金字塔', {'el': ['stud']}), ('尖刺', {'el': ['spike']}),
    ('安全別針', {'el': ['safetypin']}), ('鋼珠|銀珠|魚子珠', {'el': ['bead']}), ('圓環|穿環', {'el': ['hoop']}), ('貝殼', {'el': ['shell']}),
    ('皇冠', {'el': ['crown']}), ('音符|譜', {'el': ['note', 'trebleclef']}), ('葉|苔蘚', {'el': ['leaf', 'clover']}), ('吊飾', {'el': ['hoop', 'heartframe']}),
]
COLORS = [('櫻桃紅', '#B3122E'), ('酒紅', '#6E1A2C'), ('深紅', '#8E1B2B'), ('熱粉|螢光粉', '#FF4FA3'), ('奢華粉', '#F48FB1'),
          ('淡粉|裸粉|牛奶粉|奶粉', '#F6CFD6'), ('奶白|奶油白', '#F7F0E6'), ('奶油', '#F3E3C3'), ('奶米|米', '#EADBC8'), ('奶茶', '#C9A98A'),
          ('咖啡', '#7A5843'), ('玳瑁棕|棕', '#8A5A3C'), ('香檳', '#E8D3B0'), ('裸|膚', '#E6C3B3'), ('珍珠白', '#F8F4EE'), ('炭灰', '#3C3D42'),
          ('灰藍', '#8FA1B5'), ('霧藍', '#A8B8CC'), ('鼠尾草|灰綠', '#A7B59A'), ('灰褐', '#9C8D82'), ('灰', '#A3A5AA'), ('深紫|梅紫', '#4A2B4F'),
          ('薰衣草', '#C9B8E0'), ('墨藍', '#23304A'), ('寶藍', '#1F4E9C'), ('冰藍|天藍|水藍', '#A9D3F0'), ('薄荷', '#B8E6D3'),
          ('祖母綠', '#1F6B4E'), ('霓虹', '#C6FF3A'), ('黑', '#1E1E22'), ('白', '#FAFAF7'), ('紅', '#D0283C'), ('銀|錫', '#C9CCD3'),
          ('玫瑰金', '#E3B5A4'), ('金', '#D4B06A'), ('粉', '#F4B6C6'), ('橘', '#F29E6B'), ('藍', '#7FA7D9'), ('綠', '#8DB878')]
SHAPE_KW = [('杏仁', 'almond'), ('短方圓|方圓', 'squoval'), ('棺材|芭蕾', 'coffin'), ('尖錐', 'stiletto'), ('橢圓', 'oval'), ('方', 'square'), ('圓', 'round')]
FINISH_OF = {'裸色': 'gloss', '透明感': 'jelly', '奶油肌': 'milky', '玻璃感': 'glass', '水光': 'glazed', '珍珠': 'pearly', '金屬鏡面': 'chrome'}

def scan(text, table):
    """依序比對，比對到的字拿掉；回傳 [(關鍵字, 值), …]，照關鍵字在原文出現的位置排序"""
    t = str(text or ''); out = []
    for pat, val in table:
        m = re.search(pat, t)
        if m:
            out.append((m.start(), m.group(0), val)); t = re.sub(pat, lambda x: '·' * len(x.group(0)), t)
    return [(k, v) for _, k, v in sorted(out, key=lambda x: x[0])]

def infer(text):
    """一段後台文字 → {'el': [...], 'fin': [...], 'pat': [...], 'why': {id: 關鍵字}}（先出現的排前面）"""
    r = {'el': [], 'fin': [], 'pat': [], 'why': {}}
    for kw, v in scan(text, KW):
        for k, ids in v.items():
            for i in ids:
                if i not in r[k]: r[k].append(i); r['why'][f'{k}:{i}'] = kw
    return r

def colors(text): return [{'word': w, 'hex': h} for w, h in scan(text, COLORS)]
def shapes(text): return [s for _, s in scan(text, SHAPE_KW)]

# ---------- 素材清單 ----------
MAT_SHORT = {'gel': '凝膠', 'matte': '霧面', 'satin': '緞面', 'clear': '透明果凍', 'candy': '糖果凝膠', 'frost': '霧玻璃', 'sticker': '印刷貼紙',
             'glitter': '亮粉貼紙', 'silver': '亮銀', 'brushed': '髮絲銀', 'gold': '金', 'mirror': '鏡面貼紙', 'pearl': '珍珠', 'gem': '水鑽'}
items = []
for s in MAN:
    name = os.path.basename(s['file'])[:-4]
    items.append({'id': 'st:' + name, 'kind': 'sticker', 'key': s['element'], 'name': f"{s['element_zh']}・{MAT_SHORT.get(s['material'], s['material_zh'])}", 'mat_short': MAT_SHORT.get(s['material'], s['material_zh']),
                  'cat': EL2CAT.get(s['element'], '其他'), 'element': s['element'], 'element_zh': s['element_zh'],
                  'material': s['material'], 'material_zh': s['material_zh'], 'flat': s['flat'], 'tint': s['tint'], 'color': s.get('color'),
                  'batch': s.get('batch', 1), 'file': '../' + s['file'],
                  'thumb': save_thumb(Image.open(os.path.join(ROOT, s['file'])), f'stickers/{name}.webp', 200)})
DEF_FIN = {'chrome': '#C9CDD6', 'glazed': '#F3E6E4', 'pearly': '#F4E9EA', 'velvet': '#5B2A3A', 'cateye': '#3B2A4D', 'cateye2': '#2E3550',
           'magnet': '#4A3040', 'jelly': '#E58FA6', 'glass': '#D9E8F5', 'milky': '#F4D7DC', 'frost': '#DCE6F0', 'glitter': '#E8C9CF',
           'crushed': '#D8DDE6', 'shimmer': '#F0D9D2'}
for k, f in NM['finishes'].items():
    col = DEF_FIN.get(k, '#E8A3B4')
    items.append({'id': 'fin:' + k, 'kind': 'finish', 'key': k, 'name': f['zh'], 'cat': FIN2CAT.get(k, '其他'), 'sample': col,
                  'files': {x: '../nails/' + f[x] for x in ('shade', 'light', 'alpha') if x in f},
                  'thumb': save_thumb(C.nail('almond', k, col), f'finishes/{k}.webp', 160)})
PAT_DEMO = {'leopard': ['#3A2418', '#B07A4C'], 'tortoise': ['#B86A2A', '#3A1A0C'], 'marble': ['#C9CBD3', '#8A8C96'], 'ditsy': ['#FFFFFF', '#F2C14E'],
            'plaid': ['#B8434A', '#2E3A5C'], 'abstract': ['#E9B8A8', '#2E2E33', '#D4A84B'], 'starfrench': ['#FFFFFF', '#E4C068'],
            'doublefrench': ['#FFFFFF', '#E4C068'], 'chromefrench': ['#B9BEC8'], 'retrowave': ['#E58A5C', '#F2C14E', '#8BA888'],
            'swirl': ['#E2557F', '#F4C9A8'], 'daisy': ['#FFFFFF', '#F2C14E'], 'clouds': ['#FFFFFF'], 'argyle': ['#C2456A', '#FFFFFF'], 'dewdrop': ['#FFFFFF', '#FFFFFF'], 'tipdots': ['#FFFFFF'], 'heartfrench': ['#FFFFFF', '#E2557F']}
WHITE_PAT = {'french', 'deepfrench', 'vfrench', 'sidefrench', 'microfrench', 'dewdrop', 'heartfrench', 'clouds', 'tipdots'}
BLACK_PAT = {'zebra', 'cow', 'checker'}
for k, p in NM['patterns'].items():
    cols = PAT_DEMO.get(k) or (['#FFFFFF'] if k in WHITE_PAT else ['#222222'] if k in BLACK_PAT else ['#C2456A', '#E4C068', '#333333'][:len(p['slots'])])
    items.append({'id': 'pat:' + k, 'kind': 'pattern', 'key': k, 'name': p['zh'], 'cat': PAT2CAT.get(k, '其他'), 'slots': p['slots'],
                  'perShape': p['perShape'], 'demo': cols, 'thumb': save_thumb(C.nail('almond', 'gloss', '#F1D4CC', [(k, cols)]), f'patterns/{k}.webp', 160)})
for s, f in NM['shapes'].items():
    items.append({'id': 'shape:' + s, 'kind': 'shape', 'key': s, 'name': SHAPE_ZH[s], 'cat': '甲型', 'files': {'mask': '../nails/' + f['mask'], 'edge': '../nails/' + f['edge']},
                  'thumb': save_thumb(C.nail(s, 'gloss', '#E8A3B4'), f'shapes/{s}.webp', 160)})
BYID = {i['id']: i for i in items}

# ---------- 貼圖挑選：元素＋偏好材質 → 一張實際的貼圖 ----------
def pick_sticker(el, prefs):
    cands = [i for i in items if i['kind'] == 'sticker' and i['element'] == el]
    if not cands: return None
    for m in prefs + ['gel', 'silver', 'pearl', 'gem', 'clear', 'sticker']:
        for c in cands:
            if c['material'] == m and not c['color']: return c
    return cands[0]

MAT_PREF = [('只用銀|金屬只用銀', 'silver'), ('金色|金箔|金屬色|金、銀', 'gold'), ('透明凝膠|透明', 'clear'), ('珍珠', 'pearl'),
            ('緞', 'satin'), ('霧面', 'matte'), ('鉻|金屬|銀', 'silver'), ('有色凝膠|凝膠', 'gel')]
def prefs_of(text): return [m for _, m in scan(text, MAT_PREF)]

# ---------- 風格 ----------
def ref_of(rid): return next((r for r in KB['refs'] if r.get('id') == rid), None)
styles = []
os.makedirs(os.path.join(TH, 'looks'), exist_ok=True)
for st in KB['styles']:
    name = st['name']; full = ' '.join(str(st.get(k, '')) for k in ('palette', 'material', 'elements', 'shape'))
    refs = [r for r in KB['refs'] if r.get('style') and (name in r['style'] or r['style'].startswith(name))]
    reftext = ' '.join(f"{r.get('elements', '')} {r.get('notes', '')}" for r in refs)
    inf_main = infer(f"{st.get('elements', '')} {st.get('palette', '')} {st.get('material', '')}")
    inf_ref = infer(reftext)
    sf = KB['styleFinish'].get(name)
    inf_mat = infer(st.get('material', ''))
    fin = (inf_mat['fin'] or inf_main['fin'] or ([FINISH_OF.get(sf[0])] if sf else []) or ['gloss'])[0]
    if name in FINISH_OF: fin = FINISH_OF[name]
    pal = (colors(st.get('palette', '')) or colors(reftext) or [{'word': '裸', 'hex': '#E6C3B3'}])[:5]
    shp = shapes(st.get('shape', '')) or ['almond']
    prefs = prefs_of(full + ' ' + reftext)
    no_deco = bool(re.search('不放裝飾', st.get('elements', '')))
    els = [] if no_deco else (inf_main['el'] + [e for e in inf_ref['el'] if e not in inf_main['el']])
    pats = inf_main['pat'] + [p for p in inf_ref['pat'] if p not in inf_main['pat']]
    sts = [s for s in (pick_sticker(e, prefs) for e in els) if s][:6]
    arr = [a for a in KB['arrangements'] if name in a.get('styles', '')] or [KB['arrangements'][0]]
    avoid = [a for a in KB['avoid'] if name in a.get('combo', '')]
    if avoid and any(re.search('大寶石|滿鑽', a['combo']) for a in avoid): sts = [s for s in sts if s['element'] not in ('gem', 'heartgem')][:1]
    # 提案：A＝素底（＋第二個圖樣）、B＝主圖樣＋主飾品、C＝飾品、D＝第二圖樣＋飾品、E＝主圖樣
    base = pal[0]['hex']; acc = [c['hex'] for c in pal[1:]] or ['#FFFFFF']
    def pcols(k): n = len(NM['patterns'][k]['slots']); return (acc * 3)[:n] if k not in WHITE_PAT or len(pal) > 1 else ['#FFFFFF']
    def st_on(s, y=.5, d=.42): return [(os.path.basename(s['file']), .5, y, d, acc[0] if s['tint'] else None)] if s else []
    P = pats[:2]; S = sts[:3]
    design = {'A': ([(P[1], pcols(P[1]))] if len(P) > 1 else [], []),
              'B': ([(P[0], pcols(P[0]))] if P else [], st_on(S[0] if S else None)),
              'C': ([], st_on(S[1] if len(S) > 1 else (S[0] if S else None), .45, .46)),
              'D': ([(P[1], pcols(P[1]))] if len(P) > 1 else [], st_on(S[2] if len(S) > 2 else None, .55, .36)),
              'E': ([(P[0], pcols(P[0]))] if P else [], [])}
    fingers = arr[0]['fingers'].split()
    if len(fingers) != 5 or not all(f in design for f in fingers): fingers = ['A', 'B', 'C', 'D', 'E']
    look = C.hand([C.nail(shp[0], fin, base, *design[f]) for f in fingers])
    slug = re.sub(r'[^0-9A-Za-z]+', '', name.encode('unicode_escape').decode())[:40] or 'style'
    look_path = f'looks/{slug}.webp'; p = os.path.join(TH, look_path); look.save(p, 'WEBP', quality=88)
    why = []
    why.append(f"底色材質「{BYID['fin:' + fin]['name']}」：" + (f"風格材質寫「{st.get('material', '')}」" if (inf_mat['fin'] or inf_main['fin']) else f"後台質感對照首選「{sf[0] if sf else '裸色'}」"))
    why.append(f"配色：從「{st.get('palette', '')}」抓到 " + '、'.join(c['word'] for c in pal))
    why.append(f"甲型「{SHAPE_ZH[shp[0]]}」：風格甲型寫「{st.get('shape', '')}」")
    why.append(f"排法「{arr[0]['name']}」（{arr[0]['fingers']}）：後台排法表的適用風格有「{name}」" if name in arr[0].get('styles', '') else f"排法用預設「{arr[0]['name']}」")
    if no_deco: why.append('不放飾品：風格元素寫「不放裝飾」')
    for a in avoid: why.append(f"避免：{a['combo']} → {a['fix']}")
    styles.append({'name': name, 'type': st.get('type', ''), 'raw': st, 'styleFinish': sf, 'refs': [r['id'] for r in refs],
                   'finish': 'fin:' + fin, 'finishes': ['fin:' + f for f in dict.fromkeys([fin] + inf_main['fin'] + inf_ref['fin'])],
                   'palette': pal, 'shapes': ['shape:' + s for s in dict.fromkeys(shp)],
                   'patterns': ['pat:' + p for p in pats], 'stickers': [s['id'] for s in sts],
                   'elements': els, 'arrangements': arr, 'avoid': avoid, 'look': 'thumbs/' + look_path, 'fingers': fingers,
                   'why': why, 'match': {**inf_main['why'], **{k: v for k, v in inf_ref['why'].items() if k not in inf_main['why']}}})
    print('style', name, fin, [c['word'] for c in pal], pats[:2], [s['id'] for s in sts[:3]])

# ---------- 參考圖、感覺、搭配 ----------
refs = []
for r in KB['refs']:
    t = f"{r.get('elements', '')} {r.get('notes', '')}"; inf = infer(t); pr = prefs_of(t)
    refs.append({**r, 'finishes': ['fin:' + f for f in inf['fin']], 'patterns': ['pat:' + p for p in inf['pat']],
                 'stickers': [s['id'] for s in (pick_sticker(e, pr) for e in inf['el']) if s], 'palette': colors(t), 'shapes': ['shape:' + s for s in dict.fromkeys(shapes(t))],
                 'match': inf['why']})
feelings = []
for k, v in KB['feelings'].items():
    inf = infer(v); feelings.append({'name': k, 'text': v, 'finishes': ['fin:' + f for f in inf['fin']], 'patterns': ['pat:' + p for p in inf['pat']],
                                     'stickers': [s['id'] for s in (pick_sticker(e, prefs_of(v)) for e in inf['el']) if s], 'palette': colors(v)})
OLD = {'stone': 'gem', 'chromesym': 'sparkle', 'chromeframe': 'heartframe', 'gelripple': 'ripple', 'chromebubble': 'bubbles', 'carve': 'rose',
       'bubbletxt': None, 'leopard2': 'leopard', 'frenchgem': 'french', 'frenchchain': 'french', 'stripefrench': 'stripes'}
def pair_side(x, kind):
    x = OLD.get(x, x)
    if not x: return None
    if kind == 'base' or x in NM['patterns']:
        if x in NM['patterns']: return 'pat:' + x
        r = infer(x); return ('pat:' + r['pat'][0]) if r['pat'] else ('fin:' + r['fin'][0]) if r['fin'] else None
    s = pick_sticker(x, ['silver']); return s['id'] if s else None
pairs = [{**p, 'ia': pair_side(p['a'], p.get('kind')), 'ib': pair_side(p['b'], p.get('kind'))} for p in KB['pairs']]

cat = {'built': 'admin/build.py', 'source': KB.get('source'), 'counts': {k: sum(1 for i in items if i['kind'] == k) for k in ('sticker', 'finish', 'pattern', 'shape')},
       'cats': {'sticker': list(EL_CAT), 'finish': list(FIN_CAT), 'pattern': list(PAT_CAT), 'shape': ['甲型']},
       'items': items, 'styles': styles, 'refs': refs, 'feelings': feelings, 'pairs': pairs,
       'rules': {k: KB[k] for k in ('placement', 'proportion', 'arrangements', 'avoid', 'shapes', 'special', 'liquidMetal', 'styleFinish')},
       'keywords': [{'kw': k, **v} for k, v in KW], 'colors': [{'kw': k, 'hex': h} for k, h in COLORS],
       'formula': '甲床色 ×(1−α) ＋ 顏色 × shade × α ＋ light；圖樣遮罩處換成圖樣色、α＝1；最後乘甲型邊緣陰影、用甲型遮罩裁切'}
json.dump(cat, open(os.path.join(ADM, 'catalog.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('items', cat['counts'], 'styles', len(styles), 'refs', len(refs))
