// 用 nails.html 算出甲型遮罩、底色材質、圖樣，寫到 ../nails/
//   python3 -m http.server 8790（在 studio 資料夾）
//   node bake-nails.cjs ../nails
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const out = process.argv[2] || '../nails';
const save = (f, d) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); };
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(process.env.URL || 'http://localhost:8790/nails.html'); await p.waitForFunction(() => window.ready, null, { timeout: 60000 });
  const L = await p.evaluate(() => window.LIST); const only = process.env.ONLY ? process.env.ONLY.split(',') : null; const ok = k => !only || only.includes(k);
  const man = { size: [400, 800], note: 'y=0 是甲尖、y=800 是甘皮', shapes: {}, finishes: {}, patterns: {} };
  for (const s of L.shapes) { const r = await p.evaluate(s => bakeShape(s), s); save(`${out}/shapes/${s}.png`, r.mask); save(`${out}/shapes/${s}-edge.png`, r.edge); man.shapes[s] = { mask: `shapes/${s}.png`, edge: `shapes/${s}-edge.png` }; }
  for (const [k, zh] of Object.entries(L.finishes)) { const f = { zh, shade: `finishes/${k}/shade.jpg`, light: `finishes/${k}/light.jpg` };
    if (ok(k)) { const r = await p.evaluate(k => bakeFinish(k), k); save(`${out}/${f.shade}`, r.shade); save(`${out}/${f.light}`, r.light); if (r.alpha) save(`${out}/finishes/${k}/alpha.png`, r.alpha); console.log('finish', k); }
    if (fs.existsSync(`${out}/finishes/${k}/alpha.png`)) f.alpha = `finishes/${k}/alpha.png`; man.finishes[k] = f; }
  for (const [k, v] of Object.entries(L.patterns)) { const e = { zh: v.zh, slots: v.slots, perShape: v.perShape };
    if (v.perShape) { e.layers = {}; for (const s of L.shapes) { e.layers[s] = v.slots.map((_, i) => `patterns/${k}/${s}-${i + 1}.png`); if (ok(k)) { const r = await p.evaluate(([k, s]) => bakePattern(k, s), [k, s]); r.forEach((d, i) => save(`${out}/${e.layers[s][i]}`, d)); } } }
    else { e.layers = v.slots.map((_, i) => `patterns/${k}/${i + 1}.png`); if (ok(k)) { const r = await p.evaluate(k => bakePattern(k), k); r.forEach((d, i) => save(`${out}/${e.layers[i]}`, d)); } }
    if (ok(k)) console.log('pattern', k); man.patterns[k] = e; }
  fs.writeFileSync(`${out}/nails.json`, JSON.stringify(man, null, 1)); console.log('done', errs.slice(0, 5)); await b.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
