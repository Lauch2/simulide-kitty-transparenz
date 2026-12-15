#!/usr/bin/env bash
# Kitty transparency for SimulIDE V2 (patched, native Wayland).
#
# Like kitty background_opacity 0.45: only the background is
# semi-transparent (alpha 115 = 0.45), text and icons stay
# fully opaque. Implementation in three layers, all under /tmp:
#   1. Binary patch: canvas and palette background colors to
#      alpha 115 (usr/bin/simulide in the extracted tree,
#      original as simulide.orig, alpha-0 version as
#      simulide-alpha0).
#   2. kitty.qss: widget surfaces transparent, so the tinted
#      palette/canvas provides the 0.45 background. Menus and
#      popups stay almost opaque (readability).
#   3. Native Wayland instead of XWayland: load system Qt
#      5.15.19 first (/usr/lib before the /tmp package in
#      LD_LIBRARY_PATH) plus the Wayland plugin from
#      /tmp/simulide-v2/wayland-pkg. The bundled Qt 5.15.3 of
#      the AppImage cannot load the 5.15.19 plugin
#      (crash/load failure, tested).
# No window opacity needed: Hyprland opacity stays 1.0,
# the transparency lives in the painted background colors.
#
# Start: /tmp/simulide-v2/run-kitty-transparent.sh
# Stop:  close the window. Log: kitty-transparent.log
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
echo "Kitty mode SimulIDE V2 started (PID $APP_PID), waiting for window ..."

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
    print("ERROR: no window (see kitty-transparent.log)", file=sys.stderr)
    sys.exit(1)
print("Window:", win.get("title"), "| xwayland:", win.get("xwayland"), "| pid:", win.get("pid"))
if win.get("xwayland"):
    print("WARNING: window is XWayland, not native Wayland - background alpha will not apply as intended.", file=sys.stderr)
else:
    print("Kitty transparency active (background alpha 0.45, text opaque).")
PYEOF
