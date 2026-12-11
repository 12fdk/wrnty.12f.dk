"""landing.py — render the per-language landing pages (/<lang>/) from
content/landing/<lang>.json and tools/templates/landing.html.

English (/) stays hand-written. Every other language is one JSON file with all of
its copy (see content/landing/README.md for the schema); this module turns it into
<prefix>/index.html. Called from tools/build.py, which passes in the shared helpers.

Validation is strict on purpose — a page that renders half-English, quotes a price,
or links nowhere is worse than no page:
  * every required field is present and non-empty, lists have their fixed length;
  * HTML fields may only use a small set of inline tags; every href is an
    in-page anchor or an existing site path;
  * no bare "&" (write &amp;), no leftover English placeholders.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = Path(__file__).resolve().parent / "templates" / "landing.html"

CHECK = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
         'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
         '<polyline points="20 6 9 17 4 12"/></svg>')

FEATURE_ICONS = [
    ("feature-icon feature-icon--gold",
     '<path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/>'),
    ("feature-icon",
     '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>'
     '<line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="16" y2="17"/>'),
    ("feature-icon",
     '<line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>'),
    ("feature-icon feature-icon--teal",
     '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>'),
]
MORE_EMOJI = ["🔔", "🧾", "📄", "☁️", "📲", "🔎", "🗂️", "🌙"]
GLANCE_EMOJI = ["📲", "💚", "🗂️"]
PRIVACY_EMOJI = ["🚫", "📱", "🛡️"]
STEP_SHOTS = ["03-add", "04-reminder", "05-export"]

# Inline HTML a content field may contain.
ALLOWED_TAGS = {"br", "span", "strong", "em", "a", "bdi"}
TAG = re.compile(r"<(/?)([a-zA-Z0-9]+)([^>]*)>")
HREF = re.compile(r'href="([^"]*)"')
BARE_AMP = re.compile(r"&(?!(?:[a-zA-Z]+|#\d+|#x[0-9a-fA-F]+);)")


class ContentError(Exception):
    pass


# --- schema ------------------------------------------------------------------
# (path, kind) — kind: "text" (plain, escaped on output), "html" (inline HTML),
# ("list", n, kind) a list of exactly n, ("pairs", n) n [title, text] pairs.
SCHEMA = {
    "meta_title": "text", "description": "text", "keywords": "text",
    "og_title": "text", "og_description": "text", "og_image_alt": "text",
    "schema": {"app_name": "text", "description": "text", "feature_list": "text",
               "requirements": "text", "currency": "text", "offer_description": "text",
               "webpage_name": "text"},
    "nav_label": "text",
    "hero": {"h1": "html", "sub": "html", "secondary": {"href": "text", "text": "html"},
             "trust": ("list", 3, "html"), "shots_label": "text",
             "alt_detail": "text", "alt_list": "text", "alt_reminder": "text"},
    "strip": {"label": "text", "items": ("pairs", 4)},
    "features": {"eyebrow": "html", "h2": "html", "lede": "html",
                 "cards": ("cards", 4, ("h3", "p")), "more": ("pairs", 8)},
    "how": {"eyebrow": "html", "h2": "html", "steps": ("cards", 3, ("badge", "h3", "p", "alt"))},
    "glance": {"eyebrow": "html", "h2": "html", "lede": "html", "items": ("pairs", 3),
               "alt_widget": "text", "alt_list": "text"},
    "privacy": {"eyebrow": "html", "h2": "html", "lede": "html", "items": ("pairs", 3),
                "note": "html", "alt": "text"},
    "compare": {"eyebrow": "html", "h2": "html", "lede": "html", "caption": "text",
                "col_manual": "html", "col_us": "html", "rows": ("rows", 5)},
    "pricing": {"eyebrow": "html", "h2": "html", "lede": "html",
                "free": {"name": "html", "price": "html", "note": "html",
                         "items": ("list", 5, "html"), "cta": "html"},
                "premium": {"flag": "html", "name": "html", "price": "html", "note": "html",
                            "items": ("list", 4, "html"), "cta": "html"},
                "footnote": "html"},
    "faq": {"eyebrow": "html", "h2": "html", "items": ("faq", 5, 8)},
    "closing": {"h2": "html", "p": "html"},
}
KNOW_SCHEMA = {"id": "text", "eyebrow": "html", "h2": "html", "lede": "html",
               "cards": ("cards", 3, ("label", "h3", "p"))}
BLOG_SCHEMA = {"eyebrow": "html", "h2": "html", "lede": "html", "all": "html", "note": "html"}


def _check_html(value: str, where: str, site_paths) -> list[str]:
    problems = []
    if BARE_AMP.search(value):
        problems.append(f"{where}: bare '&' — write &amp;")
    for close, name, rest in TAG.findall(value):
        if name.lower() not in ALLOWED_TAGS:
            problems.append(f"{where}: tag <{name}> not allowed")
    for href in HREF.findall(value):
        if href.startswith("#"):
            continue
        if not site_paths(href):
            problems.append(f"{where}: link {href} is not a page on this site")
    return problems


def _validate(node, schema, where: str, site_paths) -> list[str]:
    problems = []
    if isinstance(schema, dict):
        if not isinstance(node, dict):
            return [f"{where}: expected an object"]
        for key, sub in schema.items():
            if key not in node:
                problems.append(f"{where}.{key}: missing")
                continue
            problems += _validate(node[key], sub, f"{where}.{key}", site_paths)
        return problems
    if schema in ("text", "html"):
        if not isinstance(node, str) or not node.strip():
            return [f"{where}: empty or not a string"]
        if schema == "html":
            return _check_html(node, where, site_paths)
        if "<" in node:
            return [f"{where}: plain-text field contains markup"]
        return []
    kind = schema[0]
    if not isinstance(node, list):
        return [f"{where}: expected a list"]
    if kind == "faq":
        lo, hi = schema[1], schema[2]
        if not lo <= len(node) <= hi:
            problems.append(f"{where}: {len(node)} items, expected {lo}–{hi}")
        for i, item in enumerate(node):
            problems += _validate(item, {"q": "text", "a": "html"}, f"{where}[{i}]", site_paths)
            if "schema" in item:
                problems += _validate(item["schema"], "text", f"{where}[{i}].schema", site_paths)
        return problems
    n = schema[1]
    if len(node) != n:
        problems.append(f"{where}: {len(node)} items, expected {n}")
    for i, item in enumerate(node):
        w = f"{where}[{i}]"
        if kind == "list":
            problems += _validate(item, schema[2], w, site_paths)
        elif kind in ("pairs", "rows"):
            size = 2 if kind == "pairs" else 3
            if not isinstance(item, list) or len(item) != size:
                problems.append(f"{w}: expected [{size} strings]")
            else:
                for j, v in enumerate(item):
                    problems += _validate(v, "html", f"{w}[{j}]", site_paths)
        elif kind == "cards":
            problems += _validate(item, {k: ("text" if k == "alt" else "html") for k in schema[2]},
                                  w, site_paths)
    return problems


def validate(code: str, content: dict, has_posts: bool, site_paths) -> list[str]:
    where = f"content/landing/{code}.json"
    land = content.get("landing")
    if not isinstance(land, dict):
        return [f"{where}: no 'landing' object"]
    problems = _validate(land, SCHEMA, f"{where}:landing", site_paths)
    if "know" in land:
        problems += _validate(land["know"], KNOW_SCHEMA, f"{where}:landing.know", site_paths)
        if "nudge" in land["know"]:
            problems += _validate(land["know"]["nudge"], "html", f"{where}:landing.know.nudge",
                                  site_paths)
    if has_posts:
        if "blog" not in land:
            problems.append(f"{where}: the language has posts, so landing.blog is required")
        else:
            problems += _validate(land["blog"], BLOG_SCHEMA, f"{where}:landing.blog", site_paths)
    if len(land.get("meta_title", "")) > 62:
        problems.append(f"{where}: meta_title is {len(land['meta_title'])} chars (max 62)")
    if not 50 <= len(land.get("description", "")) <= 170:
        problems.append(f"{where}: description is {len(land.get('description', ''))} chars "
                        f"(50–170)")
    # App facts (#40): never a price, a rating or a user count on a landing page.
    blob = json.dumps(land, ensure_ascii=False)
    if re.search(r"[$£¥₹€]\s?\d*[1-9]|\d*[1-9][.,]?\d*\s?(?:€|\$|kr|zł|Kč|Ft|lei|₺|₽|₴|₹|¥|₩|฿|₫|RM|Rp)\b",
                 blob):
        problems.append(f"{where}: looks like it quotes a price — say 'one-time purchase', "
                        f"never an amount")
    if re.search(r"iPad", blob) and not re.search(r"iPad\b[^\"]{0,80}(?:iPhone|not|kein|non|no )", blob):
        problems.append(f"{where}: mentions iPad — the app is iPhone-only (#40)")
    return problems


# --- rendering ---------------------------------------------------------------

def _esc(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;").replace('"', "&quot;"))


def _plain(html_text: str) -> str:
    """Inline HTML -> plain text for JSON-LD."""
    return html.unescape(re.sub(r"<[^>]+>", "", html_text))


def badge_width(badge: str) -> int:
    """Rendered width at height 54 from the SVG's viewBox (localized badges differ)."""
    svg = (ROOT / badge.lstrip("/")).read_text(encoding="utf-8")[:2000]
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    if not m:
        raise ContentError(f"{badge}: no viewBox")
    return round(54 * float(m.group(1)) / float(m.group(2)))


