# SimulIDE - structure and content with focus on the UI

State of the research: 2026-12-15, from the source code
state Master (repo Arcachofo/SimulIDE-dev, local clone
/tmp/simulide-src, HEAD d322836b) and from the binary
SimulIDE_2-R261223_Lin64 (official download, AppImage)
as well as the system package simulide 1.1.0_SR2-3.
Where the source does not describe the binary
(AppImage internals), that is marked separately.

## 1. Overview

SimulIDE is a real-time circuit simulator (Qt5, C++)
with integrated code editor and debugger for
microcontrollers (AVR, PIC, Arduino, MCS51, 8051, Z80
and others). There are two lines:

- 1.x (installed here: 1.1.0_SR2 from Artix): stable, no
  theme support in the UI. The circuit surface is painted
  hardcoded to light cream (RGB 240,240,210) in code, the
  grid to (210,210,210). Proven in the pre-theme commit
  of the git history (parent commit of 207f17d1,
  Circuit::drawBackground).
- 2.x (Master / download R261223): in development but
  everyday-suitable per the website. Introduces the
  ThemeManager (introduced 2026-04-21, commit 207f17d1
  "Added dark theme basic implementation") with dark
  palette, dark canvas and inverted icons. For the UI
  adjustments in /tmp only the 2.x binary is used.

## 2. Repo structure

Top level: src, resources, plugins, SimulIDE.pri,
build_XX, .github, README.md, COPYING (AGPLv3).

src/ in overview:

- main.cpp (136 lines): program entry, QApplication,
  translation, load simulide.ini, optional file arguments
  and test/no-gui modes.
- mainwindow.cpp/.h (461 lines): main window, layout, icons.
- gui/: the complete surface (details in section 5).
  Subfolders: editorwidget, circuitwidget, componentlist,
  appdialogs, dataplotwidget, memory, serial, filebrowser,
  properties, testing.
- components/: components by group (active, passive,
  logic, micro, outputs, sources, switches, meters,
  graphical, connectors, other, subcircuits) with comp2pin,
  iocomponent, logiccomponent, linkercomponent as base
  classes.
- simulator/ and microsim/: simulation core (nodes, pins,
  elements, matrix solution), no UI.
- angel/: scripting language for scripted devices.
- icons/, application.qrc: resources (icons, translations).

Important UI files with line counts (Master):

- src/mainwindow.cpp: 461
- src/gui/circuitwidget/circuitwidget.cpp: 584
- src/gui/circuitwidget/circuit.cpp: 1311
- src/gui/circuitwidget/circuitview.cpp: 346
- src/gui/editorwidget/editorwindow.cpp: 327
- src/gui/editorwidget/editorwidget.cpp: 960
- src/gui/editorwidget/codeeditor.cpp: 1108
- src/gui/componentlist/componentlist.cpp: 686
- src/gui/appdialogs/appdialog.cpp: 332
- src/gui/dataplotwidget/plotdisplay.cpp: 439
- src/gui/memory/ramtable.cpp: 503
- src/gui/outpaneltext.cpp: 132
- src/gui/thememanager.cpp: 129

## 3. Startup sequence (main.cpp in paraphrase)

1. Redirect Qt messages to own output (debug messages
   additionally go into the circuit window).
2. Create QApplication. The settings file is read via
   QStandardPaths AppDataLocation plus simulide.ini in
   Ini format - under Linux usually
   ~/.local/share/simulide/simulide.ini, General group.
3. Language from the settings or system locale, load the
   matching .qm translation (resources simulide_de.qm etc.).
4. Create and show MainWindow. In the MainWindow
   constructor run in order: set Fusion style, create
   ThemeManager, build widgets (createWidgets), read
   settings (readSettings) - there the theme is also set
   (key theme in the ini: 0 equals Light, 1 equals Dark).
5. Optional command line: -nogui hides the GUI,
   -test starts a BatchTest, a .sim1/.sim2 file is loaded
   as circuit after 500 ms, every other existing file is
   opened in the editor.

## 4. Main window layout (MainWindow::createWidgets)

The central widget is a horizontal QSplitter with three
areas (start sizes 150 / 350 / 500):

- Left: QTabWidget as side panel with three tabs:
  components (search field plus ComponentList tree),
  libraries (installer) and files (FileWidget).
- Center: CircuitWidget with own toolbar on top and its
  own splitter below: left the CircuitView (actual drawing
  surface), right a panel splitter with CurrentWidget plus
  InfoWidget (Simulation Time etc.) on top and the
  OutPanelText (log) below.
- Right: EditorWindow with editor widget and own output
  panel for compiler/debugger outputs.

