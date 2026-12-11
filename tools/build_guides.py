#!/usr/bin/env python3
"""build_guides.py — the data-driven reference pages: brand warranties and country rights.

    data/brands/<slug>.json   →  warranty/<slug>/index.html   (+ warranty/index.html hub)
    data/rights/<slug>.json   →  rights/<slug>/index.html     (+ rights/index.html hub)

plus the GUIDES:URLS region of sitemap.xml and the `## Guides` sections of llms.txt
and llms-full.txt.

tools/build.py imports this module and calls build(), so `python3 tools/build.py`
(and `--check`) still regenerates and validates everything. It can also run alone:

    python3 tools/build_guides.py --check

Why data files and not markdown: every statement on these pages is a fact about a
third party's terms or a statute, and Google has already judged this site thin. So
each fact carries the id of the source it comes from and a short verbatim
`evidence` excerpt that a reviewer can find on that page, and the build refuses a
fact without one. The pages show a numbered citation beside every fact. Re-check a
file by opening each source, confirming the excerpts, and bumping `checked:`.

Brand files describe only what the maker's own pages say, per region; if a brand's
terms cannot be read on its own site, it is left out rather than guessed. Country
files cite statutes and regulators only.

Header, footer and analytics snippet are lifted from tools/templates/post.html at
build time, so a change there (navigation, App Store link tags, i18n) reaches these
pages too without editing this file.

All user-facing English lives in STRINGS below, so it can be localised later.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
POST_TEMPLATE = Path(__file__).resolve().parent / "templates" / "post.html"
SITE = "https://wrnty.12f.dk"
APP_STORE = "https://apps.apple.com/us/app/wrnty-warranty-receipts/id6747742961"

MAX_META_TITLE = 62
MAX_DESCRIPTION = 160
MAX_TITLE = 70
ANSWER_MIN_WORDS, ANSWER_MAX_WORDS = 40, 80
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]

ORG = {"name": "12F ApS", "url": "https://12f.dk/"}
EDITOR = {"name": "Robert Jensen", "url": f"{SITE}/about.html"}
CONTACT_EMAIL = "wrnty@12f.dk"

# --- UI strings ---------------------------------------------------------------
# Every piece of English the templates add around the data. Keep it here so the
# i18n work can swap in a translated dict without touching the renderers.

STRINGS = {
    "lang": "en",
    "home": "Home",
    "warranty_hub": "Brand warranties",
    "rights_hub": "Your rights",
    # brand pages
    "brand_h1": "{name} warranty: how long it lasts and how to claim",
    "brand_meta_title": "{name} warranty: length, cover and claims | wrnty",
    "brand_description": "What {name}'s own warranty terms say, checked {date}: how long it lasts "
                         "by product and region, what is excluded and how to claim.",
    "brand_lede": "What {name}'s own published terms say about {products}.",
    "brand_checked": "Checked against {name}'s own terms on {date}",
    "regions_label": "Regions covered: {regions}",
    "h_lengths": "How long is the {name} warranty?",
    "th_product": "Product",
    "th_region": "Region",
    "th_length": "Length",
    "th_note": "Worth knowing",
    "h_covered": "What does the {name} warranty cover?",
    "h_not_covered": "What isn't covered?",
    "h_registration": "Do you need to register?",
    "h_proof": "What proof of purchase do you need?",
    "h_claim": "How do you claim under the {name} warranty?",
    "h_contact": "Where to start a claim",
    "h_regional": "How do the terms differ by region?",
    "h_extras": "Also worth knowing",
    "h_rights": "Your legal rights come on top",
    "rights_intro": "A maker's warranty is a voluntary promise. Depending on where you bought "
                    "it, the law may also give you separate rights against the shop, whatever "
                    "the maker's terms say. The short version for each region this page covers:",
    "rights_more": "Your rights in {name} →",
    "h_records": "Keep the two things every claim needs",
    "records_body": "Each claim route above starts with the purchase date and proof of purchase, "
                    "and often a serial number. A photo of the receipt in a dated folder, or a "
                    "line in a spreadsheet, does the job. If you would rather have it on your "
                    "phone, <a href=\"{app}\">wrnty</a> is an iPhone app for exactly this: it "
                    "keeps the receipt, the serial number and the expiry date together.",
    "brand_disclaimer": "This page summarises {name}'s published terms as they read on the date "
                        "above, for the regions named. Terms change and differ by country and "
                        "product, and the document that came with your product is what counts. "
                        "We are not affiliated with {name}.",
    "faq_length_q": "How long is the {name} warranty?",
    "faq_length_a": "According to {name}'s own terms: {summary}.",
    "faq_register_q": "Do you need to register a {name} product for the warranty?",
    "faq_claim_q": "How do you claim under the {name} warranty?",
    "faq_exclusions_q": "What does the {name} warranty not cover?",
    # rights pages
    "rights_checked": "Checked against the law and official guidance on {date}",
    "h_glance": "At a glance",
    "h_complain": "Where to complain",
    "rights_disclaimer": "This is a plain-English summary of the law as it stood on the date "
                         "above, not legal advice. For a specific dispute, check the source "
                         "documents or ask the consumer body listed here.",
    "h_other_rights": "Other countries",
    "h_brands_cta": "Look up a maker's own terms",
    "brands_cta_body": "The legal guarantee is only half the picture. The other half is the "
                       "manufacturer's warranty, which differs by brand:",
    # shared
    "h_faq": "Common questions",
    "h_sources": "Where this comes from",
    "h_related": "Keep reading",
    "source_checked": "checked {date}",
    "cite_label": "Source {n}",
    "byline_by": "By",
    "byline_edited": "Edited by",
    # hubs
    "warranty_hub_title": "Brand warranties: what the makers' own terms say",
    "warranty_hub_meta": "Brand warranty guides: length, cover, claims | wrnty",
    "warranty_hub_description": "How long the warranty lasts and how to claim for {count} brands, "
                                "taken from each maker's own terms, region by region, with sources.",
    "warranty_hub_lede": "Each page is built from the maker's own warranty documents, with the "
                         "region it applies to and a link to the source beside every fact.",
    "warranty_hub_note": "Only brands whose terms we could read on their own website are listed. "
                         "A brand is added when every fact on its page has a source.",
    "rights_hub_title": "Your warranty rights, country by country",
    "rights_hub_meta": "Consumer warranty rights by country | wrnty",
    "rights_hub_description": "Legal guarantee length, who you claim from and the burden of proof "
                              "in the EU, UK, Germany, Denmark and the US, from statutes and regulators.",
    "rights_hub_lede": "Your rights when something breaks depend on where you bought it. These "
                       "pages are built from statutes and official guidance only.",
    "rights_hub_note": "Not legal advice. Each page names its sources and the date it was checked.",
    "hub_view": "Read the guide →",
    "hub_checked": "Checked {date}",
    "hub_regions": "Regions: {regions}",
    "llms_intro": "Reference pages built from primary sources: each brand page summarises the "
                  "maker's own warranty terms by region, and each country page summarises the "
                  "statutory rights, with the source and check date beside every fact.",
}

RIGHTS_ORDER = ["eu", "uk", "germany", "denmark", "us"]


class GuideError(Exception):
    pass


# --- helpers ------------------------------------------------------------------

def esc(text: str) -> str:
    return (str(text).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def long_date(d: date) -> str:
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def parse_date(value, where: str) -> date:
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except ValueError:
        raise GuideError(f"{where}: date must be YYYY-MM-DD, got {value!r}")


def jsonld(data) -> str:
    body = json.dumps(data, indent=2, ensure_ascii=False)
    body = "\n".join("  " + ln for ln in body.split("\n"))
    return f'  <script type="application/ld+json">\n{body}\n  </script>\n'


def human_join(items: list[str]) -> str:
    items = [i for i in items if i]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


# --- shared chrome, lifted from the post template ----------------------------

def chrome() -> dict:
    tpl = POST_TEMPLATE.read_text(encoding="utf-8")
    # The template's chrome is localised through {{...}} placeholders (tools/i18n.py);
    # the guide pages are English-only, so fill them with the English values.
    from i18n import LANGS as I18N_LANGS, STRINGS as I18N_STRINGS
    values = {"S_" + k.upper().replace("-", "_"): v for k, v in I18N_STRINGS["en"].items()}
    values.update(HOME="/", BLOG_URL="/blog/", FEED=I18N_LANGS["en"]["feed"],
                  BADGE=I18N_LANGS["en"]["badge"], LANG_SWITCH="",
                  STORE_URL="https://apps.apple.com/app/id6747742961?ct=guides-wrnty&amp;mt=8")
    for key, value in values.items():
        tpl = tpl.replace("{{" + key + "}}", value)
    m_an = re.search(r"\n(  <!-- Umami.*?</script>\n)", tpl, re.S)
    m_head = re.search(r"(<body>.*?)\n  <main id=\"main\">", tpl, re.S)
    m_foot = re.search(r"  </main>\n(.*)$", tpl, re.S)
    m_cta = re.search(r"(        <div class=\"article-cta\">.*?        </div>\n)", tpl, re.S)
    if not (m_an and m_head and m_foot and m_cta):
        raise GuideError("tools/templates/post.html changed shape: cannot find the analytics "
                         "snippet, header, footer or article-cta to reuse")
    footer = m_foot.group(1)
    return {"analytics": m_an.group(1), "header": m_head.group(1),
            "footer": footer, "cta": m_cta.group(1)}


def head(title: str, description: str, url: str, og_type: str, schema: str, chrome_: dict,
         modified: date | None = None) -> str:
    extra = ""
    if modified:
        extra = f'  <meta property="article:modified_time" content="{modified.isoformat()}">\n'
    return f"""<!DOCTYPE html>
