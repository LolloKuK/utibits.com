#!/usr/bin/env python3
"""Builds the static pages of utibits.com from the texts below (English and Italian).

Run from the repository root:  python3 tools/build.py
It rewrites the HTML pages, sitemap.xml and robots.txt; everything else is static.
Texts follow the UTIBITS. voice (01-identita/identita.md): "we" for the studio, "you" for the
reader, no emoji, no exclamation marks, no names of other companies except where needed to
say where a product works.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.utibits.com"
UPDATED = {"en": "November 20, 2026", "it": "20 novembre 2026"}

LOGO = (
    '<picture><source srcset="/assets/logo/logo-orizzontale-scuro.svg" media="(prefers-color-scheme: dark)">'
    '<img src="/assets/logo/logo-orizzontale-chiaro.svg" alt="" width="174" height="26"></picture>'
)
# The header wordmark, inline so it can fold: the letters after the U step back, the dot hops to the U
# and the U becomes the symbol (site.css, .scrolled). Paths from logo-orizzontale-chiaro.svg, in currentColor.
WORDMARK = (
    '<svg class="wm" viewBox="0 -8 632 116" width="131" height="24" aria-hidden="true">'
    '<path class="wm-u" fill="currentColor" d="M53.84 102.47Q40 102.47 30.62 97.19Q21.23 91.92 16.37 82.33Q11.51 72.74 11.51 60V0H27.95V61.37Q27.95 69.04 30.96 74.93Q33.97 80.82 39.73 84.04Q45.48 87.26 53.84 87.26Q62.19 87.26 67.88 84.11Q73.56 80.96 76.58 75.07Q79.59 69.18 79.59 61.37V0H96.03V60Q96.03 72.74 91.23 82.33Q86.44 91.92 77.05 97.19Q67.67 102.47 53.84 102.47Z"/><g class="wm-rest" fill="currentColor"><path d="M148.55 100V11.78H164.99V100ZM118.96 14.52V0H194.71V14.52Z"/><path d="M219.7 100V0H236.14V100Z"/><path d="M284.82 100.55V86.85H311.26Q318.66 86.85 322.7 82.74Q326.74 78.63 326.74 71.51Q326.74 64.25 322.77 60.21Q318.79 56.16 311.26 56.16H284.82V45.75H309.62Q319.48 45.75 327.01 48.15Q334.55 50.55 338.93 56.03Q343.32 61.51 343.32 70.96V72.88Q343.32 81.64 339.55 87.88Q335.78 94.11 328.32 97.33Q320.85 100.55 309.62 100.55ZM271.26 100.55V-0.68H287.56V100.55ZM284.82 53.29V43.01H307.56Q315.37 43.01 319 38.84Q322.63 34.66 322.63 28.08Q322.63 21.37 319 17.19Q315.37 13.01 307.56 13.01H284.82V-0.68H305.51Q322.22 -0.68 330.71 6.37Q339.21 13.42 339.21 26.58V28.49Q339.21 37.81 334.89 43.29Q330.58 48.77 322.97 51.03Q315.37 53.29 305.51 53.29Z"/><path d="M373.23 100V0H389.67V100Z"/><path d="M444.38 100V11.78H460.82V100ZM414.79 14.52V0H490.55V14.52Z"/><path d="M548.55 102.47Q535.67 102.47 526.7 98.29Q517.73 94.11 513.07 86.78Q508.41 79.45 508.41 70.14H524.58Q524.58 74.38 526.9 78.49Q529.23 82.6 534.44 85.27Q539.64 87.95 548.55 87.95Q556.63 87.95 561.9 85.62Q567.18 83.29 569.71 79.45Q572.25 75.62 572.25 70.96Q572.25 65.21 567.32 61.58Q562.38 57.95 552.52 57.12L542.52 56.16Q528.68 55.07 520.47 47.6Q512.25 40.14 512.25 27.95Q512.25 18.63 516.7 11.78Q521.15 4.93 529.23 1.03Q537.32 -2.88 548 -2.88Q558.96 -2.88 567.04 1.03Q575.12 4.93 579.58 11.99Q584.03 19.04 584.03 28.77H567.86Q567.86 24.38 565.74 20.48Q563.62 16.58 559.23 14.11Q554.85 11.64 548 11.64Q541.42 11.64 537.11 13.97Q532.79 16.3 530.6 20Q528.41 23.7 528.41 27.95Q528.41 33.01 532.25 36.92Q536.08 40.82 544.03 41.51L553.89 42.33Q564.44 43.15 572.18 46.78Q579.92 50.41 584.23 56.44Q588.55 62.47 588.55 70.96Q588.55 80.27 583.55 87.4Q578.55 94.52 569.58 98.49Q560.6 102.47 548.55 102.47Z"/></g><g class="wm-sym"><g transform="translate(13 0) scale(0.84746) translate(-48 -36)" fill="none" stroke="currentColor" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"><path d="M58 46 V106 A38 38 0 0 0 96 144 H106"/><path d="M134 46 V116"/></g></g><rect class="wm-dot" x="605.3" y="83.6" width="16.4" height="16.4" rx="1.5"/></svg>'
)
JUSTONE_ICON = "/assets/images/justone-icon.svg"
PUNTO_ICON = "/assets/images/punto-icon.svg"

UI = {
    "en": {
        "skip": "Skip to content",
        "home_label": "Utibits, home",
        "nav_label": "Main",
        "nav": [("Our products", "/products/"), ("About us", "/about/"), ("Contact", "/contact/")],
        "lang_other": "Italiano",
        "lang_other_code": "it",
        "tagline": "Useful bits. Nothing more.",
        "descriptor": "Simple tools for an ordered life.",
        "no_cookies": "No cookies, no analytics.",
        "project": "A UTIBITS. project.",
        "f_products": "Products", "f_studio": "Studio", "f_all": "All products", "f_soon": "Punto. (coming soon)",
        "f_label": "Footer",
        "sub": [("Overview", "/justone/"), ("Support", "/justone/support/"), ("Privacy", "/justone/privacy/"), ("Terms", "/justone/terms/")],
        "toc": "On this page",
        "in_short": "In short",
        "cta_h": "A question, an idea, a problem to solve?",
        "cta_p": "Write to us. A person reads every email and answers as soon as possible.",
        "cta_b": "Write to us",
    },
    "it": {
        "skip": "Vai al contenuto",
        "home_label": "Utibits, pagina principale",
        "nav_label": "Principale",
        "nav": [("I nostri prodotti", "/products/"), ("Chi siamo", "/about/"), ("Contatti", "/contact/")],
        "lang_other": "English",
        "lang_other_code": "en",
        "tagline": "Bit utili. Niente di più.",
        "descriptor": "Strumenti semplici per una vita più ordinata.",
        "no_cookies": "Niente cookie, niente statistiche.",
        "project": "Un progetto UTIBITS.",
        "f_products": "Prodotti", "f_studio": "Studio", "f_all": "Tutti i prodotti", "f_soon": "Punto. (in arrivo)",
        "f_label": "Piè di pagina",
        "sub": [("Panoramica", "/justone/"), ("Supporto", "/justone/support/"), ("Privacy", "/justone/privacy/"), ("Termini", "/justone/terms/")],
        "toc": "In questa pagina",
        "in_short": "In breve",
        "cta_h": "Una domanda, un'idea, un problema da risolvere?",
        "cta_p": "Scrivici. Ogni email la legge una persona, che ti risponde il prima possibile.",
        "cta_b": "Scrivici",
    },
}


def prefix(lang):
    return "/it" if lang == "it" else ""


def other_path(lang, path):
    """The same page in the other language (the 404 exists only in English: its link goes to the Italian home)."""
    if path == "/404.html":
        return "/it/"
    if lang == "it":
        return path[len("/it"):] or "/"
    return "/it" + path


# ---------------------------------------------------------------- icons (24 px, 1.75 stroke, round)

ICONS = {
    "simple": '<circle cx="12" cy="12" r="8"/><path d="M8 12h8"/>',
    "ordered": '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>',
    "time": '<circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/>',
    "improve": '<path d="M4 17l5-5 4 3 7-7"/><path d="M15 8h5v5"/>',
    "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "honest": '<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
    "everyone": '<circle cx="9" cy="8" r="3"/><path d="M3.5 19a5.5 5.5 0 0 1 11 0"/><circle cx="17" cy="9" r="2.5"/><path d="M15.5 14.2A4.5 4.5 0 0 1 21 19"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5l8.5 6 8.5-6"/>',
    "help": '<circle cx="12" cy="12" r="8.5"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .8-1 1.5"/><path d="M12 16.5h.01"/>',
    "idea": '<path d="M9 18h6"/><path d="M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
    "studio": '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M9 8v5a3 3 0 0 0 3 3"/><path d="M15 8v3"/><path d="M15 15.5h.01"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "mouse": '<rect x="7" y="3" width="10" height="18" rx="5"/><path d="M12 7v3"/>',
    "touchpad": '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3 15h18"/><path d="M12 15v4"/>',
    "keys": '<rect x="3" y="7" width="18" height="10" rx="2"/><path d="M7 11h.01M11 11h.01M15 11h.01M8 14h8"/>',
    "swipe": '<path d="M12 20V5"/><path d="M7 10l5-5 5 5"/>',
    "next": '<circle cx="12" cy="12" r="8"/><path d="M8.5 10.5L12 14l3.5-3.5"/>',
    "auto": '<path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v4h-4"/>',
    "block": '<circle cx="12" cy="12" r="8"/><path d="M6.5 6.5l11 11"/>',
    "back": '<path d="M9 14L4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 0 12h-3"/>',
    "message": '<path d="M4 5h16v11H9l-5 4z"/>',
    "moon": '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
    "flame": '<path d="M12 21a6 6 0 0 0 6-6c0-4-3-6-4-9-2 2-3 4-3 6-1-1-2-2-2-3-2 2-3 4-3 6a6 6 0 0 0 6 6z"/>',
    "browser": '<rect x="3" y="4" width="18" height="16" rx="2.5"/><path d="M3 9h18"/><path d="M6.5 6.5h.01M9 6.5h.01"/>',
    "phone": '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18.5h2"/>',
    "computer": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
    "web": '<circle cx="12" cy="12" r="8"/><path d="M4 12h16"/><path d="M12 4a12 12 0 0 1 0 16a12 12 0 0 1 0-16z"/>',
    "doc": '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4"/><path d="M10 12h5M10 16h5"/>',
    "device": '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M9 12h6"/>',
    "trash": '<path d="M4 7h16"/><path d="M9 7V4h6v3"/><path d="M6 7l1 13h10l1-13"/>',
    "chart": '<path d="M4 20h16"/><path d="M7 16v-5M12 16V7M17 16v-8"/>',
    "toggle": '<rect x="3" y="7" width="18" height="10" rx="5"/><circle cx="16" cy="12" r="3"/>',
    "law": '<path d="M12 4v16M6 20h12"/><path d="M5 8h14"/><path d="M5 8l-2.5 6a2.5 2.5 0 0 0 5 0z"/><path d="M19 8l-2.5 6a2.5 2.5 0 0 0 5 0z"/>',
}


def icon(name, cls="icon"):
    return (
        f'<svg class="{cls}" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" fill="none" '
        f'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
    )


# ---------------------------------------------------------------- marks and illustrations

def cmark(cls="cmark"):
    """Symbol C of the mark sheet: three bits and the full stop, like a word that ends."""
    bits = "".join(f'<rect class="cb" x="{x}" y="0" width="26" height="32" rx="7"/>' for x in (0, 32, 64))
    return f'<svg class="{cls}" viewBox="0 0 114 32" aria-hidden="true">{bits}<rect class="cd" x="98" y="16" width="16" height="16" rx="4"/></svg>'


# The family from the mark sheet: one 3×3 grid of bits, each name fills it its own way.
# k = ink, o = the orange one, g = an empty place still to come.
FAMILY = {
    "utibits": [("k", 0, 0), ("k", 0, 36), ("k", 0, 72), ("k", 36, 72), ("k", 72, 0), ("k", 72, 36), ("o", 72, 72)],
    "justone": [("k", 36, 0), ("line",), ("g", 36, 36), ("g", 36, 72)],
    "punto": [("k", c, r) for r in (0, 36) for c in (0, 36, 72)][:5] + [("o", 72, 36)] + [("g", c, 72) for c in (0, 36, 72)],
}


def family_mark(name):
    out = []
    for piece in FAMILY[name]:
        if piece[0] == "line":
            out.append('<rect class="fo fl" x="30" y="31" width="40" height="4" rx="2"/>')
        elif name == "punto":
            kind, x, y = piece
            r = 13 if kind == "g" else 14
            out.append(f'<circle class="f{kind}" cx="{x + 14}" cy="{y + 14}" r="{r}"/>')
        else:
            kind, x, y = piece
            inset = 1 if kind == "g" else 0
            out.append(f'<rect class="f{kind}" x="{x + inset}" y="{y + inset}" width="{28 - 2 * inset}" height="{28 - 2 * inset}" rx="6"/>')
    return f'<svg class="fam" viewBox="0 0 100 100" aria-hidden="true">{"".join(out)}</svg>'


def family_trio():
    """Products: the three marks of the family, each on its own field."""
    return ('<div class="trio" aria-hidden="true">'
            f'<div class="ft ft-u">{family_mark("utibits")}<span>UTIBITS.</span></div>'
            f'<div class="ft ft-j">{family_mark("justone")}<span>JustOne.</span></div>'
            f'<div class="ft ft-p">{family_mark("punto")}<span>Punto.</span></div></div>')


def symbol_art(variant="night"):
    """About: the UTIBITS. symbol on a tile; site.js draws it in. Variant "tray" lines a tray of bits up with
    the strokes (the cells sit on the two stems and the bottom of the U)."""
    tray = ""
    box = "28 16 136 158"
    if variant == "tray":
        box = "1 11 190 190"
        tray = "".join(f'<rect class="sym-cell" x="{x - 15}" y="{y - 15}" width="30" height="30" rx="7"/>'
                       for y in (30, 68, 106, 144, 182) for x in (20, 58, 96, 134, 172))
    return (f'<div class="sym-tile v-{variant}" aria-hidden="true"><svg class="sym" viewBox="{box}">{tray}'
            '<path class="sym-stroke" d="M58 46 V106 A38 38 0 0 0 96 144 H106"/>'
            '<path class="sym-stroke" d="M134 46 V116"/>'
            '<rect class="sym-dot" x="124" y="134" width="20" height="20" rx="3"/></svg></div>')


def bubble():
    """Contact: a message that ends with the full stop. CSS types it in once (no script on this page)."""
    return f'<div class="bubble" aria-hidden="true">{cmark()}</div>'


def mini_phone():
    return ('<svg viewBox="0 0 48 76" aria-hidden="true"><rect class="mini-frame" x="1" y="1" width="46" height="74" rx="10"/>'
            '<rect class="mini-video" x="7" y="8" width="34" height="38" rx="5"/><rect class="mini-next" x="7" y="52" width="34" height="18" rx="5"/></svg>')


def headline(text):
    """A headline whose closing full stop becomes the orange square, as in the name."""
    if text.endswith("."):
        return f'{text[:-1]}<span class="sq"><span class="visually-hidden">.</span></span>'
    return text


def page_lead(h1, lede, actions, art, cls=""):
    """The opening of an inner page: big headline and lede on the left, a picture on the right."""
    return f"""<section class="page-lead {cls}" aria-labelledby="hero-title">
  <div class="container">
    <div class="lead-text">
      <h1 class="big" id="hero-title">{headline(h1)}</h1>
      <p class="lede">{lede}</p>
      <div class="actions">{actions}</div>
    </div>
    <div class="lead-art">{art}</div>
  </div>
