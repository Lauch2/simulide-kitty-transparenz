# SimulIDE V2 Kitty Transparency

Reproducible setup: SimulIDE 2 (AppImage) with a
semi-transparent background in the kitty style, finally
matched to the display color of the kitty window open
next to it (same surface color over every background).
Every step was measured on a running installation; the
full reasoning behind each step, all dead ends, and the
generalization to other transparency values are in
docs/TRANSPARENCY-GUIDE.md. The architecture of the
program surface itself is described in
docs/UI-STRUCTURE.md.

Result upfront (measured, iteration 21):
- Over solid background (35,30,60) every surface (bars,
  tab bar, search, tree, editor, info, log) reads
  (33,30,51) to canvas (35,31,55) versus kitty
  (34,31,53) - deviation one to two points.
- Over bright and dark solid backgrounds the see-through
  surfaces stay exactly level with kitty; only the
  canvas fill and the tree scrollbar track deviate as
  opaque paint paths (quantified in the guide).

## Prerequisites

- Linux with Hyprland and kitty (this guide was written
  for that combination; the patch and stylesheet
  mechanics are desktop-independent).
- System Qt 5.15.19 (Arch package qt5-base), Python 3
  with PIL only for the optional measurement tests.
- SimulIDE 2 AppImage, file name
  SimulIDE_2-R261223_Lin64 (download via simulide.com).
  The patch offsets apply to exactly this binary.
- Arch package qt5-wayland 5.15.19+kde+r55-1 from the
  extra repo (fetched as a file into /tmp only, nothing
  is installed):
  https://geo.mirrorservice.org/sites/ftp.archlinux.org/extra/os/x86_64/qt5-wayland-5.15.19+kde+r55-1-x86_64.pkg.tar.zst

## Work directory layout

Called WORKDIR below; the launcher is built relative to
its own location and works in any directory as long as
the structure matches:

- WORKDIR/ (clone or copy this repo)
- WORKDIR/extracted/squashfs-root/ (extracted AppImage)
- WORKDIR/wayland-pkg/extracted-wayland/ (extracted
  qt5-wayland package)

## Step 1: Extract the AppImage

Run the AppImage with its extract switch in the
extracted folder - it creates squashfs-root with
usr/bin/ (the binary), usr/lib (bundled Qt 5.15.3) and
usr/plugins (XCB only). Save the binary there as
WORKDIR/extracted/squashfs-root/usr/bin/simulide.orig
(a copy, leave it untouched). The bundled tarball with
data/ and examples/ is read by the program from the
AppImage context at runtime; in the extracted tree the
data from the extraction is present alongside.

## Step 2: Provide the Wayland plugin

The bundled Qt 5.15.3 cannot load the modern Wayland
plugin (tested: crash). Therefore only extract the
qt5-wayland package into the local directory - the
resulting structure must look like this:
WORKDIR/wayland-pkg/extracted-wayland/usr/lib/qt/plugins/
with the platforms folder inside. Nothing is installed;
at runtime the system Qt 5.15.19 provides the libraries
and the /tmp plugin provides the Wayland backend.

## Step 3: Patch the binary

Build the target binary from the original (16 color
sites in the ThemeManager constructor, see guide
section 3):

    python3 patch_simulide.py \
      extracted/squashfs-root/usr/bin/simulide.orig \
      extracted/squashfs-root/usr/bin/simulide-kitty11

The script verifies every site against the original
bytes and aborts if the input does not match. With
--canvas RRGGBB (6 hex digits, e.g. --canvas 221f35)
the canvas fill color can be set for a different
target tone; the default is the kitty-matched value
(34,31,53) from the guide. The script also includes the
icon-whitening patch (iteration 22 in the guide): every
ThemeManager icon, including the component list glyphs,
is drawn as a flat white silhouette.

## Step 4: Start

Close any running SimulIDE instance, delete
backup.sim2 in the work directory, then:

    ./run-kitty11-transparent.sh

