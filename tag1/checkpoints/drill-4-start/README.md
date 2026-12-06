# Checkpoint drill-4-start

Arbeitsstand nach Drill 1 bis 3 für «Ich möchte mit Drill … weitermachen» bzw. «Lade den Stand nach Drill …».
Erzeugt am 27.9.2026 durch eine Simulation mit Claude Code.
Das Skript `bestand.py` wurde für diesen Ordner auf die Python-Standardbibliothek umgestellt (vorher
brauchte es ein Zusatzpaket); es erzeugt dieselbe Datendatei Byte für Byte. Die Skripte `akte.py` und `underwriting.py` brauchten schon vorher
nur die Standardbibliothek.

Enthält das Cockpit mit den Reitern «Bestand», «Akte» und «Underwriting» (Daten in `cockpit-daten/`,
Skripte in `skripte/`), die Management-Summary, die Unterlagen zum Fall Pieper, vier
Entscheidungsvorlagen (Brandes, Hartwig, Nazari, Pedrazzini) und den Skill «Entscheidungsvorlage Leben»
unter `.claude/skills/entscheidungsvorlage-leben/`. Dieser Stand stammt aus einem anderen Durchlauf als
`drill-3-start`; Summary und Schreiben weichen deshalb im Wortlaut ab.

Hinweis zum Reiter «Akte»: Die Datendatei `cockpit-daten/akte.js` dieses Stands zeigt den Brief vom
17.04.2025 (INT-00000808) und die Ursachenanalyse vom 06.05.2025 (DOK-00000804) in einer älteren
Fassung als der, die heute in der Fallakte liegt. Die heutige Fassung weicht an wenigen Stellen ab
(Selbstbehalt; Frist der ersten Beschwerde; Nachtrag des Bausteins am 17.04.2025). Ein neuer Lauf von
`meine-ergebnisse/skripte/akte.py` übernimmt die heutige Fassung und ändert in der Datendatei genau
diese zwei Texte; alles andere bleibt gleich.

Claude kopiert den Inhalt dieses Ordners in den Ordner `tag1` (`meine-ergebnisse/` und `.claude/skills/`); diese Datei `README.md`
wird nicht mitkopiert. Eigene Ergebnisse wandern vorher nach `meine-ergebnisse/archiv-<JJJJ-MM-TT>/`.
Danach das Cockpit öffnen: `meine-ergebnisse/cockpit.html`.

Alle Personen, Firmen und Zahlen in Pfefferminzia sind erfunden.
