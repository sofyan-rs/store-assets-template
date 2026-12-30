"""Reads store-assets.json: which pictures to make, for which stores, from which captures."""
import json
import sys
from pathlib import Path

from presets import PRESETS
from style import THEMES

HOME = Path(__file__).resolve().parents[1]
FONTS = HOME / "assets/fonts"
LAYOUTS = ("center", "tilt-left", "tilt-right", "across-start", "across-end", "pair", "split", "none")


def fail(message):
    sys.exit(f"store-assets: {message}")


class Config:
    def __init__(self, path):
        self.path = Path(path).resolve()
        if not self.path.is_file():
            fail(f"no {self.path}. Make one with: store-assets init <folder>")
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            fail(f"{self.path.name} is not valid JSON: {e}")
        self.root = self.path.parent
        self.brand = data["brand"]
        self.icon = self.file(data["icon"])
        self.accent = data.get("accent", "#E5211C")
        self.theme = data.get("theme", "dots")
        if self.theme not in THEMES:
            fail(f"theme {self.theme!r}: use one of {', '.join(THEMES)}")
        fonts = data.get("fonts", {})
        self.fonts = {role: self.file(fonts[role]) if role in fonts else FONTS / name
                      for role, name in (("text", "geist.ttf"), ("display", "doto.ttf"), ("mono", "geist_mono.ttf"))}
        self.stamp = data.get("stamp")
        self.cards = data.get("cards", {})
        self.slides = data["slides"]
        self.targets = {name: self._target(name, t) for name, t in data["targets"].items()}

    def file(self, relative):
        path = self.root / relative
        if not path.exists():
            fail(f"missing file: {path}")
        return path

    def _target(self, name, raw):
        preset = raw.get("preset")
        if preset not in PRESETS:
            fail(f"target {name}: preset {preset!r} is not one of {', '.join(PRESETS)}")
        t = PRESETS[preset] | {k: v for k, v in raw.items() if k != "preset"}
        t["name"] = name
        t["landscape"] = t.get("landscape", False)
        t["folder"] = self.file(t["captures"])
        t["unit"] = t["size"][0] if t["landscape"] else 1080
        t["page_h"] = -(-t["size"][1] * t["unit"] // t["size"][0])
        t["out"] = self.root / t.get("out", f"out/{name}")
        return t

    def slides_for(self, t):
        """The slides of a target, with its own words over the shared ones."""
        found = []
        for s in self.slides:
            if t["name"] in s.get("skip", []) or ("only" in s and t["name"] not in s["only"]):
                continue
            if "only" not in s and t["max"] == 1:  # a feature graphic takes only the slide made for it
                continue
            s = s | s.get("targets", {}).get(t["name"], {})
            if s.get("layout", "center") not in LAYOUTS:
                fail(f"slide {s['name']}: layout {s['layout']!r} is not one of {', '.join(LAYOUTS)}")
            found.append(s)
        if len(found) > t["max"]:
            fail(f"target {t['name']}: {len(found)} slides, the store takes {t['max']}. Use \"skip\" on a slide.")
        return found
