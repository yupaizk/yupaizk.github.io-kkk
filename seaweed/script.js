(function () {
  'use strict';
  var draft = new URLSearchParams(location.search).has('draft');
  if (draft) document.documentElement.classList.add('draft');
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (id) { return document.getElementById(id); };

  /* 每一站都是獨立的一頁。.deck 是 iPad 橫式與桌機的排版，其他尺寸用直式排版 */
  var root = document.documentElement;
  root.classList.add('paged');
  var landscape = matchMedia('(min-width: 900px) and (min-height: 560px) and (orientation: landscape)');
  var setDeck = function () { root.classList.toggle('deck', landscape.matches); };
  setDeck();

  var AMBER = [.93, .84, .64];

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
  var IDLE = Number(new URLSearchParams(location.search).get('idle')) || 90;  // 沒人操作幾秒後回到首頁
  var NAMES = ['首頁', '材料', '塑膠', '熬膠', '個性', '成果', '實驗', '計畫', '產品', '世界', '關於'];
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
    var b = button('station', '', function () { go(i === page ? 0 : i); });  // 再按一次目前的書籤就回首頁
    b.textContent = NAMES[i];
    line.appendChild(b);
    return b;
  });
  var next = button('next', '', function () { go((page + 1) % pages.length); });
  nav.append(line, next);
  document.body.append(nav);

  /* 首頁：插畫直向輪播，可以用手滑；對應的書籤同步亮起來。頭尾各複製一張，才能一直往同一個方向滑 */
  var reel = document.querySelector('.reel'), real = [].slice.call(reel.children), count = real.length;
  var copy = function (a) { var c = a.cloneNode(true); c.setAttribute('aria-hidden', 'true'); c.tabIndex = -1; return c; };
  reel.prepend(copy(real[count - 1])); reel.append(copy(real[0]));
  var stops = [].slice.call(reel.children), touched = 0, holding = false, settle;
  function slot() { return reel.clientHeight ? Math.round(reel.scrollTop / reel.clientHeight) : 1; }
  function light(n) {  // n 是第幾站，0 表示都不亮
    stops.forEach(function (a, k) { a.classList.toggle('now', n > 0 && k === slot()); });
    chapters.forEach(function (c, k) { c.classList.toggle('lit', n > 0 && k === n); });
  }
  function station() { return (slot() - 1 + count) % count + 1; }
  function place(k) { reel.scrollTo({ top: k * reel.clientHeight, behavior: 'instant' }); light(station()); }
  reel.addEventListener('scroll', function () {
    if (page !== 0) return;
    light(station());
    clearTimeout(settle);
    settle = setTimeout(function () { if (!holding && page === 0 && (slot() === 0 || slot() === count + 1)) place(station()); }, 140);
  }, { passive: true });
  ['touchstart', 'wheel', 'touchend', 'touchcancel'].forEach(function (n) {
    reel.addEventListener(n, function () { touched = Date.now(); holding = n === 'touchstart'; if (n[0] === 't' && !holding) reel.dispatchEvent(new Event('scroll')); }, { passive: true });
  });
  setInterval(function () {
    if (page !== 0 || document.hidden || holding || Date.now() - touched < 5000) return;
    reel.scrollTo({ top: (slot() + 1) * reel.clientHeight, behavior: still ? 'instant' : 'smooth' });
  }, 3200);
  addEventListener('resize', function () { if (page === 0) place(station()); });

  function go(i) {
    page = i;
    root.classList.toggle('home', i === 0);
    pages[i].scrollTop = 0;
    pages.forEach(function (p, n) { p.classList.toggle('on', n === i); });
    if (i === 0) place(1); else light(0);
    chapters.forEach(function (c, n) { if (n === i) c.setAttribute('aria-current', 'page'); else c.removeAttribute('aria-current'); });
    next.textContent = i === pages.length - 1 ? '回首頁' : '下一頁';
    var d = document.querySelector('details'); if (d) d.open = false;
  }
  go(0);
  stops.forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      go(Number(a.dataset.go));
    });
  });

  document.querySelector('.start').addEventListener('click', function () { go(1); });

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

  /* 閒置：回到首頁 */
  var last = Date.now();
  ['pointerdown', 'pointermove', 'keydown'].forEach(function (n) { document.addEventListener(n, function () { last = Date.now(); }, { passive: true }); });
  setInterval(function () {
    if (Date.now() - last < IDLE * 1000) return;
    last = Date.now();
    if (page === 0) return;
    select(0, true); film.to(STATES[0], true); go(0);
  }, 1000);

  landscape.addEventListener('change', setDeck);
})();
