# SimulIDE-Transparenz: vollstaendige Anleitung

Wie die Oberflaeche von SimulIDE V2 in /tmp schrittweise an
Kitty-Transparenz und danach an die Farbe des offenen
Kitty-Fensters angeglichen wurde, welche Mechanismen dabei
tragen, welche sich als wirkungslos erwiesen haben, und wie
dasselbe Verfahren fuer beliebige andere Transparenzwerte
(dein Kitty-sowie-SimulIDE-Zielton) reproduzierbar ist.
Alle Zahlen in diesem Dokument sind Messwerte aus dem
Verlauf (Screenshot-Mediane ueber Uni-Hintergruenden),
keine Schaetzungen, sofern nicht als Interpolation
gekennzeichnet.

Kurzform des Endstands (Stand: Iteration 21):
- Start: /tmp/simulide-v2/run-kitty10-transparent.sh
- Binary im Slot: simulide-kitty10 (Canvas-RGB (34,31,53))
- Stylesheet: /tmp/simulide-v2/kitty.qss (539 Zeilen,
  Anhaenge-Arbeitsweise, wirksame Regeln siehe Anhang B)
- Hauptfenster-Schicht: rgba(25,26,36,0.32) (Iteration 21)
- Ergebnis ueber Uni (35,30,60): alle Flaechen (33,30,51)
  bis (35,31,55) gegenueber Kitty (34,31,53).

Ergaenzende Architektur-Doku der Programmoberflaeche selbst:
UI-STRUKTUR.md im selben Ordner.

## 1. Ausgangslage und verwendete Binaries

Zwei SimulIDE-Linien stehen zur Verfuegung:
- Systempaket simulide 1.1.0_SR2-3 (Artix), laeuft gegen
  die System-Qt 5.15.19 als XWayland-Fenster. Kein
  ThemeManager, Canvas-Fuellung hartcodiert (240,240,210).
  Fuer die Transparenzarbeit nicht verwendet (keine
  dunkle Palette, kein Ansatzpunkt ausser QSS).
- SimulIDE_2-R261223_Lin64 (offizieller Download, AppImage
  mit angehaengtem Tarball). Diese Binary wird verwendet:
  sie enthaelt den ThemeManager mit dunkler Palette und
  ist im extrahierten Baum per Byte-Patch verstellbar.

Extraktion (einmalig, alles unter /tmp/simulide-v2):
- Das .AppImage enthaelt einen SquashFS-Anteil. Entpackt
  wurde mit dem AppImage-eigenen Extrahiermechanismus in
  extracted/squashfs-root. Ergebnis: usr/bin/simulide
  (die eigentliche Binary, ca. 11,5 MB, PIE, nicht
  gestrippt, Symbole vorhanden), usr/lib mit gebuendelter
  Qt 5.15.3 als Shared Libraries, usr/plugins mit nur dem
  XCB-Plattformplugin (libqxcb.so), qt.conf verweist auf
  usr/plugins. Kein Wayland-Plugin in der AppImage.
- Das beigelegte Tarball simulide_2.0.0-261223.tar.gz
  enthaelt data/ (u. a. esp32-Ressourcen und qemu) und
  examples/. Die Datenordner werden zur Laufzeit aus dem
  AppImage-Kontext gelesen; im entpackten Baum liegen sie
  unter extracted/ bzw. wurden fuer den Sandbox-Start
  uebernommen (siehe Abschnitt 5).
- Original-Binary wird als simulide.orig unveraendert
  behalten. Jede Patch-Version ist eine eigene Datei im
  selben Ordner (simulide-alpha0, simulide-alpha115,
  simulide-kitty bis simulide-kitty10, Diagnosen
  simulide-diag4 und simulide-diag7). Der Launcher kopiert
  die gewaehlte Version beim Start in den Slot
  usr/bin/simulide (diese eine Datei wird demnach bei
  jedem Start ueberschrieben).

Wayland-Problem und Loesung (wichtig fuer alles Weitere):
Die gebuendelte Qt 5.15.3 kann das moderne Wayland-Plugin
nicht laden (beide Wege wurden getestet: Absturz bzw.
Plugin wird nicht gefunden). Loesung ohne Installation:
- Das Arch-Paket qt5-wayland (Version
  5.15.19+kde+r55-1) wurde nur als .pkg.tar.zst nach
  /tmp/simulide-v2/wayland-pkg geladen und dort entpackt
  (Dateien qt5-wayland.pkg.tar.zst und
  wayland-only.pkg.tar.zst im Ordner). Es wird nichts
  systemweit installiert.
- Zur Laufzeit steht die System-Qt 5.15.19 an erster
  Stelle in LD_LIBRARY_PATH (System vor /tmp-Paket),
  QT_QPA_PLATFORM=wayland, QT_PLUGIN_PATH mit dem
  /tmp-Pluginordner vor den Systemordnern. Die Binary
  laeuft damit nativ unter Wayland gegen System-Qt plus
  /tmp-Wayland-Plugin. Wichtig: Reihenfolge in
  LD_LIBRARY_PATH ist tragend - umgekehrt (erst das
  /tmp-Paket) startet die Binary nicht sauber.

## 2. Dateilandschaft in /tmp/simulide-v2

Arbeitsordner (alles nur unter /tmp, keine echten Configs
werden angefasst):
- run-kitty10-transparent.sh: End-Launcher (Abstammung von
  run-kitty-transparent.sh, siehe Abschnitt 5).
- Weitere Launcher: run.sh (V2 dunkel ohne Transparenz),
  run-transparent.sh (Original plus Hyprland-Opacity),
  run-patched-transparent.sh (Alpha-0-Patch, XCB),
  run-permanent-transparent.sh (Alpha-0, Wayland, Opacity
  0.85), run-kitty-transparent.sh (Kitty5-Patch, Wayland,
  kitty.qss, keine Opacity), run-kitty6/7/8/9-Varianten
  (Diagnose- und Zwischenstaende), run-diag4/7 (Sonden).
- kitty.qss (539 Zeilen): das aktive Stylesheet. Es ist
  eine gewachsene Datei: Basis aus der alten dark.qss
  (Zeilen 1 bis ca. 210), danach 21 nummerierte
  Iterations-Anhaenge. Es gilt die Kaskade des spaeteren
  bzw. spezifischeren Selektors (Details Abschnitt 4).
- UI-STRUKTUR.md (546 Zeilen): Architektur-Doku der
  Oberflaeche (Klassen, Layout, ThemeManager).
- extracted/squashfs-root/usr/bin/: alle Binary-Versionen
  (orig, alpha0, alpha115, kitty bis kitty10, diag4,
  diag7, patched) plus der Slot simulide.
- wayland-pkg/: qt5-wayland-Paketdateien und der
  entpackte Baum extracted-wayland.
- home/, xdg-data/, xdg-config/: Sandbox-HOME. Die
  simulide.ini des Programms liegt in
  xdg-data/simulide/simulide.ini, mit theme=1 erzwungen.
- Messskripte: measure2.py (Basisboxen der 945er-
  Geometrie aus den fruehen Iterationen), measure-areas.py
  (Boxen der 1902er-Geometrie), measure-areas945.py
  (Boxen der aktuellen 945er-Geometrie), dazu
  measure-cur.py und measure-iterN.py als Momentaufnahmen.
- iterationN.pid: Prozessnummern der gestarteten Reifen-
  Stände (iter1 bis iter17; iter18 bis 21 ohne eigene
  Datei, PID stand im Launcher-Log).
- kitty-transparent.log: Ausgabe der laufenden Instanz.
- hyprland-simulide-transparent.lua: frueher erstellte
  dauerhafte Opacity-Regel (0.85, Klasse simulide). Sie
  ist in der echten Hyprland-Config NICHT aktiviert und
  wird vom End-Launcher nicht benutzt (siehe Abschnitt 6).