</section>"""


# ---------------------------------------------------------------- page frame

def header(lang, path, product=False):
    ui = UI[lang]
    p = prefix(lang)
    items = []
    for label, href in ui["nav"]:
        href = p + href
        if href == path:
            cur = ' aria-current="page"'
        elif href.endswith("/products/") and product:
            cur = ' aria-current="true"'
        else:
            cur = ""
        items.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
    items.append(
        f'<li class="lang"><a href="{other_path(lang, path)}" hreflang="{ui["lang_other_code"]}" lang="{ui["lang_other_code"]}">{ui["lang_other"]}</a></li>'
    )
    sub = ""
    if product:
        subs = []
        for label, href in ui["sub"]:
            href = p + href
            cur = ' aria-current="page"' if href == path else ""
            subs.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
        sub = f"""
<nav class="subnav" aria-label="JustOne.">
  <div class="container">
    <a class="subnav-name" href="{p}/justone/"><img src="{JUSTONE_ICON}" width="24" height="24" alt=""><span>JustOne.</span></a>
    <ul>{"".join(subs)}</ul>
  </div>
</nav>"""
    # The nav sits after the header, not inside it: on wide screens both stick and share one row; on phones
    # only the logo row sticks (and folds), while the links scroll away with the page.
    return f"""<a class="skip" href="#main">{ui["skip"]}</a>
<header class="site-header" data-header>
  <div class="container">
    <a class="brand" href="{p}/" aria-label="{ui["home_label"]}">{WORDMARK}</a>
  </div>
</header>
<nav class="site-nav" aria-label="{ui["nav_label"]}">
  <div class="container"><ul>{"".join(items)}</ul></div>
</nav>{sub}"""


def footer(lang, path, product=False):
    ui = UI[lang]
    p = prefix(lang)
    nav = dict((h, l) for l, h in ui["nav"])
    sub = ui["sub"]
    col1 = (f'<li><a href="{p}/justone/">JustOne.</a></li><li><span class="muted">{ui["f_soon"]}</span></li>'
            f'<li><a href="{p}/products/">{ui["f_all"]}</a></li>')
    col2 = (f'<li><a href="{p}/about/">{nav["/about/"]}</a></li><li><a href="{p}/contact/">{nav["/contact/"]}</a></li>'
            '<li><a href="mailto:bit@utibits.com">bit@utibits.com</a></li>')
    col3 = "".join(f'<li><a href="{p}{h}">{l}</a></li>' for l, h in sub[1:])
    left = ui["project"] if product else ui["no_cookies"]
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-top">
      <div class="footer-brand">
        <a class="brand" href="{p}/" aria-label="{ui["home_label"]}">{LOGO}</a>
        <p class="footer-tagline">{ui["tagline"]}</p>
        <p>{ui["descriptor"]}</p>
      </div>
      <nav class="footer-cols" aria-label="{ui["f_label"]}">
        <div><h2>{ui["f_products"]}</h2><ul>{col1}</ul></div>
        <div><h2>{ui["f_studio"]}</h2><ul>{col2}</ul></div>
        <div><h2>JustOne.</h2><ul>{col3}</ul></div>
      </nav>
    </div>
    <div class="fineprint"><span>{left}</span><a href="{other_path(lang, path)}" hreflang="{ui["lang_other_code"]}" lang="{ui["lang_other_code"]}">{ui["lang_other"]}</a><span class="brand-name">© 2026 UTIBITS.</span></div>
  </div>
</footer>"""


def cta_band(lang, h=None, para=None, button=None, href=None):
    ui = UI[lang]
    h = h or ui["cta_h"]
    para = para or ui["cta_p"]
    button = button or ui["cta_b"]
    href = href or f"{prefix(lang)}/contact/"
    # The closing band on the night field, with symbol C (three bits and the full stop) on the right
    return f"""<section class="end-band" aria-labelledby="cta-title">
  <div class="container">
    <div class="end-text">
      <h2 class="big" id="cta-title">{h}</h2>
      <p>{para}</p>
      <a class="button" href="{href}">{button}</a>
    </div>
    {cmark()}
  </div>
</section>"""


STYLES = ("brand", "tokens", "fonts", "base", "site")


