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

UI = {
    "en": {
        "skip": "Skip to content",
        "home_label": "Utibits, home",
        "nav_label": "Main",
        "lang_other": "Italiano",
        "lang_other_code": "it",
        "tagline": "Useful bits. Nothing more.",
        "descriptor": "Simple tools for an ordered life.",
        "no_cookies": "No cookies, no analytics.",
        "project": "A UTIBITS. project.",
        "footer_label": "Footer",
    },
    "it": {
        "skip": "Vai al contenuto",
        "home_label": "Utibits, pagina principale",
        "nav_label": "Principale",
        "lang_other": "English",
        "lang_other_code": "en",
        "tagline": "Bit utili. Niente di più.",
        "descriptor": "Strumenti semplici per una vita più ordinata.",
        "no_cookies": "Niente cookie, niente statistiche.",
        "project": "Un progetto UTIBITS.",
        "footer_label": "Piè di pagina",
    },
}


def prefix(lang):
    return "/it" if lang == "it" else ""


def other_path(lang, path):
    """The same page in the other language."""
    if lang == "it":
        return path[len("/it"):] or "/"
    return "/it" + path


def nav_studio(lang):
    p = prefix(lang)
    t = {
        "en": [("JustOne.", f"{p}/justone/"), ("Principles", f"{p}/#principles"), ("Contact", f"{p}/#contact")],
        "it": [("JustOne.", f"{p}/justone/"), ("Principi", f"{p}/#principles"), ("Contatti", f"{p}/#contact")],
    }[lang]
    return t


def nav_justone(lang):
    p = prefix(lang)
    return {
        "en": [("Overview", f"{p}/justone/"), ("Support", f"{p}/justone/support/"), ("Privacy", f"{p}/justone/privacy/"), ("Terms", f"{p}/justone/terms/")],
        "it": [("Panoramica", f"{p}/justone/"), ("Supporto", f"{p}/justone/support/"), ("Privacy", f"{p}/justone/privacy/"), ("Termini", f"{p}/justone/terms/")],
    }[lang]


def header(lang, path, nav):
    ui = UI[lang]
    items = []
    for label, href in nav:
        current = ' aria-current="page"' if href == path else ""
        items.append(f'<li><a href="{href}"{current}>{label}</a></li>')
    other = other_path(lang, path)
    items.append(
        f'<li><a href="{other}" hreflang="{ui["lang_other_code"]}" lang="{ui["lang_other_code"]}">{ui["lang_other"]}</a></li>'
    )
    return f"""<a class="skip" href="#main">{ui["skip"]}</a>
<header class="site-header">
  <div class="container">
    <a class="brand" href="{prefix(lang) or ""}/" aria-label="{ui["home_label"]}">{LOGO}</a>
    <nav class="site-nav" aria-label="{ui["nav_label"]}">
      <ul>{"".join(items)}</ul>
    </nav>
  </div>
</header>"""


def footer(lang, path, product=False):
    ui = UI[lang]
    p = prefix(lang)
    links = {
        "en": [("JustOne.", f"{p}/justone/"), ("Support", f"{p}/justone/support/"), ("Privacy", f"{p}/justone/privacy/"), ("Terms", f"{p}/justone/terms/")],
        "it": [("JustOne.", f"{p}/justone/"), ("Supporto", f"{p}/justone/support/"), ("Privacy", f"{p}/justone/privacy/"), ("Termini", f"{p}/justone/terms/")],
    }[lang]
    links.append((ui["lang_other"], other_path(lang, path)))
    lis = "".join(f'<li><a href="{h}">{l}</a></li>' for l, h in links)
    left = ui["project"] if product else ui["no_cookies"]
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-brand">
      <a class="brand" href="{p}/" aria-label="{ui["home_label"]}">{LOGO}</a>
      <p>{ui["tagline"]}<br>{ui["descriptor"]}</p>
    </div>
    <ul class="footer-links" aria-label="{ui["footer_label"]}">{lis}</ul>
    <div class="fineprint"><span>{left}</span><span>© 2026 UTIBITS.</span></div>
  </div>
