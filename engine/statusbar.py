"""Replaces the status bar of screenshots, whole files at a time: finds its height, clears it, draws a clean one.

Styles   ios          9:41, signal, wifi, battery, all solid with round ends: iOS 27
         ipad         9:41 (and a date), wifi, battery: iPadOS 27
         ios-old      thin arcs and an outlined battery: up to iOS 26
         ipad-old     the same for iPad: up to iPadOS 26
         android      time, signal, wifi, battery lying down: Android 16 QPR1 and 17 on a Pixel
         android-old  time, wifi and signal as wedges, battery standing: up to Android 16
         none         an empty bar

"ios" and "ipad" are drawn from measurements of Apple's own iOS 27 and iPadOS 27 screenshots: the numbers and their
sources are in references/status-bars.md. The shapes of "android" are those of the Android Open Source Project (branch
android17-release: SettingsLib's ic_mobile_4_4_bar and ic_wifi_3, SystemUI's BatteryFrame.kt), Apache License 2.0.
"""
import math
import re
from pathlib import Path

from PIL import Image, ImageDraw

from config import FONTS, fail
from images import S, _font, ink_on

STYLES = ("ios", "ipad", "ios-old", "ipad-old", "android", "android-old", "none")

WIFI = (  # 16.21 x 12
    "M12.659,7.45C13.199,6.91 13.149,6.01 12.479,5.64C11.179,4.92 9.689,4.51 8.109,4.51C6.529,4.51 5.029,4.92 3.739,5.64"
    "C3.069,6.01 3.019,6.91 3.559,7.45C3.999,7.89 4.699,7.94 5.259,7.66C6.119,7.24 7.089,7 8.109,7C9.129,7 10.099,7.24 10.959,7.66"
    "C11.519,7.94 12.219,7.89 12.659,7.45Z",
    "M15.85,4.26C16.36,3.75 16.34,2.91 15.76,2.49C13.61,0.93 10.97,0 8.11,0C5.25,0 2.61,0.92 0.46,2.49C-0.12,2.91 -0.14,3.75 0.37,4.26"
    "C0.84,4.73 1.59,4.75 2.13,4.37C3.83,3.19 5.89,2.5 8.11,2.5C10.33,2.5 12.39,3.19 14.09,4.37C14.63,4.75 15.38,4.73 15.85,4.26Z",
    "M8.109,12C8.938,12 9.609,11.328 9.609,10.5C9.609,9.672 8.938,9 8.109,9C7.281,9 6.609,9.672 6.609,10.5C6.609,11.328 7.281,12 8.109,12Z",
)


def _same(a, b, tolerance=10):
    return max(abs(x - y) for x, y in zip(a, b)) <= tolerance


