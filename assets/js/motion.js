// Subtle motion for inner pages. Layout, colours, fonts and text are unchanged.
(function () {
  'use strict';
  if (/\/almamun\/((bn|ko)\/)?(index\.html)?$/.test(location.pathname)) return; // homepages excluded
  if (!window.matchMedia || matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  var css = document.createElement('style');
  css.textContent =
    '@media screen{' +
    '.m-wait{opacity:0;translate:0 22px}' +
    '.m-in{transition:opacity .6s ease,translate .6s ease}' +
    '.card,.box,.gcards>*{transition:opacity .6s ease,translate .6s ease,transform .25s ease,box-shadow .25s ease}' +
    '.card:hover,.gcards>:hover{transform:translateY(-4px);box-shadow:0 12px 28px rgba(0,42,133,.14)}' +
    '.btn{transition:transform .2s ease,box-shadow .2s ease,background-color .2s ease,color .2s ease}' +
    '.btn:hover{transform:translateY(-2px);box-shadow:0 6px 16px rgba(0,42,133,.18)}' +
    '.hero .wrap{animation:m-rise .7s ease both}' +
    '@keyframes m-rise{from{opacity:0;translate:0 16px}to{opacity:1;translate:0 0}}' +
    '}';
  document.head.appendChild(css);

  if (!('IntersectionObserver' in window) || document.documentElement.classList.contains('js-motion')) return;
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add('m-in');
      e.target.classList.remove('m-wait');
      io.unobserve(e.target);
    });
  });
  var seen = new WeakSet();
  function scan() {
    document.querySelectorAll('.card,.box,.lab,.fig,.gcards>*,.section-head,.course-main>h2,.wrap>h2').forEach(function (el) {
      if (seen.has(el)) return;
      seen.add(el);
      // only hide what is still below the screen, so nothing visible flickers
      if (el.getBoundingClientRect().top > innerHeight && !el.parentElement.closest('.m-wait')) {
        el.classList.add('m-wait');
        io.observe(el);
      }
    });
  }
  scan();
  addEventListener('load', scan);
  // some guides build their cards with scripts after the page opens
  var queued = false;
  new MutationObserver(function () {
    if (queued) return;
    queued = true;
    requestAnimationFrame(function () { queued = false; scan(); });
  }).observe(document.body, { childList: true, subtree: true });
  addEventListener('beforeprint', function () {
    document.querySelectorAll('.m-wait').forEach(function (el) { el.classList.remove('m-wait'); });
  });
})();
