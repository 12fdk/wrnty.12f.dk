#!/usr/bin/env python3
"""store-assets.py — localized screenshots and App Store badges for the language pages.

    python3 tools/store-assets.py fr-FR ja ar-SA        # screenshots for these App Store locales
    python3 tools/store-assets.py --all                  # every locale the live version has
    python3 tools/store-assets.py --badge fr ja zh-hans  # Apple's localized badges

Screenshots. The app repo (12fdk/wrnty) keeps only the screenshot *strings*, so the
images come from the live App Store version (`asc screenshots download`, asc must be
logged in). Those are framed marketing images; this cuts the raw app screen back out
with the geometry in the app repo's fastlane/frame_screenshots.sh — canvas 1406x3172
(a 1406x2822 frame below a 350px title band), the 1206x2622 screen at (100, 100)
inside the frame, the canvas resized to fit 1320x2868 and centred — removes what the
device frame leaves in the rounded corners and the Dynamic Island (the site's CSS
.phone draws its own frame), and saves 640px WebP to images/screenshots/<locale>/.

Badges. Apple's localized "Download on the App Store" badges, from Apple's marketing
tools, saved as images/app-store-badge-<code>.svg (the code is the site's language
code, mapped to Apple's badge locale below). A language Apple has no badge for keeps
the English one: set its badge to None in tools/i18n.py TABLE.

Needs Pillow and numpy (uv run --with pillow --with numpy python3 tools/store-assets.py …).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP_ID = "6747742961"

# The store screenshot file names (NN_<id>_<n>-MainList_framed.png; the number differs
# per locale, so match on the screen name) → the site names.
NAMES = {"MainList": "01-list", "Notification": "04-reminder", "AddItem": "03-add",
         "PremiumUpgrade": "06-premium", "Widget": "07-widget", "ItemDetail": "02-detail",
         "Export": "05-export", "Privacy": "08-privacy"}

# Site language code → Apple's badge locale.
BADGE_LOCALE = {
    "de": "de-de", "fr": "fr-fr", "es": "es-es", "es-mx": "es-mx", "pt-br": "pt-br",
    "pt-pt": "pt-pt", "it": "it-it", "nl": "nl-nl", "da": "da-dk", "sv": "sv-se",
    "nb": "no-no", "fi": "fi-fi", "pl": "pl-pl", "cs": "cs-cz", "sk": "sk-sk", "sl": "sl-si",
    "hu": "hu-hu", "ro": "ro-ro", "bg": "bg-bg", "lt": "lt-lt", "el": "el-gr",
    "ca": "ca-es", "tr": "tr-tr", "ru": "ru-ru", "ar": "ar-ar", "he": "he-il", "th": "th-th",
    "vi": "vi-vn", "id": "id-id", "ms": "ms-my", "ja": "ja-jp", "ko": "ko-kr",
    "zh-hans": "zh-cn", "zh-hant": "zh-tw",
}
BADGE_URL = "https://toolbox.marketingtools.apple.com/api/badges/download-on-the-app-store/black/{}"


def crop_box():
    scale = min(1320 / 1406, 2868 / 3172)
    ox = (1320 - 1406 * scale) / 2
    oy = (2868 - 3172 * scale) / 2
    x0, y0 = ox + 100 * scale, oy + 450 * scale
    w, h = 1206 * scale, 2622 * scale
    pad = 1.5
    return (round(x0 + pad) + 1, round(y0 + pad), round(x0 + w - pad), round(y0 + h - pad))


def clean(im):
    """Remove the bezel left in the four rounded corners and the Dynamic Island."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    a = np.asarray(im).copy()
    H, W, _ = a.shape
    R = 104
    inside = Image.new("L", (W, H), 0)
    ImageDraw.Draw(inside).rounded_rectangle([0, 0, W - 1, H - 1], R, fill=255)
    m = np.asarray(inside) < 255
    for y in np.where(m.any(1))[0]:
        xs = np.where(m[y])[0]
        left, right = xs[xs < W // 2], xs[xs >= W // 2]
        if len(left):
            a[y, left] = a[y, left.max() + 3]
        if len(right):
            a[y, right] = a[y, right.min() - 3]
    L = np.asarray(Image.fromarray(a).convert("L")).astype(int)
    box_y, box_x = slice(10, 95), slice(190, 450)
    blob = np.zeros((H, W), bool)
    blob[box_y, box_x] = L[box_y, box_x] < 70
    blob = np.asarray(Image.fromarray((blob * 255).astype("uint8")).filter(ImageFilter.MaxFilter(9))) > 0
    for y in np.where(blob.any(1))[0]:
        xs = np.where(blob[y])[0]
        l, r = xs.min() - 2, xs.max() + 2
        cl, cr = a[y, l].astype(float), a[y, r].astype(float)
        for x in xs:
            t = (x - l) / (r - l)
            a[y, x] = (cl * (1 - t) + cr * t).astype("uint8")
    return Image.fromarray(a)


def asc_json(*args) -> dict:
    out = subprocess.run(["asc", *args, "--output", "json"], check=True,
                         capture_output=True, text=True).stdout
    return json.loads(out)


def screenshots(locales: list[str], all_locales: bool) -> int:
    from PIL import Image
    locs = asc_json("localizations", "list", "--app", APP_ID, "--paginate")["data"]
    by_locale = {x["attributes"]["locale"]: x["id"] for x in locs}
    if all_locales:
        locales = sorted(by_locale)
    box = crop_box()
    failed = 0
    for locale in locales:
        if locale not in by_locale:
            print(f"  {locale}: the live version has no such localization — use en-US", file=sys.stderr)
            failed += 1
            continue
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["asc", "screenshots", "download", "--version-localization",
                            by_locale[locale], "--output-dir", tmp, "--overwrite"],
                           check=True, capture_output=True)
            files = sorted(Path(tmp).glob("APP_IPHONE_67/*.png")) or sorted(Path(tmp).glob("*/*.png"))
            dst = ROOT / "images" / "screenshots" / locale
            dst.mkdir(parents=True, exist_ok=True)
            done = 0
            seen: set[str] = set()
            for f in files:
                key = next((k for k in NAMES if k in f.name), None)
                if key is None or key in seen:
                    continue
                im = Image.open(f).convert("RGB")
                if im.size != (1320, 2868):
                    print(f"  {locale}: {f.name} is {im.size}, not 1320x2868 — skipped", file=sys.stderr)
                    continue
                im = clean(im.crop(box).resize((640, 1391), Image.LANCZOS))
                im.save(dst / f"{NAMES[key]}.webp", "WEBP", quality=82, method=6)
                done += 1
                seen.add(key)
            print(f"  {locale}: {done} screenshot(s) → {dst.relative_to(ROOT)}/")
            if done < len(NAMES):
                failed += 1
    return 1 if failed else 0


