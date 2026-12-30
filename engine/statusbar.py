"""Replaces the status bar of screenshots, whole files at a time: finds its height, clears it, draws a clean one.

Styles   ios      9:41, signal, wifi, battery
         ipad     9:41 (and a date), wifi, battery
         android  time, wifi, signal, battery, as Android's demo mode
         none     an empty bar
"""
from pathlib import Path

from PIL import Image, ImageDraw

from config import FONTS, fail
from images import S, _font, ink_on

STYLES = ("ios", "ipad", "android", "none")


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


def draw(width, height, bg, style, time="9:41", date="", scale=1.0, margin=92.0, cy=None):
    """A bar of width x height pixels. scale 1 draws the glyphs for a 1260 px wide phone."""
    img = Image.new("RGB", (width * S, height * S), bg)
    if style == "none":
        return img.resize((width, height))
    d = ImageDraw.Draw(img)
    ink = ink_on(bg)
    dim = tuple(round(b + (i - b) * .4) for b, i in zip(bg, ink))
    u, y, left, right = scale * S, (height / 2 if cy is None else cy) * S, margin * S, (width - margin) * S
    text = FONTS / "geist.ttf"
    if style == "android":
        d.text((left, y), time, font=_font(text, 42 * u, 480), fill=ink, anchor="lm")
        d.rounded_rectangle([right - 22 * u, y - 15 * u, right, y + 18 * u], radius=3 * u, fill=ink)
        d.rectangle([right - 15 * u, y - 19 * u, right - 7 * u, y - 14 * u], fill=ink)
        d.polygon([(right - 40 * u, y - 18 * u), (right - 40 * u, y + 18 * u), (right - 76 * u, y + 18 * u)], fill=ink)
        d.pieslice([right - 142 * u, y - 24 * u, right - 58 * u, y + 60 * u], 225, 315, fill=ink)
        return img.resize((width, height), Image.LANCZOS)
    label = f"{time}   {date}" if style == "ipad" and date else time
    d.text((left, y), label, font=_font(text, 46 * u), fill=ink, anchor="lm")
    _battery(d, right, y, u, ink, dim)
    _wifi(d, right - 112 * u, y + 17 * u, u, ink, bg)
    if style == "ios":
        _signal(d, right - 216 * u, y, u, ink)
    return img.resize((width, height), Image.LANCZOS)


def replace(src: Path, dest: Path, style=None, time="9:41", date="", height=None, lift=0, scale=None, margin=None, fit=None):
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
    k = scale or min((max(w, h) / 2400 if tablet else w / 1260), room * .62 / 46)
    m = margin if margin is not None else (round(w * .024) if tablet else round(w * .07))
    bg = rgb.getpixel((w // 2, 1))
    out = Image.new("RGB", (w, h + lift), bg)
    out.paste(rgb.crop((0, found, w, h)), (0, full))
    out.paste(draw(w, full, bg, style, time, date, k, m, room / 2), (0, 0))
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
