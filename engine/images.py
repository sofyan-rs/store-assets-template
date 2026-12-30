"""Work on the captures: ink and font helpers, and finding a card's edges."""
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
