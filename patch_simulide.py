#!/usr/bin/env python3
"""Patch the SimulIDE binary: Kitty transparency end state from the original.

Produces from the untouched AppImage binary (simulide.orig)
the patched version with exactly the bytes of the verified
simulide-kitty11 from the development history (kitty10 plus
the icon-whitening patch in ThemeManager::invertPixmap).

All changes sit in the ThemeManager constructor of the
binary (immediate values, file offset equals virtual
address, PIE). Every site carries its original byte block
for verification in the table; if the input file differs
(different version), the script aborts instead of patching
wrongly. The offsets apply to the binary from
SimulIDE_2-R261223_Lin64.

Usage:
  python3 patch_simulide.py simulide.orig simulide-kitty11
  python3 patch_simulide.py simulide.orig out.bin --canvas 221f35

--canvas RRGGBB sets the canvas fill color (darkColors[0]
and lightColors[0]). Default is (34,31,53), hex 221f35:
the surface color matched to the neighboring kitty window
over the (35,30,60) solid background. Details in
docs/TRANSPARENCY-GUIDE.md, sections 3 and 10.
"""
import sys

# (file offset, original bytes hex, target bytes hex)
# Immediate memory order is B, G, R, A.
SITES = [
    (0x164317, "281e1e", "351f22"),   # darkColors[0] canvas dark
    (0x164322, "3a3030", "422e29"),   # darkColors[1] grid
    (0x164342, "d2f0f0", "351f22"),   # lightColors[0] canvas light
    (0x1643a2, "2d2d2dff", "261b1a73"),  # QPalette base
    (0x1643bf, "f0f0f0", "f5cac0"),   # WindowText active
    (0x1643f8, "d0d0d0", "d6b1a9"),   # WindowText inactive
    (0x16442f, "e0f0f0", "f5cac0"),   # Text active
    (0x164466, "c0d0d0", "d6b1a9"),   # Text inactive
    (0x1644a0, "606060", "684841"),   # Text disabled
    (0x1644da, "e0f0f0", "f5cac0"),   # ButtonText active
    (0x164511, "d0e0e0", "d6b1a9"),   # ButtonText inactive
    (0x16454b, "808080", "684841"),   # ButtonText disabled
    (0x164585, "2e2525ff", "261b1a73"),  # Base inactive
    (0x1645bf, "281e1eff", "261b1a73"),  # Base active
    (0x1645f6, "282828ff", "261b1a73"),  # Window active
    (0x16462d, "323232ff", "422e2973"),  # Button active
]
CANVAS_SITES = [0x164317, 0x164342]

# Icon whitening in ThemeManager::invertPixmap (kitty11):
# bypass both gray checks and turn the alpha mask into an
# OR with 0x00FFFFFF, so every non-transparent pixel becomes
# pure white with its alpha preserved. Sites (offset, orig
# bytes, target bytes):
ICON_SITES = [
    (0x164862, "74", "eb"),          # je gray-check 1 to jmp
    (0x1648ad, "75", "90"),          # jne gray-check 2 to nop (1)
    (0x1648ae, "b5", "90"),          # jne gray-check 2 to nop (2, rel8 byte)
    (0x1648c7, "25000000ff", "0dffffff00"),  # and alpha mask to or white
]



def main():
    if len(sys.argv) not in (3, 5):
        print(__doc__)
        return 2
    src_path, out_path = sys.argv[1], sys.argv[2]
    canvas_hex = None
    if len(sys.argv) == 5:
        if sys.argv[3] != "--canvas":
            print(__doc__)
            return 2
        canvas_hex = sys.argv[4].lower()
        if len(canvas_hex) != 6:
            print("ERROR: --canvas expects RRGGBB (6 hex digits)")
            return 2
        int(canvas_hex, 16)  # raises on invalid characters
    data = bytearray(open(src_path, "rb").read())
    for offset, orig_hex, final_hex in SITES:
        want = bytes.fromhex(orig_hex)
        have = bytes(data[offset:offset + len(want)])
        if have != want:
            print(f"ERROR: site {hex(offset)} differs: "
                  f"expected {orig_hex}, found {have.hex()}")
            print("The input file is not the expected "
                  "R261223 binary. Nothing was changed.")
            return 1
        repl = bytes.fromhex(final_hex)
        data[offset:offset + len(repl)] = repl
    for offset, orig_hex, final_hex in ICON_SITES:
        want = bytes.fromhex(orig_hex)
        have = bytes(data[offset:offset + len(want)])
        if have != want:
            print(f"ERROR: icon site {hex(offset)} differs: "
                  f"expected {orig_hex}, found {have.hex()}")
            return 1
        repl = bytes.fromhex(final_hex)
        data[offset:offset + len(repl)] = repl
    if canvas_hex is not None:
        r = int(canvas_hex[0:2], 16)
        g = int(canvas_hex[2:4], 16)
        b = int(canvas_hex[4:6], 16)
        for offset in CANVAS_SITES:
            data[offset] = b
            data[offset + 1] = g
            data[offset + 2] = r
    with open(out_path, "wb") as fh:
        fh.write(bytes(data))
    print(f"written: {out_path} ({len(data)} bytes)")
    print("next step: place the file as simulide-kitty11 in")
    print("extracted/squashfs-root/usr/bin/ of the work directory")
    return 0


if __name__ == "__main__":
    sys.exit(main())
