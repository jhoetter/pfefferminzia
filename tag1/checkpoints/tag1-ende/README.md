# Checkpoint tag1-ende

Arbeitsstand am Ende von Tag 1 für «Ich möchte mit Drill … weitermachen» bzw. «Lade den Stand nach Drill …».
Erzeugt am 27.9.2026 durch eine Simulation mit Claude Code.
Das Skript `bestand.py` wurde für diesen Ordner auf die Python-Standardbibliothek umgestellt (vorher
brauchte es ein Zusatzpaket); es erzeugt dieselbe Datendatei Byte für Byte. Das Skript `akte.py` brauchte schon vorher
nur die Standardbibliothek.

Enthält das Cockpit mit den Reitern «Bestand» und «Akte», die Management-Summary, die Unterlagen zum
Fall Pieper, die Präsentation für den Verwaltungsrat (`praesentation.html` mit fünf Folien und
`praesentation.pdf`) und drei Vorbereitungsnotizen aus Drill 4 unter `notizbuch/Vorbereitung/`
(Jour fixe, offene Zusagen, «Was übersehe ich»). Der Reiter «Underwriting», die Entscheidungsvorlagen
und der Skill aus Drill 3 gehören nicht zu diesem Stand; wer sie braucht, lädt `drill-5-start`.
Die Präsentation lädt reveal.js, D3 und die Schrift aus `praesentation/lib/` und zeigt sich deshalb
erst richtig, wenn sie in `meine-ergebnisse/` liegt, nicht hier im Checkpoint-Ordner.

Hinweis zum Reiter «Akte»: Die Datendatei `cockpit-daten/akte.js` dieses Stands zeigt den Brief vom
17.04.2025 (INT-00000808) und die Ursachenanalyse vom 06.05.2025 (DOK-00000804) in einer älteren
Fassung als der, die heute in der Fallakte liegt. Die heutige Fassung weicht an wenigen Stellen ab
(Selbstbehalt; Frist der ersten Beschwerde; Nachtrag des Bausteins am 17.04.2025). Ein neuer Lauf von
`meine-ergebnisse/skripte/akte.py` übernimmt die heutige Fassung und ändert in der Datendatei genau
diese zwei Texte; alles andere bleibt gleich.

Claude kopiert den Inhalt dieses Ordners in den Ordner `tag1` (`meine-ergebnisse/` und `notizbuch/Vorbereitung/`); diese Datei `README.md`
wird nicht mitkopiert. Eigene Ergebnisse wandern vorher nach `meine-ergebnisse/archiv-<JJJJ-MM-TT>/`.
Danach das Cockpit öffnen: `meine-ergebnisse/cockpit.html`.

Alle Personen, Firmen und Zahlen in Pfefferminzia sind erfunden.
