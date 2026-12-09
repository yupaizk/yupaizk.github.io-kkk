// 用 studio.html 把 jobs.json 裡的每一張貼圖算成透明 PNG
// 用法：在 studio 資料夾裡
//   npm i three@0.170.0 playwright
//   npx playwright install chromium
//   python3 -m http.server 8790          （另開一個視窗）
//   node bake.cjs ../stickers            （全部重算）
//   ONLY=gel-heart,silver-star node bake.cjs ../stickers   （只算幾張）
// 想換顏色：在 jobs.json 那一行的第 4 欄加 {"col":"#F2B9C9"}，名稱改掉，再算一次
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(process.env.URL || 'http://localhost:8790/studio.html');
  await p.waitForFunction(() => window.ready, null, { timeout: 60000 });
  let jobs = JSON.parse(fs.readFileSync(process.env.JOBS || (__dirname + '/jobs.json'), 'utf8'));
  if (process.env.ONLY) { const k = process.env.ONLY.split(','); jobs = jobs.filter(j => k.includes(j[2])); }
  for (const [el, mat, name, opt] of jobs) {
    const d = await p.evaluate(([e, m, o]) => render(e, m, o), [el, mat, opt || {}]);
    fs.writeFileSync(`${process.argv[2] || '.'}/${name}.png`, Buffer.from(d.split(',')[1], 'base64'));
    console.log('ok', name);
  }
  console.log('done', jobs.length, errs.slice(0, 5)); await b.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
