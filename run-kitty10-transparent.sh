#!/usr/bin/env bash
# Kitty-Transparenz fuer SimulIDE V2 (gepatcht, natives Wayland).
#
# Wie Kitty background_opacity 0.45: Nur der Hintergrund ist
# halbtransparent (Alpha 115 = 0.45), Text und Icons bleiben
# voll deckend. Umsetzung in drei Schichten, alles in /tmp:
#   1. Binary-Patch: Canvas- und Palette-Hintergrundfarben auf
#      Alpha 115 (usr/bin/simulide im extrahierten Baum,
#      Original als simulide.orig, Alpha-0-Version als
#      simulide-alpha0).
#   2. kitty.qss: Widget-Flaechen transparent, so dass die
#      getoente Palette/Canvas den 0.45-Hintergrund liefert.
#      Menues/Popups bleiben fast deckend (Lesbarkeit).
#   3. Natives Wayland statt XWayland: System-Qt 5.15.19 zuerst
#      laden (/usr/lib vor dem /tmp-Paket in LD_LIBRARY_PATH)
#      plus Wayland-Plugin aus /tmp/simulide-v2/wayland-pkg.
#      Die gebuendelte Qt 5.15.3 des AppImages kann das 5.15.19
#      Plugin nicht laden (Absturz/Load-Fehler, getestet).
# Keine Fenster-Opacity noetig: Hyprland-Opacity bleibt 1.0,
# die Transparenz steckt in den gemalten Hintergrundfarben.
#
# Start: /tmp/simulide-v2/run-kitty-transparent.sh
# Stop:  Fenster schliessen. Log: kitty-transparent.log
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$HERE/extracted/squashfs-root"
PKG="$HERE/wayland-pkg/extracted-wayland"
BIN="$ROOT/usr/bin/simulide"

export SIMULIDE_REAL_HOME="${SIMULIDE_REAL_HOME:-$HOME}"
export HOME="$HERE/home"
export XDG_DATA_HOME="$HERE/xdg-data"
export XDG_CONFIG_HOME="$HERE/xdg-config"
export QT_QPA_PLATFORM=wayland
export LD_LIBRARY_PATH="/usr/lib:$PKG/usr/lib"
export QT_PLUGIN_PATH="$PKG/usr/lib/qt/plugins:/usr/lib/qt/plugins"
cp "$ROOT/usr/bin/simulide-kitty10" "$BIN" 2>/dev/null || true
chmod +x "$BIN" 2>/dev/null || true
mkdir -p "$HOME" "$XDG_DATA_HOME/simulide" "$XDG_CONFIG_HOME"

INI="$XDG_DATA_HOME/simulide/simulide.ini"
if [ ! -f "$INI" ]; then
    cp "$SIMULIDE_REAL_HOME/.local/share/simulide/simulide.ini" "$INI" 2>/dev/null || true
fi
if [ -f "$INI" ] && ! grep -q '^theme=' "$INI"; then
    sed -i 's/^\[General\]$/[General]\ntheme=1/' "$INI"
fi

BEFORE="$HERE/.kitty-before-addrs"
hyprctl clients -j 2>/dev/null | python3 -c "import json,sys; [print(c.get('address','')) for c in json.load(sys.stdin) if c.get('class')=='simulide']" > "$BEFORE" || true

setsid "$BIN" -stylesheet "$HERE/kitty.qss" >"$HERE/kitty-transparent.log" 2>&1 < /dev/null &
APP_PID=$!
echo "Kitty-Modus SimulIDE V2 gestartet (PID $APP_PID), warte auf Fenster ..."

APP_PID="$APP_PID" BEFORE="$BEFORE" python3 - <<'PYEOF'
import json, os, subprocess, sys, time
app_pid = os.environ.get("APP_PID", "")
try:
    before = {l.strip() for l in open(os.environ["BEFORE"]) if l.strip()}
except Exception:
    before = set()
def clients():
    r = subprocess.run(["hyprctl", "clients", "-j"], capture_output=True, text=True, timeout=10)
    try:
        return json.loads(r.stdout)
    except Exception:
        return []
win = None
for _ in range(150):
    time.sleep(0.2)
    for c in clients():
        if c.get("class") != "simulide":
            continue
        if str(c.get("pid")) == app_pid or c.get("address") not in before:
            win = c
            break
    if win:
        break
if not win:
    print("FEHLER: kein Fenster (siehe kitty-transparent.log)", file=sys.stderr)
    sys.exit(1)
print("Fenster:", win.get("title"), "| xwayland:", win.get("xwayland"), "| pid:", win.get("pid"))
if win.get("xwayland"):
    print("WARNUNG: Fenster ist XWayland, kein natives Wayland - dann greift die Hintergrund-Alpha nicht wie vorgesehen.", file=sys.stderr)
else:
    print("Kitty-Transparenz aktiv (Hintergrund Alpha 0.45, Text deckend).")
PYEOF