Below lies a central status/message line in the circuit
toolbar (msgLabel). Windows start maximized.

## 5. UI areas in detail

Every area with class, file, task and background source.
The background source decides whether stylesheets, palette
or binary patches can take effect at all.

### 5.1 Upper control bars (reference area)

- What: toolbars of the CircuitWidget (file actions,
  zoom, simulation start/pause, settings, help, about,
  plus file button, info button and a message label in
  the bar) and the bars of the EditorWindow.
- Classes/files: QToolBar and QToolButton in
  circuitwidget.cpp and editorwindow.cpp; actions as
  QAction objects in CircuitWidget (newCircAct, openCircAct,
  saveCircAct, saveCircAsAct, zoomFitAct, zoomSelAct,
  zoomOneAct, powerCircAct, pauseSimAct, settAppAct,
  infoAct, aboutAct, aboutQtAct).
- Background: QPalette Window (in V2 set by the
  ThemeManager), no own painting. Icons arrive as resource
  files and are inverted by the ThemeManager in dark mode
  (MainWindow::updateIcons loads them via
  ThemeManager::icon).

### 5.2 Side panel left (QTabWidget)

- Tabs: components, libraries (installer), files.
- Components tab: search field (QLineEdit with placeholder
  "Search Components" and clear button) above the
  ComponentList tree (QTreeWidget) with categories like
  measuring instruments, inputs and sources, switches,
  passive components, active components, outputs,
  microcontrollers. The category header rows set a light
  background color via item brushes in the original -
  in dark mode without stylesheet they stay light (visible
  in our screenshots).
- Libraries tab: installer widgets (InstallItem) with
  own palettes for buttons and name fields
  (installitem.cpp, several setPalette calls).
- Files tab: FileWidget (QSplitter from filebrowser/)
  with file tree.

### 5.3 Circuit drawing surface (center)

- Classes: CircuitView (QGraphicsView) shows Circuit
  (QGraphicsScene). Files circuitview.cpp / circuit.cpp.
- Background: Circuit::drawBackground fills the whole
  scene opaquely with theme color index 0 and paints the
  grid with color index 1 (V2). In 1.1 hardcoded RGB
  (240,240,210) fill and (210,210,210) grid. A stylesheet
  on the QGraphicsView changes nothing about this fill.
- Content: components, wires, pins and nodes are painted
  with own colors (component colors from ThemeManager
  index 2 for bodies and 3 for pins, connections and
  foreground). That is content, not background, and stays
  opaque in our adjustments.

### 5.4 Panel right of the canvas (info and current)

- Layout: QSplitter in the CircuitWidget, on top a stack
  of CurrentWidget (current flow, appdialogs/currentwidget)
  and InfoWidget (Simulation Time, Target Speed, Real
  Speed, Engine Load, Update Load, Real FPS), below the
  OutPanelText log surface.
- InfoWidget: form from infowidget.ui. Every label carries
  in the .ui its own partial palette with only the role
  WindowText (e.g. red 170,0,0 for warning hints). The
  widget background itself sets no color and falls back to
  the application palette - in practice it acts brighter
  than the bar because the labels bring own palette
  initialization along.
- CurrentWidget: likewise .ui form (currentwidget.ui)
  with current display.

### 5.5 Log area (OutPanelText)

- Class OutPanelText (QPlainTextEdit) in outpaneltext.cpp,
  shown by the CircuitWidget as a multi-line panel below
  the info surface and receives compiler, debugger and
  simulation messages (appendLine with text buffer).
- Own palette hardcoded in the constructor:
  Base RGB (35,30,60), Text RGB (190,190,150), font
  Ubuntu Mono narrow. This palette sits over the
  application palette - stylesheets on QPlainTextEdit
  still act on the background, which our darkening there
  demonstrably did.
- The same widget is passed by the editor as compiler
  output (m_outPane) to all debuggers.

### 5.6 Editor area (right)

- Layout: EditorWindow contains an EditorWidget (QTabWidget
  of DocPage entries per file) and the output panel. Every
  DocPage connects a CodeEditor with line number surface
  (own small QWidget class with paintEvent only for the
  numbers).
- CodeEditor (QPlainTextEdit) in codeeditor.cpp: no active
  setPalette calls (only commented out), background comes
  from the application palette (role Base). The highlighter
  sets only token colors from syntax files
  (codeeditor/syntax, in dark mode *_dark.syntax if present);
  it sets no document background color.
- The empty editor surface without an open file is the tab
  surface itself (background palette Window over the
  TabWidget pane) - it is the surface that shines through
  brightly on the right in our screenshots, not the
  viewport.

