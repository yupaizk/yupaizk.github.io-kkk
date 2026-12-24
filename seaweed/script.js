(function () {
  'use strict';
  var draft = new URLSearchParams(location.search).has('draft');
  if (draft) document.documentElement.classList.add('draft');
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (id) { return document.getElementById(id); };
  var AMBER = [.95, .76, .42], PALE = [.98, .90, .68], ROSE = [.96, .74, .62];

  /* 開場：三片可以拖動的薄膜 */
  var wide = matchMedia('(min-width: 800px)').matches;
  var hero = new Film($('hero-film'), wide ? [
    { x: .40, y: .30, r: .33, seed: 3.1, tint: PALE }, { x: .57, y: .45, r: .30, seed: 8.4, tint: AMBER }, { x: .78, y: .25, r: .20, seed: 5.7, tint: ROSE }
  ] : [
    { x: .66, y: .20, r: .40, seed: 3.1, tint: PALE }, { x: .36, y: .46, r: .36, seed: 8.4, tint: AMBER }, { x: .86, y: .50, r: .24, seed: 5.7, tint: ROSE }
  ]);
  hero.state.wrinkle = .55;
  hero.draw();
  var hc = $('hero-film'), drag = null;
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
})();
