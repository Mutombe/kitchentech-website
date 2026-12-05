"""Static page builder for the Kitchen Tech site.

Pages live in _src/pages/*.html and are written to the project root.
Tokens:
  {{head:Title|Description}}   <head> block
  {{header:page}}              sprite + preloader + header + drawer (page = home|about|services|projects|contact)
  {{footer}}                   footer, to-top button and scripts
  {{lineart}}                  placeholder; the line-art strips are CSS backgrounds (see _src/tools/lineart.py)
  {{art:NAME}}                 joinery shape for shape cards (cabinets|hob|tiles|slats|arches|drawers)
  {{zwmap}}                    Zimbabwe map with the Harare head office
Run:  python _src/build.py
"""
import os, re, itertools

ROOT = os.path.join(os.path.dirname(__file__), '..')
SRC = os.path.join(os.path.dirname(__file__), 'pages')
_uid = itertools.count(1)

SPRITE = """<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="i-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7M8 7h9v9"/></symbol>
  <symbol id="i-right" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h16m-6-6 6 6-6 6"/></symbol>
  <symbol id="i-left" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12H4m6-6-6 6 6 6"/></symbol>
  <symbol id="i-up" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5m-6 6 6-6 6 6"/></symbol>
  <symbol id="i-close" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></symbol>
  <symbol id="i-grid" viewBox="0 0 24 24" fill="currentColor"><circle cx="5" cy="5" r="2"/><circle cx="12" cy="5" r="2"/><circle cx="19" cy="5" r="2"/><circle cx="5" cy="12" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="19" cy="12" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="12" cy="19" r="2"/><circle cx="19" cy="19" r="2"/></symbol>
  <symbol id="i-phone" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2Z"/></symbol>
  <symbol id="i-mail" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></symbol>
  <symbol id="i-pin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></symbol>
  <symbol id="i-clock" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></symbol>
  <symbol id="i-fb" viewBox="0 0 24 24" fill="currentColor"><path d="M14 8h3V4h-3a4 4 0 0 0-4 4v2H7v4h3v8h4v-8h3l1-4h-4V8.5c0-.3.2-.5.5-.5Z"/></symbol>
  <symbol id="i-ig" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6" fill="currentColor"/></symbol>
  <symbol id="i-in" viewBox="0 0 24 24" fill="currentColor"><path d="M4.5 3a2 2 0 1 1 0 4 2 2 0 0 1 0-4ZM3 9h3v12H3zm6 0h3v1.7c.5-.9 1.7-2 3.6-2C19 8.7 20 11 20 14v7h-3v-6.2c0-1.6-.3-3.2-2.2-3.2-1.9 0-2.8 1.3-2.8 3.3V21H9z"/></symbol>
  <symbol id="i-wa" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.3.8 3.2.7.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.2-.2-.5-.3Z"/></symbol>
  <symbol id="i-user" viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0Z"/></symbol>
  <symbol id="i-book" viewBox="0 0 24 24" fill="currentColor"><path d="M4 4h7a3 3 0 0 1 1 .2V20a3 3 0 0 0-1-.2H4Zm16 0h-7a3 3 0 0 0-1 .2V20a3 3 0 0 1 1-.2h7Z"/></symbol>
  <!-- line icons for services / values -->
  <symbol id="i-kitchen" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"><path d="M4 42h40M6 24h36v18H6zM24 24v18M10 30h10M28 30h10"/><path d="M8 6h14v12H8zM26 6h14v12H26z"/><path d="M33 24c0-4 3-6 6-6"/></symbol>
  <symbol id="i-wardrobe" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"><path d="M8 4h32v38H8zM24 4v38M20 20v6M28 20v6M8 42v3M40 42v3"/><path d="M12 9l6-0M30 9h6"/></symbol>
  <symbol id="i-vanity" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"><path d="M4 26h40v14H4zM24 26v14M18 32h-4M30 32h4"/><path d="M14 26c0-4 4-6 10-6s10 2 10 6"/><path d="M24 20V10h6"/><rect x="16" y="4" width="16" height="2" rx="1"/></symbol>
  <symbol id="i-tv" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"><rect x="10" y="8" width="28" height="18" rx="1.5"/><path d="M4 34h40v8H4zM17 38h14M6 4v26M42 4v26"/></symbol>
  <symbol id="i-interior" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"><path d="M8 26V18a4 4 0 0 1 4-4h24a4 4 0 0 1 4 4v8"/><path d="M4 28a4 4 0 0 1 8 0v4h24v-4a4 4 0 0 1 8 0v10H4zM8 38v4M40 38v4"/><path d="M24 4v6"/></symbol>
  <symbol id="i-cube" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M12 2 3 7v10l9 5 9-5V7Z"/><path d="m3 7 9 5 9-5M12 12v10"/></symbol>
  <symbol id="i-ruler" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="M3 17 17 3l4 4L7 21Z"/><path d="m7 13 2 2M10 10l2 2M13 7l2 2"/></symbol>
  <symbol id="i-star" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9Z"/></symbol>
  <symbol id="i-shield" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M12 2 4 5v6c0 5 3.4 9.4 8 11 4.6-1.6 8-6 8-11V5Z"/><path d="m8.5 12 2.5 2.5 4.5-5"/></symbol>
  <symbol id="i-hammer" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m14 12-8.5 8.5a2.1 2.1 0 0 1-3-3L11 9"/><path d="M15 13 21 7l-4-4-3 1-4 4 2 2Z"/></symbol>
  <symbol id="i-bulb" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7V16h8v-1.3A7 7 0 0 0 12 2Z"/></symbol>
  <symbol id="i-hand" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m11 17 2 2a1 1 0 1 0 3-3"/><path d="m14 14 2.5 2.5a1 1 0 1 0 3-3l-3.9-3.9a3 3 0 0 0-4.2 0l-.9.9a1 1 0 1 1-3-3l2.8-2.8a5 5 0 0 1 6.3-.6l.5.3a2 2 0 0 0 1.4.3H21M3 4h3l6 6"/><path d="m3 13 6 6 2-2"/></symbol>
  <symbol id="i-leaf" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.5 19 2c1 2 2 4.2 2 8 0 5.5-4.8 10-10 10Z"/><path d="M2 21c0-3 1.9-5.4 5.2-6.1 2.4-.5 4.8-2 5.8-3.9"/></symbol>
  <symbol id="i-target" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></symbol>
</svg>"""

