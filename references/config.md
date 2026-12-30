# store-assets.json

Paths are relative to the config file. `examples/` has two complete ones.

| Field | What |
|---|---|
| `brand`, `icon` | Name and square icon, shown on slides with `"brand": true` |
| `theme` | `dots`, `paper`, `rings` or `washi` |
| `accent` | The one signal colour |
| `fonts` | Optional: `text`, `display`, `mono` as `.ttf` paths. Default: Geist, Doto, Geist Mono |
| `stamp` | Text of the round sticker, for slides that place one |
| `targets` | The sets to make |
| `cards` | Card boxes, by group; the group is the target's `captures` path, or its `cards` name |
| `slides` | The pictures, in order |

## Target

```json
"iphone": { "preset": "iphone-6.9", "captures": "captures/iphone", "status_bar": { … } }
```

- `preset`: `store-assets presets` lists them. Any number of the preset can be replaced here: `head`, `h1`, `sub`
  (text), `top`, `w` (device), `corners`, `camera` (`"island"`, `"hole"`, `""`).
- `out`: where the pictures go; default `out/<target>`.
- `cards`: the group of card boxes, when it is not the captures path.
- `status_bar`, one of:
  - `{"mode": "ios", "height": 130}` paints 9:41, signal, wifi and a full battery over the top `height` rows. Optional:
    `lift` (extra rows at the top, when the capture's bar is too short), `cy`, `scale`, `margin` (left out: the time
    and the battery equally far from the sides; with `"camera": "island"` the time where an iPhone has it, beside the
    island). This is the look of iOS 27; `"ios-old"` is the one before, and every `statusbar --style` is a mode
    too, such as `"ipad"` or `"android"`.
  - `{"mode": "clock", "box": [x0,y0,x1,y1], "at": [x,y], "size": 52}` replaces only the time.
  - left out: the capture stays as it is.

## Card

```json
"draft": { "capture": "review", "box": [48, 609, 1158, 1212], "radius": 48 }
```

`measure` gives the box and radius; the box is in pixels of the raw capture (`lift` is added for you). On a tablet a
full-width card is too thin to read: add `"from"` and `"from_box"` to take the picture from a phone capture with the
same data, and keep `box` as its place on the tablet.

## Slide

| Field | What |
|---|---|
| `name` | File name, `01_home` |
| `eyebrow`, `title`, `accent`, `sub` | Small label, first line, second line in dot letters, one sentence |
| `capture`, `capture2` | Capture names without `.png` |
| `layout` | `center`, `tilt-left`, `tilt-right`, `pair` (two devices), `split` (one device, cut between `capture` and `capture2`), `none` |
| | `across-start` then `across-end`: one tilted device over the join of two pictures. Both name it in `across` (and `across_card`); keep them next to each other |
| `card` | A card name, or `{"card": …, "scale": 1.27, "width": …, "dx": 0, "dy": 0, "rot": -3}`; `"hide": true` empties its place on the device, when parts of it would show beside the card |
| `brand` | Icon and name above the headline; first slide only, or every landscape one |
| `stamp` | Centre of the sticker as parts of the page: `[0.87, 0.9]` |
| `ground` | `washi` only: the slide's own two colours, top and bottom. Keep the top dark enough for white text (4:1) |
| `art` | A transparent picture in front of everything, such as a mascot: `{"file": …, "at": [0.2, 0.9], "width": 0.36, "rot": 0, "flip": false}`; `at` is its centre, `width` a part of the page's width (of its height when landscape) |
| `only`, `skip` | Targets that get, or do not get, the slide. A feature graphic takes only slides with `only` |
| `targets` | Per target: any of these fields again, to replace them |

The first two text lines shrink to fit, and a device moves down when the text is long (not in `across-*`).