<html lang="{STRINGS['lang']}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="author" content="{esc(ORG['name'])}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <meta name="theme-color" content="#12934F" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#0A100D" media="(prefers-color-scheme: dark)">
  <meta name="apple-itunes-app" content="app-id=6747742961">

  <link rel="canonical" href="{url}">

  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="{SITE}/images/og-image.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="wrnty — warranty and receipt tracker for iPhone">
  <meta property="og:type" content="{og_type}">
  <meta property="og:url" content="{url}">
  <meta property="og:site_name" content="wrnty">
  <meta property="og:locale" content="en_US">
{extra}
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{SITE}/images/og-image.png">

  <link rel="icon" type="image/x-icon" href="/images/favicon.ico">
  <link rel="icon" type="image/png" sizes="32x32" href="/images/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="16x16" href="/images/favicon-16x16.png">
  <link rel="apple-touch-icon" href="/images/apple-touch-icon.png">

  <link rel="alternate" type="application/rss+xml" title="wrnty Blog" href="/feed.xml">
  <link rel="preconnect" href="https://umami.robert-jensen.dk" crossorigin>
  <link rel="stylesheet" href="/css/style.css">

{chrome_['analytics']}
{schema}</head>
"""


def page(head_html: str, body: str, chrome_: dict) -> str:
    return (head_html + chrome_["header"] + "\n  <main id=\"main\">\n" + body
            + "  </main>\n" + chrome_["footer"])


def crumbs(items: list[tuple[str, str | None]]) -> str:
    parts = []
    for name, href in items:
        parts.append(f'<a href="{href}">{esc(name)}</a>' if href else
                     f'<span aria-current="page" class="crumb-here">{esc(name)}</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + "<span>/</span>".join(parts) + "</nav>"


def breadcrumb_ld(items: list[tuple[str, str]]) -> dict:
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u}
                                for i, (n, u) in enumerate(items, start=1)]}


def org_ld() -> dict:
    return {"@type": "Organization", "name": ORG["name"], "url": ORG["url"],
            "email": CONTACT_EMAIL,
            "logo": {"@type": "ImageObject", "url": f"{SITE}/images/app-icon.png"}}


def faq_block(faq: list[tuple[str, str]]) -> tuple[str, str]:
    if not faq:
        return "", ""
    rows = ['        <section class="post-faq">', f'          <h2>{esc(STRINGS["h_faq"])}</h2>']
    for q, a in faq:
        rows += ['          <details class="post-faq-item">',
                 f'            <summary>{esc(q)}</summary>',
                 f'            <p>{esc(a)}</p>',
                 '          </details>']
    rows.append('        </section>\n')
    ld = jsonld({"@context": "https://schema.org", "@type": "FAQPage",
                 "mainEntity": [{"@type": "Question", "name": q,
                                 "acceptedAnswer": {"@type": "Answer", "text": a}}
                                for q, a in faq]})
    return "\n".join(rows), ld


class Cite:
    """Numbers the sources of one page in the order the data file lists them."""

    def __init__(self, sources: dict):
        self.sources = sources
        self.num = {k: i for i, k in enumerate(sources, start=1)}

    def __call__(self, key: str) -> str:
        n = self.num[key]
        label = STRINGS["cite_label"].format(n=n)
        return (f'<sup class="cite"><a href="#src-{n}" aria-label="{esc(label)}">'
                f'{n}</a></sup>')

    def html(self) -> str:
        rows = ['        <section class="post-sources guide-sources" id="sources">',
                f'          <h2>{esc(STRINGS["h_sources"])}</h2>', '          <ol>']
        for k, s in self.sources.items():
            checked = STRINGS["source_checked"].format(
                date=long_date(parse_date(s["checked"], k)))
            rows.append(f'            <li id="src-{self.num[k]}"><a href="{esc(s["url"])}" '
                        f'rel="noopener nofollow" target="_blank">{esc(s["title"])}</a>'
                        f' <span class="src-meta">{esc(s["publisher"])}, {esc(checked)}</span></li>')
        rows += ['          </ol>', '        </section>\n']
        return "\n".join(rows)

    def ld(self) -> list[dict]:
        return [{"@type": "CreativeWork", "name": s["title"], "url": s["url"],
                 "publisher": {"@type": "Organization", "name": s["publisher"]}}
                for s in self.sources.values()]


def related_cards(slugs: list[str], posts: list, card) -> str:
    by_slug = {p.slug: p for p in posts}
    chosen = [by_slug[s] for s in slugs if s in by_slug][:3]
    if not chosen:
        return ""
    cards = "\n\n".join("\n".join("            " + ln if ln.strip() else ln
                                  for ln in card(p, "h3", excerpt=p.teaser_excerpt).split("\n"))
                        for p in chosen)
    return f"""
        <section class="more-posts">
          <div class="section-head">
            <h2>{esc(STRINGS['h_related'])}</h2>
          </div>
          <div class="post-grid">
{cards}
          </div>
        </section>