NAV = [('home', 'index.html', 'Home'), ('about', 'about.html', 'About'), ('services', 'services.html', 'Services'),
       ('projects', 'projects.html', 'Projects'), ('contact', 'contact.html', 'Contact')]


def head(title, desc):
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#161617">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="assets/img/k-ebony-slats.webp">
<link rel="icon" href="favicon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Manrope:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/style.css">"""


def header(page):
    links = '\n'.join(f'<a href="{href}"{" aria-current=\"page\"" if key == page else ""}>{label}</a>' for key, href, label in NAV)
    drawer_links = '\n'.join(f'<a href="{href}" style="--i:{i}"><span>0{i + 1}</span>{label}</a>' for i, (key, href, label) in enumerate(NAV))
    light = ' header--light' if False else ''
    return f"""{SPRITE}
<a class="sr-only" href="#main">Skip to content</a>
<div class="preloader" aria-hidden="true">
  <div class="preloader__inner">
    <img class="preloader__mark" src="assets/img/mark.png" alt="" width="84" height="84">
    <div class="preloader__bar"><span></span></div>
    <div class="preloader__count">000</div>
  </div>
</div>
<header class="header{light}">
  <div class="container header__inner">
    <div class="nav-pill">
      <a class="brand" href="index.html" aria-label="Kitchen Tech — home">
        <img class="logo-light" src="assets/img/logo-light.webp" alt="Kitchen Tech, your design partners" width="147" height="42">
        <img class="logo-dark" src="assets/img/logo.webp" alt="Kitchen Tech, your design partners" width="147" height="42">
      </a>
      <nav class="nav" aria-label="Primary">
{links}
      </nav>
    </div>
    <div class="header__actions">
      <a class="header__phone" href="tel:+263719730020"><svg><use href="#i-phone"/></svg>+263 719 730 020</a>
      <a class="btn" href="contact.html#quote">Get a quote <span class="btn__ic"><svg><use href="#i-arrow"/></svg></span></a>
      <button class="menu-btn" type="button" data-drawer-open aria-controls="drawer" aria-expanded="false" aria-label="Open menu"><svg><use href="#i-grid"/></svg></button>
    </div>
  </div>