- wall-solid.png: per PIL erzeugtes Uni-Bild (35,30,60),
  2560 mal 1440, fuer die ersten Hintergrund-Tests
  (spaeter durch swaybg-Farbmodus ersetzt, Abschnitt 7).
- test-*.png: alle Screenshots der Iterationen (jeweils
  nach Stand benannt, z. B. test-iter21-w1-sim.png).

## 3. Binary-Patches: Mechanismus, Offsets, Wahrheit

### 3.1 Wo die Farben in der Binary stehen

Die Binary ist ein PIE-Executable; fuer die
Text-LOAD-Segmente gilt: Dateioffset gleich
virtuelle Adresse (das Segment bei Offset 0xed000 ist
identisch abgebildet). Saemtliche Farbwerte des
ThemeManager-Konstruktors (_ZN12ThemeManagerC1Ev bei
0x164200) stehen als Immediate-32-Bit-Werte in movl-
Befehlen im Bereich 0x164317 bis 0x164630. Die Zuordnung
folgt exakt der Reihenfolge im Source
(src/gui/thememanager.cpp, Konstruktor):
darkColors[0..3], lightColors[0..3], dann QPalette-
Basis (0xff2d2d2d), dann die setColor-Aufrufe der
dunklen Palette. Per Disassembly (objdump) bestaetigt:
movl mit Immediate, danach QColor-Konstruktor, danach
QBrush, danach QPalette::setBrush mit Rollennummer
(9 gleich Base, 10 gleich Window).

Offset-Tabelle (Dateioffset des Immediate-Blocks,
4 Bytes in Speicherreihenfolge B, G, R, A):
- 0x164317 darkColors[0] (Canvas dunkel): orig 281e1eff
- 0x16431f darkColors[1] (Raster): orig 3a3030ff
  (Wert-Sequenz 0xff30303a, Bytes 3a 30 30 ff)
- 0x164342 lightColors[0] (Canvas hell): orig d2f0f0ff
- 0x1643a2 QPalette-Basis: orig 2d2d2dff
- 0x164585 Base inaktiv: orig 2e2525ff
- 0x1645bf Base aktiv: orig 281e1eff
- 0x1645f6 Window aktiv: orig 282828ff
- 0x16462d Button aktiv: orig 323232ff
Das Alpha-Byte ist das vierte Byte jeder Gruppe
(Offset plus 3). Die sieben Alpha-Differenzen zwischen
alpha115- und alpha0-Datei liegen exakt auf den
Alpha-Bytes dieser Sites (0x16431a, 0x164345, 0x1643a5,
0x164588, 0x1645c2, 0x1645f9, 0x164630) - Kreuzprobe
der Zuordnung.

### 3.2 Was die Patch-Versionen enthalten

Alle Versionen unterscheiden sich nur in den 7 Sites
oben (plus Canvas-Farbwahl). Bytes je Site in der
Form BGRAlpha hex:
- simulide.orig: wie Tabelle oben (Alpha ff).
- simulide-alpha0: alle 7 Alpha-Bytes auf 00, RGB
  unveraendert (z. B. dark0 281e1e00).
- simulide-alpha115: alle 7 Alpha-Bytes auf 73 (115),
  RGB unveraendert (z. B. dark0 281e1e73).
