"""Builds the A&P Infotech website. Usage, from the repo root: python3 source/build.py website
Everything shared (header, footer, email, links) lives here once; every page is written from it."""
import json, os, sys
OUT = sys.argv[1]
SITE = 'https://www.apinfotechsolution.com'
EMAIL = 'company@apinfotechsolution.com'
INSTA = 'https://www.instagram.com/apinfotechsolution/'
APK_URL = 'https://github.com/amitairan13-ai/dormbook-app/releases/download/android-latest/DormBook.apk'
DESKTOP_URL = 'https://github.com/amitairan13-ai/dormbook-app/releases/download/desktop-latest/DormBook-Setup.exe'
DORM_URL = 'https://dormbook-5gcj.onrender.com/'
PG_URL = 'https://apka-pg-prod-production.up.railway.app/'
RETAIL_URL = 'https://retail-book-production.up.railway.app/'
CO = 'A&amp;P Infotech Solutions Pvt. Ltd.'
PG = '<span lang="hi" class="hi">आपका</span> PG'
MAIL = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'

HEADER = f'''  <a class="skip" href="#main">Skip to content</a>
  <header class="nav">
    <div class="wrap nav-inner">
      <a class="brand" href="/" aria-label="A&amp;P Infotech, home"><img src="/assets/logo.webp" alt="A&amp;P Infotech Private Limited" width="135" height="47"></a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav-links" aria-label="Open menu"><span></span><span></span><span></span></button>
      <nav id="nav-links" class="nav-links" aria-label="Main">
        <a href="/dormbook.html">DormBook</a>
        <a href="/apka-pg.html">{PG}</a>
        <a href="/retail-book.html">Retail Book</a>
        <a href="/fbos.html">FBOS</a>
        <a href="/#about">About</a>
        <a href="/#contact" class="btn btn-sm">Book a free demo</a>
      </nav>
    </div>
  </header>
'''
FOOTER = f'''  <footer class="foot">
    <div class="wrap">
      <div class="foot-top">
        <div class="foot-brand">
          <img src="/assets/logo-dark.webp" alt="A&amp;P Infotech Private Limited" width="152" height="37" loading="lazy">
          <p>Billing and management software for hostels, PGs and shops across India.</p>
          <p>{MAIL}<br><a href="{INSTA}" rel="noopener">Instagram: @apinfotechsolution</a></p>
        </div>
        <div class="foot-cols">
          <div><h2>Products</h2><a href="/dormbook.html">DormBook</a><a href="/apka-pg.html">{PG}</a><a href="/retail-book.html">Retail Book</a><a href="/fbos.html">FBOS (coming soon)</a></div>
          <div><h2>Company</h2><a href="/#about">About</a><a href="/#contact">Contact</a></div>
          <div><h2>Legal</h2><a href="/privacy.html">Privacy policy</a><a href="/terms.html">Terms of service</a><a href="/refund.html">Refund policy</a></div>
        </div>
      </div>
      <p class="foot-bottom">© <span data-year>2026</span> {CO} Made in India.</p>
    </div>
  </footer>
'''

def page(fname, title, desc, body, scripts=('main.js',), noindex=False, head=''):
    url = SITE + '/' + ('' if fname == 'index.html' else fname)
    tags = '  <meta name="robots" content="noindex">\n' if noindex else f'''  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="A&amp;P Infotech Solutions">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/assets/share.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
'''
    js = ''.join(f'  <script src="/{x}" defer></script>\n' for x in scripts)
    html = f'''<!doctype html>
<!-- Written by source/build.py. Change that file, then run: python3 source/build.py website -->
<html lang="en-IN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="theme-color" content="#ffffff">
{tags}{head}  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="/assets/jakarta.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/styles.css">
  <script src="/clock.js"></script>
</head>
<body>
{HEADER}
  <main id="main">
{body}
  </main>

{FOOTER}
{js}</body>
</html>
'''
    with open(os.path.join(OUT, fname), 'w', encoding='utf-8') as f: f.write(html)