"""


# --- loading + validation -----------------------------------------------------

FACT_LISTS_BRAND = ["lengths", "covered", "not_covered", "registration", "proof_of_purchase",
                    "how_to_claim", "contact", "regional", "extras"]


def _check_sources(d: dict, where: str, errors: list[str]) -> None:
    srcs = d.get("sources")
    if not isinstance(srcs, dict) or not srcs:
        errors.append(f"{where}: `sources` must be a non-empty object")
        return
    for k, s in srcs.items():
        for f in ("title", "publisher", "url", "checked"):
            if not str(s.get(f, "")).strip():
                errors.append(f"{where}: source {k!r} is missing `{f}`")
        url = str(s.get("url", ""))
        if not url.startswith("https://"):
            errors.append(f"{where}: source {k!r} url must be https://")
        if "wrnty.12f.dk" in url:
            errors.append(f"{where}: source {k!r} points at our own site — cite the primary source")
        try:
            parse_date(s.get("checked", ""), f"{where}: source {k!r}")
        except GuideError as e:
            errors.append(str(e))


def _check_fact(x, where: str, srcs: dict, errors: list[str], text_keys=("text",),
                need_evidence=True) -> None:
    if not isinstance(x, dict):
        errors.append(f"{where}: entry is not an object")
        return
    for k in text_keys:
        if not str(x.get(k, "")).strip():
            errors.append(f"{where}: missing `{k}`")
    if x.get("source") not in srcs:
        errors.append(f"{where}: `source` {x.get('source')!r} is not one of the file's sources")
    if need_evidence and len(str(x.get("evidence", "")).strip()) < 8:
        errors.append(f"{where}: missing `evidence` — a short verbatim excerpt from the source "
                      f"that proves this fact")
    for k in text_keys:
        if '"' in str(x.get(k, "")):
            errors.append(f"{where}: `{k}` contains a straight double quote — use single quotes")


def _used_sources(d: dict) -> set[str]:
    used = set()

    def walk(v):
        if isinstance(v, dict):
            if "source" in v:
                used.add(v["source"])
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
    for k, v in d.items():
        if k != "sources":
            walk(v)
    return used


def _common(d: dict, path: Path, where: str, errors: list[str], post_slugs: set[str]) -> None:
    if d.get("slug") != path.stem:
        errors.append(f"{where}: `slug` must match the filename ({path.stem!r})")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", path.stem):
        errors.append(f"{where}: filename must be a lowercase-kebab slug")
    for f in ("name", "checked"):
        if not str(d.get(f, "")).strip():
            errors.append(f"{where}: missing `{f}`")
    try:
        parse_date(d.get("checked", ""), where)
    except GuideError as e:
        errors.append(str(e))
    _check_sources(d, where, errors)
    unused = set(d.get("sources") or {}) - _used_sources(d)
    if unused:
        errors.append(f"{where}: source(s) listed but never cited: {sorted(unused)}")
    for s in d.get("related") or []:
        if s not in post_slugs:
            errors.append(f"{where}: related post {s!r} does not exist in posts/")


def load(kind: str, post_slugs: set[str], errors: list[str]) -> list[dict]:
    out = []
    folder = DATA / kind
    if not folder.is_dir():
        return out
    for path in sorted(folder.glob("*.json")):
        where = f"data/{kind}/{path.name}"
        try:
            d = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"{where}: invalid JSON: {e}")
            continue
        n_before = len(errors)
        _common(d, path, where, errors, post_slugs)
        srcs = d.get("sources") or {}
        if kind == "brands":
            for f in ("intro", "products"):
                if not str(d.get(f, "")).strip():
                    errors.append(f"{where}: missing `{f}`")
            for f in ("lengths", "how_to_claim"):
                if not d.get(f):
                    errors.append(f"{where}: `{f}` must not be empty")
            if not (d.get("covered") or d.get("not_covered")):
                errors.append(f"{where}: needs `covered` or `not_covered` facts")
            for f in FACT_LISTS_BRAND:
                for i, x in enumerate(d.get(f) or []):
                    keys = {"lengths": ("product", "length", "region"),
                            "contact": ("label",)}.get(f, ("text",))
                    if f == "regional":
                        keys = ("region", "text")
                    _check_fact(x, f"{where}: {f}[{i}]", srcs, errors, keys)
            for r in d.get("rights") or []:
                if not (DATA / "rights" / f"{r}.json").exists():
                    errors.append(f"{where}: rights page {r!r} does not exist in data/rights/")
            title = STRINGS["brand_meta_title"].format(name=d.get("name", ""))
            if len(title) > MAX_META_TITLE:
                errors.append(f"{where}: generated <title> is {len(title)} chars, max {MAX_META_TITLE}")
            desc = brand_description(d) if not errors[n_before:] else ""
            if len(desc) > MAX_DESCRIPTION:
                errors.append(f"{where}: generated description is {len(desc)} chars")
        else:
            for f in ("title", "metaTitle", "description", "answer", "label", "scope"):
                if not str(d.get(f, "")).strip():
                    errors.append(f"{where}: missing `{f}`")
            if len(str(d.get("title", ""))) > MAX_TITLE:
                errors.append(f"{where}: title over {MAX_TITLE} chars")
            if len(str(d.get("metaTitle", ""))) > MAX_META_TITLE:
                errors.append(f"{where}: metaTitle over {MAX_META_TITLE} chars")
            if len(str(d.get("description", ""))) > MAX_DESCRIPTION:
                errors.append(f"{where}: description over {MAX_DESCRIPTION} chars")
            words = len(str(d.get("answer", "")).split())
            if not ANSWER_MIN_WORDS <= words <= ANSWER_MAX_WORDS:
                errors.append(f"{where}: answer is {words} words, needs "
                              f"{ANSWER_MIN_WORDS}–{ANSWER_MAX_WORDS}")
            for f in ("glance", "sections", "complain", "faq"):
                if not d.get(f):
                    errors.append(f"{where}: `{f}` must not be empty")
            for i, x in enumerate(d.get("glance") or []):
                _check_fact(x, f"{where}: glance[{i}]", srcs, errors, ("label", "value"))
            for i, sec in enumerate(d.get("sections") or []):
                if not str(sec.get("heading", "")).strip() or not sec.get("points"):
                    errors.append(f"{where}: sections[{i}] needs `heading` and `points`")
                for j, x in enumerate(sec.get("points") or []):
                    _check_fact(x, f"{where}: sections[{i}].points[{j}]", srcs, errors)
            for i, x in enumerate(d.get("complain") or []):
                _check_fact(x, f"{where}: complain[{i}]", srcs, errors, ("name", "text"))
            for i, x in enumerate(d.get("faq") or []):
                _check_fact(x, f"{where}: faq[{i}]", srcs, errors, ("question", "answer"),
                            need_evidence=False)
        d["_checked"] = parse_date(d["checked"], where) if not errors[n_before:] else None
        out.append(d)
    return out


# --- brand pages --------------------------------------------------------------

def brand_regions(d: dict) -> list[str]:
    return list(dict.fromkeys(x["region"] for x in d["lengths"]))


def brand_description(d: dict) -> str:
    return STRINGS["brand_description"].format(
        name=d["name"], date=long_date(parse_date(d["checked"], d["slug"])))


def length_summary(d: dict) -> str:
    by_region: dict[str, list[str]] = {}
    for x in d["lengths"]:
        by_region.setdefault(x["region"], []).append(f"{x['product']} {x['length']}")
    parts = []
    for region, rows in by_region.items():
        shown = rows[:10] + ([f"plus {len(rows) - 10} more"] if len(rows) > 10 else [])
        parts.append(f"{region}: " + "; ".join(shown))
    return ". ".join(parts)


def fact_list(items: list[dict], cite: Cite, ordered: bool = False, key: str = "text",
              prefix_key: str | None = None) -> str:
    tag = "ol" if ordered else "ul"
    rows = [f"<{tag}>"]
    for x in items:
        prefix = f"<strong>{esc(x[prefix_key])}:</strong> " if prefix_key else ""
        rows.append(f"  <li>{prefix}{esc(x[key])}{cite(x['source'])}</li>")
    rows.append(f"</{tag}>")
    return "\n".join(rows)


def indent(block: str, n: int) -> str:
    pad = " " * n
    return "\n".join(pad + ln if ln.strip() else "" for ln in block.split("\n"))


def render_brand(d: dict, rights: dict, posts: list, card, chrome_: dict) -> str:
    name = d["name"]
    cite = Cite(d["sources"])
    url = f"{SITE}/warranty/{d['slug']}/"
    checked = d["_checked"]
    published = parse_date(d.get("published", d["checked"]), d["slug"])
    s = STRINGS
    h1 = s["brand_h1"].format(name=name)
    title = s["brand_meta_title"].format(name=name)
    description = brand_description(d)
    regions = brand_regions(d)

    body: list[str] = []

    notes = [x.get("note", "") for x in d["lengths"]]
    shared_note = notes[0] if len(notes) > 1 and len(set(notes)) == 1 and notes[0] else ""
    cols = ["th_product", "th_region", "th_length"] + ([] if shared_note else ["th_note"])
    lab = {k: esc(s[k]) for k in cols}
    rows = ['<div class="table-wrap guide-table">', "<table>", "  <thead>", "    <tr>"]
    rows += [f"      <th>{lab[k]}</th>" for k in cols]
    rows += ["    </tr>", "  </thead>", "  <tbody>"]
    for x in d["lengths"]:
        cells = {"th_product": esc(x["product"]), "th_region": esc(x["region"]),
                 "th_length": f'<strong>{esc(x["length"])}</strong>{cite(x["source"])}',
                 "th_note": esc(x.get("note", ""))}
        rows.append("    <tr>")
        for k in cols:
            empty = ' class="empty"' if not cells[k] else ""
            rows.append(f'      <td data-label="{lab[k]}"{empty}><span>{cells[k]}</span></td>')
        rows.append("    </tr>")
    rows += ["  </tbody>", "</table>", "</div>"]
    if shared_note:
        rows.append(f'<p class="table-note">{esc(shared_note)}</p>')
    body += [f"<h2>{esc(s['h_lengths'].format(name=name))}</h2>", "\n".join(rows)]

    if d.get("covered"):
        body += [f"<h2>{esc(s['h_covered'].format(name=name))}</h2>", fact_list(d["covered"], cite)]
    if d.get("not_covered"):
        body += [f"<h2>{esc(s['h_not_covered'])}</h2>", fact_list(d["not_covered"], cite)]
    if d.get("registration"):
        body += [f"<h2>{esc(s['h_registration'])}</h2>", fact_list(d["registration"], cite)]
    if d.get("proof_of_purchase"):
        body += [f"<h2>{esc(s['h_proof'])}</h2>", fact_list(d["proof_of_purchase"], cite)]
    body += [f"<h2>{esc(s['h_claim'].format(name=name))}</h2>",
             fact_list(d["how_to_claim"], cite, ordered=True)]
    if d.get("contact"):
        rows = ["<ul>"]
        for x in d["contact"]:
            label = esc(x["label"])
            if x.get("url"):
                label = f'<a href="{esc(x["url"])}" rel="noopener nofollow" target="_blank">{label}</a>'
            rows.append(f"  <li>{label}{cite(x['source'])}</li>")
        rows.append("</ul>")
        body += [f"<h3>{esc(s['h_contact'])}</h3>", "\n".join(rows)]
    if d.get("regional"):
        body += [f"<h2>{esc(s['h_regional'])}</h2>",
                 fact_list(d["regional"], cite, prefix_key="region")]
    if d.get("extras"):
        body += [f"<h2>{esc(s['h_extras'])}</h2>", fact_list(d["extras"], cite)]

    callouts = []
    for slug in d.get("rights") or []:
        r = rights.get(slug)
        if not r:
            continue
        g = r["glance"][:2]
        lines = "".join(f"<li><strong>{esc(x['label'])}:</strong> {esc(x['value'])}</li>" for x in g)
        callouts.append(f'  <a class="rights-card" href="/rights/{slug}/">'
                        f'<span class="rights-card-name">{esc(r["label"])}</span>'
                        f'<ul>{lines}</ul>'
                        f'<span class="rights-card-more">{esc(s["rights_more"].format(name=r["name"]))}</span></a>')
    if callouts:
        body += [f"<h2>{esc(s['h_rights'])}</h2>", f"<p>{esc(s['rights_intro'])}</p>",
                 '<div class="rights-cards">\n' + "\n".join(callouts) + "\n</div>"]

    body += [f"<h2>{esc(s['h_records'])}</h2>", f"<p>{s['records_body'].format(app=APP_STORE)}</p>",
             f'<p class="guide-note">{esc(s["brand_disclaimer"].format(name=name))}</p>']

    faq: list[tuple[str, str]] = [(s["faq_length_q"].format(name=name),
                                   s["faq_length_a"].format(name=name, summary=length_summary(d)))]
    if d.get("registration"):
        faq.append((s["faq_register_q"].format(name=name),
                    " ".join(x["text"] for x in d["registration"][:2])))
    faq.append((s["faq_claim_q"].format(name=name),
                " ".join(x["text"] for x in d["how_to_claim"][:3])))
    if d.get("not_covered"):
        faq.append((s["faq_exclusions_q"].format(name=name),
                    " ".join(x["text"] for x in d["not_covered"][:3])))
    faq_html, faq_ld = faq_block(faq)

    article = {
        "@context": "https://schema.org", "@type": "Article", "headline": h1,
        "description": description, "image": f"{SITE}/images/og-image.png",
        "datePublished": published.isoformat(), "dateModified": checked.isoformat(),
        "inLanguage": STRINGS["lang"], "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "about": {"@type": "Brand", "name": name},
        "author": {"@type": "Organization", "name": ORG["name"], "url": ORG["url"]},
        "editor": {"@type": "Person", "name": EDITOR["name"], "url": EDITOR["url"]},
        "publisher": org_ld(), "citation": cite.ld(),
    }
    crumb_items = [(s["home"], f"{SITE}/"), (s["warranty_hub"], f"{SITE}/warranty/"), (name, url)]
    schema = jsonld(article) + faq_ld + jsonld(breadcrumb_ld(crumb_items))

    meta = (f'<p class="guide-meta"><span class="tag">{esc(s["brand_checked"].format(name=name, date=long_date(checked)))}</span>'
            f'<span>{esc(s["regions_label"].format(regions=", ".join(regions)))}</span></p>')
    html_body = f"""    <article class="article guide">
      <div class="wrap">

        <div class="article-head">
          {crumbs([(s['home'], '/'), (s['warranty_hub'], '/warranty/'), (name, None)])}
          <h1>{esc(h1)}</h1>
          <p class="lede">{esc(s['brand_lede'].format(name=name, products=d['products']))}</p>
          {meta}
          <p class="byline">{s['byline_by']} <a href="{ORG['url']}" rel="publisher">{esc(ORG['name'])}</a><span class="dot" aria-hidden="true"></span>{s['byline_edited']} <a href="{EDITOR['url']}" rel="author">{esc(EDITOR['name'])}</a></p>
        </div>

        <div class="post-answer">
          <p>{esc(d['intro'])}</p>
        </div>

        <div class="prose">
{indent(chr(10).join(body), 10)}
        </div>