def document(lang, path, title, description, body, product=False, motion=False):
    """motion=True marks the page so site.js loads GSAP (local copy) after the first paint, and the hero
    waits for it. The marker only hides what GSAP animates in; a CSS failsafe shows it anyway after 2.5 s."""
    other = other_path(lang, path)
    styles = "\n".join(f'<link rel="stylesheet" href="/assets/css/{s}.css">' for s in STYLES)
    scripts = ""
    if motion:
        # double quotes only: finish() turns apostrophes in text into typographic ones
        scripts = '<script>matchMedia("(prefers-reduced-motion: no-preference)").matches&&document.documentElement.classList.add("motion","story")</script>\n'
        scripts += "".join(f'<link rel="preload" href="/assets/js/vendor/{s}-3.13.0.min.js" as="script" fetchpriority="low">\n' for s in ("gsap", "ScrollTrigger"))
    en_path = path if lang == "en" else other
    it_path = path if lang == "it" else other
    links = og_url = ""
    if path != "/404.html":  # a 404 is never indexed, so it gets no canonical, alternates or og:url
        links = (f'<link rel="canonical" href="{SITE}{path}">\n<link rel="alternate" hreflang="en" href="{SITE}{en_path}">\n'
                 f'<link rel="alternate" hreflang="it" href="{SITE}{it_path}">\n<link rel="alternate" hreflang="x-default" href="{SITE}{en_path}">\n')
        og_url = f'<meta property="og:url" content="{SITE}{path}">\n'
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
{links}<meta name="theme-color" content="#FBF8F4" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#262421" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="UTIBITS.">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
{og_url}<meta property="og:image" content="{SITE}/assets/social-preview.png">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:image:alt" content="UTIBITS. Useful bits. Nothing more.">
<meta property="og:locale" content="{"it_IT" if lang == "it" else "en_US"}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/sora/sora-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
{styles}
{scripts}<script src="/assets/js/site.js" defer></script>
</head>
<body>
{header(lang, path, product)}
<main id="main" tabindex="-1">
{body}
</main>
{footer(lang, path, product)}
</body>
</html>
"""


# ---------------------------------------------------------------- shared texts

RULES = {
    "en": [
        ("simple", "Simple.", "The least effort to get to the result, clear from the first use.", "Can someone opening it for the first time tell what to do, with no explanation?"),
        ("ordered", "Ordered.", "Each tool covers one area, with everything it needs in one place.", "Does this feature really belong to what the tool is for?"),
        ("time", "Respects your time.", "A good tool helps you finish sooner, then lets you go.", "Does this help you, or does it only keep you here?"),
        ("improve", "Helps you improve, never pushes.", "Clear progress and small wins. The goal is yours to reach.", "Does this encourage you, or put you under pressure?"),
        ("lock", "Your data stays yours.", "On your device wherever possible. No tracking, no account unless it is needed.", "Does this data really need to leave the device, and did you choose it?"),
        ("honest", "Honest.", "No subscriptions, no ads, no hidden costs.", "Do you know exactly what you get and what you pay?"),
        ("everyone", "For everyone, built with its users.", "Readable, usable from the keyboard, and shaped by what you tell us.", "Can someone who uses only the keyboard use it? Did we listen?"),
    ],
    "it": [
        ("simple", "Semplice.", "Il minimo sforzo per arrivare al risultato, chiaro dal primo utilizzo.", "Chi lo apre per la prima volta capisce cosa fare senza spiegazioni?"),
        ("ordered", "Ordinato.", "Ogni strumento copre un ambito, con tutto ciò che serve in un unico posto.", "Questa funzione serve davvero a ciò per cui esiste lo strumento?"),
        ("time", "Rispetta il tuo tempo.", "Uno strumento riuscito ti fa finire prima, poi ti lascia libero.", "Questa scelta ti aiuta, o serve solo a farti restare?"),
        ("improve", "Ti aiuta a migliorare, senza imporsi.", "Progressi chiari e piccole soddisfazioni. Il traguardo lo raggiungi tu.", "Questo elemento incoraggia, o mette pressione?"),
        ("lock", "I tuoi dati restano tuoi.", "Sul tuo dispositivo, dove possibile. Nessun tracciamento, nessun account se non serve.", "Questo dato deve davvero uscire dal dispositivo, e lo hai scelto tu?"),
        ("honest", "Onesto.", "Niente abbonamenti, niente pubblicità, niente costi nascosti.", "Sai esattamente cosa ottieni e cosa paghi?"),
        ("everyone", "Per tutti, costruito con chi lo usa.", "Leggibile, usabile da tastiera e migliorato da ciò che ci racconti.", "Chi usa solo la tastiera riesce a usarlo? Abbiamo ascoltato?"),
    ],
}

PROMISES = {
    "en": [
        ("Replies from a person", "Every email gets a real answer, as soon as we can."),
        ("Regular updates", "Tools keep up with the sites and systems they run on."),
        ("Fast fixes", "Serious problems come first."),
        ("No tracking", "No analytics, no profiles, no ads."),
        ("Your data, exportable", "When a tool keeps what you make with it, you can export it and take it elsewhere."),
        ("Notice before changes", "We tell you before a price changes or a feature goes away."),
    ],
    "it": [
        ("Risposte da una persona", "Ogni email riceve una risposta vera, il prima possibile."),
        ("Aggiornamenti regolari", "Gli strumenti seguono i siti e i sistemi su cui funzionano."),
        ("Correzioni rapide", "I problemi gravi hanno la precedenza."),
        ("Nessun tracciamento", "Niente statistiche, niente profili, niente pubblicità."),
        ("I tuoi dati, esportabili", "Quando uno strumento conserva ciò che crei, puoi esportarlo e portarlo altrove."),
        ("Avviso prima dei cambi", "Ti avvisiamo prima di cambiare un prezzo o togliere una funzione."),
    ],
}

PRODUCTS = {
    "en": {
        "justone": dict(tags=["Browser extension", "Chrome", "Free"], line="Watch one. Not the next.",
                        text="Lets you watch the Short, Reel or TikTok you opened, and stops the scroll to the next one.",
                        cta="Discover JustOne."),
        "punto": dict(tags=["iPhone app"], line="Every day is a dot.", soon="Coming soon",
                      text="Habits, focus sessions and countdowns in one place."),
    },
    "it": {
        "justone": dict(tags=["Estensione per browser", "Chrome", "Gratis"], line="Guardane uno. Non il prossimo.",
                        text="Ti lascia guardare lo Short, il Reel o il TikTok che hai aperto, e ferma lo scorrimento verso il successivo.",
                        cta="Scopri JustOne."),
        "punto": dict(tags=["App per iPhone"], line="Ogni giorno è un punto.", soon="In arrivo",
                      text="Abitudini, sessioni di concentrazione e conti alla rovescia in un unico posto."),
    },
}


def name_word(text, dot=False):
    d = '<span class="dot" aria-hidden="true"></span>' if dot else ""
    return f'<span class="name-word">{text}{d}</span>'


def rules_track(lang):
    """The seven rules as a sideways run of cards (home and about)."""
    cards = "".join(
        f'<li class="rule"><span class="n">{i + 1:02d}</span><h3>{name}</h3><p>{text}</p><p class="q">{question}</p></li>'
        for i, (_, name, text, question) in enumerate(RULES[lang]))
    return f'<ol class="track">{cards}</ol>'


# ---------------------------------------------------------------- home

def bit_mark():
    """Home hero: a tray of 8×8 bits. The U of the symbol in ink, 6×8, every square of it made of four bits; the
    corner opposite the orange has three, in an L, for the curve; the square above the orange is white, the gap of the logo.
    Static here; site.js scatters them over the screen and lets the scroll put them back."""
    rows = ["kk..kk",
            "kk..kk",
            "kk..kk",
            "kk..kk",
            "kk..ww",
            "kk..ww",
            "kkkkoo",
            ".kkkoo"]
    cls = {"k": "b ink", "o": "b dot", "w": "b gap", ".": "b"}
    cells = "".join(f'<span class="{cls[c]}"><i></i></span>' for row in rows for c in f".{row}.")
    return f'<div class="mark">{cells}</div>'


PILL = {"en": "One is enough.", "it": "Uno basta."}


def feed_phone(pill, attrs=""):
    """A phone with a feed of three short videos and JustOne.'s stop line."""
    clip = '<div class="clip"><span class="glyph"></span><span class="meta"><i></i><i></i></span></div>'
    return (f'<div class="phone"{attrs} aria-hidden="true"><div class="screen"><div class="feed">{clip * 3}</div>'
            f'<div class="stop"><span class="line"></span><span class="pill">{pill}</span></div></div></div>')


def home(lang):
    p = prefix(lang)
    if lang == "en":
        t = dict(
            title="UTIBITS. Useful bits. Nothing more.",
            desc="UTIBITS. makes simple, well-ordered digital tools for everyday life. No ads, no subscriptions, no tracking.",
            h1="Useful bits. Nothing more.",
            lede="Simple tools for an ordered life, with no ads and no tracking.",
            cta="Meet our products", cta2="About us",
            caps=["Lots of loose pieces.", "Each one in its place.", "Together, something useful."], hint="Scroll",
            manifesto="We make small tools. Each one does <em>one thing</em>, and does it well. They help you finish sooner, then let you go.",
            manifesto_label="What we do",
            jo_kind="Chrome extension",
            steps=["Open a video.", "The feed wants the next one.", "JustOne. stops it.", "Watch one. Not the next."],
            jo_sub="Mouse wheel, touchpad, arrow keys, swipes, next buttons, autoscroll: every way to the next video is blocked.",
            try_h="Try it.",
            try_p="Drag, or use the wheel, inside the phone, as you would in a feed. JustOne. counts every scroll it saved you, like its popup does.",
            try_unit="scrolls avoided", try_btn="Try to scroll",
            rules_h="Seven rules, in every tool", rules_p="We decide the rules once and apply them everywhere. Every tool has to pass all seven.",
            rules_link="Read the seven rules",
            prod_h="One job each", prod_all="See all products",
            days_label="Mark the days", day="Day {n}", days_hint="Every day is a dot.",
            days_tally="{n} days out of 28 · every day is a dot",
            reel_label="Try the next video", clip="Next video {n}", reel_hint="Try to open the next one.",
            reel_tally="Tries: {n} · stopped every time",
            name_h="Uti, to use. Bits, small pieces.",
            name_g1="uti · Latin for “to use”", name_g2="bits · small, useful pieces",
            name_link="What the name means",
        )
    else:
        t = dict(
            title="UTIBITS. Bit utili. Niente di più.",
            desc="UTIBITS. crea strumenti digitali semplici e ordinati per la vita di tutti i giorni. Niente pubblicità, niente abbonamenti, niente tracciamento.",
            h1="Bit utili. Niente di più.",
            lede="Strumenti semplici per una vita più ordinata, senza pubblicità né tracciamento.",
            cta="Scopri i nostri prodotti", cta2="Chi siamo",
            caps=["Tanti pezzi sparsi.", "Ognuno al suo posto.", "Ne nasce qualcosa di utile."], hint="Scorri",
            manifesto="Facciamo strumenti piccoli. Ognuno fa <em>una cosa sola</em>, e la fa bene. Ti aiutano a finire prima, poi ti lasciano andare.",
            manifesto_label="Cosa facciamo",
            jo_kind="Estensione per Chrome",
            steps=["Apri un video.", "Il feed vuole il prossimo.", "JustOne. lo ferma.", "Guardane uno. Non il prossimo."],
            jo_sub="Rotella, touchpad, frecce, swipe, pulsanti avanti, scorrimento automatico: ogni strada per il prossimo video è bloccata.",
            try_h="Prova tu.",
            try_p="Trascina o usa la rotella dentro il telefono, come faresti con un feed. JustOne. conta ogni scroll che ti ha evitato, come fa nel suo popup.",
            try_unit="scroll evitati", try_btn="Prova a scorrere",
            rules_h="Sette regole, in ogni strumento", rules_p="Decidiamo le regole una volta e le applichiamo ovunque. Ogni strumento deve rispettarle tutte e sette.",
            rules_link="Leggi le sette regole",
            prod_h="Un compito ciascuno", prod_all="Vedi tutti i prodotti",
            days_label="Segna i giorni", day="Giorno {n}", days_hint="Ogni giorno è un punto.",
            days_tally="{n} giorni su 28 · ogni giorno è un punto",
            reel_label="Prova il video successivo", clip="Video successivo {n}", reel_hint="Prova ad aprire il prossimo.",
            reel_tally="Tentativi: {n} · sempre fermato",
            name_h="Uti, usare. Bits, piccoli pezzi.",
            name_g1="uti · in latino, “usare”", name_g2="bits · piccoli pezzi utili",
            name_link="Cosa vuol dire il nome",
        )
    ui = UI[lang]
    j, pt = PRODUCTS[lang]["justone"], PRODUCTS[lang]["punto"]
    first, second = t["h1"].rstrip(".").split(". ", 1)
    h1 = f'{first}.<br>{second}<span class="sq"><span class="visually-hidden">.</span></span>'
    caps = "".join(f"<span>{c}</span>" for c in t["caps"])
    steps = "".join(f"<p>{s}</p>" for s in t["steps"])
    marked = {1, 2, 3, 5, 6, 8, 9, 10, 12}  # the first days of a month of Punto.: most kept, a few missed
    days = "".join(f'<span{" class=on" if i in marked else ""}></span>' for i in range(1, 29))
    body = f"""<div class="scene scene-lead">
<section class="lead" aria-labelledby="hero-title">
  <div class="container">
    <div class="lead-text">
      <h1 class="big" id="hero-title">{h1}</h1>
      <p class="lede">{t["lede"]}</p>
      <div class="actions">
        <a class="button" href="{p}/products/">{t["cta"]}</a>
        <a class="button secondary" href="{p}/about/">{t["cta2"]}</a>
      </div>
    </div>
    <div class="stage" aria-hidden="true">
      {bit_mark()}
      <div class="caps">{caps}</div>
    </div>
  </div>
  <span class="scroll-hint" aria-hidden="true">{t["hint"]} ↓</span>
</section>
</div>

<section class="manifesto" aria-label="{t["manifesto_label"]}">
  <div class="container"><p data-words>{t["manifesto"]}</p></div>
</section>

<section class="jo-band" aria-labelledby="jo-title">
  <div class="scene scene-jo">
  <div class="container jo-pin">
    <div>
      <p class="eyebrow"><img src="{JUSTONE_ICON}" width="28" height="28" alt="">JustOne. · {t["jo_kind"]}</p>
      <h2 class="visually-hidden" id="jo-title">JustOne.</h2>
      <div class="steps big">{steps}</div>
      <p class="jo-sub">{t["jo_sub"]}</p>
    </div>
    {feed_phone(PILL[lang])}
  </div>
  </div>
  <div class="container jo-try" data-demo hidden>
    {feed_phone(PILL[lang], ' data-demo-phone')}
    <div>
      <h2 class="big">{t["try_h"]}</h2>
      <p>{t["try_p"]}</p>
      <p class="count"><b data-demo-count>0</b><span>{t["try_unit"]}</span></p>
      <button class="button" type="button" data-demo-try>{t["try_btn"]}</button>
    </div>
  </div>
</section>

<div class="scene scene-rules">
<section class="rules-run" id="principles" aria-labelledby="rules-title">
  <div class="container rules-head">
    <h2 class="big" id="rules-title">{t["rules_h"]}</h2>
    <div><p>{t["rules_p"]}</p><a class="link" href="{p}/about/#principles">{t["rules_link"]}</a></div>
  </div>
  {rules_track(lang)}
</section>
</div>

<section class="bento-wrap" id="products" aria-labelledby="products-title">
  <div class="container">
    <h2 class="big" id="products-title">{t["prod_h"]}</h2>
    <div class="bento">
      <article class="tile t-jo">
        <p class="kind">{" · ".join(j["tags"])}</p>
        <h3 class="big">JustOne.</h3>
        <p class="line">{j["line"]}</p>
        <p>{j["text"]}</p>
        <a class="button" href="{p}/justone/">{j["cta"]}</a>
        <div class="reel" data-reel data-label="{t["reel_label"]}" data-clip="{t["clip"]}" data-tally="{t["reel_tally"]}" aria-hidden="true"><span class="rclip now"></span><span class="stopbar"></span>{'<span class="rclip"></span>' * 4}</div>
        <p class="reel-cap" aria-live="polite">{t["reel_hint"]}</p>
      </article>
      <article class="tile t-pt">
        <p class="soon">{pt["soon"]}</p>
        <h3 class="big">Punto.</h3>
        <p class="line">{pt["line"]}</p>
        <p>{pt["text"]}</p>
        <div class="days" data-days data-label="{t["days_label"]}" data-day="{t["day"]}" data-tally="{t["days_tally"]}" aria-hidden="true">{days}</div>
        <p class="days-cap" aria-live="polite">{t["days_hint"]}</p>
      </article>
    </div>
    <p class="bento-foot"><a class="link" href="{p}/products/">{t["prod_all"]}</a></p>
  </div>
</section>

<section class="name-big" id="name" aria-labelledby="name-title">
  <h2 class="visually-hidden" id="name-title">{t["name_h"]}</h2>
  <div class="name-row" aria-hidden="true"><span class="uti">UTI</span><span class="bits">BITS</span><span class="sq"></span></div>
  <div class="gloss"><span>{t["name_g1"]}</span><span>{t["name_g2"]}</span></div>
  <p class="name-link"><a class="link" href="{p}/about/#name">{t["name_link"]}</a></p>
</section>

{cta_band(lang)}"""
    path = f"{p}/"
    return path, document(lang, path, t["title"], t["desc"], body, motion=True)