def ext(url, label, cls='btn'): return f'<a class="{cls}" href="{url}" target="_blank" rel="noopener">{label}</a>'
def img(name, alt, cls='', eager=False, widths=(640, 1280), box=(1280, 800), sizes='(max-width: 820px) 92vw, 640px'):
    """AVIF first, WebP for older browsers. width/height keep the space reserved, so nothing jumps."""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    sets = {k: ', '.join(f'/assets/shots/{name}-{w}.{k} {w}w' for w in widths) for k in ('avif', 'webp')}
    return (f'<picture><source type="image/avif" srcset="{sets["avif"]}" sizes="{sizes}">'
            f'<img class="{cls}" src="/assets/shots/{name}-{widths[0]}.webp" srcset="{sets["webp"]}" sizes="{sizes}" alt="{alt}" width="{box[0]}" height="{box[1]}" {load} decoding="async"></picture>')
def devices(big, big_alt, small, small_alt, eager=False):
    return f'''<div class="stage"><div class="rig">
            {img(big, big_alt, 'dev laptop', eager)}
            {img(small, small_alt, 'dev phone', eager, (240, 420), (585, 1266), '(max-width: 820px) 26vw, 160px')}
          </div></div>'''
def ticks(items): return '<ul class="ticks">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
def groups(gs): return '<div class="groups">' + ''.join(f'<div><h3>{t}</h3>{ticks(i)}</div>' for t, i in gs) + '</div>'

DORM_SHOT = ('dormbook-today', 'DormBook on a computer: 83% of beds full, today’s cash and online collection, and pending dues', 'dormbook-phone', 'The same DormBook screen on a phone')
PG_SHOT = ('apka-pg-beds', 'Apka PG bed map on a computer: rooms, sharing type, rent per bed and who is in each bed', 'apka-pg-phone', 'Apka PG home screen on a phone with beds occupied, rent collected and dues')
RB_SHOT = ('retail-billing', 'Retail Book billing screen: a saree, a kurta and a shirt scanned, with GST and the total to pay', 'retail-phone', 'Retail Book billing on a phone')

# ── home ──────────────────────────────────────────────────────────────────
def row(cls, pid, title, who, text, facts, shot, links):
    return f'''    <section class="prod {cls}" id="{pid}">
      <div class="wrap prod-in">
        <div class="prod-copy">
          <h2>{title}</h2>
          <p class="who">{who}</p>
          <p>{text}</p>
          {ticks(facts)}
          <div class="actions">{links}</div>
        </div>
        {devices(*shot)}
      </div>
    </section>
'''
CARDS = [('dorm', 'DormBook', 'Dormitories and short-stay hostels', '/dormbook.html', 'See DormBook'),
         ('pg', PG, 'PGs and hostels with monthly rent', '/apka-pg.html', 'See Apka PG'),
         ('retail', 'Retail Book', 'Clothing and textile shops', '/retail-book.html', 'See Retail Book'),
         ('fbos', 'FBOS', 'Cafés and restaurants, coming soon', '/fbos.html', 'About FBOS')]
SEEN = {'wide': 'A street with a café, a clothing shop, a PG and a dormitory', 'dorm': 'The DormBook dormitory, with bunk beds in the windows and a reception desk below', 'pg': 'The Apka PG house in red brick, with balconies and plants', 'shop': 'The Retail Book clothing shop, with dresses in the window under a striped awning', 'cafe': 'The FBOS café with its shutter half down and a board that says coming soon'}
def pic(view, when, cls='', alt=''):
    """One photo of the street. Upright screens get their own crop. The one for the other time of day is never downloaded."""
    n, p = f'/assets/street/{view}-{when}', '(max-aspect-ratio: 1/1)'
    w, h = (1920, 1200) if view == 'wide' else (1680, 1100)
    kind = 'day' if when == 'day' else 'night'
    return (f'<picture class="by-{kind} {cls}"><source media="{p}" type="image/avif" srcset="{n}-p.avif"><source media="{p}" srcset="{n}-p.webp"><source type="image/avif" srcset="{n}-l.avif">'
            f'<img src="{n}-l.webp" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async"></picture>')