### 5.7 Compilers and debuggers

- Compiler descriptions lie as XML files under
  codeeditor/compilers (in the binary package as data
  folder). A compiler knows steps (step) with command and
  arguments; placeholders like file path, build direction,
  include path, device and family are replaced. The
  ToolPath from the compiler settings is set before every
  command.
- Debugger classes (editorwidget/debuggers): BaseDebugger
  as base, plus InoDebugger (Arduino, versions 1 and 2
  via arduino-builder resp. arduino-cli below
  resources/app), AvrGccDebugger, Xc8Debugger,
  SdccDebugger, GcbDebugger, asDebugger, GpUtilsDebug.
- InoDebugger extras: board selection (Uno, Mega, Nano,
  Duemilanove plus Custom), CustomBoard field and include
  path (passed as libraries path to arduino-cli).
- All debuggers write outputs into the same OutPanelText
  of the editor and set breakpoints via the debugger
  windows (RAM, plot, watcher).

### 5.8 Data plot (oscilloscope view)

- Class PlotDisplay (QWidget) in dataplotwidget/. Paints
  its background itself: main surface fully opaque black
  (QColor 0,0,0 as filled rounded rect), side margins in
  QColor (10,15,50), grid colors gray (70, 70, 70),
  (100, 100, 100), (200, 200, 200) and channel colors
  depending on mode (e.g. 200,200,60 dark).
- A stylesheet cannot override this own painting; only a
  binary patch of the color values in the painting
  function would take effect (values do not lie as simple
  32-bit constants in the binary, they are passed as RGB
  triples).

### 5.9 Memory and observation windows

- RamTable (QWidget with .ui) shows the memory of a
  microcontroller with header line (HeaderWidget) and
  watcher window (Watcher with watch list).
- McuMonitor manages these windows; the watcher additionally
  opens the serial console (Console) for the selected
  processor.

### 5.10 Serial console and monitor

- Console (QPlainTextEdit) in serial/console.cpp with own
  palette: Base Qt::black, text green (150,255,100);
  entered and received data are inserted with character
  formats (green 0xB4FF64, white).
- SerialMonitor is a QDialog (.ui) for UART traffic of a
  TransModule, with send and pause control.

### 5.11 Dialogs and property system

- AppDialog (settings) with the tabs App (language,
  theme Light/Dark, font, scaling, user data folder,
  update check), Circuit (canvas, grid, scrollbars, grid
  animation, canvas size, FPS, component shortcuts,
  auto backup, undo steps) and Simulation (speed, steps
  per second, reactive, iterations). The theme choice
  exists only in V2.
- Property system in properties/: PropDialog with value
  widgets (BoolVal, EnumVal, NumVal, StrVal, TextVal,
  ColorVal, PathVal, LabelVal) and Prop classes
  (BoolProp, IntProp, DoubleProp, StringProp, ColorProp
  etc.). ColorVal sets its color field palette itself.
- About dialog and the find/replace dialog of the editor
  (editorwidget/dialogs) are standard Qt dialogs and
  inherit the application palette.

### 5.12 File browser and libraries

- FileWidget (QSplitter) with FileBrowser for the files
  tab in the side panel.
- Installer (component list management) loads component
  sets from XML files (e.g. espressif.xml) and shows them
  in the list; the screenshots show the loaded sets in
  the log.

### 5.13 What exists in V2 (Master) and not in 1.1

- ThemeManager complete (palette dark/light, canvas
  colors, icon inversion for gray PNG icons).
- App settings with theme choice (Light/Dark), startup
  reads theme from the ini.
- Dynamic window icons via ThemeManager::icon in main
  window, ComponentList, CircuitWidget and EditorWindow
  (updateIcons calls).
- DiffView/serial windows exist in both lines; the plot
  and console colors are hardcoded in both.

## 6. ThemeManager in detail (only V2/Master)

Files: src/gui/thememanager.h and .cpp (129 lines).
Enum Theme with Light and Dark. The manager holds two
palettes and two color tables with four entries each:

Color index (for components and canvas):
- 0: circuit background and component background
  dark FF1E1E28, light FFF0F0D2
- 1: circuit foreground (grid)
  dark FF30303A, light FFD2D2D2
- 2: component body dark FF000000, light FFFFFFFF
- 3: component foreground, pins and connections
  dark FFD0D0C5, light FF000000

Users of these indices: Circuit (0 and 1), Component
(0 for surround, 2 for body, 3 for foreground),
ConnectorLine and Pin (3).

