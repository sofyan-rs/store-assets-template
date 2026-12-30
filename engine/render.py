"""Renders pages with headless Chrome and puts a set on one sheet for review."""
import glob
import itertools
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

from config import fail


def _installed():
    """Where Chrome-like browsers are on this system, best first."""
    if sys.platform == "darwin":
        return [f"/Applications/{n}.app/Contents/MacOS/{n}" for n in ("Google Chrome", "Brave Browser", "Chromium", "Microsoft Edge")]
    if os.name == "nt":
        roots = [os.environ.get(v) for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
        return [os.path.join(root, *app.split("/")) for app in (
            "Google/Chrome/Application/chrome.exe", "BraveSoftware/Brave-Browser/Application/brave.exe",
            "Chromium/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe") for root in roots if root]
    return [shutil.which(n) or "" for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "brave-browser",
                                            "microsoft-edge", "microsoft-edge-stable")]


def _downloaded():
    """The headless ones Playwright and Puppeteer keep, newest first."""
    home = Path.home()
    roots = [os.environ.get("PLAYWRIGHT_BROWSERS_PATH"), home / "Library/Caches/ms-playwright", home / ".cache/ms-playwright",
             Path(os.environ.get("LOCALAPPDATA", home)) / "ms-playwright", home / ".cache/puppeteer"]
    end = ".exe" if os.name == "nt" else ""
    for root in filter(None, roots):
        for name in ("chrome-headless-shell", "headless_shell", "chrome"):
            yield from sorted(glob.glob(f"{glob.escape(str(root))}/**/{name}{end}", recursive=True), reverse=True)


def find_browser():
    """$BROWSER, an installed Chrome-like browser, then a downloaded one."""
    for c in itertools.chain([os.environ.get("BROWSER", "")], _installed(), _downloaded()):
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    fail("no Chrome, Edge, Brave or Chromium found. Set BROWSER to its path, or run: npx playwright install chromium-headless-shell")


def render(browser, html, page, size, unit, dest):
    """Renders `html`, `unit` units wide, to exactly `size` pixels."""
    w, h = size
    k = w / unit
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(html, encoding="utf-8")
    tmp, profile = page.with_suffix(".raw.png"), page.with_suffix(".profile")
    # Chrome refuses its sandbox as root, which is what a Linux container runs as; the pages are our own.
    container = ["--no-sandbox", "--disable-dev-shm-usage"] if sys.platform.startswith("linux") and os.geteuid() == 0 else []
    try:
        subprocess.run([browser, *container, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--force-device-scale-factor={k:.6f}",
                        f"--window-size={math.ceil(w / k)},{math.ceil(h / k) + 1}", "--allow-file-access-from-files",
                        "--virtual-time-budget=4000", f"--user-data-dir={profile}", f"--screenshot={tmp}", page.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    except (subprocess.SubprocessError, OSError) as e:
        fail(f"{dest.name}: {browser} did not work ({type(e).__name__}). Set BROWSER to another Chrome-like browser")
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    if not tmp.exists():
        fail(f"{dest.name}: {browser} made no picture. A Chromium from Snap cannot read hidden folders or /tmp: set BROWSER to another one")
    with Image.open(tmp) as shot:
        img = shot.convert("RGB")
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
