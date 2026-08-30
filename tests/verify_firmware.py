#!/usr/bin/env python3
"""Check compiled Corne DTS, feature flags, and UF2 application boundaries."""

import re
import struct
import sys
from pathlib import Path


def verify(build_dir, central):
    zephyr = build_dir / "zephyr"
    config = (zephyr / ".config").read_text().splitlines()
    for flag in (
        "BOARD_NICE_NANO_V2", "ZMK_SPLIT", "ZMK_DISPLAY", "LS0XX",
        "ZMK_EXT_POWER", "ZMK_POINTING", "BT", "SETTINGS",
    ):
        assert f"CONFIG_{flag}=y" in config, (build_dir, flag)
    assert ("CONFIG_ZMK_SPLIT_ROLE_CENTRAL=y" in config) == central
    if central:
        assert "CONFIG_ZMK_BEHAVIOR_MOUSE_KEY_PRESS=y" in config

    dts = (zephyr / "zephyr.dts").read_text()
    layers = {}
    for name, body in re.findall(
        r'\b([A-Z]+)\s*\{\s*display-name\s*=\s*"[^"]+";\s*bindings\s*=\s*<(.*?)>;',
        dts, re.S,
    ):
        layers[name] = [
            (behavior, tuple(int(value, 0) for value in args.split()))
            for behavior, args in re.findall(r"&(\w+)\s*([^&]*)", body)
        ]
    assert len(layers) == 10, (build_dir, layers.keys())
    for name, bindings in layers.items():
        assert len(bindings) == 42, (name, len(bindings))
        for index in (12, 23):
            assert bindings[index] == ("kp", (0x070700E3,)), (name, index)
        for index, keycode in {0: 0x70068, 24: 0x70069, 11: 0x7006A, 35: 0x7006B}.items():
            assert bindings[index] == ("kp", (keycode,)), (name, index)
    assert [binding[1] for binding in layers["BASE"][1:6]] == [
        (0x70014,), (0x7001A,), (0x70008,), (0x70015,), (0x70017,),
    ]
    assert layers["NAV"][18:22] == [
        ("kp", (0x70050,)), ("kp", (0x70051,)),
        ("kp", (0x70052,)), ("kp", (0x7004F,)),
    ]
    assert layers["MEDIA"][22] == ("ext_power", (2,))

    data = (zephyr / "zmk.uf2").read_bytes()
    assert data and len(data) % 512 == 0
    count = len(data) // 512
    addresses = []
    for index in range(count):
        block = data[index * 512:(index + 1) * 512]
        magic1, magic2, flags, address, size, number, total, family = struct.unpack_from("<8I", block)
        assert (magic1, magic2) == (0x0A324655, 0x9E5D5157)
        assert struct.unpack_from("<I", block, 508)[0] == 0x0AB16F30
        assert flags == 0x2000 and family == 0xADA52840
        assert size == 256 and number == index and total == count
        assert 0x26000 <= address < address + size <= 0xEC000
        addresses.append(address)
    assert addresses == list(range(0x26000, 0x26000 + count * 256, 256))
    print(f"PASS {build_dir.name}: 10 layers, Hyper, F13-F16, display, pointing, role, and {count} UF2 blocks")


if len(sys.argv) != 3:
    sys.exit("Usage: verify_firmware.py LEFT_BUILD_DIRECTORY RIGHT_BUILD_DIRECTORY")
verify(Path(sys.argv[1]), central=True)
verify(Path(sys.argv[2]), central=False)
