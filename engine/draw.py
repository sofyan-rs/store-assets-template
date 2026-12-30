"""Turns one slide into an HTML page: text, device frames and the lifted card."""
import math

from PIL import Image

from config import fail
from statusbar import clean
from style import BASE, FIT_JS, INDENT, THEMES, confetti


class Sheet:
    """Draws the slides of one target. Cleaned captures and card crops go to `work`."""

    def __init__(self, config, target, work):
        self.c, self.t, self.work = config, target, work
        self.lift = {}
        work.mkdir(parents=True, exist_ok=True)

    # -- sources

    def capture(self, name):
        """The cleaned capture's (file, size)."""
        out = self.work / f"{name}.png"
        if name not in self.lift:
            src = self.t["folder"] / f"{name}.png"
            if not src.exists():
                self.c.file(src)
            img, self.lift[name] = clean(Image.open(src), self.t.get("status_bar"), self.c.fonts["text"],
                                          self.t["camera"] == "island")
            img.save(out)
        return out, Image.open(out).size

    def card(self, name):
        """A card's (file, its box on the device, its own size, corner radius).

        With "from" and "from_box" the picture comes from another capture: a phone's, when the card of a tablet is too
        wide to read.
        """
        group = self.t.get("cards", self.t["captures"])
        spec = self.c.cards.get(group, {}).get(name)
        if spec is None:
            fail(f'no card "{name}": add it under "cards" -> "{group}" (find its box with: store-assets measure)')
        shot, _size = self.capture(spec["capture"])
        x0, y0, x1, y1 = spec["box"]
        dy = self.lift[spec["capture"]]
        box = (x0, y0 + dy, x1, y1 + dy)
        out = self.work / f"card_{name}.png"
        img = Image.open(self.c.file(spec["from"])).convert("RGB").crop(spec["from_box"]) if "from" in spec else Image.open(shot).crop(box)
        img.save(out)
        return out, box, img.size, spec.get("radius", 40)

    # -- pieces

    def device(self, name, x, y, w, rot=0, z=1, over=None, hide=None):
        """Returns (html, geometry); geometry lets a card find its own place on the screen."""
        t = self.t
        file, (cw, ch) = self.capture(name)
        unit = w * .62 if t["wide"] else w
        rim, bez = max(2, round(unit * .011)), round(unit * .024)
        s = (w - 2 * (rim + bez)) / cw
        h = ch * s + 2 * (rim + bez)
        c = t["corners"]
        c = [v * cw * s for v in (c if isinstance(c, (list, tuple)) else (c,) * 4)]

        def radius(grow):
            return " ".join(f"{v + grow:.1f}px" for v in c)
        cam = ""
        if t["camera"] == "island":
            cam = (f'<i class="cam" style="top:{bez + .03 * cw * s:.1f}px;width:{.31 * cw * s:.1f}px;height:{.0912 * cw * s:.1f}px;'
                   f'border-radius:{.046 * cw * s:.1f}px"></i>')
        elif t["camera"] == "hole":
            d = .043 * cw * s
            cam = f'<i class="cam" style="top:{bez + .052 * cw * s:.1f}px;width:{d:.1f}px;height:{d:.1f}px;border-radius:50%"></i>'
        hinge = (f'<i class="hinge" style="left:{-unit * .024:.0f}px;width:{unit * .03:.0f}px"></i>' if t.get("hinge") else "")
        top = f'<img class="over" src="{self.capture(over)[0].as_uri()}">' if over else ""
        if hide:  # the lifted card's own place, painted over in the card's colour
            shot, (x0, y0, x1, y1), _size, _r = self.card(hide)
            r, g, b = Image.open(shot).convert("RGB").getpixel((8, (y1 - y0) // 2))
            top += (f'<i style="position:absolute;left:{x0 * s:.1f}px;top:{y0 * s:.1f}px;width:{(x1 - x0) * s:.1f}px;'
                    f'height:{(y1 - y0) * s:.1f}px;background:rgb({r},{g},{b})"></i>')
        html = (f'<div class="dev" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;border-radius:{radius(rim + bez)};--rim:{rim}px;'
                f'--bez:{bez}px;transform:rotate({rot}deg);z-index:{z}">{hinge}<div class="bez" style="border-radius:{radius(bez)}">'
                f'<div class="scr" style="border-radius:{radius(0)}"><img src="{file.as_uri()}">{top}</div>{cam}</div></div>')
        return html, dict(x=x, y=y, w=w, h=h, rot=rot, edge=rim + bez, s=s)

    def lifted(self, geo, spec, edge_ok=False):
        """A card over its own place on the device, `scale` times larger, moved by dx and dy."""
        spec = {"card": spec} if isinstance(spec, str) else spec
        file, (x0, y0, x1, y1), (iw, ih), radius = self.card(spec["card"])
        cx = geo["x"] + geo["edge"] + (x0 + x1) / 2 * geo["s"]
        cy = geo["y"] + geo["edge"] + (y0 + y1) / 2 * geo["s"]
        mx, my, a = geo["x"] + geo["w"] / 2, geo["y"] + geo["h"] / 2, math.radians(geo["rot"])
        cx, cy = mx + (cx - mx) * math.cos(a) - (cy - my) * math.sin(a), my + (cx - mx) * math.sin(a) + (cy - my) * math.cos(a)
        w = (x1 - x0) * geo["s"] * spec.get("scale", 1.27)
        page = self.t["unit"]
        if "width" in spec:
            w = spec["width"] * page / 1080
        if not edge_ok:
            w = min(w, page * .93)
        cx, cy = cx + spec.get("dx", 0), cy + spec.get("dy", 0)
        if not edge_ok:
            cx = min(max(cx, w / 2 + page * .03), page * .97 - w / 2)
        k = w / iw
        h = ih * k
        if not edge_ok:
            cy = min(cy, self.t["page_h"] - h / 2 - page * .04)
        return (f'<div class="pop" style="left:{cx - w / 2:.0f}px;top:{cy - h / 2:.0f}px;width:{w:.0f}px;height:{h:.0f}px;'
                f'border-radius:{radius * k:.1f}px;transform:rotate({spec.get("rot", -3)}deg)"><img src="{file.as_uri()}"></div>')

    def stage(self, s):
        """The devices of a slide: (html, whether the text may push them down)."""
        t, layout, card = self.t, s.get("layout", "center"), s.get("card")
        if layout == "none":
            return "", False
        w = t["w"] * s.get("device_scale", 1)
        top, page = t["top"], t["unit"]
        if layout.startswith("across"):
            # One tilted device over the join of two pictures: both draw it, a page apart.
            x = page * .37 - (page if layout.endswith("end") else 0)
            y = top + page * .03
            html, g = self.device(s.get("across", s["capture"]), x, y, w, -8, 2)
            if s.get("across_card"):
                html += self.lifted(g, {"scale": 1.06, "dx": -.065 * page, "rot": -5} | s["across_card"], True)
            if layout.endswith("end"):
                html += self.device(s["capture"], page * .28, top - page * .04, w * .89, 6, 3)[0]
            return html, False
        x = t["x"] if t["landscape"] else (page - w) / 2
        if layout == "pair":
            a, b = s["capture"], s["capture2"]
            if t["landscape"] and t["wide"]:
                html, g = self.device(a, x, top, w * .82, -3)
                html += self.device(b, x + w * .2, top + w * .1, w * .82, 3, 2)[0]
            elif t["landscape"]:
                html, g = self.device(a, x, top, w, -6)
                html += self.device(b, x + w * .76, top + w * .2, w, 5, 2)[0]
            else:
                html, g = self.device(a, page * .05, top, w * .77, -5)
                html += self.device(b, page * .43, top + page * .09, w * .77, 5, 2)[0]
        else:
            rot = {"tilt-left": -5, "tilt-right": 4}.get(layout, 0)
            html, g = self.device(s["capture"], x, top, w, rot, 1, s["capture2"] if layout == "split" else None,
                                  card["card"] if isinstance(card, dict) and card.get("hide") else None)
        if card:
            html += self.lifted(g, card)
        return html, not t["landscape"]

    def html(self, s):
        t, c = self.t, self.c
        w, h = t["unit"], t["page_h"]
        scale = w / 1080 if not t["landscape"] else h / 1100
        left = t["margin"] + INDENT[c.theme] * t["h1"] * (0 if t["landscape"] and t["max"] == 1 and c.theme != "paper" else 1)
        text_w = t.get("text_w", w - left - t["margin"] * (1 if c.theme in ("rings", "washi") else .75))
        brand = f'<div class="brand"><img src="{c.icon.as_uri()}">{c.brand}</div>' if s.get("brand") else ""
        head = t["head"] - (t["h1"] * .15 if brand and not t["landscape"] else 0)
        eyebrow = f'<div class="eyebrow">{s["eyebrow"]}</div>' if s.get("eyebrow") else ""
        sub = f'<div class="sub">{s["sub"]}</div>' if s.get("sub") else ""
        stage, may_move = self.stage(s)
        stamp = ""
        if s.get("stamp"):
            d = t["h1"] * 1.45
            sx, sy = s["stamp"]
            stamp = (f'<div class="stamp" style="left:{sx * w - d / 2:.0f}px;top:{sy * h - d / 2:.0f}px;width:{d:.0f}px;height:{d:.0f}px;'
                     f'font:900 {d * .17:.0f}px/1.05 Display">{c.stamp}</div>')
        art = ""
        if s.get("art"):
            a = s["art"]
            d = a.get("width", .36) * (w if not t["landscape"] else h)
            ax, ay = a["at"]
            art = (f'<img src="{c.file(a["file"]).as_uri()}" style="position:absolute;z-index:7;left:{ax * w - d / 2:.0f}px;top:{ay * h - d / 2:.0f}px;'
                   f'width:{d:.0f}px;transform:rotate({a.get("rot", 0)}deg) scaleX({-1 if a.get("flip") else 1})">')
        back = ""
        if c.theme == "washi":
            clear = (left - 20, 0, w - left + 20, t["top"] - 60) if not t["landscape"] else (left - 40, t["head"] - 40, left + text_w + 40, h * .8)
            back = confetti(s["name"], w, h, clear, scale)
        ground = s.get("ground", [c.accent, c.accent])
        css = BASE % ({k: v.as_uri() for k, v in c.fonts.items()} | {"accent": c.accent}) + THEMES[c.theme]
        root = f"--w:{w}px;--h:{h}px;--s:{scale:.3f};--h1:{t['h1']}px;--sub:{t['sub']}px;--left:{left:.0f}px;--g1:{ground[0]};--g2:{ground[1]}"
        return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}:root{{{root}}}</style></head><body class="{"wide" if t["landscape"] else ""}"><div class="back">{back}</div>'
                f'<div class="head" style="left:{left:.0f}px;top:{head:.0f}px;width:{text_w:.0f}px">{brand}{eyebrow}'
                f'<h1><span>{s["title"]}</span><span class="two">{s["accent"]}</span></h1>{sub}</div>'
                f'<div class="stage" data-top="{t["top"] if may_move else 0}">{stage}{stamp}</div>{art}{FIT_JS}</body></html>')
