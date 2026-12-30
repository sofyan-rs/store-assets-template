"""store-assets: store screenshots from app captures.

    store-assets init <folder> [--theme dots|paper]     a starting config and an empty captures folder
    store-assets build [-c store-assets.json] [target ...] [--only slide]
    store-assets measure <capture.png> <x> <y>          a card's box and corner radius, from a point on its plain fill
    store-assets check [-c store-assets.json]           sizes and words, without rendering
    store-assets presets                                 the store slots and their sizes
"""
import argparse
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image  # noqa: E402

from config import HOME, Config, fail  # noqa: E402
from draw import Sheet  # noqa: E402
from images import measure  # noqa: E402
from presets import PRESETS  # noqa: E402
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
        ignore.write_text("_work/\n")
    if not (folder / "icon.png").exists():
        shutil.copy(HOME / "assets/icon-placeholder.png", folder / "icon.png")
    print(f"made {dest}\nNext: put captures in {folder / 'captures/phone'}, your icon at {folder / 'icon.png'}, then: store-assets build -c {dest}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("init")
    a.add_argument("folder")
    a.add_argument("--theme", default="dots", choices=("dots", "paper"))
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
    sub.add_parser("presets")
    a = p.parse_args()
    if a.cmd == "init":
        init(a.folder, a.theme)
    elif a.cmd == "build":
        build(Config(a.config), a.targets, a.only)
    elif a.cmd == "check":
        sys.exit(1 if check(Config(a.config)) else 0)
    elif a.cmd == "measure":
        box, radius = measure(a.capture, a.x, a.y)
        print(json.dumps({"box": list(box), "radius": radius}))
    else:
        for name, v in PRESETS.items():
            print(f"{name:16} {v['size'][0]}x{v['size'][1]}  up to {v['max']}")


if __name__ == "__main__":
    main()
