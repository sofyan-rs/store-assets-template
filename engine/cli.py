"""store-assets: store screenshots from app captures.

    store-assets init <folder> [--theme dots|paper|rings|washi]     a starting config and an empty captures folder
    store-assets build [-c store-assets.json] [target ...] [--only slide]
    store-assets measure <capture.png> <x> <y>          a card's box and corner radius, from a point on its plain fill
    store-assets check [-c store-assets.json]           sizes and words, without rendering
    store-assets statusbar <file or folder ...> [--out folder | --in-place] [--style ios|ipad|ios-old|...]
                                                         a clean status bar on any screenshots
    store-assets presets                                 the store slots and their sizes
"""
import argparse
import json
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image  # noqa: E402

from config import HOME, Config, fail  # noqa: E402
from draw import Sheet  # noqa: E402
from images import measure  # noqa: E402
from presets import PRESETS  # noqa: E402
import statusbar as bars  # noqa: E402
from render import contact_sheet, find_browser, render  # noqa: E402


def words(config):
    """Things in the text that look wrong on a picture."""
    notes = []
    doto = config.fonts["display"].name == "doto.ttf"
    for t in config.targets.values():
        for s in config.slides_for(t):
            where = f"{t['name']}/{s['name']}"
            if doto and any(ch in s["accent"] for ch in ".,"):
                notes.append(f"{where}: Doto draws '.' and ',' badly, take them out of \"accent\"")
            if len(s["accent"]) > 12:
                notes.append(f"{where}: \"accent\" has {len(s['accent'])} letters; over 12 it gets small")
            if len(s.get("sub", "")) > 105:
                notes.append(f"{where}: \"sub\" has {len(s['sub'])} letters; keep it to two lines (about 80)")
            if t["name"].startswith(("iphone", "ipad", "duo")) and any(
                    w in f"{s['title']} {s['accent']} {s.get('sub', '')}".lower() for w in ("android", "material you", "google play")):
                notes.append(f"{where}: names another platform, which App Review rejects")
    return list(dict.fromkeys(notes))


def check(config):
    bad = 0
    for note in words(config):
        print("note:", note)
    for t in config.targets.values():
        for s in config.slides_for(t):
            f = t["out"] / f"{s['name']}.png"
            if not f.exists():
                print(f"missing: {f}")
                bad += 1
                continue
            img = Image.open(f)
            if img.size != tuple(t["size"]) or img.mode != "RGB":
                print(f"wrong: {f} is {img.size} {img.mode}, wanted {tuple(t['size'])} RGB")
                bad += 1
    print("all pictures have the right size, without alpha" if not bad else f"{bad} problem(s)")
    return bad


def build(config, targets, only):
    unknown = [t for t in targets if t not in config.targets]
    if unknown:
        fail(f"no target {', '.join(unknown)}; there is {', '.join(config.targets)}")
    browser = find_browser()
    chosen = [config.targets[n] for n in targets or config.targets]
    jobs = []
    with ThreadPoolExecutor(4) as pool:
        for t in chosen:
            work = config.root / "_work" / t["name"]
            sheet = Sheet(config, t, work)
            for s in config.slides_for(t):
                if only and s["name"] != only:
                    continue
                dest = t["out"] / f"{s['name']}.png"
                jobs.append((dest, pool.submit(render, browser, sheet.html(s), work / f"{s['name']}.html", t["size"], t["unit"], dest)))
        if not jobs:
            fail(f"nothing to make: no slide named {only!r}" if only else "nothing to make")
        for dest, job in jobs:
            job.result()
            print(dest)
    for t in chosen:
        files = [t["out"] / f"{s['name']}.png" for s in config.slides_for(t)]
        if len(files) > 1 and all(f.exists() for f in files):
            contact_sheet(files, t["out"] / "contact_sheet.png")
            print(t["out"] / "contact_sheet.png")
    for note in words(config):
        print("note:", note)