# ---------------------------------------------------------------- products

def products(lang):
    p = prefix(lang)
    j, pt = PRODUCTS[lang]["justone"], PRODUCTS[lang]["punto"]
    if lang == "en":
        t = dict(
            title="Our products, UTIBITS.", desc="The tools made by UTIBITS.: JustOne., a browser extension that stops the endless scroll of short videos, and Punto., an iPhone app in development.",
            h1="Our products", lede="Each one does one job well, and all follow the same rules.",
            j_p="JustOne. lets you watch the short video you opened, and stops the scroll to the next one. It works on YouTube Shorts, Instagram Reels, TikTok and Facebook Reels.",
            j_checks=["Blocks the wheel, touchpad, keys, swipes and autoscroll", "Loosening starts at midnight", "Sends nothing over the internet"],
            j_links=[("Support", "/justone/support/"), ("Privacy", "/justone/privacy/")],
            pt_p="Punto. brings habits, focus sessions and countdowns into one place, and turns every day into a dot. We will share more when it is ready.",
            pt_checks=["Habits, focus sessions and countdowns", "Every day is a dot"],
            plat_h="Where our tools live", plat_p="Each tool goes where it is needed. One at a time.",
            plats=[("browser", "Browser extensions", "JustOne. is the first."), ("phone", "Phone and tablet apps", "Punto. is the first: for iPhone, in development."),
                   ("computer", "Computer programs", "Planned."), ("web", "Sites and web apps", "Planned.")],
            cta_h="A problem a tool could solve?", cta_p="Tell us about it. When no tool really solves a problem, we build one that does, and share it.",
            cta_b="Share an idea",
        )
    else:
        t = dict(
            title="I nostri prodotti, UTIBITS.", desc="Gli strumenti di UTIBITS.: JustOne., l'estensione che ferma lo scorrimento infinito dei video brevi, e Punto., un'app per iPhone in sviluppo.",
            h1="I nostri prodotti", lede="Ognuno fa bene una cosa sola, e tutti seguono le stesse regole.",
            j_p="JustOne. ti lascia guardare il video breve che hai aperto, e ferma lo scorrimento verso il successivo. Funziona su YouTube Shorts, Instagram Reels, TikTok e Facebook Reels.",
            j_checks=["Bloccati rotella, touchpad, tasti, swipe e scorrimento automatico", "Allentare vale da mezzanotte", "Non invia niente su internet"],
            j_links=[("Supporto", "/justone/support/"), ("Privacy", "/justone/privacy/")],
            pt_p="Punto. riunisce abitudini, sessioni di concentrazione e conti alla rovescia in un unico posto, e trasforma ogni giorno in un punto. Ne racconteremo di più quando sarà pronto.",
            pt_checks=["Abitudini, concentrazione e conti alla rovescia", "Ogni giorno è un punto"],
            plat_h="Dove vivono i nostri strumenti", plat_p="Ogni strumento va dove serve. Uno alla volta.",
            plats=[("browser", "Estensioni per il browser", "JustOne. è la prima."), ("phone", "App per telefono e tablet", "Punto. è la prima: per iPhone, in sviluppo."),
                   ("computer", "Programmi per computer", "In programma."), ("web", "Siti e web app", "In programma.")],
            cta_h="Un problema che uno strumento potrebbe risolvere?", cta_p="Raccontacelo. Quando nessuno strumento risolve davvero un problema, ne costruiamo uno che lo fa, e lo condividiamo.",
            cta_b="Proponi un'idea",
        )
    checks = lambda items: '<ul class="checks">' + "".join(f"<li>{icon('check')}<span>{c}</span></li>" for c in items) + "</ul>"
    jl = "".join(f'<a class="link" href="{p}{h}">{l}</a>' for l, h in t["j_links"])
    live = {"browser": "j", "phone": "p"}
    plats = "".join(
        f'<li class="{("live live-" + live[k]) if k in live else "later"}"><span class="n">{i + 1:02d}</span>{icon(k)}<strong>{n}</strong><span class="what">{d}</span></li>'
        for i, (k, n, d) in enumerate(t["plats"]))
    days = "".join(f'<span{" class=on" if i in {1, 2, 3, 5, 6, 8, 9, 10, 12} else ""}></span>' for i in range(1, 29))
    body = f"""{page_lead(t["h1"], t["lede"], f'<a class="button" href="#justone">JustOne.</a><a class="button secondary" href="#punto">Punto.</a>', family_trio(), "lead-products")}

<section class="ptiles" aria-label="{t["h1"]}">
  <div class="container">
    <article class="tile ptile t-jo" id="justone" data-reveal>
      <div class="ptile-copy">
        <p class="kind">{" · ".join(j["tags"])}</p>
        <div class="product-head"><img src="{JUSTONE_ICON}" width="56" height="56" alt=""><h2 class="big">JustOne.</h2></div>
        <p class="line">{j["line"]}</p>
        <p>{t["j_p"]}</p>
        {checks(t["j_checks"])}
        <div class="actions"><a class="button" href="{p}/justone/">{j["cta"]}</a><div class="links">{jl}</div></div>
      </div>
      {feed_phone(PILL[lang])}
    </article>
    <article class="tile ptile t-pt" id="punto" data-reveal>
      <div class="ptile-copy">
        <p class="soon">{pt["soon"]} · {" · ".join(pt["tags"])}</p>
        <div class="product-head"><img src="{PUNTO_ICON}" width="56" height="56" alt=""><h2 class="big">Punto.</h2></div>
        <p class="line">{pt["line"]}</p>
        <p>{t["pt_p"]}</p>
        {checks(t["pt_checks"])}
      </div>
      <div class="days" aria-hidden="true">{days}</div>
    </article>
  </div>
</section>

<section class="where" aria-labelledby="plat-title">
  <div class="container">
    <div class="where-head" data-reveal>
      <h2 class="big" id="plat-title">{t["plat_h"]}</h2>
      <p>{t["plat_p"]}</p>
    </div>
    <ol class="where-list">{plats}</ol>
  </div>
</section>

{cta_band(lang, t["cta_h"], t["cta_p"], t["cta_b"], "mailto:feedback@utibits.com")}"""
    path = f"{p}/products/"
    return path, document(lang, path, t["title"], t["desc"], body, motion=True)


# ---------------------------------------------------------------- about

