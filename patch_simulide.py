#!/usr/bin/env python3
"""SimulIDE V2 Binary patchen: Kitty-Transparenz-Endstand aus dem Original.

Erzeugt aus der unveraenderten AppImage-Binary (simulide.orig)
die gepatchte Version mit denselben Bytes wie die im
Entwicklungsverlauf verifizierte simulide-kitty10.

Alle Aenderungen liegen im ThemeManager-Konstruktor der
Binary (Immediate-Werte, Dateioffset gleich virtuelle
Adresse, PIE). Je Site steht der Original-Byteblock zur
Gegenpruefung in der Tabelle; weicht die Eingabedatei ab
(andere Version), bricht das Skript ab statt falsch zu
patchen. Die Offsets gelten fuer die Binary aus
SimulIDE_2-R261223_Lin64.

Verwendung:
  python3 patch_simulide.py simulide.orig simulide-kitty10
  python3 patch_simulide.py simulide.orig aus.bin --canvas 221f35

--canvas RRGGBB setzt die Canvas-Fuellfarbe (darkColors[0]
und lightColors[0]). Standard ist (34,31,53) hex 221f35:
die an das Kitty-Fenster angeglichene Flaechenfarbe ueber
dem Uni-Hintergrund (35,30,60). Details in
docs/TRANSPARENZ-ANLEITUNG.md, Abschnitte 3 und 10.
"""
import sys

# (Dateioffset, Original-Bytes hex, Ziel-Bytes hex)
# Speicherreihenfolge der Immediates ist B, G, R, A.
SITES = [
    (0x164317, "281e1e", "351f22"),   # darkColors[0] Canvas dunkel
    (0x164322, "3a3030", "422e29"),   # darkColors[1] Raster
    (0x164342, "d2f0f0", "351f22"),   # lightColors[0] Canvas hell
    (0x1643a2, "2d2d2dff", "261b1a73"),  # QPalette-Basis
    (0x1643bf, "f0f0f0", "f5cac0"),   # WindowText aktiv
    (0x1643f8, "d0d0d0", "d6b1a9"),   # WindowText inaktiv
    (0x16442f, "e0f0f0", "f5cac0"),   # Text aktiv
    (0x164466, "c0d0d0", "d6b1a9"),   # Text inaktiv
    (0x1644a0, "606060", "684841"),   # Text deaktiviert
    (0x1644da, "e0f0f0", "f5cac0"),   # ButtonText aktiv
    (0x164511, "d0e0e0", "d6b1a9"),   # ButtonText inaktiv
    (0x16454b, "808080", "684841"),   # ButtonText deaktiviert
    (0x164585, "2e2525ff", "261b1a73"),  # Base inaktiv
    (0x1645bf, "281e1eff", "261b1a73"),  # Base aktiv
    (0x1645f6, "282828ff", "261b1a73"),  # Window aktiv
    (0x16462d, "323232ff", "422e2973"),  # Button aktiv
]
CANVAS_SITES = [0x164317, 0x164342]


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
            print("FEHLER: --canvas erwartet RRGGBB (6 Hex-Zeichen)")
            return 2
        int(canvas_hex, 16)  # wirft bei ungueltigen Zeichen
    data = bytearray(open(src_path, "rb").read())
    for offset, orig_hex, final_hex in SITES:
        want = bytes.fromhex(orig_hex)
        have = bytes(data[offset:offset + len(want)])
        if have != want:
            print(f"FEHLER: Site {hex(offset)} weicht ab: "
                  f"erwartet {orig_hex}, gefunden {have.hex()}")
            print("Die Eingabedatei ist nicht die erwartete "
                  "R261223-Binary. Nichts wurde veraendert.")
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
    print(f"geschrieben: {out_path} ({len(data)} Bytes)")
    print("naechster Schritt: Datei als simulide-kitty10 in")
    print("extracted/squashfs-root/usr/bin/ des Arbeitsordners legen")
    return 0


if __name__ == "__main__":
    sys.exit(main())
