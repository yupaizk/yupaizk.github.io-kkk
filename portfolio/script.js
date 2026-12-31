{
const $ = s => document.querySelector(s);
const root = document.documentElement;
const slides = [...document.querySelectorAll('.slide')];
const works = [...new Set(slides.map(s => s.dataset.work))];
const first = w => slides.findIndex(s => s.dataset.work === w);
let W = 1600, H = 900; // 畫布大小，跟著視窗變
let at = -1; // -1 是總頁

function fit() {
  const w = innerWidth, h = innerHeight, scroll = w < 700 && h > w;
  root.classList.toggle('scroll', scroll);
  const s = scroll ? root.clientWidth / 1600 : Math.min(w / 1600, h / 900);
  W = scroll ? 1600 : w / s; H = scroll ? 900 : h / s;
  for (const [k, v] of [['--s', s], ['--W', W + 'px'], ['--H', H + 'px']]) root.style.setProperty(k, v);
}
/* 網址：#home、#figgy、#figgy-3 */
function read() {
  const m = /^#([a-z]+)(?:-(\d+))?$/.exec(location.hash), i = m ? first(m[1]) : -1;
  if (i < 0) return -1;
  const n = i + (+m[2] || 1) - 1;
  return slides[n] && slides[n].dataset.work === m[1] ? n : i;
}
function go(i, push = true) {
  if (i >= slides.length || i < 0) i = -1;
  stop();
  if (i !== at) document.querySelectorAll('video').forEach(v => v.pause());
  const was = at < 0 ? '' : slides[at].dataset.work;
  at = i;
  const el = slides[i], w = el ? el.dataset.work : '', own = slides.filter(s => s.dataset.work === w), n = own.indexOf(el), scroll = root.classList.contains('scroll');
  root.classList.toggle('in-work', !!el);
  document.body.classList.toggle('on-film', !!el && el.classList.contains('film'));
  document.body.classList.toggle('on-beats', !!el && el.classList.contains('beats'));
  slides.forEach(s => { s.classList.toggle('on', s === el); s.classList.toggle('own', s.dataset.work === w); s.inert = scroll ? s.dataset.work !== w : s !== el; });
  document.body.style.background = el && !scroll ? el.dataset.bg : '';
  document.title = el ? el.dataset.name + '｜余佳蓁作品集' : '余佳蓁作品集';
  if (el) {
    $('#count').textContent = el.dataset.name;
    const nx = works[works.indexOf(w) + 1], bar = $('#bar');
    $('#jump').hidden = !nx;
    bar.classList.toggle('end', !!nx && n === own.length - 1);
    $('#next').setAttribute('aria-label', n < own.length - 1 ? '下一頁' : nx ? '下一件作品' : '回首頁');
    [1, 2, 3].forEach(q => { const w = el.dataset.tone[q - 1] === 'w'; bar.style.setProperty('--t' + q, w ? '#fff' : '#047df2'); bar.classList.toggle('s' + q, w); });
  }
  if (el && el.classList.contains('uintro') && !scroll) $('#ut').play().catch(() => {});
  if (was !== w) { if (el || !was) scrollTo(0, 0); else $('.tiles').scrollIntoView({ behavior: 'instant' }); }
  const hash = '#' + (el ? w + (n ? '-' + (n + 1) : '') : 'home');
  if (push && location.hash !== hash) try { history[was !== w ? 'pushState' : 'replaceState'](null, '', hash); } catch {}
}
function next() { go(root.classList.contains('scroll') && at >= 0 ? first(works[works.indexOf(slides[at].dataset.work) + 1]) : at + 1); }
function prev() { if (at >= 0) go(at - 1); }

$('#see').onclick = () => $('.tiles').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'instant' : 'smooth' });

/* 故事運鏡：依序拉近原圖的七個段落 [中心 x, 中心 y, 寬]（原圖 2240×1260 座標） */
const shots = [[390,345,1120],[1110,355,1120],[1850,330,1120],[1850,955,1000],[1110,955,1000],[500,1050,720],[205,815,680]];
const cam = $('.cam'), story = $('.story'), play = $('#play');
let timer = 0;
function stop() {
  clearTimeout(timer); timer = 0;
  cam.style.transform = ''; story.classList.remove('playing'); play.textContent = '播放故事';
}
function shot(n) {
  if (n >= shots.length) return stop();
  const k = 1060 / 2240, [x, y, w] = shots[n], z = W / (w * k);
  cam.style.transform = `translate(${W / 2 - ((W - 1060) / 2 + x * k) * z}px,${H / 2 - (H / 2 - 250 + y * k) * z}px) scale(${z})`;
  timer = setTimeout(shot, 3200, n + 1);
}
play.onclick = () => {
  if (timer) return stop();
  story.classList.add('playing'); play.textContent = '看全圖'; shot(0);
};

