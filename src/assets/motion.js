/* Scroll work for motion.css. Does nothing when <html> has no m-* classes (reduced motion). */
(function () {
  var h = document.documentElement, on = function (c) { return h.classList.contains(c); };
  if (!/\bm-/.test(h.className)) return;
  var bar = document.createElement('div'); bar.id = 'm-bar'; document.body.appendChild(bar);
  var header = document.querySelector('header');
  var hero = document.querySelector('section');
  var art = hero && hero.querySelector('svg.art-in'); art = art && art.parentElement;
  if (art) { art.classList.add('m-par'); hero.classList.add('m-hero'); }
  // parallax only while the art sits beside the text; once it stacks under the text it would slide over it
  var beside = function () { var t = art && art.previousElementSibling; return !!t && Math.abs(art.offsetTop - t.offsetTop) < 4; };

  // stagger: siblings inside the same grid or row get increasing delays
  var groups = new Map();
  document.querySelectorAll('.rv').forEach(function (el) {
    var p = el.parentElement, n = groups.get(p) || 0; groups.set(p, n + 1);
    el.classList.add('m-st'); el.style.transitionDelay = (Math.min(n % 4, 3) * 0.18) + 's';
  });
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('m-on'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -12% 0px' }) : null;
  document.querySelectorAll('.m-st').forEach(function (el) { io ? io.observe(el) : el.classList.add('m-on'); });

  var tick = function () {
    var y = window.scrollY || 0, max = (document.documentElement.scrollHeight - window.innerHeight) || 1;
    bar.style.transform = 'scaleX(' + Math.min(1, y / max) + ')';
    if (art) art.style.transform = on('m-parallax') && beside() ? 'translateY(' + (Math.min(y, hero.offsetHeight) * 0.25) + 'px)' : '';
    if (header) header.classList.toggle('m-slim', y > 60);
  };
  var queued = false;
  window.addEventListener('scroll', function () { if (!queued) { queued = true; requestAnimationFrame(function () { queued = false; tick(); }); } }, { passive: true });
  window.addEventListener('resize', tick); h.addEventListener('m-change', tick); tick();

})();
