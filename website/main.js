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

  // The street follows the visitor's own clock: daylight from 6 am to 6 pm, lights on after that. clock.js sets it before the page shows.
  part(function sky() {
    var root = document.documentElement, button = $('sky'), busy = false;
    if (!button) return;
    var isDay = function () { return root.classList.contains('day'); };
    var label = function () { button.textContent = isDay() ? 'See it at night' : 'See it by day'; };
    var flip = function (day) {
      if (busy || day === isDay()) return;
      busy = true;
      root.classList.add('both'); // lets the browser fetch the other set
      var waiting = all('.view.on .by-' + (day ? 'day' : 'night') + ' img').map(function (i) { i.loading = 'eager'; return i.decode ? i.decode().catch(function () {}) : null; });
      var done = false, go = function () {
        if (done) return; done = true;
        root.classList.toggle('day', day); root.classList.toggle('night', !day); label();
        setTimeout(function () { root.classList.remove('both'); busy = false; }, calm ? 0 : 1500);
      };
      Promise.all(waiting).then(go, go);
      setTimeout(go, 5000); // a slow connection never locks the button
    };
    label(); button.hidden = false;
    on(button, 'click', function () { var day = !isDay(); try { sessionStorage.setItem('street', day ? 'day' : 'night'); } catch (_) { /* private window: it just isn't remembered */ } flip(day); });
    setInterval(function () { var chosen = null; try { chosen = sessionStorage.getItem('street'); } catch (_) { chosen = null; } if (!chosen && !document.hidden) flip(window.streetIsDay()); }, 60000);
  });

  // The lights come on once the night picture has arrived.
  part(function lamps() {
    all('.lamps img').forEach(function (i) {
      var lit = function () { setTimeout(function () { i.parentNode.classList.add('lit'); }, 450); };
      if (i.complete && i.naturalWidth) lit(); else { on(i, 'load', lit); on(i, 'error', lit); }
    });
  });

  // Scrolling the home page walks down the street, one building at a time. Without this the page is still complete.
  part(function tour() {
    var box = document.querySelector('[data-street]');
    if (!box) return;
    var tabs = all('[data-stop]', box), caps = all('[data-cap]', box), views = all('[data-view]', box);
    if (calm || (navigator.connection && navigator.connection.saveData)) { box.classList.add('flat'); return; } // no long scroll; the cards stay ordinary links
    var stops = tabs.length, now = -1, queued = false;
    var length = function () { return Math.max(1, box.offsetHeight - window.innerHeight + 69); };
    var top = function () { return box.getBoundingClientRect().top + window.scrollY - 69; };
    var move = function () {
      queued = false;
      var at = Math.max(0, Math.min(1, (window.scrollY - top()) / length())) * stops, stop = Math.round(at);
      tabs.forEach(function (t, k) { t.lastElementChild.style.transform = 'scaleX(' + Math.max(0, Math.min(1, at - k)).toFixed(3) + ')'; });
      if (stop === now) return;
      now = stop;
      box.classList.toggle('looking', stop > 0);
      views.forEach(function (v) { var k = +v.getAttribute('data-view'); v.classList.toggle('on', k === stop); v.classList.toggle('past', k < stop); });
      caps.forEach(function (c) { c.classList.toggle('on', +c.getAttribute('data-cap') === stop); });
      tabs.forEach(function (t) { if (+t.getAttribute('data-stop') === stop) t.setAttribute('aria-current', 'true'); else t.removeAttribute('aria-current'); });
    };
    on(window, 'scroll', function () { if (!queued) { queued = true; requestAnimationFrame(move); } }, { passive: true });
    on(window, 'resize', move);
    tabs.forEach(function (t) { on(t, 'click', function (e) { if (e.metaKey || e.ctrlKey || e.shiftKey) return; var k = +t.getAttribute('data-stop'); if (k === now) return; e.preventDefault(); window.scrollTo({ top: top() + length() * k / stops, behavior: 'smooth' }); }); }); // first tap visits the building, second opens its page
    move();
    var near = function () { box.classList.add('ready'); }; // the close-ups load after the first picture is up
    if (document.readyState === 'complete') near(); else on(window, 'load', near);
  });
})();