def street(view): return pic(view, 'night', alt=SEEN[view] + ', at night with the lights on') + pic(view, 'day', alt=SEEN[view] + ', in daylight')
SWITCH = '<button type="button" class="sky" id="sky" hidden></button>'
tabs = ''.join(f'<a class="tab t-{i}" href="{u}" data-stop="{k}"><b>{n}</b><span>{w}</span><i></i></a>' for k, (i, n, w, u, l) in enumerate(CARDS, 1))
caps = ''.join(f'<div class="cap" data-cap="{k}"><h2>{n}</h2><p>{w}.</p><a class="btn" href="{u}">{l}</a></div>' for k, (i, n, w, u, l) in enumerate(CARDS, 1))
FORM = f'''    <section id="contact" class="section">
      <div class="wrap contact-grid">
        <div>
          <h2>See it working with your own beds, bills or stock</h2>
          <p class="body-lg">Tell us what you run. We will get back to you within one working day to fix a time for a free demo.</p>
          <p class="body-lg">Email {MAIL}<br>Instagram <a href="{INSTA}" target="_blank" rel="noopener">@apinfotechsolution</a></p>
        </div>
        <form class="form-card" id="contact-form" novalidate>
          <div class="row2">
            <div><label for="c-name">Full name</label><input id="c-name" name="name" type="text" autocomplete="name" maxlength="100" required></div>
            <div><label for="c-mobile">Mobile number</label><input id="c-mobile" name="mobile" type="tel" inputmode="tel" autocomplete="tel" maxlength="16" required></div>
          </div>
          <label for="c-biz">Business name (optional)</label>
          <input id="c-biz" name="business" type="text" autocomplete="organization" maxlength="120">
          <label for="c-product">Product</label>
          <select id="c-product" name="product">
            <option value="DormBook">DormBook, for dormitories</option>
            <option value="Apka PG">Apka PG, for monthly PGs</option>
            <option value="Retail Book">Retail Book, for clothing shops</option>
            <option value="FBOS">FBOS, tell me when it launches</option>
          </select>
          <label for="c-msg">Message (optional)</label>
          <textarea id="c-msg" name="message" rows="3" maxlength="1200"></textarea>
          <p class="err" id="contact-err" role="alert" hidden></p>
          <button class="btn btn-block" type="submit">Write the email</button>
          <div id="contact-ok" class="sent" role="status" hidden>
            <p>Your email app should now be open with the message ready. Press send there to reach us.</p>
            <p>Nothing opened? <button type="button" class="link" id="copy-msg">Copy the message</button> and send it to {MAIL}.</p>
          </div>
        </form>
      </div>
    </section>
'''
ORG = {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'A&P Infotech Solutions Pvt. Ltd.', 'url': SITE + '/', 'logo': SITE + '/assets/logo.png', 'email': EMAIL, 'sameAs': [INSTA]}

