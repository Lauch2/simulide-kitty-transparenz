# SimulIDE V2 Kitty-Transparenz

Reproduzierbare Einrichtung: SimulIDE 2 (AppImage) mit
halbtransparentem Hintergrund im Kitty-Stil, abschliessend
an die Anzeige des daneben offenen Kitty-Fensters
angeglichen (gleiche Flaechenfarbe ueber jedem
Hintergrund). Alle Schritte wurden an einer laufenden
Installation durchgemessen; die vollstaendige Begruendung
jedes Schritts, alle Sackgassen und die Verallgemeinerung
auf andere Transparenzwerte stehen in
docs/TRANSPARENZ-ANLEITUNG.md. Die Architektur der
Programmoberflaeche selbst beschreibt docs/UI-STRUKTUR.md.

Ergebnis vorab (gemessen, Iteration 21):
- Ueber Uni-Hintergrund (35,30,60) lesen alle Flaechen
  (Leisten, Tab-Leiste, Suche, Baum, Editor, Info, Log)
  (33,30,51) bis Canvas (35,31,55) gegenueber Kitty
  (34,31,53) - Abweichung ein bis zwei Punkte.
- Ueber hellem und dunklem Uni-Hintergrund bleiben die
  durchscheinenden Flaechen exakt gleichauf mit Kitty;
  nur Canvas-Fuellung und Baum-Schiene weichen als
  deckende Malwege ab (in der Doku quantifiziert).

## Voraussetzungen

- Linux mit Hyprland und Kitty (die Anleitung ist fuer
  diese Kombination geschrieben; die Patch- und
  Stylesheet-Mechanik ist desktopunabhaengig).
- System-Qt 5.15.19 (Arch: Paket qt5-base), Python 3
  mit PIL nur fuer die optionalen Messtests.
- SimulIDE 2 AppImage, Dateiname
  SimulIDE_2-R261223_Lin64 (Download ueber simulide.com).
  Die Patch-Offsets gelten fuer genau diese Binary.
- Arch-Paket qt5-wayland 5.15.19+kde+r55-1 aus dem
  Extra-Repo (nur als Datei nach /tmp geholt, nichts
  wird installiert):
  https://geo.mirrorservice.org/sites/ftp.archlinux.org/extra/os/x86_64/qt5-wayland-5.15.19+kde+r55-1-x86_64.pkg.tar.zst

## Arbeitsordner anlegen

Hier als WORKDIR bezeichnet; der Launcher ist relativ
zum eigenen Ablageort aufgebaut und funktioniert in
jedem beliebigen Ordner, solange die Struktur stimmt:

- WORKDIR/ (dieses Repo klonen oder kopieren)
- WORKDIR/extracted/squashfs-root/ (entpacktes AppImage)
- WORKDIR/wayland-pkg/extracted-wayland/ (entpacktes
  qt5-wayland-Paket)

## Schritt 1: AppImage entpacken

AppImage mit seinem Auspackschalter im Ordner extracted
ausfuehren - es entsteht squashfs-root mit usr/bin/
(der Binary), usr/lib (gebuendelte Qt 5.15.3) und
usr/plugins (nur XCB). Die Binary dort als
WORKDIR/extracted/squashfs-root/usr/bin/simulide.orig
sichern (Kopie, unveraendert lassen). Das beigelegte
Tarball mit data/ und examples/ wird vom Programm zur
Laufzeit aus dem AppImage-Kontext gelesen; im
entpackten Baum liegen die Daten aus der Auspackung
mit vor.

## Schritt 2: Wayland-Plugin bereitstellen

Die gebuendelte Qt 5.15.3 kann das moderne
Wayland-Plugin nicht laden (getestet: Absturz). Darum
das qt5-wayland-Paket nur ins lokale Verzeichnis
entpacken - die Struktur muss danach so aussehen:
WORKDIR/wayland-pkg/extracted-wayland/usr/lib/qt/plugins/
mit dem platforms-Ordner darin. Installiert wird
nichts; zur Laufzeit liefert die System-Qt 5.15.19 die
Bibliotheken und das /tmp-Plugin das Wayland-Backend.

## Schritt 3: Binary patchen

Aus dem Original die Ziel-Binary erzeugen (16 Farb-Sites
im ThemeManager-Konstruktor, siehe Doku Abschnitt 3):

    python3 patch_simulide.py \
      extracted/squashfs-root/usr/bin/simulide.orig \
      extracted/squashfs-root/usr/bin/simulide-kitty10

Das Skript prueft jede Site gegen die Original-Bytes
und bricht ab, wenn die Eingabedatei nicht passt. Mit
--canvas RRGGBB (6 Hex-Zeichen, z. B. --canvas 221f35)
laesst sich die Canvas-Fuellfarbe fuer einen anderen
Zielton setzen; Standard ist der Kitty-Angleichungswert
(34,31,53) der Doku.

