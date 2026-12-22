# wrnty — Blog Post Brief (single source of truth)

This file is the authoritative brief for the automated weekly blog post on
**wrnty.12f.dk**. The scheduler (Hermes cron, on the spark) is only a thin
wrapper that clones this repo and reads *this file* fresh on every run — so edit
the strategy here, in git, and it can never drift from what the job actually does.

Your job each run: **find out what people are actually asking about warranties,
receipts and durable purchases this week, then write and publish ONE genuinely
useful, factually correct post** that earns the trust of someone trying not to
lose money on the things they own — some of whom will find wrnty because the
article was worth reading, not because it sold them anything.

---

## 0. Who we are writing for (and why they'd ever want the app)

The reader is **someone who owns things that came with a warranty and has no
system for it.** They just had an appliance die, or they are wondering whether to
buy the protection plan at the till, or they cannot find the receipt for a laptop
that stopped working, or they simply want to stop losing money on cover they
forgot they had. They are not lawyers, not "personal finance influencers", and
they did not come here to be pitched.

They may never have heard of wrnty, and the article must be worth their time even
if the app did not exist. Write for all of these, not just one stereotype:

- Gadget owners (phones, laptops, headphones, cameras) whose warranties lapse unnoticed
- Homeowners tracking multi-year guarantees on appliances, furniture and fittings
- People weighing up extended warranties and protection plans at the checkout
- Anyone who just had something break and is trying to make a claim
- People who keep receipts in a drawer or an inbox and can never find the right one
- Small households or sole traders who want a simple record of what they own

