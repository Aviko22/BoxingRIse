import re
# -*- coding: utf-8 -*-
"""Static site generator for BoxingRise. Run from the repo root: python3 src/build.py
Writes index.html, en/index.html, the legal pages in both languages, config.js, sitemap.xml and robots.txt."""
import json, os, html, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from content import HE, EN          # noqa: E402
from content_ru import RU            # noqa: E402  (draft)
from legal import PAGES, HEALTH_FORM, UPDATED  # noqa: E402

CFG = json.loads((ROOT / "src" / "config.json").read_text(encoding="utf-8"))
NUM = CFG["whatsapp_number"]
WA_DISPLAY = "0" + NUM[3:5] + "-" + NUM[5:8] + "-" + NUM[8:] if NUM.startswith("972") else NUM
SITE = CFG["site_url"]
VER = "254"  # bump to bust caches of css/js

e = html.escape


def wa_href(lang, question=False):
    from urllib.parse import quote
    msg = CFG['whatsapp_question' if question else 'whatsapp_message'][lang]
    return f"https://wa.me/{NUM}?text={quote(msg)}"


def base(lang):
    return {"he": "/", "ru": "/ru/"}.get(lang, "/en/")


def legal_url(lang, slug):
    return f"/{slug}" if lang == "he" else f"/en/{slug}"


ICON_WA = ('<svg class="i-wa" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.3.8 3.2.7a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3Z"/></svg>')


def btn(t, label, cls="btn btn-gold", extra=""):
    return (f'<a class="{cls} js-wa" href="{wa_href(t["lang"])}" target="_blank" rel="noopener" {extra}>'
            f'<span>{e(label)}</span><span class="sr-only"> {e(t["new_tab"])}</span></a>')


def img(name, alt, cls="", sizes="(max-width: 760px) 100vw, 33vw", eager=False):
    w, h = IMG_SIZES[name]
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture><source type="image/webp" srcset="/media/opt/{name}-480.webp 480w, /media/opt/{name}-900.webp 900w" sizes="{sizes}">'
            f'<img class="{cls}" src="/media/{name}.jpg" alt="{e(alt)}" width="{w}" height="{h}" {load} decoding="async"></picture>')


CLIPS = {"round-1": ("technique", 480, 600), "round-2": ("pads", 480, 600), "round-3": ("power", 480, 600),
         "gallery-2": ("confidence", 480, 600), "gallery-4": ("fitness", 640, 480), "gallery-1": ("calm", 640, 480)}


def media(name, alt, cls, sizes):
    """A short muted park clip where we have one, otherwise the photo."""
    if name not in CLIPS:
        return img(name, alt, cls, sizes)
    clip, w, h = CLIPS[name]
    return (f'<video class="{cls} js-clip" muted loop playsinline preload="none" data-poster="/media/clip-{clip}.webp?v={VER}" width="{w}" height="{h}" aria-label="{e(alt)}">'
            f'<source src="/media/clip-{clip}.mp4?v={VER}" type="video/mp4"></video>')


def placeholder(t, desc):
    return (f'<div class="ph" role="img" aria-label="{e(desc)}"><span class="ph-mark" aria-hidden="true"></span>'
            f'<span class="ph-text">{e(t["photo_note"])} {e(desc)}</span></div>')


# ---------------------------------------------------------------- shared chrome
def head(t, title, desc, path, alt_path, noindex):
    lang = t["lang"]
    other = "en" if lang == "he" else "he"
    robots = ('<meta name="robots" content="noindex, nofollow">' if noindex is True else
              '<meta name="robots" content="noindex, follow">' if noindex == "legal" else '<meta name="robots" content="index, follow">')
    intro = (";try{var q=new URLSearchParams(location.search).get('intro'),d=document.documentElement;d.setAttribute('data-intro',q||'3');if(q||(!location.hash&&!matchMedia('(prefers-reduced-motion: reduce)').matches&&!sessionStorage.getItem('br-intro')))d.classList.add('intro-on')}catch(e){}"
             if path in ('/', '/en', '/en/') else "")
    return f"""<!doctype html>
<html lang="{lang}" dir="{t['dir']}">
<head>
  <meta charset="utf-8">
  <script data-cfasync="false">document.documentElement.classList.add('js'){intro}</script>
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <script data-cfasync="false">try{{if(/[?&]desk=1/.test(location.search))document.querySelector('meta[name=viewport]').setAttribute('content','width=1440')}}catch(e){{}}</script>
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  {robots}
  <link rel="canonical" href="{SITE}{path}">
  {alternates(path, alt_path, lang, other)}
  <meta name="theme-color" content="#000000">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="BoxingRise">
  <meta property="og:locale" content="{t['locale']}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(t['og_description'])}">
  <meta property="og:url" content="{SITE}{path}">
  <meta property="og:image" content="{SITE}/media/og.jpg">
  <meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{'BoxingRise – אימון אגרוף אישי לנשים' if t['lang']=='he' else 'BoxingRise – private boxing for women'}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/favicon-32.png" sizes="32x32">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="preload" href="/fonts/heebo.woff" as="font" type="font/woff" crossorigin>
  {('<link rel="preload" as="image" href="/media/hero-v4-m.jpg?v=' + VER + '" media="(max-width: 999px)" fetchpriority="high"><link rel="preload" as="image" href="/media/hero-v4-w.jpg?v=' + VER + '" media="(min-width: 1000px)" fetchpriority="high">') if path in ('/', '/en') else ''}
  {'<link rel="preload" href="/fonts/assistant-800.woff" as="font" type="font/woff" crossorigin>' if t["lang"] == "he" else '<link rel="preload" href="/fonts/bebas-neue.woff2" as="font" type="font/woff2" crossorigin>'}
  <link rel="stylesheet" href="/assets/site.css?v={VER}">
  {('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto+Condensed:wght@600;700&family=Roboto:wght@400;500;700&display=swap"><link rel="stylesheet" href="/assets/ru.css?v=' + VER + '">') if lang == "ru" else ''}
  <script data-cfasync="false" src="/config.js?v={VER}" defer></script>
  <script data-cfasync="false" src="/assets/site.js?v={VER}" defer></script>
"""


