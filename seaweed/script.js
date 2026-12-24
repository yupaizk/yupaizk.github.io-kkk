(function () {
  'use strict';
  var draft = new URLSearchParams(location.search).has('draft');
  if (draft) document.documentElement.classList.add('draft');
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (id) { return document.getElementById(id); };
  var AMBER = [.95, .76, .42], PALE = [.98, .90, .68], ROSE = [.96, .74, .62];

  /* 展場模式：iPad 橫式與桌機，一頁一個畫面 */
  var root = document.documentElement;
  var landscape = matchMedia('(min-width: 900px) and (min-height: 560px) and (orientation: landscape)');
  var setDeck = function () { root.classList.toggle('deck', landscape.matches); };
  setDeck();

  /* 開場：三片可以拖動的薄膜 */
  var wide = matchMedia('(min-width: 800px)').matches;
  var hero = new Film($('hero-film'), wide ? [
    { x: .40, y: .30, r: .33, seed: 3.1, tint: PALE }, { x: .57, y: .45, r: .30, seed: 8.4, tint: AMBER }, { x: .78, y: .25, r: .20, seed: 5.7, tint: ROSE }
  ] : [
    { x: .66, y: .20, r: .40, seed: 3.1, tint: PALE }, { x: .36, y: .46, r: .36, seed: 8.4, tint: AMBER }, { x: .86, y: .50, r: .24, seed: 5.7, tint: ROSE }
  ]);
  var home = hero.films.map(function (f) { return Object.assign({ rot: 0 }, f); });
  hero.state.wrinkle = .55;
  hero.draw();
  var hc = $('hero-film'), drag = null, touched = false;
  hc.addEventListener('pointerdown', function (e) {
    var b = hc.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top;
    for (var i = hero.films.length - 1; i >= 0; i--) {
      var p = hero.place(i);
      if (Math.hypot(x - p.x, y - p.y) < p.r) {
        drag = { f: hero.films[i], x: x, y: y, fx: p.x, fy: p.y, rot: hero.films[i].rot || 0 };
        hc.setPointerCapture(e.pointerId);
        return;
      }
    }
  });
  hc.addEventListener('pointermove', function (e) {
    if (!drag) return;
    touched = true;
    var b = hc.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top;
    drag.f.x = Math.min(1, Math.max(0, (drag.fx + x - drag.x) / b.width));
    drag.f.y = Math.min(1, Math.max(0, (drag.fy + y - drag.y) / b.height));
    drag.f.rot = drag.rot + (x - drag.x) / 420;
    hero.draw();
  });
  ['pointerup', 'pointercancel'].forEach(function (n) { hc.addEventListener(n, function () { drag = null; }); });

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

  /* 展場模式的換頁 */
  var IDLE = Number(new URLSearchParams(location.search).get('idle')) || 90;  // 沒人操作幾秒後回到開場
  var NAMES = ['開始', '生物材料', '製作', '特性', '為什麼', '替代', '實測', '幫助世界', '未來', '結語'];
  var pages = [].slice.call(document.querySelectorAll('main > section'));
  var nav = document.createElement('nav');
  nav.className = 'deck-nav';
  nav.setAttribute('aria-label', '章節');
  var chapters = pages.map(function (p, i) {
    var b = document.createElement('button');
    b.className = 'chapter'; b.type = 'button'; b.textContent = NAMES[i];
    b.addEventListener('click', function () { go(i); });
    nav.appendChild(b);
    return b;
  });
  var next = document.createElement('button');
  next.className = 'next'; next.type = 'button';
  next.addEventListener('click', function () { go((page + 1) % pages.length); });
  nav.appendChild(next);
  document.body.appendChild(nav);

  var page = 0;
  function go(i) {
    page = i;
    pages.forEach(function (p, n) { p.classList.toggle('on', n === i); });
    chapters.forEach(function (c, n) { if (n === i) c.setAttribute('aria-current', 'page'); else c.removeAttribute('aria-current'); });
    next.textContent = i === pages.length - 1 ? '從頭看' : '下一頁';
    var d = document.querySelector('details'); if (d) d.open = false;
  }
  go(0);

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
    if (!landscape.matches || e.target.getAttribute('role') === 'tab') return;
    if (e.key === 'ArrowRight' && page < pages.length - 1) go(page + 1);
    if (e.key === 'ArrowLeft' && page > 0) go(page - 1);
  });
  /* 左右滑也可以換頁（在開場的薄膜上滑動是拖薄膜） */
  var start = null;
  document.addEventListener('touchstart', function (e) { start = e.touches.length === 1 && e.target !== hc ? e.touches[0] : null; }, { passive: true });
  document.addEventListener('touchend', function (e) {
    if (!start || !landscape.matches) return;
    var dx = e.changedTouches[0].clientX - start.clientX, dy = e.changedTouches[0].clientY - start.clientY;
    start = null;
    if (Math.abs(dx) < 80 || Math.abs(dx) < Math.abs(dy) * 2) return;
    if (dx < 0 && page < pages.length - 1) go(page + 1);
    if (dx > 0 && page > 0) go(page - 1);
  }, { passive: true });

  /* 閒置：回到開場，薄膜歸位 */
  var last = Date.now();
  ['pointerdown', 'pointermove', 'keydown'].forEach(function (n) { document.addEventListener(n, function () { last = Date.now(); }, { passive: true }); });
  setInterval(function () {
    if (!landscape.matches || Date.now() - last < IDLE * 1000) return;
    last = Date.now();
    if (page === 0 && !touched) return;
    touched = false;
    hero.films.forEach(function (f, i) { Object.assign(f, home[i]); });
    hero.draw();
    select(0, true); film.to(STATES[0], true); pick(0); go(0);
  }, 1000);

  /* 開場沒人碰時，薄膜每隔幾秒輕輕移動一下，吸引人來拖 */
  if (!still) setInterval(function () {
    if (!landscape.matches || page !== 0 || drag || document.hidden || Date.now() - last < 5000) return;
    var from = hero.films.map(function (f) { return { x: f.x, y: f.y, rot: f.rot || 0 }; }), t0 = performance.now();
    var to = home.map(function (f) { return { x: f.x + (Math.random() - .5) * .16, y: f.y + (Math.random() - .5) * .14, rot: f.rot + (Math.random() - .5) * .7 }; });
    (function tick(now) {
      if (drag || page !== 0) return;
      var t = Math.min(1, Math.max(0, (now - t0) / 2600)), k = t * t * (3 - 2 * t);
      hero.films.forEach(function (f, i) { ['x', 'y', 'rot'].forEach(function (a) { f[a] = from[i][a] + (to[i][a] - from[i][a]) * k; }); });
      hero.draw();
      if (t < 1) requestAnimationFrame(tick);
    })(t0);
  }, 7000);

  landscape.addEventListener('change', function () { setDeck(); go(page); });
})();
