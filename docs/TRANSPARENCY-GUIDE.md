# SimulIDE Transparency: Complete Guide

How the SimulIDE V2 interface in /tmp was step by step
matched to kitty transparency and then to the color of
the open kitty window, which mechanisms carry, which
turned out ineffective, and how the same procedure
reproduces for arbitrary other transparency values
(your kitty and SimulIDE target tone). Every number in
this document is a measured value from the course
(screenshot medians over solid backgrounds), unless
marked as interpolation.

Short form of the end state (as of iteration 21):
- Start: /tmp/simulide-v2/run-kitty11-transparent.sh
- Binary in the slot: simulide-kitty11 (canvas RGB (34,31,53),
  icons flat white, see iteration 22 below)
- Stylesheet: /tmp/simulide-v2/kitty.qss (539 lines,
  append-only growth, effective rules see appendix B)
- Main window layer: rgba(25,26,36,0.32) (iteration 21)
- Result over solid (35,30,60): every surface (33,30,51)
  to (35,31,55) versus kitty (34,31,53).

Companion architecture documentation of the program
surface itself: UI-STRUCTURE.md in the same folder.

## 1. Starting point and binaries used

Two SimulIDE lines are available:
- System package simulide 1.1.0_SR2-3 (Artix), runs
  against system Qt 5.15.19 as an XWayland window. No
  ThemeManager, canvas fill hardcoded (240,240,210).
  Not used for the transparency work (no dark palette,
  no foothold except QSS).
- SimulIDE_2-R261223_Lin64 (official download, AppImage
  with attached tarball). This binary is used: it
  contains the ThemeManager with dark palette and can
  be adjusted byte-wise in the extracted tree.

Extraction (once, everything under /tmp/simulide-v2):
- The .AppImage contains a SquashFS part. Extracted
  with the AppImage built-in extraction mechanism into
  extracted/squashfs-root. Result: usr/bin/simulide
  (the actual binary, approx. 11.5 MB, PIE, not
  stripped, symbols present), usr/lib with bundled
  Qt 5.15.3 as shared libraries, usr/plugins with only
  the XCB platform plugin (libqxcb.so), qt.conf points
  to usr/plugins. No Wayland plugin in the AppImage.
- The bundled tarball simulide_2.0.0-261223.tar.gz
  contains data/ (among others esp32 resources and
  qemu) and examples/. The data folders are read at
  runtime from the AppImage context; in the extracted
  tree they lie under extracted/ resp. were carried
  over for the sandbox start (see section 5).
- The original binary is kept unchanged as
  simulide.orig. Every patch version is its own file
  in the same folder (simulide-alpha0,
  simulide-alpha115, simulide-kitty to simulide-kitty10,
  diagnostics simulide-diag4 and simulide-diag7). The
  launcher copies the chosen version into the slot
  usr/bin/simulide on every start (this one file is
  therefore overwritten on every start).

Wayland problem and solution (important for everything
that follows): The bundled Qt 5.15.3 cannot load the
modern Wayland plugin (both ways were tested: crash
resp. plugin not found). Solution without installation:
- The Arch package qt5-wayland (version
  5.15.19+kde+r55-1) was only fetched as a
  .pkg.tar.zst file into /tmp/simulide-v2/wayland-pkg
  and extracted there (files qt5-wayland.pkg.tar.zst
  and wayland-only.pkg.tar.zst in the folder). Nothing
  is installed system-wide.
- At runtime the system Qt 5.15.19 stands first in
  LD_LIBRARY_PATH (system before /tmp package),
  QT_QPA_PLATFORM=wayland, QT_PLUGIN_PATH with the
  /tmp plugin folder before the system folders. The
  binary thus runs natively under Wayland against
  system Qt plus the /tmp Wayland plugin. Important:
  the order in LD_LIBRARY_PATH is load-bearing - the
  other way round (tmp package first) the binary does
  not start cleanly.

## 2. File landscape in /tmp/simulide-v2

Work folder (everything only under /tmp, no real
configs are touched):
- run-kitty10-transparent.sh: end launcher (descended
  from run-kitty-transparent.sh, see section 5).
- Further launchers: run.sh (V2 dark without
  transparency), run-transparent.sh (original plus
  Hyprland opacity), run-patched-transparent.sh
  (alpha-0 patch, XCB), run-permanent-transparent.sh
  (alpha-0, Wayland, opacity 0.85),
  run-kitty-transparent.sh (kitty5 patch, Wayland,
  kitty.qss, no opacity), run-kitty6/7/8/9 variants
  (diagnostic and intermediate states), run-diag4/7
  (probes).
- kitty.qss (539 lines): the active stylesheet. It is
  a grown file: base from the old dark.qss (lines 1
  to approx. 210), then 21 numbered iteration appends.
  The cascade of the later resp. more specific
  selector applies (details section 4).
- UI-STRUCTURE.md (546 lines): architecture
  documentation of the surface (classes, layout,
  ThemeManager).
- extracted/squashfs-root/usr/bin/: all binary
  versions (orig, alpha0, alpha115, kitty to kitty10,
  diag4, diag7, patched) plus the slot simulide.
- wayland-pkg/: qt5-wayland package files and the
  extracted tree extracted-wayland.
- home/, xdg-data/, xdg-config/: sandbox HOME. The
  program simulide.ini lies in
  xdg-data/simulide/simulide.ini, with theme=1 forced.
- Measurement scripts: measure2.py (base boxes of the
  945 geometry from the early iterations),
  measure-areas.py (boxes of the 1902 geometry),
  measure-areas945.py (boxes of the current 945
  geometry), plus measure-cur.py and measure-iterN.py
  as snapshots.
- iterationN.pid: process numbers of the started
  rounds (iter1 to iter17; iter18 to 21 without own
  file, the PID stood in the launcher log).
