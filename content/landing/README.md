# content/landing/ — one file per language

Each `<code>.json` here is everything one language of the site says: the landing
page `/<code>/`, the UI strings its posts use, its date format, and (once it has
posts) its blog index and llms.txt intro. `tools/build.py` renders it through
`tools/templates/landing.html`; `tools/i18n.py` `TABLE` holds the language's
settings (URL, storefront, badge, direction, screenshots). English (`/`) is
hand-written and has no file here.

Google has judged this site thin (#23), so a language page is only worth shipping
if it reads as if it were written in that language for that market. A page that
reads like a translation does more harm than no page.

## Rules for the copy

1. **Write for the market, in native, idiomatic language.** Not a line-by-line
   translation of `index.html` or `de.json`. Use the register a good local consumer
   brand uses (formal *vous / Sie / u / Vy / Usted / 您 / आप*, unless the market's
   App Store copy is informal — follow the app's own listing). Local punctuation and
   typography (« » „ “ 「」, non-breaking spaces before French ; : ! ?, full-width
   punctuation in CJK).
2. **Use the app's own words.** The App Store name and subtitle for the locale, and
   the app's terms for *warranty*, *receipt*, *expiry*, *Premium*, *PDF export*,
   *iCloud sync* (Localizable.xcstrings in 12fdk/wrnty). The page must match what the
   user sees in the store and in the app. `schema.app_name` is the store name.
3. **App facts (#40) — exactly these, nothing else:**
   - iPhone only, iOS 17 or later. No Android, no web, never "iPhone and iPad".
   - Free: up to 2 items, receipt photos, product details, serial numbers,
     categories, an **expiry reminder for every item**, sorting.
   - Premium: a **one-time** in-app purchase, never a subscription: unlimited items,
     **choose when each reminder arrives**, iCloud sync, PDF export, share & print.
   - No account, no sign-up. Data stays on the device; it syncs only through the
     user's own iCloud. No ads, no tracking, no data selling; optional anonymous
     analytics that can be switched off. GDPR.
   - The app does **not** scan or read receipts: you type the details and attach a
     photo or PDF.
   - Widgets (Home and Lock Screen), Spotlight search, dark mode, VoiceOver, the total
     value under warranty, sort by expiry, price, purchase date or name.
   - 46 languages. Built by 12F ApS (CVR 45362957), Denmark.
4. **Never** a price or amount (the App Store shows it), a rating, a download or user
   count, a testimonial, "best", "No. 1", awards, or anything about competitors.
5. **No legal claims.** No statutes, no legal warranty periods, no "you are entitled
   to". The landing page is about the app and the everyday problem (the date you
   forget, the receipt that fades, the details spread around). The one exception is a
   single line in `know.nudge` pointing at the English `/rights/` page for the market
   when `TABLE` lists one. (German keeps its sourced BGB section: it links to German
   posts that carry the sources.)
6. **Local, practical, true.** The `know` section should say something useful about
   how people in that market actually buy and keep receipts (the receipt's local name,
   the warranty card, online-shop invoices). Only state what you are certain is true
   everywhere in that market; when unsure, stay general. No statistics.
7. **Links** in HTML fields: only `#anchors` and site paths that exist (the build
   checks). Links to English pages carry `hreflang="en"`, and the link text says the
   page is in English (as `footer_*` strings do).
8. **HTML fields** may use `<br>`, `<span class="mark">` (highlighter),
   `<span class="underline-doodle">`, `<strong>`, `<em>`, `<a>`. Write `&amp;` for &.
   Plain-text fields (titles, descriptions, alt texts, `schema.*`) take no markup.
9. **RTL languages** (ar, he, ur): arrows point the reading way (`←` where English has
   `→`, `↓` stays), and Latin words (wrnty, iPhone, iCloud, PDF) need no special markup.
10. **Lengths:** `meta_title` ≤ 62 characters (ends with `| wrnty`), `description`
    50–170 characters. Keep headings short enough for a 400px phone screen.

## Fields

Copy `fr.json` (or the English reference in the PR for #32) and replace every value.

| Field | What |
|---|---|
| `modified` | ISO date the copy last changed (the sitemap's `lastmod`) |
| `date.months`, `date.pattern` | 12 month names and e.g. `"{d}. {month} {y}"`, `"{y}年{m}月{d}日"`, or Thai `"{d} {month} {by}"` ({by} = Buddhist-era year) — post dates |
| `strings` | UI strings, same keys as English in `tools/i18n.py` (nav, footer, post template, tag labels) |
| `landing.meta_title` … `og_image_alt` | `<title>`, meta description, keywords, Open Graph |
| `landing.schema` | SoftwareApplication / WebPage JSON-LD: store name, description, features, currency code |
| `landing.hero` | H1 (HTML), subline, secondary button (`href` anchor + text), 3 trust ticks, screenshot alt texts |
| `landing.strip` | 4 `[big, small]` pairs |
| `landing.know` | optional section: `id`, eyebrow, H2, lede, 3 cards (`label`, `h3`, `p`), optional `nudge` |
| `landing.features` | eyebrow, H2, lede, 4 cards, 8 `more` pairs (`more_sep` joins them, default ` – `) |
| `landing.how` | eyebrow, H2, 3 steps (`badge`, `h3`, `p`, screenshot `alt`) |
| `landing.glance`, `landing.privacy` | split sections: 3 `[title, text]` items, screenshot alt texts, `privacy.note` |
| `landing.compare` | table: caption, 2 column heads, 5 rows `[row head, by hand, with wrnty]` |
| `landing.pricing` | free plan (5 items) and Premium (4 items), footnote — no amounts |
| `landing.faq` | 5–8 `{q, a}`; `schema` gives a plain-text answer for JSON-LD when `a` has a link |
| `landing.closing` | the final call to action |
| `landing.blog`, `blog_index`, `llms` | needed only once the language has posts (the build says so) |

Screenshot alt texts describe what the screen shows in that language's screenshots
(`images/screenshots/<locale>/`); where `TABLE` uses the English set, describe the
English screen.