{faq_html}
{cite.html()}
{chrome_['cta']}{related_cards(d.get('related') or [], posts, card)}
      </div>
    </article>
"""
    return page(head(title, description, url, "article", schema, chrome_, checked),
                html_body, chrome_)


# --- rights pages -------------------------------------------------------------

def render_rights(d: dict, all_rights: list[dict], brands: list[dict], posts: list, card,
                  chrome_: dict) -> str:
    s = STRINGS
    cite = Cite(d["sources"])
    url = f"{SITE}/rights/{d['slug']}/"
    checked = d["_checked"]
    published = parse_date(d.get("published", d["checked"]), d["slug"])

    glance = ['<dl class="info-grid glance">']
    for x in d["glance"]:
        glance.append(f'  <div class="info-row"><dt>{esc(x["label"])}</dt>'
                      f'<dd>{esc(x["value"])}{cite(x["source"])}</dd></div>')
    glance.append("</dl>")
    body = [f"<h2>{esc(s['h_glance'])}</h2>", f"<p>{esc(d['scope'])}</p>", "\n".join(glance)]
    for sec in d["sections"]:
        body += [f"<h2>{esc(sec['heading'])}</h2>", fact_list(sec["points"], cite)]

    rows = ["<ul>"]
    for x in d["complain"]:
        name = esc(x["name"])
        if x.get("url"):
            name = f'<a href="{esc(x["url"])}" rel="noopener nofollow" target="_blank">{name}</a>'
        rows.append(f"  <li><strong>{name}</strong>: {esc(x['text'])}{cite(x['source'])}</li>")
    rows.append("</ul>")
    body += [f"<h2>{esc(s['h_complain'])}</h2>", "\n".join(rows)]

    relevant = [b for b in brands if d["slug"] in (b.get("rights") or [])]
    if relevant:
        links = ", ".join(f'<a href="/warranty/{b["slug"]}/">{esc(b["name"])}</a>' for b in relevant)
        body += [f"<h2>{esc(s['h_brands_cta'])}</h2>", f"<p>{esc(s['brands_cta_body'])} {links}.</p>"]
    others = [r for r in all_rights if r["slug"] != d["slug"]]
    if others:
        links = " · ".join(f'<a href="/rights/{r["slug"]}/">{esc(r["label"])}</a>' for r in others)
        body += [f"<h3>{esc(s['h_other_rights'])}</h3>", f"<p>{links}</p>"]
    body.append(f'<p class="guide-note">{esc(s["rights_disclaimer"])}</p>')

    faq = [(x["question"], x["answer"]) for x in d["faq"]]
    faq_html, faq_ld = faq_block(faq)

    article = {
        "@context": "https://schema.org", "@type": "Article", "headline": d["title"],
        "description": d["description"], "image": f"{SITE}/images/og-image.png",
        "datePublished": published.isoformat(), "dateModified": checked.isoformat(),
        "inLanguage": STRINGS["lang"], "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "about": {"@type": "Place", "name": d["label"]},
        "author": {"@type": "Organization", "name": ORG["name"], "url": ORG["url"]},
        "editor": {"@type": "Person", "name": EDITOR["name"], "url": EDITOR["url"]},
        "publisher": org_ld(), "citation": cite.ld(),
    }
    crumb_items = [(s["home"], f"{SITE}/"), (s["rights_hub"], f"{SITE}/rights/"), (d["label"], url)]
    schema = jsonld(article) + faq_ld + jsonld(breadcrumb_ld(crumb_items))

    html_body = f"""    <article class="article guide">
      <div class="wrap">

        <div class="article-head">
          {crumbs([(s['home'], '/'), (s['rights_hub'], '/rights/'), (d['label'], None)])}
          <h1>{esc(d['title'])}</h1>
          <p class="lede">{esc(d['description'])}</p>
          <p class="guide-meta"><span class="tag">{esc(s['rights_checked'].format(date=long_date(checked)))}</span></p>
          <p class="byline">{s['byline_by']} <a href="{ORG['url']}" rel="publisher">{esc(ORG['name'])}</a><span class="dot" aria-hidden="true"></span>{s['byline_edited']} <a href="{EDITOR['url']}" rel="author">{esc(EDITOR['name'])}</a></p>
        </div>

        <div class="post-answer">
          <p>{esc(d['answer'])}</p>
        </div>

        <div class="prose">
{indent(chr(10).join(body), 10)}
        </div>