## Schritt 4: Starten

Alte SimulIDE-Instanz schliessen, backup.sim2 im
Arbeitsordner loeschen, dann:

    ./run-kitty10-transparent.sh

Der Launcher kopiert die Patch-Version in den Slot
usr/bin/simulide, biegt HOME und XDG-Pfade in die
Sandbox unter WORKDIR um (die simulide.ini lebt nur
dort, theme=1 wird gesetzt), startet nativ unter
Wayland mit kitty.qss und meldet das Fenster. Er
setzt keine Hyprland-Opacity - die Transparenz steckt
in den gemalten Farben (Patch plus Stylesheet plus
Hauptfenster-Schicht rgba(25,26,36,0.32)).

## Schritt 5: Verifikation (optional, empfohlen)

Wie in der Doku Abschnitt 7: Uni-Hintergruende per
swaybg im Farbmodus setzen (WAYLAND_DISPLAY muss
wayland-1 sein, sonst malt swaybg nicht), beide
Fenster per grim aufnehmen und die Flaechen-Mediane
mit measure-areas945.py (945er-Geometrie) bzw.
measure-areas.py (1902er-Geometrie) auswerten.
Erwartung ueber Uni (35,30,60): Kitty (34,31,53),
SimulIDE-Flaechen (33,30,51) bis (35,31,55).
Danach den Original-Hintergrund zuruecksetzen
(swaybg mit dem Befehl aus der eigenen Hyprland-
Config, typisch swaybg -i mit der Tapeten-Datei).

## Andere Transparenzwerte

Kitty-Seite: background_opacity in kitty.conf aendern.
SimulIDE-Seite: Die wirksame Deckkraft des Stapels
folgt der Hauptfenster-Schicht in kitty.qss (letzte
QMainWindow-Regel der Datei). Zwei Uni-Messungen
(ein dunkler, ein heller Hintergrund) geben wirksame
Deckkraft und Eigenfarbe beider Fenster; aus der
Kalibriertabelle in der Doku (Abschnitt 10) die
Schicht interpolieren, Canvas-RGB auf den Kitty-Ton
ueber dem Referenzhintergrund setzen (Schritt 3 mit
--canvas), Griff-Farbe der Baum-Scrollbars auf
1.05 mal Zielton. Vollstaendige Formeln, Beispiele
und Fehlerliste: docs/TRANSPARENZ-ANLEITUNG.md
Abschnitte 8 bis 11.

## Dateiuebersicht

- README.md: diese Anleitung.
- patch_simulide.py: Binary aus dem Original bauen.
- run-kitty10-transparent.sh: Starten (Slot-Kopie,
  Sandbox, Wayland-Umgebung, Fensterwarten).
- kitty.qss: Stylesheet (539 Zeilen, Iterationen 1
  bis 21 als Anhaenge; wirksame Endregeln in Doku
  Anhang B). Nur ans Ende anhaengen, nie mittlere
  Bloecke als allein wirksam betrachten.
- measure-areas945.py, measure-areas.py, measure2.py:
  Flaechen-Messung per Screenshot-Median.
- docs/TRANSPARENZ-ANLEITUNG.md: vollstaendige
  Herleitung, alle Messwerte, Sackgassen,
  Reproduktionsrezept fuer beliebige Transparenz.
- docs/UI-STRUKTUR.md: Architektur der
  SimulIDE-Oberflaeche (Klassen, Layout,
  ThemeManager-Farben) als Hintergrundwissen.

## Fehlerbehebung (Kurzform)

- Fenster ist XWayland: LD_LIBRARY_PATH-Reihenfolge
  pruefen (System-Qt zuerst), QT_QPA_PLATFORM muss
  wayland sein. Details Doku Abschnitt 11.
- Alte Binary laeuft trotz neuem Launcher: alte
  Instanz nicht beendet (Slot-Kopie scheitert still).
  md5sum von Slot und Patch-Datei vergleichen.
- Messung ohne Flaechenfarbe oder Index-Fehler:
  Fenstergeometrie hat sich geaendert; Boxen zur
  aktuellen Geometrie waehlen (Doku Anhang C).
- Uni-Hintergrund bleibt schwarz: swaybg ohne
  WAYLAND_DISPLAY gestartet. Mit WAYLAND_DISPLAY
  neu starten und Desktop-Pixel verifizieren.

Lizenzhinweis: SimulIDE selbst steht unter AGPL-3.0;
dieses Repo enthaelt keinerlei Programmcode von
SimulIDE, nur ein Byte-Patch-Skript fuer die
offizielle Binary, ein Stylesheet und Doku.
