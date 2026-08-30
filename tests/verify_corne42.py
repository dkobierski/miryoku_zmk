#!/usr/bin/env python3
"""Compare all 10 expanded layers with the original QWERTY/VI keymap."""

import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = "a1f1eae0666b7b33ad789b10822297169754a349"
MAPPING = "miryoku/mapping/42/corne.h"
OUTER_BINDINGS = {
    0: ("kp", "F13"),
    12: ("kp", "LC(LS(LA(LGUI)))"),
    24: ("kp", "F14"),
    11: ("kp", "F15"),
    23: ("kp", "LC(LS(LA(LGUI)))"),
    35: ("kp", "F16"),
}


def expanded_layers(mapping, options):
    source = options + "\n" + mapping + "\n" + r'''
#include "miryoku/miryoku.h"
#define MIRYOKU_X(LAYER, STRING) BEGIN_##LAYER U_MACRO_VA_ARGS(MIRYOKU_LAYERMAPPING_##LAYER, MIRYOKU_LAYER_##LAYER) END_##LAYER
MIRYOKU_LAYER_LIST
'''
    compiler = shutil.which("clang") or shutil.which("gcc")
    if compiler is None:
        raise RuntimeError("Install clang or gcc to expand the keymap headers")
    output = subprocess.check_output(
        [compiler, "-E", "-P", "-x", "assembler-with-cpp", "-I", str(ROOT), "-"],
        input=source,
        text=True,
    )
    return {
        name: [(behavior, " ".join(args.split())) for behavior, args in
               re.findall(r"&(\w+)\s*([^&]*)", body)]
        for name, body in re.findall(r"BEGIN_(\w+)\s+(.*?)\s+END_\1", output, re.S)
    }


baseline_mapping = subprocess.check_output(
    ["git", "show", f"{ORIGINAL}:{MAPPING}"], cwd=ROOT, text=True
)
baseline = expanded_layers(
    baseline_mapping, "#define MIRYOKU_ALPHAS_QWERTY\n#define MIRYOKU_NAV_VI"
)
current = expanded_layers(
    (ROOT / MAPPING).read_text(), '#include "miryoku/custom_config.h"'
)
assert len(current) == 10 and current.keys() == baseline.keys()
for name, bindings in current.items():
    assert len(bindings) == 42, (name, len(bindings))
    for position, binding in enumerate(bindings):
        expected = OUTER_BINDINGS.get(position, baseline[name][position])
        assert binding == expected, (name, position, binding, expected)
    print(f"PASS {name}: 36 original bindings preserved, 2 Hyper keys, F13-F16")

assert current["MEDIA"][22] == ("ext_power", "EP_TOG")
assert current["BASE"][36] == ("u_lt", "6 ESC")
print("PASS: Esc/Media + apostrophe remains the external-power toggle")