{faq_html}
{cite.html()}
{chrome_['cta']}{related_cards(d.get('related') or [], posts, card)}
      </div>
    </article>
"""
    return page(head(d["metaTitle"], d["description"], url, "article", schema, chrome_, checked),
                html_body, chrome_)


# --- hubs ---------------------------------------------------------------------

def render_hub(kind: str, items: list[dict], chrome_: dict) -> str:
    s = STRINGS
    if kind == "warranty":
        title, meta, lede, note = (s["warranty_hub_title"], s["warranty_hub_meta"],
                                   s["warranty_hub_lede"], s["warranty_hub_note"])
        description = s["warranty_hub_description"].format(count=len(items))
        crumb_name = s["warranty_hub"]
    else:
        title, meta, lede, note = (s["rights_hub_title"], s["rights_hub_meta"],
                                   s["rights_hub_lede"], s["rights_hub_note"])
        description = s["rights_hub_description"]
        crumb_name = s["rights_hub"]
    url = f"{SITE}/{kind}/"

    cards = []
    for d in items:
        if kind == "warranty":
            href, name = f"/warranty/{d['slug']}/", d["name"]
            sub = d["products"]
            facts = [s["hub_regions"].format(regions=", ".join(brand_regions(d)))]
        else:
            href, name = f"/rights/{d['slug']}/", d["label"]
            sub = d["glance"][0]["label"] + ": " + d["glance"][0]["value"]
            facts = [d["glance"][1]["label"] + ": " + d["glance"][1]["value"]]
        facts.append(s["hub_checked"].format(date=long_date(d["_checked"])))
        cards.append(f"""          <article class="guide-card">
            <h2 class="guide-card-title"><a href="{href}">{esc(name)}</a></h2>
            <p class="guide-card-sub">{esc(sub)}</p>
            <p class="guide-card-facts">{' · '.join(esc(f) for f in facts)}</p>
            <span class="post-card-more">{esc(s['hub_view'])}</span>
          </article>""")

    other = ("rights", s["rights_hub"]) if kind == "warranty" else ("warranty", s["warranty_hub"])
    item_list = {"@context": "https://schema.org", "@type": "CollectionPage", "name": title,
                 "description": description, "url": url, "inLanguage": STRINGS["lang"],
                 "publisher": org_ld(),
                 "mainEntity": {"@type": "ItemList", "itemListElement": [
                     {"@type": "ListItem", "position": i,
                      "url": f"{SITE}/{kind}/{d['slug']}/",
                      "name": d["name"] if kind == "warranty" else d["label"]}
                     for i, d in enumerate(items, start=1)]}}
    schema = jsonld(item_list) + jsonld(breadcrumb_ld([(s["home"], f"{SITE}/"), (crumb_name, url)]))
    newest = max(d["_checked"] for d in items)
    html_body = f"""    <article class="article guide">
      <div class="wrap">

        <div class="article-head">
          {crumbs([(s['home'], '/'), (crumb_name, None)])}
          <h1>{esc(title)}</h1>
          <p class="lede">{esc(lede)}</p>
        </div>

        <div class="guide-grid">
{chr(10).join(cards)}
        </div>

        <div class="prose">
          <p class="guide-note">{esc(note)} <a href="/{other[0]}/">{esc(other[1])} →</a></p>
        </div>
{chrome_['cta']}
      </div>
    </article>
