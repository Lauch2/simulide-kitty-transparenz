# SimulIDE - Struktur und Inhalt mit Fokus auf die UI

Stand der Recherche: 2026-12-15, aus dem Quellcode-Stand Master
(Repo Arcachofo/SimulIDE-dev, lokaler Klon /tmp/simulide-src,
HEAD d322836b) und aus der Binary SimulIDE_2-R261223_Lin64
(offizieller Download, AppImage) sowie dem Systempaket
simulide 1.1.0_SR2-3. Wo der Source die Binary nicht beschreibt
(AppImage-Interna), ist das gesondert markiert.

## 1. Uberblick

SimulIDE ist ein Echtzeit-Schaltungssimulator (Qt5, C++) mit
integriertem Code-Editor und Debugger fuer Mikrocontroller
(AVR, PIC, Arduino, MCS51, 8051, Z80 u.a.). Es gibt zwei Linien:

- 1.x (hier installiert: 1.1.0_SR2 von Artix): stabil, keine
  Theme-Unterstuetzung in der UI. Die Circuit-Flaeche ist im Code
  hart auf helles Creme (RGB 240,240,210) gemalt, das Raster auf
  (210,210,210). Belegt im Vor-Theme-Commit der Git-Historie
  (Elterncommit von 207f17d1, Circuit::drawBackground).