Dark QApplication palette (selection, alpha ff
everywhere): window text active F0F0F0, inactive D0D0D0;
text active F0F0E0, inactive D0D0C0, disabled 606060;
button text active F0F0E0, inactive E0E0D0, disabled
808080; base inactive 25252E, active 1E1E28; window
active 282828; button active 323232. The light palette
is an unchanged standard QPalette (never filled in code).

setTheme acts on: QApplication palette, ComponentList
(setTheme), icons of CircuitWidget, EditorWindow and
MainWindow (updateIcons) and triggers an update of the
circuit drawing surface. The icon inversion only turns
fully gray PNGs around (luminance inverted, capped at
235) - colored icons stay unchanged. The component
images themselves are not inverted by the ThemeManager.

## 7. Differences 1.1.0_SR2 (installed) to V2 (Master)

- No ThemeManager, no theme setting in the app settings.
  Canvas fill and grid hardcoded (see section 1).
- Same window structure (main window, editor, debugger)
  in outline; the debugger types and compiler XMLs exist
  in both lines.
- Binary: 1.1 runs against the system Qt (5.15.19 on
  this machine) as an XWayland window. The V2 AppImage
  binary (R261223) ships statically resp. with bundled
  Qt 5.15.3 and brings only the XCB platform plugin -
  native Wayland with it only via system Qt plus a
  matching Wayland plugin (see section 9).

## 8. Our adjustments in /tmp (assignment area to mechanism)

Work folder: /tmp/simulide-v2 (everything only there,
real configs untouched). Patch files lie in the
extracted tree under extracted/squashfs-root/usr/bin/
(simulide.orig original, simulide-alpha0,
simulide-alpha115, simulide-kitty to simulide-kitty11 -
canvas color and icon whitening in the newest patch,
see the transparency guide). The launchers copy the respectively
chosen patch version into the slot usr/bin/simulide
on start.