page('index.html', 'A&amp;P Infotech Solutions: software for hostels, PGs and shops in India',
 'DormBook for dormitories, Apka PG for monthly PGs, Retail Book for clothing shops. FBOS for cafés is coming soon. Made in India by A&amp;P Infotech.',
 f'''    <section class="tour" data-street>
      <div class="hero">
        <div class="views">
          <div class="view on" data-view="0">{pic('wide', 'dark')}{pic('wide', 'night', 'lamps', SEEN['wide'] + ', at night with the lights on')}{pic('wide', 'day', alt=SEEN['wide'] + ', in daylight')}</div>
          {''.join(f'<div class="view near" data-view="{k}">{street(v)}</div>' for k, v in enumerate(('dorm', 'pg', 'shop', 'cafe'), 1))}
        </div>
        <div class="wrap hero-copy">
          <div class="hero-main">
            <h1>Software for the businesses on your street</h1>
            <p class="lead">Billing, beds, rent and stock, run from one phone or computer. Made in India for dormitories, PGs and shops.</p>
            <div class="actions"><a class="btn" href="#contact">Book a free demo</a><a class="btn btn-light" href="#products">See the products</a></div>
          </div>
          {caps}
        </div>
        <nav class="hero-bar wrap" aria-label="Products">{tabs}</nav>
        {SWITCH}
      </div>
    </section>

    <div id="products"></div>
''' + row('p-dorm', 'dormbook', 'DormBook', 'For dormitories and short-stay hostels', 'Guests stay a night or a week and beds change every day. DormBook shows which bed is free, who has paid and what the cash drawer should hold.',
  ['Check in a guest with their ID proof and a bed', 'Take cash or UPI and give a GST bill or receipt', 'Give each staff member a login with only the permissions they need', 'Send the day-end report on WhatsApp'], DORM_SHOT,
  '<a class="btn" href="/dormbook.html">See DormBook</a>' + ext(DORM_URL, 'Open the app', 'btn btn-light'))
 + row('p-pg flip', 'apka-pg', PG, 'For PGs and hostels with monthly rent', 'Rent, electricity, notice and deposits for tenants who stay for months. If you own five PGs, one login shows all five.',
  ['See every room, its sharing type and rent on one bed map', 'Make the whole month’s bills together, electricity readings included', 'See who owes money and remind them on WhatsApp', 'Settle a move-out with the deposit refund worked out for you'], PG_SHOT,
  '<a class="btn" href="/apka-pg.html">See Apka PG</a>' + ext(PG_URL, 'Open the app', 'btn btn-light'))
 + row('p-retail', 'retail-book', 'Retail Book', 'For clothing and textile shops', 'Scan the barcode and the GST bill is ready. Stock, udhaar and supplier bills stay in step with every sale.',
  ['Bill sarees, ready-made sizes and fabric by the metre', 'Keep billing when the internet drops, then sync', 'Track udhaar in a khata for each customer', 'Handle returns, exchanges and credit notes'], RB_SHOT,
  '<a class="btn" href="/retail-book.html">See Retail Book</a>' + ext(RETAIL_URL, 'Open the app', 'btn btn-light'))
 + f'''    <section class="soon" id="fbos">
      <div class="wrap soon-in">
        <div><h2>FBOS is coming soon</h2><p class="body-lg">Billing, kitchen stock and recipe costing for cafés, bakeries and restaurants. We are still building it.</p></div>
        <a class="btn" href="#contact" data-product="FBOS">Tell me when it launches</a>
      </div>
    </section>

    <section id="about" class="section">
      <div class="wrap about">
        <div>
          <h2>One company, one product for each kind of business</h2>
          <p class="body-lg">{CO} is an Indian software company. A dormitory, a PG and a saree shop do not work the same way, so we don’t sell them the same app.</p>
        </div>
        <dl class="rules-list">
          <div><dt>Money is counted in whole paise</dt><dd>Bills, dues and refunds add up exactly, with no rounding drift.</dd></div>
          <div><dt>Your data stays yours</dt><dd>Each business is kept separate. One owner can never open another owner’s records.</dd></div>
          <div><dt>Staff see only their work</dt><dd>You choose what a manager, caretaker or cashier can open.</dd></div>
          <div><dt>Phone or computer</dt><dd>The same account works on both, so the owner can check in from anywhere.</dd></div>
        </dl>
      </div>
    </section>

''' + FORM, head=f'  <script type="application/ld+json">{json.dumps(ORG, ensure_ascii=False)}</script>\n')