</footer>"""


def document(lang, path, title, description, body, nav, product=False):
    ui = UI[lang]
    other = other_path(lang, path)
    en_path = path if lang == "en" else other
    it_path = path if lang == "it" else other
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{SITE}{path}">
<link rel="alternate" hreflang="en" href="{SITE}{en_path}">
<link rel="alternate" hreflang="it" href="{SITE}{it_path}">
<link rel="alternate" hreflang="x-default" href="{SITE}{en_path}">
<meta name="theme-color" content="#FAF8F5" media="(prefers-color-scheme: light)">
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
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/assets/social-preview.png">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:image:alt" content="UTIBITS. Useful bits. Nothing more.">
<meta property="og:locale" content="{"it_IT" if lang == "it" else "en_US"}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/sora/sora-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css">
</head>
<body>
{header(lang, path, nav)}
<main id="main" tabindex="-1">
{body}
</main>
{footer(lang, path, product)}
</body>
</html>
"""


# ---------------------------------------------------------------- studio home

def home(lang):
    p = prefix(lang)
    if lang == "en":
        t = dict(
            title="UTIBITS. Useful bits. Nothing more.",
            desc="UTIBITS. makes simple, well-ordered digital tools for everyday life. No ads, no subscriptions, no tracking.",
            h1="Useful bits. Nothing more.",
            lede="Simple tools for an ordered life, with no ads and no tracking.",
            cta="Meet JustOne.", cta2="Our seven rules",
            fig="JustOne., our first tool: one video, then it stops you.",
            tools_h="One tool out, one on the way",
            tools_p="Each tool covers one part of the day and does it well. They share the same rules, so once you know one, you know them all.",
            j_line="Watch one. Not the next.",
            j_p="A Chrome extension that lets you watch the Short, Reel or TikTok you opened, and stops you from scrolling to the next one.",
            j_l1="See how it works", j_l2="Privacy",
            p_status="Coming soon",
            p_p="Habits, focus sessions and countdowns in one place. Every day is a dot.",
            rules_h="Seven rules every tool follows",
            rules=[
                ("Simple.", "The least effort to get to the result, clear from the first use."),
                ("Ordered.", "One part of the day per tool, everything it needs in one place."),
                ("Respects your time.", "It helps you finish, then lets you go."),
                ("Helps you improve, never pushes.", "Clear progress and small wins. No guilt, no pressure."),
                ("Your data stays yours.", "On your device wherever possible. No tracking."),
                ("Honest.", "No subscriptions, no ads, no hidden costs."),
                ("For everyone, built with its users.", "Readable, usable from the keyboard, shaped by your feedback."),
            ],
            prom_h="What you can hold us to",
            promises=[
                ("Replies in a day or two", "Every email gets a real answer."),
                ("Regular updates", "Tools keep up with the sites and systems they run on."),
                ("Fast fixes", "Serious problems come first."),
                ("No tracking", "No analytics, no profiles, no ads."),
                ("Your data, exportable", "Where a tool keeps your data, you can take it with you."),
                ("Notice before changes", "We tell you before a price or a feature changes."),
            ],
            maker_statement="Uti, Latin for “to use”, and bits: small pieces that are useful.",
            maker_p="UTIBITS. was founded in November 2026 by Lorenzo Cuoco, who is also its developer. We make tools for the browser, the phone and the computer, one problem at a time.",
            contact_h="Write to us",
            contacts=[("About the studio", "bit@utibits.com"), ("Help with a tool", "support@utibits.com"), ("Ideas and feedback", "feedback@utibits.com")],
        )
    else:
        t = dict(
            title="UTIBITS. Bit utili. Niente di più.",
            desc="UTIBITS. crea strumenti digitali semplici e ordinati per la vita di tutti i giorni. Niente pubblicità, niente abbonamenti, niente tracciamento.",
            h1="Bit utili. Niente di più.",
            lede="Strumenti semplici per una vita più ordinata, senza pubblicità né tracciamento.",
            cta="Scopri JustOne.", cta2="Le nostre sette regole",
            fig="JustOne., il nostro primo strumento: un video, poi ti ferma.",
            tools_h="Uno strumento pronto, uno in arrivo",
            tools_p="Ogni strumento copre una parte della giornata e la fa bene. Seguono tutti le stesse regole: imparato uno, sai già usare gli altri.",
            j_line="Guardane uno. Non il prossimo.",
            j_p="Un'estensione per Chrome che ti lascia guardare lo Short, il Reel o il TikTok che hai aperto, e ti impedisce di passare al successivo.",
            j_l1="Come funziona", j_l2="Privacy",
            p_status="In arrivo",
            p_p="Abitudini, sessioni di concentrazione e conti alla rovescia in un unico posto. Ogni giorno è un punto.",
            rules_h="Sette regole per ogni strumento",
            rules=[
                ("Semplice.", "Il minimo sforzo per arrivare al risultato, chiaro dal primo utilizzo."),
                ("Ordinato.", "Una parte della giornata per strumento, tutto ciò che serve in un posto."),
                ("Rispetta il tuo tempo.", "Ti fa finire prima, poi ti lascia libero."),
                ("Ti aiuta a migliorare, senza imporsi.", "Progressi chiari e piccole soddisfazioni. Niente sensi di colpa."),
                ("I tuoi dati restano tuoi.", "Sul tuo dispositivo, dove possibile. Nessun tracciamento."),
                ("Onesto.", "Niente abbonamenti, niente pubblicità, niente costi nascosti."),
                ("Per tutti, costruito con chi lo usa.", "Leggibile, usabile da tastiera, migliorato dai tuoi feedback."),
            ],
            prom_h="Su cosa puoi contare",
            promises=[
                ("Risposte in un giorno o due", "Ogni email riceve una risposta vera."),
                ("Aggiornamenti regolari", "Gli strumenti seguono i siti e i sistemi su cui funzionano."),
                ("Correzioni rapide", "I problemi gravi hanno la precedenza."),
                ("Nessun tracciamento", "Niente statistiche, niente profili, niente pubblicità."),
                ("I tuoi dati, esportabili", "Dove uno strumento conserva dati, puoi portarli con te."),
                ("Avviso prima dei cambiamenti", "Ti avvisiamo prima di cambiare un prezzo o una funzione."),
            ],
            maker_statement="Uti, dal latino “usare”, e bits: piccoli pezzi che servono.",
            maker_p="UTIBITS. è stato fondato a novembre 2026 da Lorenzo Cuoco, che ne è anche lo sviluppatore. Facciamo strumenti per il browser, il telefono e il computer, un problema alla volta.",
            contact_h="Scrivici",
            contacts=[("Per lo studio", "bit@utibits.com"), ("Aiuto con uno strumento", "support@utibits.com"), ("Idee e suggerimenti", "feedback@utibits.com")],
        )
    rules = "".join(f'<li><h3 class="title">{n}</h3><p>{d}</p></li>' for n, d in t["rules"])
    promises = "".join(f"<div><dt>{n}</dt><dd>{d}</dd></div>" for n, d in t["promises"])
    contacts = "".join(f'<div><dt>{n}</dt><dd><a href="mailto:{m}">{m}</a></dd></div>' for n, m in t["contacts"])
    body = f"""<section class="hero" aria-labelledby="hero-title">
  <div class="container">
    <div class="hero-text">
      <h1 class="display" id="hero-title">{t["h1"]}</h1>
      <p class="lede">{t["lede"]}</p>
      <div class="actions">
        <a class="button" href="{p}/justone/">{t["cta"]}</a>
        <a class="button secondary" href="#principles">{t["cta2"]}</a>
      </div>
    </div>
    <figure class="well">
      <img src="/assets/images/justone-popup.png" width="800" height="1076" alt="" fetchpriority="high">
      <figcaption>{t["fig"]}</figcaption>
    </figure>
  </div>
</section>

<section class="section" id="tools" aria-labelledby="tools-title">
  <div class="container">
    <div class="section-intro">
      <h2 class="section-head" id="tools-title">{t["tools_h"]}</h2>
      <p>{t["tools_p"]}</p>
    </div>
    <div class="tools">
      <article class="tool">
        <div class="tool-head">
          <img src="/assets/images/justone-icon.svg" width="56" height="56" alt="">
          <h3 class="title">JustOne.</h3>
        </div>
        <p class="tagline">{t["j_line"]}</p>
        <p>{t["j_p"]}</p>
        <div class="tool-links"><a class="link" href="{p}/justone/">{t["j_l1"]}</a><a class="link" href="{p}/justone/privacy/">{t["j_l2"]}</a></div>
      </article>
      <article class="tool soon">
        <div class="tool-head"><h3 class="title">Punto.</h3></div>
        <p class="status">{t["p_status"]}</p>
        <p>{t["p_p"]}</p>
      </article>
    </div>
  </div>
</section>

<section class="section band" id="principles" aria-labelledby="rules-title">
  <div class="container">
    <div class="section-intro"><h2 class="section-head" id="rules-title">{t["rules_h"]}</h2></div>
    <ol class="rules">{rules}</ol>
  </div>
</section>

<section class="section" id="promises" aria-labelledby="promises-title">
  <div class="container">
    <div class="section-intro"><h2 class="section-head" id="promises-title">{t["prom_h"]}</h2></div>
    <dl class="promises">{promises}</dl>
  </div>
</section>

<section class="section" id="about" aria-labelledby="about-title">
  <div class="container maker">
    <h2 class="statement" id="about-title">{t["maker_statement"]}</h2>
    <p>{t["maker_p"]}</p>
  </div>
</section>

<section class="section band" id="contact" aria-labelledby="contact-title">
  <div class="container">
    <div class="section-intro"><h2 class="section-head" id="contact-title">{t["contact_h"]}</h2></div>
    <dl class="contacts">{contacts}</dl>
  </div>
</section>"""
    path = f"{p}/"
    return path, document(lang, path, t["title"], t["desc"], body, nav_studio(lang))