def find_height(img):
    """Rows from the top to the first row of the app: past the bar's glyphs and the gap under them. None if unclear."""
    w = img.width
    limit = round(max(img.size) * .075)
    strip = img.crop((0, 0, w, limit)).convert("RGB")
    px = strip.load()
    bg = px[w // 2, 1]
    step = max(1, w // 700)
    busy = [any(not _same(px[x, y], bg) for x in range(0, w, step)) for y in range(limit)]
    if True not in busy:
        return None
    y = busy.index(True)
    # The time and the icons can end on different rows: the bar ends at the first gap of three plain rows.
    while y < limit and any(busy[y:y + 3]):
        y += 1
    if y >= limit:
        return None
    while y < limit and not busy[y]:
        y += 1
    return y - 1 if y < limit else limit


def _battery(d, right, y, u, ink, dim):
    def box(x0, y0, x1, y1, r, **kw):
        d.rounded_rectangle([round(v) for v in (x0, y0, x1, y1)], radius=r * u, **kw)
    box(right - 72 * u, y - 17 * u, right - 6 * u, y + 17 * u, 11, outline=dim, width=max(1, round(3 * u)))
    box(right - 67 * u, y - 12 * u, right - 11 * u, y + 12 * u, 7, fill=ink)
    box(right - 3 * u, y - 6 * u, right + u, y + 6 * u, 2, fill=dim)


def _wifi(d, x, y, u, ink, bg):
    for outer, inner in ((36, 28), (24, 16), (12, 0)):
        d.pieslice([x - outer * u, y - outer * u, x + outer * u, y + outer * u], 225, 315, fill=ink)
        if inner:
            d.pieslice([x - inner * u, y - inner * u, x + inner * u, y + inner * u], 220, 320, fill=bg)


def _signal(d, x, y, u, ink):
    for i, h in enumerate((12, 19, 26, 34)):
        d.rounded_rectangle([round(v) for v in (x + i * 14 * u, y + (17 - h) * u, x + (i * 14 + 9) * u, y + 17 * u)], radius=3 * u, fill=ink)


def _outline(path):
    """The points of a path made only of M and C commands."""
    n = [float(v) for v in re.findall(r"-?[0-9.]+", path)]
    points = [(n[0], n[1])]
    for i in range(2, len(n), 6):
        (x0, y0), (x1, y1, x2, y2, x3, y3) = points[-1], n[i:i + 6]
        for t in (k / 12 for k in range(1, 13)):
            a, b, c, e = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
            points.append((a * x0 + b * x1 + c * x2 + e * x3, a * y0 + b * y1 + c * y2 + e * y3))
    return points


def _android(d, right, y, u, ink):
    """Signal, wifi and a full battery, ending at `right`. The sources draw in units of about 2.6 pixels at scale 1."""
    q = 2.625 * u

    def box(x, top, w, h, r, **kw):
        d.rounded_rectangle([round(x), round(y + top * q), round(x + w * q), round(y + (top + h) * q)], radius=r * q, fill=ink, **kw)
    x = right - 26.5 * q
    box(x, -6.5, 24, 13, 4)
    box(x + 25 * q, -3, 1.5, 6, 1.17, corners=(False, True, True, False))
    x -= (6.2 + 16.21) * q
    for part in WIFI:
        d.polygon([(x + px * q, y + (py - 6) * q) for px, py in _outline(part)], fill=ink)
    x -= (6.6 + 16) * q
    for i, h in enumerate((5, 7.5, 10, 12)):
        box(x + i * 4.5 * q, 6 - h, 2.5, h, 1.25)


# iOS 27, in points, from the middle of the battery. y points down.
#   bars: width, distance, heights, bottom / wifi: height, bottom / battery: width, height, radius
#   gaps: signal to wifi, wifi to battery / time: height of the digits, baseline, weight
SHAPE = {"bars": (3.57, 5.86, (6.77, 8.76, 11.4, 14), 6.35), "wifi": (14, 6.35), "battery": (27.67, 14, 4.47),
         "gaps": (7.1, 7.5), "time": (12.39, 6.35, 600)}
CLOCK = FONTS / "inter_clock.ttf"  # the letters nearest to SF Pro, which may not be shipped


def _time(d, x, y, cap, weight, text, ink, middle):
    """The time as iOS sets it: the colon stands in the middle of the digits' height. x is the left edge of its ink, or its middle."""
    font = _font(CLOCK, cap / .728, weight)
    if middle:
        x -= font.getlength(text) / 2
    else:
        glyph, (gap, _) = font.getmask2(text[:1], "L", anchor="ls")
        x -= gap + glyph.getbbox()[0]
    for i, ch in enumerate(text):
        d.text((x + font.getlength(text[:i]), y - (cap * .147 if ch == ":" else 0)), ch, font=font, fill=ink, anchor="ls")


def _ios27(d, right, y, q, ink, signal):
    """Signal (when asked), wifi and a full battery, ending at `right`. q is the size of a point."""
    def box(x, top, w, h, r):
        d.rounded_rectangle([round(x), round(y + top * q), round(x + w * q) - 1, round(y + (top + h) * q) - 1], radius=r * q, fill=ink)
    # Battery: solid, and a cap that is a slice of a circle.
    w, h, r = SHAPE["battery"]
    x = right - (w + 2.93) * q
    box(x, -h / 2, w, h, r)
    deep, half = 1.93, 2.36
    curve = (half ** 2 + deep ** 2) / (2 * deep)
    span = math.asin(half / curve)
    turns = [span * i / 16 for i in range(-16, 17)]
    d.polygon([(right - (curve - curve * math.cos(t)) * q, y + curve * math.sin(t) * q) for t in turns], fill=ink)
    # Wifi: two arcs with round ends, and a wedge with round corners. Sizes are parts of its height.
    h, bottom = SHAPE["wifi"]
    x -= (SHAPE["gaps"][1] + h * 1.362 / 2) * q
    s, foot = h * q, y + bottom * q

    def dot(cx, cy, r):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ink)

    def fan(cy, r0, r1, half):
        turns = [half * i / 48 for i in range(-48, 49)]
        d.polygon([(x + r1 * math.sin(t), cy - r1 * math.cos(t)) for t in turns]
                  + [(x + r0 * math.sin(t), cy - r0 * math.cos(t)) for t in reversed(turns)], fill=ink)
    thick = .1913 * s / 2
    for cy, r, half in ((foot - .033 * s, .8716 * s, .7408), (foot - .003 * s, .5415 * s, .6817)):
        fan(cy, r - thick, r + thick, half)
        for side in (-1, 1):
            dot(x + side * r * math.sin(half), cy - r * math.cos(half), thick)
    tip, r, half, soft, blunt = foot - .0544 * s, .1874 * s, .8902, .0544 * s, .085 * s
    fan(tip, 0, r + soft, half)
    for side in (-1, 1):  # from the blunt tip up to each corner
        for t in (i / 24 for i in range(25)):
            dot(x + side * t * r * math.sin(half), (1 - t) * (foot - blunt) + t * (tip - r * math.cos(half)), blunt + t * (soft - blunt))
    if signal:
        w, step, heights, bottom = SHAPE["bars"]
        x -= (h * 1.362 / 2 + SHAPE["gaps"][0] + 3 * step + w) * q
        for i, h in enumerate(heights):
            box(x + i * step * q, bottom - h, w, h, w / 2)


TABLET = .866  # "ios" and "ipad" on a tablet, next to the old glyphs: a battery and a time about as large as those


def natural(w, h):
    """(scale, margin) of "ios" and "ipad" on a screen of this size. Margin None: the iPhone's own."""
    long = max(w, h)
    if long / min(w, h) < 1.75:
        return long / 2400 * TABLET, round(long * .0189)
    return min(w, h) / 1260, None


def draw(width, height, bg, style, time="9:41", date="", scale=1.0, margin=92.0, cy=None, font_path=FONTS / "geist.ttf",
         island=False):
    """A bar of width x height pixels. scale 1 draws the glyphs for a 1260 px wide phone.

    `margin` None is for "ios" only: the battery ends where it does on an iPhone, and the time starts as far from its own side.
    With `island` the time stands in the middle of the space left of the Dynamic Island, as on an iPhone."""
    img = Image.new("RGB", (width * S, height * S), bg)
    if style == "none":
        return img.resize((width, height))
    d = ImageDraw.Draw(img)
    ink = ink_on(bg)
    dim = tuple(round(b + (i - b) * .4) for b, i in zip(bg, ink))
    u, y = scale * S, (height / 2 if cy is None else cy) * S
    middle = island and margin is None
    margin = .0875 * width if margin is None else margin
    left, right = (.187 * width if middle else margin) * S, (width - margin) * S
    if style in ("ios", "ipad"):
        q = 2.93 * u
        cap, base, weight = SHAPE["time"]
        label = f"{time}   {date}" if style == "ipad" and date else time
        _time(d, left, y + base * q, cap * q, weight, label, ink, middle)
        _ios27(d, right, y, q, ink, style == "ios")
        return img.resize((width, height), Image.LANCZOS)
    text = font_path
    if style == "android":
        d.text((left, y), time, font=_font(text, 41 * u, 560), fill=ink, anchor="lm")
        _android(d, right, y, u, ink)
        return img.resize((width, height), Image.LANCZOS)
    if style == "android-old":
        d.text((left, y), time, font=_font(text, 42 * u, 480), fill=ink, anchor="lm")
        d.rounded_rectangle([right - 22 * u, y - 15 * u, right, y + 18 * u], radius=3 * u, fill=ink)
        d.rectangle([right - 15 * u, y - 19 * u, right - 7 * u, y - 14 * u], fill=ink)
        d.polygon([(right - 40 * u, y - 18 * u), (right - 40 * u, y + 18 * u), (right - 76 * u, y + 18 * u)], fill=ink)
        d.pieslice([right - 155 * u, y - 24 * u, right - 71 * u, y + 60 * u], 225, 315, fill=ink)
        return img.resize((width, height), Image.LANCZOS)
    label = f"{time}   {date}" if style == "ipad-old" and date else time
    d.text((left, y), label, font=_font(text, 46 * u), fill=ink, anchor="lm")
    _battery(d, right, y, u, ink, dim)
    _wifi(d, right - 112 * u, y + 17 * u, u, ink, bg)
    if style == "ios-old":
        _signal(d, right - 216 * u, y, u, ink)
    return img.resize((width, height), Image.LANCZOS)


def clean(img, bar, font_path, island=False):
    """Applies a target's `status_bar`. Returns (image, rows added at the top).

    {"mode": "ios", "height": 130, "lift": 0, "cy": 78, "scale": 1, "margin": 92}
        paints over the top `height` rows; `lift` adds rows first, for a bar too short to hold the iOS one. Any of STYLES
        is a mode too. `island`: the device frame has a Dynamic Island, so the time goes to its place beside it.
    {"mode": "clock", "box": [x0, y0, x1, y1], "at": [x, y], "size": 52, "text": "9:41"}
        only replaces the time, as when a simulator's region writes 09.41.
    """
    img = img.convert("RGB")
    if not bar:
        return img, 0
    if bar["mode"] == "clock":
        box = tuple(bar["box"])
        bg = img.getpixel(box[:2])
        d = ImageDraw.Draw(img)
        d.rectangle(box, fill=bg)
        d.text(tuple(bar["at"]), bar.get("text", "9:41"), font=_font(font_path, bar["size"], 600), fill=ink_on(bg),
               anchor=bar.get("anchor", "mm"))
        return img, 0
    style = bar["mode"]
    if style not in STYLES:
        fail(f"status_bar: no mode \"{style}\". There is clock, {', '.join(STYLES)}")
    height, lift = bar["height"], bar.get("lift", 0)
    k, margin = img.width / 1260, round(92 * img.width / 1260)
    if style in ("ios", "ipad"):
        k, margin = natural(*img.size)
    bg = img.getpixel((2, height + 4))
    out = Image.new("RGB", (img.width, img.height + lift), bg)
    out.paste(img.crop((0, height, img.width, img.height)), (0, height + lift))
    full = height + lift
    out.paste(draw(img.width, full, bg, style, scale=bar.get("scale", k), margin=bar.get("margin", margin),
                   cy=bar.get("cy", round(full * .58)), font_path=font_path, island=island), (0, 0))
    return out, lift


def replace(src: Path, dest: Path, style=None, time="9:41", date="", height=None, lift=0, scale=None, margin=None, fit=None,
            island=False):
    """Writes `src` with a new bar to `dest`. Size and transparency stay, unless `lift` adds rows. Returns the notes.

    `fit` is the bar height the glyphs are sized and centred for: the lowest bar of a set keeps the whole set alike."""
    img = Image.open(src)
    alpha = img.getchannel("A") if img.mode in ("RGBA", "LA") else None
    rgb = img.convert("RGB")
    w, h = rgb.size
    tablet = max(w, h) / min(w, h) < 1.75
    style = style or ("ipad" if tablet else "ios")
    found = height or find_height(rgb)
    if not found:
        fail(f"{src.name}: cannot tell where the bar ends. Give --height, in pixels")
    full = found + lift
    # Glyphs: as large as the screen suggests, but never taller than two thirds of the bar.
    room = min(fit or found, found) + lift
    most = room * .62 / 46
    size, side = (max(w, h) / 2400, round(w * .024)) if tablet else (w / 1260, round(w * .07))
    if style in ("ios", "ipad"):
        size, side = natural(w, h)
        most *= TABLET if tablet else 1
    k = scale or min(size, most)
    m = side if margin is None else margin
    bg = rgb.getpixel((w // 2, 1))
    out = Image.new("RGB", (w, h + lift), bg)
    out.paste(rgb.crop((0, found, w, h)), (0, full))
    out.paste(draw(w, full, bg, style, time, date, k, m, room / 2, island=island), (0, 0))
    if alpha is not None:
        a = Image.new("L", out.size, 255)
        a.paste(alpha.crop((0, found, w, h)), (0, full))
        a.paste(alpha.crop((0, 0, w, found)), (0, 0))
        out.putalpha(a)
    dest.parent.mkdir(parents=True, exist_ok=True)
    out.save(dest, optimize=True)
    return f"{src.name}: {style}, bar {found} px" + (f" + {lift}" if lift else "")


def lowest(files):
    """The lowest bar for each screen size among `files`; files whose bar is unclear are left out."""
    low = {}
    for f in files:
        img = Image.open(f)
        h = find_height(img.convert("RGB"))
        if h:
            low[img.size] = min(h, low.get(img.size, h))
    return low


def compare(pairs, dest):
    """Before and after of each top edge, one row per file, to look over in one go."""
    rows = []
    for before, after in pairs:
        cells = []
        for f in (before, after):
            im = Image.open(f).convert("RGB")
            cut = round(max(im.size) * .1)
            ends = Image.new("RGB", (900, 0))
            if im.width > im.height:  # both ends of a wide bar
                a, b = im.crop((0, 0, im.width * 3 // 10, cut)), im.crop((im.width * 7 // 10, 0, im.width, cut))
                ends = Image.new("RGB", (a.width + b.width + 6, cut), (229, 33, 28))
                ends.paste(a, (0, 0))
                ends.paste(b, (a.width + 6, 0))
                im = ends
            else:
                im = im.crop((0, 0, im.width, cut))
            cells.append(im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS))
        rows.append((Path(after).name, cells))
    sheet = Image.new("RGB", (1840, sum(max(c.height for c in cells) + 40 for _n, cells in rows) + 10), (60, 60, 64))
    d, y = ImageDraw.Draw(sheet), 10
    for name, cells in rows:
        d.text((10, y), name, font=_font(FONTS / "geist_mono.ttf", 18, 500), fill="white")
        for i, c in enumerate(cells):
            sheet.paste(c, (10 + i * 920, y + 26))
        y += max(c.height for c in cells) + 40
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest)
