# Corne 42 with Hyper and F13-F16

This configuration preserves Dawid's QWERTY and VI-navigation Miryoku layout from the November 2024 build. It targets ZMK v0.3.0, nice_nano_v2, and nice_view_adapter + nice_view on both halves.

The outer home-row key on each half holds Ctrl + Shift + Alt/Option + GUI/Command. These are ordinary held modifier keys, not tap-holds or toggles. The outer columns have these bindings on every layer:

| Position | Left | Right |
| --- | --- | --- |
| Top | F13 | F15 |
| Middle | Hyper | Hyper |
| Bottom | F14 | F16 |

F13-F16 send ordinary function-key presses. Assign their actions in your Mac shortcut or remapping setup. After flashing this firmware once, changing those Mac-side actions does not require rebuilding or reflashing. No Mac-side actions are assigned by this configuration.

All 36 original bindings remain in place. Hold the left Esc/Media thumb key and press apostrophe, immediately right of L on the base layer, to toggle display/external power.

`config/corne.conf` enables pointing support, which ZMK v0.3 requires for the existing `&mkp` mouse-button bindings. Keypad-based pointer movement is unchanged.

## Build on GitHub

The dedicated workflow is **Build Corne 42 Hyper - ZMK v0.3.0**, in `.github/workflows/build-corne42-hyper.yml`. It builds both halves and pins the ZMK release and Zephyr 3.5 build-image family. The existing generic workflows still use their original defaults. Use the dedicated workflow for this upgrade.

Pushing the `corne42-hyper-zmk-v0.3.0` branch runs this workflow automatically. It also supports manual dispatch after the workflow is available on the default branch. Building the files does not flash the keyboard.

## Checks

In a Git checkout with the original fork history, run:

```sh
python3 tests/verify_corne42.py
```

This compares all ten expanded layers against the original mapping at `a1f1eae0666b7b33ad789b10822297169754a349`, with the original QWERTY/VI build options. Only the six outer-column positions may change. It checks the exact F13-F16 and Hyper assignments.

`tests/hyper` is a ZMK native simulator test. From the pinned ZMK `app` directory, with its dependencies and native x86-64 toolchain installed:

```sh
./run-test.sh /absolute/path/to/miryoku_zmk/tests/hyper
```

It checks either Hyper key, overlapping presses of both keys, and release back to an unmodified key. Native simulator tests do not verify the physical switches, displays, Bluetooth, or battery operation.

After building both halves, check the generated keymaps, feature flags, and UF2 addresses:

```sh
python3 tests/verify_firmware.py /absolute/path/to/build/corne_left /absolute/path/to/build/corne_right
```

## Install and rollback

Keep the original left and right UF2 files. Connect one half at a time with a data-capable USB cable, double-tap its reset button to enter the nice!nano bootloader, and copy the matching left or right UF2 to the bootloader drive. Repeat for the other half. Flash both halves before testing the upgraded pair.

Use ordinary firmware images, not `settings_reset`. Do not clear Bluetooth bonds as part of this upgrade. Test typing from both halves, F13-F16 in your shortcut setup, each Hyper key with a shortcut, modifier release, displays, and battery-powered Bluetooth afterward.

To roll back, repeat the same process with the original matching UF2 on both halves. Firmware rollback does not restore a snapshot of Bluetooth bonds or other persistent settings.

The intermittent Mac Bluetooth reconnection problem has not been reproduced. This upgrade is not a confirmed fix for it.

References: [ZMK v0.3.0](https://github.com/zmkfirmware/zmk/releases/tag/v0.3.0), [ZMK modifiers](https://zmk.dev/docs/keymaps/modifiers), [flashing firmware](https://zmk.dev/docs/user-setup#flashing-uf2-files).
