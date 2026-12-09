# Undertone 貼圖素材庫（給新生成器用）

這包是要交給另一個聊天室，用來做**新的美甲生成器**：
- 不用 AI 算圖，只用這個素材庫。
- 使用者自己挑顏色。

裡面有：
- 104 張 3D 算好的透明貼圖
- 3D 原始檔（可以用任何顏色重算）
- 舊生成器的程式（當參考）

```
Undertone-stickers/
├─ README.md            這份說明
├─ preview.jpg          全部貼圖一覽（每格左半淺底、右半深底，看得出透明度）
├─ manifest.json        每張貼圖的元素、材質、能不能上色、本身的顏色
├─ stickers/*.png       104 張貼圖，768×768 透明 PNG
├─ studio/              3D 原始檔：studio.html（Three.js）、bake.cjs、jobs.json
└─ reference/           舊生成器 Undertone v69 的程式和後台素材庫（只當參考）
```

---

## 1. 之前做的生成器：Undertone（簡單帶過）

**是什麼：** 展覽用的美甲提案生成器。客人回答幾個問題或上傳照片，系統提出五根指甲的設計，還可以用鏡頭「戴上看看」。

**流程：**
1. 從哪裡開始：選「交給感覺」或「我有想要的」。
   - 交給感覺：上傳今天的穿搭照，從裡面挑出今天的顏色。
   - 我有想要的：上傳 1～3 張參考圖，或直接寫想要的元素。
2. 問題：今天的心情、想要什麼氣質、想要什麼觸感、今天想穿什麼顏色、要多熱鬧、比較喜歡哪一種、還有什麼想讓 UNDERTONE 知道。
3. Claude（Anthropic API）讀答案和照片，回傳設計 JSON，每個主題包含：
   - 主題名稱
   - 底色材質（base）
   - 三個顏色
   - 甲面圖樣
   - 立體雕塑
   - 亮面或霧面
   - 金屬色
   - 0～3 個小元素
4. 瀏覽器照 JSON 用程式把五根指甲畫出來：
   - 底色材質：57 種，例如貓眼、鏡面、暈染、大理石、法式、豹紋。
   - 元素：38 種。
   - 清單裡沒有的元素，會再請 Claude 現場寫繪圖程式（有時間上限）。
5. 戴上看看：用 MediaPipe Hands 抓手，把指甲貼到鏡頭畫面上試戴、拍照。
6. 存檔、分享：
   - 測試紀錄存在本機。
   - 展場版用 QR code 讓客人用手機下載照片。
   - 公開網頁版（play.html）改成長按存圖，最後一頁可以留言。

**技術：**
- 單一 HTML 檔（p5.js + Canvas 2D）。
- 本機 Node 伺服器（server.mjs）負責呼叫 Claude、存紀錄、開公開網址。
- API 金鑰放在使用者電腦的 settings.txt，不在網頁裡。

**後台素材庫** `reference/backend.json`：使用者整理的美甲知識，生成器出題和挑設計時會讀。內容包括：
- 風格（styles）、參考作品（refs）、搭配（pairs）、要避免的（avoid）
- 指甲形狀（shapes）、比例（proportion）、擺放方式（placement / arrangements）
- 亮霧面（styleFinish）、液態金屬（liquidMetal）、Y2K、感覺（feelings）
- 特殊規則（special）

**新生成器可以沿用的：**
- 指甲形狀：舊程式裡 `nailPath()` 有 round、almond、stiletto、coffin、square、squoval、oval。
- 底色材質的畫法：舊程式的 `DRAW` 和 `TX`，是程式畫的，很快、可以照顏色變。
- 試戴：`TRY`，MediaPipe。
- 後台素材庫裡的配色與擺放規則。

**使用者的偏好（新生成器也要照做）：**
- 照使用者說的做，不要自己亂加顏色或元素。
- 畫面上不要寫「不用網路」「Wi-Fi」這類技術字。
- 等待時間要誠實。
- 喜歡的風格：柔和、低對比、緞面光，像 WalkColor 那種精緻的立體小飾品。不要塑膠感的硬白條和深色描邊。
- 不喜歡雷射彩虹、極光那種會變色的彩色反光。有顏色的元素可以，例如紅櫻桃、粉蝴蝶結。

---

## 2. 新生成器的方向

- **不算圖：** 不呼叫 AI 生成圖片，也不需要 Claude 現場畫。全部用這個素材庫。
- **使用者挑顏色：** 底色、元素顏色都由使用者選。
- 指甲和底色材質可以用程式畫（舊的 `DRAW` 可以參考），甲面上的飾品用 `stickers/` 的貼圖。

---

## 3. 貼圖怎麼用

### 命名
`材質-元素.png`，例如 `gel-heart.png`、`silver-trebleclef.png`、`sticker-star.png`。
有顏色的版本在後面加顏色，例如 `satin-bow-pink.png`、`candy-cherry.png`、`sticker-star-yellow.png`。
完整對照在 `manifest.json`：
- `element_zh`：元素中文名
- `material_zh`：材質中文名
- `flat`：是不是平面貼紙
- `tint`：適不適合上色（白色版才標 true）
- `color`：有顏色的版本本身是什麼顏色

