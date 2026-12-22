(function () {
  window.__ok = 1;
  var motion = document.documentElement.classList.contains('motion');

  // reveal on enter
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -12% 0px' });
  document.querySelectorAll('.reveal, .who-panel, .cta-card').forEach(function (el) { io.observe(el); });

  // prices count up when the panel arrives
  var panel = document.querySelector('.price-panel');
  new IntersectionObserver(function (es, o) {
    if (!es[0].isIntersecting) return; o.disconnect();
    if (!motion) return;
    panel.querySelectorAll('.count').forEach(function (el, i) {
      var to = +el.dataset.to, t0 = performance.now() + i * 120;
      (function step(now) {
        var k = Math.min(1, Math.max(0, (now - t0) / 1100)); k = 1 - Math.pow(1 - k, 4);
        el.textContent = Math.round(to * k); if (k < 1) requestAnimationFrame(step);
      })(t0);
    });
  }, { threshold: 0.35 }).observe(panel);

  // in-page jumps run through a quick deep-green wipe
  var wipe = document.querySelector('.wipe');
  document.querySelectorAll('a[href^="#"]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var t = document.querySelector(a.getAttribute('href')); if (!t) return;
      e.preventDefault();
      if (!motion) { t.scrollIntoView(); return; }
      wipe.className = 'wipe is-in';
      setTimeout(function () { t.scrollIntoView({ behavior: 'instant' }); wipe.className = 'wipe is-out'; }, 440);
      setTimeout(function () { wipe.className = 'wipe'; }, 1000);
    });
  });

  // one scroll loop: hide the nav going down, show it going up; slight photo drift
  var nav = document.getElementById('nav'), lastY = scrollY, ticking = false;
  var drift = Array.prototype.slice.call(document.querySelectorAll('.mate figure img, .cta-photo'));
  function update() {
    ticking = false;
    var y = scrollY, dy = y - lastY; lastY = y;
    if (Math.abs(dy) > 3) nav.classList.toggle('is-up', dy > 0 && y > innerHeight * 0.6);
    if (!motion) return;
    drift.forEach(function (img, i) {
      var r = img.parentNode.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return;
      var k = (r.top + r.height / 2 - innerHeight / 2) / innerHeight;
      img.style.setProperty(img.classList.contains('cta-photo') ? '--para' : '--drift', (k * (img.classList.contains('cta-photo') ? -50 : -28 - (i % 3) * 10)) + 'px');
    });
  }
  addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  update();

  // videos play in place
  document.querySelectorAll('[data-vimeo]').forEach(function (b) {
    b.addEventListener('click', function () {
      var f = document.createElement('iframe');
      f.src = 'https://player.vimeo.com/video/' + b.dataset.vimeo + '?autoplay=1&badge=0&autopause=0';
      f.allow = 'autoplay; fullscreen; picture-in-picture'; f.title = 'Video';
      b.parentNode.appendChild(f); b.remove();
    });
  });

  // Google reviews widget loads when it gets close
  var rv = document.querySelector('.reviews');
  new IntersectionObserver(function (es, o) {
    if (!es[0].isIntersecting) return; o.disconnect();
    var s = document.createElement('script'); s.src = 'https://elfsightcdn.com/platform.js'; s.async = true; document.body.appendChild(s);
  }, { rootMargin: '600px' }).observe(rv);
})();