</header>
<div class="drawer" id="drawer" aria-hidden="true">
  <div class="drawer__scrim" data-drawer-close></div>
  <div class="drawer__panel" role="dialog" aria-modal="true" aria-label="Menu">
    <div class="drawer__top">
      <img src="assets/img/logo-light.webp" alt="Kitchen Tech" width="147" height="42">
      <button class="drawer__close" type="button" data-drawer-close aria-label="Close menu"><svg><use href="#i-close"/></svg></button>
    </div>
    <nav class="drawer__nav" aria-label="Menu">
{drawer_links}
    </nav>
    <a class="btn" href="contact.html#quote" style="align-self:flex-start">Request a quote <span class="btn__ic"><svg><use href="#i-arrow"/></svg></span></a>
    <div class="drawer__meta">
      <div><strong>Head office</strong>218 Samora Machel Avenue, Harare</div>
      <div><strong>Talk to a designer</strong><a href="tel:+263719730020">+263 719 730 020</a> · <a href="tel:+263242788365">+263 242 788 365</a><br><a href="mailto:sales@kitchentech.co.zw">sales@kitchentech.co.zw</a></div>
    </div>
  </div>
</div>"""


FOOTER = """<footer class="footer">
  <div class="footer__bg"><img src="assets/img/k-ebony-slats.webp" alt="" loading="lazy"></div>
  <div class="footer__word" aria-hidden="true">kitchentech</div>
  <div class="container">
    <div class="footer__news">
      <div>
        <h2>Ideas for a beautiful home</h2>
        <p>New kitchens, finishes and design tips from our studio in Harare, a few times a year.</p>
      </div>
      <form class="news-form" data-mailto="newsletter">
        <label class="sr-only" for="news-email">Email address</label>
        <input id="news-email" type="email" name="email" placeholder="Enter your email address" required>
        <button class="btn" type="submit">Subscribe <span class="btn__ic"><svg><use href="#i-arrow"/></svg></span></button>
      </form>
    </div>
    <div class="footer__grid">
      <div class="footer__brand">
        <img src="assets/img/logo-light.webp" alt="Kitchen Tech, your design partners" width="182" height="52" loading="lazy">
        <p>Fitted kitchens, built-in wardrobes, vanities and interiors, designed in 3D and built to world-class standards in Zimbabwe.</p>
        <div class="footer__social">Follow us:
          <a href="https://www.facebook.com/" aria-label="Facebook" rel="noopener"><svg><use href="#i-fb"/></svg></a>
          <a href="https://www.instagram.com/" aria-label="Instagram" rel="noopener"><svg><use href="#i-ig"/></svg></a>
          <a href="https://wa.me/263719730020" aria-label="WhatsApp" rel="noopener"><svg><use href="#i-wa"/></svg></a>
        </div>
      </div>
      <div>
        <h4>Products</h4>
        <ul>
          <li><a href="services.html#kitchens">Kitchens</a></li>
          <li><a href="services.html#bedrooms">Wardrobes &amp; closets</a></li>
          <li><a href="services.html#bathrooms">Bathroom vanities</a></li>
          <li><a href="services.html#tv">TV stands &amp; wall units</a></li>
          <li><a href="services.html#interiors">Interiors &amp; fit-outs</a></li>
        </ul>
      </div>
      <div>
        <h4>Company</h4>
        <ul>
          <li><a href="about.html">About us</a></li>
          <li><a href="projects.html">Projects</a></li>
          <li><a href="about.html#values">Our values</a></li>
          <li><a href="contact.html">Contact</a></li>
        </ul>
      </div>
      <div>
        <h4>Head office</h4>
        <address>218 Samora Machel Avenue,<br>Harare, Zimbabwe<br><a href="tel:+263719730020">+263 719 730 020</a><br><a href="tel:+263242788365">+263 242 788 365</a><br><a href="mailto:sales@kitchentech.co.zw">sales@kitchentech.co.zw</a></address>
      </div>
    </div>
    <div class="footer__bar">
      <span>© <span data-year>2026</span> Kitchen Tech. All rights reserved.</span>
      <nav aria-label="Legal"><a href="contact.html">Privacy Policy</a><a href="contact.html">Terms of Service</a></nav>
    </div>
  </div>