- 2.x (Master / Download R261223): in Entwicklung liegend, aber
  laut Website alltagstauglich. Fuehrt den ThemeManager ein
  (eingefuehrt am 2026-04-21, Commit 207f17d1 "Added dark theme
  basic implementation") mit dunkler Palette, dunklem Canvas
  und invertierten Icons. Fuer die UI-Anpassungen in /tmp wird
  ausschliesslich die 2.x-Binary eingesetzt.

## 2. Repo-Struktur

Top-Level: src, resources, plugins, SimulIDE.pri, build_XX,
.github, README.md, COPYING (AGPLv3).

src/ im Uberblick:

- main.cpp (136 Zeilen): Programmeinstieg, QApplication,
  Uebersetzung, simulide.ini laden, optionale Dateiargumente
  und Test-/No-GUI-Modi.
- mainwindow.cpp/.h (461 Zeilen): Hauptfenster, Layout, Icons.
- gui/: die komplette Oberflaeche (Details in Abschnitt 5).
  Unterordner: editorwidget, circuitwidget, componentlist,
  appdialogs, dataplotwidget, memory, serial, filebrowser,
  properties, testing.
- components/: Bauteile nach Gruppen (active, passive, logic,
  micro, outputs, sources, switches, meters, graphical,
  connectors, other, subcircuits) mit comp2pin, iocomponent,
  logiccomponent, linkercomponent als Basisklassen.
- simulator/ und microsim/: Simulationskern (Knoten, Pins,
  Elemente, Matrixloesung), keine UI.
- angel/: Skriptsprache fuer scripted Devices.
- icons/, application.qrc: Ressourcen (Icons, Uebersetzungen).

Wichtige UI-Dateien mit Zeilenzahl (Master):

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

## 3. Startup-Ablauf (main.cpp sinngemaess)

1. Qt-Nachrichten auf eine eigene Ausgabe umbiegen
   (Debug-Meldungen gehen zusaetzlich ins Circuit-Fenster).
2. QApplication erzeugen. Die Settings-Datei wird ueber
   QStandardPaths AppDataLocation plus simulide.ini im
   Ini-Format gelesen - unter Linux also in der Regel
   ~/.local/share/simulide/simulide.ini, Gruppe General.
3. Sprache aus den Settings oder System-Locale, passende
   .qm-Uebersetzung laden (Ressourcen simulide_de.qm etc.).
4. MainWindow erzeugen und anzeigen. Im MainWindow-Konstruktor
   laufen der Reihe nach: Fusion-Stil setzen, ThemeManager
   erzeugen, Widgets bauen (createWidgets), Settings lesen
   (readSettings) - dort wird auch das Theme gesetzt
   (Schluessel theme in der ini: 0 = Light, 1 = Dark).
5. Optionale Kommandozeile: -nogui versteckt die GUI,
   -test startet einen BatchTest, eine .sim1/.sim2-Datei wird
   nach 500 ms als Schaltung geladen, jede andere vorhandene
   Datei wird im Editor geoeffnet.

## 4. Hauptfenster-Layout (MainWindow::createWidgets)

Das Zentral-Widget ist ein horizontaler QSplitter mit drei
Bereichen (Startgroessen 150 / 350 / 500):

- Links: QTabWidget als Seitenpanel mit drei Tabs:
  Komponenten (Suchfeld plus ComponentList-Baum),
  Bibliotheken (Installer) und Dateien (FileWidget).
- Mitte: CircuitWidget mit eigener Werkzeugleiste oben und
  einem eigenen Splitter darunter: links die CircuitView
  (eigentliche Zeichenflaeche), rechts ein Panel-Splitter mit
  CurrentWidget plus InfoWidget (Simulation Time usw.) oben
  und der OutPanelText (Log) darunter.
- Rechts: EditorWindow mit Editor-Widget und eigenem
  Ausgabe-Panel fuer Compiler-/Debugger-Ausgaben.

Darunter liegt eine zentrale Status-/Meldungszeile in der
Circuit-Werkzeugleiste (msgLabel). Die Fenster starten
maximiert.


## 5. UI-Bereiche im Detail

Jeder Bereich mit Klasse, Datei, Aufgabe und Hintergrundquelle.
Die Hintergrundquelle entscheidet, ob Stylesheets, Palette oder
Binary-Patches ueberhaupt greifen koennen.

### 5.1 Obere Kontrollleisten (Referenzbereich)

- Was: Werkzeugleisten des CircuitWidget (Datei-Aktionen,
  Zoom, Simulation Start/Pause, Einstellungen, Hilfe, About,
  dazu File-Button, Info-Button und eine Meldungsbeschriftung
  in der Leiste) sowie die Leisten des EditorWindow.
- Klassen/Dateien: QToolBar und QToolButton im
  circuitwidget.cpp und editorwindow.cpp; Aktionen als
  QAction-Objekte in CircuitWidget (newCircAct, openCircAct,
  saveCircAct, saveCircAsAct, zoomFitAct, zoomSelAct,
  zoomOneAct, powerCircAct, pauseSimAct, settAppAct,
  infoAct, aboutAct, aboutQtAct).
- Hintergrund: QPalette Window (in V2 vom ThemeManager gesetzt),
  kein eigenes Malen. Icons kommen als Ressourcen-Dateien und
  werden im Darkmode vom ThemeManager invertiert
  (MainWindow::updateIcons laedt sie ueber ThemeManager::icon).

### 5.2 Seitenpanel links (QTabWidget)

- Tabs: Komponenten, Bibliotheken (Installer), Dateien.
- Komponenten-Tab: Suchfeld (QLineEdit mit Platzhalter
  "Search Components" und Loesch-Button) darueber der
  ComponentList-Baum (QTreeWidget) mit Kategorien wie
  Messgeraete, Eingaenge und Quellen, Schalter, Passive
  Bauteile, Aktive Bauteile, Ausgaenge, Mikrocontroller.
  Die Kategorie-Kopfzeilen setzen im Original eine helle
  Hintergrundfarbe ueber Item-Pinselfarben - im Darkmode ohne
  Stylesheet bleiben sie hell (in unseren Screenshots sichtbar).
- Bibliotheken-Tab: Installer-Widgets (InstallItem) mit
  eigenen Paletten fuer Buttons und Namensfelder
  (installitem.cpp, mehrere setPalette-Aufrufe).
- Dateien-Tab: FileWidget (QSplitter aus filebrowser/) mit
  Datei-Baum.

### 5.3 Circuit-Zeichenflaeche (Mitte)

- Klassen: CircuitView (QGraphicsView) zeigt Circuit
  (QGraphicsScene). Datei circuitview.cpp / circuit.cpp.
- Hintergrund: Circuit::drawBackground fuellt die ganze Szene
  deckend mit Theme-Farbe Index 0 und malt das Raster mit
  Farbe Index 1 (V2). In 1.1 hartcodiert RGB (240,240,210)
  Fuellung und (210,210,210) Raster. Ein Stylesheet auf dem
  QGraphicsView aendert an dieser Fuellung nichts.
- Inhalt: Bauteile, Leitungen, Pins und Knoten werden mit
  eigenen Farben gemalt (Komponentenfarben aus dem
  ThemeManager-Index 2 fuer Koerper und 3 fuer Pins,
  Verbindungen und Vordergrund). Das ist Inhalt, kein
  Hintergrund, und bleibt in unseren Anpassungen deckend.

### 5.4 Panel rechts neben dem Canvas (Info und Strom)

- Aufbau: QSplitter im CircuitWidget, oben ein Stapel aus
  CurrentWidget (aktueller Strom, appdialogs/currentwidget)
  und InfoWidget (Simulation Time, Target Speed, Real Speed,
  Engine Load, Update Load, Real FPS), darunter die
  OutPanelText-Logflaeche.
- InfoWidget: Formular aus infowidget.ui. Jedes Label traegt
  im .ui eine eigene Teil-Palette mit nur der Rolle WindowText
  (z. B. Rot 170,0,0 fuer Warnhinweise). Der Widget-Hintergrund
  selbst setzt keine Farbe und faellt auf die Anwendungspalette
  zurueck - in der Praxis wirkt er heller als die Leiste, weil
  die Labels eigene Paletten-Initialisierung mit sich bringen.
- CurrentWidget: ebenfalls .ui-Formular (currentwidget.ui)
  mit Stromanzeige.

### 5.5 Logbereich (OutPanelText)

- Klasse OutPanelText (QPlainTextEdit) in outpaneltext.cpp,
  wird vom CircuitWidget als mehrzeiliges Panel unter der
  Infoflaeche gezeigt und nimmt Compiler-, Debugger- und
  Simulationsmeldungen auf (appendLine mit Textpuffer).
- Eigene Palette hart im Konstruktor:
  Base RGB (35,30,60), Text RGB (190,190,150), Schrift
  Ubuntu Mono schmal. Diese Palette sitzt ueber der
  Anwendungspalette - Stylesheets auf QPlainTextEdit wirken
  trotzdem auf den Hintergrund, was unsere Abdunklung dort
  nachweislich getan hat.
- Das gleiche Widget wird vom Editor als Compiler-Ausgabe
  (m_outPane) an alle Debugger uebergeben.

### 5.6 Editorbereich (rechts)

- Aufbau: EditorWindow enthaelt ein EditorWidget (QTabWidget
  aus DocPage-Eintrag pro Datei) und das Ausgabe-Panel.
  Jede DocPage verbindet einen CodeEditor mit
  Zeilennummernflaeche (eigene kleine QWidget-Klasse mit
  paintEvent nur fuer die Nummern).
- CodeEditor (QPlainTextEdit) in codeeditor.cpp: keine aktive
  setPalette-Aufrufe (nur auskommentiert), Hintergrund kommt
  aus der Anwendungspalette (Rolle Base). Der Highlighter
  setzt nur Token-Farben aus Syntax-Dateien
  (codeeditor/syntax, im Darkmode *_dark.syntax falls
  vorhanden); eine Dokument-Hintergrundfarbe setzt er nicht.
- Die leere Editorflaeche ohne geoeffnete Datei ist die
  Tab-Flache selbst (Hintergrund Palette Window ueber dem
  TabWidget-Pane) - sie ist die Flache, die in unseren
  Screenshots rechts hell durchscheint, nicht der Viewport.

### 5.7 Compiler und Debugger

- Compiler-Beschreibungen liegen als XML-Dateien unter
  codeeditor/compilers (im Binary-Paket als Datenordner).
  Ein Compiler kennt Schritte (step) mit Befehl und
  Argumenten; Platzhalter wie Dateipfad, Baurichtung,
  Include-Pfad, Geraet und Familie werden ersetzt.
  Der ToolPath aus den Compiler-Einstellungen wird vor jeden
  Befehl gesetzt.
- Debugger-Klassen (editorwidget/debuggers): BaseDebugger
  als Basis, dazu InoDebugger (Arduino, Versionen 1 und 2
  ueber arduino-builder bzw. arduino-cli unterhalb von
  resources/app), AvrGccDebugger, Xc8Debugger, SdccDebugger,
  GcbDebugger, asDebugger, GpUtilsDebug.
- InoDebugger-Extras: Board-Auswahl (Uno, Mega, Nano,
  Duemilanove plus Custom), CustomBoard-Feld und Include-
  Pfad (wird als Libraries-Pfad an arduino-cli gegeben).
- Alle Debugger schreiben Ausgaben in dasselbe OutPanelText
  des Editors und setzen Breakpoints ueber die
  Debugger-Fenster (RAM, Plot, Watcher).

### 5.8 Datenplot (Oszilloskop-Ansicht)

- Klasse PlotDisplay (QWidget) in dataplotwidget/.
  Malt seinen Hintergrund selbst: Hauptflaeche voll deckend
  schwarz (QColor 0,0,0 als gefuelltes abgerundetes Rechteck),
  Seitenraender in QColor (10,15,50), Rasterfarben grau
  (70, 70, 70), (100, 100, 100), (200, 200, 200) und
  Kanalfarben je nach Modus (z. B. 200,200,60 dunkel).
- Ein Stylesheet kann diese Eigenmalerei nicht ueberschreiben;
  nur ein Binary-Patch der Farbwerte in der Malfunktion wuerde
  greifen (Werte liegen nicht als einfache 32-Bit-Konstanten
  in der Binary vor, sie werden als RGB-Tripel uebergeben).

### 5.9 Speicher- und Beobachtungsfenster

- RamTable (QWidget mit .ui) zeigt den Speicher eines
  Mikrocontrollers mit Kopfzeile (HeaderWidget) und
  Watcher-Fenster (Watcher mit Watch-Liste).
- McuMonitor verwaltet diese Fenster; der Watcher oeffnet
  zusaetzlich die Serial-Konsole (Console) fuer den
  ausgewählten Prozessor.

### 5.10 Serielle Konsole und Monitor

- Console (QPlainTextEdit) in serial/console.cpp mit eigener
  Palette: Base Qt::black, Text Gruen (150,255,100);
  eingegebene und empfangene Daten werden mit
  Zeichenformaten (Gruen 0xB4FF64, Weiss) eingefuegt.
- SerialMonitor ist ein QDialog (.ui) fuer UART-Verkehr
  eines TransModule, mit Sende- und Pausensteuerung.

### 5.11 Dialoge und Eigenschaftensystem

- AppDialog (Einstellungen) mit den Reitern App (Sprache,
  Theme Light/Dark, Schrift, Skalierung, User-Datenordner,
  Update-Pruefung), Circuit (Canvas, Raster, Scrollbars,
  Gitteranimation, Canvas-Groesse, FPS, Komponenten-
  Shortcuts, Auto-Backup, Undo-Schritte) und Simulation
  (Tempo, Schritte pro Sekunde, Reaktiv, Iterationen).
  Die Theme-Auswahl existiert nur in V2.
- Eigenschaften-System in properties/: PropDialog mit
  Wert-Widgets (BoolVal, EnumVal, NumVal, StrVal, TextVal,
  ColorVal, PathVal, LabelVal) und Prop-Klassen
  (BoolProp, IntProp, DoubleProp, StringProp, ColorProp
  u.a.). ColorVal setzt seine Farbfeld-Palette selbst.
- About-Dialog und der Find/Replace-Dialog des Editors
  (editorwidget/dialogs) sind Standard-Qt-Dialoge und
  erben die Anwendungspalette.

### 5.12 Datei-Browser und Bibliotheken

- FileWidget (QSplitter) mit FileBrowser fuer den
  Dateien-Tab im Seitenpanel.
- Installer (ComponentList-Verwaltung) laedt Komponentensaetze
  aus XML-Dateien (z. B. espressif.xml) und zeigt sie in der
  Liste; die Screenshots zeigen die geladenen Saetze im Log.

### 5.13 Was es in V2 (Master) gibt und in 1.1 nicht

- ThemeManager komplett (Palette Dunkel/Hell, Canvas-Farben,
  Icon-Invertierung fuer graue PNG-Icons).
- App-Settings mit Theme-Auswahl (Light/Dark), Startup liest
  theme aus der ini.
- Dynamische Fenster-Icons ueber ThemeManager::icon in
  Hauptfenster, ComponentList, CircuitWidget und
  EditorWindow (updateIcons-Aufrufe).
- DiffView/serielle Fenster sind in beiden Linien vorhanden;
  die Plot- und Konsolenfarben sind in beiden hartcodiert.


## 6. ThemeManager im Detail (nur V2/Master)

Dateien: src/gui/thememanager.h und .cpp (129 Zeilen).
Enum Theme mit Light und Dark. Der Manager haelt zwei
Paletten und zwei Farbtabellen mit je vier Eintraegen:

Farb-Index (fuer Bauteile und Canvas):
- 0: Circuit-Hintergrund und Bauteil-Hintergrund
  dunkel FF1E1E28, hell FFF0F0D2
- 1: Circuit-Vordergrund (Raster)
  dunkel FF30303A, hell FFD2D2D2
- 2: Bauteil-Koerper dunkel FF000000, hell FFFFFFFF
- 3: Bauteil-Vordergrund, Pins und Verbindungen
  dunkel FFD0D0C5, hell FF000000

Nutzer dieser Indizes: Circuit (0 und 1), Component
(0 fuer Umlauf, 2 fuer Koerper, 3 fuer Vordergrund),
ConnectorLine und Pin (3).

Dunkle QApplication-Palette (Auswahl, Alpha ff ueberall):
Fenstertext aktiv F0F0F0, inaktiv D0D0D0;
Text aktiv F0F0E0, inaktiv D0D0C0, deaktiviert 606060;
ButtonText aktiv F0F0E0, inaktiv E0E0D0, deaktiviert 808080;
Base inaktiv 25252E, aktiv 1E1E28; Window aktiv 282828;
Button aktiv 323232. Die helle Palette ist eine unveraenderte
Standard-QPalette (wird im Code nie gefuellt).

setTheme wirkt auf: QApplication-Palette, ComponentList
(setTheme), Icons von CircuitWidget, EditorWindow und
MainWindow (updateIcons) und loest ein Update der
Circuit-Zeichenflaeche aus. Die Icon-Invertierung dreht nur
vollstaendig graue PNGs um (Luminanz invertiert, bei 235
gekappt) - farbige Icons bleiben unveraendert. Die
Komponenten-Bilder selbst invertiert der ThemeManager nicht.

## 7. Unterschiede 1.1.0_SR2 (installiert) zu V2 (Master)

- Kein ThemeManager, keine Theme-Einstellung in den
  App-Settings. Canvas-Fuellung und Raster hartcodiert
  (siehe Abschnitt 1).
- Dieselbe Fensterstruktur (Hauptfenster, Editor, Debugger)
  in den Grundzuegen; die Debuggertypen und Compiler-XMLs
  sind in beiden Linien vorhanden.
- Binary: 1.1 laeuft gegen die System-Qt (5.15.19 auf diesem
  Rechner) als XWayland-Fenster. Die V2-AppImage-Binary
  (R261223) ist statisch bzw. mit gebuendelter Qt 5.15.3
  ausgeliefert und bringt nur das XCB-Plattformplugin mit -
  natives Wayland geht mit ihr nur ueber System-Qt plus ein
  passendes Wayland-Plugin (siehe Abschnitt 9).

## 8. Unsere Anpassungen in /tmp (Zuordnung Bereich zu Mechanik)

Arbeitsordner: /tmp/simulide-v2 (alles nur dort, echte Configs
unberuehrt). Patch-Dateien liegen im extrahierten Baum unter
extracted/squashfs-root/usr/bin/ (simulide.orig Original,
simulide-alpha0, simulide-alpha115, simulide-kitty,
simulide-kitty2 bis simulide-kitty5). Die Launcher kopieren
die jeweils gewaehlte Patch-Version beim Start in den Slot
usr/bin/simulide.

Binary-Patches (alle in der ThemeManager-Konstruktor-Region
der extrahierten Binary, nur Farb-Immediates):
- Hintergrundfarben (Canvas dunkel/hell, Palette
  Basis/Window/Button) auf Alpha 0 (komplett entfernt) oder
  Alpha 115 (0.45, Kitty-Niveau) oder zusaetzlich mit
  Kitty-Farbwerten aus current-theme.conf (Hintergrund
  #1a1b26, Text #c0caf5 / #a9b1d6 / #414868,
  Raster und Button #292e42) - je nach Launcher.
- Canvas-Farbe in der juengsten Patch-Version #39415c,
  Alpha 115 (vorher #24283b, #202636, #1a1b26 in frueheren
  Iterationen). Vordergrund-, Text- und Pin-Farben bleiben
  immer deckend (Alpha 255).

Stylesheet-Kaskade (kitty.qss ist die aktive Datei, Regeln
spaeter im File ueberschreiben fruehere):
- Basis: alle Flaechen transparent, Palette liefert den Ton.
- Component-List: Widget 0.10 plus Viewport 0.15 Iterations-8
  (davor 0.35 plus 0.55 Generik) - per Nutzer-Feedback als
  perfekt markiert und seither nur ueber die Tab-Flache
  indirekt veraendert.
- Log (OutPanelText ueber QPlainTextEdit/QTextEdit plus
  generischer Scrollarea-Viewport 0.55): per Nutzer-Feedback
  perfekt, unveraendert seit Iteration 4.
- Editor: CodeEditor-Regeln 0.75 (Widget plus Nachfahren)
  und Tab-Flache (QTabWidget::pane) 0.75; die leere
  Editorflache ohne geoeffnete Datei wird darueber dunkel,
  der geoeffnete Code-Viewport folgt der Palette.
- InfoWidget: Flaeche 0.85, Labels transparent (einheitlich,
  keine Boxen um Buchstaben).
- Console (seriell): 0.45 wie Palette. PlotDisplay: QSS
  wirkungslos gegen seine Eigenmalerei (siehe 5.8).
- Menues und Combo-Dropdowns bleiben fast deckend (Lesbarkeit).

Fenster-Opacity (Hyprland, Laufzeit per hyprctl eval):
- run-transparent.sh und run-permanent-transparent.sh setzen
  0.82 bis 0.85 per Titel-Regel auf SimulIDE_2-Fenster.
- run-kitty-transparent.sh setzt keine Opacity (rein
  Hintergrund-Alpha aus dem Patch, Fenster-Opacity 1.0).
- Dauerhafte Alternative als Datei:
  hyprland-simulide-transparent.lua (Opacity 0.85, Klasse
  simulide) - liegt nur in /tmp, in der echten Hyprland-
  Config nicht aktiviert. Laufzeitregeln aus Tests bleiben
  in der aktuellen Hyprland-Session aktiv, bis die Config
  neu geladen wird.

Launcher im Ordner:
- run.sh: V2 dunkel ohne Transparenz (Sandbox-Config).
- run-transparent.sh: Original-Binary plus Opacity-Regel.
- run-patched-transparent.sh: Alpha-0-Patch, XCB, Opacity.
- run-kitty-transparent.sh: Kitty-Patch (Alpha 115 mit
  Kitty-Farben), natives Wayland, keine Opacity-Regel.
- run-permanent-transparent.sh: Alpha-0-Patch, natives
  Wayland, Opacity 0.85.

## 9. Binary-Hinweise (wo der Source nicht reichte)

- Das Linux64-Tarball enthaelt die AppImage-Datei simulide
  sowie data/ (u. a. esp32-Ressourcen und qemu) und examples/.
  Entpackt hat die AppImage nur das XCB-Plattformplugin
  (usr/plugins/platforms/libqxcb.so) und Qt 5.15.3 als
  Shared Libraries unter usr/lib mit RUNPATH auf das
  eigene Verzeichnis; eine qt.conf verweist auf usr/plugins.
- UI-Texte stecken komprimiert in den Ressourcen der Binary
  (strings-Funde sind rar); die Architektur wurde deshalb
  primaer aus dem Source und erst fuer Patch-Offsets aus
  der Binary selbst (Byte-Muster der Farb-Immediates)
  gelesen. Das Extraktionsverzeichnis der AppImage
  liegt in extracted/squashfs-root.
- Settings: V2 schreibt seine simulide.ini in den
  QStandardPaths-Datenort (bei Sandbox-Start per
  XDG_DATA_HOME und HOME nach /tmp umgebogen); der
  Schluessel theme (0/1 in Gruppe General) steuert das
  Theme beim Start. 1.1 kennt diesen Schluessel nicht.
- Wayland-Nativbetrieb der V2-Binary geht nur mit
  System-Qt 5.15.19 plus Wayland-Plugin aus dem
  qt5-wayland-Paket (5.15.19+kde+r55-1, per pacman-URL
  nur nach /tmp geladen, nichts installiert): Mit der
  gebuendeltem Qt 5.15.3 stuerzt das 5.15.19-Plugin ab
  bzw. laedt nicht (beide Wege getestet).

## 10. Anhang: UI-relevante Dateien (Master, Zeilen)

- src/main.cpp: 136 (Einstieg, Settings, Sprache, Argumente)
- src/mainwindow.cpp: 461 (Hauptfenster-Layout, Icons)
- src/gui/thememanager.cpp: 129 (Paletten, Theme-Umschaltung)
- src/gui/circuitwidget/circuitwidget.cpp: 584 (Leisten, Panel-Splitter, Aktionen)
- src/gui/circuitwidget/circuit.cpp: 1311 (Szene, Hintergrund, Bauteile)
- src/gui/circuitwidget/circuitview.cpp: 346 (Ansicht, Zoom, Hintergrund-Weiterleitung)
- src/gui/componentlist/componentlist.cpp: 686 (Baum, Suche, Kategorien)
- src/gui/editorwidget/editorwindow.cpp: 327 (Editor-Fenster, Debugger-Erzeugung)
- src/gui/editorwidget/editorwidget.cpp: 960 (Tab-Verwaltung, DocPages)
- src/gui/editorwidget/codeeditor.cpp: 1108 (Editor, Zeilennummern, aktuelle Zeile)
- src/gui/editorwidget/highlighter.cpp: Syntax-Highlighting aus Syntax-Dateien
- src/gui/editorwidget/compiler.cpp: Compiler-Definitionen (XML)
- src/gui/editorwidget/debuggers/: 8 Debugger-Klassen (ino, avrgcc, xc8, sdcc, gcbasic, as, gpasm plus Basis)
- src/gui/appdialogs/: appdialog.app (Einstellungen), infowidget (Simulation Time), currentwidget (Strom), about
- src/gui/properties/: Eigenschafts-Widgets und Prop-Klassen
- src/gui/dataplotwidget/plotdisplay.cpp: 439 (Oszilloskop-Malerei, hartcodierte Farben)
- src/gui/memory/: ramtable.cpp 503, mcumonitor, watcher, memtable, valuewidget
- src/gui/serial/: console.cpp (eigene Palette schwarz/gruen), serialmon (Dialog), terminal
- src/gui/filebrowser/: filewidget.cpp, filebrowser.cpp (Dateien-Tab)
- src/gui/outpaneltext.cpp: 132 (Log-Panel mit eigener Palette)
- src/gui/outpaneltext.h, src/gui/sourcewidget.cpp, dialwidget, joystickwidget, custombutton/customdial/customslider/updobutton: weitere kleine Widgets der Oberflaeche

## 11. Iteration 9 (2026-12-15): Liste vollstaendig einheitlich

Render-Analyse der Seitenpanel-Teilflaechen (Messung an der
live laufenden Instanz, linke Streifen-Spalten): Baumflaeche
und Kategorie-Zeilen ca. (39,40,54) - die Kategorie-Brushes
aus TreeItem::setTheme (darker 500) werden von der
transparenten ::item-Regel im Stylesheet ueberschrieben, daher
schon gleichauf. Suchfeld ca. (40,41,55), ebenfalls gleichauf.
Ausreisser waren die Scrollbar-Schiene ohne Hintergrundregel
(56,61,87, nur Palette-Window) und die Tab-Leiste
(53,56,74, Paletten-Hintergrund ohne Pane darunter).
Behoben ueber kitty.qss: QTreeWidget/QTreeView QScrollBar
mit rgba(26,27,38,0.15) (gleiches Alpha wie der Tree-
Viewport, gleicher Stapel darunter) und die Tab-Leiste des
Seitenpanel-TabWidgets mit rgba(26,27,38,0.80) (kein Pane
hinter der Leiste, daher hoeheres Alpha noetig).

Iteration 10: Die Widget-Hintergrund-Regel aus Iteration 9
reichte fuer die Scrollbar-Schiene nicht (Fusion malt die
Schiene ueber sub-page/add-page) - beide Sub-Controls der
Baum-Scrollbars erhielten dieselbe 0.15-Fuellung wie der
Tree-Viewport.

Iteration 11 bis 13: Die Scrollbar-Schiene im Baum liess sich
weder per Widget-Hintergrund (Basisregel QScrollBar:vertical
gewinnt bei gleicher Spezifitaet - eigener wins braucht
:vertical im Selektor) noch per Paletten-Patch aendern
(Window/Base/Button-Testfarben blieben wirkungslos, weil das
Stylesheet-Style-System die Palettenrollen aus den QSS-Regeln
ableitet). Fusion malt die Schiene als Verlauf aus der
Handle-Farbe (darker 105). Loesung: Handle-Farbe der
Baum-Scrollbars auf rgba(38,40,52,0.85) - die Schiene folgt
damit der Baumflaeche inklusive Tapetenverlauf. Rot- und
Gruen-Diagnosen (Widget-Hintergrund rot, Handle gruen) sind
aus der QSS entfernt.

Iteration 14 bis 17: Pixel-Vollangleichung aller Bereiche.
Befunde: QColor(uint) ignoriert das Alpha-Byte (Canvas-
Fuellung immer deckend aus den unteren 24 Bit, effektive
Deckkraft ca. 0.85 ueber dem darunterliegenden Stapel);
Palettenrollen (Window/Button/Base) beeinflussen die
Flitaechen ueberhaupt nicht, weil die QSS alle Flaechen
transparent macht und der Stapel darunter (Fenster-
Hintergrund plus Tapete) durchscheint. Ergebnis: Leisten,
Tab-Leiste, Suche, Baum, Editor-Fläche, Info, Log und
Log-Schiene zeigen denselben transparenten Stapel und sind
ueber jedem Hintergrund exakt gleich (35,30,60)-Tapete:
(40,35,65); helle Tapete: (225,225,225); dunkle Tapete:
(19,19,29). Canvas-Fuellung per Patch kitty9 auf
(40,35,65) gesetzt (ueber der (35,30,60)-Tapete exakt
gleichauf, ueber anderen Tapeten um 0.85*(Eigenfarbe
minus Tapetenstapel) abweichend). Baum-Scrollbar-Schiene
folgt der Handle-Farbe (Fusion, darker 105) mit ca. 0.75
Deckkraft; Griff-Alpha 0.35 haelt sie nah am gemeinsamen
Ton. Temporäre Uni-Tapeten per swaybg -c (WAYLAND_DISPLAY
explizit noetig), danach Original (snow.png aus der
hyprland.lua) wiederhergestellt.

Iteration 18 bis 19: Angleichung an das offene Kitty-
Fenster daneben (Workspace 3, gemessen (34,31,53) ueber
Uni (35,30,60) bei Kitty-Deckkraft 0.45). Mechanismus:
eine einzige Schicht auf dem Hauptfenster
(QMainWindow rgba(37,34,53,0.45) in der QSS) - alle
transparenten Flaechen und das Log folgen ihr ueber
jeden Hintergrund exakt wie Kitty; Canvas-Fuellung per
Patch kitty10 auf (34,31,53); Baum-Schiene ueber
Handle rgba(36,33,56,0.35). Canvas bleibt ueber fremden
Hintergruenden um seinen 0.85-Eigenanteil abweichend
(QColor(uint) ignoriert Alpha), die Schiene um ca. 0.29.
Launcher: run-kitty10-transparent.sh.

Iteration 20 bis 21: Schicht-Interpolation auf Kitty.
Iter19 (37,34,53@0.45): wirksame Deckkraft 0.595.
Iter20 (8,8,38@0.25): wirksame Deckkraft 0.378.
Kitty wirksam 0.457 bei Eigenfarbe ca. (29,29,43).
Iteration 21: QMainWindow rgba(25,26,36,0.32) aus der
Interpolation beider Messpunkte. Canvas bleibt die
deckende Ausnahme (Eigenanteil ca. 0.65-0.85 je nach
Untergrund), Baum-Schiene folgt mit ca. 0.15-0.29.