def _jsonld(code: str, L: dict, land: dict, url: str, site: str) -> str:
    s = land["schema"]
    j = lambda v: json.dumps(v, ensure_ascii=False)
    lang = L["html_lang"]
    shots = L["screenshots"]
    faq = ",\n".join(f"""      {{
        "@type": "Question",
        "name": {j(_plain(it['q']))},
        "acceptedAnswer": {{
          "@type": "Answer",
          "text": {j(it.get('schema') or _plain(it['a']))}
        }}
      }}""" for it in land["faq"]["items"])
    return f"""  <!-- Structured Data: SoftwareApplication -->
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    "name": {j(s['app_name'])},
    "operatingSystem": "iOS 17",
    "applicationCategory": "ProductivityApplication",
    "inLanguage": "{lang}",
    "description": {j(s['description'])},
    "url": "{url}",
    "image": "{site}/images/og-image.png",
    "screenshot": "{site}/images/screenshots/{shots}/01-list.webp",
    "featureList": {j(s['feature_list'])},
    "softwareRequirements": {j(s['requirements'])},
    "offers": {{
      "@type": "Offer",
      "price": "0",
      "priceCurrency": {j(s['currency'])},
      "description": {j(s['offer_description'])}
    }},
    "author": {{
      "@type": "Organization",
      "name": "12F ApS",
      "url": "https://12f.dk/"
    }}
  }}
  </script>

  <!-- Structured Data: WebPage -->
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "WebPage",
    "name": {j(s['webpage_name'])},
    "url": "{url}",
    "inLanguage": "{lang}",
    "isPartOf": {{
      "@type": "WebSite",
      "name": "wrnty",
      "url": "{site}/"
    }},
    "publisher": {{
      "@type": "Organization",
      "name": "12F ApS",
      "url": "https://12f.dk/"
    }}
  }}
  </script>

  <!-- Structured Data: FAQPage -->
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
{faq}
    ]
  }}
  </script>"""