# ---------------------------------------------------------------- JustOne. overview

def justone(lang):
    p = prefix(lang)
    if lang == "en":
        t = dict(
            title="JustOne. Watch one. Not the next.",
            desc="JustOne. is a Chrome extension that lets you watch the short video you opened and stops scrolling to the next one. Free, private, no tracking.",
            h1="Watch one. Not the next.",
            lede="JustOne. stops the scroll to the next Short, Reel or TikTok.",
            cta="Get it for Chrome", cta2="How it works",
            fig="The JustOne. popup: scrolls avoided today, your streak and the sites it guards.",
            how_h="Every way to the next video, stopped",
            stops=["Mouse wheel", "Touchpad", "Arrow and Page keys", "Swipe", "Next buttons", "Autoscroll"],
            how_after="The video you opened keeps working: play, pause, sound, likes and comments. If it changes anyway, JustOne. brings you back.",
            feeds_h="Four short-video feeds, and their mobile layouts",
            feeds=["YouTube Shorts", "Instagram Reels", "TikTok", "Facebook Reels"],
            feeds_after="Home feeds, profiles, search and messages stay free.",
            react_h="You choose how it says stop",
            reactions=[
                ("Block", "Scrolling stops and a short notice appears in the middle of the video."),
                ("Go back", "You return to the page you came from."),
                ("Your message", "A pop-up with a reminder you write asks what to do."),
            ],
            unlock_h="Giving in takes a night",
            unlock_alt="JustOne. settings: strict mode with its streak, and the sites it guards",
            points=[
                ("Short breaks, in minutes or in videos", "With a daily limit you choose. There are none until you set one."),
                ("Loosening waits until midnight", "Turning a site off or raising a limit applies from the next day. Stricter changes apply at once."),
                ("Strict mode", "No breaks at all. Every day it stays on adds to your streak; turning it off costs it."),
            ],
            priv_h="Nothing leaves your browser",
            priv_p="No servers, no accounts, no analytics. Your settings stay in your browser and your statistics on your device.",
            priv_link="Read the privacy policy",
            inst_h="Get JustOne.",
            inst_p="Free, for Google Chrome on a computer, in English and Italian.",
            inst_fill="Chrome Web Store link coming with the release",
            inst_help="Questions first? Read the answers in Support.",
            inst_help_link="Support",
        )
    else:
        t = dict(
            title="JustOne. Guardane uno. Non il prossimo.",
            desc="JustOne. è un'estensione per Chrome che ti lascia guardare il video breve che hai aperto e blocca il passaggio al successivo. Gratuita, privata, senza tracciamento.",
            h1="Guardane uno. Non il prossimo.",
            lede="JustOne. ferma lo scorrimento verso il prossimo Short, Reel o TikTok.",
            cta="Installalo su Chrome", cta2="Come funziona",
            fig="Il popup di JustOne.: scroll evitati oggi, la tua serie e i siti protetti.",
            how_h="Ogni strada per il prossimo video, bloccata",
            stops=["Rotella del mouse", "Touchpad", "Frecce e tasti Pag", "Swipe", "Pulsanti avanti", "Scorrimento automatico"],
            how_after="Il video che hai aperto funziona come sempre: play, pausa, audio, like e commenti. Se cambia comunque, JustOne. ti riporta indietro.",
            feeds_h="Quattro feed di video brevi, anche nelle versioni mobili",
            feeds=["YouTube Shorts", "Instagram Reels", "TikTok", "Facebook Reels"],
            feeds_after="Home, profili, ricerca e messaggi restano liberi.",
            react_h="Scegli tu come ti ferma",
            reactions=[
                ("Blocca", "Lo scorrimento si ferma e compare un breve avviso al centro del video."),
                ("Torna indietro", "Torni alla pagina da cui eri entrato."),
                ("Il tuo messaggio", "Un pop-up con un promemoria scritto da te ti chiede cosa fare."),
            ],
            unlock_h="Cedere costa una notte",
            unlock_alt="Le impostazioni di JustOne.: la modalità rigorosa con la sua serie e i siti protetti",
            points=[
                ("Pause brevi, a minuti o a video", "Con un limite giornaliero scelto da te. Finché non lo imposti, non ce ne sono."),
                ("Allentare aspetta la mezzanotte", "Spegnere un sito o alzare un limite vale dal giorno dopo. Le modifiche più severe valgono subito."),
                ("Modalità rigorosa", "Nessuna pausa. Ogni giorno in cui resta accesa allunga la tua serie; spegnerla te la fa perdere."),
            ],
            priv_h="Niente esce dal tuo browser",
            priv_p="Niente server, niente account, niente statistiche d'uso. Le impostazioni restano nel tuo browser e le statistiche sul tuo dispositivo.",
            priv_link="Leggi l'informativa sulla privacy",
            inst_h="Installa JustOne.",
            inst_p="Gratuito, per Google Chrome su computer, in italiano e in inglese.",
            inst_fill="Il link al Chrome Web Store arriva con l'uscita",
            inst_help="Prima qualche domanda? Le risposte sono in Supporto.",
            inst_help_link="Supporto",
        )
    stops = "".join(f"<li>{s}</li>" for s in t["stops"])
    feeds = "".join(f"<li>{f}</li>" for f in t["feeds"])
    reactions = "".join(f"<div><dt>{n}</dt><dd>{d}</dd></div>" for n, d in t["reactions"])
    points = "".join(f"<li><strong>{n}</strong><span>{d}</span></li>" for n, d in t["points"])
    body = f"""<section class="hero" aria-labelledby="hero-title">
  <div class="container">
    <div class="hero-text">
      <h1 class="display" id="hero-title">{t["h1"]}</h1>
      <p class="lede">{t["lede"]}</p>
      <div class="actions">
        <a class="button" href="#install">{t["cta"]}</a>
        <a class="button secondary" href="#how">{t["cta2"]}</a>
      </div>
    </div>
    <figure class="well">
      <img src="/assets/images/justone-popup.png" width="800" height="1076" alt="" fetchpriority="high">
      <figcaption>{t["fig"]}</figcaption>
    </figure>
  </div>
</section>

<section class="section" id="how" aria-labelledby="how-title">
  <div class="container">
    <div class="section-intro"><h2 class="section-head" id="how-title">{t["how_h"]}</h2></div>
    <ul class="stops">{stops}</ul>
    <p class="after">{t["how_after"]}</p>
  </div>
</section>

<section class="section band" id="feeds" aria-labelledby="feeds-title">
  <div class="container">
    <div class="section-intro"><h2 class="section-head" id="feeds-title">{t["feeds_h"]}</h2></div>
    <ul class="feeds">{feeds}</ul>
    <p class="after">{t["feeds_after"]}</p>
  </div>
</section>

<section class="section" id="reactions" aria-labelledby="react-title">
  <div class="container">
    <div class="section-intro"><h2 class="section-head" id="react-title">{t["react_h"]}</h2></div>
    <dl class="reactions">{reactions}</dl>
  </div>
</section>

<section class="section" id="unlock" aria-labelledby="unlock-title">
  <div class="container split">
    <div class="section-intro">
      <h2 class="section-head" id="unlock-title">{t["unlock_h"]}</h2>
      <ul class="points">{points}</ul>
    </div>
    <figure class="well">
      <img src="/assets/images/justone-options.png" width="760" height="1104" alt="{t["unlock_alt"]}" loading="lazy">
    </figure>
  </div>
</section>

<section class="section band" id="privacy" aria-labelledby="priv-title">
  <div class="container">
    <div class="section-intro">
      <h2 class="section-head" id="priv-title">{t["priv_h"]}</h2>
      <p>{t["priv_p"]}</p>
      <p><a class="link" href="{p}/justone/privacy/">{t["priv_link"]}</a></p>
    </div>
  </div>
</section>

<section class="section" id="install" aria-labelledby="install-title">
  <div class="container install">
    <h2 class="section-head" id="install-title">{t["inst_h"]}</h2>
    <p class="lede">{t["inst_p"]}</p>
    <span class="fill" data-fill="store-link">{t["inst_fill"]}</span>
    <p>{t["inst_help"].replace(t["inst_help_link"], f'<a class="link" href="{p}/justone/support/">{t["inst_help_link"]}</a>')}</p>
  </div>
</section>"""
    path = f"{p}/justone/"
    return path, document(lang, path, t["title"], t["desc"], body, nav_justone(lang), product=True)