def header(t, home, alt_href=None):
    lab, href, name = t["lang_switch"]
    href = alt_href or href
    nav = "".join(f'<li><a href="{(base(t["lang"]) if not home else "")}{h}">{e(x)}</a></li>' for h, x in t["nav"])
    return f"""<a class="skip" href="#main">{e(t['skip'])}</a>
<header class="site-head" id="top">
  <div class="wrap head-row">
    <a class="logo" href="{base(t['lang'])}" aria-label="BoxingRise"><img src="/brand/logo.webp" alt="BoxingRise" width="1202" height="468"></a>
    <nav class="main-nav" aria-label="{'ניווט ראשי' if t['lang']=='he' else 'Main'}"><ul>{nav}</ul></nav>
    <div class="head-actions">
      {lang_menu(t)}
      {btn(t, t['cta_short'], 'btn btn-gold btn-sm head-cta')}
      <button type="button" class="m-burger" aria-expanded="false" aria-controls="m-menu" aria-label="{'תפריט' if t['lang']=='he' else 'Menu'}"><i></i><i></i><i></i></button>
    </div>
  </div>
</header>
<div class="m-menu" id="m-menu" hidden>
  <nav aria-label="{'תפריט' if t['lang']=='he' else 'Menu'}"><ul>{nav}</ul></nav>
  <div class="m-menu-foot">{btn(t, t['cta_trial'], 'btn btn-gold btn-lg')}</div>
</div>
"""


def footer(t):
    lang = t["lang"]
    lab, href, name = t["lang_switch"]
    links = "".join(f'<li><a href="{legal_url(lang, s)}">{e(x)}</a></li>' for s, x in t["legal_nav"])
    root = "/" if lang == "he" else "/en/"
    nav = "".join(f'<li><a href="{root}{h}">{e(x)}</a></li>' for h, x in t["nav"])
    return f"""<footer class="site-foot">
  <div class="wrap foot-top">
    <div class="foot-brand">
      <div class="foot-rise">
        <span class="foot-sky" aria-hidden="true"><i class="foot-rays"></i><i class="foot-sun"></i></span>
        <img class="foot-logo" src="/brand/logo.webp" alt="BoxingRise" width="1202" height="468" loading="lazy">
        <span class="foot-shine" aria-hidden="true"></span>
        <span class="foot-hor" aria-hidden="true"></span>
      </div>
      <p class="foot-tag">{e(t['footer_tag'])}</p>{'<p class="foot-local"><a href="/yarkon">אימון אגרוף בפארק הירקון</a></p>' if lang == 'he' else ''}
    </div>
    <nav class="foot-col" aria-label="{e(t['foot_nav_h'])}"><ul class="foot-nav">{nav}<li><a href="{href}" hreflang="{'en' if lang=='he' else 'he'}" lang="{'en' if lang=='he' else 'he'}">{e(name)}</a></li></ul></nav>
  </div>
  <div class="wrap foot-base">
    <nav aria-label="{e(t['foot_legal_h'])}"><ul class="foot-legal">{links}<li><button type="button" class="linklike js-cookie-settings">{e(t['cookie_settings'])}</button></li></ul></nav>
    <p>© <span class="js-year">2026</span> BoxingRise · {e('אבי אניחוביץ' if lang=='he' else 'Avi Anihovich')}</p>
  </div>
</footer>
<div class="cookie" id="cookie" role="region" aria-label="{'עוגיות' if t['lang']=='he' else 'Cookies'}" hidden>
  <p>{e(t['cookie_text'])} <a href="{legal_url(t['lang'], 'privacy')}">{e(t['cookie_more'])}</a></p>
  <div class="cookie-actions"><button type="button" class="btn btn-gold btn-sm js-consent" data-consent="yes">{e(t['cookie_accept'])}</button><button type="button" class="btn btn-line btn-sm js-consent" data-consent="no">{e(t['cookie_decline'])}</button></div>
</div>
"""


def floating(t):
    return f"""<a class="wa-float js-wa" href="{wa_href(t['lang'])}" target="_blank" rel="noopener" aria-label="{e(t['wa_label'])} {e(t['new_tab'])}">{ICON_WA}</a>
<div class="sticky-bar" aria-hidden="false">
  <a class="sticky-cta js-wa" href="{wa_href(t['lang'])}" target="_blank" rel="noopener">{ICON_WA}<span>{e(t['cta_trial'])}</span><span class="sr-only"> {e(t['new_tab'])}</span></a>
</div>
"""


LASTMOD = __import__("datetime").date.today().isoformat()


def llms():
    """Plain-text summary for AI assistants and answer engines (llms.txt). Facts only from content.py / config.json."""
    t = EN
    qa = "\n".join(f"- {q} {a}" for q, a in t["faq"])
    return f"""# BoxingRise

> {t["description"]}

BoxingRise is private one-on-one boxing coaching for women, 18+, mostly beginners. Coach: Avi Anihovich (Aviko).
Sessions are 60 minutes, outdoors, in Yarkon Park or a park near the client's home in Tel Aviv and central Israel.
Coach background: {t["about_years"]} {t["about_years_label"]}; {"; ".join(t["about_facts"])}.
Trial session: {CFG["trial_price"]} ILS. Payment: Bit, PayBox or cash. Booking is by WhatsApp: https://wa.me/{NUM}
The site is in Hebrew (main) and English.

## Pages
- [Home, Hebrew]({SITE}/): the full offer, the coach, testimonials and FAQ
- [Home, English]({SITE}/en/): the same in English
- [Home, Russian]({SITE}/ru/): the same in Russian
- [Health declaration]({SITE}/health)
- [Cancellation policy]({SITE}/cancellation)
- [Privacy policy]({SITE}/privacy)

## FAQ
{qa}
"""