def _pairs_li(pairs, emojis, sep=" – ") -> str:
    return "\n".join(f'          <li><span class="emoji" aria-hidden="true">{e}</span><span><strong>{t}</strong>{sep}{d}</span></li>'
                     for e, (t, d) in zip(emojis, pairs))


def _split_li(pairs, emojis) -> str:
    out = []
    for e, (t, d) in zip(emojis, pairs):
        out.append(f"""              <li>
                <span class="bullet" aria-hidden="true">{e}</span>
                <span><strong>{t}</strong><span class="txt">{d}</span></span>
              </li>""")
    return "\n".join(out)


def render(code: str, L: dict, content: dict, strings: dict, *, site: str, store: str,
           hreflang: str, lang_switch: str, has_posts: bool, teaser: str) -> str:
    land = content["landing"]
    prefix = L["prefix"]
    url = f"{site}{prefix}/"
    shots = f"/images/screenshots/{L['screenshots']}"
    rtl = L.get("dir") == "rtl"
    st = _esc(store)
    v: dict[str, str] = {
        "CODE": code, "SITE": site, "URL": url, "HOME": f"{prefix}/", "STORE": st,
        "LANG": L["html_lang"], "DIR_ATTR": ' dir="rtl"' if rtl else "",
        "OG_LOCALE": L["og_locale"],
        "META_TITLE": _esc(land["meta_title"]), "DESCRIPTION": _esc(land["description"]),
        "KEYWORDS": _esc(land["keywords"]), "OG_TITLE": _esc(land["og_title"]),
        "OG_DESCRIPTION": _esc(land["og_description"]), "OG_IMAGE_ALT": _esc(land["og_image_alt"]),
        "HREFLANG": hreflang,
        "FEED_LINK": (f'\n  <link rel="alternate" type="application/rss+xml" '
                      f'title="{_esc(strings["blog_name"])}" href="{L["feed"]}">\n'
                      if has_posts else ""),
        "RTL_CSS": '  <link rel="stylesheet" href="/css/rtl.css">\n' if rtl else "",
        "JSONLD": _jsonld(code, L, land, url, site),
        "NAV_LABEL": _esc(land["nav_label"]),
        "NAV_BLOG": (f'          <li><a href="{prefix}/blog/">{strings["nav_blog"]}</a></li>\n'
                     if has_posts else ""),
        "BADGE": L["badge"], "BADGE_W": str(badge_width(L["badge"])),
        "SHOTS": shots,
        "LANG_SWITCH": lang_switch,
    }
    h = land["hero"]
    v.update(HERO_H1=h["h1"], HERO_SUB=h["sub"], HERO_SECONDARY_HREF=_esc(h["secondary"]["href"]),
             HERO_SECONDARY=h["secondary"]["text"], SHOTS_LABEL=_esc(h["shots_label"]),
             ALT_DETAIL=_esc(h["alt_detail"]), ALT_LIST=_esc(h["alt_list"]),
             ALT_REMINDER=_esc(h["alt_reminder"]))
    v["HERO_TRUST"] = "\n".join(f"""            <li>
              {CHECK}
              {t}
            </li>""" for t in h["trust"])
    v["STRIP_LABEL"] = _esc(land["strip"]["label"])
    v["STRIP"] = "\n".join(f'          <li><span class="strip-num">{n}</span><span class="strip-label">{t}</span></li>'
                           for n, t in land["strip"]["items"])

    know = land.get("know")
    if know:
        cards = "\n\n".join(f"""          <article class="win fade-in">
            <span class="win-label">{c['label']}</span>
            <h3>{c['h3']}</h3>
            <p>{c['p']}</p>
          </article>""" for c in know["cards"])
        comment = f"\n    <!-- {know['comment']} -->" if know.get("comment") else ""
        nudge = (f'\n        <p class="stakes-nudge fade-in" style="text-align:center">{know["nudge"]}</p>'
                 if know.get("nudge") else "")
        v["KNOW"] = f"""{comment}
    <section class="section section--soft" id="{_esc(know['id'])}">
      <div class="wrap">
        <div class="section-head fade-in">
          <span class="eyebrow">{know['eyebrow']}</span>
          <h2>{know['h2']}</h2>
          <p class="lede">{know['lede']}</p>
        </div>

        <div class="wins">
{cards}
        </div>
{nudge}
      </div>
    </section>
"""
    else:
        v["KNOW"] = ""

    f = land["features"]
    v.update(FEATURES_EYEBROW=f["eyebrow"], FEATURES_H2=f["h2"], FEATURES_LEDE=f["lede"])
    v["FEATURE_CARDS"] = "\n\n".join(f"""          <article class="feature fade-in">
            <div class="{cls}">
              <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{svg}</svg>
            </div>
            <h3>{c['h3']}</h3>
            <p>{c['p']}</p>
          </article>""" for (cls, svg), c in zip(FEATURE_ICONS, f["cards"]))
    v["MORE_FEATURES"] = _pairs_li(f["more"], MORE_EMOJI, f.get("more_sep", " – "))

    hw = land["how"]
    v.update(HOW_EYEBROW=hw["eyebrow"], HOW_H2=hw["h2"])
    v["STEPS"] = "\n\n".join(f"""          <article class="step fade-in">
            <div class="phone">
              <img src="{shots}/{shot}.webp" alt="{_esc(s['alt'])}" width="640" height="1391" loading="lazy">
            </div>
            <p class="step-badge"><span>{i}</span> {s['badge']}</p>
            <h3>{s['h3']}</h3>
            <p>{s['p']}</p>
          </article>""" for i, (shot, s) in enumerate(zip(STEP_SHOTS, hw["steps"]), 1))

    g = land["glance"]
    v.update(GLANCE_EYEBROW=g["eyebrow"], GLANCE_H2=g["h2"], GLANCE_LEDE=g["lede"],
             GLANCE_ITEMS=_split_li(g["items"], GLANCE_EMOJI),
             ALT_WIDGET=_esc(g["alt_widget"]), ALT_LIST2=_esc(g["alt_list"]))
    p = land["privacy"]
    v.update(PRIVACY_EYEBROW=p["eyebrow"], PRIVACY_H2=p["h2"], PRIVACY_LEDE=p["lede"],
             PRIVACY_ITEMS=_split_li(p["items"], PRIVACY_EMOJI), PRIVACY_NOTE=p["note"],
             ALT_PRIVACY=_esc(p["alt"]))
    c = land["compare"]
    v.update(COMPARE_EYEBROW=c["eyebrow"], COMPARE_H2=c["h2"], COMPARE_LEDE=c["lede"],
             COMPARE_CAPTION=_esc(c["caption"]), COL_MANUAL=c["col_manual"], COL_US=c["col_us"])
    dm, du = _esc(_plain(c["col_manual"])), _esc(_plain(c["col_us"]))
    v["COMPARE_ROWS"] = "\n".join(f"""              <tr>
                <th scope="row">{r[0]}</th>
                <td data-col="{dm}">{r[1]}</td>
                <td data-col="{du}" class="col-us">{r[2]}</td>
              </tr>""" for r in c["rows"])
    pr = land["pricing"]
    tick = '<span class="tick" aria-hidden="true">✓</span>'
    v.update(PRICING_EYEBROW=pr["eyebrow"], PRICING_H2=pr["h2"], PRICING_LEDE=pr["lede"],
             FREE_NAME=pr["free"]["name"], FREE_PRICE=pr["free"]["price"],
             FREE_NOTE=pr["free"]["note"], FREE_CTA=pr["free"]["cta"],
             PREMIUM_FLAG=pr["premium"]["flag"], PREMIUM_NAME=pr["premium"]["name"],
             PREMIUM_PRICE=pr["premium"]["price"], PREMIUM_NOTE=pr["premium"]["note"],
             PREMIUM_CTA=pr["premium"]["cta"], PRICING_FOOTNOTE=pr["footnote"])
    v["FREE_ITEMS"] = "\n".join(f"              <li>{tick} {t}</li>" for t in pr["free"]["items"])
    v["PREMIUM_ITEMS"] = "\n".join(f"              <li>{tick} {t}</li>" for t in pr["premium"]["items"])
    fq = land["faq"]
    v.update(FAQ_EYEBROW=fq["eyebrow"], FAQ_H2=fq["h2"])
    v["FAQ_ITEMS"] = "\n\n".join(f"""          <details class="faq-item">
            <summary>{it['q']}</summary>
            <div class="faq-answer">{it['a']}</div>
          </details>""" for it in fq["items"])

    if has_posts:
        b = land["blog"]
        v["BLOG_TEASER"] = f"""
    <!-- Blog teaser -->
    <section class="section section--soft" id="blog">
      <div class="wrap">
        <div class="section-head fade-in">
          <span class="eyebrow">{b['eyebrow']}</span>
          <h2>{b['h2']}</h2>
          <p class="lede">{b['lede']}</p>
        </div>

        <div class="post-grid">
          <!-- BLOG:TEASER:START — generated by tools/build.py, do not hand-edit -->
{teaser}          <!-- BLOG:TEASER:END -->
        </div>

        <p class="blog-teaser-foot fade-in"><a class="btn btn--ghost" href="{prefix}/blog/">{b['all']}</a><span class="blog-teaser-note">{b['note']}</span></p>
      </div>
    </section>
"""
        v["FOOTER_BLOG"] = (f'            <li><a href="{prefix}/blog/">{strings["footer_blog"]}</a></li>\n'
                            f'            <li><a href="{L["feed"]}">{strings["footer_rss"]}</a></li>\n')
    else:
        v["BLOG_TEASER"] = ""
        v["FOOTER_BLOG"] = ""
    v.update(CLOSING_H2=land["closing"]["h2"], CLOSING_P=land["closing"]["p"])

    for key, value in strings.items():
        v["S_" + key.upper().replace("-", "_")] = value

    out = TEMPLATE.read_text(encoding="utf-8")
    for key, value in v.items():
        out = out.replace("{{" + key + "}}", value)
    leftover = re.findall(r"\{\{[A-Z_0-9]+\}\}", out)
    if leftover:
        raise ContentError(f"landing.html: placeholder(s) never filled: {sorted(set(leftover))}")
    return out