</footer>
<a class="wa-float" href="https://wa.me/263719730020" rel="noopener" aria-label="Message us on WhatsApp"><svg><use href="#i-wa"/></svg></a>
<button class="to-top" type="button" aria-label="Back to top"><svg viewBox="0 0 54 54" aria-hidden="true"><circle cx="27" cy="27" r="24"/></svg><i><svg style="position:static;transform:none;width:16px;height:16px"><use href="#i-up"/></svg></i></button>
<script src="assets/js/main.js" defer></script>"""

def art(kind):
    """Joinery shapes for shape cards (Teamway-style), monochrome gradients tinted by --ink-tone."""
    u = next(_uid)
    g = f"""<defs>
      <linearGradient id="a{u}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="var(--ink-tone)" stop-opacity=".05"/><stop offset="1" stop-color="var(--ink-tone)" stop-opacity=".85"/></linearGradient>
      <linearGradient id="b{u}" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--ink-tone)" stop-opacity=".9"/><stop offset="1" stop-color="var(--ink-tone)" stop-opacity=".08"/></linearGradient>
      <radialGradient id="c{u}" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="var(--ink-tone)" stop-opacity=".35"/><stop offset="1" stop-color="var(--ink-tone)" stop-opacity=".9"/></radialGradient>
    </defs>"""
    A, B, C = f'url(#a{u})', f'url(#b{u})', f'url(#c{u})'
    shapes = {
        # wall + base cabinet doors on a grid
        'cabinets': f"""<rect x="40" y="20" width="150" height="190" rx="10" fill="{A}"/><rect x="200" y="20" width="150" height="190" rx="10" fill="{B}"/>
                        <rect x="40" y="250" width="150" height="170" rx="10" fill="{B}" opacity=".8"/><rect x="200" y="250" width="150" height="50" rx="10" fill="{C}"/>
                        <rect x="200" y="310" width="150" height="50" rx="10" fill="{A}"/><rect x="200" y="370" width="150" height="50" rx="10" fill="{C}" opacity=".8"/>""",
        # four-burner hob seen from above
        'hob': f"""<rect x="30" y="40" width="360" height="360" rx="34" fill="{A}" opacity=".35"/>
                   <circle cx="130" cy="140" r="70" fill="{C}"/><circle cx="290" cy="140" r="50" fill="{B}"/>
                   <circle cx="130" cy="300" r="50" fill="{B}"/><circle cx="290" cy="300" r="70" fill="{C}"/><circle cx="290" cy="300" r="26" fill="{A}"/>""",
        # staggered subway tiles
        'tiles': f"""<rect x="40" y="40" width="160" height="70" rx="12" fill="{A}"/><rect x="210" y="40" width="160" height="70" rx="12" fill="{B}"/>
                     <rect x="120" y="120" width="160" height="70" rx="12" fill="{C}"/><rect x="290" y="120" width="160" height="70" rx="12" fill="{A}" opacity=".7"/>
                     <rect x="40" y="200" width="160" height="70" rx="12" fill="{B}"/><rect x="210" y="200" width="160" height="70" rx="12" fill="{A}"/>
                     <rect x="120" y="280" width="160" height="70" rx="12" fill="{A}" opacity=".6"/><rect x="290" y="280" width="160" height="70" rx="12" fill="{C}"/>""",
        # fluted / slatted wall panel
        'slats': f"""<rect x="60" y="10" width="34" height="420" rx="17" fill="{A}"/><rect x="104" y="40" width="34" height="390" rx="17" fill="{B}"/>
                     <rect x="148" y="10" width="34" height="420" rx="17" fill="{A}" opacity=".8"/><rect x="192" y="70" width="34" height="360" rx="17" fill="{C}"/>
                     <rect x="236" y="10" width="34" height="420" rx="17" fill="{B}"/><rect x="280" y="40" width="34" height="390" rx="17" fill="{A}"/>
                     <rect x="324" y="10" width="34" height="420" rx="17" fill="{C}" opacity=".8"/>""",
        # arched niches / pendant domes
        'arches': f"""<circle cx="180" cy="90" r="80" fill="{C}"/>
                      <path d="M40 260a90 90 0 0 1 180 0z" fill="{A}"/><path d="M40 270a90 90 0 0 0 180 0z" fill="{B}" opacity=".7"/>
                      <path d="M200 380a90 90 0 0 1 180 0z" fill="{A}" opacity=".8"/><circle cx="300" cy="200" r="70" fill="{C}" opacity=".85"/>""",
        # drawer stack with pulls
        'drawers': f"""<rect x="60" y="30" width="300" height="110" rx="14" fill="{A}"/><rect x="60" y="150" width="300" height="110" rx="14" fill="{B}"/>
                       <rect x="60" y="270" width="300" height="140" rx="14" fill="{C}"/>
                       <rect x="150" y="76" width="120" height="16" rx="8" fill="{B}"/><rect x="150" y="196" width="120" height="16" rx="8" fill="{A}"/><rect x="150" y="330" width="120" height="16" rx="8" fill="{A}"/>""",
    }
    return f'<div class="shape-card__art" aria-hidden="true"><svg viewBox="0 0 400 440" preserveAspectRatio="xMaxYMid meet">{g}{shapes[kind]}</svg></div>'


ZW_PATH = "M26 239 L70 242 L86 253 L125 253 L170 255 L210 240 L250 200 L290 170 L330 140 L376 112 L385 63 L440 35 L500 25 L542 23 L617 46 L664 80 L722 104 L770 129 L798 131 L785 180 L795 220 L800 260 L795 290 L770 340 L772 360 L785 385 L780 430 L805 460 L790 500 L765 520 L750 570 L737 593 L690 645 L630 702 L590 690 L540 693 L498 682 L455 675 L435 679 L405 655 L375 625 L302 608 L272 545 L270 510 L230 507 L210 465 L160 425 L117 415 L95 355 L65 315 L50 280 Z"

ZWMAP = f"""<div class="zw-map" data-reveal="zoom">
  <svg viewBox="-10 -10 840 740" role="img" aria-labelledby="zwmap-t">
    <title id="zwmap-t">Map of Zimbabwe showing the Kitchen Tech head office at 218 Samora Machel Avenue, Harare</title>
    <defs><pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0v10" stroke="#303030" stroke-opacity=".07" stroke-width="3"/></pattern></defs>
    <path class="land" d="{ZW_PATH}"/>
    <path class="land-hatch" d="{ZW_PATH}"/>
    <circle class="route" cx="605" cy="243" r="90"/>
    <circle class="route" cx="605" cy="243" r="170" style="opacity:.6"/>
    <circle class="route" cx="605" cy="243" r="260" style="opacity:.35"/>
    <g class="pin hq" data-city="harare" tabindex="0" data-tip="Harare|Head office · 218 Samora Machel Ave"><circle class="pulse" cx="605" cy="243" r="14"/><circle class="core" cx="605" cy="243" r="12"/><text x="628" y="234">Harare</text><text class="sub" x="628" y="258">Head office</text></g>
  </svg>
</div>"""


def build():
    for fn in sorted(os.listdir(SRC)):
        src = open(os.path.join(SRC, fn), encoding='utf8').read()
        src = re.sub(r'\{\{head:([^|}]+)\|([^}]+)\}\}', lambda m: head(m.group(1), m.group(2)), src)
        src = re.sub(r'\{\{header:(\w+)\}\}', lambda m: header(m.group(1)), src)
        src = re.sub(r'\{\{art:(\w+)\}\}', lambda m: art(m.group(1)), src)
        src = src.replace('{{footer}}', FOOTER).replace('{{lineart}}', '').replace('{{zwmap}}', ZWMAP)
        left = re.findall(r'\{\{[^}]+\}\}', src)
        assert not left, f'{fn}: unresolved tokens {left}'
        open(os.path.join(ROOT, fn), 'w', encoding='utf8', newline='\n').write(src)
        print('built', fn)


if __name__ == '__main__':
    build()
