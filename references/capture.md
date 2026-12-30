# Captures

Same demo data in every capture, in the listing's language and currency, on the same day: totals must agree between
pictures. Use content that looks lived-in, nothing over budget or broken, and no real person's records.

## Safety

- Use a simulator or emulator. Installing or clearing a debug build on a phone can wipe its owner's data.
- Check the bundle ID or package before you install: a build with the real ID replaces the installed app.
- Boot one simulator at a time unless the user says otherwise, and shut down what you started.
- Remove demo apps, test runners and status bar overrides at the end. Look at what a widget or stack holds before you
  delete it.

## iOS simulator

Only on a Mac. On Windows and Linux, use an Android emulator, or captures someone made on a Mac.

```bash
xcrun simctl boot <udid> && xcrun simctl bootstatus <udid>
xcrun simctl status_bar <udid> override --time 9:41 --batteryState discharging --batteryLevel 100 --wifiBars 3 --cellularBars 4
xcrun simctl launch <udid> <bundle id> -AppleLanguages "(en)" -AppleLocale en_US
xcrun simctl io <udid> screenshot home.png
```

- `--batteryState charged` draws a charging battery; `discharging` at 100 does not.
- A simulator with another region writes 09.41: use the `clock` status bar mode.
- iPhone Duo: `XCUIDevice.shared.hinge?.angle` in an XCUITest folds it (0) and opens it (`.pi`). `simctl io screenshot`
  needs `--display=1` (outside) or `--display=3` (inside). The inside comes out sideways: turn it upright.
- To move through screens, a small XCUITest that taps by label and writes `XCUIScreen.main.screenshot()` is steadier than
  coordinates. Relaunch before the first shot, or it catches the launch animation.
- The widget gallery shows sample figures. Add the widgets to a home screen and crop them there.

## Android emulator

`adb` is in the SDK's `platform-tools`: `~/Library/Android/sdk` (Mac), `~/Android/Sdk` (Linux), `%LOCALAPPDATA%\Android\Sdk`
(Windows). In PowerShell 5, `> home.png` breaks the picture: use Git Bash or cmd, or `screencap -p /sdcard/s.png` and `adb pull`.

```bash
adb -s emulator-5554 shell settings put global sysui_demo_allowed 1
adb -s emulator-5554 shell am broadcast -a com.android.systemui.demo -e command clock -e hhmm 0941
adb -s emulator-5554 shell am broadcast -a com.android.systemui.demo -e command battery -e level 100 -e plugged false
adb -s emulator-5554 shell am broadcast -a com.android.systemui.demo -e command notifications -e visible false
adb -s emulator-5554 exec-out screencap -p > home.png
```

- Give `-s` every time, so a plugged-in phone is never touched.
- Demo mode can end after a theme change; check the clock in each capture.
- Heads-up notifications still show in demo mode. Look at every capture before you use it.