Binary patches (all in the ThemeManager constructor
region of the extracted binary, only color immediates):
- Background colors (canvas dark/light, palette
  base/window/button) to alpha 0 (completely removed)
  or alpha 115 (0.45, kitty level) or additionally with
  kitty color values from current-theme.conf (background
  #1a1b26, text #c0caf5 / #a9b1d6 / #414868, grid and
  button #292e42) - depending on launcher.
- Canvas color in the most recent patch version #39415c,
  alpha 115 (before #24283b, #202636, #1a1b26 in earlier
  iterations). Foreground, text and pin colors always
  stay opaque (alpha 255).

Stylesheet cascade (kitty.qss is the active file, later
rules in the file override earlier ones):
- Base: all surfaces transparent, palette provides the
  tone.
- Component list: widget 0.10 plus viewport 0.15
  iteration 8 (before 0.35 plus 0.55 generic) - marked
  perfect per user feedback and since then only
  indirectly changed via the tab surface.
- Log (OutPanelText via QPlainTextEdit/QTextEdit plus
  generic scrollarea viewport 0.55): marked perfect per
  user feedback, unchanged since iteration 4.
- Editor: CodeEditor rules 0.75 (widget plus descendants)
  and tab surface (QTabWidget::pane) 0.75; the empty
  editor surface without open file thereby darkens, the
  opened code viewport follows the palette.
- InfoWidget: surface 0.85, labels transparent (uniform,
  no boxes around letters).
- Console (serial): 0.45 like palette. PlotDisplay: QSS
  ineffective against its own painting (see 5.8).
- Menus and combo dropdowns stay almost opaque
  (readability).

Window opacity (Hyprland, runtime per hyprctl eval):
- run-transparent.sh and run-permanent-transparent.sh
  set 0.82 to 0.85 per title rule on SimulIDE_2 windows.
- run-kitty-transparent.sh sets no opacity (pure
  background alpha from the patch, window opacity 1.0).
- Permanent alternative as file:
  hyprland-simulide-transparent.lua (opacity 0.85, class
  simulide) - lies only in /tmp, not activated in the
  real Hyprland config. Runtime rules from tests stay
  active in the current Hyprland session until the
  config reloads.

Launchers in the folder:
- run.sh: V2 dark without transparency (sandbox config).
- run-transparent.sh: original binary plus opacity rule.
- run-patched-transparent.sh: alpha-0 patch, XCB, opacity.
- run-kitty-transparent.sh: kitty patch (alpha 115 with
  kitty colors), native Wayland, no opacity rule.
- run-permanent-transparent.sh: alpha-0 patch, native
  Wayland, opacity 0.85.

## 9. Binary notes (where the source did not suffice)

- The Linux64 tarball contains the AppImage file
  simulide plus data/ (among others esp32 resources and
  qemu) and examples/. Extracted, the AppImage has only
  the XCB platform plugin (usr/plugins/platforms/
  libqxcb.so) and Qt 5.15.3 as shared libraries under
  usr/lib with RUNPATH to its own directory; a qt.conf
  points to usr/plugins.
- UI texts mostly stick compressed in the resources of
  the binary (strings finds are rare); the architecture
  was therefore read primarily from the source and only
  for patch offsets from the binary itself (byte
  patterns of the color immediates). The extraction
  directory of the AppImage lies in
  extracted/squashfs-root.
- Settings: V2 writes its simulide.ini into the
  QStandardPaths data location (bent to /tmp per
  XDG_DATA_HOME and HOME on sandbox start); the key
  theme (0/1 in group General) controls the theme on
  start. 1.1 does not know this key.
- Native Wayland operation of the V2 binary works only
  with system Qt 5.15.19 plus Wayland plugin from the
  qt5-wayland package (5.15.19+kde+r55-1, fetched per
  pacman URL only into /tmp, nothing installed): with
  the bundled Qt 5.15.3 the 5.15.19 plugin crashes
  resp. does not load (both ways tested).

## 10. Appendix: UI-relevant files (Master, lines)

- src/main.cpp: 136 (entry, settings, language, arguments)
- src/mainwindow.cpp: 461 (main window layout, icons)
- src/gui/thememanager.cpp: 129 (palettes, theme switching)
- src/gui/circuitwidget/circuitwidget.cpp: 584 (bars, panel splitter, actions)
- src/gui/circuitwidget/circuit.cpp: 1311 (scene, background, components)
- src/gui/circuitwidget/circuitview.cpp: 346 (view, zoom, background forwarding)
- src/gui/componentlist/componentlist.cpp: 686 (tree, search, categories)
- src/gui/editorwidget/editorwindow.cpp: 327 (editor window, debugger creation)
- src/gui/editorwidget/editorwidget.cpp: 960 (tab management, DocPages)
- src/gui/editorwidget/codeeditor.cpp: 1108 (editor, line numbers, current line)
- src/gui/editorwidget/highlighter.cpp: syntax highlighting from syntax files
- src/gui/editorwidget/compiler.cpp: compiler definitions (XML)
- src/gui/editorwidget/debuggers/: 8 debugger classes (ino, avrgcc, xc8, sdcc, gcbasic, as, gpasm plus base)
- src/gui/appdialogs/: appdialog.app (settings), infowidget (Simulation Time), currentwidget (current), about
- src/gui/properties/: property widgets and Prop classes
- src/gui/dataplotwidget/plotdisplay.cpp: 439 (oscilloscope painting, hardcoded colors)
- src/gui/memory/: ramtable.cpp 503, mcumonitor, watcher, memtable, valuewidget
- src/gui/serial/: console.cpp (own palette black/green), serialmon (dialog), terminal
- src/gui/filebrowser/: filewidget.cpp, filebrowser.cpp (files tab)
- src/gui/outpaneltext.cpp: 132 (log panel with own palette)
- src/gui/outpaneltext.h, src/gui/sourcewidget.cpp, dialwidget, joystickwidget, custombutton/customdial/customslider/updobutton: further small widgets of the surface

## 11. Iteration 9+10 notes (component list uniformity)

Render analysis of the side panel subsurfaces (live
measurement): tree surface and category rows approx.
(39,40,54) - the category brushes from TreeItem::setTheme
(darker 500) are overridden by the transparent ::item rule
in the stylesheet, hence already level. Search field
approx. (40,41,55), likewise level. Outliers were the
scrollbar track without background rule (56,61,87, palette
window only) and the tab bar (53,56,74, palette background
without pane below). Fixed via kitty.qss: QTreeWidget/
QTreeView QScrollBar with rgba(26,27,38,0.15) (same alpha
as the tree viewport, same stack below) and the tab bar of
the side panel tab widget with rgba(26,27,38,0.80) (no pane
behind the bar, hence higher alpha needed).

Iteration 10: The widget-background rule from iteration 9
did not suffice for the scrollbar track (Fusion paints the
track via sub-page/add-page) - both sub-controls of the
tree scrollbars received the same 0.15 fill as the tree
viewport. (Later superseded by the handle-color finding,
iterations 11 to 13 in the transparency guide.)

Iterations 11 to 13: The widget-background rule from
iteration 9 did not reach for the scrollbar track (Fusion
paints the track via sub-page/add-page) - both sub-controls
of the tree scrollbars received the same 0.15 fill as the
tree viewport. The track color therefore follows the
handle color in Fusion (derived darker by 105). Handle of
the tree scrollbars set to rgba(38,40,52,0.85) in
iteration 13 - the track then followed the tree surface.
