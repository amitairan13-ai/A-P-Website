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
      if (bad) { err.textContent = bad[1]; bad[0].setAttribute('aria-invalid', 'true'); bad[0].setAttribute('aria-describedby', 'contact-err'); bad[0].focus(); if (!calm) { bad[0].classList.remove('shake'); void bad[0].offsetWidth; bad[0].classList.add('shake'); } return; }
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

  // The 3D street. The page is complete without it: a picture shows until (and unless) it is running.
  part(function street() {
    var box = document.querySelector('[data-street]'), canvas = $('street'), pause = $('street-pause');
    if (!box || !canvas) return;
    var only = box.getAttribute('data-only'), tabs = all('[data-stop]', box), caps = all('[data-cap]', box);
    var save = navigator.connection && navigator.connection.saveData;
    var able = !calm && !save && (function () { try { return !!document.createElement('canvas').getContext('webgl2'); } catch (_) { return false; } })();
    if (!able) { box.classList.add('flat'); return; } // no long scroll, and the product cards stay ordinary links
    var api = null, visible = true, stopped = false, stops = tabs.length, now = -1, queued = false;
    var run = function () { if (!api) return; if (visible && !stopped && !document.hidden) api.play(); else api.pause(); };
    var length = function () { return Math.max(1, box.offsetHeight - window.innerHeight + 69); };
    var top = function () { return box.getBoundingClientRect().top + window.scrollY - 69; };
    var move = function () {
      queued = false;
      var p = Math.max(0, Math.min(1, (window.scrollY - top()) / length())), at = p * stops, stop = Math.round(at);
      tabs.forEach(function (t, k) { t.lastElementChild.style.transform = 'scaleX(' + Math.max(0, Math.min(1, at - k)).toFixed(3) + ')'; });
      if (stop !== now) {
        now = stop;
        box.classList.toggle('looking', stop > 0);
        caps.forEach(function (c) { c.classList.toggle('on', +c.getAttribute('data-cap') === stop); });
        tabs.forEach(function (t) { if (+t.getAttribute('data-stop') === stop) t.setAttribute('aria-current', 'true'); else t.removeAttribute('aria-current'); });
      }
      if (api) api.travel(p);
    };
    var go = function (k) { window.scrollTo({ top: top() + length() * k / stops, behavior: 'smooth' }); };
    if (!only) {
      on(window, 'scroll', function () { if (!queued) { queued = true; requestAnimationFrame(move); } }, { passive: true });
      on(window, 'resize', move);
      tabs.forEach(function (t) { on(t, 'click', function (e) { if (e.metaKey || e.ctrlKey || e.shiftKey) return; var k = +t.getAttribute('data-stop'); if (k === now) return; e.preventDefault(); go(k); }); }); // first tap visits the building, second opens its page
      move();
    }
    var start = function () {
      import('/assets/street-2.js').then(function (m) {
        return m.startStreet(canvas, { onPick: only ? null : function (id) { tabs.forEach(function (t) { if (t.classList.contains('t-' + id)) go(+t.getAttribute('data-stop')); }); }, onLost: function () { box.classList.remove('live'); }, onReady: function () { box.classList.add('live'); } });
      }).then(function (a) {
        api = a;
        if (only) api.snap(only); else move();
        pause.hidden = false;
        on(pause, 'click', function () { stopped = !stopped; pause.textContent = stopped ? 'Play animation' : 'Pause animation'; pause.setAttribute('aria-pressed', String(stopped)); run(); });
        on(document, 'visibilitychange', run);
        // Stop drawing 3D once most of it has scrolled away, so the sections below get the whole phone to themselves.
        if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visible = es[es.length - 1].intersectionRatio > 0.12; run(); }, { threshold: [0, 0.12, 0.2] }).observe(canvas);
        run();
      }).catch(function () { box.classList.remove('live'); }); // slow driver or blocked file: keep the picture
    };
    var idle = function () { if (window.requestIdleCallback) requestIdleCallback(start, { timeout: 1500 }); else setTimeout(start, 200); };
    if (document.readyState === 'complete') idle(); else on(window, 'load', idle);
  });
})();
