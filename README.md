# Store assets

Store screenshots from app captures, for Google Play and the App Store: one config file per app, one command, every
size. It is also a Claude Code skill, so you can ask for "store screenshots" in any project.

| `dots` | `paper` |
|---|---|
| ![Dots: light grey with a dot grid](docs/dots.png) | ![Paper: ruled notebook paper](docs/paper.png) |

## Install

```bash
ln -s "$PWD" ~/.claude/skills/store-assets
```

Needs Python 3 and a Chrome-like browser (`BROWSER=/path/to/chrome` if it is not found). The first run installs Pillow in
`~/.cache/store-assets`.

## Use

In Claude Code: `/store-assets`, or "make store screenshots for this app". By hand:

```bash
./store-assets init ~/code/my-app/store-assets --theme paper
# put captures in captures/phone, your icon at icon.png, edit store-assets.json
./store-assets build -c ~/code/my-app/store-assets/store-assets.json
```

Try it: `./store-assets build -c examples/dots/store-assets.json`, then open `examples/dots/out/*/contact_sheet.png`.

## What is here

| Path | What |
|---|---|
| `SKILL.md` | What Claude reads: the steps and the choices |
| `references/` | [Config fields](references/config.md), [design and words](references/design.md), [clean captures](references/capture.md) |
| `engine/` | The generator: `presets.py` (sizes), `style.py` (looks), `draw.py` (slides), `images.py` (status bar, cards) |
| `examples/` | Two complete configs with captures, from Dotcash and Dotnote (demo data) |
| `assets/fonts/` | Geist, Geist Mono and Doto, under the SIL Open Font License |
