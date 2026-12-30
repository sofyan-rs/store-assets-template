"""Work on the captures: a clean status bar, card crops, and finding a card's edges."""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

S = 4  # drawn larger, then scaled down, for smooth edges


def ink_on(bg):
    return (0, 0, 0) if sum(bg) > 380 else (255, 255, 255)


def _font(path, size, weight=620):
    font = ImageFont.truetype(str(path), round(size))
    try:
        font.set_variation_by_axes([weight])
    except OSError:  # not a variable font
        pass
    return font


def ios_bar(width, height, bg, cy, scale, margin, font_path):
    """9:41, signal, wifi and a full battery on a plain background. scale 1 suits a 1260 px wide capture."""
    ink = ink_on(bg)
    dim = tuple(round(b + (i - b) * .4) for b, i in zip(bg, ink))
    img = Image.new("RGB", (width * S, height * S), bg)
    d = ImageDraw.Draw(img)
    u, y = scale * S, cy * S

    def box(x0, y0, x1, y1, r, **kw):
        d.rounded_rectangle([round(v) for v in (x0, y0, x1, y1)], radius=r * u, **kw)

    d.text((margin * S, y), "9:41", font=_font(font_path, 46 * u), fill=ink, anchor="lm")
    right = (width - margin) * S
    box(right - 72 * u, y - 17 * u, right - 6 * u, y + 17 * u, 11, outline=dim, width=round(3 * u))
    box(right - 67 * u, y - 12 * u, right - 11 * u, y + 12 * u, 7, fill=ink)
    box(right - 3 * u, y - 6 * u, right + u, y + 6 * u, 2, fill=dim)
    wx, wy = right - 112 * u, y + 17 * u
    for outer, inner in ((36, 28), (24, 16), (12, 0)):
        d.pieslice([wx - outer * u, wy - outer * u, wx + outer * u, wy + outer * u], 225, 315, fill=ink)
        if inner:
            d.pieslice([wx - inner * u, wy - inner * u, wx + inner * u, wy + inner * u], 220, 320, fill=bg)
    for i, h in enumerate((12, 19, 26, 34)):
        x = right - (216 - i * 14) * u
        box(x, y + (17 - h) * u, x + 9 * u, y + 17 * u, 3, fill=ink)
    return img.resize((width, height), Image.LANCZOS)


def clean(img, bar, font_path):
    """Applies a target's `status_bar`. Returns (image, rows added at the top).

    {"mode": "ios", "height": 130, "lift": 0, "cy": 78, "scale": 1, "margin": 92}
        paints over the top `height` rows; `lift` adds rows first, for a bar too short to hold the iOS one.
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
    height, lift = bar["height"], bar.get("lift", 0)
    k = img.width / 1260
    bg = img.getpixel((2, height + 4))
    out = Image.new("RGB", (img.width, img.height + lift), bg)
    out.paste(img.crop((0, height, img.width, img.height)), (0, height + lift))
    full = height + lift
    out.paste(ios_bar(img.width, full, bg, bar.get("cy", round(full * .58)), bar.get("scale", k), bar.get("margin", round(92 * k)),
                      font_path), (0, 0))
    return out, lift


def measure(path: Path, x, y, tolerance=6):
    """The card around the point (x, y): (box, corner radius). The point must be on its plain fill, not on text."""
    img = Image.open(path).convert("RGB")
    fill = img.getpixel((x, y))
    marked = img.copy()
    mark = (255, 0, 255) if fill != (255, 0, 255) else (0, 255, 0)
    ImageDraw.floodfill(marked, (x, y), mark, thresh=tolerance)
    mask = ImageChops.difference(img, marked).convert("L").point(lambda v: 255 if v else 0)
    box = mask.getbbox()
    x0, y0, x1, y1 = box
    first = next((i for i in range(x0, x1) if mask.getpixel((i, y0 + 1))), x0)
    inset = first - x0  # one row down, a circle of radius r starts r - sqrt(2r) in
    return box, round(inset + (2 * inset) ** .5 + 1) if inset > 1 else 0