The launcher copies the patched version into the slot
usr/bin/simulide, redirects HOME and the XDG paths
into the sandbox under WORKDIR (the simulide.ini lives
only there, theme=1 is seeded), starts natively under
Wayland with kitty.qss and reports the window. It sets
no Hyprland opacity - the transparency lives in the
painted colors (patch plus stylesheet plus the main
window layer rgba(25,26,36,0.32)).

## Step 5: Verification (optional, recommended)

As in guide section 7: set solid backgrounds via
swaybg in color mode (WAYLAND_DISPLAY must be
wayland-1, otherwise swaybg does not paint), capture
both windows with grim and evaluate the surface
medians with measure-areas945.py (945 geometry) or
measure-areas.py (1902 geometry). Expectation over
solid (35,30,60): kitty (34,31,53), SimulIDE surfaces
(33,30,51) to (35,31,55). Afterwards restore the
original background (swaybg with the command from
your own Hyprland config, typically swaybg -i with
the wallpaper file).

## Optional: install system-wide

Instead of the /tmp slot binary, the adjusted build can
become the installed simulide: copy the patched binary
to /opt/simulide-v2-kitty/usr/bin/simulide (plus its
usr/translations folder, the wayland-pkg tree and
kitty.qss next to it) and put a small wrapper script
as /usr/local/bin/simulide that executes it with
QT_QPA_PLATFORM=wayland, LD_LIBRARY_PATH and
QT_PLUGIN_PATH pointing at the /tmp wayland package
copies and -stylesheet kitty.qss. Seed theme=1 in the
real simulide.ini once. /usr/local/bin precedes
/usr/bin in PATH, so the plain simulide command (and
the desktop entry) then start the adjusted version;
removing the wrapper restores the package binary.
Also copy the current compList.xml into the real
config folder (~/.local/share/simulide/) if an old
compList.ini is present there - with the old config
the passive/active list icons are created after the
theme application and stay dark (guide section 11).

## Other transparency values

Kitty side: change background_opacity in kitty.conf.
SimulIDE side: the effective opacity of the stack
follows the main window layer in kitty.qss (last
QMainWindow rule in the file). Two solid measurements
(one dark, one bright background) give the effective
opacity and effective color of both windows; from the
calibration table in the guide (section 10)
interpolate the layer, set the canvas RGB to the
kitty tone over the reference background (step 3 with
--canvas), and the tree scrollbar grip color to
1.05 times the target tone. Full formulas, worked
example and error list: docs/TRANSPARENCY-GUIDE.md
sections 8 to 11.

## File overview

- README.md: this guide.
- patch_simulide.py: build the binary from the original.
- run-kitty11-transparent.sh: start (slot copy,
  sandbox, Wayland environment, window wait).
- kitty.qss: stylesheet (539 lines, iterations 1 to
  21 as appends; effective final rules in guide
  appendix B). Only ever append at the end, never
  treat middle blocks as solely effective.
- measure-areas945.py, measure-areas.py, measure2.py:
  surface measurement from screenshot medians.
- docs/TRANSPARENCY-GUIDE.md: full derivation, all
  measured values, dead ends, reproduction recipe
  for arbitrary transparency.
- docs/UI-STRUCTURE.md: architecture of the SimulIDE
  surface (classes, layout, ThemeManager colors) as
  background knowledge.

## Troubleshooting (short form)

- Window is XWayland: check LD_LIBRARY_PATH order
  (system Qt first), QT_QPA_PLATFORM must be wayland.
  Details: guide section 11.
- Old binary runs despite new launcher: previous
  instance was not closed (slot copy fails silently).
  Compare md5sum of slot and patch file.
- Measurement without surface color or index error:
  window geometry changed; choose boxes for the
  current geometry (guide appendix C).
- Solid background stays black: swaybg started
  without WAYLAND_DISPLAY. Restart with
  WAYLAND_DISPLAY set and verify the desktop pixel.

License note: SimulIDE itself is AGPL-3.0; this repo
contains no SimulIDE program code, only a byte patch
script for the official binary, a stylesheet and docs.