def init(folder, theme):
    folder = Path(folder)
    dest = folder / "store-assets.json"
    if dest.exists():
        fail(f"{dest} is there already")
    (folder / "captures/phone").mkdir(parents=True, exist_ok=True)
    data = json.loads((HOME / "assets/starter.json").read_text(encoding="utf-8")) | {"theme": theme}
    dest.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    ignore = folder / ".gitignore"
    if not ignore.exists():
        ignore.write_text("_work/\n", encoding="utf-8")
    if not (folder / "icon.png").exists():
        shutil.copy(HOME / "assets/icon-placeholder.png", folder / "icon.png")
    print(f"made {dest}\nNext: put captures in {folder / 'captures/phone'}, your icon at {folder / 'icon.png'}, then: store-assets build -c {dest}")


def statusbar(a):
    files = []
    for p in map(Path, a.files):
        files += sorted(f for f in p.iterdir() if f.suffix.lower() == ".png") if p.is_dir() else [p]
    missing = [str(f) for f in files if not f.is_file()]
    if missing or not files:
        fail(f"no such file: {', '.join(missing)}" if missing else "no .png files there")
    out = None if a.in_place else Path(a.out)
    keep = Path(tempfile.mkdtemp(prefix="statusbar-before-"))
    low = {} if a.height else bars.lowest(files)
    pairs = []
    for f in files:
        before = keep / f"{len(pairs):03}_{f.name}"
        shutil.copy(f, before)
        dest = f if a.in_place else out / f.name
        print(bars.replace(before if a.in_place else f, dest, a.style, a.time, a.date, a.height, a.lift, a.scale, a.margin,
                           low.get(bars.Image.open(before).size), a.island).replace(before.name, f.name))
        pairs.append((before, dest))
    sheet = keep / "compare.png"
    bars.compare(pairs, sheet)
    print(f"before and after: {sheet}")
    if a.in_place:
        print(f"originals: {keep}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("init")
    a.add_argument("folder")
    a.add_argument("--theme", default="dots", choices=("dots", "paper", "rings", "washi"))
    a = sub.add_parser("build")
    a.add_argument("targets", nargs="*")
    a.add_argument("-c", "--config", default="store-assets.json")
    a.add_argument("--only")
    a = sub.add_parser("check")
    a.add_argument("-c", "--config", default="store-assets.json")
    a = sub.add_parser("measure")
    a.add_argument("capture")
    a.add_argument("x", type=int)
    a.add_argument("y", type=int)
    a = sub.add_parser("statusbar")
    a.add_argument("files", nargs="+")
    where = a.add_mutually_exclusive_group()
    where.add_argument("--out", default="statusbar-out")
    where.add_argument("--in-place", action="store_true")
    a.add_argument("--style", choices=bars.STYLES, help="default: ios for phones, ipad for tablets")
    a.add_argument("--time", default="9:41")
    a.add_argument("--date", default="", help='ipad only, such as "Wed Dec 30"')
    a.add_argument("--height", type=int, help="height of the present bar in pixels; found by itself when left out")
    a.add_argument("--lift", type=int, default=0, help="rows to add at the top, when the bar is too low for the new one")
    a.add_argument("--scale", type=float)
    a.add_argument("--margin", type=float)
    a.add_argument("--island", action="store_true", help="ios only: the time where it stands beside a Dynamic Island")
    sub.add_parser("presets")
    a = p.parse_args()
    if a.cmd == "init":
        init(a.folder, a.theme)
    elif a.cmd == "build":
        build(Config(a.config), a.targets, a.only)
    elif a.cmd == "check":
        sys.exit(1 if check(Config(a.config)) else 0)
    elif a.cmd == "statusbar":
        statusbar(a)
    elif a.cmd == "measure":
        box, radius = measure(a.capture, a.x, a.y)
        print(json.dumps({"box": list(box), "radius": radius}))
    else:
        for name, v in PRESETS.items():
            print(f"{name:16} {v['size'][0]}x{v['size'][1]}  up to {v['max']}")


if __name__ == "__main__":
    main()