### 尺寸和比例
- 每張都是 768×768 透明 PNG，元素放在正中間。
- **元素本體大約佔畫面寬或高的 67%**，四周留白給落影。要讓元素在指甲上直徑剛好是 D，就把整張圖畫成 `D / 0.67` 大。
- 落影已經算在圖裡：柔和、偏冷灰、光從左上來，所以每張貼圖的光影方向一致。
- 透明度是用白底和黑底各算一次再相減算出來的，所以透明果凍、霧面玻璃的透明和陰影都是正確的，放在任何底色上都對。

### 材質（14 種）

| 材質代號 | 中文 | 適合上色 |
|---|---|---|
| gel | 白色亮面凝膠（立體、鼓鼓的） | ✔ |
| matte | 霧面（立體） | ✔ |
| satin | 緞面布料（蝴蝶結） | ✔ |
| clear | 透明果凍 | ✔（淡淡的染色） |
| candy | 糖果色透明凝膠（帶顏色、半透明） | 已經有顏色 |
| frost | 霧面玻璃 | ✔ |
| sticker | 亮面印刷貼紙（平面） | ✔ |
| glitter | 亮粉貼紙（平面） | ✔ |
| silver | 亮銀金屬 | 金屬，通常不上色 |
| brushed | 髮絲銀 | 金屬 |
| gold | 金色金屬 | 金屬 |
| mirror | 鏡面貼紙（平面） | 金屬 |
| pearl | 珍珠 | 不上色 |
| gem | 刻面水鑽 | 可以（變成彩色水鑽） |

大部分是中性色（白、透明、銀、金、珍珠），方便上色。另外保留一批本身就有顏色的版本：
- 糖果色：粉愛心、藍星星、紅櫻桃、藍水滴
- 彩色圓鑽：藍、粉
- 緞面蝴蝶結：藍、粉、黑
- 印刷貼紙：黃星星、粉愛心、藍蝴蝶、黃心白花
- 亮粉：粉愛心、金月亮
- 霧面：藍星星、粉愛心
- 綠葉子、黃心小雛菊

**不要的：** 雷射彩虹、極光那種會變色的彩色反光，使用者不喜歡，已經全部拿掉。新做的時候也不要加。

### 元素
星星、尖角星、四芒星、愛心、月亮、水滴、十字、哥德十字、雲、葉子、四葉草、皇冠、珍珠、鋼珠、泡泡、一排珍珠、珍珠愛心、緞帶蝴蝶結、長尾緞帶蝴蝶結、天使翅膀、蝴蝶、五瓣花、小雛菊、櫻桃、音符、高音譜記號、圓鑽、馬眼鑽、水滴鑽、愛心鑽、方鑽、長條鑽、鉚釘、錐形尖刺、鍊條、安全別針。

### 上色（兩種做法）

**A. 在網頁上即時上色（最簡單）**：白色的貼圖可以直接染色。

```js
// img：白色貼圖；color：使用者挑的顏色；回傳上好色的 canvas
function tint(img, color) {
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
  const x = c.getContext('2d');
  x.drawImage(img, 0, 0);                       // 原本的明暗和高光
  x.globalCompositeOperation = 'multiply';
  x.fillStyle = color; x.fillRect(0, 0, c.width, c.height);   // 乘上顏色
  x.globalCompositeOperation = 'destination-in';
  x.drawImage(img, 0, 0);                       // 還原透明度
  return c;
}
```

- 高光會跟著變色，深色時會比真的略暗。要更亮可以在 multiply 後面用 `screen` 疊一層很淡的原圖。
- 建議每種「貼圖＋顏色」只算一次，存起來重用。

**B. 用 3D 原始檔重算（品質最好）**：
1. 在 `studio/jobs.json` 加一行，第 4 欄寫 `{"col":"#F2B9C9"}`，名稱改成新的（例如 `gel-heart-pink`）。
2. 照下面的方式重算，得到真正有那個顏色的貼圖（高光、反光都正確）。
3. 使用者會挑的顏色如果是固定色票，可以事先全部算好。

---

## 4. 3D 原始檔（studio/）

- `studio.html`：用 Three.js 0.170 建模和算圖。
  - 每個元素是一段程式模型（擠出、倒角、管狀、參數曲面）。
  - 每種材質是一個 `MeshPhysicalMaterial`（亮漆、緞面異向反光、金屬、透明、珍珠彩光、亮粉法線…）。
  - 光源：房間環境光加左上方的柔光燈，地面只收陰影。
- `jobs.json`：每一行是 `[元素, 材質, 檔名, 選項]`。選項有：
  - `flat`：做成平面貼紙
  - `col`：顏色
  - `m2`：第二材質，例如花心用珍珠
- `bake.cjs`：用 Playwright 開 studio.html，把 jobs.json 逐一算成 PNG。

```
cd studio
npm i
npx playwright install chromium
python3 -m http.server 8790        # 另開一個視窗，讓瀏覽器讀得到 three
node bake.cjs ../stickers          # 全部重算
ONLY=gel-heart node bake.cjs ../stickers   # 只算一張
```

想加新元素：在 `studio.html` 的 `EL` 加一個函式，回傳一組 mesh，再到 `jobs.json` 加一行。

---

## 5. 給新聊天室的一句話

> 這是 Undertone 的貼圖素材庫和舊生成器的參考。我要做一個新的美甲生成器：不用 AI 算圖，只用 stickers/ 裡的貼圖，讓使用者挑指甲形狀、底色、顏色，再把貼圖擺到指甲上。請先讀 README.md 和 manifest.json。