- kitty-transparent.log: output of the running instance.
- hyprland-simulide-transparent.lua: earlier created
  permanent opacity rule (0.85, class simulide). It is
  NOT enabled in the real Hyprland config and is not
  used by the end launcher (see section 6).
- wall-solid.png: solid image generated with PIL
  (35,30,60), 2560 by 1440, for the first background
  tests (later replaced by the swaybg color mode,
  section 7).
- test-*.png: all screenshots of the iterations (named
  by state, e.g. test-iter21-w1-sim.png).

## 3. Binary patches: mechanism, offsets, truth

### 3.1 Where the colors stand in the binary

The binary is a PIE executable; for the text LOAD
segments the following applies: file offset equals
virtual address (segment at offset 0xed000 is mapped
identically). All color values of the ThemeManager
constructor (_ZN12ThemeManagerC1Ev at 0x164200) stand
as immediate 32-bit values in movl instructions in the
range 0x164317 to 0x164630. The assignment follows
exactly the order in the source
(src/gui/thememanager.cpp, constructor): darkColors[0..3],
lightColors[0..3], then QPalette base (0xff2d2d2d),
then the setColor calls of the dark palette. Confirmed
by disassembly (objdump): movl with immediate, then
QColor constructor, then QBrush, then
QPalette::setBrush with role number (9 equals Base, 10
equals Window).

Offset table (file offset of the immediate block,
4 bytes in memory order B, G, R, A):
- 0x164317 darkColors[0] (canvas dark): orig 281e1eff
- 0x16431f darkColors[1] (grid): orig value sequence
  0xff30303a (bytes 3a 30 30 ff)
- 0x164342 lightColors[0] (canvas light): orig d2f0f0ff
- 0x1643a2 QPalette base: orig 2d2d2dff
- 0x164585 Base inactive: orig 2e2525ff
- 0x1645bf Base active: orig 281e1eff
- 0x1645f6 Window active: orig 282828ff
- 0x16462d Button active: orig 323232ff
The alpha byte is the fourth byte of every group
(offset plus 3). The seven alpha differences between
the alpha115 and alpha0 files lie exactly on the alpha
bytes of these sites (0x16431a, 0x164345, 0x1643a5,
0x164588, 0x1645c2, 0x1645f9, 0x164630) - cross-check
of the assignment.

### 3.2 What the patch versions contain

All versions differ only in the 7 sites above plus
canvas color choice. Bytes per site in BGRAlpha hex:
- simulide.orig: table above (alpha ff).
- simulide-alpha0: all 7 alpha bytes to 00, RGB
  unchanged (e.g. dark0 281e1e00).
- simulide-alpha115: all 7 alpha bytes to 73 (115),
  RGB unchanged (e.g. dark0 281e1e73).
