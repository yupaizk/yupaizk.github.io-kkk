(function () {
  'use strict';

  var draft = new URLSearchParams(location.search).has('draft');
  if (draft) document.documentElement.classList.add('draft');

  /* 洗與曬 */
  var TOTAL = 7;
  var step = 0;
  var swatch = document.getElementById('swatch');
  var label = document.getElementById('wash-label');
  var done = document.getElementById('wash-done');
  var button = document.getElementById('wash-button');

  button.addEventListener('click', function () {
    step = step === TOTAL ? 0 : step + 1;
    var finished = step === TOTAL;
    swatch.dataset.step = step;
    swatch.classList.toggle('light', step >= 3); // 第四色起用深色字
    label.textContent = step === 0 ? '剛採上岸' : '第 ' + step + ' 次';
    done.textContent = finished ? '你按了七下。在東北角的海邊，這要花上七天以上。' : '';
    button.textContent = finished ? '再來一把' : '洗一次，曬一次';
  });

  /* 照片：檔案存在才顯示。先只問檔案在不在，圖片本身捲到附近才下載 */
  function show(fig, url) {
    var img = document.createElement('img');
    img.alt = fig.dataset.alt;
    img.decoding = 'async';
    if (!fig.closest('.hero')) img.loading = 'lazy';
    img.onerror = function () { img.remove(); miss(fig); };
    img.src = url;
    fig.appendChild(img);
    fig.classList.add('ready');
    if (fig.closest('.hero')) fig.closest('.hero').classList.add('has-photo');
  }

  function miss(fig) {
    fig.classList.remove('ready');
    if (fig.closest('.hero')) fig.closest('.hero').classList.toggle('has-photo', draft);
    if (!draft) return;
    var name = document.createElement('b');
    name.textContent = fig.dataset.src;
    fig.append(name, fig.dataset.shot);
    fig.classList.add('missing');
  }

  function probe(fig, url) { // 直接打開檔案（file://）時不能用 fetch
    var test = new Image();
    test.onload = function () { show(fig, url); };
    test.onerror = function () { miss(fig); };
    test.src = url;
  }

  document.querySelectorAll('.photo').forEach(function (fig) {
    var url = 'images/' + fig.dataset.src;
    if (location.protocol === 'file:') return probe(fig, url);
    fetch(url, { method: 'HEAD' }).then(function (res) {
      if (res.ok) show(fig, url); else miss(fig);
    }, function () { probe(fig, url); });
  });

  /* 淡入 */
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('in');
        seen.unobserve(entry.target);
      });
    }, { rootMargin: '0px 0px -6% 0px' });
    document.querySelectorAll('main h2, .process li, .traits article, .roles li, .mold p, .next p, .coda').forEach(function (el) {
      if (el.getBoundingClientRect().top < innerHeight) return;
      el.classList.add('fade');
      seen.observe(el);
    });
  }
})();
