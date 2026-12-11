"""i18n.py — the one table of languages and UI strings that tools/build.py renders from.

The site is English at the root and one subfolder per further language (/de/, …),
on this domain, never a subdomain. English URLs never change.

To add a language (say French):

  1. Add a "fr" entry to LANGS and a "fr" entry to STRINGS (copy "de", translate
     every value — build.py fails on a missing key, so nothing renders half-English).
  2. Hand-write fr/index.html and fr/blog/index.html (copy the de/ ones; the landing
     page is written for that market, not translated line by line) and add both
     pairs to PAGE_ALTERNATES so hreflang links them to / and /blog/.
  3. Add /fr/ and /fr/blog/ <url> entries to sitemap.xml (outside the generated region).
  4. Write posts in posts/fr/<slug>.md and run tools/build.py. It renders
     fr/blog/<slug>/, fr/blog/index.html, fr/feed.xml, the sitemap rows, the
     llms.txt section, and the language switcher in every footer.

Posts get hreflang only when they really are the same article in two languages:
a non-English post sets `translationOf: <english-slug>`. A German post written for
German law is not a translation of an English post, so it carries none.
"""

from __future__ import annotations

# Order is the order of the footer language switcher.
LANGS = {
    "en": {
        "name": "English",
        "html_lang": "en",
        "og_locale": "en_US",
        "prefix": "",                      # / and /blog/
        "posts_dir": "posts",
        "feed": "/feed.xml",
        "store": "https://apps.apple.com/app/id6747742961?ct=site-wrnty&mt=8",
        "badge": "/images/app-store-badge.svg",
        "llms_heading": "## Blog",
    },
    "de": {
        "name": "Deutsch",
        "html_lang": "de",
        "og_locale": "de_DE",
        "prefix": "/de",                   # /de/ and /de/blog/
        "posts_dir": "posts/de",
        "feed": "/de/feed.xml",
        # The German storefront; ct= attributes the click to this site in App Analytics.
        "store": "https://apps.apple.com/de/app/id6747742961?ct=site-wrnty-de&mt=8",
        "badge": "/images/app-store-badge-de.svg",
        "llms_heading": "## Deutsch",
    },
}

DEFAULT_LANG = "en"            # x-default points at the English page

# Hand-written pages that exist in more than one language. Only these (and posts
# with `translationOf:`) get hreflang alternates. Paths are site paths.
PAGE_ALTERNATES = [
    {"en": "/", "de": "/de/"},
    {"en": "/blog/", "de": "/de/blog/"},
]

# Every hand-written page that carries the footer language switcher
# (BLOG:LANGS markers), with its language.
HANDWRITTEN = {
    "index.html": "en",
    "about.html": "en",
    "contact.html": "en",
    "privacy-policy.html": "en",
    "404.html": "en",
    "blog/index.html": "en",
    "de/index.html": "de",
    "de/blog/index.html": "de",
}

MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"],
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli",
           "August", "September", "Oktober", "November", "Dezember"],
}


def date_long(lang: str, d) -> str:
    if lang == "de":
        return f"{d.day}. {MONTHS['de'][d.month - 1]} {d.year}"
    return f"{d.day} {MONTHS['en'][d.month - 1]} {d.year}"