def about(lang):
    p = prefix(lang)
    if lang == "en":
        t = dict(
            title="About us, UTIBITS.", desc="Who we are: UTIBITS., a small studio founded in November 2026 by Lorenzo Cuoco. Our name, our idea and the seven rules every tool follows.",
            h1="A home for small, useful tools.", lede="We make simple tools that solve everyday problems with as little effort from you as possible.",
            cta="Our seven rules", cta2="Write to us",
            name_h="What our name means",
            parts=[("UTI", False, "<strong>uti</strong> is Latin for “to use”. It is where words like <em>useful</em> and <em>utility</em> come from."),
                   ("BITS", False, "<strong>bits</strong> are small pieces. Each tool is one: small, focused on one job."),
                   ("", True, "<strong>The full stop</strong> closes the name like a finished sentence: nothing extra after it. Our products carry it too.")],
            name_sum="Put together: small tools, made to be used. Nothing more.",
            idea_h="Why we started",
            idea=["UTIBITS. gives a common home to different projects that share the same principles. Each tool solves a different problem, but they all follow the same rules: simplicity, order, and respect for your time and your data.",
                  "When a tool carries the UTIBITS. name, you know what to expect from it, and that you can count on it."],
            quote="When no tool really solves a problem, we build one that does, and make it available to anyone with the same problem.",
            mv=[("idea", "What we do", "Simple, well-ordered digital tools for everyday problems. Each one covers one area well, with no extra features to distract you. No subscriptions, no ads, no pushy notifications."),
                ("improve", "Where we are going", "A collection of tools that belong together, that you recognise at first glance, and that show software can be useful, honest and pleasant without asking for your attention or your data.")],
            rules_h="Seven rules, in every tool", rules_p="Every rule comes with a question. If the answer is no, the choice changes.",
            prom_h="What you can count on", prom_p="Few promises, always kept.",
            who_h="Who is behind it",
            who="UTIBITS. was founded in November 2026",
            who_by="by Lorenzo Cuoco, an independent software developer and Computer Science student at the University of Bologna.",
            who_p="We are small on purpose: the same person who builds the tools reads your emails. Our answers are signed “The UTIBITS. team”.",
        )
    else:
        t = dict(
            title="Chi siamo, UTIBITS.", desc="Chi siamo: UTIBITS., un piccolo studio fondato a novembre 2026 da Lorenzo Cuoco. Il nostro nome, la nostra idea e le sette regole di ogni strumento.",
            h1="Una casa per piccoli strumenti utili.", lede="Creiamo strumenti semplici che risolvono problemi di tutti i giorni con il minimo sforzo da parte tua.",
            cta="Le sette regole", cta2="Scrivici",
            name_h="Cosa vuol dire il nostro nome",
            parts=[("UTI", False, "<strong>uti</strong> in latino vuol dire “usare”. Da qui vengono parole come <em>utile</em> e <em>utilità</em>."),
                   ("BITS", False, "<strong>bits</strong> sono piccoli pezzi. Ogni strumento è uno di questi: piccolo, dedicato a un compito solo."),
                   ("", True, "<strong>Il punto finale</strong> chiude il nome come una frase compiuta: dopo, niente di superfluo. Lo portano anche i nostri prodotti.")],
            name_sum="Messi insieme: piccoli strumenti, fatti per essere usati. Niente di più.",
            idea_h="Perché siamo nati",
            idea=["UTIBITS. dà una casa comune a progetti diversi che condividono gli stessi principi. Ogni strumento risolve un problema diverso, ma tutti seguono le stesse regole: semplicità, ordine, rispetto del tuo tempo e dei tuoi dati.",
                  "Quando uno strumento porta la firma UTIBITS., sai cosa aspettarti e sai di poterci contare."],
            quote="Quando nessuno strumento risolve davvero un problema, ne costruiamo uno che lo fa e lo mettiamo a disposizione di chi ha lo stesso problema.",
            mv=[("idea", "Cosa facciamo", "Strumenti digitali semplici e ordinati per i problemi di tutti i giorni. Ognuno copre bene un ambito, senza funzioni superflue che distraggono. Niente abbonamenti, niente pubblicità, niente notifiche invadenti."),
                ("improve", "Dove vogliamo arrivare", "Una raccolta di strumenti coerenti tra loro, che si riconoscono al primo sguardo e che dimostrano che il software può essere utile, onesto e piacevole senza chiederti attenzione o dati.")],
            rules_h="Sette regole, in ogni strumento", rules_p="Ogni regola ha una domanda di controllo. Se la risposta è no, la scelta si cambia.",
            prom_h="Su cosa puoi contare", prom_p="Poche promesse, mantenute sempre.",
            who_h="Chi c'è dietro",
            who="UTIBITS. è stato fondato a novembre 2026",
            who_by="da Lorenzo Cuoco, sviluppatore indipendente e studente di Informatica all'Università di Bologna.",
            who_p="Siamo piccoli per scelta: chi costruisce gli strumenti è anche chi legge le tue email. Le nostre risposte sono firmate “Il team UTIBITS.”",
        )
    parts = ""
    for i, (word, dot, gloss) in enumerate(t["parts"]):
        cls = "name-part dot-part" if dot else "name-part"
        parts += f'<div class="{cls}" data-reveal style="--i:{i}">{name_word(word, dot=dot) if word or dot else ""}<div class="rule-line"></div><p>{gloss}</p></div>'
    mv = "".join(f'<article class="tile mv-{i}" data-reveal style="--i:{i}"><h3 class="big">{h}</h3><p>{d}</p></article>' for i, (_, h, d) in enumerate(t["mv"]))
    proms = "".join(f'<li data-reveal style="--i:{i % 3}"><strong>{n}</strong><span>{d}</span></li>' for i, (n, d) in enumerate(PROMISES[lang]))
    body = f"""{page_lead(t["h1"], t["lede"], f'<a class="button" href="#principles">{t["cta"]}</a><a class="button secondary" href="{p}/contact/">{t["cta2"]}</a>', symbol_art())}

<section class="name-sec" id="name" aria-labelledby="name-title">
  <div class="container">
    <h2 class="kicker" id="name-title">{t["name_h"]}</h2>
    <div class="name-diagram">{parts}</div>
    <p class="name-sum big" data-reveal>{t["name_sum"]}</p>
  </div>
</section>

<section class="idea-band" id="idea" aria-labelledby="idea-title">
  <div class="container">
    <h2 class="kicker" id="idea-title">{t["idea_h"]}</h2>
    <blockquote class="say big"><p data-words>{t["quote"]}</p></blockquote>
    <div class="idea-prose" data-reveal>{"".join(f"<p>{x}</p>" for x in t["idea"])}</div>
  </div>
</section>

<section class="mv" aria-label="{t["idea_h"]}">
  <div class="container pair-tiles">{mv}</div>
</section>

<div class="scene scene-rules">
<section class="rules-run" id="principles" aria-labelledby="rules-title">
  <div class="container rules-head">
    <h2 class="big" id="rules-title">{t["rules_h"]}</h2>
    <div><p>{t["rules_p"]}</p></div>
  </div>
  {rules_track(lang)}
</section>
</div>

<section class="promises-sec" id="promises" aria-labelledby="promises-title">
  <div class="container">
    <div class="where-head" data-reveal>
      <h2 class="big" id="promises-title">{t["prom_h"]}</h2>
      <p>{t["prom_p"]}</p>
    </div>
    <ul class="promise-grid">{proms}</ul>
  </div>
</section>

<section class="who" id="who" aria-labelledby="who-title">
  <div class="container">
    <h2 class="kicker" id="who-title">{t["who_h"]}</h2>
    <p class="statement big" data-reveal>{t["who"]}</p>
    <p class="who-by" data-reveal>{t["who_by"]}</p>
    <p class="who-p" data-reveal>{t["who_p"]}</p>
  </div>
</section>

{cta_band(lang)}"""
    path = f"{p}/about/"
    return path, document(lang, path, t["title"], t["desc"], body, motion=True)


# ---------------------------------------------------------------- contact

def contact(lang):
    p = prefix(lang)
    if lang == "en":
        t = dict(
            title="Contact, UTIBITS.", desc="Write to UTIBITS.: help with a tool, ideas, privacy questions or anything else. We reply as soon as we can.",
            h1="Write to us", lede="A person reads every email and answers as soon as possible.",
            cards=[("help", "Help with a tool", "support@utibits.com", "Something not working, or a question about JustOne."),
                   ("idea", "Ideas and feedback", "feedback@utibits.com", "A feature you would like, or a problem a tool could solve."),
                   ("lock", "Privacy", "privacy@utibits.com", "Questions about your data and our privacy policies."),
                   ("studio", "The studio", "bit@utibits.com", "Everything else.")],
            more_h="Before you write", more=[("help", "If you use JustOne.", f'Many answers are already on its <a href="{p}/justone/support/">support page</a>.'),
                                             ("message", "Italian or English", "Write in the language you prefer. We answer in the same one."),
                                             ("lock", "No account needed", "We never ask for an account to answer you.")],
        )
    else:
        t = dict(
            title="Contatti, UTIBITS.", desc="Scrivi a UTIBITS.: aiuto con uno strumento, idee, domande sulla privacy o altro. Rispondiamo il prima possibile.",
            h1="Scrivici", lede="Ogni email la legge una persona, che ti risponde il prima possibile.",
            cards=[("help", "Aiuto con uno strumento", "support@utibits.com", "Qualcosa non funziona, o una domanda su JustOne."),
                   ("idea", "Idee e suggerimenti", "feedback@utibits.com", "Una funzione che vorresti, o un problema che uno strumento potrebbe risolvere."),
                   ("lock", "Privacy", "privacy@utibits.com", "Domande sui tuoi dati e sulle nostre informative."),
                   ("studio", "Lo studio", "bit@utibits.com", "Per tutto il resto.")],
            more_h="Prima di scrivere", more=[("help", "Se usi JustOne.", f'Molte risposte sono già nella sua <a href="{p}/justone/support/">pagina di supporto</a>.'),
                                              ("message", "Italiano o inglese", "Scrivi nella lingua che preferisci. Rispondiamo nella stessa."),
                                              ("lock", "Nessun account", "Non ti chiediamo mai un account per risponderti.")],
        )
    cards = "".join(
        f'<a class="mail-tile m-{i}" href="mailto:{m}"><span class="what">{w}</span><span class="addr">{m}</span><span class="note">{n}</span></a>'
        for i, (_, w, m, n) in enumerate(t["cards"])
    )
    more = "".join(f"<li>{icon(k)}<strong>{h}</strong><span>{d}</span></li>" for k, h, d in t["more"])
    body = f"""{page_lead(t["h1"], t["lede"], '<a class="button" href="mailto:support@utibits.com">support@utibits.com</a>', bubble(), "lead-contact")}

<section class="mails" aria-label="{t["h1"]}">
  <div class="container mail-grid">{cards}</div>
</section>

<section class="facts-sec" aria-labelledby="more-title">
  <div class="container">
    <h2 class="kicker" id="more-title">{t["more_h"]}</h2>
    <ul class="facts">{more}</ul>
  </div>
</section>"""
    path = f"{p}/contact/"
    return path, document(lang, path, t["title"], t["desc"], body)


# ---------------------------------------------------------------- JustOne. overview

