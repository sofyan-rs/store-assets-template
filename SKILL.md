---
name: store-assets
description: Make or update app store screenshots (Google Play, App Store iPhone, iPhone Duo, iPad, Android tablet) and the Play feature graphic from app captures, in a light, clean style with short headlines, device frames and a lifted card. Use when the user asks for store screenshots, store graphics, a feature graphic, "ss store", "ss playstore", "ss app store", "gambar store", "aset store", wants their store pictures redone, or wants captures of an app for a store listing.
argument-hint: "[app folder] [dots|paper|rings|washi]"
---

# Store assets

One config file per app (`store-assets.json`), one command, every store size. This folder has the generator:

```bash
SA=~/.claude/skills/store-assets/store-assets   # PowerShell: $SA = "$HOME\.claude\skills\store-assets\store-assets.cmd", then & $SA …
"$SA" init <app>/store-assets --theme dots     # or paper, rings, washi
"$SA" measure captures/phone/home.png 80 1700  # a card's box and radius, from a point on its plain fill
"$SA" build -c <app>/store-assets/store-assets.json [target ...] [--only 02_name]
"$SA" check -c <app>/store-assets/store-assets.json
```

It works on macOS, Windows and Linux; the first run on a computer installs Pillow. If it finds no browser, set `BROWSER`.

Read when you need it: `references/config.md` (every field), `references/design.md` (words, look, order),
`references/capture.md` (clean captures from simulators and emulators). Working configs: `examples/dots`, `examples/paper`.

## Steps

1. **Look first.** Read the app's own instructions (CLAUDE.md, README), its present store pictures and captures, and its
   listing text. If it has its own generator, ask before you replace it; keep its file names if a listing uses them.
2. **Captures.** Reuse good ones. Make new ones when the screens are old, show personal data, or have placeholder
   content: `references/capture.md`. Never put someone's real records in a store picture.
3. **Plan the slides**, one promise each, strongest first: `references/design.md`. Check each claim against the app and
   the platform: a feature that works differently on iOS needs its own words there.
4. **Mock up three slides**, build, look at them, and show them to the user before you make the rest.
5. **Build all**, then open every `contact_sheet.png` and a few full-size pictures. Look for: text that touches the
   device, a card over a key figure or the status bar, a cut-off card, thin cards on tablets, two different clocks or
   totals in one set.
6. Run `check`, copy the pictures to where the app keeps them (for example `fastlane/`), update its docs, and say what
   you did not check.

Only the status bars of finished screenshots need a change? Use `"$SA" statusbar` as in `status-bar/SKILL.md`.

## Choices

- **Theme:** `dots` (light grey, dot grid, red second line), `paper` (ruled notebook, `#` in the margin, red cursor),
  `rings` (warm cream, sound rings, lamp glow, centred text; for calm apps)
  or `washi` (a bright colour per slide, stars and paper confetti, a mascot through `art`; for games).
  Sister apps should look related, not the same: give each its own theme or accent.
- **Accent:** one colour, the app's own.
- **A new look:** add an entry to `THEMES` in `engine/style.py` rather than a copy of the generator.
- **A new size:** add it to `engine/presets.py`. Store sizes change: check the store's own page first.

Commit, push or upload only when the user asks.