# UI strings. Keys are referenced from tools/templates/post.html as {{S_<KEY>}}
# (upper-cased) and from build.py as S(lang, "key").
STRINGS = {
    "en": {
        "skip": "Skip to content",
        "menu": "Menu",
        "nav_features": "Features",
        "nav_how": "How it works",
        "nav_pricing": "Pricing",
        "nav_blog": "Blog",
        "nav_faq": "FAQ",
        "nav_get_app": "Get the app",
        "nav_cta": "Get wrnty",
        "crumb_home": "Home",
        "crumb_blog": "Blog",
        "min_read": "{n} min read",
        "read_it": "Read it →",
        "by": "By",
        "edited_by": "Edited by",
        "all_posts": "← All posts",
        "cta_title": "Stop losing money to expired warranties",
        "cta_text": "wrnty keeps every warranty and receipt in one place and reminds you before each one runs out. One-time purchase, no subscription.",
        "badge_aria": "Download wrnty on the App Store",
        "badge_alt": "Download on the App Store",
        "keep_reading": "Keep reading",
        "common_questions": "Common questions",
        "sources": "Where this comes from",
        "footer_about": "Every warranty, receipt and expiry date in one place — so when something breaks, you claim it instead of paying for it twice. One-time purchase, private by design. Built by 12F ApS in Denmark.",
        "footer_product": "Product",
        "footer_more": "More",
        "footer_app_store": "App Store",
        "footer_blog": "Blog",
        "footer_rss": "RSS feed",
        "footer_about_link": "About",
        "footer_warranty": "Brand warranties",
        "footer_rights": "Your rights",
        "footer_tools": "Free tools",
        "footer_contact": "Contact",
        "footer_privacy": "Privacy policy",
        "footer_copy": "&copy; 2026 12F ApS · CVR 45362957 · Denmark · GDPR compliant",
        "footer_req": "Requires iOS 17 or later · iPhone",
        "lang_switch": "Language",
        "blog_name": "wrnty Blog",
        "blog_desc": "Practical advice on warranties, receipts and buying smart.",
        "feed_desc": "Practical advice on warranties, receipts and buying smart — from the team behind wrnty.",
        "redirect_title": "This post has moved",
        "tag_warranty-tips": "warranty-tips",
        "tag_organizing": "organizing",
        "tag_buying-guides": "buying-guides",
    },
    "de": {
        "skip": "Zum Inhalt springen",
        "menu": "Menü",
        "nav_features": "Funktionen",
        "nav_how": "So funktioniert's",
        "nav_pricing": "Preis",
        "nav_blog": "Ratgeber",
        "nav_faq": "Fragen",
        "nav_get_app": "App laden",
        "nav_cta": "wrnty laden",
        "crumb_home": "Start",
        "crumb_blog": "Ratgeber",
        "min_read": "{n} Min. Lesezeit",
        "read_it": "Weiterlesen →",
        "by": "Von",
        "edited_by": "Redaktion:",
        "all_posts": "← Alle Artikel",
        "cta_title": "Keine Garantie mehr verfallen lassen",
        "cta_text": "wrnty bewahrt Garantien und Kassenbons an einem Ort auf und erinnert Sie, bevor eine Frist abläuft. Einmalkauf, kein Abo.",
        "badge_aria": "wrnty im App Store laden",
        "badge_alt": "Laden im App Store",
        "keep_reading": "Weiterlesen",
        "common_questions": "Häufige Fragen",
        "sources": "Quellen",
        "footer_about": "Garantien, Kassenbons und Fristen an einem Ort – damit Sie im Schadensfall reklamieren, statt doppelt zu zahlen. Einmalkauf, ohne Konto. Entwickelt von 12F ApS in Dänemark.",
        "footer_product": "App",
        "footer_more": "Mehr",
        "footer_app_store": "App Store",
        "footer_blog": "Ratgeber",
        "footer_rss": "RSS-Feed",
        "footer_about_link": "Über uns (englisch)",
        "footer_warranty": "Herstellergarantien (englisch)",
        "footer_rights": "Verbraucherrechte (englisch)",
        "footer_tools": "Kostenlose Tools (englisch)",
        "footer_contact": "Kontakt (englisch)",
        "footer_privacy": "Datenschutz (englisch)",
        "footer_copy": "&copy; 2026 12F ApS · CVR 45362957 · Dänemark · DSGVO-konform",
        "footer_req": "Benötigt iOS 17 oder neuer · iPhone",
        "lang_switch": "Sprache",
        "blog_name": "wrnty Ratgeber",
        "blog_desc": "Ratgeber zu Gewährleistung, Garantie und Kassenbons – nach deutschem Recht, mit Quellen.",
        "feed_desc": "Ratgeber zu Gewährleistung, Garantie und Kassenbons nach deutschem Recht – vom Team hinter wrnty.",
        "redirect_title": "Dieser Artikel ist umgezogen",
        "tag_warranty-tips": "Gewährleistung & Garantie",
        "tag_organizing": "Ordnung & Belege",
        "tag_buying-guides": "Kaufberatung",
    },
}


def S(lang: str, key: str) -> str:
    try:
        return STRINGS[lang][key]
    except KeyError:
        raise KeyError(f"tools/i18n.py: STRINGS[{lang!r}] has no {key!r}")


def check_tables() -> list[str]:
    """Every language defines every string and every LANGS field."""
    problems = []
    keys = set(STRINGS[DEFAULT_LANG])
    fields = set(LANGS[DEFAULT_LANG])
    for lang in LANGS:
        if lang not in STRINGS:
            problems.append(f"tools/i18n.py: no STRINGS[{lang!r}]")
            continue
        missing = keys - set(STRINGS[lang])
        if missing:
            problems.append(f"tools/i18n.py: STRINGS[{lang!r}] lacks {sorted(missing)}")
        missing = fields - set(LANGS[lang])
        if missing:
            problems.append(f"tools/i18n.py: LANGS[{lang!r}] lacks {sorted(missing)}")
        if lang not in MONTHS:
            problems.append(f"tools/i18n.py: no MONTHS[{lang!r}]")
    return problems