"""
    return page(head(meta, description, url, "website", schema, chrome_, newest),
                html_body, chrome_)


# --- derived files --------------------------------------------------------------

def sitemap_region(brands: list[dict], rights: list[dict]) -> str:
    rows = []

    def url(loc: str, mod: date, prio: str):
        rows.append(f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{mod.isoformat()}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>{prio}</priority>
  </url>
""")
    if brands:
        url(f"{SITE}/warranty/", max(b["_checked"] for b in brands), "0.6")
        for b in brands:
            url(f"{SITE}/warranty/{b['slug']}/", b["_checked"], "0.7")
    if rights:
        url(f"{SITE}/rights/", max(r["_checked"] for r in rights), "0.6")
        for r in rights:
            url(f"{SITE}/rights/{r['slug']}/", r["_checked"], "0.7")
    return "".join(rows)


def llms_region(brands: list[dict], rights: list[dict], full: bool) -> str:
    out = ["", STRINGS["llms_intro"], ""]
    if brands:
        out.append(f"Brand warranties ({SITE}/warranty/):")
        for b in brands:
            line = (f"- [{STRINGS['brand_h1'].format(name=b['name'])}]({SITE}/warranty/{b['slug']}/)"
                    f" — regions: {', '.join(brand_regions(b))}; checked {b['checked']}.")
            if full:
                line += " " + b["intro"]
            out.append(line)
        out.append("")
    if rights:
        out.append(f"Consumer rights by country ({SITE}/rights/):")
        for r in rights:
            line = f"- [{r['title']}]({SITE}/rights/{r['slug']}/) — checked {r['checked']}."
            if full:
                line += " " + r["answer"]
            out.append(line)
        out.append("")
    return "\n".join(out) + "\n"