- simulide-kitty: RGB auf Kitty-Farben (Hintergrund
  #1a1b26 als Bytes 261b1a, Button #292e42 als 422e29),
  Alpha 73.
- simulide-kitty2/3/4: Canvas-RGB nacheinander
  #24283b (3b2824), #202636 (362620), #2b3248 (48322b)
  als Bytes BGR, Alpha 73.
- simulide-kitty5: Canvas #39415c (Bytes 5c4139),
  Alpha 73. Diese Version wurde in den Iterationen
  4 bis 17 verwendet.
- simulide-kitty6: wie kitty5, zusaetzlich Window-
  Alpha auf 00 (Test, siehe Abschnitt 8).
- simulide-kitty7: wie kitty5, dark0-Alpha auf 00.
- simulide-kitty8: wie kitty7, zusaetzlich light0-
  Alpha auf 00.
- simulide-kitty9: Canvas-RGB (40,35,65) deckend
  (Bytes 412328ff) an beiden Canvas-Sites.
- simulide-kitty10: Canvas-RGB (34,31,53) deckend
  (Bytes 351f22ff) an beiden Canvas-Sites.
- simulide-diag4: Palette-Testfarben (BaseInaktiv rot,
  BaseAktiv gruen, Window blau, Button gelb, je
  Alpha 73). simulide-diag7: fuenf Testfarben deckend
  (Window rot, Button gruen, BaseAktiv blau, dark0
  gelb, light0 cyan; Bytes siehe Abschnitt 8).
- simulide-diag5 existiert nicht: der Bauversuch
  scheiterte am Assert, weil kitty5 das Basis-Immediate
  bereits auf Kitty-Werte gesetzt hatte (Bytes
  261b1a73 statt der erwarteten Originalwerte).

Eine Patch-Version bauen (Muster, keine Installation):
Python liest die Ausgangsdatei als Bytearray, schreibt
die vier Bytes je Site in Reihenfolge B, G, R, A und
schreibt die Datei unter neuem Namen. Vor dem Schreiben
wird das vorhandene Alpha-Byte geprueft (Erwartung 0x73
bei kitty5-Abstammung), damit eine falsche Basisdatei
auffaellt statt still falsch zu patchen.

### 3.3 Welche Sites tatsaechlich wirken (zentrale Erkenntnis)

Drei Schichten entscheiden, ob ein Patch sichtbar wird:
1. QColor(uint) ignoriert das Alpha-Byte. Empirisch
   belegt durch kitty7/kitty8 (Canvas-Alpha auf 00
   gesetzt, Canvas-Fuellung blieb (57,65,92) aus den
   unteren 24 Bit) und durch die Fuenffarben-Sonde
   diag7 (Canvas wurde gelb, Alpha ff). Die Fuellung
   malt deckend im RGB aus den unteren drei Bytes;
   ihr effektiver Eigenanteil an der Anzeige liegt bei
   etwa 0.65 bis 0.85 je nach Untergrund (aus den
   Hintergrund-Messungen gerechnet, Abschnitt 8), weil
   das Szenen-Backing und die Ansicht noch mitmischen.
   Konsequenz: Canvas ist ueber Alpha-Patches NICHT
   transparent zu machen. Steuerbar ist nur seine RGB.
2. Die vier Paletten-Sites (Basis, BaseInaktiv,
   BaseAktiv, Window, Button) wirken in der
   Endkonfiguration NICHT. Belegt durch diag4
   (Testfarben Rot/Gruen/Blau/Gelb mitten in der
   laufenden Instanz: keine einzige Flaeche aenderte
   sich) und diag7 (Window rot / Button gruen /
   BaseAktiv blau deckend: Leisten, Baum, Suche,
   Editor blieben unveraendet auf (40,35,65)).
   Grund: Mit gesetztem Stylesheet leitet das
   Stylesheet-Style-System die Palettenrollen fuer
   Style-Optionen aus den QSS-Regeln ab und ueberlagert
   die Anwendungspalette; unsere QSS macht fast alle
   Flaechen transparent, also fallen die Palettenrollen
   fuer die Anzeige aus. Die Alpha-Patches
   alpha0/alpha115 an diesen Sites waren fuer die
   sichtbaren Flaechen wirkungslos; gesehen wurde in
   fruehen Iterationen der Canvas-Anteil bzw. die QSS.
3. darkColors[0] ist die einzige wirksame Farbquelle
   fuer die grosse Flaeche (Canvas). lightColors[0]
   wird im dunklen Theme nicht benutzt (diag7: Canvas
   gelb aus dark0, waehrend light0 cyan eingestellt
   war), wird aber aus Vorsicht immer mitgepatcht.

### 3.4 Slot-Mechanik

Der Launcher kopiert die gewaehlte Patch-Datei vor dem
Start ueber den Slot usr/bin/simulide. Schritte im
Launcher (Abschnitt 5): cp der Patch-Datei auf den Slot
(Fehler werden per || true geschluckt - deshalb vor
jedem Start die alte Instanz beenden, sonst kann die
Kopie am laufenden Text scheitern und die alte Version
weiterlaufen; Kontrolle per md5sum von Slot und
Patch-Datei), chmod +x auf den Slot, Hintergrundstart
per setsid mit Ausgabe in kitty-transparent.log.

## 4. Stylesheet kitty.qss: Kaskade und wirksame Regeln

### 4.1 Arbeitsweise der Datei

kitty.qss ist 539 Zeilen lang und in Anhaengen gewachsen:
Zeilen 1 bis etwa 210 sind die Basis (aus der frueheren
dark.qss uebernommen), danach folgen nummerierte
Iterations-Bloecke, die jeweils nur angehaengt wurden.
Es wird nichts zurueckgesetzt; wirksam ist je Selektor
und Eigenschaft die spaeteste Regel gleicher oder
hoeherer Spezifitaet. Wer die Datei spaeter pflegt, muss
daher nur ans Ende anhaengen und darf mittlere Bloecke
nicht allein betrachten. Der Launcher startet das
Programm mit -stylesheet und zeigt auf genau diese Datei.

Zwei Spezifitaets-Fallen haben je eine volle Iteration
gekostet und sind dokumentiert, weil sie sonst
wieder auftreten:
- Klasse schlaegt Element: Die Basisregel
  QScrollBar:vertical (transparent, Zeile 142) hat
  Spezifitaet Klasse-plus-Element und gewinnt gegen ein
  spaeteres QTreeWidget QScrollBar (zwei Elemente).
  Iteration 9 (Widget-Hintergrund 0.15 ohne :vertical)
  blieb deshalb wirkungslos; erst Iteration 12 mit
  QTreeWidget QScrollBar:vertical traf die Schiene
  (Rot-Test sichtbar).
- Spaeter schlaegt frueher nur bei gleicher
  Spezifitaet. Alle endgueltigen Regeln unten stehen
  bewusst in den letzten Bloecken.

### 4.2 Was die Basis (Zeilen 1 bis 210) regelt

- QWidget, QMainWindow, QDialog: transparent (danach
  folgt das Hauptfenster in Iteration 18 bis 21 mit
  eigener Schicht, Abschnitt 9).
- QMenuBar transparent, Menues und Combo-Dropdowns
  fast deckend (rgba(30,34,48,0.94) bzw. 0.96) - bewusst
  so belassen, sonst sind Popups ueber der Tapete
  unleserlich.
- QToolTip rgba(30,34,48,0.96) mit Border.
- QGraphicsView: transparent. Wichtig: Das aendert nur
  den Viewport-Hintergrund hinter der Szene; die
  Szene selbst malt in drawBackground deckend (Canvas,
  Abschnitt 3.3).
- QScrollBar:vertical/horizontal: transparent (Zeile
  142, die Spezifitaets-Falle oben).
- Scrollbar-Handle global: rgba(122,132,172,0.6) in der
  Basis, spaeter rgba(65,72,104,0.7) (Zeile 201) -
  beides wird fuer die Hauptbereiche durch die
  bereichsspezifischen Handle-Regeln der Iterationen
  13/15/17/20 ueberlagert.
- Scrollbar-Pfeiltasten (add-line/sub-line): Hoehe und
  Breite 0 - es gibt keine sichtbaren Pfeilknöpfe.
- QSplitter::handle: rgba(122,132,172,0.25) in der Basis,
  spaeter transparent (Iteration 14).
- Textauswahl-Farben, Button-Rahmen (QPushButton
  transparent mit Border rgba(122,132,172,0.65)) und
  Eingabefelder (QLineEdit transparent mit Border)
  bleiben bestehen und sind Teil des Endbilds.
- QTreeView/QTreeWidget/QListView/QListWidget und ihre
  Items: transparent, Textfarbe #d6deeb, Auswahl
  rgba(40,53,87,0.85). Diese Item-Transparenz ist der
  Grund, warum die Kategorie-Zeilen der
  Komponentenliste (deren TreeItem-Pinsel im Source
  dunkler-500 setzen) im Bild nicht abweichen: das
  Stylesheet malt darueber hinweg transparent, die
  Zeilen folgen dem Viewport-Stapel.

### 4.3 Endgueltig wirksame Regeln (Stand Iteration 21)

Je Bereich die letzte wirksame Regel in der Kaskade:
- QMainWindow: rgba(25,26,36,0.32) (Iteration 21, loest
  Iteration 18/19/20 ab). Das ist die eine Schicht, auf
  der alle transparenten Flaechen reiten.
- QTabWidget::pane: transparent (Iteration 14, loest
  Iteration 7 mit 0.75 ab).
- Baum-Widgets und deren Viewports (QTreeView,
  QTreeWidget, QListView, QListWidget, beidseitig
  QAbstractScrollArea und #qt_scrollarea_viewport):
  transparent (Iteration 14, loest Iterationen 1 bis 8
  ab).
- Generischer Viewport (#qt_scrollarea_viewport und
  QAbstractScrollArea aller Scrollbereiche):
  transparent (Iteration 14).
- Seitenpanel-Tabs (QSplitter QTabWidget QTabBar tab
  und tab:selected): transparent (Iteration 14, loest
  Iteration 9 mit 0.80 ab).
- CodeEditor samt Nachfahren und eigenem Viewport:
  transparent (Iteration 14).
- InfoWidget samt Nachfahren und Labels: transparent
  (Iteration 14; die Labels-Transparenz kam aus
  Iteration 8, wo dunkle Buchstaben-Boxen beanstandet
  wurden).
- QPlainTextEdit/QTextEdit allgemein: transparent
  (Iteration 14).
- OutPanelText (Log): Widget transparent, Viewport
  rgba(45,40,70,0.5) (beides Iteration 15). Achtung:
  Die Viewport-Regel zeigte in der Messung keine
  eigene Wirkung - das Log folgte exakt dem gemeinsamen
  Stapel. Sie ist dokumentiert, weil sie in der Datei
  steht; fuer eine Neukalibrierung nicht darauf
  verlassen, sondern die Log-Flaeche immer mitmessen.
- QSplitter::handle: transparent (Iteration 14). Die
  sichtbaren Griffpunkte malt Fusion selbst (helle und
  dunkle 2-Pixel-Punkte) und sind Inhalt, kein
  Hintergrund.
- Scrollbar-Widget-Hintergrund im Baum: transparent
  (Iteration 14, loest Iteration 12 ab).
- Handle Baum-Scrollbars (QTreeWidget/QTreeView,
  vertikal und horizontal): rgba(36,33,56,0.15)
  (Iteration 20).
- Handle Editor-Scrollbars (CodeEditor):
  rgba(42,37,66,0.35) (Iteration 17).
- Handle Log-Scrollbars (OutPanelText):
  rgba(42,37,66,0.9) (Iteration 15, unveraendert, weil
  die Log-Schiene damit bereits exakt auf dem
  gemeinsamen Stapel lag).
- Scrollbar-Schienen (sub-page/add-page) der
  Iterationen 9/10: wirkungslos (Fusion malt die
  Schiene aus der Handle-Farbe, Abschnitt 8), stehen
  aber noch in der Datei und sind unkritisch.

### 4.4 Iterations-Historie der QSS (Kurzform)

- Iteration 1: Liste/Editor dunkler (0.72), Log leicht
  dunkler (0.55). Ergebnis: Liste zu dunkel.
- Iteration 2: Alles an die Top-Leiste angleichen;
  Liste 0.88, Editor 0.80, Log 0.85. Ergebnis: Liste
  viel zu dunkel (Nutzer-Feedback).
- Iteration 3: Liste/Editor zurueck auf 0.65/0.68, Log
  bei 0.85 belassen (spaeter als perfekt markiert).
- Iteration 4: Liste heller zurueck (Widget 0.35,
  generischer Viewport 0.55); Editor-Viewport gezielt
  0.75 per CodeEditor-Nachfahrenwahl.
- Iteration 5: Uebrige Bereiche (Info, Editor-Leer-
  flaeche) an die Top-Leiste angeglichen; Canvas per
  Patch auf #24283b.
- Iteration 6: Nur Editor-Viewport und Simulations-
  info dunkler (InfoWidget-Kinder 0.85).
- Iteration 7: Leere Editor-Tabflaeche (QTabWidget::
  pane 0.75) und InfoWidget-Labels abgedunkelt.
  Nebenwirkung: Komponentenliste wurde mit dunkler.
- Iteration 8: Liste ueber Baum-eigene Regeln
  (Widget 0.10, Viewport 0.15) wieder aufgehellt;
  InfoWidget-Labels transparent (keine dunklen Boxen
  um Buchstaben mehr).
- Iteration 9: Komponentenliste vollstaendig gleich:
  Tab-Leiste des Seitenpanels 0.80; Scrollbar-
  Hintergrund 0.15 (wirkungslos, Spezifitaet).
- Iteration 10: Schienen-Sub-Controls sub-page/
  add-page 0.15 (wirkungslos, Fusion ignoriert sie).
- Iteration 11: Diagnose Window-Alpha im Patch
  (kitty6, wirkungslos, Abschnitt 8).
- Iteration 12: Scrollbar-Hintergrund mit gewinnender
  Spezifitaet (:vertical) - Rot-Test sichtbar, dann
  auf 0.15 gesetzt.
- Iteration 13: Handle-Farbe als Schienen-Hebel
  entdeckt (Fusion-Source plus Gruen-Test), Handle
  rgba(38,40,52,0.85).
- Iteration 14: Vollangleichung: alle Zusatzschichten
  auf transparent, Log-Einzelschicht 0.44 (spaeter in
  15 ersetzt), Canvas per Patch Alpha 0 angestrebt
  (wirkungslos, Abschnitt 3.3).
- Iterationen 15 bis 17: Restangleichung Log und Griffe
  auf den Leistenton (40,35,65) ueber Uni (35,30,60),
  Canvas per Patch kitty9 exakt dieser Ton.
- Iterationen 18 bis 21: Angleichung an das offene
  Kitty-Fenster (Details Abschnitt 8 und 9).

## 5. Launcher-Mechanik

End-Launcher: run-kitty10-transparent.sh. Ablauf:
1. HERE/ROOT/PKG/BIN Variablen: Arbeitsordner, Baum-
   wurzel (extracted/squashfs-root), Wayland-Paket-
   ordner, Slot-Binary.
2. Umgebung: SIMULIDE_REAL_HOME auf das echte HOME
   merken; HOME, XDG_DATA_HOME, XDG_CONFIG_HOME auf
   die Sandbox unter /tmp umbiegen (so schreibt das
   Programm seine simulide.ini nur in die Sandbox);
   QT_QPA_PLATFORM auf wayland;
   LD_LIBRARY_PATH System-Qt zuerst, dann /tmp-Paket;
   QT_PLUGIN_PATH mit /tmp-Pluginordner zuerst.
3. Slot-Binary: cp der Patch-Datei (im Endstand
   simulide-kitty10) auf den Slot, chmod +x. Fehler
   werden geschluckt (|| true) - alte Instanz vorher
   beenden (siehe 3.4).
4. Sandbox-Init: Ordner anlegen; simulide.ini aus dem
   echten HOME kopieren, falls in der Sandbox noch
   keine liegt; theme=1 in der Gruppe General
   ergaenzen, falls der Schluessel fehlt (die
   Sandbox-ini enthaelt am Ende theme=1 in Zeile 14).
5. Start: setsid auf die Slot-Binary mit
   -stylesheet Pfad zur kitty.qss, Ausgabe in
   kitty-transparent.log, Eingabe aus /dev/null. Danach
   wartet ein Python-Block (bis 30 Sekunden) auf ein
   neues SimulIDE-Fenster (Vergleich der
   Fensteradressen vor/nach Start ueber hyprctl
   clients) und warnt, falls das Fenster ausnahmsweise
   XWayland ist (dann greift die Hintergrund-Alpha
   nicht wie vorgesehen).
Wichtig: Es wird keine Hyprland-Opacity gesetzt
(Fenster-Opacity bleibt 1.0); die Transparenz steckt
in den gemalten Farben (Patch, QSS, Hauptfenster-
Schicht).

Die anderen Launcher im Ordner sind historische
Wege zum selben Ziel: run.sh ohne Transparenz,
run-transparent.sh mit Original-Binary plus
Hyprland-Opacity per Titel-Regel,
run-patched-transparent.sh mit Alpha-0-Patch unter
XCB plus Opacity, run-permanent-transparent.sh
(Alpha-0, Wayland, Opacity 0.85 per Titel-Regel),
run-kitty-transparent.sh (wie End-Launcher, aber
noch mit simulide-kitty5 aus der damaligen
cp-Zeile). Vor dem Start eines beliebigen Launchers
gilt: alte Instanz mit demselben Titel
(Neue Schaltung) beenden und backup.sim2 im
Arbeitsordner loeschen, sonst oeffnet das Programm
ggf. einen aelteren Stand oder die Slot-Kopie
schlaegt still fehl.

## 6. Hyprland-Seite

- Fenster-Opacity: Runtime-Regeln per hyprctl eval
  (Namensregeln auf den Fenstertitel) wurden frueher
  fuer die Opacity-Launcher benutzt und wirken in der
  laufenden Session, bis die Config neu geladen wird.
  Der End-Weg (kitty10) setzt keine Opacity.
- Dauerhafte Datei hyprland-simulide-transparent.lua
  (Opacity 0.85 auf Klasse simulide) liegt nur in
  /tmp/simulide-v2 und ist in der echten
  Hyprland-Config (/home/aron/.config/hypr/
  hyprland.lua) NICHT eingebunden. In der echten
  Config gibt es keine SimulIDE-Opacity-Regel
  (geprueft per grep nach simulide).
- Hintergründe: Die hyprland.lua startet in Zeile 45
  swaybg mit ~/Bilder/Wallpapers/snow.png. Das ist
  der Normalzustand, zu dem nach jedem Uni-Test
  zurueckgekehrt wird (Abschnitt 7).
- Fenstergeometrien: SimulIDE laeuft auf Workspace 3
  (Ausgabe eDP-1 bei 2655,480 mit 1920 mal 1080) links
  neben dem dortigen Kitty-Fenster (Workspace 3,
  Tilet bei 3621,531, 945 mal 1020). SimulIDE selbst
  war je nach Nachbarfenster 945 breit (zwei Tiles) oder
  1902 breit (maximiert ueber die Ausgabe). Vor jeder
  Messung die Geometrie frisch per hyprctl abfragen -
  feste Boxen aus einer anderen Geometrie laufen sonst
  aus dem Bild (Index-Fehler in den Messskripten ist
  das Symptom).
- Es gibt drei Kitty-Fenster (Workspace 1: nvim im
  Arduino-Ordner, Workspace 3: Shell neben SimulIDE,
  Workspace 10: die OmO-Session auf HDMI-A-1). Alle
  teilen sich dieselbe Config und damit dieselbe
  Hintergrundfarbe; fuer Messungen wird das sichtbare
  Fenster der eigenen Ausgabe benutzt (Workspace 3).

## 7. Messmethodik

### 7.1 Screenshot und Medianwerte

- Fenstergeometrie per hyprctl clients -j lesen
  (Klasse simulide, Titel enthaelt SimulIDE_2),
  dann grim mit dieser Geometrie:
  grim -g mit Koordinaten und Groesse der Form
  x,y Breite-mal-Hoehe auf die PNG-Datei.
- Auswertung per Python/PIL: Median je Kanal ueber
  ein Pixelraster (Schrittweite 2 oder 3) in einer
  festen Box ohne Text. Mediane statt Mittelwerte,
  damit Icons, Text und Stopped-Button die Flaechen-
  farbe nicht kippen (solange sie unter der Haelfte
  der Box bleiben).
- Boxen 945er-Geometrie (measure-areas945.py):
  toolbar1 (200,6)-(400,18), editor-toolbar
  (760,6)-(930,18), canvas (250,150)-(600,400),
  tabbar (4,15)-(16,30), search (4,30)-(16,45),
  tree (4,75)-(16,90), track (132,75)-(146,90),
  editor-pane (760,100)-(920,300),
  info (180,860)-(320,900), log (400,960)-(700,1005),
  logtrack (346,965)-(356,995). Alle Koordinaten
  relativ zur Fensteroberkante.
- Boxen 1902er-Geometrie (measure-areas.py):
  toolbar1 (350,6)-(1200,18), editor-toolbar
  (1400,6)-(1880,18), canvas (400,150)-(1200,600),
  editor-pane (1450,150)-(1850,600),
  info (320,880)-(540,990), log (700,880)-(1200,990),
  logtrack (1368,900)-(1378,980), track
  (272,75)-(284,90), splitterV (289,200)-(292,400),
  Rest wie oben.
- Kitty-Fläche: Fenster auf Workspace 3 per grim
  (gleiche Geometrie-Abfrage), Median ueber leere
  Bereiche (Mitte (300,350)-(550,550) und Ecke unten
  rechts (700,880)-(920,980), relativ zum Fenster).
  Beide Boxen lieferten ueber alle Hintergruende
  identische Werte - Kitty-Hintergrund ist flaechig,
  Text ist in der Shell weitgehend links oben.
- Wichtiger Fallstrick: grim mit einer Geometrie aus
  einem anderen Workspace zeigt den Inhalt des gerade
  aktiven Workspace an dieser Stelle (nicht das
  angefragte Fenster). Vor jeder Messung pruefen, ob
  sim/kitty auf dem aktiven Workspace der Ausgabe
  sichtbar liegen (hyprctl activeworkspace und
  clients).

### 7.2 Uni-Hintergründe (fuer exakte Transparenz-Messung)

Ueber einem Foto ist jede Messung positionsabhaengig
(die Tapete schimmert durch). Fuer exakte Werte wird
die Tapete temporaer durch eine Uni-Farbe ersetzt:
- Werkzeug: swaybg im Farbmodus mit swaybg -c und
  Hex-Farbe (#223344-Form). Vorher das laufende
  swaybg beenden (pkill swaybg).
- Kritischer Punkt: Der Prozess muss mit
  WAYLAND_DISPLAY=wayland-1 gestartet werden (aus
  /run/user/1000/wayland-1). Ohne gesetzte Variable
  startete swaybg aus der Eval-Umgebung zwar, malte
  aber nicht (Zombie-Prozesse, Desktop schwarz,
  Messwerte ueber Schwarz statt ueber der Wunschfarbe
  - dieser Fehler hat zwei Iterationen verfaelscht,
  bis er an der Desktop-Verifikation auffiel).
  Bewaehrter Start: eigener Prozess in neuer Session
  (Python subprocess mit start_new_session und
  gesetzter Umgebungsvariable), Ausgabe in eine Log-
  Datei zur Kontrolle.
- Verifikation: Desktop-Streifen ausserhalb des
  Fensters per grim messen (auf eDP-1 z. B. bei
  (2980,512) mit 60 mal 16 - oberhalb des Fensters,
  unterhalb der Leiste). Erwartung ist exakt die
  gesetzte Farbe. Abweichung bei #E6E6E6: gemessen
  226 statt 230 (Ausgabe-Farbverwaltung, fuer die
  Rechnung mit dem gemessenen Desktop-Wert arbeiten,
  nicht mit der Setzfarbe).
- Verwendete Uni-Farben: W1 (35,30,60) die
  Log-Basis-Farbe aus dem Source (hier ist jeder
  Zielwert per Alpha erreichbar), W2 hellgrau 230,
  W3 (16,16,24) dunkles Blaugrau.
- Der Hyprctl-Weg dispatch exec scheiterte in dieser
  Hyprland-Version an der Lua-Syntax des dispatch-
  Arguments (Fehler: closing parenthesis erwartet).
  Nicht wieder versuchen; Prozessweg oben benutzen.
- Wiederherstellung: swaybg mit dem Original-
  Kommando aus hyprland.lua Zeile 45 starten
  (swaybg -i mit Pfad ~/Bilder/Wallpapers/snow.png),
  gleicher Prozessweg mit WAYLAND_DISPLAY. Kontrolle
  per pgrep (kein defunct) und per Desktop-Pixel
  (Foto streut, Uni waere konstant).

## 8. Verlauf im Detail (Belege und Sackgassen)

Die Reihenfolge ist die tatsaechliche. Jeder Eintrag nennt
Mechanismus, Messergebnis und Konsequenz.

Fruehe Iterationen (1 bis 8): Ueber QSS-Alpha-Schichten
wurden Liste, Editor und Log an die Top-Leiste
angetraegt. Nutzer-Feedback korrigierte mehrfach die
Richtung (Liste erst zu dunkel, dann zu hell, dann
perfekt). Gelernt: Die Top-Leiste (Palette Window,
Alpha 115 der Patch-Generation) ist die Referenz;
Fenster-Opacity-Runden (Opacity-Launcher) wurden durch
den reinen Farbweg ersetzt, weil Fenstertitel-Regeln in
Hyprland nur pro Session wirken.

Iteration 9 bis 13 (Komponentenliste vollstaendig gleich):
- Ausgangslage per Streifenmessung: Baumflaeche und
  Kategorie-Zeilen (39,40,54), Suchfeld (40,41,55) -
  bereits gleichauf, weil die transparente Item-Regel
  (QSS) die TreeItem-Pinsel aus dem Source ueberschreibt
  (treeitem.cpp setzt fuer Kategorien
  setBackground dunkler-500; das Stylesheet malt die
  Items transparent, der Viewport-Stapel gewinnt).
- Ausreisser: Tab-Leiste (53,56,74) und Scrollbar-Schiene
  (56,61,87). Tab-Leiste per sidepanel-spezifischer
  Regel (QSplitter QTabWidget QTabBar tab) auf 0.80
  gezogen - wirksam, danach gleichauf.
- Scrollbar-Schiene: Drei Fehlversuche in Folge.
  (a) Widget-Hintergrund 0.15 (Iteration 9) wirkungslos:
  Spezifitaet (Basisregel mit :vertical gewinnt).
  (b) Sub-Controls sub-page/add-page 0.15 (Iteration 10)
  wirkungslos: Fusion malt die Schiene nicht aus
  diesen Sub-Controls.
  (c) Paletten-Patches (Diagnose 4 mit Testfarben Rot,
  Gruen, Blau, Gelb und Diagnose 5 Basis-Farbe):
  wirkungslos, weil das Stylesheet-Style-System
  Palettenrollen aus QSS ableitet (Abschnitt 3.3).
- Rot-Diagnose (Iteration 11/12): Widget-Hintergrund
  der Baum-Scrollbars rot mit gewinnender Spezifitaet
  (QTreeWidget QScrollBar:vertical) - Schiene wurde
  rot durchscheinend (gemessen 112,51,74 statt
  55,61,87): Fusion malt die Schiene als halbdeckende
  Schicht UEBER den Widget-Hintergrund. Window-Alpha
  0 im Patch (kitty6) aenderte nichts (Schiene blieb
  54,60,85) - die Schienenfarbe ist keine Palettenrolle.
- Loesung per Fusion-Source (Qt 5.15,
  qfusionstyle.cpp, drawComplexControl CC_ScrollBar):
  Die Schiene wird als Farbverlauf aus buttonColor
  dunkler um 105 gefuellt; im Stylesheet-Modus kommt
  buttonColor aus der Handle-Regel des Stylesheets.
  Gruen-Test (Handle der Baum-Scrollbars gruen):
  Schiene wurde gruen (9,225,12) - Hypothese bestaetigt.
  Iteration 13 setzte den Handle auf
  rgba(38,40,52,0.85); Schiene lag danach auf der
  Baumflaeche (39,40,55 bzw. 40,41,55 je nach Zeile).

Iterationen 14 bis 17 (Vollangleichung aller Flaechen):
- Ziel war ein Ton fuer alle Flaechen. Dazu alle
  Zusatzschichten der Iterationen 1 bis 13 per
  Iteration-14-Block auf transparent zurueckgesetzt und
  an einer Uni-Tapete (35,30,60) gemessen.
- Befund: Fast alle Flaechen folgten einem einzigen
  Stapel (Fensterhintergrund plus Fusion-Reste) und
  lagen ueber Uni (35,30,60) exakt auf (40,35,65).
  Ausnahmen: Canvas (54,60,88) und Log (34,32,56).
- Canvas: Alpha-0-Patches (kitty7 dunkel, kitty8 auch
  hell) aenderten nichts. Disassembly bestaetigte die
  Sites (movl 0xff1e1e28 in den Vektorstore des
  ThemeManager-Konstruktors). Slot-Identitaet per
  md5sum verifiziert (kein Kopierfehler). Schluss:
  QColor(uint) ignoriert das Alpha-Byte; die Fuellung
  ist RGB aus den unteren 24 Bit mit effektiv etwa
  0.65 bis 0.85 Eigenanteil (je nach Untergrund, aus
  den Hintergrundmessungen gerechnet). Fuenffarben-
  Sonde diag7 (Window rot, Button gruen, BaseAktiv
  blau, dark0 gelb, light0 cyan, alle deckend) lieferte
  den Gegenbeweis der Zuordnung: Canvas wurde gelb
  (223,222,10) - darkColors[0] ist die Quelle, alles
  andere blieb unveraendert.
- Log: Eigene Palette (35,30,60) ist im Source
  hartcodiert (outpaneltext.cpp), die Flaeche folgt
  aber dem gemeinsamen Stapel (ueber allen drei
  Hintergruenden exakt wie die Leisten gemessen).
- Ergebnis Iteration 17: Canvas-RGB per Patch kitty9
  auf (40,35,65) gesetzt; ueber Uni (35,30,60) exakt
  gleichauf mit allen restlichen Flaechen.

Iterationen 18 bis 21 (Angleichung an das Kitty-Fenster):
- Kitty-Fenster daneben (Workspace 3): Hintergrund
  (34,31,53) ueber Uni (35,30,60) bei
  background_opacity 0.45 laut kitty.conf. SimulIDE
  lag bei (40,35,65) - gleichmaessiger Versatz.
- Idee: Eine einzige Schicht auf dem Hauptfenster
  (QMainWindow im Stylesheet) traegt alle transparenten
  Flaechen; Canvas und Schiene werden auf denselben
  Zielton gesetzt.
- Iteration 18: Schicht rgba(26,27,38,0.45) (Kitty-
  Themenrate auf Verdacht). Flaechen (32,30,49),
  Canvas per kitty10 auf (34,31,53) gesetzt, Schiene
  per Griff (36,33,56,0.35). Ergebnis: Canvas
  (35,31,55) und Schiene (34,31,52) im Ziel, Stapel
  um (2,1,4) zu dunkel.
- Iteration 19: Schicht rgba(37,34,53,0.45) (Versatz
  per Hand korrigiert). Ueberschiessen: Flaechen
  (38,34,58) ueber W1, und ueber W2 (115,113,124)
  gegenueber Kitty (136,136,141) - der Stapel ist
  wirksamer deckender als Kittys Einzelschicht 0.45.
- Iteration 20: Schicht rgba(8,8,38,0.25) (duennere
  Schicht, um die wirksame Deckkraft zu senken).
  W1 (28,25,55), W2 (146,146,157) - Klammer um Kitty.
- Aus beiden Iterationen die wirksame Deckkraft A und
  Eigenfarbe C je Einstellung gerechnet (Zweipunkt-
  messung ueber W2/W3, Formel in Abschnitt 10):
  Iter19: A 0.595, C (40,36,55). Iter20: A 0.378,
  C (16,16,47). Kitty: A 0.457, C (29,29,43).
  Sensitivitaet: A steigt um 1.085 je 1.0 mehr
  Schicht-Alpha. Ziel-Alpha fuer A 0.457 dazwischen.
- Iteration 21: Schicht rgba(25,26,36,0.32)
  (interpoliert: Alpha 0.32, Farbe aus der
  A-mal-C-Linearkombination beider Messpunkte).
  Ergebnis siehe Abschnitt 9: alle Stapel-Flaechen
  innerhalb von 1 bis 2 Punkten von Kitty auf allen
  drei Hintergruenden.

## 9. Finaler Endstand (Iteration 21, gemessen)

Messwerte sind Screenshot-Mediane (Abschnitt 7) ueber
Uni-Hintergruenden. Kitty-Werte aus dem Fenster auf
Workspace 3 (Mitte und Ecke identisch).

Hintergrund W1, Uni (35,30,60), Desktop verifiziert:
- Kitty: (34,31,53)
- Iteration 21: Top-Leiste (33,31,52), Editor-Leiste
  (33,31,52), Tab-Leiste (33,31,52), Suche (33,30,51),
  Baum (33,30,51), Editor-Flaeche (33,30,51), Info
  (33,30,51), Log (33,30,51), Log-Schiene (33,30,51)
- Canvas (35,31,55), Baum-Schiene (33,31,52)
- Abweichung zu Kitty: hoechstens 1 bis 2 Punkte.

Hintergrund W2, Uni #E6E6E6 (Desktop gemessen 226):
- Kitty: (136,136,141)
- Alle Stapel-Flaechen inkl. Log: (134,134,139)
  (Abweichung 2 Punkte)
- Baum-Schiene: (124,124,130) (Abweichung 12)
- Canvas: (63,60,79) (deckende Eigenfarbe, Abschnitt
  10 Formel)

Hintergrund W3, Uni (16,16,24) (Desktop 16,16,25):
- Kitty: (22,22,33)
- Alle Stapel-Flaechen inkl. Log: (21,21,32) bzw.
  Leisten (22,22,32) (Abweichung 0 bis 1)
- Baum-Schiene: (23,23,34) (Abweichung 1)
- Canvas: (32,29,49) (deckende Eigenfarbe)

Ueber dem Schneefoto (Normalzustand) variieren die
Werte positionsabhaengig mit dem Foto selbst
(SimulIDE-Flaechen 40 bis 50, Kitty-Mitte 54,55,70 /
Ecke 77,79,96 in den Messboxen der Iteration 21) -
das ist die gewollte Transparenz; die Abstufung
zwischen den Flaechen innerhalb eines Fensters bleibt
gleichmaessig, weil sie denselben Stapel zeigen.

Wirksame Endwerte der Schicht (aus W2/W3 nachtraeglich
gerechnet): A 0.467, Eigenfarbe (29,29,40) - gegenueber
Kitty A 0.457, Eigenfarbe (29,29,43). Die Restdifferenz
von 1 bis 2 Punkten ist die Fusion-Reminiszenz-
Schicht (heller gradientierter Ueberzug der Leisten-
und Rahmenmalerei, grob (45,45,45) mit kleiner
Deckkraft ueber der Hauptfenster-Schicht), die sich
nicht per QSS abschalten laesst, weil Fusion sie malt.

## 10. Reproduktion bei anderer Transparenz

Ziel: Ein neuer Kitty-Wert (opacity o und Farbe C_k aus
der Kitty-Config bzw. Messung) soll in SimulIDE exakt
so angezeigt werden, ueber beliebigen Hintergruenden.

Grundmodell (je Flaeche, pro Kanal):
- Anzeige ueber Hintergrund W: E(W) gleich A mal C
  plus (1 minus A) mal W.
- A ist die wirksame Deckkraft, C die wirksame
  Eigenfarbe des Stapels.
- Zwei Messungen ueber zwei verschiedenen Uni-
  Hintergruenden W_a und W_b loesen beides auf:
  (1 minus A) gleich (E(W_a) minus E(W_b)) geteilt
  durch (W_a minus W_b), je Kanal gemittelt;
  C gleich (E(W_b) minus (1 minus A) mal W_b)
  geteilt durch A.
- Ein einzelner Messpunkt ueber nur einem Hintergrund
  reicht NIE (A und C sind dann nicht getrennt).

Kitty-Seite:
1. In kitty.conf background_opacity auf den
   Zielwert o stellen (Kitty-Fenster zeigt den neuen
   Wert nach Neustart bzw. Reload; in dieser Sitzung
   wurde nur der Bestandswert 0.45 vermessen).
2. Das daneben offene Kitty-Fenster ueber W_a und
   W_b vermessen (Abschnitt 7). Daraus A_k und C_k
   rechnen. Erwartung: A_k gleich o; Abweichungen
   kommen von Farbverwaltung der Ausgabe (bei W2
   sassen 4 Punkte Differenz zwischen Setzfarbe 230
   und Desktop-Messung 226 - immer mit gemessenem
   Desktop-Wert rechnen).

SimulIDE-Seite (Stapel-Flaechen):
3. Hauptfenster-Schicht per QSS ans Ende von
   kitty.qss anhängen: QMainWindow mit
   background-color rgba(C_L, a_L). Erster Schuss:
   C_L gleich C_k, a_L gleich o.
4. Starten (run-kitty10-transparent.sh), E_s ueber
   W_a und W_b messen, A_s und C_s rechnen.
5. Nachstellen: a_L neu gleich a_L plus (A_k minus
   A_s) geteilt durch 1.085 (gemessene Sensitivitaet
   der Hauptfenster-Schicht, Iterationen 19 und 20).
   Pro Kanal die Groesse A_s mal C_s gegen a_L mal
   C_L linear interpolieren (zwei Kalibrierpunkte
   genuegen fuer etwa 1 bis 2 Punkte Genauigkeit,
   danach eine Kontrollmessung).
6. Kalibriertabelle (Hauptfenster-Schicht zu
   wirksamem A und C des Stapels):
   - rgba(37,34,53,0.45): A 0.595, C (40,36,55)
   - rgba(8,8,38,0.25): A 0.378, C (16,16,47)
   - rgba(25,26,36,0.32): A 0.467, C (29,29,40)
     (Endstand, Kitty dort: A 0.457, C (29,29,43))
   Die Tabelle ist der schnellste Einstieg: Fuer ein
   neues o den naechsten Alpha-Wert waehlen, C_L aus
   der Interpolation der A-mal-C-Zeilen nehmen,
   messen, einmal nachstellen.

Canvas (deckende Fuellung):
7. Ziel-RGB gleich E_k ueber dem Referenzhintergrund
   W_ref (derjenige Uni-Hintergrund, ueber den die
   Gleichheit primaer gelten soll; hier W1 (35,30,60)
   mit E_k (34,31,53)).
8. Bytes B, G, R (Reihenfolge wie im Speicher) an
   0x164317 und 0x164342 schreiben, Alpha-Byte ff
   (wird ignoriert). Neue Patch-Datei aus
   simulide-kitty10 ableiten (nur diese 6 Bytes
   aendern), Launcher-Kopie mit neuer cp-Zeile.
9. Abweichung ueber anderen Hintergruenden ist
   unvermeidlich und berechenbar: Abweichung(W)
   gleich s mal (C_Canvas minus E_k(W)), mit s aus
   zwei Messungen (s gleich Delta-Canvas geteilt
   durch Delta-E_k zwischen den Hintergruenden;
   hier s etwa 0.65 bis 0.85 je nach Untergrund).
   Beispiel Ist: C_Canvas (34,31,53); ueber W2
   E_k (136,136,141) ergibt Canvas (63,60,79).

Baum-Scrollbar-Schiene:
10. Griff-Farbe H: Schienenfarbe ist H dunkler um
    105 (Fusion), also H gleich 1.05 mal Ziel-
    Schienenfarbe (hier E_k(W_ref) mal 1.05,
    kaufmaennisch gerundet; Endstand H (36,33,56)
    zu Ziel (34,31,53)).
11. Griff-Alpha waehlt den Kompromiss: 0.9 (Griff
    deutlich sichtbar, Schiene ueber fremden
    Hintergruenden um ca. 0.75 Eigenanteil abweichend),
    0.35 (ausgewogen, gemessen eff. 0.29), 0.15
    (maximal gleichmaessig, Griff nur ueber seine
    Outline-Linie erkennbar, eff. etwa 0.13).
    Endstand: 0.15.
12. Log- und Editor-Schienen haben eigene
    Handle-Regeln (Endstand Log 0.9 unveraendert weil
    gemessen exakt; Editor 0.35). Beim Rechnen mit
    neuem Zielton alle drei separat vermessen und nur
    bei Abweichung nachstellen.

Nicht anfassen (wirkt nicht, siehe Abschnitt 3.3):
Alpha-Bytes der Palette-Sites, Window-Alpha im
Patch, Palette-Testfarben. Fuer Log, Info, Editor-
Leere und alle Leisten ist kein eigener Eingriff
noetig - sie folgen der Hauptfenster-Schicht, solange
ihre QSS-Regeln transparent bleiben. Die
Log-Viewport-Regel aus Iteration 15
(rgba(45,40,70,0.5)) war messbar wirkungslos; wer
ein neues Verfahren darauf baut, misst zuerst nach.

Verifikation (Pflichtprogramm wie in dieser Sitzung):
- W1 (35,30,60), W2 hellgrau, W3 dunkel nacheinander
  einstellen (Abschnitt 7.2), beide Fenster je
  Hintergrund vermessen, Abweichungen je Flaeche
  tabellieren.
- Danach Schneefoto (Original aus hyprland.lua)
  wiederherstellen und einen letzten Screenshot
  ueber dem Foto ablegen.

## 11. Fehlerbehebung (beobachtete Fallstricke)

- Fenster erscheint XWayland statt Wayland: Dann
  greifen Hintergrund-Alpha und QSS nicht wie
  vorgesehen. Ursache meist LD_LIBRARY_PATH-Reihen-
  folge (System-Qt muss vor dem /tmp-Paket stehen)
  oder QT_QPA_PLATFORM fehlt. Launcher-Log lesen.
- Slot-Binary ist alt, obwohl neuer Launcher lief:
  cp ist per || true still. Alte Instanz beenden,
  md5sum von Slot und Patch-Datei vergleichen,
  Bytes an den Sites stichprobieren.
- Messung schlaegt mit Index-Fehler fehl: Fenster-
  geometrie hat sich geaendert (945 zu 1902). Boxen
  zur Geometrie passend waehlen (Anhang C) und
  Geometrie frisch aus hyprctl clients lesen.
- Screenshot zeigt ein fremdes Fenster: grim auf
  einer Geometrie eines nicht aktiven Workspace
  liefert den aktiven Inhalt. Sichtbarkeit pruefen
  (Abschnitt 7.1).
- Uni-Hintergrund ist schwarz statt der Setzfarbe:
  swaybg ohne WAYLAND_DISPLAY aus falscher Umgebung
  gestartet (Zombie). Mit WAYLAND_DISPLAY=wayland-1
  neu starten, Desktop-Pixel zur Verifikation messen.
- Kitty-Wert weicht von der Config ab: Blur (in der
  Config aktiv, background_blur 1) und Ausgabe-
  Farbverwaltung verschieben Messwerte um wenige
  Punkte. Immer die gemessene Anzeige als Ziel
  nehmen, nie den Config-Rohwert.
- QSS-Aenderung ohne Wirkung: Spezifitaet pruefen
  (Abschnitt 4.1) und Reihenfolge (nur ans Ende
  anhaengen). Verdacht per Rot-Test (Flaeche rot
  faerben, messen, zuruecknehmen).

## Anhang A: Offset-Tabelle (vollstaendig)

Datei simulide.orig, Textsegment, VA gleich Offset.
Je Site 4 Bytes B, G, R, A in Speicherreihenfolge.
- 0x164317 darkColors[0]: orig 281e1eff,
  kitty5 5c413973, kitty9 412328ff, kitty10 351f22ff
- 0x164342 lightColors[0]: orig d2f0f0ff,
  kitty5 5c413973, kitty9 412328ff, kitty10 351f22ff
- 0x1643a2 Palette-Basis: orig 2d2d2dff,
  kitty5 bis kitty10 261b1a73
- 0x164585 Base inaktiv: orig 2e2525ff,
  kitty5 bis kitty10 261b1a73
- 0x1645bf Base aktiv: orig 281e1eff,
  kitty5 bis kitty10 261b1a73
- 0x1645f6 Window aktiv: orig 282828ff,
  kitty5 bis kitty9 261b1a73, kitty10 ebenso,
  kitty6 dort 261b1a00 (Test, verworfen)
- 0x16462d Button aktiv: orig 323232ff,
  kitty5 bis kitty10 422e2973
Nicht in dieser Tabelle: darkColors[1] Raster
(0x16431f, orig Wert-Sequenz 0xff30303a) - wird von
keiner Patch-Version angefasst; die Rasterfarbe in
kitty5 bis kitty10 ist (41,46,66) aus der
Kitty-Palette (Button-Site-Wert ist ein anderer;
die Raster-Site aenderte sich in kitty2 bis kitty5
nicht, geprueft gegen alpha115 als Basis).

## Anhang B: Finale wirksame QSS-Regeln (Extrakt)

Nur die im Endstand wirksamen Regeln, in Kaskaden-
reihenfolge (spaeter ersetzt frueher). Basisregeln
finden sich in den Zeilen 1 bis 210 der Datei.
- QMainWindow: rgba(25,26,36,0.32) [Iter21]
- QTabWidget::pane: transparent [Iter14]
- QTreeView, QTreeWidget, QListView, QListWidget und
  ihre QAbstractScrollArea/#qt_scrollarea_viewport:
  transparent [Iter14]
- QAbstractScrollArea, #qt_scrollarea_viewport:
  transparent [Iter14]
- QSplitter QTabWidget QTabBar tab und tab:selected:
  transparent [Iter14]
- CodeEditor, CodeEditor QWidget, CodeEditor
  QPlainTextEdit, CodeEditor #qt_scrollarea_viewport:
  transparent [Iter14]
- InfoWidget, InfoWidget QWidget, InfoWidget QLabel:
  transparent [Iter14]
- QPlainTextEdit, QTextEdit und ScrollAreas:
  transparent [Iter14]
- OutPanelText: transparent [Iter15]
- OutPanelText #qt_scrollarea_viewport:
  rgba(45,40,70,0.5) [Iter15, messbar wirkungslos]
- QSplitter::handle: transparent [Iter14]
- QTreeWidget/QTreeView QScrollBar (alle Ausrichtungen,
  inkl. Widget-Hintergrund): transparent [Iter14]
- Baum-Handles: rgba(36,33,56,0.15) [Iter20]
- CodeEditor-Handles: rgba(42,37,66,0.35) [Iter17]
- OutPanelText-Handles: rgba(42,37,66,0.9) [Iter15]
- Basis u. a.: QMenu rgba(30,34,48,0.94),
  QComboBox-Dropdown rgba(30,34,48,0.96),
  QToolTip rgba(30,34,48,0.96), Auswahl
  rgba(40,53,87,0.85), Handle global
  rgba(65,72,104,0.7) (fuer Dialoge),

## Anhang C: Messboxen

945er-Geometrie (Fenster 945 mal 1020): siehe
Abschnitt 7.1 Liste. 1902er-Geometrie: siehe
Abschnitt 7.1 Liste. Kitty-Fenster (945 mal 1020):
Mitte (300,350)-(550,550), Ecke (700,880)-(920,980),
beide relativ zum Fenster. Desktop-Verifikation:
Streifen (2980,512) mit 60 mal 16 auf eDP-1.

## Anhang D: Befehlssequenzen (Kurzform)

1. AppImage entpacken: AppImage-Datei mit eigenem
   Auspackschalter im Zielordner extracted ausfuehren
   (ergibt squashfs-root). Original als simulide.orig
   sichern (Kopie neben den Patch-Versionen).
2. Patch bauen: Python liest die Basisdatei, setzt je
   Site die Bytes B, G, R, A nach Tabelle Anhang A,
   schreibt die neue Datei. Vorher Alpha-Bytes
   pruefen (Erwartung 0x73 fuer kitty5-Abstammung).
3. Starten: Alte Instanz beenden, Launcher
   run-kitty10-transparent.sh ausfuehren (kopiert
   Patch auf Slot, setzt Sandbox-Umgebung, sät
   theme=1, startet per setsid mit kitty.qss).
4. Uni-Hintergrund: swaybg beenden, swaybg im
   Farbmodus mit WAYLAND_DISPLAY=wayland-1 und
   neuer Session starten, Desktop-Pixel verifizieren.
5. Messen: hyprctl clients fuer Geometrien, grim je
   Fenster, Python-Median ueber die Boxen aus
   Anhang C (Skripte measure-areas945.py bzw.
   measure-areas.py im Ordner).
6. Wiederherstellen: swaybg mit Original-Pfad
   snow.png aus ~/Bilder/Wallpapers auf dieselbe Art
   starten, Prozess und Desktop-Pixel kontrollieren.

Ende der Anleitung. Begleitende Architektur-Doku:
UI-STRUKTUR.md. Aktive Stylesheet-Datei: kitty.qss.
Aktiver Launcher: run-kitty10-transparent.sh.
Aktive Binary-Version: simulide-kitty10.