- simulide-kitty: RGB to kitty colors (background
  #1a1b26 as bytes 261b1a, button #292e42 as 422e29),
  alpha 73.
- simulide-kitty2/3/4: canvas RGB successively
  #24283b (3b2824), #202636 (362620), #2b3248 (48322b)
  as BGR bytes, alpha 73.
- simulide-kitty5: canvas #39415c (bytes 5c4139),
  alpha 73. This version was used in iterations 4
  to 17.
- simulide-kitty6: like kitty5, additionally window
  alpha to 00 (test, see section 8).
- simulide-kitty7: like kitty5, dark0 alpha to 00.
- simulide-kitty8: like kitty7, additionally light0
  alpha to 00.
- simulide-kitty9: canvas RGB (40,35,65) opaque
  (bytes 412328ff) at both canvas sites.
- simulide-kitty10: canvas RGB (34,31,53) opaque
  (bytes 351f22ff) at both canvas sites.
- simulide-kitty11: like kitty10, additionally the icon
  whitening patch in ThemeManager::invertPixmap (both
  gray checks bypassed, alpha mask turned into an OR
  with 0x00FFFFFF; every non-transparent pixel becomes
  flat white with preserved alpha). See iteration 22
  in section 8.
- simulide-diag4: palette test colors (base inactive
  red, base active green, window blue, button yellow,
  each alpha 73). simulide-diag7: five test colors
  opaque (window red, button green, base active blue,
  dark0 yellow, light0 cyan; bytes see section 8).
- simulide-diag5 does not exist: the build attempt
  failed at the assert because kitty5 had already set
  the base immediate to kitty values (bytes 261b1a73
  instead of the expected original values).

Building a patch version (pattern, no installation):
Python reads the base file as bytearray, writes the
four bytes per site in B, G, R, A order and writes the
file under a new name. Before writing, the existing
alpha byte is checked (expectation 0x73 for kitty5
descent) so a wrong base file stands out instead of
patching silently wrong. The ready-made builder is
patch_simulide.py in this repo; it builds the end
state directly from simulide.orig and was verified by
md5 against the development binary.

### 3.3 Which sites actually take effect (key insight)

Three layers decide whether a patch becomes visible:
1. QColor(uint) ignores the alpha byte. Proven by
   kitty7/kitty8 (canvas alpha set to 00, canvas fill
   stayed (57,65,92) from the lower 24 bits) and by
   the five-color probe diag7 (canvas turned yellow,
   alpha ff). The fill paints opaque in the RGB from
   the lower three bytes; its effective share of the
   display lies at approx. 0.65 to 0.85 depending on
   the subsurface (computed from the background
   measurements, section 8), because the scene backing
   and the view still mix in. Consequence: canvas
   cannot be made transparent via alpha patches.
   Only its RGB is controllable.
2. The four palette sites (base, base inactive, base
   active, window, button) do NOT take effect in the
   end configuration. Proven by diag4 (test colors
   red/green/blue/yellow in the running instance: no
   single surface changed) and diag7 (window red /
   button green / base active blue opaque: bars, tree,
   search, editor stayed unchanged at (40,35,65)).
   Reason: with a stylesheet set, the stylesheet style
   system derives palette roles for style options from
   the QSS rules and overlays the application palette;
   our QSS makes almost all surfaces transparent, so
   the palette roles drop out for the display. The
   alpha patches alpha0/alpha115 at these sites were
   ineffective for the visible surfaces; in early
   iterations the canvas share resp. the QSS was what
   was seen.
3. darkColors[0] is the only effective color source
   for the large surface (canvas). lightColors[0] is
   not used in the dark theme (diag7: canvas yellow
   from dark0 while light0 was set cyan), but is
   patched along out of caution.

### 3.4 Slot mechanics

The launcher copies the chosen patch file over the
slot usr/bin/simulide before starting. Steps in the
launcher (section 5): cp of the patch file onto the
slot (errors swallowed per || true - therefore close
the old instance before every start, otherwise the
copy can fail on the running text and the old version
keeps running; control via md5sum of slot and patch
file), chmod +x on the slot, background start per
setsid with output into kitty-transparent.log.

## 4. Stylesheet kitty.qss: cascade and effective rules

### 4.1 How the file works

kitty.qss is 539 lines long and grew by appends: lines 1
to approx. 210 are the base (carried over from the old
dark.qss), followed by numbered iteration blocks that
were only ever appended. Nothing is ever reset back;
effective per selector and property is the latest rule
of equal or higher specificity. Whoever maintains the
file later must therefore only append at the end and
must not consider middle blocks alone. The launcher
starts the program with -stylesheet pointing at exactly
this file.

Two specificity traps each cost a full iteration and
are documented so they do not recur:
- Class beats element: the base rule
  QScrollBar:vertical (transparent, line 142) has
  class-plus-element specificity and wins against a
  later QTreeWidget QScrollBar (two elements).
  Iteration 9 (widget background 0.15 without
  :vertical) therefore stayed ineffective; only
  iteration 12 with QTreeWidget QScrollBar:vertical
  hit the track (red test visible).
- Later beats earlier only at equal specificity. All
  final rules below stand deliberately in the last
  blocks.

### 4.2 What the base (lines 1 to 210) regulates

- QWidget, QMainWindow, QDialog: transparent (the main
  window later follows with its own layer in iterations
  18 to 21, section 9).
- QMenuBar transparent, menus and combo dropdowns
  almost opaque (rgba(30,34,48,0.94) resp. 0.96) -
  deliberately kept so, otherwise popups over the
  wallpaper are unreadable.
- QToolTip rgba(30,34,48,0.96) with border.
- QGraphicsView: transparent. Important: that only
  changes the viewport background behind the scene; the
  scene itself paints opaquely in drawBackground
  (canvas, section 3.3).
- QScrollBar:vertical/horizontal: transparent (line
  142, the specificity trap above).
- Scrollbar handle global: rgba(122,132,172,0.6) in the
  base, later rgba(65,72,104,0.7) (line 201) - both are
  overlaid for the main areas by the area-specific
  handle rules of iterations 13/15/17/20.
- Scrollbar arrow buttons (add-line/sub-line): height
  and width 0 - there are no visible arrow buttons.
- QSplitter::handle: rgba(122,132,172,0.25) in the
  base, later transparent (iteration 14).
- Text selection colors, button borders (QPushButton
  transparent with border rgba(122,132,172,0.65)) and
  input fields (QLineEdit transparent with border)
  remain and are part of the end picture.
- QTreeView/QTreeWidget/QListView/QListWidget and
  their items: transparent, text color #d6deeb,
  selection rgba(40,53,87,0.85). This item transparency
  is the reason the category rows of the component
  list (whose TreeItem brushes set darker-500 in the
  source) do not deviate in the picture: the stylesheet
  paints transparently over them, the viewport stack
  wins.

### 4.3 Finally effective rules (as of iteration 21)

Per area the last effective rule in the cascade:
- QMainWindow: rgba(25,26,36,0.32) (iteration 21,
  replaces iterations 18/19/20). This is the one layer
  all transparent surfaces ride on.
- QTabWidget::pane: transparent (iteration 14,
  replaces iteration 7 with 0.75).
- Tree/list widgets and their viewports (QTreeView,
  QTreeWidget, QListView, QListWidget, on both sides
  QAbstractScrollArea and #qt_scrollarea_viewport):
  transparent (iteration 14, replaces iterations 1
  to 8).
- Generic viewport (#qt_scrollarea_viewport and
  QAbstractScrollArea of all scroll areas):
  transparent (iteration 14).
- Side panel tabs (QSplitter QTabWidget QTabBar tab
  and tab:selected): transparent (iteration 14,
  replaces iteration 9 with 0.80).
- CodeEditor including descendants and own viewport:
  transparent (iteration 14).
- InfoWidget including descendants and labels:
  transparent (iteration 14; label transparency came
  from iteration 8, where dark letter boxes were
  objected to).
- QPlainTextEdit/QTextEdit generally: transparent
  (iteration 14).
- OutPanelText (log): widget transparent, viewport
  rgba(45,40,70,0.5) (both iteration 15). Note: the
  viewport rule showed no own effect in measurement -
  the log followed the common stack exactly. It is
  documented because it stands in the file; do not
  build a recalibration on it, always measure the log
  surface along.
- QSplitter::handle: transparent (iteration 14). The
  visible grip dots are painted by Fusion itself
  (light and dark 2-pixel dots) and are content, not
  background.
- Scrollbar widget background in the tree: transparent
  (iteration 14, replaces iteration 12).
- Handles of tree scrollbars (QTreeWidget/QTreeView,
  vertical and horizontal): rgba(36,33,56,0.15)
  (iteration 20).
- Handles of editor scrollbars (CodeEditor):
  rgba(42,37,66,0.35) (iteration 17).
- Handles of log scrollbars (OutPanelText):
  rgba(42,37,66,0.9) (iteration 15, unchanged because
  the log track already lay exactly on the common
  stack with it).
- Scrollbar tracks (sub-page/add-page) of iterations
  9/10: ineffective (Fusion paints the track from the
  handle color, section 8), still stand in the file
  and are harmless.

### 4.4 Iteration history of the QSS (short form)

- Iteration 1: list/editor darker (0.72), log only
  slightly darker (0.55). Result: list too dark.
- Iteration 2: align everything to the top bar; list
  0.88, editor 0.80, log 0.85. Result: list far too
  dark (user feedback).
- Iteration 3: list/editor back to 0.65/0.68, log kept
  at 0.85 (later marked perfect).
- Iteration 4: list brighter again (widget 0.35,
  generic viewport 0.55); editor viewport specifically
  0.75 via CodeEditor descendant choice.
- Iteration 5: remaining areas (info, empty editor
  surface) aligned to the top bar; canvas via patch
  to #24283b.
- Iteration 6: only editor viewport and simulation
  info darkened (InfoWidget children 0.85).
- Iteration 7: empty editor tab surface (QTabWidget
  pane 0.75) and InfoWidget labels darkened. Side
  effect: component list was darkened along.
- Iteration 8: list brightened again via tree-own
  rules (widget 0.10, viewport 0.15); InfoWidget
  labels transparent (no more dark boxes around
  letters).
- Iteration 9: component list fully uniform: side
  panel tab bar 0.80; scrollbar background 0.15
  (ineffective, specificity).
- Iteration 10: scrollbar track sub-controls
  sub-page/add-page 0.15 (ineffective, Fusion ignores
  them).
- Iteration 11: diagnostic window alpha in the patch
  (kitty6, ineffective, section 8).
- Iteration 12: scrollbar widget background with
  winning specificity (:vertical) - red test visible,
  then set to 0.15.
- Iteration 13: handle color discovered as the track
  lever (Fusion source plus green test), handle
  rgba(38,40,52,0.85).
- Iteration 14: full alignment: all extra layers back
  to transparent, log single layer 0.44 (later replaced
  in 15), canvas via patch alpha 0 aimed at
  (ineffective, section 3.3).
- Iterations 15 to 17: final alignment of log and
  handles to the bar tone (40,35,65) over solid
  (35,30,60), canvas via patch kitty9 exactly this
  tone.
- Iterations 18 to 21: alignment to the open kitty
  window (details sections 8 and 9).

## 5. Launcher mechanics

End launcher: run-kitty10-transparent.sh. Sequence:
1. HERE/ROOT/PKG/BIN variables: work folder, tree root
   (extracted/squashfs-root), Wayland package folder,
   slot binary.
2. Environment: remember SIMULIDE_REAL_HOME as the
   real HOME; redirect HOME, XDG_DATA_HOME,
   XDG_CONFIG_HOME into the sandbox under /tmp (so the
   program writes its simulide.ini only into the
   sandbox); QT_QPA_PLATFORM to wayland;
   LD_LIBRARY_PATH system Qt first, then /tmp package;
   QT_PLUGIN_PATH with the /tmp plugin folder first.
3. Slot binary: cp of the patch file (in the end
   state simulide-kitty10) onto the slot, chmod +x.
   Errors are swallowed (|| true) - close the old
   instance before every start (see 3.4).
4. Sandbox init: create folders; copy simulide.ini
   from the real HOME if none lies in the sandbox
   yet; add theme=1 in the General group if the key
   is missing (the sandbox ini ends up containing
   theme=1 in line 14).
5. Start: setsid on the slot binary with -stylesheet
   pointing to kitty.qss, output into
   kitty-transparent.log, input from /dev/null. Then
   a Python block waits (up to 30 seconds) for a new
   SimulIDE window (comparison of window addresses
   before/after start via hyprctl clients) and warns
   if the window happens to be XWayland (then the
   background alpha does not apply as intended).
Important: no Hyprland opacity is set (window opacity
stays 1.0); the transparency lives in the painted
colors (patch, QSS, main window layer).

The other launchers in the folder are historical ways
to the same goal: run.sh without transparency,
run-transparent.sh with original binary plus Hyprland
opacity via title rule, run-patched-transparent.sh
with alpha-0 patch under XCB plus opacity,
run-permanent-transparent.sh (alpha-0, Wayland,
opacity 0.85 via title rule), run-kitty-transparent.sh
(like the end launcher, but still with simulide-kitty5
from the cp line of that time). Before starting any
launcher: close the old instance with the same title
(Neue Schaltung) and delete backup.sim2 in the work
folder, otherwise the program may open an older state
or the slot copy fails silently.

## 6. Hyprland side

- Window opacity: runtime rules per hyprctl eval
  (name rules on the window title) were used earlier
  for the opacity launchers and stay active in the
  running session until the config reloads. The end
  way (kitty10) sets no opacity.
- Permanent file hyprland-simulide-transparent.lua
  (opacity 0.85 on class simulide) lies only in
  /tmp/simulide-v2 and is NOT included in the real
  Hyprland config (/home/aron/.config/hypr/
  hyprland.lua). The real config contains no SimulIDE
  opacity rule (checked per grep for simulide).
- Backgrounds: hyprland.lua starts in line 45 swaybg
  with ~/Bilder/Wallpapers/snow.png. That is the
  normal state to return to after every solid test
  (section 7).
- Window geometries: SimulIDE runs on workspace 3
  (output eDP-1 at 2655,480 with 1920 by 1080) left of
  the kitty window there (workspace 3, tile at
  3621,531, 945 by 1020). SimulIDE itself was 945
  wide (two tiles) or 1902 wide (maximized over the
  output) depending on the neighboring window. Before
  every measurement query the geometry freshly via
  hyprctl - fixed boxes from another geometry
  otherwise run out of the picture (index error in
  the measurement scripts is the symptom).
- There are three kitty windows (workspace 1: nvim in
  the arduino folder, workspace 3: shell next to
  SimulIDE, workspace 10: the OmO session on
  HDMI-A-1). All share the same config and thus the
  same background color; for measurements the visible
  window of one's own output is used (workspace 3).

## 7. Measurement methodology

### 7.1 Screenshot and median values

- Read window geometry via hyprctl clients -j
  (class simulide, title contains SimulIDE_2), then
  grim with this geometry: grim -g with coordinates
  and size in the form x,y width-by-height onto the
  PNG file.
- Evaluation per Python/PIL: median per channel over
  a pixel grid (step 2 or 3) in a fixed box without
  text. Medians instead of means so icons, text and
  the Stopped button do not tilt the surface color
  (as long as they stay under half the box).
- Boxes 945 geometry (measure-areas945.py): toolbar1
  (200,6)-(400,18), editor-toolbar (760,6)-(930,18),
  canvas (250,150)-(600,400), tabbar (4,15)-(16,30),
  search (4,30)-(16,45), tree (4,75)-(16,90), track
  (132,75)-(146,90), editor-pane (760,100)-(920,300),
  info (180,860)-(320,900), log (400,960)-(700,1005),
  logtrack (346,965)-(356,995). All coordinates
  relative to the window corner.
- Boxes 1902 geometry (measure-areas.py): toolbar1
  (350,6)-(1200,18), editor-toolbar (1400,6)-(1880,18),
  canvas (400,150)-(1200,600), editor-pane
  (1450,150)-(1850,600), info (320,880)-(540,990),
  log (700,880)-(1200,990), logtrack
  (1368,900)-(1378,980), track (272,75)-(284,90),
  splitterV (289,200)-(292,400), rest as above.
- Kitty surface: window on workspace 3 per grim
  (same geometry query), median over empty areas
  (center (300,350)-(550,550) and bottom-right corner
  (700,880)-(920,980), relative to the window). Both
  boxes delivered identical values over all
  backgrounds - the kitty background is flat, text in
  the shell is largely top-left.
- Important pitfall: grim with a geometry from
  another workspace shows the content of the currently
  active workspace at that spot (not the requested
  window). Before every measurement check whether
  sim/kitty visibly lie on the active workspace of
  the output (hyprctl activeworkspace and clients).

### 7.2 Solid backgrounds (for exact transparency measurement)

Over a photo every measurement is position-dependent
(the wallpaper shines through). For exact values the
wallpaper is temporarily replaced by a solid color:
- Tool: swaybg in color mode with swaybg -c and hex
  color (#223344 form). First stop the running swaybg
  (pkill swaybg).
- Critical point: the process must be started with
  WAYLAND_DISPLAY=wayland-1 (from
  /run/user/1000/wayland-1). Without the variable set,
  swaybg started from the eval environment but did
  not paint (zombie processes, desktop black,
  measurements over black instead of the desired
  color - this error falsified two iterations until
  it showed at the desktop verification). Proven
  start: own process in a new session (Python
  subprocess with start_new_session and the
  environment variable set), output into a log file
  for control.
- Verification: measure a desktop strip outside the
  window per grim (on eDP-1 e.g. at (2980,512) with
  60 by 16 - above the window, below the bar).
  Expectation is exactly the set color. Deviation at
  #E6E6E6: measured 226 instead of 230 (output color
  management, for the computation work with the
  measured desktop value, not the set color).
- Solid colors used: W1 (35,30,60) the log base color
  from the source (here every target value is
  reachable per alpha), W2 light gray 230, W3
  (16,16,24) dark blue-gray.
- The hyprctl dispatch exec way failed in this
  Hyprland version at the Lua syntax of the dispatch
  argument (error: closing parenthesis expected).
  Do not retry; use the process way above.
- Restoration: start swaybg with the original
  command from hyprland.lua line 45 (swaybg -i with
  path ~/Bilder/Wallpapers/snow.png), same process
  way with WAYLAND_DISPLAY. Control per pgrep (not
  defunct) and per desktop pixel (photo scatters,
  solid would be constant).

## 8. Course in detail (evidence and dead ends)

The order is the true one. Every entry names mechanism,
measured result and consequence.

Early iterations (1 to 8): via QSS alpha layers list,
editor and log were matched to the top bar. User
feedback corrected the direction repeatedly (list first
too dark, then too bright, then perfect). Learned: the
top bar (palette window, alpha 115 of the patch
generation) is the reference; window-opacity rounds
(opacity launchers) were replaced by the pure color
way because title rules in Hyprland only act per
session.

Iterations 9 to 13 (component list fully uniform):
- Starting point per strip measurement: tree surface
  and category rows (39,40,54), search field
  (40,41,55) - already level, because the transparent
  item rule (QSS) overrides the TreeItem brushes from
  the source (treeitem.cpp sets setBackground
  darker-500 for categories; the stylesheet paints the
  items transparent, the viewport stack wins).
- Outliers: tab bar (53,56,74) and scrollbar track
  (56,61,87). Tab bar pulled level per sidepanel-
  specific rule (QSplitter QTabWidget QTabBar tab) at
  0.80 - effective, afterwards level.
- Scrollbar track: three failed attempts in a row.
  (a) Widget background 0.15 (iteration 9) ineffective:
  specificity (base rule with :vertical wins).
  (b) Sub-controls sub-page/add-page 0.15 (iteration
  10) ineffective: Fusion does not paint the track
  from these sub-controls.
  (c) Palette patches (diagnostic 4 with test colors
  red, green, blue, yellow and diagnostic 5 base
  color): ineffective, because the stylesheet style
  system derives palette roles from QSS rules
  (section 3.3).
- Red diagnostic (iterations 11/12): widget background
  of the tree scrollbars red with winning specificity
  (QTreeWidget QScrollBar:vertical) - track became red
  shining through (measured 112,51,74 instead of
  55,61,87): Fusion paints the track as a semi-opaque
  layer OVER the widget background. Window alpha 0 in
  the patch (kitty6) changed nothing (track stayed
  54,60,85) - the track color is no palette role.
- Solution per Fusion source (Qt 5.15,
  qfusionstyle.cpp, drawComplexControl CC_ScrollBar):
  the track is filled as a gradient from buttonColor
  darker by 105; in stylesheet mode buttonColor comes
  from the handle rule of the stylesheet. Green test
  (handle of the tree scrollbars green): track turned
  green (9,225,12) - hypothesis confirmed. Iteration
  13 set the handle to rgba(38,40,52,0.85); the track
  afterwards lay on the tree surface (39,40,55 resp.
  40,41,55 per row).

Iterations 14 to 17 (full alignment of all surfaces):
- Goal was one tone for all surfaces. For that, all
  extra layers of iterations 1 to 13 reset to
  transparent per the iteration-14 block and measured
  over a solid background (35,30,60).
- Finding: almost all surfaces followed a single
  stack (window background plus Fusion remnants) and
  lay over solid (35,30,60) exactly at (40,35,65).
  Exceptions: canvas (54,60,88) and log (34,32,56).
- Canvas: alpha-0 patches (kitty7 dark, kitty8 also
  light) changed nothing. Disassembly confirmed the
  sites (movl 0xff1e1e28 into the vector store of the
  ThemeManager constructor). Slot identity verified
  per md5sum (no copy error). Conclusion: QColor(uint)
  ignores the alpha byte; the fill is RGB from the
  lower 24 bits with effectively about 0.65 to 0.85
  own share (computed from the background
  measurements, section 8), because the scene backing
  and the view still mix in. Five-color probe diag7
  (window red, button green, base active blue, dark0
  yellow, light0 cyan, all opaque) delivered the
  counter-proof of the assignment: canvas turned
  yellow (223,222,10) - darkColors[0] is the source,
  everything else stayed unchanged.
- Log: own palette (35,30,60) is hardcoded in the
  source (outpaneltext.cpp), the surface however
  follows the common stack (measured exactly like the
  bars over all three backgrounds).
- Result iteration 17: canvas RGB per patch kitty9
  set to (40,35,65); over solid (35,30,60) exactly
  level with all remaining surfaces.

Iterations 18 to 21 (alignment to the kitty window):
- Kitty window next door (workspace 3): background
  (34,31,53) over solid (35,30,60) at
  background_opacity 0.45 per kitty.conf. SimulIDE lay
  at (40,35,65) - uniform offset.
- Idea: a single layer on the main window (QMainWindow
  in the stylesheet) carries all transparent surfaces;
  canvas and track are set to the same target tone.
- Iteration 18: layer rgba(26,27,38,0.45) (kitty theme
  guess). Surfaces (32,30,49), canvas per kitty10 set
  to (34,31,53), track per handle (36,33,56,0.35).
  Result: canvas (35,31,55) and track (34,31,52) in
  target, stack by (2,1,4) too dark.
- Iteration 19: layer rgba(37,34,53,0.45) (offset
  corrected by hand). Overshoot: surfaces (38,34,58)
  over W1, and over W2 (115,113,124) versus kitty
  (136,136,141) - the stack is effectively more opaque
  than kitty single layer 0.45.
- Iteration 20: layer rgba(8,8,38,0.25) (thinner layer
  to lower the effective opacity). W1 (28,25,55),
  W2 (146,146,157) - bracket around kitty.
- From both iterations the effective opacity A and
  effective color C per setting computed (two-point
  measurement over W2/W3, formula in section 10):
  iter19: A 0.595, C (40,36,55). iter20: A 0.378,
  C (16,16,47). Kitty: A 0.457, C (29,29,43).
  Sensitivity: A rises by 1.085 per 1.0 more layer
  alpha. Target alpha for A 0.457 between them.
- Iteration 21: layer rgba(25,26,36,0.32)
  (interpolated: alpha 0.32, color from the A-times-C
  linear combination of both measurement points).
  Result see section 9: all stack surfaces within one
  to two points of kitty on all three backgrounds.

- Iteration 22 (list icons uniformly white): a light
  theme test launch proved the inversion itself runs in
  dark mode (source glyphs turn black in light theme).
  The passive/active glyphs (resistors, sensors,
  rectifiers, transistors) stayed black even with the
  bypass patch in the real user profile, because with
  an old compList.ini present they are built through
  the installer route after theme application. Copying
  the current compList.xml into the real config folder
  (old ini kept as backup) aligned the profile; the
  glyphs then render white exactly like in the sandbox
  profile. Patch kitty11 exists for this: bypass both
  gray checks in invertPixmap and turn the alpha mask
  (and $0xff000000) into an OR with 0x00FFFFFF, so every
  non-transparent pixel of every ThemeManager icon
  becomes flat white with preserved alpha. Power and
  pause buttons keep their raw QIcon resets (the
  ThemeManager route is commented out in the source)
  and stay colored - outside the list scope.

## 9. Final state (iteration 21, measured)

Measured values are screenshot medians (section 7)
over solid backgrounds. Kitty values from the window
on workspace 3 (center and corner identical).

Background W1, solid (35,30,60), desktop verified:
- Kitty: (34,31,53)
- Iteration 21: top bar (33,31,52), editor bar
  (33,31,52), tab bar (33,31,52), search (33,30,51),
  tree (33,30,51), editor surface (33,30,51), info
  (33,30,51), log (33,30,51), log track (33,30,51)
- Canvas (35,31,55), tree track (33,31,52)
- Deviation to kitty: at most 1 to 2 points.

Background W2, solid #E6E6E6 (desktop measured 226):
- Kitty: (136,136,141)
- All stack surfaces including log: (134,134,139)
  (deviation 2 points)
- Tree track: (124,124,130) (deviation 12)
- Canvas: (63,60,79) (opaque own color, section 10
  formula)

Background W3, solid (16,16,24) (desktop 16,16,25):
- Kitty: (22,22,33)
- All stack surfaces including log: (21,21,32) resp.
  bars (22,22,32) (deviation 0 to 1)
- Tree track: (23,23,34) (deviation 1)
- Canvas: (32,29,49) (opaque own color)

Over the snow photo (normal state) the values vary by
position with the photo itself (SimulIDE surfaces 40
to 50, kitty center 54,55,70 / corner 77,79,96 in the
measurement boxes of iteration 21) - that is the
intended transparency; the gradation between surfaces
inside a window stays uniform because they show the
same stack.

Effective end values of the layer (computed afterwards
from W2/W3): A 0.467, effective color (29,29,40) -
versus kitty A 0.457, effective color (29,29,43). The
remaining difference of 1 to 2 points is the Fusion
remnant layer (lighter gradient overlay of the bar and
frame painting, roughly (45,45,45) with small opacity
over the main window layer), which cannot be switched
off per QSS because Fusion paints it.

## 10. Reproduction at other transparency values

Goal: A new kitty value (opacity o and color C_k from
the kitty config resp. measurement) shall display in
SimulIDE exactly the same, over arbitrary backgrounds.

Basic model (per surface, per channel):
- Display over background W: E(W) equals A times C
  plus (1 minus A) times W.
- A is the effective opacity, C the effective own
  color of the stack.
- Two measurements over two different solid
  backgrounds W_a and W_b solve both: (1 minus A)
  equals (E(W_a) minus E(W_b)) divided by (W_a minus
  W_b), averaged per channel; C equals (E(W_b) minus
  (1 minus A) times W_b) divided by A.
- A single measurement point over only one background
  never suffices (A and C are then not separable).

Kitty side:
1. Set background_opacity in kitty.conf to the target
   value o (the kitty window shows the new value
   after restart resp. reload; in this session only
   the existing value 0.45 was measured).
2. Measure the neighboring kitty window over W_a and
   W_b (section 7). Compute A_k and C_k from it.
   Expectation: A_k equals o; deviations come from
   the output color management (at W2 there were 4
   points difference between set color 230 and
   desktop measurement 226 - always compute with the
   measured desktop value).

SimulIDE side (stack surfaces):
3. Append the main window layer in the QSS at the end
   of kitty.qss: QMainWindow with background-color
   rgba(C_L, a_L). First shot: C_L equals C_k, a_L
   equals o.
4. Start (run-kitty10-transparent.sh), measure E_s
   over W_a and W_b, compute A_s and C_s.
5. Adjust: new a_L equals a_L plus (A_k minus A_s)
   divided by 1.085 (measured sensitivity of the main
   window layer, iterations 19 and 20). Per channel
   interpolate the quantity A_s times C_s against
   a_L times C_L linearly (two calibration points
   suffice for approx. 1 to 2 points accuracy, then
   one control measurement).
6. Calibration table (main window layer to effective
   A and C of the stack):
   - rgba(37,34,53,0.45): A 0.595, C (40,36,55)
   - rgba(8,8,38,0.25): A 0.378, C (16,16,47)
   - rgba(25,26,36,0.32): A 0.467, C (29,29,40)
     (end state, kitty there: A 0.457, C (29,29,43))
   The table is the fastest entry: for a new o pick
   the nearest alpha value, take C_L from the
   interpolation of the A-times-C rows, measure,
   adjust once.

Canvas (opaque fill):
7. Target RGB equals E_k over the reference background
   W_ref (the solid background over which equality
   shall primarily hold; here W1 (35,30,60) with
   E_k (34,31,53)).
8. Write bytes B, G, R (memory order) at 0x164317 and
   0x164342, alpha byte ff (ignored). Derive a new
   patch file from simulide-kitty11 (change only
   these 6 bytes), launcher copy with new cp line.
9. Deviation over other backgrounds is unavoidable
   and computable: deviation(W) equals s times
   (C_canvas minus E_k(W)), with s from two
   measurements (s equals delta-canvas divided by
   delta-E_k between the backgrounds; here s approx.
   0.65 to 0.85 depending on subsurface). Worked
   example: C_canvas (34,31,53); over W2 E_k
   (136,136,141) gives canvas (63,60,79).

Tree scrollbar track:
10. Grip color H: track color is H darker by 105
    (Fusion), so H equals 1.05 times the target track
    color (here E_k(W_ref) times 1.05, commercially
    rounded; end state H (36,33,56) for target
    (34,31,53)).
11. Grip alpha chooses the compromise: 0.9 (grip
    clearly visible, track over foreign backgrounds
    deviating by approx. 0.75 own share), 0.35
    (balanced, measured eff. 0.29), 0.15 (maximally
    uniform, grip recognizable only via its outline,
    eff. approx. 0.13). End state: 0.15.
12. Log and editor tracks have own handle rules (end
    state log 0.9 unchanged because measured exact;
    editor 0.35). At a new target tone measure all
    three separately and readjust only on deviation.

Do not touch (ineffective, see section 3.3): alpha
bytes of the palette sites, window alpha in the patch,
palette test colors. For log, info, empty editor and
all bars no own intervention is needed - they follow
the main window layer as long as their QSS rules stay
transparent. The log viewport rule from iteration 15
(rgba(45,40,70,0.5)) was measured ineffective; whoever
builds a new procedure on it measures first.

Verification (mandatory program as in this session):
- Set W1 (35,30,60), W2 light gray, W3 dark in
  sequence (section 7.2), measure both windows per
  background, tabulate deviations per surface.
- Afterwards restore the snow photo (original from
  hyprland.lua) and file a final screenshot over the
  photo.

## 11. Troubleshooting (observed pitfalls)

- Window appears as XWayland: then background alpha
  and QSS do not apply as intended. Cause usually
  LD_LIBRARY_PATH order (system Qt must stand before
  the /tmp package) or QT_QPA_PLATFORM missing. Read
  the launcher log.
- Slot binary is old although the new launcher ran:
  cp is swallowed per || true. Close the old
  instance, compare md5sum of slot and patch file,
  spot-check bytes at the sites.
- Measurement fails with index error: window geometry
  changed (945 to 1902). Choose boxes fitting the
  geometry (appendix C) and read the geometry freshly
  from hyprctl clients.
- Screenshot shows a foreign window: grim on a
  geometry from another workspace delivers the active
  content. Check visibility (section 7.1).
- Solid background stays black: swaybg started
  without WAYLAND_DISPLAY (zombie). Restart with
  WAYLAND_DISPLAY set, verify the desktop pixel.
- Kitty value deviates from the config: blur (active
  in the config, background_blur 1) and output color
  management shift measured values by a few points.
  Always take the measured display as target, never
  the raw config value.
- QSS change without effect: check specificity
  (section 4.1) and order (only append at the end).
  Suspicion per red test (color the surface red,
  measure, revert).

## Appendix A: Offset table (complete)

File simulide.orig, text segment, VA equals offset.
Per site 4 bytes B, G, R, A in memory order.
- 0x164317 darkColors[0]: orig 281e1eff,
  kitty5 5c413973, kitty9 412328ff, kitty10 351f22ff
- 0x164342 lightColors[0]: orig d2f0f0ff,
  kitty5 5c413973, kitty9 412328ff, kitty10 351f22ff
- 0x1643a2 palette base: orig 2d2d2dff,
  kitty5 to kitty10 261b1a73
- 0x164585 base inactive: orig 2e2525ff,
  kitty5 to kitty10 261b1a73
- 0x1645bf base active: orig 281e1eff,
  kitty5 to kitty10 261b1a73
- 0x1645f6 window active: orig 282828ff,
  kitty5 to kitty10 261b1a73,
  kitty6 there 261b1a00 (test, discarded)
- 0x16462d button active: orig 323232ff,
  kitty5 to kitty10 422e2973
Not in this table: darkColors[1] grid
(0x16431f, orig value sequence 0xff30303a) - no patch
version touches it; the grid color in kitty5 to
kitty10 is (41,46,66) from the kitty palette (the
button site value is a different one; the grid site
did not change in kitty2 to kitty5, checked against
alpha115 as base).

## Appendix B: Final effective QSS rules (extract)

Only the rules effective in the end state, in cascade
order (later replaces earlier). Base rules are in
lines 1 to 210 of the file.
- QMainWindow: rgba(25,26,36,0.32) [iter21]
- QTabWidget::pane: transparent [iter14]
- QTreeView, QTreeWidget, QListView, QListWidget and
  their QAbstractScrollArea/#qt_scrollarea_viewport:
  transparent [iter14]
- QAbstractScrollArea, #qt_scrollarea_viewport:
  transparent [iter14]
- QSplitter QTabWidget QTabBar tab and tab:selected:
  transparent [iter14]
- CodeEditor, CodeEditor QWidget, CodeEditor
  QPlainTextEdit, CodeEditor #qt_scrollarea_viewport:
  transparent [iter14]
- InfoWidget, InfoWidget QWidget, InfoWidget QLabel:
  transparent [iter14]
- QPlainTextEdit, QTextEdit and scroll areas:
  transparent [iter14]
- OutPanelText: transparent [iter15]
- OutPanelText #qt_scrollarea_viewport:
  rgba(45,40,70,0.5) [iter15, measurably ineffective]
- QSplitter::handle: transparent [iter14]
- QTreeWidget/QTreeView QScrollBar (all orientations,
  incl. widget background): transparent [iter14]
- Tree handles: rgba(36,33,56,0.15) [iter20]
- CodeEditor handles: rgba(42,37,66,0.35) [iter17]
- OutPanelText handles: rgba(42,37,66,0.9) [iter15]
- Base among others: QMenu rgba(30,34,48,0.94),
  QComboBox dropdown rgba(30,34,48,0.96),
  QToolTip rgba(30,34,48,0.96), selection
  rgba(40,53,87,0.85), handle global
  rgba(65,72,104,0.7) (for dialogs),

## Appendix C: Measurement boxes

945 geometry (window 945 by 1020): see section 7.1
list. 1902 geometry: see section 7.1 list. Kitty
window (945 by 1020): center (300,350)-(550,550),
corner (700,880)-(920,980), both relative to the
window. Desktop verification: strip (2980,512) with
60 by 16 on eDP-1.

## Appendix D: Command sequences (short form)

1. Extract AppImage: run the AppImage file with its
   own extract switch in the target folder extracted
   (creates squashfs-root). Save the original as
   simulide.orig (copy next to the patch versions).
2. Build patch: Python reads the base file, sets the
   bytes B, G, R, A per site per table appendix A,
   writes the new file. Beforehand check the alpha
   bytes (expectation 0x73 for kitty5 descent).
3. Start: close the old instance, run launcher
   run-kitty11-transparent.sh (copies the patch onto
   the slot, sets the sandbox environment, seeds
   theme=1, starts per setsid with kitty.qss).
4. Solid background: stop swaybg, start swaybg in
   color mode with WAYLAND_DISPLAY=wayland-1 and new
   session, verify the desktop pixel.
5. Measure: hyprctl clients for geometries, grim per
   window, Python median over the boxes from appendix
   C (scripts measure-areas945.py resp.
   measure-areas.py in the folder).
6. Restore: start swaybg with the original snow.png
   path in the same way, control process and desktop
   pixel.

End of the guide. Companion architecture documentation:
UI-STRUCTURE.md. Active stylesheet file: kitty.qss.
Active launcher: run-kitty11-transparent.sh.
Active binary version: simulide-kitty11.