# ── product pages ─────────────────────────────────────────────────────────
def scene_top(cls, view, title, who, lead, actions):
    return f'''    <section class="page-hero {cls}">
      <div class="views"><div class="view on">{street(view)}</div></div>
      <div class="wrap"><div class="page-card"><h1>{title}</h1><p class="who">{who}</p><p>{lead}</p><div class="actions">{actions}</div></div></div>
      {SWITCH}
    </section>
'''
def hero(cls, view, title, who, lead, actions, shot):
    return scene_top(cls, view, title, who, lead, actions) + f'''    <section class="section show"><div class="wrap">{devices(*shot)}</div></section>
'''
def closing(text, product): return f'''    <section class="section closing"><div class="wrap soon-in"><h2>{text}</h2><a class="btn" href="/?product={product.replace(' ', '%20')}#contact">Book a free demo</a></div></section>
'''
def screen(src, alt, title, text): return f'''    <section class="section tint"><div class="wrap split"><div><h2>{title}</h2><p class="body-lg">{text}</p></div>{img(src, alt, 'screen')}</div></section>
'''
page('dormbook.html', 'DormBook: dormitory and hostel management software | A&amp;P Infotech',
 'Run a dormitory or short-stay hostel from one screen: beds, guests, payments and staff. Free for 30 days. Windows, Android and web.',
 hero('p-dorm', 'dorm', 'DormBook', 'For dormitories and short-stay hostels', 'Beds, guests, payments and staff on one screen. Know what is free, who has paid and what the cash drawer should hold.', '<a class="btn" href="#download">Get DormBook</a><a class="btn btn-light" href="#pricing">See pricing</a>', DORM_SHOT)
 + f'''    <section id="download" class="section">
      <div class="wrap">
        <h2>Use DormBook on any device</h2>
        <p class="body-lg">One account everywhere: what you save on the computer shows up on the phone straight away.</p>
        <div class="dl-grid">
          <div class="dl-card"><h3>Windows</h3><p>For the front desk computer. Windows 10 or 11.</p><a class="btn btn-block" href="{DESKTOP_URL}" rel="noopener">Download for Windows</a><p class="fine">If Windows shows “Windows protected your PC”, click <b>More info</b>, then <b>Run anyway</b>.</p></div>
          <div class="dl-card"><h3>Android</h3><p>For owners and staff on the go. Android 7 or newer.</p><a class="btn btn-block" href="{APK_URL}" rel="noopener">Download for Android</a><p class="fine">Open the downloaded file and allow “Install unknown apps” for your browser when asked.</p></div>
          <div class="dl-card"><h3>Web browser</h3><p>Nothing to install. Works on any computer, Mac, tablet or phone.</p>{ext(DORM_URL, 'Open DormBook', 'btn btn-light btn-block')}<p class="fine">Sign in with the same account as in the app.</p></div>
        </div>
      </div>
    </section>
''' + screen('dormbook-checkin', 'DormBook check-in form with guest name, ID proof, bed, dates and rate', 'Check-in in one form', 'Guest, ID proof, bed, dates and rate, top to bottom. The free beds are already in the list with their price.')
 + '''    <section id="pricing" class="section">
      <div class="wrap price">
        <div><h2>Free for 30 days</h2><p class="body-lg">Create your account and use every feature with your own beds and guests. When the 30 days end, ask us for the price for your property.</p></div>
        <div class="actions"><a class="btn" href="''' + DORM_URL + '''" target="_blank" rel="noopener">Start the free trial</a><a class="btn btn-light" href="/?product=DormBook#contact">Ask for the price</a></div>
      </div>
    </section>
''' + closing('See DormBook with your own floors and beds', 'DormBook'))

page('apka-pg.html', 'Apka PG (आपका PG): PG and hostel rent management | A&amp;P Infotech',
 'Monthly rent, electricity, deposits, notice and move-out for PG owners in India. Manage one PG or several from a phone or computer.',
 hero('p-pg', 'pg', PG, 'For PGs and hostels with monthly rent', 'Rooms, rent, electricity, deposits and move-outs in one place. Run one PG or several from the same login.', ext(PG_URL + 'signup', 'Create your account') + '<a class="btn btn-light" href="/?product=Apka%20PG#contact">Book a free demo</a>', PG_SHOT)
 + '    <section class="section"><div class="wrap"><h2>From the first deposit to the last refund</h2>' + groups([
  ('Rooms and tenants', ['Bed map by floor, with AC, sharing, bathroom and balcony', 'Add a tenant in four steps, with private ID photos', 'Shift beds, or book a bed for a future move-in', 'Bring your old tenant list in from Excel']),
  ('Rent and bills', ['Preview, then make the whole month’s bills together', 'Meter readings for each room, split between tenants', 'Numbered receipts to print or share on WhatsApp', 'Late fees and grace days set by you']),
  ('Dues and daily work', ['Oldest dues first, with a WhatsApp reminder', 'Complaints from open to resolved', 'Visitors, notices and expenses', 'Profit and loss for each PG']),
  ('Notice and move-out', ['Notice period and lock-in checked before you save', 'Dues taken from the deposit first', 'Refund worked out to the last day', 'A printable statement for the tenant'])]) + '</div></section>\n'
 + screen('apka-pg-dues', 'Apka PG dues list showing tenants, amounts, days late and WhatsApp reminder buttons', 'Know who owes what, today', 'The dues list shows the amount, the bed and how many days late. Collect the money or send a reminder from the same row.')
 + closing('See Apka PG with your own rooms and rent', 'Apka PG'))

