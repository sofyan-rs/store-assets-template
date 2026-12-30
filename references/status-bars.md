# Status bars: where the shapes come from

`engine/statusbar.py` draws every bar in code. No Apple artwork or font is in this repository.

## iOS 27 and iPadOS 27 (`ios`, `ipad`)

Measured on Apple's devices on 30 December 2026, in points:

| | iPhone | iPad |
|---|---|---|
| Battery: solid, no outline | 27.7 x 14, radius 4.5 | 24 x 12, radius 3.8 |
| Cap: half-moon, 1 pt after the battery | 1.9 x 4.7 | 1.9 x 4.7 |
| Signal: 4 bars with fully round ends | 3.6 wide, every 5.9; 6.8, 8.8, 11.4, 14 high | 2.75 wide, every 4.5; 5.7, 7.4, 9.5, 11.4 high |
| Wifi: 2 arcs with round ends, a wedge with round corners | 19.1 x 14 | 14.8 x 10.8 |
| Signal to wifi, wifi to battery | 7.1, 7.5 | 5.4, 5.6 |
| Time: height of the digits, weight | 12.4, semibold | 9.9, medium |
| Places on the device | time centred at 18.7% of the width, battery ends 8.8% from the edge | 26 pt from both edges |

Two things are ours, not Apple's:

- The place of the iPhone's time. Without an island in the picture, the time of the device looks pushed inward. So `ios`
  starts it 8.8% from the left, as far as the battery ends from the right. The place of the device comes back in a frame
  with `"camera": "island"`, and with `statusbar --island`.
- The size on tablets. A real iPad's bar is hard to read in a store picture. So `ipad` draws the iPhone's shapes and
  weight about as large as `ipad-old`, 1.7 times the device. For the size of a real iPad, give `--scale` the long side of
  the picture divided by 4700: 0.585 for 2752 pixels.

Signal, wifi and time stand on one line on the iPhone; the battery goes 0.65 pt lower. Light and dark bars differ only in
colour: all black or all white.

Sources:

- Apple's App Store screenshots at full size: Notes (id1110145109; iPhone 1290 x 2796, iPad 2752 x 2064), used for the
  numbers, and Journal (id6447391597) and Apple Sports (id6446788829, white on green; the file name says iOS27).
- apple.com/os/ios and apple.com/os/ipados, the pages of iOS 27 and iPadOS 27: the same shapes, black and white.
- A dark iPhone capture from the owner of this repository. The battery's body is about 3% shorter there; the rest agrees.

Not settled:

- The status icon tables of Apple's iOS 27 and iPadOS 27 user guides still show the outlined battery and square bars. The
  screenshots were followed.
- Apple does not name the system of the Notes and Journal screenshots. They match the pictures on the iOS 27 pages.
- Apple's iOS 27 design kit (Figma, Sketch) needs an account and was not opened.
- A video says the icons became smaller in iOS 27.2.1. No capture was found to measure that.
- The numbers come from one iPhone and one iPad size. On other iPhones they grow with the screen, which is an estimate.
- The time is set in Inter, the nearest open font to SF Pro, with the colon raised as iOS does. SF Pro may not be shipped.

An iPad with a mobile plan shows signal bars too: `--style ios` on a tablet picture draws them.

## Android (`android`)

See the note at the top of `engine/statusbar.py`.
