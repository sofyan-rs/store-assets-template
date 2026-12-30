"""Renders pages with headless Chrome and puts a set on one sheet for review."""
import glob
import math
import os
import shutil
import subprocess
from pathlib import Path

from PIL import Image

from config import fail


def find_browser():
    """$BROWSER, an installed Chrome-like browser, then the headless ones Playwright and Puppeteer download."""
    home = str(Path.home())
    found = [os.environ.get("BROWSER", ""),
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
             "/Applications/Chromium.app/Contents/MacOS/Chromium",
             r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
             *(shutil.which(n) or "" for n in ("google-chrome", "chromium", "chromium-browser", "brave-browser"))]
    for root in (home + "/Library/Caches/ms-playwright", home + "/.cache/ms-playwright", home + "/.cache/puppeteer"):
        for name in ("chrome-headless-shell", "headless_shell", "chrome"):
            found += sorted(glob.glob(f"{root}/**/{name}", recursive=True), reverse=True)
    for c in found:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    fail("no Chrome found. Set BROWSER=/path/to/chrome, or run: npx playwright install chromium-headless-shell")


def render(browser, html, page, size, unit, dest):
    """Renders `html`, `unit` units wide, to exactly `size` pixels."""
    w, h = size
    k = w / unit
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(html, encoding="utf-8")
    tmp, profile = page.with_suffix(".raw.png"), page.with_suffix(".profile")
    try:
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--force-device-scale-factor={k:.6f}",
                        f"--window-size={math.ceil(w / k)},{math.ceil(h / k) + 1}", "--allow-file-access-from-files",
                        "--virtual-time-budget=4000", f"--user-data-dir={profile}", f"--screenshot={tmp}", page.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    img = Image.open(tmp).convert("RGB")
    if img.width < w or img.height < h:
        fail(f"{dest.name}: Chrome gave {img.size}, wanted {size}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.crop((0, 0, w, h)).save(dest, optimize=True)
    tmp.unlink()


def contact_sheet(files, dest):
    """The set at review size, and under it at about the size of a store's search results."""
    pad = 40
    first = Image.open(files[0])
    wide = first.width > first.height
    tw, cols = (720, 2) if wide else (360, 4)
    sw = 230 if wide else 150
    th, sh = (round(v * first.height / first.width) for v in (tw, sw))
    rows = -(-len(files) // cols)
    small = -(-len(files) // 8)
    sheet = Image.new("RGB", (max(pad + min(cols, len(files)) * (tw + pad), pad + min(8, len(files)) * (sw + pad)),
                              pad + rows * (th + pad) + small * (sh + pad)), (24, 24, 26))
    for i, f in enumerate(files):
        im = Image.open(f)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (pad + i % cols * (tw + pad), pad + i // cols * (th + pad)))
        sheet.paste(im.resize((sw, sh), Image.LANCZOS), (pad + i % 8 * (sw + pad), pad + rows * (th + pad) + i // 8 * (sh + pad)))
    sheet.save(dest, optimize=True)
