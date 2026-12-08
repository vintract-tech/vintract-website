/* Shared page behaviour: menu, reveal on scroll, scroll-linked motion, product screen tabs. */
(function () {
  var btn = document.getElementById('menu-btn'), nav = document.getElementById('nav');
  if (btn && nav) btn.addEventListener('click', function () {
    var open = nav.classList.toggle('is-open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  if (btn && nav) nav.addEventListener('click', function (e) {
    if (e.target.tagName === 'A') { nav.classList.remove('is-open'); btn.setAttribute('aria-expanded', 'false'); }
  });

  // Product screens: the tabs swap the picture inside the window.
  document.querySelectorAll('[data-screens]').forEach(function (box) {
    var img = box.querySelector('img'), tabs = box.querySelectorAll('button');
    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        if (tab.classList.contains('is-on')) return;
        tabs.forEach(function (x) { x.classList.remove('is-on'); x.setAttribute('aria-selected', 'false'); });
        tab.classList.add('is-on'); tab.setAttribute('aria-selected', 'true');
        img.classList.add('is-out');
        var next = new Image();
        next.onload = function () { img.src = tab.dataset.src; img.alt = tab.dataset.alt; img.classList.remove('is-out'); };
        next.src = tab.dataset.src;
      });
    });
  });

  // Sections animate in once, when they enter the screen.
  var items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) { items.forEach(function (el) { el.classList.add('is-in'); }); }
  else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -14% 0px' });
    items.forEach(function (el) { io.observe(el); });
  }

  // Scroll-linked motion: progress bar, hero drift, photo parallax, sliding words.
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var progress = document.getElementById('progress'), header = document.getElementById('header');
  var heroBg = document.getElementById('hero-bg'), heroIn = document.getElementById('hero-in');
  var photos = document.querySelectorAll('.row__photo img, .band__bg');
  var lines = document.querySelectorAll('.ticker__line');
  var steps = document.querySelector('.steps');
  var wins = document.querySelectorAll('.screens__win');
  var ticking = false;
  function frame() {
    ticking = false;
    var y = window.scrollY, vh = window.innerHeight;
    var max = document.documentElement.scrollHeight - vh;
    if (progress) progress.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, y / max) : 0) + ')';
    if (header) header.classList.toggle('is-scrolled', y > 10);
    if (heroBg && heroIn && y < vh * 1.2) {
      heroBg.style.setProperty('--hy', (y * 0.28).toFixed(1) + 'px');
      heroBg.style.setProperty('--hs', (1.08 + y * 0.00018).toFixed(4));
      heroIn.style.setProperty('--ty', (y * -0.12).toFixed(1) + 'px');
      heroIn.style.setProperty('--to', Math.max(0, 1 - y / (vh * 0.75)).toFixed(3));
    }
    photos.forEach(function (el) {
      var r = el.parentElement.getBoundingClientRect();
      if (r.bottom < -100 || r.top > vh + 100) return;
      var off = (r.top + r.height / 2 - vh / 2) / vh;
      el.style.setProperty('--py', (off * -r.height * 0.11).toFixed(1) + 'px');
    });
    lines.forEach(function (el) {
      var r = el.parentElement.getBoundingClientRect();
      if (r.bottom < -100 || r.top > vh + 100) return;
      var start = parseFloat(el.dataset.start || '0');
      el.style.setProperty('--tx', (start + (vh - r.top) * parseFloat(el.dataset.speed)).toFixed(1) + 'px');
    });
    wins.forEach(function (el) {
      var r = el.parentElement.getBoundingClientRect();
      if (r.bottom < -100 || r.top > vh + 100) return;
      var t = Math.max(0, Math.min(1, (vh - r.top) / (vh * 0.75)));
      el.style.setProperty('--rx', ((1 - t) * 16).toFixed(2) + 'deg');
      el.style.setProperty('--sc', (0.9 + t * 0.1).toFixed(4));
    });
    if (steps) {
      var s = steps.getBoundingClientRect();
      steps.style.setProperty('--line', Math.max(0, Math.min(1, (vh * 0.85 - s.top) / (vh * 0.5))).toFixed(3));
    }
  }
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  frame();
})();
