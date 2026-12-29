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
})();