/* 搖晃示意：拖曳時跟著手，放開後彈回 */
const fig = $('#fig');
let grab = null, x = 0, v = 0, tilt = 0, raf = 0;
function tick() {
  if (!grab) { v += -x * .09; v *= .9; x += v; }
  tilt += (Math.max(-38, Math.min(38, v * 1.6 + x * .12)) - tilt) * .35;
  if (grab) v *= .8;
  fig.style.transform = `translateX(${x}px) rotate(${tilt}deg)`;
  raf = grab || Math.abs(x) + Math.abs(v) + Math.abs(tilt) > .3 ? requestAnimationFrame(tick) : 0;
  if (!raf) fig.style.transform = '';
}
fig.onpointerdown = e => { grab = { px: e.clientX }; fig.setPointerCapture(e.pointerId); if (!raf) raf = requestAnimationFrame(tick); };
fig.onpointermove = e => {
  if (!grab) return;
  const s = parseFloat(getComputedStyle(root).getPropertyValue('--s')) || 1, d = (e.clientX - grab.px) / s;
  grab.px = e.clientX; const nx = Math.max(-110, Math.min(110, x + d)); v = nx - x; x = nx;
};
fig.onpointerup = fig.onpointercancel = () => { grab = null; };

/* 動態 */
const calm = matchMedia('(prefers-reduced-motion:reduce)');
slides.forEach(s => {
  const h = s.querySelector('h2');
  if (h) {
    h.setAttribute('aria-label', h.textContent);
    h.innerHTML = [...h.textContent].map((c, i) => `<span class="c" aria-hidden="true" style="--i:${i}">${c}</span>`).join('');
  }
  for (const q of ['p', 'figure', '.bach .row img', '.styles button']) s.querySelectorAll(q).forEach((e, i) => e.style.setProperty('--i', i));
});
document.querySelectorAll('.tile').forEach((t, i) => t.style.setProperty('--i', i));
new IntersectionObserver(([e]) => $('.tiles').classList.toggle('seen', e.isIntersecting), { threshold: .05 }).observe($('.tiles'));
/* 封面跟著滑鼠輕輕移動 */
$('.cov').addEventListener('pointermove', e => {
  if (e.pointerType !== 'mouse' || calm.matches) return;
  $('.cov').style.setProperty('--px', (.5 - e.clientX / innerWidth) * 16 + 'px');
  $('.cov').style.setProperty('--py', (.5 - e.clientY / innerHeight) * 10 + 'px');
});
/* 風格頁自動輪播，按過按鈕就停 */
let auto = true, seen = -1;
for (let n = 1; n < 9; n++) new Image().src = `img/nail${n}.webp`;
setInterval(() => {
  if (!auto || calm.matches || document.hidden ) return;
  if (at < 0 || !slides[at].classList.contains('under') || root.classList.contains('scroll')) { seen = -1; return; }
  if (seen !== at) { seen = at; return; }
  const b = [...document.querySelectorAll('.styles button')];
  pick(b[(b.findIndex(o => o.getAttribute('aria-pressed') === 'true') + 1) % b.length]);
}, 2400);

/* UNDERTONE：換風格 */
function pick(b) {
  document.querySelectorAll('.styles button').forEach(o => o.setAttribute('aria-pressed', o === b));
  const set = $('#set');
  set.src = `img/nail${b.dataset.n}.webp`; set.alt = b.textContent + '風格的五片指甲';
  set.classList.remove('swap'); void set.offsetWidth; set.classList.add('swap');
}
document.querySelectorAll('.styles button').forEach(b => { b.onclick = () => { auto = false; pick(b); }; });
document.querySelectorAll('a.tile').forEach(a => { a.onclick = e => { e.preventDefault(); go(first(a.hash.slice(1))); }; });
$('#home').onclick = e => { e.preventDefault(); go(-1); };
/* 滑鼠真的移動時才換主視覺，捲動經過不算 */
const tiles = $('.tiles');
let mx, my;
addEventListener('pointermove', e => { if (mx !== undefined && (e.clientX !== mx || e.clientY !== my)) tiles.classList.add('live'); mx = e.clientX; my = e.clientY; }, { passive: true });
addEventListener('scroll', () => tiles.classList.remove('live'), { passive: true });

/* 公開網站上，訪客打不開的私人頁面按鈕先收起來 */
if (location.hostname.endsWith('github.io')) document.querySelectorAll('.slide a[href*="claude.ai/"]').forEach(a => a.remove());

$('#prev').onclick = prev;
$('#next').onclick = next;
$('#jump').onclick = () => go(first(works[works.indexOf(slides[at].dataset.work) + 1]));
addEventListener('keydown', e => {
  if (e.target.type === 'range' || e.target.tagName === 'VIDEO') return;
  if (e.key === 'Escape') return go(-1);
  if (at < 0) { if (e.key === 'ArrowRight') go(0); return; }
  if (['ArrowRight', 'ArrowDown', 'PageDown'].includes(e.key) || (e.key === ' ' && !e.target.closest('button,a'))) { e.preventDefault(); next(); }
  if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(e.key)) { e.preventDefault(); prev(); }
});
let sx = null, sy = 0;
addEventListener('touchstart', e => { sx = e.touches.length === 1 && e.target !== fig && e.target.type !== 'range' ? e.touches[0].clientX : null; sy = e.touches[0].clientY; }, { passive: true });
addEventListener('touchend', e => {
  if (sx === null || at < 0 || root.classList.contains('scroll')) return;
  const dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
  if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) dx < 0 ? next() : prev();
}, { passive: true });
addEventListener('resize', () => { fit(); go(at); });
for (const t of ['hashchange', 'popstate']) addEventListener(t, () => { const i = read(); if (i !== at) go(i, false); });
fit(); go(read(), false);
}