page('retail-book.html', 'Retail Book: billing and GST software for clothing shops | A&amp;P Infotech',
 'Barcode billing, GST invoices, stock, khata and supplier purchases for clothing and textile shops in India. Works offline.',
 hero('p-retail', 'shop', 'Retail Book', 'For clothing and textile shops', 'Scan, bill, print. GST, stock and udhaar are done by the time the customer picks up the bag.', ext(RETAIL_URL + 'signup', 'Create your shop') + '<a class="btn btn-light" href="/?product=Retail%20Book#contact">Book a free demo</a>', RB_SHOT)
 + '    <section class="section"><div class="wrap"><h2>From the supplier’s bill to the customer’s bag</h2>' + groups([
  ('Billing', ['Barcode billing for pieces and metres', 'Cash, UPI, card, split payment or udhaar', 'A4 invoice or 80 mm receipt, or send it on WhatsApp', 'Hold a bill and serve the next customer']),
  ('Purchase and stock', ['Enter the supplier’s bill, then add it to stock', 'Barcode labels made and printed for you', 'Sizes, colours and HSN codes on every item', 'Low-stock and unsold-stock lists']),
  ('Money', ['A khata for every customer who buys on udhaar', 'What you owe each supplier', 'Returns, exchanges and credit notes', 'GST summary by rate and HSN for your CA']),
  ('Control', ['Separate logins for owner, manager and cashier', 'A limit on the discount a cashier can give', 'Keeps billing without internet', 'Works on a PC, tablet or phone'])]) + '</div></section>\n'
 + screen('retail-invoice', 'A GST tax invoice made in Retail Book for a kurta and a shirt', 'A proper GST invoice every time', 'HSN, pieces, metres, discount and tax are filled in from the item. Print it or send it on WhatsApp.')
 + closing('See Retail Book with your own items', 'Retail Book'))

page('fbos.html', 'FBOS: café and restaurant billing, coming soon | A&amp;P Infotech',
 'FBOS is billing, stock and recipe costing software for cafés, bakeries and restaurants. It is coming soon from A&amp;P Infotech.',
 f'''{scene_top('p-fbos', 'cafe', 'FBOS is coming soon', 'For cafés, bakeries and restaurants', 'Billing at the counter, stock in the kitchen and the real cost of every plate, in one app that keeps working when the internet doesn’t. We are still building it.', '<a class="btn" href="/?product=FBOS#contact">Tell me when it launches</a><a class="btn btn-light" href="/#products">See what is live today</a>')}    <section class="section"><div class="wrap"><h2>What we are building</h2>''' + groups([
  ('Counter', ['Fast billing with GST', 'Tables, takeaway and delivery', 'UPI QR for the exact bill amount']),
  ('Kitchen', ['Recipes that know what one plate costs', 'Stock that goes down with every sale', 'Low-stock warnings before the rush'])]) + '</div></section>\n')

for fname, name in [('privacy.html', 'Privacy policy'), ('terms.html', 'Terms of service'), ('refund.html', 'Refund policy')]:
    page(fname, f'{name} | A&amp;P Infotech', f'{name} of {CO}', f'''    <section class="section"><div class="wrap prose"><h1>{name}</h1>
      <p class="body-lg">Our {name.lower()} is being finalised and will be published on this page.</p>
      <p class="body-lg">Until then, if you have any question about it, write to us at {MAIL}.</p>
      <a class="btn" href="/">Go to the home page</a></div></section>''', noindex=True)
page('404.html', 'Page not found | A&amp;P Infotech', 'Page not found.', '''    <section class="section"><div class="wrap prose"><h1>This page doesn’t exist</h1>
      <p class="body-lg">The link may be old or mistyped.</p><a class="btn" href="/">Go to the home page</a></div></section>''', noindex=True)

pages = ['', 'dormbook.html', 'apka-pg.html', 'retail-book.html', 'fbos.html']
with open(os.path.join(OUT, 'sitemap.xml'), 'w') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE}/{p}</loc></url>\n' for p in pages) + '</urlset>\n')
with open(os.path.join(OUT, 'robots.txt'), 'w') as f: f.write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
print('built', OUT)
