"""i18n.py — the table of languages and the UI strings that tools/build.py renders from.

The site is English at the root and one subfolder per further language (/de/, /fr/,
/pt-br/, /zh-hans/ …), on this domain, never a subdomain. English URLs never change.
English pages are hand-written. Every other language is generated from one content
file, content/landing/<code>.json, holding all of that language's copy: the landing
page, the UI strings posts use, the date format. That keeps 45 languages maintainable.

To add a language (say Icelandic, `is`):

  1. Add a row to TABLE below: URL code, native name, html lang, og:locale, App Store
     storefront, badge, text direction, the /rights/ page for its market (or None),
     and the screenshot folder (an App Store locale, or "en-US" as the fallback).
  2. Write content/landing/is.json: copy fr.json, and write it *for that market* in
     native, idiomatic language, not translated line by line. content/landing/README.md
     has the rules and the field list. build.py validates every field and fails on a
     missing one, so nothing renders half-English.
  3. Screenshots and badge (needs Pillow + numpy, and asc logged in):
       uv run --with pillow --with numpy python3 tools/store-assets.py is   # App Store locale
       python3 tools/store-assets.py --badge is
     The first cuts the live App Store screenshots to images/screenshots/<locale>/;
     the second fetches Apple's localized badge (None in TABLE if Apple has none).
  4. python3 tools/build.py. It renders /is/index.html, adds the language to the
     hreflang set of every landing page, the sitemap, the llms.txt "Languages" list
     and the footer language switcher. No blog index, feed or blog link appears
     until the language has a post.

A language's blog switches on with its first post, posts/<code>/<slug>.md: build.py
then renders /<code>/blog/<slug>/, /<code>/blog/, /<code>/feed.xml, the teaser and
nav link on the landing page, and the llms sections. The content file then also
needs `landing.blog`, `blog_index` and `llms` — the build says so if they are missing.

Posts get hreflang only when they really are the same article in two languages:
a non-English post sets `translationOf: <english-slug>`. A German post written for
German law is not a translation of an English post, so it carries none.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = ROOT / "content" / "landing"
APP_ID = "6747742961"


def store_url(ct: str, storefront: str = "") -> str:
    """The listing in one storefront, with a ct= campaign token (as build.py app_store_url)."""
    country = f"{storefront}/" if storefront else ""
    return f"https://apps.apple.com/{country}app/id{APP_ID}?ct={ct[:40]}&mt=8"


# One row per language besides English, in language-switcher order.
#   code       URL prefix and content file name (lowercase BCP 47)
#   name       native name, shown in the language switcher
#   html_lang  <html lang> and hreflang
#   og_locale  og:locale
#   storefront App Store country of the store link (ct=site-wrnty-<code>)
#   badge      Apple's localized badge, images/app-store-badge-<badge>.svg, or None
#              where Apple has none (the English badge is used)
#   dir        "ltr" or "rtl"
#   rights     the /rights/ page (English) for that market, or None
#   shots      images/screenshots/<shots>/ — the App Store locale the screenshots were
#              cut from, or "en-US" where App Store Connect has no such localization
#
# Regional choices (#32), matching the App Store listings the app has:
#   es = Spain (es-ES listing), es-mx = Mexico and Latin America (es-MX listing);
#   pt-br and pt-pt are separate listings with different everyday words (nota fiscal /
#   talão, celular / telemóvel); zh-hans = mainland China, zh-hant = Taiwan, which Hong
#   Kong also reads (zh-HK has no listing of its own); nb = Norwegian Bokmål (the
#   "no" listing). Bulgarian, Lithuanian and Kazakh are in the app but have no App
#   Store Connect localization, so they use the English screenshots.
TABLE = [
    # code     name                   html_lang  og_locale storefront badge   dir    rights              shots
    ("de",      "Deutsch",              "de",      "de_DE", "de", "de",      "ltr", "/rights/germany/", "de-DE"),
    ("fr",      "Français",             "fr",      "fr_FR", "fr", "fr",      "ltr", "/rights/eu/",      "fr-FR"),
    ("es",      "Español (España)",     "es",      "es_ES", "es", "es",      "ltr", "/rights/eu/",      "es-ES"),
    ("es-mx",   "Español (México)",     "es-MX",   "es_MX", "mx", "es-mx",   "ltr", None,               "es-MX"),
    ("pt-br",   "Português (Brasil)",   "pt-BR",   "pt_BR", "br", "pt-br",   "ltr", None,               "pt-BR"),
    ("pt-pt",   "Português (Portugal)", "pt-PT",   "pt_PT", "pt", "pt-pt",   "ltr", "/rights/eu/",      "pt-PT"),
    ("it",      "Italiano",             "it",      "it_IT", "it", "it",      "ltr", "/rights/eu/",      "it"),
    ("nl",      "Nederlands",           "nl",      "nl_NL", "nl", "nl",      "ltr", "/rights/eu/",      "nl-NL"),
    ("da",      "Dansk",                "da",      "da_DK", "dk", "da",      "ltr", "/rights/denmark/", "da"),
    ("sv",      "Svenska",              "sv",      "sv_SE", "se", "sv",      "ltr", "/rights/eu/",      "sv"),
    ("nb",      "Norsk bokmål",         "nb",      "nb_NO", "no", "nb",      "ltr", None,               "no"),
    ("fi",      "Suomi",                "fi",      "fi_FI", "fi", "fi",      "ltr", "/rights/eu/",      "fi"),
    ("pl",      "Polski",               "pl",      "pl_PL", "pl", "pl",      "ltr", "/rights/eu/",      "pl"),
    ("cs",      "Čeština",              "cs",      "cs_CZ", "cz", "cs",      "ltr", "/rights/eu/",      "cs"),
    ("sk",      "Slovenčina",           "sk",      "sk_SK", "sk", "sk",      "ltr", "/rights/eu/",      "sk"),
    ("sl",      "Slovenščina",          "sl",      "sl_SI", "si", "sl",      "ltr", "/rights/eu/",      "sl-SI"),
    ("hr",      "Hrvatski",             "hr",      "hr_HR", "hr", None,        "ltr", "/rights/eu/",      "hr"),
    ("hu",      "Magyar",               "hu",      "hu_HU", "hu", "hu",      "ltr", "/rights/eu/",      "hu"),
    ("ro",      "Română",               "ro",      "ro_RO", "ro", "ro",      "ltr", "/rights/eu/",      "ro"),
    ("bg",      "Български",            "bg",      "bg_BG", "bg", "bg",      "ltr", "/rights/eu/",      "en-US"),
    ("lt",      "Lietuvių",             "lt",      "lt_LT", "lt", "lt",      "ltr", "/rights/eu/",      "en-US"),
    ("el",      "Ελληνικά",             "el",      "el_GR", "gr", "el",      "ltr", "/rights/eu/",      "el"),
    ("ca",      "Català",               "ca",      "ca_ES", "es", "ca",      "ltr", "/rights/eu/",      "ca"),
    ("tr",      "Türkçe",               "tr",      "tr_TR", "tr", "tr",      "ltr", None,               "tr"),
    ("uk",      "Українська",           "uk",      "uk_UA", "ua", None,        "ltr", None,               "uk"),
    ("ru",      "Русский",              "ru",      "ru_RU", "ru", "ru",      "ltr", None,               "ru"),
    ("kk",      "Қазақ тілі",           "kk",      "kk_KZ", "kz", None,      "ltr", None,               "en-US"),
    ("ar",      "العربية",              "ar",      "ar_SA", "sa", "ar",      "rtl", None,               "ar-SA"),
    ("he",      "עברית",                "he",      "he_IL", "il", "he",      "rtl", None,               "he"),
    ("ur",      "اردو",                 "ur",      "ur_PK", "pk", None,        "rtl", None,               "ur-PK"),
    ("hi",      "हिन्दी",                 "hi",      "hi_IN", "in", None,        "ltr", None,               "hi"),
    ("bn",      "বাংলা",                 "bn",      "bn_BD", "in", None,        "ltr", None,               "bn-BD"),
    ("mr",      "मराठी",                 "mr",      "mr_IN", "in", None,        "ltr", None,               "mr-IN"),
    ("gu",      "ગુજરાતી",                "gu",      "gu_IN", "in", None,        "ltr", None,               "gu-IN"),
    ("pa",      "ਪੰਜਾਬੀ",                "pa",      "pa_IN", "in", None,        "ltr", None,               "pa-IN"),
    ("or",      "ଓଡ଼ିଆ",                  "or",      "or_IN", "in", None,        "ltr", None,               "or-IN"),
    ("ta",      "தமிழ்",                 "ta",      "ta_IN", "in", None,        "ltr", None,               "ta-IN"),
    ("te",      "తెలుగు",                "te",      "te_IN", "in", None,        "ltr", None,               "te-IN"),
    ("kn",      "ಕನ್ನಡ",                 "kn",      "kn_IN", "in", None,        "ltr", None,               "kn-IN"),
    ("ml",      "മലയാളം",               "ml",      "ml_IN", "in", None,        "ltr", None,               "ml-IN"),
    ("th",      "ไทย",                  "th",      "th_TH", "th", "th",      "ltr", None,               "th"),
    ("vi",      "Tiếng Việt",           "vi",      "vi_VN", "vn", "vi",      "ltr", None,               "vi"),
    ("id",      "Bahasa Indonesia",     "id",      "id_ID", "id", "id",      "ltr", None,               "id"),
    ("ms",      "Bahasa Melayu",        "ms",      "ms_MY", "my", "ms",      "ltr", None,               "ms"),
    ("ja",      "日本語",                "ja",      "ja_JP", "jp", "ja",      "ltr", None,               "ja"),
    ("ko",      "한국어",                "ko",      "ko_KR", "kr", "ko",      "ltr", None,               "ko"),
    ("zh-hans", "简体中文",              "zh-Hans", "zh_CN", "cn", "zh-hans", "ltr", None,               "zh-Hans"),
    ("zh-hant", "繁體中文",              "zh-Hant", "zh_TW", "tw", "zh-hant", "ltr", None,               "zh-Hant"),
]


def _load(code: str) -> dict | None:
    path = CONTENT_DIR / f"{code}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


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
        "dir": "ltr",
        "rights": "/rights/",
        "screenshots": "en-US",
        "storefront": "",
    },
}
CONTENT: dict[str, dict] = {}      # code -> parsed content/landing/<code>.json

for (_code, _name, _hl, _og, _sf, _badge, _dir, _rights, _shots) in TABLE:
    _c = _load(_code)
    if _c is None:                 # a row without a content file is not live yet
        continue
    CONTENT[_code] = _c
    LANGS[_code] = {
        "name": _name,
        "html_lang": _hl,
        "og_locale": _og,
        "prefix": f"/{_code}",
        "posts_dir": f"posts/{_code}",
        "feed": f"/{_code}/feed.xml",
        "store": store_url(f"site-wrnty-{_code}", _sf),
        "badge": f"/images/app-store-badge-{_badge}.svg" if _badge else "/images/app-store-badge.svg",
        "llms_heading": (_c.get("llms") or {}).get("heading", ""),
        "dir": _dir,
        "rights": _rights,
        "screenshots": _shots,
        "storefront": _sf,
    }

DEFAULT_LANG = "en"            # x-default points at the English page

# Hand-written pages that carry the footer language switcher (BLOG:LANGS markers),
# with their language. Generated pages (landing pages, posts, other languages' blog
# indexes) get it from their templates.
HANDWRITTEN = {
    "index.html": "en",
    "about.html": "en",
    "contact.html": "en",
    "privacy-policy.html": "en",
    "404.html": "en",
    "blog/index.html": "en",
}

MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"],
}
DATE_PATTERN = {"en": "{d} {month} {y}"}
for _code, _c in CONTENT.items():
    MONTHS[_code] = (_c.get("date") or {}).get("months")
    DATE_PATTERN[_code] = (_c.get("date") or {}).get("pattern")


def date_long(lang: str, d) -> str:
    # {by}: the Buddhist-era year (Thai dates: 2026 → 2569).
    return DATE_PATTERN[lang].format(d=d.day, m=d.month, y=d.year, by=d.year + 543,
                                     month=MONTHS[lang][d.month - 1])


# UI strings. Keys are referenced from tools/templates/post.html and landing.html as
# {{S_<KEY>}} (upper-cased) and from build.py as S(lang, "key"). English is here;
# every other language's are the "strings" object of its content file.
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
}
for _code, _c in CONTENT.items():
    STRINGS[_code] = _c.get("strings") or {}


def S(lang: str, key: str) -> str:
    try:
        return STRINGS[lang][key]
    except KeyError:
        raise KeyError(f"STRINGS[{lang!r}] has no {key!r} (content/landing/{lang}.json)")


def check_tables() -> list[str]:
    """Every language defines every string, every LANGS field and its date format."""
    problems = []
    keys = set(STRINGS[DEFAULT_LANG])
    fields = set(LANGS[DEFAULT_LANG])
    codes = [row[0] for row in TABLE]
    if len(codes) != len(set(codes)):
        problems.append("tools/i18n.py: duplicate code in TABLE")
    for path in sorted(CONTENT_DIR.glob("*.json")):
        if path.stem not in codes:
            problems.append(f"{path.relative_to(ROOT)}: no row for {path.stem!r} in tools/i18n.py TABLE")
    for lang in LANGS:
        where = "tools/i18n.py" if lang == DEFAULT_LANG else f"content/landing/{lang}.json"
        missing = keys - set(STRINGS[lang])
        if missing:
            problems.append(f"{where}: strings lacks {sorted(missing)}")
        empty = [k for k, v in STRINGS[lang].items() if not str(v).strip()]
        if empty:
            problems.append(f"{where}: empty strings {empty}")
        missing = fields - set(LANGS[lang])
        if missing:
            problems.append(f"tools/i18n.py: LANGS[{lang!r}] lacks {sorted(missing)}")
        months = MONTHS.get(lang)
        if not months or len(months) != 12 or not DATE_PATTERN.get(lang):
            problems.append(f"{where}: date.months (12) and date.pattern are required")
        badge = LANGS[lang]["badge"]
        if not (ROOT / badge.lstrip("/")).exists():
            problems.append(f"{where}: badge {badge} does not exist")
        shots = ROOT / "images" / "screenshots" / LANGS[lang]["screenshots"]
        if not shots.is_dir():
            problems.append(f"{where}: screenshots folder {shots.relative_to(ROOT)} does not exist")
    return problems
