(function () {
  'use strict';
  var draft = new URLSearchParams(location.search).has('draft');
  if (draft) document.documentElement.classList.add('draft');
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (id) { return document.getElementById(id); };

  /* 每一站都是獨立的一頁。.deck 是 iPad 橫式與桌機的排版，其他尺寸用直式排版 */
  var root = document.documentElement;
  root.classList.add('paged');
  var upright = matchMedia('(orientation: portrait)');
  var landscape = matchMedia('(min-width: 900px) and (min-height: 560px) and (orientation: landscape)');
  var setDeck = function () { root.classList.toggle('deck', landscape.matches); };
  setDeck();

  var AMBER = [.93, .84, .64], PALE = [.96, .92, .78];

  /* 地圖：島是一片石花膜。進場時從乾皺攤平，之後像呼吸一樣慢慢起伏 */
  var isle = new Film($('hero-film'), [{ seed: 3.1, tint: [.93, .86, .68] }]);
  var born = 0;
  function place() { Object.assign(isle.films[0], upright.matches ? { x: .535, y: .6, r: .425 } : { x: .602, y: .487, r: .445 }); isle.draw(); }
  function breathe() {
    var t = (performance.now() - born) / 1000;
    isle.state.wrinkle = still ? .25 : .17 - .1 * Math.cos(t / 2.6) + .85 * Math.exp(-t / .9);
    isle.films[0].rot = still ? 0 : .05 * Math.sin(t / 6);
    isle.draw();
  }
  place();
  upright.addEventListener('change', place);
  if (!still) setInterval(function () { if (page === 0 && !document.hidden) breathe(); }, 45);

  /* 特性 */
  var s = function (o) { return Object.assign({ wrinkle: 0, age: 0, mold: 0, crack: 0, melt: 0, pulse: 0 }, o); };
  var STATES = [
    [s({ wrinkle: .1 })],
    [s({ wrinkle: 1 }), s({ wrinkle: .1, melt: .35 }), s({ wrinkle: .9 })],
    [s({ wrinkle: 1 }), s({ wrinkle: 1, age: .4 }), s({ wrinkle: 1, age: .6, mold: 1 })],
    [s({ wrinkle: .8, crack: 1 }), s({ wrinkle: 0, melt: 1 }), s({ wrinkle: .1 })],
    [s({ melt: .5 }), s({ wrinkle: 1 })],
    [s({ melt: .3 }), s({ melt: .3, pulse: 1 })]
  ];
  var film = new Film($('trait-film'), [{ x: .5, y: .5, r: .44, seed: 3.1, tint: AMBER }]);
  Object.assign(film.state, STATES[0][0]);
  var tabs = [].slice.call(document.querySelectorAll('[role=tab]'));
  function select(i, quiet) {
    tabs.forEach(function (t, n) {
      t.setAttribute('aria-selected', n === i);
      t.tabIndex = n === i ? 0 : -1;
      $('p' + n).toggleAttribute('data-off', n !== i);
    });
    if (!quiet) film.to(STATES[i], still);
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { select(i); });
    t.addEventListener('keydown', function (e) {
      var d = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: 3, ArrowUp: -3 }[e.key];
      if (!d) return;
      e.preventDefault();
      var n = (i + d + tabs.length) % tabs.length;
      select(n); tabs[n].focus();
    });
  });
  select(0, true);
  film.draw();

  /* 發霉的樣本 */
  var mold = new Film($('mold-film'), [{ x: .5, y: .5, r: .47, seed: 6.3, tint: PALE }]);
  Object.assign(mold.state, s({ wrinkle: .35, mold: 1, crack: .55 }));
  mold.draw();

  /* 照片：檔案存在才顯示 */
  function show(fig, url) {
    var img = document.createElement('img');
    img.alt = fig.dataset.alt; img.loading = 'lazy'; img.decoding = 'async';
    img.onerror = function () { img.remove(); miss(fig); };
    img.src = url;
    fig.appendChild(img);
    fig.classList.add('ready');
  }
  function miss(fig) {
    fig.classList.remove('ready');
    if (!draft) return;
    var b = document.createElement('b');
    b.textContent = fig.dataset.src;
    fig.append(b, fig.dataset.shot);
    fig.classList.add('missing');
  }
  function probe(fig, url) {
    var t = new Image();
    t.onload = function () { show(fig, url); };
    t.onerror = function () { miss(fig); };
    t.src = url;
  }
  document.querySelectorAll('.photo').forEach(function (fig) {
    var url = 'images/' + fig.dataset.src;
    if (location.protocol === 'file:') return probe(fig, url);
    fetch(url, { method: 'HEAD' }).then(function (r) { if (r.ok) show(fig, url); else miss(fig); }, function () { probe(fig, url); });
  });

  /* 換頁 */
  var chart = document.querySelector('.chart'), diving;
  var IDLE = Number(new URLSearchParams(location.search).get('idle')) || 90;  // 沒人操作幾秒後回到地圖
  var NAMES = ['地圖', '生物材料', '塑膠', '熬膠', '個性', '成果', '展覽實驗', '計畫', '產品', '世界', '結語'];
  var pages = [].slice.call(document.querySelectorAll('main > section'));
  var page = 0;
  function button(cls, text, fn) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = cls; b.textContent = text;
    b.addEventListener('click', fn);
    return b;
  }
  var nav = document.createElement('nav');
  nav.className = 'deck-nav';
  nav.setAttribute('aria-label', '路線');
  var line = document.createElement('div');
  line.className = 'route';
  var chapters = pages.map(function (p, i) {
    var b = button('station', '', function () { go(i); });
    b.textContent = NAMES[i];
    line.appendChild(b);
    return b;
  });
  var next = button('next', '', function () { go((page + 1) % pages.length); });
  nav.append(line, next);
  document.body.append(nav);

  function go(i) {
    clearTimeout(diving); chart.classList.remove('dive');
    page = i;
    pages[i].scrollTop = 0;
    pages.forEach(function (p, n) { p.classList.toggle('on', n === i); });
    chapters.forEach(function (c, n) { if (n === i) c.setAttribute('aria-current', 'page'); else c.removeAttribute('aria-current'); });
    if (i === 0) { born = performance.now(); breathe(); }
    next.textContent = i === 0 ? '出發' : i === pages.length - 1 ? '再走一次' : '下一站';
    var d = document.querySelector('details'); if (d) d.open = false;
  }
  go(0);
  document.querySelectorAll('.stop').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      var n = Number(a.dataset.go);
      if (still) return go(n);
      /* 先往那一站靠近，再翻頁 */
      chart.style.transformOrigin = a.dataset.x * 100 + '% ' + a.dataset.y * 100 + '%';
      chart.classList.add('dive');
      clearTimeout(diving);
      diving = setTimeout(function () { go(n); }, 420);
    });
  });

  /* 替代：左邊選物件，右邊看它換材料 */
  var items = [].slice.call(document.querySelectorAll('.swaps li'));
  var picker = document.createElement('div');
  picker.className = 'object-tabs';
  picker.setAttribute('role', 'group');
  picker.setAttribute('aria-label', '選一個物件');
  ['小包裝', '緩衝材', '亮片', '合成皮', '電子織物', '展覽道具'].forEach(function (name, i) {
    var b = document.createElement('button');
    b.type = 'button'; b.textContent = name;
    b.addEventListener('click', function () { pick(i); });
    picker.appendChild(b);
  });
  document.querySelector('.swaps').before(picker);
  function pick(i) {
    items.forEach(function (li, n) { li.classList.toggle('on', n === i); picker.children[n].setAttribute('aria-pressed', n === i); });
  }
  pick(0);

  document.addEventListener('keydown', function (e) {
    if (e.target.getAttribute('role') === 'tab') return;
    if (e.key === 'ArrowRight' && page < pages.length - 1) go(page + 1);
    if (e.key === 'ArrowLeft' && page > 0) go(page - 1);
  });
  /* 左右滑也可以換頁 */
  var start = null;
  document.addEventListener('touchstart', function (e) { start = e.touches.length === 1 ? e.touches[0] : null; }, { passive: true });
  document.addEventListener('touchend', function (e) {
    if (!start) return;
    var dx = e.changedTouches[0].clientX - start.clientX, dy = e.changedTouches[0].clientY - start.clientY;
    start = null;
    if (Math.abs(dx) < 80 || Math.abs(dx) < Math.abs(dy) * 2) return;
    if (dx < 0 && page < pages.length - 1) go(page + 1);
    if (dx > 0 && page > 0) go(page - 1);
  }, { passive: true });

  /* 閒置：回到地圖 */
  var last = Date.now();
  ['pointerdown', 'pointermove', 'keydown'].forEach(function (n) { document.addEventListener(n, function () { last = Date.now(); }, { passive: true }); });
  setInterval(function () {
    if (Date.now() - last < IDLE * 1000) return;
    last = Date.now();
    if (page === 0) return;
    select(0, true); film.to(STATES[0], true); pick(0); go(0);
  }, 1000);

  landscape.addEventListener('change', setDeck);
})();