# ---------------------------------------------------------------- documents

def doc_page(lang, slug, title, desc, inner):
    p = prefix(lang)
    path = f"{p}/justone/{slug}/"
    body = f"""<article class="doc">
  <div class="container">
{inner}
  </div>
</article>"""
    return path, document(lang, path, title, desc, body, nav_justone(lang), product=True)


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
<p>Puoi cancellare tutto in qualsiasi momento rimuovendo JustOne. dal browser: dato che i dati sono solo sul tuo dispositivo, spariscono con lui. Una copia sincronizzata dal browser segue quel servizio: puoi cancellarla insieme agli altri dati sincronizzati.</p>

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
        intro = '<p class="intro">Something not working, or a question? Write to <a href="mailto:support@utibits.com">support@utibits.com</a>: we reply within 48 hours. Ideas are welcome at <a href="mailto:feedback@utibits.com">feedback@utibits.com</a>.</p>'
        faq_h = "<h2>Frequently asked questions</h2>"
        title, desc = "JustOne. support", "Help and answers about JustOne.: unlocking, strict mode, supported sites and privacy."
    else:
        qa = [
            ("Posso ancora guardare Shorts, Reels e TikTok?", "Sì. Ogni video che apri, da un link, una chat, una ricerca o una miniatura, si guarda normalmente, con audio, like e commenti. JustOne. ferma solo il passaggio al successivo."),
            ("Come sblocco lo scorrimento per un po'?", "Clicca l'icona di JustOne. nella barra e premi il pulsante di sblocco. Gli sblocchi sono disattivati finché non li imposti: scegli quanti ne vuoi al giorno, e se durano qualche minuto o qualche video, in <strong>Tutte le impostazioni</strong>. Alzare un limite vale dalla mezzanotte."),
            ("Perché una modifica aspetta la mezzanotte?", "Le modifiche che allentano il blocco (spegnere un sito, alzare un limite, cambiare tipo di sblocco) valgono dalla mezzanotte, così sbloccare non costa mai un clic. Puoi annullare una modifica in attesa quando vuoi; quelle che rendono il blocco più severo valgono subito."),
            ("Come spengo la modalità rigorosa?", "In <strong>Tutte le impostazioni</strong> premi <strong>Spegni la modalità rigorosa</strong> e conferma. La serie torna a zero; il record resta."),
            ("I commenti, la descrizione o una chat non scorrono", "Dovrebbero: JustOne. lascia scorrere ogni parte della pagina tranne il feed dei video. Se una non scorre, scrivici indicando il sito e cosa stavi facendo."),
            ("JustOne. ha smesso di funzionare su un sito", "I siti cambiano le loro pagine ogni tanto e JustOne. può aver bisogno di un aggiornamento. Controlla che il sito sia attivo in <strong>Tutte le impostazioni</strong>, ricarica la scheda e, se ancora non blocca, scrivici: lo sistemiamo nella versione successiva."),
            ("In quali browser funziona?", "Google Chrome su computer. Le versioni per altri browser sono previste."),
            ("Quali dati raccoglie JustOne.?", 'Nessuno. Vedi l\'<a href="/it/justone/privacy/">informativa sulla privacy</a>.'),
        ]
        head = "<h1>Supporto</h1>"
        intro = '<p class="intro">Qualcosa non funziona o hai una domanda? Scrivi a <a href="mailto:support@utibits.com">support@utibits.com</a>: rispondiamo entro 48 ore. Le idee sono benvenute a <a href="mailto:feedback@utibits.com">feedback@utibits.com</a>.</p>'
        faq_h = "<h2>Domande frequenti</h2>"
        title, desc = "Supporto di JustOne.", "Aiuto e risposte su JustOne.: sblocchi, modalità rigorosa, siti supportati e privacy."
    items = "\n".join(f"<h3>{q}</h3>\n<p>{a}</p>" for q, a in qa)
    inner = f"{head}\n{intro}\n{faq_h}\n{items}"
    return doc_page(lang, "support", title, desc, inner)


