# Folien Dienstag (Tag 2, Drills 6 bis 10)

Die Folien der Lehrperson für den Dienstag: ein Deck für den Input am Morgen, eines je Drill, eines für den Abschluss
am Whiteboard, dazu Reserve-Runden und der Vorlauf für den Mittwoch.

## Öffnen

`decks.html` im Browser öffnen (Doppelklick genügt) und eine Karte anklicken. Die Folien laufen ohne Internet und ohne
Server: Schriften, reveal.js und das Logo sind in `index.html` eingebettet, Bilder liegen in `assets/`.

Ein Deck lässt sich auch direkt aufrufen: `index.html?deck=<Name>`.

| Deck | Wann | Folien |
| --- | --- | --- |
| `gesamt` (ohne Angabe) | Vor- und Nacharbeit | 17 |
| `input` | 08:30 Vom Assistenten zum Agenten | 19 |
| `drill-06` | 10:00 Die Kommandozentrale | 9 |
| `drill-07` | 11:15 Leben mit Bestand | 9 |
| `drill-08` | 13:15 Leben mit Freigabe | 10 |
| `drill-09` | 14:30 Haftpflicht mit Eingriffsfenster | 10 |
| `drill-10` | 15:45 Vor dem Vorstand | 7 |
| `abschluss` | 16:45 Whiteboard | 3 |
| `anhang` | Reserve-Runden, Whiteboard-Themen (nur Lehrperson) | 10 |
| `mittwoch` | Mittwoch 08:30 bis 10:00: Fragen und eigene Fälle | 12 |
| `agentisch` | Separater Vortrag „Jede Aufgabe zuerst agentisch“ | 34 |

- Pfeiltasten blättern, `S` öffnet die Referentenansicht mit den Notizen, `F` Vollbild, `Esc` die Übersicht.
- Jedes Drill-Deck endet mit Folien, die nur die Lehrperson braucht (gemeinsame Runden, „Reserve“).
  `&handout=1` lässt sie weg, `&print-pdf` macht daraus im Druckdialog des Browsers ein PDF, zum Beispiel
  `index.html?deck=drill-06&handout=1&print-pdf`.

## Aufbau

| Datei | Inhalt |
| --- | --- |
| `decks.html` | Startseite mit einer Karte je Deck |
| `index.html` | Nur die Hülle: reveal.js 5.2.0, Schriften, Grundgestaltung „Golden Age“, Logo und Comicfiguren (Johannes, Falk) |
| `dienstag.js` | **Alle Inhalte:** Folientexte, Sprechernotizen, Tagesplan, Feinpläne, Zuordnung der Folien zu den Decks |
| `dienstag.css` | Aussehen der Folienbausteine (Karten, Ablauf, Zeitplan, Aufgabenliste, Screenshot) |
| `agentisch.js` | Inhalte des separaten Vortrags; seine Bilder liegen in `assets/agentisch/` |
| `assets/` | Screenshots der Kommandozentrale, je Drill mindestens einer |

## Inhalte ändern

Alles steht in `dienstag.js`:

- **`slides`**: eine Folie je Eintrag. `title` und `subtitle` stehen je in einer Zeile und brechen nicht um; ein
  Titel verträgt etwa 60 Zeichen, mit `tight: true` (kleinere Schrift) etwas mehr. `body` ist der Folieninhalt aus
  den Bausteinen oben in der Datei (`card`, `grid`, `prompt`, `taskBoard`, `shot`, `banner`, `agendaColumns`, `fact`), `notes` der Sprechertext.
- **`DAY`** und **`PLAN`**: der Tagesplan und der Feinplan je Drill (Folie „Der Tag – und diese Stunde“). Die Zeilen
  im Feinplan bleiben unter etwa 30 Zeichen.
- **`deckIds`**: welche Folien in welchem Deck stehen, in dieser Reihenfolge. Eine neue Folie erscheint erst, wenn
  ihre `id` hier eingetragen ist.

Maßgeblich für jede Aussage zu einem Drill ist `docs/DRILL_CARDS.md`, für die Zeiten `docs/WORKSHOP_AGENDA.md`, für
die gemeinsamen Runden `docs/RESERVE_RUNDEN.md`. Ändert sich dort etwas, hier nachziehen. Nach einer Änderung jedes
betroffene Deck einmal durchblättern: Ein zu langer Titel oder eine zu volle Karte läuft über den Rand, statt zu
schrumpfen.

## Screenshots

Die Bilder in `assets/` stammen aus einer eigenen Übungs-Instanz der Kommandozentrale mit erfundenen Daten; sie zeigen
den Übungstag der eingebauten Übungsuhr (29. und 30. September 2026), kein Kursdatum. Zum Erneuern eine eigene Instanz
mit eigenem Ordner für Stand und Postausgang starten (nie die Kopie einer teilnehmenden Person verwenden), den
Ausschnitt zuschneiden, der zählt, und als PNG mit Farbpalette speichern. Alle Bilder liegen deutlich unter 500 KB.

## Stand und Herkunft

- Die Folien sind aus dem früheren Durchlauf übernommen (Repository `pfefferminzia-archive`) und auf den Stand von
  `CLAUDE.md` und `docs/DRILL_CARDS.md` gebracht: Übungsmails statt echter Post, Start über Claude ohne Schlüssel und
  ohne eigenes Postfach, jeder Drill beginnt für alle am selben Punkt, Drill 10 ist die Präsentation vor dem Vorstand.
- Gestaltung wie Falks Folien für Montag (`tag1/folien/`) und der Foliensatz für Dr. Sthamer: Titel „AI Studio“ mit
  Stern, Team, Programm der drei Tage mit Marke „Heute“, Tagesplan mit Marken (Vortrag, Drill, Pause, Rückblick),
  Lernziele als Tabelle, These im Stern, Kontrollen mit Sprechblase, grünes Band für die Pointe, Fußzeile
  „AI Studio · Tag 2 · Automation“ und der Verweis „← Übersicht Tag 2“ oben links.
- Die Folien nennen bewusst weder Kalenderdatum noch Ort; die Uhrzeiten folgen der Agenda.
- Das Logo der Universität St.Gallen ist in `index.html` eingebettet und gehört zum Kurs dort. Für einen anderen
  Rahmen das Bild im Abschnitt „Vorrat“ von `index.html` ersetzen; `dienstag.js` übernimmt es von dort.
- Grundgestaltung: Kursvorlage „AI Studio and the Future of Work“, Look „Golden Age“. reveal.js 5.2.0 (MIT-Lizenz)
  ist mit seinem Lizenzvermerk eingebettet.
- Der Vortrag `agentisch` enthält anklickbare Quellenverweise ins Netz. Sie werden erst beim Anklicken geladen.
