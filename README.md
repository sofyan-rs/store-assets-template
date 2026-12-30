# Store assets

Store screenshots from app captures, for Google Play and the App Store: one config file per app, one command, every
size. It is also a Claude Code skill, so you can ask for "store screenshots" in any project.

| `dots` | `paper` | `rings` |
|---|---|---|
| ![Dots: light grey with a dot grid](docs/dots.png) | ![Paper: ruled notebook paper](docs/paper.png) | ![Rings: warm cream with sound rings](docs/rings.png) |

A fourth theme, `washi`, is for games: a bright colour per slide, stars and paper confetti, and a mascot if you have one.

These are starting points, not a limit: see [your own look](#your-own-look).

## Install with Claude

Paste this into Claude Code, on macOS, Windows or Linux:

```text
Install the store-assets and status-bar skills from https://github.com/sofyan-rs/store-assets-template

1. Check that git and Python 3.9 or newer are here, and Chrome, Edge, Brave or Chromium. If one is missing, tell me how to install it and wait; do not install it yourself.
2. Clone the repository to ~/store-assets-template. If it is there already, run git pull in it instead.
3. In that folder run: python3 install.py (on Windows: py install.py). If it says a skill was skipped, show me what is in the way and do not delete it.
4. Test it: run "./store-assets build -c examples/paper/store-assets.json feature" (in PowerShell: .\store-assets.cmd). The first run downloads Pillow into its own folder.
5. Show me the path of the picture it made, and remind me to start a new session to use /store-assets and /status-bar.
```

To update later, paste: `Run git pull in ~/store-assets-template`.

## Install by hand

You need:

- **Python 3.9 or newer.** On Debian and Ubuntu also `sudo apt install python3-venv`.
- **Chrome, Edge, Brave or Chromium.** Set `BROWSER` to its path if it is not found.

```bash
git clone https://github.com/sofyan-rs/store-assets-template.git
cd store-assets-template
python3 install.py      # Windows: py install.py
```

`install.py` links the two skills, `store-assets` and `status-bar`, into `~/.claude/skills`; `git pull` updates them. Keep the
folder where it is, or run `install.py` again after you move it (delete the old links first). The first run of the
generator installs Pillow in its own folder (`~/.cache/store-assets`, on Windows `%LOCALAPPDATA%\store-assets`).

## Use

In Claude Code: `/store-assets`, or "make store screenshots for this app". By hand:

```bash
./store-assets init ~/code/my-app/store-assets --theme paper
# put captures in captures/phone, your icon at icon.png, edit store-assets.json
./store-assets build -c ~/code/my-app/store-assets/store-assets.json
```

On Windows, in PowerShell or cmd, write `.\store-assets.cmd` in place of `./store-assets`; in Git Bash it is the same as here.

Try it: `./store-assets build -c examples/dots/store-assets.json`, then open `examples/dots/out/*/contact_sheet.png`.

## Your own look

In `store-assets.json`, without new code: the accent colour, fonts, icon, sticker, words, and the layout of each slide
(straight, tilted, two devices, one device split in two, a lifted card). All fields: [config.md](references/config.md).

For another background and text style, ask Claude:

```text
Use /store-assets. Make a new theme for this app: washi paper with small ink stars, vermilion accent, centred text.
```

By hand, add an entry to `THEMES` in `engine/style.py`: a piece of CSS for `body` (colours), `.back` (background), `h1 .two`
(second line) and `.stamp` (sticker). Add its name to `INDENT` in the same file and to the `--theme` choices in `engine/cli.py`.

## Status bars only

Puts a clean iOS 27, iPadOS 27 or Android status bar on finished screenshots, a whole folder at a time (skill: `/status-bar`):

```bash
./store-assets statusbar ~/code/my-app/screenshots --out bars   # look at the compare.png it prints
./store-assets statusbar ~/code/my-app/screenshots --in-place   # --style ios, ipad, ios-old, ipad-old, android, android-old or none
```

## What is here

| Path | What |
|---|---|
| `SKILL.md` | What Claude reads: the steps and the choices |
| `status-bar/SKILL.md` | The second skill: status bars of existing screenshots |
| `references/` | [Config fields](references/config.md), [design and words](references/design.md), [clean captures](references/capture.md), [status bar shapes and sources](references/status-bars.md) |
| `install.py` | Links the skills into Claude Code |
| `store-assets`, `store-assets.cmd` | The command, for bash and for Windows; both run `store-assets.py` |
| `engine/` | The generator: `presets.py` (sizes), `style.py` (looks), `draw.py` (slides), `images.py` (cards), `statusbar.py` (status bars of any screenshot) |
| `examples/` | Two complete configs with captures, from Dotcash and Dotnote (demo data) |
| `assets/fonts/` | Geist, Geist Mono, Doto, and the basic letters of Inter for the iOS time, under the SIL Open Font License |