def not_found():
    body = """<section class="hero" aria-labelledby="hero-title">
  <div class="container">
    <div class="hero-text">
      <h1 class="display" id="hero-title">This page is not here.</h1>
      <p class="lede">It may have moved, or the address has a typo.</p>
      <div class="actions">
        <a class="button" href="/">Go to utibits.com</a>
        <a class="button secondary" href="/it/" lang="it">Versione italiana</a>
      </div>
    </div>
  </div>
</section>"""
    return document("en", "/404.html", "Page not found, UTIBITS.", "This page does not exist on utibits.com.", body, nav_studio("en"))


def finish(path, html):
    """Typographic apostrophes in text, and asset paths relative to the page (the 404 keeps root paths)."""
    html = re.sub(r">([^<]+)<", lambda m: ">" + m.group(1).replace("'", "\u2019") + "<", html)
    if path != "/404.html":
        depth = len([s for s in path.split("/") if s])
        html = html.replace('"/assets/', '"' + "../" * depth + "assets/")
    return html


def write(path, html):
    html = finish(path, html)
    if path.endswith(".html"):
        out = ROOT / path.lstrip("/")
    else:
        out = ROOT / path.lstrip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return out


def main():
    pages = []
    for lang in ("en", "it"):
        for build in (home, justone, privacy, terms, support):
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
