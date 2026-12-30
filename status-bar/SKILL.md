---
name: status-bar
description: Replace the status bar of existing screenshots with a clean iOS, iPad or Android one (9:41, full signal, wifi and battery), or an empty one, for one file or a whole folder. Use when the user asks to change, clean, fix or unify the status bar of screenshots, "ganti status bar", "statusbar jadi iOS", "statusbarnya rapihin", or when screenshots show charging, notifications, a carrier name or a random time.
---

# Status bar

Changes the bar in finished screenshots. The app below it is not touched. For full store pictures (frames, headlines), use the `store-assets` skill.

The command belongs to the `store-assets` skill, which is installed together with this one:

```bash
SA=~/.claude/skills/store-assets/store-assets   # PowerShell: $SA = "$HOME\.claude\skills\store-assets\store-assets.cmd", then & $SA …
"$SA" statusbar path/to/folder --out <temporary folder>   # try first
"$SA" statusbar path/to/folder --in-place                 # then write over the files
```

## Steps

1. Look at one or two of the pictures. Check that they are plain screenshots: the tool expects the bar at the very top edge, not inside a device frame.
2. Run with `--out` to a temporary folder.
3. Open the `compare.png` it prints: before on the left, after on the right. Look for a cut title, leftovers of the old bar, and icons on top of app content.
4. Run again with `--in-place` when the user wants the files themselves changed. If they are not in git, say where the printed originals are; that folder is temporary.
5. Tell the user which files changed. Do not commit unless asked.

## Options

| Option | Use |
|---|---|
| `--style ios\|ipad\|ios-old\|ipad-old\|android\|android-old\|none` | Default: `ios` for phones, `ipad` for tablets: the look of iOS 27, with a solid battery and round ends. `ios-old` and `ipad-old` have the outlined battery of iOS 26 and before. `android` is the look since Android 16 QPR1 (also 17): signal bars, wifi, battery lying down. `android-old` has the wedges and the standing battery |
| `--time 9:41` | Another time |
| `--date "Wed Dec 30"` | iPad only, next to the time. An American iPad writes `--time "9:41 AM"` |
| `--height N` | Height of the old bar in pixels, when it is found wrong |
| `--lift N` | Adds N rows at the top, when the old bar is too low. The picture gets taller, so do not use it where the size is fixed |
| `--scale`, `--margin` | Size of the icons, distance to the sides. Left out, `ios` has the size of a real iPhone, and `ipad` is drawn larger than on a real iPad, to be read in a store picture (real size: `--scale` = long side in pixels / 4700, so 0.585 for 2752). The time starts as far from the left as the battery ends from the right |
| `--island` | `ios` only: the time further in, where a real iPhone has it beside the Dynamic Island. For pictures that go into a frame with an island |

Files of one screen size get the same icon size and position, so run a set together, not one by one.

## Limits

- The bar must have one plain colour. Over a photo, a map or a gradient, take the screenshot again (`references/capture.md` in the repository shows how to set a clean bar on a simulator or a phone).
- Only `.png` files are read from a folder.
- A Dynamic Island or camera hole in the old bar is removed, not kept.
- An iOS bar on an Android app is a look for the README or a mockup. For a Google Play listing, tell the user once that `--style android` is the literal choice, then do what they want.
