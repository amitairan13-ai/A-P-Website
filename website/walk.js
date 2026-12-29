// The home page: walk from the headquarters into the lobby and the four shops. Finished pictures only, no live 3D.
{
const $ = (id) => document.getElementById(id), root = document.documentElement, body = document.body, world = $('world'), panel = $('panel'), doors = $('doors');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const DEMO = (p) => '/contact.html?product=' + encodeURIComponent(p) + '#contact', TITLE = document.title;
const places = {
  outside: { pic: 'hq', h: 'Software for the businesses that keep India running', p: 'DormBook, आपका PG and Retail Book are open. FBOS is coming soon.', to: [['Enter the building', '#lobby', 1]], small: [['About and contact', '/contact.html'], ['Privacy', '/privacy.html'], ['Terms', '/terms.html'], ['Refunds', '/refund.html']] },
  lobby: { pic: 'lobby', h: 'Which one is yours?', p: 'Pick a shop to walk in.', back: ['Go outside', '#outside'], from: 'outside' },
  dormbook: { pic: 'dorm', tv: 'dormbook-today', name: 'DormBook', who: 'For dormitories and short-stay hostels', p: 'See which bed is free, who has paid and what the cash drawer should hold.', list: ['Check in a guest with their ID proof and a bed', 'Take cash or UPI and give a GST bill or receipt', 'Send the day-end report on WhatsApp'], note: 'Free for 30 days', to: [['Open DormBook', 'https://dormbook-5gcj.onrender.com/', 1], ['See details and downloads', '/dormbook.html'], ['Book a free demo', DEMO('DormBook')]], accent: '#0b6d73' },
  'apka-pg': { pic: 'pg', tv: 'apka-pg-beds', name: 'आपका PG', who: 'For PGs and hostels with monthly rent', p: 'Rooms, rent, electricity, deposits and move-outs, for one PG or several.', list: ['See every room and bed on one map', 'Make the whole month’s bills together', 'Remind tenants about dues on WhatsApp'], to: [['Open आपका PG', 'https://apka-pg-prod-production.up.railway.app/', 1], ['See all details', '/apka-pg.html'], ['Book a free demo', DEMO('Apka PG')]], accent: '#b3122b' },
  'retail-book': { pic: 'shop', tv: 'retail-billing', name: 'Retail Book', who: 'For clothing and textile shops', p: 'Scan the barcode and the GST bill is ready. Stock and udhaar stay in step.', list: ['Bill sarees, sizes and fabric by the metre', 'Keep billing when the internet drops', 'A khata for each customer'], to: [['Open Retail Book', 'https://retail-book-production.up.railway.app/', 1], ['See all details', '/retail-book.html'], ['Book a free demo', DEMO('Retail Book')]], accent: '#2b3a8c' },
  fbos: { pic: 'cafe', name: 'FBOS', who: 'For cafés, bakeries and restaurants', p: 'Billing, kitchen stock and recipe costing in one app. We are still building it.', list: [], to: [['Tell me when it opens', DEMO('FBOS'), 1], ['What we are building', '/fbos.html']], accent: '#a8440a' } };
const shops = ['dormbook', 'apka-pg', 'retail-book', 'fbos'], names = Object.keys(places);
const el = (t, p, ...k) => { const n = Object.assign(document.createElement(t), p); n.append(...k); return n; };
const upright = () => innerWidth / innerHeight <= 1;
const isDay = () => root.classList.contains('day');
const src = (pic) => `/assets/building/${pic === 'hq' ? 'hq-' + (isDay() ? 'day' : 'night') : pic}-${upright() ? 'p' : 'l'}`;
const photo = (pic) => { const u = src(pic); return el('picture', {}, el('source', { type: 'image/avif', srcset: u + '.avif' }), el('img', { src: u + '.webp', alt: '' })); };
const cache = {}, load = (pic) => { const u = src(pic); return cache[u] ||= new Promise((ok) => { const p = photo(pic), i = p.lastChild; i.onload = () => { cache[u].kept = p; (i.decode ? i.decode() : Promise.resolve()).then(ok, ok); }; i.onerror = () => { delete cache[u]; ok(); }; }); };
let here = null, turn = 0;
function frame(place) { // one full-screen photo, cropped like object-fit: cover, that can carry the shop doors at exact spots
  const f = el('div', { className: 'frame' }); f.dataset.place = place; const s = el('div', { className: 'shot' }); s.append(photo(places[place].pic)); if (places[place].tv) s.append(el('img', { className: 'tv', src: `/assets/shots/${places[place].tv}-1280.webp`, alt: '' })); f.append(s); return f;
}
function say(place) {
  const P = places[place], links = (P.to || []).map(([t, u, main]) => el('a', { className: main ? 'btn' : 'more', href: u, textContent: t }));
  panel.style.setProperty('--accent', P.accent || '#1565f0');
  const kids = P.name ? [el('a', { className: 'back', href: '#lobby', textContent: 'Back to the lobby' }), el('h1', { textContent: P.name }), el('p', { className: 'who', textContent: P.who }), el('p', { textContent: P.p }), ...(P.list.length ? [el('ul', {}, ...P.list.map((x) => el('li', { textContent: x })))] : []), ...(P.note ? [el('p', { className: 'note', textContent: P.note })] : []), el('div', { className: 'acts' }, ...links)]
    : [...(P.back ? [el('a', { className: 'back', href: P.back[1], textContent: P.back[0] })] : []), el('h1', { textContent: P.h }), el('p', { textContent: P.p }), ...(place === 'lobby' ? [el('div', { className: 'quick' }, ...shops.map((n) => el('a', { href: '#' + n, textContent: places[n].name })))] : []), ...(links.length ? [el('div', { className: 'acts' }, ...links)] : []), ...(P.small ? [el('p', { className: 'small' }, ...P.small.map(([t, u]) => el('a', { href: u, textContent: t })))] : [])];
  panel.replaceChildren(...kids);
  doors.replaceChildren(...(place === 'lobby' ? shops.map((s) => el('a', { href: '#' + s, className: 'door d-' + s }, el('span', { textContent: places[s].name + (s === 'fbos' ? ', coming soon' : '') }))) : place === 'outside' ? [el('a', { href: '#lobby', className: 'door d-enter', ariaLabel: 'Enter the building' }, el('span', { textContent: 'Enter the building' }))] : []));
  label();
}
const label = () => { $('sky').textContent = isDay() ? 'See it at night' : 'See it by day'; };
// how the camera moves: forward through a door, or back out of it
const aim = (from, to) => (from === 'outside' ? 'enter' : from === 'lobby' && to !== 'outside' ? to : null);
async function go(place, first) {
  if (place === here) return;
  const from = here, me = ++turn; here = place; body.dataset.place = place;
  document.title = places[place].name ? places[place].name + ' | A&P Infotech' : place === 'lobby' ? 'Our products | A&P Infotech' : TITLE;
  document.querySelectorAll('header [data-place]').forEach((a) => (a.dataset.place === place ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current')));
  panel.classList.add('away'); doors.classList.add('away');
  const old = world.lastElementChild, into = aim(from, place);
  if (old && !calm) { old.classList.add('leave', into ? 'to-' + into : 'to-back'); }
  await Promise.race([Promise.all([load(places[place].pic), new Promise((r) => setTimeout(r, first || calm ? 0 : 620))]), new Promise((r) => setTimeout(r, 6000))]);
  if (me !== turn) return; // the visitor has already moved on
  const f = frame(place); if (!first && !calm) f.classList.add('arrive', into ? 'forward' : 'backward'); world.append(f);
  say(place); requestAnimationFrame(() => requestAnimationFrame(() => { f.classList.add('here'); panel.classList.remove('away'); doors.classList.remove('away'); }));
  setTimeout(() => { if (me === turn) [...world.children].forEach((c) => c !== f && c.remove()); }, 1300);
  if (!first) panel.focus({ preventScroll: true });
  const next = place === 'outside' ? ['lobby'] : place === 'lobby' ? ['dorm', 'pg', 'shop', 'cafe'] : ['lobby']; next.forEach(load);
}
const read = () => { const n = location.hash.slice(1); return names.includes(n) ? n : 'outside'; };
addEventListener('hashchange', () => go(read()));
document.addEventListener('click', (e) => { const a = e.target.closest('a[data-place], a[href^="#"]'); if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return; const n = a.dataset.place || a.hash.slice(1); if (names.includes(n)) { e.preventDefault(); if (location.hash !== '#' + n) location.hash = n; go(n); } });
addEventListener('keydown', (e) => { if (e.key === 'Escape' && here !== 'outside') location.hash = here === 'lobby' ? 'outside' : 'lobby'; });
const flip = async () => { const day = !isDay(); root.classList.toggle('day', day); root.classList.toggle('night', !day); try { sessionStorage.setItem('time', day ? 'day' : 'night'); } catch (_) { /* private window: it just isn't remembered */ } label(); await load('hq'); if (here !== 'outside') return; const f = frame('outside'); f.classList.add('swap'); world.append(f); requestAnimationFrame(() => requestAnimationFrame(() => f.classList.add('here'))); setTimeout(() => { [...world.children].forEach((c) => c !== f && f.isConnected && c.remove()); }, 1400); };
$('sky').addEventListener('click', flip); $('sky').hidden = false;
setInterval(() => { let chosen = null; try { chosen = sessionStorage.getItem('time'); } catch (_) { chosen = null; } if (!chosen && !document.hidden && window.isDaytime() !== isDay()) { flip(); try { sessionStorage.removeItem('time'); } catch (_) { /* nothing was kept */ } } }, 60000);
let was = upright(); addEventListener('resize', () => { if (upright() !== was) { was = upright(); world.replaceChildren(frame(here)); world.lastElementChild.classList.add('here'); } });
const old = location.hash.slice(1); if (['contact', 'about', 'products'].includes(old)) location.replace(old === 'products' ? '#lobby' : '/contact.html' + location.search + '#' + old); // links from before the walk-in site
go(read(), true);
// Looking around: the view leans towards the mouse and glides to a stop. It rests completely when the mouse does.
if (!calm && matchMedia('(hover: hover) and (pointer: fine)').matches) {
  let x = 0, y = 0, tx = 0, ty = 0, busy = false, last = 0;
  const step = (now) => {
    const k = 1 - Math.exp(-Math.min(50, now - last) / 140); last = now; x += (tx - x) * k; y += (ty - y) * k;
    if (Math.abs(tx - x) + Math.abs(ty - y) < 0.002) { x = tx; y = ty; busy = false; }
    world.style.translate = doors.style.translate = `${(-x * 34).toFixed(2)}px ${(-y * 20).toFixed(2)}px`; panel.style.translate = `${(x * 8).toFixed(2)}px ${(y * 5).toFixed(2)}px`;
    if (busy) requestAnimationFrame(step);
  };
  const wake = () => { if (!busy) { busy = true; last = performance.now(); requestAnimationFrame(step); } };
  addEventListener('pointermove', (e) => { if (e.pointerType !== 'mouse') return; tx = (e.clientX / innerWidth) * 2 - 1; ty = (e.clientY / innerHeight) * 2 - 1; wake(); }, { passive: true });
  document.documentElement.addEventListener('mouseleave', () => { tx = ty = 0; wake(); });
}
// The wheel walks: forward goes in (in the lobby, into the shop under the mouse), backward goes out. One step for each turn of the wheel.
let pushed = 0, lastWheel = 0, resting = 0;
addEventListener('wheel', (e) => {
  if (e.ctrlKey || (panel.contains(e.target) && panel.scrollHeight > panel.clientHeight + 1)) return;
  const now = performance.now(), quiet = now - lastWheel > 180; lastWheel = now; if (quiet) pushed = 0;
  if (now < resting) { if (!quiet) resting = Math.max(resting, now + 180); return; } // still the same push
  pushed += e.deltaMode ? e.deltaY * 30 : e.deltaY; if (Math.abs(pushed) < 60) return;
  const inward = pushed > 0; pushed = 0; let to = null;
  if (inward) { if (here === 'outside') to = 'lobby'; else if (here === 'lobby') { const d = document.elementsFromPoint(e.clientX, e.clientY).find((n) => n.classList && n.classList.contains('door')); to = d && d.hash.slice(1); } }
  else to = here === 'outside' ? null : here === 'lobby' ? 'outside' : 'lobby';
  if (to) { resting = now + 1300; location.hash = to; }
}, { passive: true });
}