def replace_marked(text: str, name: str, new_body: str, where: str) -> str:
    start, end = f"GUIDES:{name}:START", f"GUIDES:{name}:END"
    pattern = re.compile(
        rf"(^[^\n]*{re.escape(start)}[^\n]*\n)(.*?)(^[^\n]*{re.escape(end)}[^\n]*$)", re.S | re.M)
    m = pattern.search(text)
    if not m:
        raise GuideError(f"{where}: missing {start} / {end} markers")
    return text[:m.start(2)] + new_body + text[m.end(2):]


def replace_section(text: str, heading: str, new_body: str, where: str) -> str:
    level = len(heading) - len(heading.lstrip("#"))
    pattern = re.compile(rf"(^{re.escape(heading)}[^\n]*\n)(.*?)(?=^#{{1,{level}}} |\Z)", re.S | re.M)
    m = pattern.search(text)
    if not m:
        raise GuideError(f"{where}: no {heading!r} section found")
    return text[:m.start(2)] + new_body + text[m.end(2):]


# --- entry point ----------------------------------------------------------------

def build(posts: list, card, write, check: bool, changed: list[str]) -> list[str]:
    """Validate the data, render the pages and derived regions through `write`.

    Returns a list of error strings (empty on success). `write(path, content, check,
    changed)` is build.py's writer, so asset stamping and the change report are shared."""
    errors: list[str] = []
    post_slugs = {p.slug for p in posts}
    brands = load("brands", post_slugs, errors)
    rights = load("rights", post_slugs, errors)
    if errors:
        return errors
    rights.sort(key=lambda r: RIGHTS_ORDER.index(r["slug"]) if r["slug"] in RIGHTS_ORDER else 99)
    rights_by = {r["slug"]: r for r in rights}
    try:
        ch = chrome()
        for b in brands:
            write(ROOT / "warranty" / b["slug"] / "index.html",
                  render_brand(b, rights_by, posts, card, ch), check, changed)
        for r in rights:
            write(ROOT / "rights" / r["slug"] / "index.html",
                  render_rights(r, rights, brands, posts, card, ch), check, changed)
        if brands:
            write(ROOT / "warranty" / "index.html", render_hub("warranty", brands, ch), check, changed)
        if rights:
            write(ROOT / "rights" / "index.html", render_hub("rights", rights, ch), check, changed)

        sm = ROOT / "sitemap.xml"
        write(sm, replace_marked(sm.read_text(encoding="utf-8"), "URLS",
                                 sitemap_region(brands, rights), "sitemap.xml"), check, changed)
        for rel, full in (("llms.txt", False), ("llms-full.txt", True)):
            p = ROOT / rel
            write(p, replace_section(p.read_text(encoding="utf-8"), "## Guides",
                                     llms_region(brands, rights, full), rel), check, changed)
    except GuideError as e:
        return [str(e)]

    # A data file that is removed must not leave its page live and unlisted.
    for kind, live in (("warranty", {b["slug"] for b in brands}),
                       ("rights", {r["slug"] for r in rights})):
        folder = ROOT / kind
        if not folder.is_dir():
            continue
        for d in sorted(x for x in folder.iterdir() if x.is_dir() and x.name not in live):
            changed.append(f"{kind}/{d.name}/ (removed)")
            if not check:
                shutil.rmtree(d)
    return []


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build as site  # noqa: E402

    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="validate only; write nothing")
    args = ap.parse_args()
    changed: list[str] = []
    errs = build(site.load_posts(), site.card, site.write, args.check, changed)
    for e in errs:
        print(f"ERROR  {e}", file=sys.stderr)
    for c in changed:
        print(f"  {'would change' if args.check else 'wrote'}  {c}")
    sys.exit(1 if errs else 0)