def badges(codes: list[str]) -> int:
    failed = 0
    for code in codes:
        loc = BADGE_LOCALE.get(code)
        if not loc:
            print(f"  {code}: no Apple badge locale known", file=sys.stderr)
            failed += 1
            continue
        req = urllib.request.Request(BADGE_URL.format(loc), headers={"User-Agent": "wrnty-site"})
        with urllib.request.urlopen(req, timeout=30) as r:
            svg = r.read().decode("utf-8")
        title = svg.split("<title>")[1].split("</title>")[0] if "<title>" in svg else "?"
        if "US-UK" in title and code not in ("en",):
            print(f"  {code}: Apple returned the English badge ({title}) — set badge None "
                  f"in TABLE instead", file=sys.stderr)
            failed += 1
            continue
        out = ROOT / "images" / f"app-store-badge-{code}.svg"
        out.write_text(svg, encoding="utf-8")
        print(f"  {code}: {title} → {out.relative_to(ROOT)}")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("locales", nargs="*", help="App Store locales (fr-FR, ja …), or language codes with --badge")
    ap.add_argument("--all", action="store_true", help="screenshots for every locale of the live version")
    ap.add_argument("--badge", action="store_true", help="fetch localized badges for the given language codes")
    a = ap.parse_args()
    if a.badge:
        return badges(a.locales)
    if not a.locales and not a.all:
        ap.error("give App Store locales, or --all")
    return screenshots(a.locales, a.all)


if __name__ == "__main__":
    sys.exit(main())