def justone(lang):
    p = prefix(lang)
    if lang == "en":
        t = dict(
            title="JustOne. Watch one. Not the next.",
            desc="JustOne. is a Chrome extension that lets you watch the short video you opened and stops scrolling to the next one. Free, private, no tracking.",
            h1="Watch one. Not the next.",
            lede="JustOne. stops the scroll to the next Short, Reel or TikTok.",
            cta="How to get it", cta2="How it works",
            how_h="Every way to the next video, stopped",
            stops=[("mouse", "Mouse wheel"), ("touchpad", "Touchpad"), ("keys", "Arrow and Page keys"), ("swipe", "Swipe"), ("next", "Next buttons"), ("auto", "Autoscroll")],
            how_after="The video you opened keeps working: play, pause, sound, likes and comments. If it changes anyway, JustOne. brings you back.",
            feeds_h="Four short-video feeds", feeds_p="Home feeds, profiles, search and messages stay free.",
            feeds=["YouTube Shorts", "Instagram Reels", "TikTok", "Facebook Reels"],
            react_h="You choose how it says stop",
            reactions=[("block", "Block", "Scrolling stops and a short notice appears in the middle of the video."),
                       ("back", "Go back", "You return to the page you came from."),
                       ("message", "Your message", "A pop-up with a reminder you write asks what to do.")],
            glance_h="Everything at a glance", glance_cap="The JustOne. popup, in the browser toolbar.",
            glance_alt="JustOne. popup: 29 scrolls avoided today, a 1-day strict mode streak and all four sites on.",
            glance=[("chart", "Scrolls avoided", "Today, and over the last 7 days."), ("flame", "Your streak", "Days in a row in strict mode, and your best."), ("toggle", "Your sites", "Which ones are on, in one list.")],
            unlock_h="Loosening takes a night", unlock_cap="Changes waiting for midnight, in the settings. You can cancel each one.",
            unlock_alt="JustOne. settings: two changes that apply from midnight, each with a Cancel button, and strict mode off.",
            points=[("time", "Short unlocks, in minutes or in videos", "With a daily limit you choose. There are none until you set one."),
                    ("moon", "Loosening starts at midnight", "Turning a site off or raising a limit applies from the next day. Stricter changes apply at once."),
                    ("lock", "Strict mode", "No unlocks and no looser rules. Every day it stays on adds to your streak.")],
            priv_h="Your data stays yours",
            priv_p="JustOne. has no accounts and sends nothing over the internet. Your settings stay in your browser (if you use Chrome sync, Chrome copies them to your other devices), and your statistics stay on this device.",
            priv_link="Read the privacy policy",
            inst_h="Get JustOne.", inst_p="Free, for Google Chrome on a computer, in English and Italian.",
            inst_fill="Chrome Web Store link coming with the release",
            inst_help="Have a question?", inst_help_link="Read the answers",
        )
    else:
        t = dict(
            title="JustOne. Guardane uno. Non il prossimo.",
            desc="JustOne. è un'estensione per Chrome: guardi il video breve che hai aperto, il passaggio al successivo resta bloccato. Gratuita, senza tracciamento.",
            h1="Guardane uno. Non il prossimo.",
            lede="JustOne. ferma lo scorrimento verso il prossimo Short, Reel o TikTok.",
            cta="Come averlo", cta2="Come funziona",
            how_h="Ogni strada per il prossimo video, bloccata",
            stops=[("mouse", "Rotella del mouse"), ("touchpad", "Touchpad"), ("keys", "Frecce e tasti Pag"), ("swipe", "Swipe"), ("next", "Pulsanti avanti"), ("auto", "Scorrimento automatico")],
            how_after="Il video che hai aperto funziona come sempre: play, pausa, audio, like e commenti. Se cambia comunque, JustOne. ti riporta indietro.",
            feeds_h="Quattro feed di video brevi", feeds_p="Home, profili, ricerca e messaggi restano liberi.",
            feeds=["YouTube Shorts", "Instagram Reels", "TikTok", "Facebook Reels"],
            react_h="Scegli tu come ti ferma",
            reactions=[("block", "Blocca", "Lo scorrimento si ferma e compare un breve avviso al centro del video."),
                       ("back", "Torna indietro", "Torni alla pagina da cui eri entrato."),
                       ("message", "Il tuo messaggio", "Un pop-up con un promemoria scritto da te ti chiede cosa fare.")],
            glance_h="Tutto a colpo d'occhio", glance_cap="Il popup di JustOne., nella barra del browser.",
            glance_alt="Popup di JustOne.: 29 scroll evitati oggi, una serie di 1 giorno in modalità rigorosa e tutti e quattro i siti attivi.",
            glance=[("chart", "Scroll evitati", "Oggi e negli ultimi 7 giorni."), ("flame", "La tua serie", "Giorni di fila in modalità rigorosa, e il record."), ("toggle", "I tuoi siti", "Quali sono attivi, in un elenco.")],
            unlock_h="Allentare costa una notte", unlock_cap="Le modifiche in attesa della mezzanotte, nelle impostazioni. Puoi annullarle una per una.",
            unlock_alt="Impostazioni di JustOne.: due modifiche che valgono da mezzanotte, ognuna con il pulsante Annulla, e la modalità rigorosa spenta.",
            points=[("time", "Sblocchi brevi, a minuti o a video", "Con un limite giornaliero scelto da te. Finché non lo imposti, non ce ne sono."),
                    ("moon", "Allentare vale da mezzanotte", "Spegnere un sito o alzare un limite vale dal giorno dopo. Le modifiche più severe valgono subito."),
                    ("lock", "Modalità rigorosa", "Niente sblocchi e niente regole più morbide. Ogni giorno in cui resta accesa allunga la tua serie.")],
            priv_h="I tuoi dati restano tuoi",
            priv_p="JustOne. non ha account e non invia niente su internet. Le impostazioni restano nel tuo browser (se usi la sincronizzazione di Chrome, Chrome le copia sugli altri tuoi dispositivi) e le statistiche su questo dispositivo.",
            priv_link="Leggi l'informativa sulla privacy",
            inst_h="Installa JustOne.", inst_p="Gratuito, per Google Chrome su computer, in italiano e in inglese.",
            inst_fill="Il link al Chrome Web Store arriva con l'uscita",
            inst_help="Hai qualche domanda?", inst_help_link="Leggi le risposte",
        )
    # The product page pattern (the base for the next products): a lead on the night field with the product
    # working, what it stops, where it works, the choices, two screenshots on the product colour, the privacy
    # note on the night field, and the install band in the product colour.
    stops = "".join(f'<li data-reveal style="--i:{i % 3}">{icon(k)}<span>{n}</span></li>' for i, (k, n) in enumerate(t["stops"]))
    feeds = "".join(f"<li>{mini_phone()}<span>{f}</span></li>" for f in t["feeds"])
    reactions = "".join(f'<li class="c-{i}" data-reveal style="--i:{i}">{icon(k)}<strong>{n}</strong><span>{d}</span></li>' for i, (k, n, d) in enumerate(t["reactions"]))
    pts = lambda items: '<ul class="points">' + "".join(f"<li>{icon(k)}<div><strong>{n}</strong><span>{d}</span></div></li>" for k, n, d in items) + "</ul>"
    shot = lambda src, w, h, cap, alt: (f'<figure class="shot" data-reveal style="--i:1"><img src="{src}" width="{w}" height="{h}" alt="{alt}" loading="lazy">'
                                   f'<figcaption>{cap}</figcaption></figure>')
    kind = " · ".join(PRODUCTS[lang]["justone"]["tags"])
    body = f"""<section class="plead field-night" aria-labelledby="hero-title">
  <div class="container">
    <div class="lead-text">
      <p class="eyebrow"><img src="{JUSTONE_ICON}" width="28" height="28" alt="">JustOne. · {kind}</p>
      <h1 class="big" id="hero-title">{headline(t["h1"])}</h1>
      <p class="lede">{t["lede"]}</p>
      <div class="actions">
        <a class="button" href="#install">{t["cta"]}</a>
        <a class="button secondary" href="#how">{t["cta2"]}</a>
      </div>
    </div>
    {feed_phone(PILL[lang])}
  </div>
</section>

<section class="pstops" id="how" aria-labelledby="how-title">
  <div class="container">
    <h2 class="big" id="how-title" data-reveal>{t["how_h"]}</h2>
    <ul class="stops">{stops}</ul>
    <p class="after">{t["how_after"]}</p>
  </div>
</section>

<section class="pfeeds" id="feeds" aria-labelledby="feeds-title">
  <div class="container">
    <div class="where-head" data-reveal><h2 class="big" id="feeds-title">{t["feeds_h"]}</h2><p>{t["feeds_p"]}</p></div>
    <ul class="feed-list">{feeds}</ul>
  </div>
</section>

<section class="pchoice" id="reactions" aria-labelledby="react-title">
  <div class="container">
    <h2 class="big" id="react-title" data-reveal>{t["react_h"]}</h2>
    <ul class="choice">{reactions}</ul>
  </div>
</section>

<section class="pshot" id="glance" aria-labelledby="glance-title">
  <div class="container split">
    <div data-reveal>
      <h2 class="big" id="glance-title">{t["glance_h"]}</h2>
      {pts(t["glance"])}
    </div>
    {shot(f"/assets/images/justone-popup-{lang}.png", 800, 1076, t["glance_cap"], t["glance_alt"])}
  </div>
</section>

<section class="pshot" id="unlock" aria-labelledby="unlock-title">
  <div class="container split flip">
    <div data-reveal>
      <h2 class="big" id="unlock-title">{t["unlock_h"]}</h2>
      {pts(t["points"])}
    </div>
    {shot(f"/assets/images/justone-options-{lang}.png", 760, 1104, t["unlock_cap"], t["unlock_alt"])}
  </div>
</section>

<section class="pnote field-night" id="privacy" aria-labelledby="priv-title">
  <div class="container">
    <h2 class="big" id="priv-title" data-reveal>{t["priv_h"]}</h2>
    <p>{t["priv_p"]}</p>
    <p><a class="link" href="{p}/justone/privacy/">{t["priv_link"]}</a></p>
  </div>
</section>

<section class="pinstall" id="install" aria-labelledby="install-title">
  <div class="container">
    <img class="product-mark" src="{JUSTONE_ICON}" width="96" height="96" alt="">
    <h2 class="big" id="install-title">{headline(t["inst_h"])}</h2>
    <p class="lede">{t["inst_p"]}</p>
    <span class="fill" data-fill="store-link">{t["inst_fill"]}</span>
    <p>{t["inst_help"]} <a class="link" href="{p}/justone/support/">{t["inst_help_link"]}</a></p>
  </div>
</section>"""
    path = f"{p}/justone/"
    return path, document(lang, path, t["title"], t["desc"], body, product=True, motion=True)


# ---------------------------------------------------------------- documents

SUMMARY = {
    ("en", "privacy"): [("lock", "No data collected", "No accounts, no ads, no analytics, no tracking."),
                        ("computer", "It stays in your browser", "Settings stay in your browser, counts on this device. If you use browser sync, it copies your settings to your other devices."),
                        ("trash", "Remove it, and it is gone", "Uninstalling JustOne. deletes what it kept.")],
    ("it", "privacy"): [("lock", "Nessun dato raccolto", "Niente account, pubblicità, statistiche o tracciamento."),
                        ("computer", "Resta nel tuo browser", "Le impostazioni restano nel browser, i conteggi su questo dispositivo. Se usi la sincronizzazione del browser, le copia sugli altri tuoi dispositivi."),
                        ("trash", "Lo rimuovi, e sparisce", "Disinstallare JustOne. cancella ciò che aveva salvato.")],
    ("en", "terms"): [("check", "Free, for personal use", "On your own devices, for yourself."),
                      ("doc", "Provided as is", "We work to keep it running well, without guarantees."),
                      ("law", "Your rights stay", "The consumer law of where you live still applies.")],
    ("it", "terms"): [("check", "Gratis, per uso personale", "Sui tuoi dispositivi, per te."),
                      ("doc", "Così com'è", "Lavoriamo perché funzioni bene, senza garanzie."),
                      ("law", "I tuoi diritti restano", "Valgono le norme per i consumatori del tuo paese.")],
    ("en", "support"): [("mail", "Write to support", 'At <a href="mailto:support@utibits.com">support@utibits.com</a>. We reply as soon as we can.'),
                        ("idea", "Ideas welcome", 'Send them to <a href="mailto:feedback@utibits.com">feedback@utibits.com</a>.'),
                        ("help", "Answers below", "The most common questions, one click away.")],
    ("it", "support"): [("mail", "Scrivi al supporto", 'A <a href="mailto:support@utibits.com">support@utibits.com</a>. Rispondiamo il prima possibile.'),
                        ("idea", "Idee benvenute", 'Mandale a <a href="mailto:feedback@utibits.com">feedback@utibits.com</a>.'),
                        ("help", "Risposte qui sotto", "Le domande più frequenti, a un clic.")],
}


