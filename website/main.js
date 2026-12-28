(function () {
  'use strict';
  var EMAIL = 'company@apinfotechsolution.com';
  var $ = function (id) { return document.getElementById(id); };
  var all = function (q, r) { return Array.prototype.slice.call((r || document).querySelectorAll(q)); };
  var on = function (el, ev, fn, opt) { if (el) el.addEventListener(ev, fn, opt); };
  var calm = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  // Each feature starts on its own, so a fault in one can never stop the menu or the contact form.
  var part = function (fn) { try { fn(); } catch (e) { if (window.console) console.warn('A page feature did not start:', e); } };

  part(function year() { all('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); }); });

  part(function menu() {
    var toggle = document.querySelector('.nav-toggle'), links = $('nav-links');
    if (!toggle || !links) return;
    var set = function (open) { links.classList.toggle('open', open); toggle.setAttribute('aria-expanded', String(open)); toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu'); };
    on(toggle, 'click', function () { set(!links.classList.contains('open')); });
    on(links, 'click', function (e) { if (e.target.closest('a')) set(false); });
    on(document, 'keydown', function (e) { if (e.key === 'Escape' && links.classList.contains('open')) { set(false); toggle.focus(); } });
    all('a', links).forEach(function (a) { if (a.pathname === location.pathname && !a.hash && location.pathname !== '/') a.setAttribute('aria-current', 'page'); });
  });

  part(function contact() {
    var form = $('contact-form'), sel = $('c-product');
    if (!form) return;
    var choose = function (p) { all('option', sel).forEach(function (o) { if (o.value === p) sel.value = p; }); };
    all('[data-product]').forEach(function (a) { on(a, 'click', function () { choose(a.getAttribute('data-product')); }); });
    var want = new URLSearchParams(location.search).get('product');
    if (want) choose(want);
    var text = '';
    on(form, 'submit', function (e) {
      e.preventDefault();
      var name = $('c-name'), mobile = $('c-mobile'), err = $('contact-err');
      var digits = mobile.value.replace(/[\s().-]/g, '').replace(/^(\+91|0091|91(?=\d{10}$)|0)/, '');
      var bad = !name.value.trim() ? [name, 'Enter your full name.'] : !/^[6-9]\d{9}$/.test(digits) ? [mobile, 'Enter a 10-digit Indian mobile number.'] : null;
      [name, mobile].forEach(function (el) { el.removeAttribute('aria-invalid'); el.removeAttribute('aria-describedby'); });
      err.hidden = !bad;
      if (bad) { err.textContent = bad[1]; bad[0].setAttribute('aria-invalid', 'true'); bad[0].setAttribute('aria-describedby', 'contact-err'); bad[0].focus(); return; }
      var biz = $('c-biz').value.trim(), msg = $('c-msg').value.trim();
      text = 'Full name: ' + name.value.trim() + '\nMobile: ' + digits + (biz ? '\nBusiness: ' + biz : '') + '\nProduct: ' + sel.value + (msg ? '\n\n' + msg : '');
      $('contact-ok').hidden = false;
      location.href = 'mailto:' + EMAIL + '?subject=' + encodeURIComponent(sel.value + ' enquiry from ' + name.value.trim()) + '&body=' + encodeURIComponent(text);
    });
    on($('copy-msg'), 'click', function () {
      var b = this, done = function () { b.textContent = 'Message copied'; };
      var old = function () { var t = document.createElement('textarea'); t.value = text; document.body.appendChild(t); t.select(); try { if (document.execCommand('copy')) done(); } catch (_) { /* nothing more to try */ } t.remove(); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, old); else old();
    });
  });

  part(function estimator() {
    var form = $('dorm-calc');
    if (!form || !window.dormbookEstimate) return;
    var inr = function (n) { var d = Number.isInteger(n) ? 0 : 2; return '₹' + n.toLocaleString('en-IN', { minimumFractionDigits: d, maximumFractionDigits: d }); };
    var LIMITS = { beds: 100000, rate: 1000000, checkins: 10000000 };
    var calc = function () {
      var v = {}, bad = null, err = $('calc-err');
      Object.keys(LIMITS).forEach(function (f) { var raw = $(f).value.trim(), n = Number(raw); if (raw === '' || !isFinite(n) || n < 0 || n > LIMITS[f]) bad = bad || f; v[f] = n; });
      err.hidden = !bad;
      if (bad) { err.textContent = document.querySelector('label[for="' + bad + '"]').textContent + ': enter a number from 0 to ' + LIMITS[bad].toLocaleString('en-IN') + '.'; ['o-beds', 'o-pct', 'o-per', 'o-comm'].forEach(function (id) { $(id).textContent = '—'; }); return; }
      var r = window.dormbookEstimate(Math.floor(v.beds), v.rate, Math.floor(v.checkins));
      $('o-beds').textContent = r.bedFee === 0 ? 'Free' : inr(r.bedFee); $('o-pct').textContent = r.pct + '%'; $('o-per').textContent = inr(r.perCheckin); $('o-comm').textContent = inr(r.commission);
    };
    on(form, 'input', calc); on(form, 'submit', function (e) { e.preventDefault(); calc(); }); calc();
  });

  // Product screens turn in 3D as they pass up the page.
  part(function screens() {
    var items = all('[data-3d]');
    if (calm || !items.length) return;
    var queued = false, turn = function () {
      queued = false;
      var h = window.innerHeight;
      items.forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.bottom < -80 || r.top > h + 80) return;
        var p = Math.max(-1, Math.min(1, (r.top + r.height / 2 - h / 2) / h));
        el.style.setProperty('--ry', (-12 - p * 22).toFixed(2) + 'deg'); el.style.setProperty('--rx', (4 + p * 10).toFixed(2) + 'deg');
      });
    };
    var ask = function () { if (!queued) { queued = true; requestAnimationFrame(turn); } };
    on(window, 'scroll', ask, { passive: true }); on(window, 'resize', ask); turn();
  });

  // The 3D street. The page is complete without it: a picture shows until (and unless) it is running.
  part(function street() {
    var box = document.querySelector('[data-street]'), canvas = $('street'), pause = $('street-pause');
    if (!box || !canvas) return;
    var only = box.getAttribute('data-only'), buttons = all('[data-view]', box), caps = all('[data-cap]', box);
    var api = null, visible = true, stopped = false, tour = 0, small = matchMedia('(max-width: 820px)');
    var run = function () { if (!api) return; if (visible && !stopped && !document.hidden) api.play(); else api.pause(); };
    var show = function (id) {
      box.classList.toggle('looking', !!id);
      buttons.forEach(function (b) { if (b.classList.contains('tab')) b.setAttribute('aria-pressed', String(b.getAttribute('data-view') === id)); });
      caps.forEach(function (c) { c.hidden = c.getAttribute('data-cap') !== id; });
      if (api) api.focus(id || null);
    };
    var endTour = function () { clearInterval(tour); tour = 0; };
    var go = function (id) {
      endTour();
      if (!api) { var c = document.querySelector('[data-cap="' + id + '"] a'); if (c) location.href = c.href; return; } // no 3D: the button is a plain link
      if (small.matches && id && box.querySelector('.tab[data-view="' + id + '"]').getAttribute('aria-pressed') === 'true') { location.href = document.querySelector('[data-cap="' + id + '"] a').href; return; }
      show(id);
    };
    buttons.forEach(function (b) { on(b, 'click', function () { go(b.getAttribute('data-view')); if (!b.getAttribute('data-view')) { var h = box.querySelector('.tab'); if (h) h.focus({ preventScroll: true }); } }); });
    on(document, 'keydown', function (e) { if (e.key === 'Escape' && box.classList.contains('looking')) go(''); });

    var save = navigator.connection && navigator.connection.saveData;
    if (calm || save || !window.WebGLRenderingContext) return;
    var start = function () {
      import('/assets/street-1.js').then(function (m) {
        return m.startStreet(canvas, { onPick: only ? null : go, onLost: function () { box.classList.remove('live'); }, onReady: function () { box.classList.add('live'); } });
      }).then(function (a) {
        api = a;
        if (only) { api.snap(only); }
        else if (small.matches) { var order = ['dorm', 'pg', 'retail', 'fbos'], i = -1; tour = setInterval(function () { if (!stopped && visible && !document.hidden) { i = (i + 1) % 4; show(order[i]); } }, 4500); }
        pause.hidden = false;
        on(pause, 'click', function () { stopped = !stopped; if (stopped) endTour(); pause.textContent = stopped ? 'Play animation' : 'Pause animation'; pause.setAttribute('aria-pressed', String(stopped)); run(); });
        on(document, 'visibilitychange', run);
        if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visible = es[es.length - 1].isIntersecting; run(); }).observe(canvas);
        on(window, 'scroll', function () { api.setScroll(Math.max(0, Math.min(1, window.scrollY / 700))); }, { passive: true });
        run();
      }).catch(function () { box.classList.remove('live'); }); // no WebGL, slow driver, blocked file: keep the picture
    };
    var idle = function () { if (window.requestIdleCallback) requestIdleCallback(start, { timeout: 1500 }); else setTimeout(start, 200); };
    if (document.readyState === 'complete') idle(); else on(window, 'load', idle);
  });
})();