def schema(t, path):
    data = {
        "@context": "https://schema.org",
        "@type": ["SportsActivityLocation", "LocalBusiness"],
        "name": "BoxingRise",
        "description": t["description"],
        "url": SITE + path,
        "image": SITE + "/media/og.jpg",
        "logo": SITE + "/brand/icon-512.png",
        "telephone": "+" + NUM,
        "priceRange": "₪₪",
        "founder": {"@type": "Person", "name": "Avi Anihovich", "alternateName": ["Aviko", "אבי אניחוביץ"],
                    "jobTitle": "Boxing coach" if t["lang"] == "en" else "מאמן אגרוף",
                    "description": " · ".join([t["about_years"] + " " + t["about_years_label"]] + t["about_facts"]),
                    "knowsAbout": ["Boxing", "Muay Thai", "Japanese jiu-jitsu"]},
        "areaServed": [{"@type": "City", "name": "Tel Aviv-Yafo"}, {"@type": "AdministrativeArea", "name": "Central District, Israel"}],
        "address": {"@type": "PostalAddress", "addressLocality": "Tel Aviv-Yafo", "addressCountry": "IL"},
        "geo": {"@type": "GeoCoordinates", "latitude": 32.0995, "longitude": 34.8137},
        "sport": "Boxing",
        "inLanguage": t["lang"],
        "paymentAccepted": "Cash, Bit, PayBox",
        "currenciesAccepted": "ILS",
        "makesOffer": {"@type": "Offer", "name": "Trial session" if t["lang"] == "en" else "אימון ניסיון",
                       "price": str(CFG["trial_price"]), "priceCurrency": "ILS"},
    }
    data["@id"] = SITE + "/#business"
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": t["lang"], "url": SITE + path,
           "about": {"@id": SITE + "/#business"},
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}
    return "".join('<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>" for d in (data, faq))


LANGS = [("he", "עב", "/", "עברית"), ("en", "EN", "/en/", "English"), ("ru", "RU", "/ru/", "Русский")]


def alternates(path, alt_path, lang, other):
    """hreflang links. Home pages list all three languages; legal pages exist in he/en only."""
    if path in ("/", "/en/", "/ru/"):
        pairs = [("he", "/"), ("en", "/en/"), ("ru", "/ru/"), ("x-default", "/")]
    elif alt_path is None:  # Hebrew-only landing pages
        pairs = [(lang, path)]
    else:
        pairs = [(lang, path), (other, alt_path), ("x-default", path if lang == "he" else alt_path)]
    return "\n  ".join(f'<link rel="alternate" hreflang="{c}" href="{SITE}{u}">' for c, u in pairs)


def lang_menu(t):
    """Language button: shows the current language, opens a small list of all three."""
    cur = next(x for x in LANGS if x[0] == t["lang"])
    label = {"he": "שפה", "en": "Language", "ru": "Язык"}[t["lang"]]
    items = "".join(
        f'<li><a href="{u}" hreflang="{c}" lang="{c}"' + (' aria-current="true"' if c == t["lang"] else "") +
        f'><span class="lm-code" aria-hidden="true">{l}</span><span>{n}</span></a></li>' for c, l, u, n in LANGS)
    return (f'<div class="lang-menu"><button type="button" class="lang-switch lm-btn" aria-expanded="false" aria-controls="lm-list" aria-label="{label}: {cur[3]}">'
            f'<svg class="lm-globe" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg>'
            f'<span aria-hidden="true">{cur[1]}</span></button><ul class="lm-list" id="lm-list" hidden>{items}</ul></div>')
GOLD_TAIL = {"he": {"final_h": 2, "faq_h": 1, "trial_h": 2, "reviews_h": 2, "for_h": 2, "pain_h": 0, "about_h": 0, "batt_h": 2, "gal_h": 1},
             "ru": {"final_h": 2, "faq_h": 1, "trial_h": 2, "reviews_h": 3, "for_h": 2, "pain_h": 0, "about_h": 0, "batt_h": 1, "gal_h": 1},
             "en": {"final_h": 2, "faq_h": 1, "trial_h": 2, "reviews_h": 3, "for_h": 2, "pain_h": 0, "about_h": 0, "batt_h": 1, "gal_h": 1}}


def nodot(x):
    """Headings and short display lines drop a closing full stop."""
    return x[:-1] if x.endswith(".") and not x.endswith("..") else x


def hgold(t, key):
    """Heading with its last words in gold (brand language). No closing full stops."""
    return _hgold(t, key)


def _hgold(t, key):
    text = t[key]
    if key == "trial_h":
        a, _, z = text.partition(", ")
        return f'{e(a)},<br><span class="g">{e(nodot(z))}</span>'
    if key == "voice_h" and "? " in text:
        a, _, z = text.partition("? ")
        return f'{e(a)}?<br><span class="g">{e(nodot(z))}</span>'
    if key in ("what_h", "about_h", "final_h", "voice_h", "def_h"):
        a, _, z = text.partition(". ")
        return f'{e(a)}<br><span class="g">{e(nodot(z))}</span>'
    n = GOLD_TAIL[t["lang"]].get(key, 0)
    w = nodot(text).split()
    if not n or n >= len(w):
        return e(text)
    return e(" ".join(w[:-n])) + ('<br>' if key == "batt_h" else ' ') + '<span class="g">' + e(" ".join(w[-n:])) + "</span>"


TAGGED = {"gal", "what", "reviews", "trial", "program", "about", "voice", "faq", "final", "hero"}


# display order; she in green (02) and her arms-up victory photo (04) close the gallery.
# gal_alts stay in photo-number order (galv-01 = gal_alts[0]), so reordering never mixes up the alt text.
GALLERY = [f"galv-{i:02d}" for i in (1, 3, 5, 6, 2, 4)]  # new names when photos change: /media is cached 30 days


def gallery(t):
    """Real photos from sessions. Tap opens a simple viewer (site.js)."""
    items = "".join(
        f'<li class="gal-item"><button type="button" class="gal-btn" data-i="{i}" data-full="/media/opt/{n}-900.webp" aria-label="{e(t["gal_open"])} {i + 1}">'
        + img(n, t["gal_alts"][int(n[-2:]) - 1], "gal-img", "(max-width: 760px) 70vw, 30vw") + '</button></li>'
        for i, n in enumerate(GALLERY))
    return (f'<section class="sec gal" id="gallery" aria-labelledby="gal-h" data-close="{e(t["gal_close"])}" data-prev="{e(t["gal_prev"])}" data-next="{e(t["gal_next"])}"><div class="wrap">'
            f'<div class="gal-head">{tag(t, "gal")}<h2 class="h2" id="gal-h">{hgold(t, "gal_h")}</h2><p class="lead">{e(t["gal_lead"])}</p></div>'
            f'<div class="gal-stage"><ul class="gal-list" tabindex="0" aria-label="{e(t["gal_h"])}">{items}</ul></div></div></section>')


def about_story(t):
    """Coach story: short paragraphs, the last one is the closing line."""
    ps = t["about_story"]
    return ('<div class="about-story">' + "".join(f'<p>{e(x)}</p>' for x in ps[:-1])
            + f'<p class="as-close">{e(ps[-1])}</p></div>')


def about_qa(t):
    """Coach story as three short questions and answers (Avi's own text)."""
    return '<div class="about-qa">' + "".join(
        f'<div class="aq"><h3 class="aq-q">{e(q)}</h3>'
        + "".join(f'<p class="{"aq-motto" if "|" in a and k == 0 else "aq-a"}">{e(x)}</p>' for k, x in enumerate(a.split("|"))) + '</div>'
        for q, a in t["about_qa"]) + '</div>'


def tag(t, key):
    if key not in TAGGED:
        return ""
    return f'<p class="tag">{e(t["tag_" + key])}</p>'


GRASS = '<div class="grass" aria-hidden="true"></div>'
RING = '<svg viewBox="0 0 64 64" aria-hidden="true"><circle class="trk" cx="32" cy="32" r="28"/><circle class="prg" cx="32" cy="32" r="28"/></svg>'


# ---------------------------------------------------------------- home page
def mirror(t):
    """'מכירה את זה?' as one line: the struck-through word keeps changing."""
    v = t["nb"]
    ws = "".join(f'<b class="{"on" if i == 0 else ""}">{e(w)}</b>' for i, w in enumerate(v["words"]))
    return (f'<section class="sec nb" aria-labelledby="nb-h"><div class="wrap"><p class="nb-eb">{e(v["eb"])}</p>'
            f'<h2 class="nb-h" id="nb-h"><span class="sr-only">{e(v["sr"])}</span><span aria-hidden="true">{e(v["pre"])} <span class="nb-w">{ws}</span><br><em>{e(v["end"])}</em></span></h2>'
            f'<p class="nb-sub">{e(v["sub"])}</p></div></section>')


def mirror_old(t):
    v = t["mv"]
    rows = "".join(f'<li class="mv-l">{e(x)}</li>' for x in v["lines"])
    return (f'<section class="sec mv mv-big a4 cream" aria-labelledby="mv-h"><div class="wrap">'
            f'<h2 class="h2 mv-h" id="mv-h">{e(v["h"])}</h2><ul class="mv-list">{rows}</ul>'
            f'<p class="mv-turn">{e(v["turn"])}</p></div></section>')


def battery(t):
    rows = "".join(f'<li class="bt-d"><span>{e(n)}</span><b dir="ltr">−{d}%</b></li>' for n, d in t["batt"])
    left = 100 - sum(d for _, d in t["batt"])
    return (f'<section class="sec batt" aria-labelledby="bt-h" data-left="{left}"><div class="wrap narrow">{tag(t, "batt")}'
            f'<h2 class="h2" id="bt-h">{hgold(t, "batt_h")}</h2>'
            f'<div class="bt-meter" aria-hidden="true"><div class="bt-cell"><i></i></div><span class="bt-pct" dir="ltr">100%</span></div>'
            f'<ul class="bt-list">{rows}</ul><p class="bt-turn">{e(t["batt_turn"])}</p></div></section>')


def voice(t):
    rows = "".join(f'<li class="vc-p"><p class="vc-in">{"״" if t["lang"]=="he" else "“"}{e(a)}{"״" if t["lang"]=="he" else "”"}</p><p class="vc-out">{e(b)}</p></li>' for a, b in t["voice"])
    return (f'<section class="sec voice cream" id="start" aria-labelledby="vc-h"><div class="wrap vc-wrap">'
            f'<div class="vc-head">{tag(t, "voice")}<h2 class="h2" id="vc-h">{hgold(t, "voice_h")}</h2><p class="lead">{e(t["voice_lead"])}</p>'
            f'</div><ul class="vc-list">{rows}</ul></div></section>')



def chat_story(t):
    """The doubts and answers told as a WhatsApp chat with the coach (preview)."""
    c = t["chat"]
    rows = ""
    for who, kind, val in c["msgs"]:
        if kind == "img":
            body = img(val, c["img_alt"], "ch-img", "(max-width: 760px) 70vw, 320px") + f'<span class="ch-cap">{e(c["img_cap"])}</span>'
        elif kind == "cta":
            body = btn(t, val, "btn btn-gold ch-btn")
        else:
            body = e(val)
        ticks = '<i class="ch-ticks" aria-hidden="true">✓✓</i>' if who == "her" else ""
        rows += f'<li class="ch-m ch-{who} ch-k-{kind}"><span class="sr-only">{e(c["her_sr"] if who == "her" else c["coach_sr"])}: </span><div class="ch-b">{body}{ticks}</div></li>'
    return (f'<section class="sec chat" id="start" aria-labelledby="ch-h"><div class="wrap ch-wrap">'
            f'<div class="ch-head">{tag(t, "voice")}<h2 class="h2" id="ch-h">{hgold(t, "voice_h")}</h2><p class="lead">{e(c["lead"])}</p></div>'
            f'<div class="ch-phone"><div class="ch-top"><img class="ch-av" src="/brand/icon-512.png" alt="" width="40" height="40"><div><b>{e(c["name"])}</b><small>{e(c["status"])}</small></div></div>'
            f'<ol class="ch-list">{rows}</ol></div></div></section>')


def defend(t):
    items = "".join(f'<li class="df reveal"><span class="df-n" dir="ltr">0{i}</span><div><h3>{e(h)}</h3><p>{e(d)}</p></div></li>' for i, (h, d) in enumerate(t["def"], 1))
    return (f'<section class="sec defend" id="defend" aria-labelledby="df-h"><div class="wrap df-wrap">'
            f'<div class="df-head"><p class="tag">{e(t["def_tag"])}</p><h2 class="h2" id="df-h">{hgold(t, "def_h")}</h2><p class="lead">{e(t["def_lead"])}</p></div>'
            f'<div><ol class="df-list">{items}</ol><p class="df-note reveal">{e(t["def_note"])}</p></div></div></section>')


ICON_STOP = [
    '<path d="M6 20h12M9 20v-6l3-2 3 2v6M12 12V4"/>',
    '<path d="M3 12h3l2-5 4 10 2-5h7"/>',
    '<path d="M7 9a5 5 0 0 1 10 0v4a4 4 0 0 1-4 4h-2a4 4 0 0 1-4-4z M7 11h10"/>',
    '<path d="M12 3l2.6 5.4 5.9.8-4.3 4.1 1 5.8L12 16.4 6.8 19.1l1-5.8L3.5 9.2l5.9-.8z"/>',
]


def offer8(t):
    v = t["ps"]
    meta = ' <span aria-hidden="true">·</span> '.join(f"<span>{e(x)}</span>" for x in v["meta"])
    stops = "".join(
        f'<li class="ps-stop"><span class="ps-dot" aria-hidden="true" dir="ltr">{i}</span>'
        f'<div><small>{e(v["weeks_word"])} <span dir="ltr">{e(w)}</span></small><h3>{e(n)}</h3><p>{e(d)}</p></div></li>'
        for i, (w, n, d) in enumerate(v["stops"], 1))
    weeks = "".join(f'<li><b>{e(t["week_word"])} <span dir="ltr">{i}</span> · {e(h)}</b> <span>{e(d)}</span></li>' for i, (h, d, m) in enumerate(t["weeks"], 1))
    return (f'<section class="sec ps" id="program" aria-labelledby="prog-h"><div class="wrap">'
            f'<div class="ps-head">{tag(t, "program")}<h2 class="h2 prog-title" id="prog-h" dir="ltr">{e(t["prog_h"])}</h2>'
            f'<p class="ps-line">{e(nodot(v["line"]))}</p><p class="ps-meta">{meta}</p></div>'
            f'<ol class="ps-route"><i class="ps-rail" aria-hidden="true"><i></i><u class="ps-spark"></u></i>{stops}<li class="ps-win" aria-hidden="true"><span class="ps-win-glow"></span><img class="ps-win-img" src="/media/win-boxer.png?v={VER}" alt="" width="360" height="340" loading="lazy"></li></ol>'
            f'<p class="ps-out">{e(v["out"])}</p>'
            f'<details class="po-weeks"><summary><span>{e(v["weeks_btn"])}</span><span class="qa-x" aria-hidden="true"></span></summary><ol>{weeks}</ol></details>'
            f'<div class="ps-foot">{btn(t, t["prog_cta"], "btn btn-gold magnetic")}</div>'
            f'</div></section>')


def rr_letters(word):
    return "".join('<span class="rr-sp"></span>' if ch == " " else f'<span class="rr-l"><b>{e(ch)}</b></span>' for ch in word)


def home(t):
    lang = t["lang"]
    path, alt = {"he": ("/", "/en/"), "ru": ("/ru/", "/")}.get(lang, ("/en/", "/"))
    h1 = "".join(f'<span class="h1-line">' + " ".join(f'<span class="w"><span>{e(w)}</span></span>' for w in nodot(line).split()) + "</span>" for line in t["hero_h1"])
    pains = "".join(f'<li><span class="pl">{e(p)}</span></li>' for p in t["pain"])
    facts = "".join(f'<div class="fact"><dt>{e(l)}</dt><dd><span class="num" data-count="{n}" dir="ltr">{e(n)}</span></dd></div>' for n, l in t["what_facts"])
    rounds = "".join(f'<li class="round"><figure>{media(i, alt, "round-img", "(max-width: 760px) 80vw, 30vw")}<figcaption><h4>{e(h)}</h4><p>{e(p)}</p></figcaption></figure></li>' for n, (i, h, p, alt) in enumerate(t["rounds"], 1))
    cards = ""
    for c in t["for"]:
        media_html = media(c["img"], c["alt"], "card-img", "(max-width: 760px) 100vw, 33vw") if c["img"] else placeholder(t, c["ph"])
        k = len(cards and cards.split("<article")) if cards else 1
        cards += (f'<article class="aud aud-text fc"><span class="aud-n" dir="ltr" aria-hidden="true">0{k}</span><div class="aud-body">'
                  f'<h3>{e(c["h"])}</h3><p class="aud-pain"><span>{e(t["pain_prefix"])}</span> <s class="x">{e(c["pain"])}</s></p><p class="aud-change">{e(c["change"])}</p></div></article>')
    steps = "".join(f'<li class="step reveal"><span class="step-n" dir="ltr">{RING}<small>{e(t["step_word"])}</small>{i}</span><h3>{e(h)}</h3><p>{e(p)}</p></li>' for i, (h, p) in enumerate(t["trial_steps"], 1))
    pfacts = "".join(f'<div class="fact"><dt>{e(l)}</dt><dd><span class="num" data-count="{n}" dir="ltr">{e(n)}</span></dd></div>' for n, l in t["prog_facts"])
    C8 = 2 * 3.14159 * 84
    p8segs = "".join(f'<circle class="p8-seg" cx="100" cy="100" r="84" stroke-dasharray="{C8 / 8 - 5:.1f} {C8 - C8 / 8 + 5:.1f}" stroke-dashoffset="{-(i * C8 / 8):.1f}"/>' for i in range(8))
    p8steps = "".join(
        f'<li class="p8-step" data-wk="{e(t["week_word"])}" data-i="{i}" data-phase="{i // 2}" data-feel="{e(t["week_feel"][i])}" data-t="{e(h)}" data-d="{e(d)}" data-m="{e(m)}">'
        f'<h3>{e(t["week_word"])} {i + 1} · {e(t["week_feel"][i])}: {e(h)}</h3><p>{e(d)}</p><p><b>{e(t["milestone_word"])}</b> {e(m)}</p></li>'
        for i, (h, d, m) in enumerate(t["weeks"]))
    p8phases = t["prog_phases"]
    about = "".join(f'<blockquote class="about-quote"><p>{e(p)}</p></blockquote>' if k == 0 else f"<p>{e(p)}</p>" for k, p in enumerate(t["about"][1:]))
    creds = "".join(f'<li>{e(x)}</li>' for x in t["about_facts"])
    reviews = ""
    if CFG["show_testimonials"]:
        def rv(k, name, txt):
            slug = t["review_photo"][k]
            photo = (f'<img class="rv-photo" src="/media/review-{slug}.jpg?v={VER}" alt="{e(name)}" width="320" height="400" loading="lazy">'
                     if (ROOT / "media" / f"review-{slug}.jpg").exists() else f'<span class="rv-photo rv-initial" aria-hidden="true">{e(name[0])}</span>')
            return (f'<figure class="rv">{photo}<div class="rv-body"><blockquote><p class="rv-q">{e(t["review_hl"][k])}.</p>'
                    f'</blockquote><figcaption><b>{e(name)}</b> · <span>{e(t["review_sub"][k])}</span></figcaption><details class="rv-more"><summary>{e(t["review_more"])}</summary><p>{e(txt)}</p></details></div></figure>')
        q = "".join(rv(k, name, txt) for k, (name, txt) in enumerate(t["reviews"]))
        reviews = f'<section class="sec reviews cream rv-white" id="reviews" aria-labelledby="rv-h"><div class="wrap">{tag(t, "reviews")}<h2 class="h2" id="rv-h">{hgold(t, "reviews_h")}</h2><div class="rv-grid">{q}</div><div class="rv-foot reveal"><p>{e(t["reviews_cta"])}</p>{btn(t, t["cta_trial"], "btn btn-gold magnetic")}</div></div></section>'
    faq_arrow = "←" if t["lang"] == "he" else "→"
    faq = "".join(
        f'<details class="qa"><summary><span class="qa-n" aria-hidden="true">{i + 1:02d}</span><span class="qa-t">{e(q)}</span><span class="qa-x" aria-hidden="true"></span></summary>'
        f'<div class="qa-a"><span class="qa-bar" aria-hidden="true"></span><p>{e(a)}</p>'
        + (f'<a class="qa-cta js-wa" href="{wa_href(t["lang"])}" target="_blank" rel="noopener">{e(t["faq_cta"])} <span aria-hidden="true">{faq_arrow}</span><span class="sr-only"> {e(t["new_tab"])}</span></a>' if i in t["faq_cta_at"] else "")
        + '</div></details>' for i, (q, a) in enumerate(t["faq"]))
    faq_items = re.findall(r'<details class="qa">.*?</details>', faq, flags=re.S)
    faq_top, faq_rest = "".join(faq_items[:t["faq_top"]]), "".join(faq_items[t["faq_top"]:])
    trial_line = f'<p class="trial-line"><span>{"אימון ניסיון" if lang=="he" else "Trial session"}</span> <b dir="ltr">49 ₪</b> <span>{e(" ".join(t["instead_of"].split()[:-2]))}</span> <s>{e(" ".join(t["instead_of"].split()[-2:]))}</s></p>'

    return head(t, t["title"], t["description"], path, alt, CFG["noindex"]) + schema(t, path) + "\n</head>\n<body class=\"home\">\n" + header(t, True) + f"""
<main id="main">
  <section class="hero" aria-labelledby="hero-h">
    <div class="hero-beams" aria-hidden="true"><i class="hb-src"></i><i class="hb b1"></i><i class="hb b2"></i><i class="hb b3"></i><i class="hb b4"></i><i class="hb b5"></i></div>
    <div class="hero-media" aria-hidden="true">
      <video class="hero-video" autoplay muted loop playsinline preload="auto"></video>
      <script data-cfasync="false">(function(v){{if(!v)return;var w=matchMedia('(min-width: 1000px)').matches,split=/[?&]hero=split\\b/.test(location.search),h=document.querySelector('.hero');if(h)h.classList.add(split?'hero--split':'hero--full');var src=split?(w?'/media/hero-v3-1080':'/media/hero-v3-720'):(w?'/media/hero-v4-w':'/media/hero-v4-m');v.poster=(split?'/media/hero-v3-poster.jpg':(w?'/media/hero-v4-w.jpg':'/media/hero-v4-m.jpg'))+'?v={VER}';if(document.documentElement.classList.contains('intro-on')||matchMedia('(prefers-reduced-motion: reduce)').matches)v.removeAttribute('autoplay');v.src=src+'.mp4?v={VER}';if(!v.hasAttribute('autoplay')){{v.pause();return;}}var p=v.play();p&&p.catch&&p.catch(function(){{}});}})(document.querySelector('.hero-video'));</script>
      <div class="hero-shade"></div>
      <div class="hero-fx"></div>
    </div>
    <div class="wrap hero-inner">
      {tag(t, 'hero')}
      <p class="h1">{h1}</p>
      <h1 class="hero-sub" id="hero-h">{e(nodot(t['hero_sub'])).replace('. ', '<br>', 1)}</h1>
      <div class="hero-cta"><a class="btn btn-gold btn-lg magnetic js-wa" href="{wa_href(t['lang'])}" target="_blank" rel="noopener"><span>{e(t['cta_trial'])}</span><span class="sr-only"> {e(t['new_tab'])}</span></a></div>
    </div>
  </section>
  <div class="intro" aria-hidden="true">
    <div class="ir-half ir-top"></div><div class="ir-half ir-bot"></div>
    <div class="ir-ropes"><i class="ir-r1"></i><i class="ir-r2"><b></b><b></b></i><i class="ir-r3"></i><span class="ir-post ir-pl"></span><span class="ir-post ir-pr"></span></div>
    <div class="ir-spots"><i></i><i></i><i></i></div>
    <div class="ir-flash"></div>
    <div class="intro-in"><img class="intro-logo" src="/brand/logo.webp" alt="" width="1202" height="468"><p class="intro-cap">{e(t['intro_cap'])}</p><span class="ir-load"><i></i></span></div>
  </div>

  {chat_story(t)}

  <section class="sec what" id="what" aria-labelledby="what-h">
    <div class="wrap what-grid">
      <div class="what-side">
        <div class="h2-wrap">{tag(t, 'what')}<h2 class="h2" id="what-h">{hgold(t, 'what_h')}</h2></div>
        <div class="what-desc">{('<p class="what-kick">' + '<br>'.join(e(nodot(x)) for x in t['what_kick']) + '</p>') if t['what_kick'] else ''}<p class="lead">{e(t['what_lead'])}</p></div>
        <dl class="facts reveal">{facts}</dl>
      </div>
      <div class="what-main">
      <h3 class="h3 rounds-h">{e(t['rounds_h'])}</h3>
      <ol class="rounds rd6" tabindex="0" aria-label="{e(t['rounds_h'])}">{rounds}</ol>
      </div>
    </div>
  </section>


  {defend(t)}
  {reviews}
  {gallery(t)}

  <section class="sec about alt ab3" id="about" aria-labelledby="about-h">
    {GRASS}
    <div class="wrap about-grid">
      <figure class="about-photo">{img('avi-coach', t['about_alt'], 'about-img', '(max-width: 760px) 100vw, 40vw')}</figure>
      <div class="about-text">
        {tag(t, 'about')}<h2 class="h2" id="about-h">{hgold(t, 'about_h')}</h2>
        <p class="about-years"><span class="num" data-count="{t['about_years']}" dir="ltr">{t['about_years']}</span><span>{e(t['about_years_label'])}</span></p>
        {about_story(t) if t.get("about_story") else about_qa(t) if t.get("about_qa") else about + f'<ul class="about-facts">{creds}</ul>'}
      </div>
    </div>
  </section>

  {offer8(t)}


  <section class="sec faq alt" id="faq" aria-labelledby="faq-h">
    {GRASS}
    <div class="wrap faq-wrap">
      {tag(t, 'faq')}<h2 class="h2" id="faq-h">{hgold(t, 'faq_h')}</h2>
      <div class="qa-list">{faq_top}<details class="faq-more"><summary><span>{e(t['faq_more'].format(n=len(t['faq']) - t['faq_top']))}</span><span class="qa-x" aria-hidden="true"></span></summary>{faq_rest}</details></div>
    </div>
  </section>

  <section class="final rr" id="final" aria-labelledby="final-h">
    <i class="rr-sun" aria-hidden="true"></i><i class="rr-ring" aria-hidden="true"></i>
    <div class="wrap final-inner">
      {tag(t, 'final')}
      <h2 class="rr-h" id="final-h" aria-label="{e(' '.join(t['rr']))}">{''.join(f'<span class="rr-w{" rr-gold" if k == len(t["rr"]) - 1 else ""}" aria-hidden="true">{rr_letters(w)}</span> ' for k, w in enumerate(t['rr']))}</h2>
      <a class="btn btn-gold btn-lg magnetic js-wa rr-btn" href="{wa_href(t['lang'])}" target="_blank" rel="noopener"><span>{e(t['cta_trial'])}</span><span class="sr-only"> {e(t['new_tab'])}</span></a>
      <p class="final-note">{e(t['final_note'])}</p>
    </div>
  </section>
</main>
""" + footer(t) + floating(t) + "</body>\n</html>\n"


# ---------------------------------------------------------------- legal pages
def health_form(lang):
    f = HEALTH_FORM[lang]
    fields = "".join(f'<div class="hf-field"><span>{e(x)}</span><span class="hf-line"></span></div>' for x in f["fields"])
    qs = "".join(f'<li><span class="hf-q">{e(q)}</span><span class="hf-yn"><span class="hf-box"></span>{e(f["yes"])}<span class="hf-box"></span>{e(f["no"])}</span></li>' for q in f["questions"])
    signs = "".join(f'<div class="hf-field"><span>{e(x)}</span><span class="hf-line"></span></div>' for x in f["sign"])
    return (f'<div class="hf"><div class="hf-fields">{fields}</div><p>{e(f["intro"])}</p><ol class="hf-qs">{qs}</ol>'
            f'<p class="hf-note">{e(f["note"])}</p><p class="hf-declare">{e(f["declare"])}</p><div class="hf-fields">{signs}</div>'
            f'<p class="no-print"><button type="button" class="btn btn-gold js-print">{e(f["print"])}</button></p></div>')


def legal_page(t, slug):
    lang = t["lang"]
    page = PAGES[slug][lang]
    path = legal_url(lang, slug)
    alt = legal_url("en" if lang == "he" else "he", slug)
    body = ""
    for kind, val in page["blocks"]:
        if kind == "h":
            body += f"<h2>{e(val)}</h2>"
        elif kind == "p":
            body += f"<p>{e(val.format(wa_display=WA_DISPLAY, coordinator=CFG['accessibility_coordinator'][lang]))}</p>"
        elif kind == "ul":
            body += "<ul>" + "".join(f"<li>{e(i)}</li>" for i in val) + "</ul>"
        elif kind == "form":
            body += health_form(lang)
    todo = ""
    return todo + head(t, f"{page['title']} | BoxingRise", t["legal_desc"].format(page["title"]), path, alt, CFG["noindex"] or "legal") + "</head>\n<body class=\"legal\">\n" + header(t, False, alt) + f"""
<main id="main" class="legal-main">
  <div class="wrap narrow">
    <p class="crumb"><a href="{base(lang)}">{e(t['back_home'])}</a></p>
    <h1 class="legal-h1">{e(page['title'])}</h1>
    <p class="updated">{e(UPDATED[lang])}</p>
    <div class="legal-body">{body}</div>
  </div>
</main>
""" + footer(t) + floating(t) + "</body>\n</html>\n"


def not_found():
    t = HE
    return head(t, "הדף לא נמצא | BoxingRise", "הדף לא נמצא – BoxingRise", "/404", "/404", True) + "</head>\n<body class=\"legal\">\n" + header(t, False) + f"""
<main id="main" class="legal-main">
  <div class="wrap narrow">
    <h1 class="legal-h1">הדף לא נמצא</h1>
    <div class="legal-body"><p>הקישור שהגעת אליו לא קיים או שהדף הועבר.</p>
    <p><a class="btn btn-gold" href="/">לדף הבית</a></p>
    <p lang="en" dir="ltr">This page doesn't exist. <a href="/en/">Go to the English home page</a>.</p></div>
  </div>
</main>
""" + footer(t) + floating(t) + "</body>\n</html>\n"



# ---------------------------------------------------------------- local landing page (Hebrew only)
YARKON_FAQ = ["איפה מתאמנים?", "מה להביא?", "צריך ניסיון קודם?", "המאמן גבר. זה בסדר?", "כמה זה עולה?"]


def yarkon_page():
    t = HE
    path = "/yarkon"
    title = "אימון אגרוף לנשים בפארק הירקון | אימון אישי אחד על אחת | BoxingRise"
    desc = "אימון אגרוף אישי לנשים בפארק הירקון בתל אביב: אחד על אחת, 60 דקות, כפפות וכריות עליי. אימון ניסיון ב־49 ₪ במקום 250 ₪."
    faq = [(q, a) for q, a in t["faq"] if q in YARKON_FAQ]
    reviews = "".join(f'<figure class="yk-rev"><blockquote>{e(q)}</blockquote><figcaption>{e(n)}</figcaption></figure>' for n, q in t["reviews"])
    faq_html = "".join(f'<details class="yk-q"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)
    sch = {"@context": "https://schema.org", "@type": "Service", "name": "אימון אגרוף אישי לנשים בפארק הירקון",
           "serviceType": "Private boxing coaching for women", "url": SITE + path, "inLanguage": "he",
           "provider": {"@id": SITE + "/#business"},
           "areaServed": {"@type": "Park", "name": "פארק הירקון", "alternateName": "Yarkon Park",
                          "address": {"@type": "PostalAddress", "addressLocality": "Tel Aviv-Yafo", "addressCountry": "IL"}},
           "offers": {"@type": "Offer", "name": "אימון ניסיון", "price": str(CFG["trial_price"]), "priceCurrency": "ILS"}}
    fq = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "he", "url": SITE + path,
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    ld = "".join('<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>" for d in (sch, fq))
    return head(t, title, desc, path, None, CFG["noindex"]) + ld + "</head>\n<body class=\"legal yk\">\n" + header(t, False, "/en/") + f"""
<main id="main" class="legal-main yk-main">
  <div class="wrap narrow">
    <p class="crumb"><a href="/">{e(t['back_home'])}</a></p>
    <p class="yk-tag">פארק הירקון · תל אביב</p>
    <h1 class="legal-h1 yk-h1">אימון אגרוף אישי לנשים בפארק הירקון</h1>
    <p class="yk-lead">אגרוף אחד על אחת, באוויר הפתוח, בפארק הירקון. {e(t['what_lead'])}</p>
    <p class="yk-cta">{btn(t, t['cta_trial'], 'btn btn-gold btn-lg')}</p>
    <div class="yk-pics">{img("galv-01", t["gal_alts"][0], "yk-img", "(max-width: 760px) 50vw, 340px")}{img("galv-02", t["gal_alts"][1], "yk-img", "(max-width: 760px) 50vw, 340px")}</div>
    <div class="legal-body">
      <h2>למה בפארק?</h2>
      <ul>
        <li>אוויר פתוח ודשא, במקום חדר כושר סגור.</li>
        <li>מקום ציבורי ופתוח. אפשר להגיע עם חברה, ואת קובעת את הקצב.</li>
        <li>רק את והמאמן, בלי קהל ובלי השוואות.</li>
        <li>כפפות וכריות עליי. את מביאה רק בגדי ספורט, נעליים נוחות ובקבוק מים.</li>
      </ul>
      <h2>איך נראה אימון</h2>
      <p>60 דקות של כושר, טכניקת אגרוף קלאסי ועבודה על כריות. לומדים איך לעמוד, לזוז ולהכות, ומשלבים תרגילי כוח לפי הרמה שלך. לא צריך ניסיון קודם, ואין ספארינג חובה.</p>
      <h2>מי המאמן</h2>
      <p>אבי אניחוביץ: 30 שנה באומנויות לחימה ובספורט קרבי, חגורה שחורה בג׳ו־ג׳יטסו יפני, יותר מעשור של מואי תאי ובשנים האחרונות אגרוף קלאסי. <a href="/#about">עוד עליי</a></p>
      <h2>כמה זה עולה</h2>
      <p>אימון ניסיון: 49 ₪ במקום 250 ₪. תשלום בביט, בפייבוקס או במזומן. לא נוח לך להגיע לירקון? אפשר גם בפארק ליד הבית שלך באזור המרכז.</p>
      <h2>מה אומרות המתאמנות</h2>
      <div class="yk-revs">{reviews}</div>
      <h2>שאלות נפוצות</h2>
      <div class="yk-faq">{faq_html}</div>
    </div>
    <p class="yk-cta yk-cta-end">{btn(t, t['cta_trial'], 'btn btn-gold btn-lg')}</p>
  </div>
</main>
""" + footer(t) + floating(t) + "</body>\n</html>\n"


# ---------------------------------------------------------------- images
IMG_SIZES = {}


def optimise_images():
    from PIL import Image
    out = ROOT / "media" / "opt"
    out.mkdir(parents=True, exist_ok=True)
    for name in ["avi-portrait", "avi", "avi-park", "avi-pro", "avi-coach", "round-1", "round-2", "round-3", "gallery-1", "gallery-2", "gallery-4"] + GALLERY:
        im = Image.open(ROOT / "media" / f"{name}.jpg").convert("RGB")
        IMG_SIZES[name] = im.size
        for w in (480, 900):
            target = out / f"{name}-{w}.webp"
            if not target.exists():
                r = im.copy()
                r.thumbnail((w, w * 2))
                r.save(target, "WEBP", quality=78, method=6)


# ---------------------------------------------------------------- write
def en_rules_as(css, lang):
    """Copy every rule whose selector mentions html[lang="en"] (keeping its @media wrapper) for another LTR language."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, i, n = [], 0, len(css)
    def block(j):  # j at "{"; return index after matching "}"
        d = 0
        for k in range(j, n):
            if css[k] == "{": d += 1
            elif css[k] == "}":
                d -= 1
                if d == 0: return k + 1
        return n
    def rules(chunk):
        return [m.group(0).strip().replace('html[lang="en"]', f'html[lang="{lang}"]')
                for m in re.finditer(r'[^{}]*html\[lang="en"\][^{}]*\{[^{}]*\}', chunk)]
    while i < n:
        j = css.find("{", i)
        if j < 0: break
        sel = css[i:j].strip(); k = block(j)
        if sel.startswith("@media") or sel.startswith("@supports"):
            inner = rules(css[j + 1:k - 1])
            if inner: out.append(sel + " { " + " ".join(inner) + " }")
        elif 'html[lang="en"]' in sel:
            out += rules(css[i:k])
        i = k
    return out


def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def main():
    optimise_images()
    write("index.html", home(HE))
    write("en/index.html", home(EN))
    write("ru/index.html", home(RU))
    css = open(ROOT / "assets/site.css", encoding="utf-8").read()
    ru_rules = en_rules_as(css, "ru")
    write("assets/ru.css", "/* generated by build.py from the English rules + Cyrillic fonts (draft) */\n"
          + "\n".join(r.strip() for r in ru_rules) + "\n"
          'html[lang="ru"] { --display: "Roboto Condensed", sans-serif; --latin: "Roboto Condensed", sans-serif; --body: "Roboto", system-ui, -apple-system, "Segoe UI", Arial, sans-serif; }\n'
          'html[lang="ru"] .h1, html[lang="ru"] .h2, html[lang="ru"] .final-h, html[lang="ru"] .m-menu a:not(.btn) { font-weight: 700; letter-spacing: -.005em; }\n')
    for slug in PAGES:
        write(f"{slug}.html", legal_page(HE, slug))
        write(f"en/{slug}.html", legal_page(EN, slug))
    write("yarkon.html", yarkon_page())
    write("404.html", not_found())
    write("config.js", "/* Single source: src/config.json. Edit there and run python3 src/build.py */\n"
          f"window.BR_CONFIG = {json.dumps({'whatsapp': NUM, 'message': CFG['whatsapp_message'], 'question': CFG['whatsapp_question'], 'analytics': {k: v for k, v in CFG.get('analytics', {}).items() if not k.startswith('_')}}, ensure_ascii=False)};\n")
    urls = ["/", "/en/", "/ru/", "/yarkon"]  # only the pages that bring clients; legal pages are noindex
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{LASTMOD}</lastmod></url>\n" for u in urls) + "</urlset>\n"
    write("sitemap.xml", sm)
    write("llms.txt", llms())
    write("robots.txt", ("User-agent: *\nDisallow: /\n" if CFG["noindex"] else "User-agent: *\nAllow: /\n") + f"\nSitemap: {SITE}/sitemap.xml\n")
    print("built", len(urls) + 2 * len(PAGES), "pages")


if __name__ == "__main__":
    main()