**The app, factually (never claim more than this):**
wrnty is an **iPhone app that keeps your product warranties and receipts in one
place.** For each item you record what it is, the brand, the merchant, the
price, the purchase and expiry dates, the serial number and notes, and you attach
photos of the receipt or documents (PDFs too). It reminds you before a warranty
expires, shows what's expiring in Home- and Lock-Screen widgets, and lets you
export a claim-ready PDF. It has Spotlight search, categories, a running total of
the value you have under warranty, dark mode and VoiceOver, and is available in 46
languages (the count Apple lists for the live version, checked 2026-12-11; the
App Store listing itself has more storefront localisations, so never quote that
number as the app's languages).

It is **private by design**: no account, nothing uploaded to us, data stored on
your device and synced only through your own iCloud if you turn it on. **Free to
track up to 2 items**, and expiry reminders are free for every item; a **one-time
Premium purchase (not a subscription)** unlocks unlimited items, choosing when each
reminder arrives, iCloud sync, PDF export and share & print. Never call reminders
a Premium feature.

It requires **iOS 17 or later, on iPhone** — say so if you mention requirements.
There is no iPad version (an iPad can only run it as an iPhone app), so never
say "iPhone and iPad". Made by 12F ApS in Denmark. App Store:
`https://apps.apple.com/app/id6747742961?ct=blog-<slug>&mt=8`. Every App Store
link carries a `ct=` campaign token (max 40 chars) so downloads can be traced to
the page: `blog-<slug>` in a post (the build adds the CTA links itself and
rejects an untagged one in the body).

Do **not** invent features. There is **no Android app, no web app, no desktop app,
no account, no automatic reading of a receipt's text, no barcode or product-database
lookup, no auto-filled warranty lengths from a product catalogue, no sharing items
with other people, and no cloud backup other than the user's own iCloud.** The user
types the details and attaches a photo; the app does not OCR or auto-extract them.
If you are unsure a feature exists, do not mention it. `llms-full.txt` in this repo
is the accurate feature list — read it if in doubt.

---

## 1. Topic selection — start from live demand

Topics are grounded in **what people are actually posting right now**, not in what
sounds like a good SEO idea. There is a tool for this in the repo:

```
python3 tools/reddit-topics.py
```

It reads the Atom feeds of ~12 consumer subreddits (r/personalfinance,
r/BuyItForLife, r/Frugal, r/appliances, r/HomeImprovement, r/homeowners,
r/applehelp, r/Insurance …), filters out jokes and brag-posts, clusters the real
questions into themes, ranks them by demand, and marks which themes an existing
post already covers. It prints a small digest — about sixty lines — so it will not
blow your context. **Do not scrape Reddit any other way.** The JSON API returns 403
to this machine; the feeds are rate-limited and the tool already paces, backs off
and caches for you.

It takes a few minutes and prints progress the whole time. That is normal. It never
hangs indefinitely — it has a hard time budget and gives up gracefully.

### How to choose (do this, in order)

1. `ls posts/` to see what already exists — filenames only, do not read the posts.
2. Run the tool with its output in a log file, then read the digest with `tail`/`head`:
   `python3 tools/reddit-topics.py > /tmp/wrnty-topics.log 2>&1; echo "exit $?"`
3. **The digest is the brief.** Pick the **highest-demand theme that is NOT already
   covered** (the digest marks covered themes; check them against `ls posts/` too),
   and turn it into one specific article. Use the verbatim titles in the digest to
   phrase it in the reader's own words — that phrasing *is* the search query.
4. Only if the scrape failed — exit code `2` means every feed failed (Reddit
   blocking, network down) — fall back to the **ranked topic bank** below and say so
   in your report. That is expected and fine.
5. **Mark the bank entry you used, in the same commit as the post.** If your topic
   is (or substantially overlaps) a bank entry — whether you came from the digest
   or from the fallback — strike it through and add the slug, exactly like the
   entries already marked: `~~Title~~ *(covered: <slug>)*`. An unmarked entry
   gets written twice.

### Query targeting (from the site's own Search Console data)

This site's real Search Console data shows the problem with informational
queries: the "is an extended warranty worth it" page gets impressions but sits at
position ~34 (page 4), and "what does phone warranty cover" / "which department
stores offer extended guarantees" type queries rank even deeper. Informational
"what/why/which" content is crowded by banks, consumer bodies and retailers, so
it does not rank. The queries this site CAN win are the app/category queries —
"warranty tracker app", "best warranty app", "warranty and receipt tracker" —
which is exactly what the comparison shape below targets, and the one query that
already works (the "wrnty" brand term ranks #5). So when choosing, prefer a
topic the app genuinely answers in its first feature, and phrase it in the
reader's search words (category + "app"), not in a generic consumer question.
The one-in-three comparison cadence is a floor, not a ceiling.

### Comparison posts (at least one in three)

The posts that earn real search traffic are the comparison posts, the ones
phrased in the reader's own search words. **At least one post in three should
be a comparison post**, in one of two shapes:

- **"<app> vs <competitor>"**, or
- **"best <category> apps (<year>)"** (or the site's own phrasing of the same
  idea, e.g. "best <category> for <use>").

When you write one, **name the real competitors that actually rank for the
category and be fair and accurate about them** — state what each genuinely does
and what it costs, and do not invent features or prices for them. Real
competitors that rank for this site's category: Warranty Keeper, Warranly, the Apple Notes + iCloud approach and a plain spreadsheet — the options people weigh when they search for a warranty and receipt tracker. 
Keep our app's in-body mention inside the §2 nudge budget: the comparison is
carried by naming the competitors, not by repeating our name. A comparison post
must still be complete and honest on its own — remove our app and it should read
as a fair, useful ranking of the others. Note in the report when you wrote one,
so the one-in-three cadence stays easy to audit.

### Ranked topic bank (fallback, and a map of angles that fit the app)

Each entry names a real reader problem that a warranty-and-receipt tracker is a
natural — not forced — part of the answer to. Pick the **highest open entry whose
season fits today's date** (struck through = already written; skip those). An entry
with a `Season:` window is only picked inside that window; outside it, take the next
one. Entries without a window fit any week.

Each entry gives: the angle · *the reader's search phrase* · tag · the primary
source to build on · the internal link targets. Sources marked *(vetted)* are in the
§3 table; every other URL must pass the §3 `curl` check before you cite it, and if it
fails, fall back to a vetted one. The link targets exist today: guides at
`/warranty/<brand>/` and `/rights/<country>/`, free tools at `/tools/<name>/`. Link
them as plain `[text](/rights/uk/)` links in the body; they do **not** count as the
required `/blog/<slug>/` sibling link (§4). The refill on 2026-12-12 checked each open
entry against every post in `posts/`, the guide pages and the tools; still run
`ls posts/` first, because a post may have landed since.

1. ~~**Got a gadget as a gift? Setting up its warranty when you weren't the buyer**~~ *(covered: warranty-on-a-gift-without-receipt)* — the giver holds the proof; what to ask them for (the order confirmation, not just the gift receipt), which terms say "original purchaser", recording the serial on day one · *"warranty on a gift without receipt"* · organizing · Season: 14 Dec–31 Jan · Source: Apple: Warranty and legal terms *(vetted)*, Magnuson-Moss Warranty Act (15 U.S.C. ch. 50) *(vetted)* · Links: `/warranty/apple/`, `/warranty/nintendo/`, `/warranty/sonos/`, `/tools/warranty-log/`, `/blog/gift-receipts-and-holiday-return-windows/`, `/blog/what-counts-as-proof-of-purchase/`. Not a repeat of the gift-receipts post, which is about *returning* gifts.
2. ~~**Faulty in the first few weeks: return it, reject it or claim the warranty?**~~ *(covered: new-item-faulty-within-30-days)* — the dead-on-arrival decision: the shop's return policy vs the UK 30-day short-term right to reject vs the EU legal guarantee vs a US maker's warranty, and which route is fastest · *"new item faulty within 30 days refund or repair"* · warranty-tips · Season: 14 Dec–28 Feb · Source: Consumer Rights Act 2015 *(vetted)*, GOV.UK: Accepting returns and giving refunds *(vetted)*, European Commission: Guarantees and returns *(vetted)* · Links: `/rights/uk/`, `/rights/eu/`, `/rights/us/`, `/tools/claim-letter/`, `/blog/consumer-rights-when-something-breaks/`
3. **Before your warranty expires: what to check in the last month** — test the thing, report a developing fault in writing before the date, decide on an extension with the facts in hand; the new-year audit of what runs out this year · *"warranty about to expire what to do"* · warranty-tips · Season: best in January, fits any week · Source: Magnuson-Moss Warranty Act (15 U.S.C. ch. 50) *(vetted)*, European Commission: Guarantees and returns *(vetted)* (the legal guarantee can outlast the maker's warranty) · Links: `/tools/warranty-checker/`, `/tools/warranty-log/`, `/rights/eu/`, `/blog/how-to-make-a-warranty-claim/`, `/blog/is-an-extended-warranty-worth-it/`
4. **How long should you keep receipts?** — one table: as long as the warranty, as long as your statutory rights (country by country), as long as the tax authority wants, as long as you own the thing for insurance · *"how long to keep receipts"* · organizing · Season: best January–April (tax season), fits any week · Source: IRS: What kind of records should I keep *(vetted)*, IRS: How long should I keep records (`https://www.irs.gov/businesses/small-businesses-self-employed/how-long-should-i-keep-records`), Limitation Act 1980 s.5, England and Wales (`https://www.legislation.gov.uk/ukpga/1980/58/section/5`) · Links: `/rights/uk/`, `/rights/eu/`, `/rights/us/`, `/blog/how-to-organise-receipts/`, `/blog/what-counts-as-proof-of-purchase/`. Not a repeat of *how-to-organise-receipts*, which covers *which* receipts and a filing habit, not *how long*.
5. **Buying refurbished or second-hand: what warranty do you actually get?** — refurbished by the maker vs by a reseller vs a private sale; whether the old warranty transfers; the EU rule that lets countries shorten the legal guarantee for used goods; few or no statutory rights in a private sale in many countries · *"refurbished warranty vs new"* · buying-guides · Season: best January–February (post-holiday resale), fits any week · Source: Directive (EU) 2019/771 *(vetted)*, Consumer Rights Act 2015 *(vetted)*, 15 U.S.C. § 2303: Full and limited warranties *(vetted)*, Apple refurbished store (`https://www.apple.com/shop/refurbished`) · Links: `/rights/eu/`, `/rights/uk/`, `/warranty/apple/`, `/warranty/philips/` (its refurbished monitors carry a shorter repair warranty), `/blog/warranty-gotchas-fine-print/`
6. **Home contents insurance vs an extended warranty** — which covers what, and the overlap you're paying twice for · *"insurance vs extended warranty"* · buying-guides · Source: 15 U.S.C. § 2306: Service contracts *(vetted)*, Insurance Information Institute *(vetted)* · Links: `/blog/is-an-extended-warranty-worth-it/`, `/blog/how-to-build-a-home-inventory/`. Go deeper on the insurance side than *is-an-extended-warranty-worth-it*, which lists insurance only as one layer.
7. **Warranty spreadsheet or warranty app? A fair comparison** — comparison post (§1): the columns a warranty spreadsheet needs, a free template, where a spreadsheet breaks down (reminders, receipt photos, finding it on your phone at the service desk) · *"warranty tracker spreadsheet template"* · organizing · Source: USAGov: Complaints about a company's products or services *(vetted)* (the records a claim needs) · Links: `/tools/warranty-log/`, `/blog/apple-notes-vs-warranty-app/`, `/blog/best-warranty-tracker-apps/`. Not a repeat of the Apple Notes comparison: this one is spreadsheets (Excel, Numbers, Google Sheets).
8. **What to do the week an appliance dies** — diagnose, check the cover, decide fast · *"appliance stopped working what to do"* · warranty-tips · Source: Magnuson-Moss Warranty Act (15 U.S.C. ch. 50) *(vetted)*, the maker's own terms (Bosch, LG) · Links: `/warranty/bosch/`, `/warranty/lg/`, `/warranty/samsung/`, `/tools/warranty-checker/`, `/blog/repair-it-or-replace-it/`
9. **Dead pixels and burn-in: what a TV or monitor warranty covers** — panel faults vs whole-set cover, separate panel warranties, why the maker's pixel policy matters, what to check when you unbox · *"is burn-in covered by warranty"* · buying-guides · Season: February (big-game TV sales) or October–November · Source: LG UK: Warranty information (`https://www.lg.com/uk/support/warranty-information/`; a separate OLED panel warranty on some ranges), the Philips US warranty policy (monitor terms) — both read for the guide pages on 2026-12-11 · Links: `/warranty/lg/`, `/warranty/philips/`, `/warranty/samsung/`, `/blog/what-your-warranty-actually-covers/`. State brand terms only as the guide pages state them, with their region.
10. **Section 75 and chargeback: getting your money back on a faulty item (UK)** — when the card company is jointly liable with the seller, the price limits, why an expired maker's warranty does not end a valid claim, chargeback for debit cards · *"section 75 faulty item"* · warranty-tips · UK only; say so in the title · Source: Consumer Credit Act 1974 s.75 (`https://www.legislation.gov.uk/ukpga/1974/39/section/75`), Consumer Rights Act 2015 *(vetted)* · Links: `/rights/uk/`, `/tools/claim-letter/`, `/blog/consumer-rights-when-something-breaks/`
11. **The EU right to repair: what changed on 31 July 2026** — the maker's new duty to repair some product groups (also for older purchases), repair at a reasonable price, and 12 more months of legal guarantee when you choose repair (only for contracts from 31 July 2026; countries may give more) · *"EU right to repair 2026"* · warranty-tips · EU only · Source: Directive (EU) 2024/1799 (`https://eur-lex.europa.eu/eli/dir/2024/1799/oj`), Directive (EU) 2019/771 *(vetted)* · Links: `/rights/eu/`, `/rights/germany/`, `/rights/denmark/`, `/blog/repair-it-or-replace-it/`. Read the directive's Annex II before naming products.
12. **Has something you own been recalled? How to check** — where recalls are published (US, UK, EU), why the model and serial number are what you need, what a recall gives you that a warranty does not · *"how to check if a product is recalled"* · organizing · Source: GOV.UK: Product safety alerts, reports and recalls (`https://www.gov.uk/product-safety-alerts-reports-recalls`), EU Safety Gate (`https://ec.europa.eu/safety-gate-alerts/screen/webReport`), US CPSC recalls (`https://www.cpsc.gov/Recalls` returned 403 to curl from the spark on 2026-12-12; cite it only if your check passes) · Links: `/blog/do-you-need-to-register-a-product/`, `/blog/how-to-build-a-home-inventory/`
13. **Buying a washing machine or fridge: read the warranty before you choose** — whole-unit vs parts-only years, motor and compressor cover, labour vs parts, registration conditions; the questions to ask in the shop · *"washing machine warranty what to look for"* · buying-guides · Season: March–May (spring appliance buying) · Source: Bosch Home Appliances US warranty, LG UK warranty (both read for the guide pages on 2026-12-11) · Links: `/warranty/bosch/`, `/warranty/lg/`, `/warranty/samsung/`, `/blog/how-long-is-the-warranty-on-common-things/`, `/blog/which-brands-actually-last/`. Do not repeat the duration table of *how-long-is-the-warranty-on-common-things*; this is the at-the-shop checklist.
14. **What a barbecue grill warranty actually covers** — long headline years that apply to single parts, rust-through vs surface rust, paint, the assembly-and-use conditions, keeping the manual's warranty page · *"grill warranty rust"* · warranty-tips · Season: April–June · Source: Weber owner's manuals, Limited Warranty sections (read for the guide page on 2026-12-11) · Links: `/warranty/weber/`, `/blog/warranty-gotchas-fine-print/`
15. **Moving house: the warranties, manuals and receipts to hand over or take** — appliances that stay with the house and whether their cover transfers, what to ask the seller for, updating your inventory and insurer · *"do appliance warranties transfer with the house"* · organizing · Season: May–August · Source: 15 U.S.C. § 2303: Full and limited warranties *(vetted)* (full vs limited warranties and later owners, US), Insurance Information Institute *(vetted)* · Links: `/tools/warranty-log/`, `/warranty/bosch/`, `/warranty/weber/`, `/blog/how-to-build-a-home-inventory/`
16. **Does a warranty work abroad? Buying on holiday or from another country** — maker warranties limited to the country or region of purchase, the EU legal guarantee across EU countries, grey imports and marketplace sellers · *"is warranty valid in another country"* · warranty-tips · Season: June–August (travel) · Source: European Commission: Guarantees and returns *(vetted)*, Apple: Warranty and legal terms *(vetted)*, the Nintendo US/Canada warranty page (valid only in the US and Canada, per the guide page) · Links: `/warranty/nintendo/`, `/warranty/apple/`, `/rights/eu/`, `/rights/us/`
17. **Keeping warranties and receipts for a small business** — asset records without accounting software · *"track business equipment warranties"* · organizing · Source: IRS: What kind of records should I keep *(vetted)* · Links: `/tools/warranty-log/`, `/blog/how-to-organise-receipts/`. Business purchases can fall outside consumer law; say so.
18. **A student laptop: the warranty, accident and theft checklist for term time** — what the maker's warranty covers, accident plans vs home insurance away from home, the serial number you need if it is stolen · *"laptop for college warranty or insurance"* · buying-guides · Season: July–September (back to school) · Source: Apple: Warranty and legal terms *(vetted)*, Insurance Information Institute *(vetted)* · Links: `/warranty/apple/`, `/blog/is-applecare-worth-it/`, `/blog/what-your-warranty-actually-covers/`. Keep it brand-neutral; *is-applecare-worth-it* already has the AppleCare angle.
19. **Black Friday: check the warranty and the seller before you buy** — who the seller really is on a marketplace (your statutory rights are against them), the warranty on a deal-only model, the protection plan at checkout, which receipt to keep · *"black friday warranty marketplace seller"* · buying-guides · Season: 15 Oct–25 Nov · Source: Magnuson-Moss Warranty Act (15 U.S.C. ch. 50) *(vetted)*, European Commission: Guarantees and returns *(vetted)*, GOV.UK: Accepting returns and giving refunds *(vetted)* · Links: `/rights/eu/`, `/rights/uk/`, `/rights/us/`, `/tools/warranty-checker/`, `/blog/is-an-extended-warranty-worth-it/`

**Already written** (from the earlier bank; never write these angles again):
~~How to keep track of warranties without a drawer full of receipts~~ *(covered: how-to-keep-track-of-warranties)* ·
~~Is an extended warranty worth it?~~ *(covered: is-an-extended-warranty-worth-it)* ·
~~How to make a warranty claim (and what to do when it's refused)~~ *(covered: how-to-make-a-warranty-claim)* ·
~~What counts as proof of purchase~~ *(covered: what-counts-as-proof-of-purchase)* ·
~~How long is the warranty on \[common things]~~ *(covered: how-long-is-the-warranty-on-common-things)* ·
~~Your consumer rights when something breaks~~ *(covered: consumer-rights-when-something-breaks)* ·
~~Repair it or replace it?~~ *(covered: repair-it-or-replace-it)* ·
~~How to organise receipts so you can actually find them~~ *(covered: how-to-organise-receipts)* ·
~~Do you have to register a product to get the warranty?~~ *(covered: do-you-need-to-register-a-product)* ·
~~AppleCare and phone/laptop warranties~~ *(covered: is-applecare-worth-it)* ·
~~How to build a home inventory~~ *(covered: how-to-build-a-home-inventory)* ·
~~Warranty gotchas: the fine print that voids your cover~~ *(covered: warranty-gotchas-fine-print)* ·
~~Which brands actually last~~ *(covered: which-brands-actually-last)*.
Posts written outside the bank count too: *gift-receipts-and-holiday-return-windows*,
*what-your-warranty-actually-covers*, and the comparisons *best-warranty-tracker-apps*,
*apple-notes-vs-warranty-app*, *wrnty-vs-warranly* and *wrnty-vs-warranty-keeper*.

If every open entry is covered or out of season, write a sharper, fresher take on the
strongest theme in the Reddit digest from a new angle, and note in your report that
the bank needs refreshing. Also say so in the report when four or fewer open entries
are left. Never repeat an existing post's angle.

---

## 2. Voice, tone, and the subtle-nudge rule (this is the important part)

Every post must read like it was written by someone who has actually fought a
warranty claim and wants to save you the wasted money — **not like marketing.** The
bar: a skeptical person on Reddit should upvote it and never feel sold to.

**The nudge budget — hold this line:**

- The article must be **100% valuable and complete on its own.** If you deleted
  every mention of wrnty, it would still be a great standalone article.
- Mention wrnty **exactly once in the body — twice at the very most** — and only
  where it is the genuinely natural tool for the job, never shoehorned. Zero
  mentions is a miss (the build rejects it); three-plus is salesy (the build
  rejects that too). One honest sentence, at the point where the reader is doing
  the exact thing the app helps with (recording a purchase, finding a receipt,
  remembering an expiry date), is the target. The App Store call-to-action block is
  added automatically below every post, so do not write one.
- Frame the app as *one way* to do the thing, alongside the manual way. Say plainly
  that a note, a spreadsheet, a labelled folder or a photo in your camera roll will
  also work — then note what a dedicated tracker saves. Respect their intelligence.
- Lead with the free, generic advice. Earn the mention.
- **Banned:** hype words ("revolutionary", "game-changer", "must-have", "ultimate",
  "supercharge"), fake urgency, "download now!", exclamation-mark selling, review-
  style praise of the app, or implying the reader is irresponsible without it.
- The **gold-standard reference** is `posts/repair-it-or-replace-it.md` — its tone
  is exactly right (honest, specific, no pressure, one mention framed as "one way").
  Copy its tone, not its feature wording: feature claims come only from §0 and §3.
  To save context, skim only the top:
  `sed -n '/^---$/,/^---$/!p' posts/repair-it-or-replace-it.md | head -30`.

**The brand is always lowercase `wrnty`** — even at the start of a sentence. Never
write "Wrnty". If a sentence would start with it, reword so it does not (e.g. "This
is exactly what wrnty does…" rather than "Wrnty does…").

**Style:** concrete over abstract, real examples over platitudes, short paragraphs,
plain language, occasional dry wit. Second person ("you"). No filler intro — open
with the reader's actual problem, ideally in the phrasing the Reddit digest gave
you. Never write "In today's fast-paced world".

**Never talk down to the reader** for having lost a receipt or missed a claim. They
know. Meet them where they are and make the next hour better.

---

## 3. Factual accuracy (non-negotiable)

This site's credibility is the whole point, and the two worst failure modes are
**inventing statistics** and **stating one country's consumer law as if it were
universal.** You are running on a local model with no reliable way to verify a
number, so:

- **DEFAULT TO QUALITATIVE. Do not put invented statistics in the post.** No "X% of
  warranties go unclaimed", no "the average household loses £500 a year". Make the
  point in words ("a lot of valid cover goes unused simply because nobody remembers
  the date").
- **Consumer law is not universal — this is the big one.** Statutory rights differ
  by country: the EU has a minimum two-year right to a remedy for faulty goods; the
  UK has the Consumer Rights Act (with its own time limits); the US has the
  Magnuson–Moss Warranty Act plus state-by-state rules and no general federal
  minimum warranty. **Never state a specific right, time limit or process as if it
  applied everywhere.** Say what is broadly true, name the idea (e.g. "in many
  countries you have a separate statutory right against the seller, on top of any
  manufacturer warranty"), and tell the reader to check the rules where they live.
  When in doubt, hedge.
- **This is not legal advice.** You can explain how warranties and consumer rights
  generally work; you cannot tell a reader they are definitely entitled to a
  specific remedy in their specific dispute. Point them to the retailer, the
  manufacturer's terms, or their local consumer body for the specifics.
- **NEVER write a URL you have not confirmed.** In the body, only link to (a) pages
  inside this site (`/blog/<slug>/`, confirmed to exist in `posts/`) and (b) the App
  Store link in §0. Do not invent external links, brand support pages or statutes.
- **The `sources:` block is the one place external URLs belong, and it is required.**
  Pick from the vetted list below — these have been checked and resolve. Choose the
  two to four that genuinely underpin the claims the post makes; do not attach all of
  them to every post, and do not cite a source the post does not actually rely on.
  Copy the title as written here: it uses a colon, not a dash, because the job's
  `blog_lint.py` rejects an em dash anywhere in the post, front matter included.

  | Source | URL |
  | --- | --- |
  | Magnuson-Moss Warranty Act (15 U.S.C. ch. 50) | `https://www.law.cornell.edu/uscode/text/15/chapter-50` |
  | 15 U.S.C. § 2302: Rules governing contents of warranties (tie-in ban, "void if removed") | `https://www.law.cornell.edu/uscode/text/15/2302` |
  | 15 U.S.C. § 2303: Full and limited warranties | `https://www.law.cornell.edu/uscode/text/15/2303` |
  | 15 U.S.C. § 2306: Service contracts | `https://www.law.cornell.edu/uscode/text/15/2306` |
  | 15 U.S.C. § 2308: Implied warranties | `https://www.law.cornell.edu/uscode/text/15/2308` |
  | 16 CFR 700.10: Prohibited tying (FTC rule) | `https://www.law.cornell.edu/cfr/text/16/700.10` |
  | 16 CFR Part 701: Disclosure of written warranty terms (FTC rule) | `https://www.law.cornell.edu/cfr/text/16/part-701` |
  | USAGov: Complaints about a company's products or services | `https://www.usa.gov/company-product-service-complaints` |
  | USAGov: State consumer protection offices | `https://www.usa.gov/state-consumer` |
  | European Commission: Guarantees and returns (Your Europe) | `https://europa.eu/youreurope/citizens/consumers/shopping/guarantees-returns/index_en.htm` |
  | Directive (EU) 2019/771 on the sale of goods | `https://eur-lex.europa.eu/eli/dir/2019/771/oj` |
  | Consumer Rights Act 2015 (UK legislation) | `https://www.legislation.gov.uk/ukpga/2015/15/contents` |
  | GOV.UK: Accepting returns and giving refunds | `https://www.gov.uk/accepting-returns-and-giving-refunds` |
  | Apple: Warranty and legal terms | `https://www.apple.com/legal/warranty/` |
  | Apple: AppleCare+ terms of service | `https://www.apple.com/legal/sales-support/applecare/applecareplus/` |
  | Apple: Product support and coverage plans | `https://www.apple.com/support/products/` |
  | Insurance Information Institute: How to create a home inventory | `https://www.iii.org/article/how-to-create-a-home-inventory` |
  | IRS: What kind of records should I keep | `https://www.irs.gov/businesses/small-businesses-self-employed/what-kind-of-records-should-i-keep` |

  **Do not cite ftc.gov or consumer.ftc.gov.** Every FTC URL returns 404 from the
  spark (checked 2026-12-21, homepages too), so a claim built on it cannot be checked
  here. For US warranty law use the statute and the FTC's rules above (Cornell LII
  copies, which load), and USAGov for the practical steps. The eCFR (ecfr.gov) returns
  200 but serves a "Request Access" page: use the Cornell CFR copy instead. Older posts
  that already link the FTC stay as they are; the links work for readers.

  To use a source that is **not** on this list, you must first confirm it yourself:
  ```
  curl -sIL -o /dev/null -w "%{http_code}\n" -A "Mozilla/5.0" "<url>"
  ```
  Only use it if that prints `200` (or `202`). If it does not, pick from the list
  instead. A citation that 404s damages the credibility it was meant to build.
  Citing a source does **not** license you to state its jurisdiction's rules as
  universal — the hedging rule above still applies in full.
- **Do not name specific brands' warranty terms as fact** unless it is common
  knowledge stated generically (e.g. "phones often carry a one-year manufacturer
  warranty"). Do not quote a named company's exact policy, price or claim process —
  they change and you cannot verify them.
- **Don't assume a currency or country in examples.** The reader could be anywhere.
  Avoid `£`/`$`/`€` figures stated as if universal — say "a cheap item" or "an
  expensive one", or make clear a figure is only illustrative. (This pairs with the
  consumer-law rule above: the audience is international.)
- Do not misrepresent what wrnty does (see §0). In particular: expiry
  **reminders are free**; choosing when each reminder arrives, **iCloud sync and
  PDF export are Premium**; the free tier tracks up to two items; it is an
  **iPhone** app (never "iPhone and iPad");
  the app does **not** read or auto-fill a receipt's contents. Write about the
  *habit* of recording a purchase; do not imply the app captures it automatically.

**Self-check before committing:** re-read the draft and delete any number that looks
like a research finding, any country-specific legal claim stated as universal, and
any brand policy you cannot verify. When in doubt, cut it — a purely qualitative,
hedged post is always safer than a confidently wrong one.

---

## 4. Structure & length

- **1,300–1,900 words.** Complete and skimmable, not padded. The 1,300 floor is the
  target even for a reference or list post — the build's 700-word minimum is a hard
  floor to fail on, not the goal. If a draft lands under 1,300, add genuinely useful
  detail (an example, an edge case, a "how to use this"), not filler.
- **No `# ` heading in the body** — the template renders the H1 from `title`.
  Use `## ` for sections, `### ` where useful.
- **Phrase section headings as questions wherever it is natural** — "What does a
  warranty not cover?" rather than "What a warranty does not cover". This is what
  wins People Also Ask placements and paragraph snippets, and it should echo the
  wording of the `faq:` questions. Do not force it on headings that are genuinely
  labels (a category name, a numbered step); roughly half the `##` headings in a
  typical post should end in a question mark.
- **Never use `## Keep reading`, `## FAQ` or `## Common questions` as a body
  heading** — the template already renders sections with those names, and a
  duplicate leaves two identical H2s on the page. Use `## Related reading` instead.
- **Reach for a table** whenever the content is genuinely comparative or a
  reference — durations by category, covered vs not covered, option A vs option B.
  Search engines lift tables wholesale as table snippets, and a reference post
  written as prose throws that away. One good table beats three more paragraphs.
- Open with the reader's real problem. Get to the first useful thing fast.
- Short lists, the occasional bold lead-in, at least one concrete worked example
  (a scenario, a before/after, a specific way to handle a claim call).
- Link to **2–3 existing posts** inline where genuinely relevant, using
  `/blog/<slug>/`. Check each slug exists in `posts/` — the build fails on a bad
  one, **and it also fails if the body has no inline link to another post at all**
  (the auto "Keep reading" cards do not count). At least one inline sibling link is
  required; two or three is better. **If you refer to another post in prose** ("our
  post on…", "the guide above"), it must be an actual `[text](/blog/<slug>/)` link —
  a description with no link is a wasted, missed link. A "sibling link" means a
  `/blog/<slug>/` link to another post — a link to the homepage `/` does NOT count
  toward the two or three, and the one natural wrnty mention does not need to be a link.
- **2–3 images** total: the cover (always) plus one or two inline photos at logical
  section breaks (see §6).
- A `faq:` block of **4–6** questions in the frontmatter. These render as an FAQ
  section and as FAQPage schema, which is how the post gets picked up as an answer
  by Google and by AI search. Use real queries a shopper would type; answer each in
  2–4 sentences, self-contained, no sales pitch. **Do not put the `"` character
  inside a question or answer** — the whole value is a double-quoted YAML string,
  and inner double-quotes render with missing spaces. Use single quotes 'like this',
  or just rephrase. The build rejects a straight `"` in the FAQ. Ordinary apostrophes
  in contractions (don't, won't, you're) are completely fine and expected — only the
  double-quote `"` is banned. Never mangle a contraction (e.g. `won' 't`) to dodge it.
- End with a short, honest wrap-up. Do not write a call to action — the template
  adds one.

**Markdown support is deliberately limited** to: `##`/`###`, paragraphs, `-` and
`1.` lists, `> ` blockquote, `---`, `**bold**`, `*italic*`, `` `code` ``,
`[text](url)`, pipe tables, and standalone
`![alt](/images/blog/slug-1.png "optional caption")`.
Raw HTML and footnotes are not supported and will fail the build.

**Pipe tables** need a header row and a separator row, and every row must have the
same number of cells. `:---`, `:---:` and `---:` set column alignment:

```markdown
| Category | Typical warranty | Worth knowing |
| --- | --- | --- |
| Phones | 1 year | Battery treated as a consumable |
| Laptops | 1–3 years | Business models often get 2–3 |
```

Wide tables scroll inside their own box, so they never break the page on a phone.

---

## 5. Frontmatter schema (must validate — `tools/build.py` is the contract)

Create `posts/<slug>.md` where `<slug>` is lowercase-kebab and matches the URL you
want. Emit YAML frontmatter with these fields:

```yaml
---
title: "..."            # H1. ≤ 70 chars, includes the search phrase, sentence case
metaTitle: "..."        # the <title>; defaults to "<title> | wrnty". MUST be ≤ 62 chars,
                        # so set it explicitly whenever `title` is longer than ~53
description: "..."      # meta description. ≤ 160 chars, includes the phrase
ogDescription: "..."    # optional, for link previews; defaults to description
lede: "..."             # 1–2 sentences under the H1. Concrete, no fluff
answer: >               # REQUIRED. 40–70 words, no straight double-quotes.
  The standalone direct answer to the question in the title, rendered in a box
  under the H1. It must make sense lifted out of the page entirely, because that
  is exactly what a featured snippet does with it. Answer the question in the
  first sentence; do not warm up to it.
excerpt: "..."          # ≤ 220 chars, the blog-index card text
teaserExcerpt: "..."    # optional shorter card text for the homepage; defaults to lede
tag: organizing         # exactly one of: warranty-tips | organizing | buying-guides
date: 2026-07-30        # today's date, YYYY-MM-DD
modified: 2026-08-27    # optional; only when materially revising an existing post
keywords: "a, b, c"     # 4–6 comma-separated terms for the Article schema
summary: >
  2–3 sentences describing the post for llms.txt and llms-full.txt — what it
  argues and what the reader gets. Written for a machine, not as marketing.
  Describe the article's CONTENT only — never mention wrnty, the "nudge", the
  mention count, or anything about the writing process; this text is published verbatim.
coverAlt: "..."         # REQUIRED. Describes the cover photograph. It is also the
                        # alt text on the blog-index card, so it can never be empty
hero: true              # show the cover at the top of the article. Prefer true
related: [slug-a, slug-b]   # 2 existing slugs for the "Keep reading" cards
sources:                # REQUIRED, at least one. Primary sources only — a regulator,
  - title: "..."        # a statute, or a manufacturer's own warranty page. Never our
    url: https://...    # own site. Rendered as "Where this comes from" and emitted
  - title: "..."        # as schema.org `citation`.
    url: https://...
howtoName: "..."        # optional; required if `howto:` is present
howto:                  # optional. Only for genuinely step-by-step posts — emits
  - name: "..."         # HowTo schema. Steps must match the article's real structure.
    text: "..."
faq:
  - question: "..."
    answer: "..."
  - question: "..."
    answer: "..."
---
```

Rules the build enforces, so get them right the first time:
- `title` ≤ 70 chars, the rendered `<title>` ≤ 62, `description` ≤ 160, `excerpt` ≤ 220.
  **Count the characters.** The `<title>` is `metaTitle`, or `"<title> | wrnty"` when
  `metaTitle` is absent — so a 60-char `title` needs its own shorter `metaTitle`.
- `answer` must be 40–70 words and contain no straight double-quote characters.
- `sources` must have at least one entry, each an `https://` URL that is not on our
  own domain. **Fetch every URL before you commit and confirm it returns 200** — a
  citation that 404s is worse than no citation.
- `tag` must be exactly one of these three — pick by what the post is really about,
  not by a keyword it happens to contain:
    - `warranty-tips` — how warranties and consumer rights work: durations, making a
      claim, proof of purchase, what's covered, statutory rights.
    - `organizing` — keeping track of what you own: receipts, records, systems, habits.
    - `buying-guides` — decisions before or at purchase: is a protection plan worth
      it, which brands last, what to buy.
  Do not invent a new tag.
- `related` slugs must exist in `posts/`, and must not include this post.
- Every internal `/blog/<slug>/` link in the body must exist.
- The cover image must exist **as its optimised derivatives** before the build passes:
  `images/blog/<slug>.webp` (on-page) and `images/blog/<slug>-og.jpg` (og:image).
  Generate the PNG, then run `python3 tools/optimise-images.py`, which writes both and
  deletes the PNG. Never ship the PNG: these are photographs, and PNG makes them
  ~700KB each against ~25KB as WebP, on the image the page marks fetchpriority=high.
- Minimum 700 words (you are aiming for far more than that).
- Exactly one wrnty mention in the body (two at most); the build rejects zero or 3+.

---

## 6. Images (ComfyUI)

The cover and any inline photos are generated on the co-resident ComfyUI with
`comfy-gen` — the same tool the sister sites use. No compositing step: the
photograph *is* the cover, and the title is rendered by the page, not burned in.

**1. The cover.** `comfy-gen` prints the path of the finished PNG (~30–90s):

```
comfy-gen --prompt "DESCRIPTION" --width 1200 --height 630 --prefix wrnty
```

Write a **real photographic scene**, in prose, describing light and lens — not a
tag soup. Fitting scenes for this blog: a kitchen with a washing machine or fridge;
someone photographing a paper receipt on a table; a drawer of manuals and warranty
cards; a laptop or phone on a desk beside its box; a home office; hands holding a
phone showing a receipt; a repair bench; moving boxes in a hallway. **No text, no
logos, no UI screenshots, no app mock-ups, no cartoon style, no "AI" gloss.** Do not
put the words "photorealistic, 8k, masterpiece" in the prompt — the tool handles
realism itself and those words make it worse. Vary the scene from previous posts.

Then copy it into place — the cover for `<slug>` must live at exactly
`images/blog/<slug>.png` (build.py checks this):

```
cp /comfyui/output/wrnty_00001_.png images/blog/<slug>.png
```

(ComfyUI rounds dimensions to a multiple of 16, so you get ~1200×624 — that is
fine, the 1200×630 declared in the template is only a hint.)

**2. Inline photos (one or two).** Same pattern, into `<slug>-1.png`, `<slug>-2.png`:

```
comfy-gen --prompt "ANOTHER SCENE" --width 1200 --height 700 --prefix wrnty
cp /comfyui/output/wrnty_00002_.png images/blog/<slug>-1.png
```

Reference each in the body **on its own line, with the path in parentheses**:
`![meaningful alt text](/images/blog/<slug>-1.png)`.

**The syntax is exact and the build will NOT catch a mistake here** — it silently
renders as text on the live page. It MUST start with `!`, then `[alt]`, then
`(/path)`. These are all WRONG and will ship a broken page:

- `[/images/blog/<slug>-1.png]`  ← a bracketed path, no `!`, no alt — renders as literal text
- `![alt]`                        ← no path (this one the build does reject)
- `(/images/blog/<slug>-1.png)`   ← no `![alt]`

**Every inline image you generate MUST be referenced this way.** If you run
`comfy-gen` and produce `<slug>-1.png` but never reference it (or reference it with
the wrong syntax), the photo ships orphaned and the post has no inline image at all
— the build passes without warning you. After building, confirm your `![...]` lines
survived: `grep -n '!\[' posts/<slug>.md` should show one line per image you made.

Alt text describes the photograph for someone who cannot see it — not the article.
**`comfy-gen` very often produces a DIFFERENT scene than you asked for** — the wrong
device (you asked for a laptop, it drew a phone), extra objects, and garbled text on
any screen or paper. So **write the alt text to match the IMAGE, not your prompt.**
Ask yourself literally "what is in this photo?" and describe only that, in general
terms: "paper receipts on a wooden desk", "a phone and some documents on a table".
Never describe a screen's contents ("showing a digital receipt", "an email on the
screen") — the text is gibberish and you cannot see it anyway. To reduce the garble,
write cover/inline prompts that keep any phone or laptop switched off, angled away,
or well out of focus, and lean on paper, boxes, hands and desks instead of screens.

**The cover is a ComfyUI photo — `tools/make-cover.py` is ONLY the fallback below.**
There is no `make-og-image.py` in this repo and no compositing step: never run
`make-cover.py` on a ComfyUI photo, and never burn the title into the image.

**If ComfyUI is unavailable:** retry once. If it still fails, generate a branded
cover card instead so the build passes, and skip the inline images:

```
python3 tools/make-cover.py <slug> "<Title>" <tag>
```

That writes `images/blog/<slug>.png` (a green/teal title card — no photo needed).
Then run `tools/optimise-images.py` as usual (§7). Note the fallback in your report.
Never block the post on an image.

---

## 7. Build and publish — REDIRECT NOISY OUTPUT TO FILES

The model context is small. Never let long command output stream into the
conversation; redirect it and read only a short tail, and only on failure.

1. Optimise the images first — the build refuses to run on raw PNGs, because a
   ~700KB PNG cover is the LCP element on the finished page:
   ```
   python3 tools/optimise-images.py
   ```
   This writes `<slug>.webp` and `<slug>-og.jpg` for the cover, `<slug>-N.webp` for
   each inline photo, and deletes the source PNGs.
2. Validate — this is the equivalent of a compile, and it catches every
   schema mistake above:
   ```
   python3 tools/build.py --check
   ```
3. Fix anything it reports, then build for real:
   ```
   python3 tools/build.py > /tmp/wrnty-build.log 2>&1 && tail -3 /tmp/wrnty-build.log || tail -30 /tmp/wrnty-build.log
   ```
   It must print `BUILD OK`. The build regenerates the post page, the blog index,
   the homepage teaser, `feed.xml`, `sitemap.xml`, `llms.txt` and `llms-full.txt` —
   **never hand-edit those files**, your edits will be overwritten.
4. Commit only the post, its images and the regenerated files. Run `git status`
   first; delete any scratch files you created. Then stage deliberately:
   ```
   git add posts/ images/blog/ blog/ index.html feed.xml sitemap.xml llms.txt llms-full.txt
   git commit -m "Blog: <title>"
   ```
   (Avoid `git add -A`.)
5. Push: `git push origin main 2>&1 | tail -5` — GitHub Pages deploys from `main`,
   and the IndexNow workflow submits the new URL automatically after the deploy.

Same discipline everywhere: pipe anything potentially verbose through a file or
`tail`. Read files with `head`/`grep`, never dump a whole large file into context.

---

## Site-specific review checks

Run these in the review pass before `git commit`, on top of the generic checks. Each
one is a mistake this blog is specially prone to, and the build catches none of them.

1. **Every legal right names its jurisdiction.** Each statutory right, time limit or
   process (EU two-year remedy, UK Consumer Rights Act, US Magnuson–Moss) says where
   it applies, and the post tells the reader to check the rules where they live.
   Check the FAQ answers and `answer` too — they are read without the body.
2. **Not legal advice.** Nothing tells the reader they are definitely entitled to a
   remedy in their own dispute; the specifics go to the retailer, the manufacturer's
   terms or the local consumer body.
3. **No brand policy as fact.** No named company's exact warranty length, price,
   claim process or AppleCare terms, unless stated generically ("phones often carry a
   one-year manufacturer warranty").
4. **No universal currency figures.** No `£`/`$`/`€` amount that reads as everyone's
   price; figures are labelled illustrative or written around.
5. **Premium is labelled, and the app does not read receipts.** Any mention of
   iCloud sync, PDF export or choosing when a reminder arrives says they are
   Premium; expiry reminders themselves are free; the free tier is two
   items; nothing implies wrnty reads or auto-fills a receipt. Brand is lowercase
   `wrnty` everywhere, including at the start of a sentence.
6. **Sources are vetted.** Every `sources:` URL is in the §3 table
   (`grep -c '<url>' prompt.md` prints at least `1`) or was checked with the `curl`
   command there and returned `200`/`202`.
7. **Inline images survived.** `grep -n '!\[' posts/<slug>.md` shows one
   `![alt](/images/blog/<slug>-N.png)` line per inline photo you generated, with the
   exact syntax from §6 (the build does not catch a bracketed path). Each alt text
   describes what is actually in the photo, not the prompt, and never a screen's
   contents.

---

## 7b. Writing in another language (`posts/<code>/`)

The site has a landing page in every language the app ships in (`/de/`, `/fr/`, `/pt-br/`,
`/ja/`, `/zh-hans/` … — the codes are the rows of `TABLE` in `tools/i18n.py`). Only German
has posts so far (`/de/blog/`). Each language's copy and UI strings live in
`content/landing/<code>.json`; English stays the default.

**When.** A normal run writes **English**. Write in another language only when the run is
explicitly asked to (the job prompt or an issue says the language, or `lang=<code>`). The
owner turns on a regular cadence for a language by editing this paragraph.

**How it differs from an English post:**

- **File:** `posts/<code>/<slug>.md`, slug in lowercase ASCII (transliterate: `kassenbon-verloren`,
  `garantie-ou-garantie-legale`; for non-Latin scripts a short ASCII rendering of the main
  search phrase). Slugs must be unique across *all* languages, because covers share
  `images/blog/`. The URL becomes `/<code>/blog/<slug>/`.
- **Written for that country, not translated.** Never translate an English post. A post in
  another language is written for that country's law and shopping (its receipt, its
  retailers, its consumer bodies). Do not port US-specific posts (AppleCare US terms, US state
  law). A language spoken in several countries (es, pt, ar, zh …) names the country it covers
  and says the others differ. Only if a post genuinely is the same article as an English one,
  set `translationOf: <english-slug>` — that alone adds hreflang between the two.
- **Law.** Cite the statute by its local reference and link the official legal text of that
  country (e.g. gesetze-im-internet.de, Légifrance, BOE, retsinformation.dk) in `sources:`,
  plus the national consumer authority or consumer organisation where it explains the point.
  Fetch every source and read the provision before you rely on it — laws change (e.g. the
  German 12-month extension after a repair, § 475e Abs. 5 BGB, applies only to contracts from
  31 July 2026). Say which country's law the post describes. Not legal advice.
- **Language.** Native, idiomatic, the register of the language's landing page (formal *Sie /
  vous / usted* where the content file uses it), the language's typography (quotes, spacing,
  dates as in `content/landing/<code>.json` `date.pattern`). Amounts only as clearly
  illustrative examples.
- **Words for the app.** Use the terms the landing page and the app use for warranty, receipt,
  expiry and Premium (`content/landing/<code>.json`); check `llms-full.txt` for the current app
  facts rather than translating feature names yourself.
- **Links.** Sibling links point at `/<code>/blog/<slug>/`; linking an English post is allowed
  but does not replace a sibling link when one exists.
- **Frontmatter** is the same schema (§5), in the post's language, except `summary:`, which
  stays English (it feeds `llms.txt`). `tag:` uses the same three keys; the page shows the
  language's label for them. The `answer:` word count is the same 40–70.
- **A language's first post** also switches on its blog: the build then needs, in
  `content/landing/<code>.json`, `landing.blog` (the teaser section), `blog_index` (the
  `/<code>/blog/` page) and `llms` (heading + intros), and a `## <Language>` heading in
  `llms.txt` and `llms-full.txt`. The build names whatever is missing. Copy the shape from
  `de.json`.
- **RTL** languages (ar, he, ur) get `dir="rtl"` automatically; write arrows the reading way.
- **Word count:** the build counts words by spaces, so Japanese, Chinese and Thai posts need the
  build's script-aware count first (phase 2 of #32) — do not write in those languages until it
  is in place.
- **Build** is unchanged: `tools/build.py` renders the post, `/<code>/blog/`, the teaser on
  `/<code>/`, `<code>/feed.xml`, the sitemap and the llms sections. Stage `posts/<code>/
  <code>/ content/landing/` in addition to the usual paths.

---

## 8. Final report (your last message)

Report concisely:
- The new post: title, slug, primary search phrase, word count, tag.
- Where the topic came from: the Reddit theme and, ideally, one verbatim title that
  convinced you — or, if the tool failed, which topic-bank entry you used and why.
- Confirmation that `tools/build.py` printed `BUILD OK` and the push to `main` succeeded.
- Which images were generated (cover + inline), or that you fell back to the branded
  card.
- Confirmation of the factual-accuracy self-check (§3): no invented statistics, no
  country-specific law stated as universal, no unverified external URLs or brand
  policies.
- Anything worth a human glance — e.g. "the topic bank is running low", "Reddit was
  blocked two runs in a row".
- Traffic check: after the deploy is green, run
  `python3 /opt/data/profiles/blogger/scripts/umami_post_views.py
  fbcd006e-5e3c-456b-ad83-5a495a84c308 /blog/<slug>/ 12` and report the number
  as a **traffic line** (0 in the first hours is normal — real traffic and
  indexing take time; never fail or retry a publish because of it, the
  publish proof is the deploy + the HTTP 200).
- Search line: `python3 /opt/data/profiles/blogger/scripts/gsc.py page-views
  https://wrnty.12f.dk/ /blog/<slug>/ 14` and report its output (e.g.
  `GSC_SEARCH 12 impressions, 2 clicks, position 5.3`). Google indexes new posts
  over days, so `0 impressions … no position yet` is normal for a fresh post —
  never fail a publish on it; the publish proof is the deploy + the HTTP 200.

If, and only if, the digest and the topic bank leave no real topic, do not publish
and do not reply `[SILENT]`: start the report with `NO TOPIC:` and name what you
checked, so the owner hears about it. A run that publishes nothing must say so,
because a silent week looks exactly like a healthy one (#25).