def slug(text):
    s = re.sub(r"<[^>]+>", "", text).lower()
    s = re.sub(r"[^a-z0-9àèéìòù]+", "-", s).strip("-")
    return s


def doc_page(lang, kind, title, desc, inner):
    """Wraps a document: hero with title and date, three points in short, an index, numbered sections."""
    ui = UI[lang]
    p = prefix(lang)
    h1 = re.search(r"<h1>(.*?)</h1>", inner).group(1)
    updated = re.search(r'<p class="updated">(.*?)</p>', inner)
    intro = re.search(r'<p class="intro">(.*?)</p>', inner, re.S)
    rest = re.sub(r"<h1>.*?</h1>\s*", "", inner, count=1)
    rest = re.sub(r'<p class="updated">.*?</p>\s*', "", rest, count=1)
    rest = re.sub(r'<p class="intro">.*?</p>\s*', "", rest, count=1, flags=re.S)
    if kind == "support":
        rest = re.sub(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", r'<details class="faq"><summary>\1</summary><p>\2</p></details>', rest)
    toc = []

    def number(m):
        text = re.sub(r"^\d+\.\s*", "", m.group(1))
        n = len(toc) + 1
        hid = slug(text)
        toc.append((hid, n, text))
        return f'<h2 id="{hid}">{text}</h2>'

    rest = re.sub(r"<h2>(.*?)</h2>", number, rest)
    summary = "".join(f"<li>{icon(k)}<strong>{h}</strong><span>{d}</span></li>" for k, h, d in SUMMARY[(lang, kind)])
    if len(toc) >= 3:
        links = "".join(f'<li><a href="#{hid}"><span class="num">{n:02d}</span><span>{text}</span></a></li>' for hid, n, text in toc)
        aside = f'<nav class="toc" aria-labelledby="toc-title" data-toc><p id="toc-title">{ui["toc"]}</p><ol>{links}</ol></nav>'
        layout = "doc-layout"
    else:
        aside, layout = "", "doc-layout single"
    body = f"""<section class="doc-hero" aria-labelledby="doc-title">
  <div class="container">
    <div>
      <p class="kind"><img src="{JUSTONE_ICON}" width="28" height="28" alt="">JustOne.</p>
      <h1 class="big" id="doc-title">{h1}</h1>
      {f'<p class="updated">{updated.group(1)}</p>' if updated else ""}
      {f'<p class="intro">{intro.group(1)}</p>' if intro else ""}
    </div>
    <div class="doc-mark">{family_mark("justone")}</div>
  </div>
</section>

<section class="summary-wrap" aria-labelledby="short-title">
  <div class="container">
    <h2 class="kicker" id="short-title">{ui["in_short"]}</h2>
    <ul class="summary">{summary}</ul>
  </div>
</section>

<div class="container {layout}">
  {aside}
  <article class="doc-body">
{rest}
  </article>
</div>"""
    path = f"{p}/justone/{kind}/"
    return path, document(lang, path, title, desc, body, product=True)


def privacy(lang):
    if lang == "en":
        inner = f"""<h1>Privacy</h1>
<p class="updated">Last updated on {UPDATED["en"]}</p>
<p class="intro">JustOne. is a UTIBITS. project. In short: <strong>we don't collect any data about you.</strong> No accounts, no ads, no analytics, no tracking.</p>

<h2>What stays on your device</h2>
<p>JustOne. only stores what it needs to work: your settings (the sites it guards, how it reacts, your message, the unlock limits, strict mode and your best streak), the unlocks you used today, and how many scroll attempts it blocked each day on each site, for the last 30 days. No video, address or content is recorded.</p>
<p>This data stays in your browser. We don't receive it, we can't see it and we don't share it with anyone.</p>
<p>If you have turned on sync in your browser, your settings may be copied to your other devices through that service, under its own terms. We have no access to that data.</p>
<p>During an unlock “for N videos”, JustOne. keeps the identifiers of the videos you reached (for example the ID of a YouTube video), on your device only, to tell new videos from ones you already saw. They are deleted when the unlock ends, or at the end of the day.</p>

<h2>Pages the extension reads</h2>
<p>To work, JustOne. acts on pages of YouTube, Instagram, TikTok and Facebook. It reads the address of the page and finds the video on screen, to know whether you are on a short-video feed. The content of these pages is processed only on your device and is never sent to us or anyone else.</p>

<h2>Permissions</h2>
<table>
<thead><tr><th scope="col">Permission</th><th scope="col">Why it's needed</th></tr></thead>
<tbody>
<tr><td>storage</td><td>Keeps your settings and the states described above.</td></tr>
<tr><td>alarms</td><td>Updates the unlock badge and applies the changes you scheduled for midnight.</td></tr>
<tr><td>scripting</td><td>After an install or an update, puts JustOne. back into tabs of the supported sites that are already open.</td></tr>
<tr><td>Access to youtube.com, instagram.com, tiktok.com and facebook.com</td><td>Blocks scrolling on those sites only.</td></tr>
</tbody>
</table>

<h2>What we don't do</h2>
<ul>
<li>We don't sell, rent or share data.</li>
<li>We don't use ads or tracking tools, and JustOne. makes no network requests.</li>
<li>We don't build profiles or make automated decisions about you.</li>
</ul>

<h2>The store you downloaded JustOne. from</h2>
<p>The store you download the extension from may collect information about the download and how the extension runs (for example anonymous statistics or crash reports) under its own privacy policy. That data is handled by the store, not by us.</p>

<h2>Deleting your data</h2>
<p>You can delete everything at any time by removing JustOne. from your browser: since the data lives only on your device, it goes away with it. A copy synced by your browser follows that service: you can delete it together with your other sync data.</p>

<h2>Children</h2>
<p>JustOne. doesn't collect data from anyone, so it doesn't collect data from children or teenagers either.</p>

<h2>This website</h2>
<p>This website uses no cookies, no analytics and no content from third parties. The service that hosts it may keep technical logs of visits under its own policy.</p>

<h2>Changes</h2>
<p>If JustOne. ever changes how it handles data, we'll update this page and the date at the top before the change takes effect. If the change involves data leaving your device, we'll also tell you inside the extension.</p>

<h2>Contact</h2>
<p>For any privacy question: <a href="mailto:privacy@utibits.com">privacy@utibits.com</a>.</p>"""
        return doc_page(lang, "privacy", "JustOne. privacy policy", "Privacy policy of JustOne.: we don't collect any data about you. No accounts, no ads, no analytics, no tracking.", inner)
    inner = f"""<h1>Privacy</h1>
<p class="updated">Ultimo aggiornamento: {UPDATED["it"]}</p>
<p class="intro">JustOne. è un progetto di UTIBITS. In breve: <strong>non raccogliamo dati su di te.</strong> Niente account, niente pubblicità, niente statistiche, niente tracciamento.</p>

<h2>Cosa resta sul tuo dispositivo</h2>
<p>JustOne. salva solo quello che serve a funzionare: le tue impostazioni (i siti protetti, come reagisce, il tuo messaggio, i limiti di sblocco, la modalità rigorosa e il record della serie), gli sblocchi usati oggi e quanti tentativi di scorrere ha bloccato ogni giorno su ogni sito, negli ultimi 30 giorni. Nessun video, indirizzo o contenuto viene registrato.</p>
<p>Questi dati restano nel tuo browser. Non li riceviamo, non li vediamo e non li condividiamo con nessuno.</p>
<p>Se hai attivato la sincronizzazione del tuo browser, le impostazioni possono essere copiate sugli altri tuoi dispositivi attraverso quel servizio, secondo le sue regole. Noi non abbiamo accesso a quei dati.</p>
<p>Durante uno sblocco “per N video”, JustOne. conserva gli identificativi dei video raggiunti (per esempio l'ID di un video di YouTube), solo sul tuo dispositivo, per distinguere i video nuovi da quelli già visti. Vengono cancellati alla fine dello sblocco o del giorno.</p>

<h2>Pagine che l'estensione legge</h2>
<p>Per funzionare, JustOne. agisce sulle pagine di YouTube, Instagram, TikTok e Facebook. Legge l'indirizzo della pagina e individua il video sullo schermo, per sapere se sei in un feed di video brevi. Il contenuto di queste pagine viene elaborato solo sul tuo dispositivo e non viene mai inviato a noi né ad altri.</p>

<h2>Permessi</h2>
<table>
<thead><tr><th scope="col">Permesso</th><th scope="col">Perché serve</th></tr></thead>
<tbody>
<tr><td>storage</td><td>Conserva le impostazioni e gli stati descritti sopra.</td></tr>
<tr><td>alarms</td><td>Aggiorna il badge dello sblocco e applica le modifiche programmate per mezzanotte.</td></tr>
<tr><td>scripting</td><td>Dopo un'installazione o un aggiornamento, rimette JustOne. nelle schede dei siti supportati già aperte.</td></tr>
<tr><td>Accesso a youtube.com, instagram.com, tiktok.com e facebook.com</td><td>Blocca lo scorrimento solo su quei siti.</td></tr>
</tbody>
</table>

<h2>Cosa non facciamo</h2>
<ul>
<li>Non vendiamo, non affittiamo e non condividiamo dati.</li>
<li>Non usiamo pubblicità né strumenti di tracciamento, e JustOne. non fa richieste di rete.</li>
<li>Non creiamo profili e non prendiamo decisioni automatiche su di te.</li>
</ul>

<h2>Lo store da cui hai scaricato JustOne.</h2>
<p>Lo store da cui scarichi l'estensione può raccogliere informazioni sul download e sul funzionamento (per esempio statistiche anonime o segnalazioni di errore) secondo la propria informativa. Si tratta di dati gestiti dallo store, non da noi.</p>

<h2>Cancellare i tuoi dati</h2>
<p>Puoi cancellare tutto in qualsiasi momento rimuovendo JustOne. dal browser: dato che i dati sono solo sul tuo dispositivo, spariscono insieme all'estensione. Una copia sincronizzata dal browser segue quel servizio: puoi cancellarla insieme agli altri dati sincronizzati.</p>

<h2>Bambini</h2>
<p>JustOne. non raccoglie dati di nessuno, quindi neanche di bambini e ragazzi.</p>

<h2>Questo sito</h2>
<p>Questo sito non usa cookie, statistiche né contenuti di terzi. Il servizio che lo ospita può conservare registri tecnici delle visite secondo le sue regole.</p>

<h2>Modifiche</h2>
<p>Se un giorno JustOne. cambierà il modo in cui tratta i dati, aggiorneremo questa pagina e la data in alto prima che il cambiamento sia attivo. Se il cambiamento riguarderà dati che lasciano il dispositivo, te lo diremo anche dentro l'estensione.</p>

<h2>Contatti</h2>
<p>Per qualsiasi domanda sulla privacy: <a href="mailto:privacy@utibits.com">privacy@utibits.com</a>.</p>"""
    return doc_page(lang, "privacy", "Privacy di JustOne.", "Informativa sulla privacy di JustOne.: non raccogliamo dati su di te. Niente account, niente pubblicità, niente statistiche, niente tracciamento.", inner)


def terms(lang):
    if lang == "en":
        inner = f"""<h1>Terms of use</h1>
<p class="updated">Last updated on {UPDATED["en"]}</p>
<p class="intro">JustOne. is a UTIBITS. project. By using it you agree to these terms. They're short on purpose.</p>
<h2>1. Use</h2>
<p>You can use JustOne. for free, for personal purposes, on your own devices. You may not resell it, redistribute it as your own, or use it for illegal activities or to harm others.</p>
<h2>2. Free, as is</h2>
<p>JustOne. is free and provided “as is”. We do our best to make it work well, but we can't guarantee that it will always be available, error-free or suited to every need. We may change it, update it or stop distributing it at any time.</p>
<h2>3. Liability</h2>
<p>To the extent permitted by law, we are not liable for indirect damages arising from the use of, or inability to use, JustOne., such as the loss of data stored on your device. Your statutory consumer rights always remain unaffected.</p>
<h2>4. Other sites and services</h2>
<p>JustOne. works on top of sites and services that are not ours. We don't control them and we are not affiliated with them: their names are used only to describe where the extension works. If they change, JustOne. may partly stop working until we update it.</p>
<h2>5. Name and brand</h2>
<p>The name UTIBITS., the name JustOne., the logos and the artwork belong to their authors. You may not use them in a way that suggests our involvement or endorsement.</p>
<h2>6. Privacy</h2>
<p>How we handle (or rather, don't collect) data is explained in the <a href="/justone/privacy/">privacy policy</a>.</p>
<h2>7. Changes</h2>
<p>If we change these terms we update the date at the top. If the changes are significant, we also say so inside the extension or on this website.</p>
<h2>8. Governing law</h2>
<p>These terms are governed by Italian law. If you are a consumer, the more favorable rules of the country where you live and the courts of your place of residence still apply.</p>
<h2>9. Contact</h2>
<p>Questions or reports: <a href="mailto:support@utibits.com">support@utibits.com</a>.</p>"""
        return doc_page(lang, "terms", "JustOne. terms of use", "Terms of use of JustOne., a free extension by UTIBITS.", inner)
    inner = f"""<h1>Termini d'uso</h1>
<p class="updated">Ultimo aggiornamento: {UPDATED["it"]}</p>
<p class="intro">JustOne. è un progetto di UTIBITS. Usandolo accetti questi termini. Sono brevi apposta.</p>
<h2>1. Uso</h2>
<p>Puoi usare JustOne. gratuitamente, per scopi personali, sui tuoi dispositivi. Non puoi rivenderlo, ridistribuirlo come se fosse tuo, né usarlo per attività illegali o per danneggiare altri.</p>
<h2>2. Gratuito, così com'è</h2>
<p>JustOne. è gratuito e viene offerto “così com'è”. Facciamo del nostro meglio perché funzioni bene, ma non possiamo garantire che sia sempre disponibile, privo di errori o adatto a ogni esigenza. Possiamo modificarlo, aggiornarlo o smettere di distribuirlo in qualsiasi momento.</p>
<h2>3. Responsabilità</h2>
<p>Nei limiti consentiti dalla legge, non siamo responsabili di danni indiretti derivanti dall'uso o dall'impossibilità di usare JustOne., come la perdita di dati salvati sul dispositivo. Restano sempre validi i diritti che la legge riconosce ai consumatori.</p>
<h2>4. Siti e servizi di altri</h2>
<p>JustOne. funziona sopra siti e servizi che non sono nostri. Non li controlliamo e non siamo legati a loro: i loro nomi servono solo a descrivere dove funziona l'estensione. Se cambiano, JustOne. potrebbe smettere di funzionare in parte finché non lo aggiorniamo.</p>
<h2>5. Nome e marchio</h2>
<p>Il nome UTIBITS., il nome JustOne., i loghi e la grafica appartengono ai loro autori. Non puoi usarli in modo che faccia pensare a un nostro coinvolgimento o approvazione.</p>
<h2>6. Privacy</h2>
<p>Come trattiamo (o meglio, non raccogliamo) i dati è spiegato nell'<a href="/it/justone/privacy/">informativa sulla privacy</a>.</p>
<h2>7. Modifiche</h2>
<p>Se cambiamo questi termini aggiorniamo la data in alto. Se le modifiche sono importanti, lo diciamo anche dentro l'estensione o su questo sito.</p>
<h2>8. Legge applicabile</h2>
<p>Questi termini sono regolati dalla legge italiana. Se sei un consumatore, restano valide le norme più favorevoli del paese in cui vivi e il foro del tuo luogo di residenza.</p>
<h2>9. Contatti</h2>
<p>Domande o segnalazioni: <a href="mailto:support@utibits.com">support@utibits.com</a>.</p>"""
    return doc_page(lang, "terms", "Termini d'uso di JustOne.", "Termini d'uso di JustOne., un'estensione gratuita di UTIBITS.", inner)


def support(lang):
    if lang == "en":
        qa = [
            ("Can I still watch Shorts, Reels and TikToks?", "Yes. Any video you open, from a link, a chat, a search or a thumbnail, plays normally, with sound, likes and comments. JustOne. only stops scrolling to the next one."),
            ("How do I unlock scrolling for a while?", "Click the JustOne. icon in the toolbar and press the unlock button. Unlocks are off until you set them: choose how many you want per day, and whether they last some minutes or some videos, in <strong>All settings</strong>. Raising a limit applies from the next midnight."),
            ("Why does a change wait until midnight?", "Changes that loosen blocking (turning a site off, raising a limit, changing the kind of unlock) apply from midnight, so that unlocking is never one click away. You can cancel a pending change at any time; changes that make blocking stricter apply at once."),
            ("How do I turn strict mode off?", "In <strong>All settings</strong>, press <strong>Turn off strict mode</strong> and confirm. Your streak goes back to zero; your best streak is kept."),
            ("Comments, the description or a chat do not scroll", "They should: JustOne. lets every area of the page scroll, except the feed of videos. If one does not, write to us with the site and what you were doing."),
            ("JustOne. stopped working on a site", "Sites change their pages from time to time, and JustOne. may need an update. Make sure the site is on in <strong>All settings</strong>, reload the tab, and if it still does not block, write to us: we fix it in the next version."),
            ("Which browsers does it work in?", "Google Chrome on a computer. Versions for other browsers are planned."),
            ("What data does JustOne. collect?", 'None. See the <a href="/justone/privacy/">privacy policy</a>.'),
        ]
        head = "<h1>Support</h1>"
        intro = '<p class="intro">Something not working, or a question? Write to <a href="mailto:support@utibits.com">support@utibits.com</a>: we reply as soon as we can. Ideas are welcome at <a href="mailto:feedback@utibits.com">feedback@utibits.com</a>.</p>'
        faq_h = "<h2>Frequently asked questions</h2>"
        title, desc = "JustOne. support", "Help and answers about JustOne.: unlocking, strict mode, supported sites and privacy."
    else:
        qa = [
            ("Posso ancora guardare Shorts, Reels e TikTok?", "Sì. Ogni video che apri, da un link, una chat, una ricerca o una miniatura, si guarda normalmente, con audio, like e commenti. JustOne. ferma solo il passaggio al successivo."),
            ("Come sblocco lo scorrimento per un po'?", "Clicca l'icona di JustOne. nella barra e premi il pulsante di sblocco. Gli sblocchi sono disattivati finché non li imposti: scegli quanti ne vuoi al giorno, e se durano qualche minuto o qualche video, in <strong>Tutte le impostazioni</strong>. Alzare un limite vale dalla mezzanotte."),
            ("Perché una modifica aspetta la mezzanotte?", "Le modifiche che allentano il blocco (spegnere un sito, alzare un limite, cambiare tipo di sblocco) valgono dalla mezzanotte, così per sbloccare non basta mai un clic. Puoi annullare una modifica in attesa quando vuoi; quelle che rendono il blocco più severo valgono subito."),
            ("Come spengo la modalità rigorosa?", "In <strong>Tutte le impostazioni</strong> premi <strong>Spegni la modalità rigorosa</strong> e conferma. La serie torna a zero; il record resta."),
            ("I commenti, la descrizione o una chat non scorrono", "Dovrebbero: JustOne. lascia scorrere ogni parte della pagina tranne il feed dei video. Se una non scorre, scrivici indicando il sito e cosa stavi facendo."),
            ("JustOne. ha smesso di funzionare su un sito", "I siti cambiano le loro pagine ogni tanto e JustOne. può aver bisogno di un aggiornamento. Controlla che il sito sia attivo in <strong>Tutte le impostazioni</strong>, ricarica la scheda e, se ancora non blocca, scrivici: lo sistemiamo nella versione successiva."),
            ("In quali browser funziona?", "Google Chrome su computer. Le versioni per altri browser sono previste."),
            ("Quali dati raccoglie JustOne.?", 'Nessuno. Vedi l\'<a href="/it/justone/privacy/">informativa sulla privacy</a>.'),
        ]
        head = "<h1>Supporto</h1>"
        intro = '<p class="intro">Qualcosa non funziona o hai una domanda? Scrivi a <a href="mailto:support@utibits.com">support@utibits.com</a>: rispondiamo il prima possibile. Le idee sono benvenute a <a href="mailto:feedback@utibits.com">feedback@utibits.com</a>.</p>'
        faq_h = "<h2>Domande frequenti</h2>"
        title, desc = "Supporto di JustOne.", "Aiuto e risposte su JustOne.: sblocchi, modalità rigorosa, siti supportati e privacy."
    items = "\n".join(f"<h3>{q}</h3>\n<p>{a}</p>" for q, a in qa)
    inner = f"{head}\n{intro}\n{faq_h}\n{items}"
    return doc_page(lang, "support", title, desc, inner)


def not_found():
    actions = '<a class="button" href="/">Go to utibits.com</a><a class="button secondary" href="/it/" lang="it">Versione italiana</a>'
    body = page_lead("This page is not here.", "It may have moved, or the address has a typo.", actions, bubble())
    return document("en", "/404.html", "Page not found, UTIBITS.", "This page does not exist on utibits.com.", body)


def asset_version():
    """A short fingerprint of the styles and the script, so browsers fetch them again after every change.
    The GSAP files carry their version in their names, so they need none."""
    import hashlib
    parts = hashlib.sha1()
    for f in sorted((ROOT / "assets" / "css").glob("*.css")) + [ROOT / "assets" / "js" / "site.js"]:
        parts.update(f.read_bytes())
    return parts.hexdigest()[:8]


VERSION = "0"


def finish(path, html):
    """Typographic apostrophes in text, versioned styles and script, and asset paths relative to the
    page (the 404 keeps root paths)."""
    html = re.sub(r">([^<]+)<", lambda m: ">" + m.group(1).replace("'", "’") + "<", html)
    html = re.sub(r'(/assets/(?:css/[a-z]+\.css|js/site\.js))"', rf'\1?v={VERSION}"', html)
    if path != "/404.html":
        depth = len([s for s in path.split("/") if s])
        html = html.replace('"/assets/', '"' + "../" * depth + "assets/")
    return html


def write(path, html):
    html = finish(path, html)
    out = ROOT / path.lstrip("/") if path.endswith(".html") else ROOT / path.lstrip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


def main():
    global VERSION
    VERSION = asset_version()
    pages = []
    for lang in ("en", "it"):
        for build in (home, products, about, contact, justone, privacy, terms, support):
            path, html = build(lang)
            write(path, html)
            pages.append(path)
    write("/404.html", not_found())
    urls = "\n".join(f"  <url><loc>{SITE}{p}</loc></url>" for p in pages)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8",
    )
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print(f"{len(pages) + 1} pages written")


if __name__ == "__main__":
    main()
