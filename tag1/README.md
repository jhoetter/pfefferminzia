# Tag 1 «AI Augmentation» – Arbeitsstand für Teilnehmende

Material für Tag 1 (Montag, Falk Uebernickel, Drills 0 bis 5) eines dreitägigen Kurses am fiktiven Versicherer Pfefferminzia (Montag und Dienstag mit Übungsmaterial in diesem Repository, Mittwoch mit eigenen Fällen der Teilnehmenden). Tag 2 (Dienstag, Johannes Hötter, Drills 6 bis 10) arbeitet im übergeordneten Repository mit der Kommandozentrale und lädt dort «den Bestand von gestern» aus dem Ordner `data/` dieses Ordners.

**Einstieg für Teilnehmende:** [START.md](START.md). Claude liest zusätzlich die Datei [CLAUDE.md](CLAUDE.md).

## So öffnen

- Die Claude-App (Reiter «Code») **im Ordner `tag1` selbst** öffnen, nicht im Repository darüber. Nur dann gelten `tag1/CLAUDE.md` und `tag1/.claude/settings.json`.
- Laden (Drill 0, Etappe 1): Claude klont in einer Sitzung im Benutzerordner das Repository nach `<Benutzerordner>/pfefferminzia-reworked` (Windows: `%USERPROFILE%\pfefferminzia-reworked`; nicht Desktop, nicht OneDrive) mit dem Satz «Klone https://github.com/jhoetter/pfefferminzia-reworked in den Ordner pfefferminzia-reworked in meinem Benutzerordner und öffne den Ordner tag1.» Danach eine neue Sitzung im Unterordner `tag1`. Ein GitHub-Konto ist nicht nötig.
- Voraussetzungen: die Claude-App, Git (zum Klonen) und Python ab 3.9, nur mit seiner Standardbibliothek. Für das PDF in Drill 5 Chrome oder Edge, für Drill 4 auf Wunsch Obsidian (es geht auch ohne). Es wird nichts installiert, und das Material selbst braucht nach dem Klonen kein Internet.

## Aufbau

| Ordner/Datei | Inhalt |
|---|---|
| `CLAUDE.md` | Tutor-Leitfaden für Claude (gilt in diesem Ordner allein) |
| `START.md` | Einstieg in Geschäftssprache |
| `.claude/settings.json` | Modell (Sonnet, Stufe «Mittel») und Rechte für diesen Ordner |
| `.claude/skills/` | leer; Ziel des eigenen Skills aus Drill 3 |
| `drills/` | Anleitungen Drill 0 bis 5 |
| `data/` | Der Datensatz Stufe S: bereinigte Tabellen (`curated`), Migrationsbrücken (`migration`), Rohdaten der Altsysteme (`raw`), Stammdaten (`reference`), Fallakten und Tarifblätter (`documents`), Verzeichnis `manifest_S.json` |
| `docs/` | Unternehmen, Personas, Regelwerke, Data Dictionary |
| `antragseingang/`, `notizbuch/`, `praesentation/` | Übungsmaterial für die Drills 3, 4 und 5 |
| `praesentation/lib/` | reveal.js, D3 und die Schrift Inter für die Vorlage, lokal abgelegt (Herkunft, Prüfsummen und Lizenzen in `praesentation/lib/README.md`) |
| `checkpoints/` | Zwischenstände zum Einsteigen nach einem Drill (`drill-2-start` bis `drill-5-start`, `tag1-ende`) |
| `folien/` | Folien des Tages zum Nachlesen |
| `werkzeuge/notizbuch_ansicht.py` | Notizbuch-Ansicht im Browser, wenn Obsidian fehlt |
| `meine-ergebnisse/` | entsteht beim Arbeiten, wird nicht versioniert |
| `LICENSE-DATA.md` | Lizenz für `data/` und `docs/` (CC BY 4.0) |

## Hinweise für Betreuung und IT

- Der Ordner muss `tag1` heissen. Damit ein übergeordneter Leitfaden nicht mitgeladen wird, schliesst `.claude/settings.json` mit `claudeMdExcludes` jede `CLAUDE.md` aus, deren Ordner nicht `tag1` heisst. **Wird der Inhalt an die Wurzel eines eigenen Repositorys verschoben oder der Ordner umbenannt, diesen Eintrag entfernen oder anpassen**, sonst schliesst er die eigene `CLAUDE.md` aus.
- `data/` nicht umbenennen, verschieben oder verändern: Tag 2 liest dieselben Dateien (`data/curated/S/csv/`, `data/reference/`, `data/documents/S/tarife/`, `data/documents/S/personas/`, `data/manifest_S.json`).
- Die Tabellen liegen nur als CSV vor. Das Verzeichnis `data/manifest_S.json` ist unverändert übernommen und nennt deshalb auch Dateien, die nicht in diesem Ordner liegen (Parquet-Fassungen, Dozentenmaterial). Lösungen und der Generator des Datensatzes gehören nicht zu diesem Arbeitsstand.
- Alle Auswertungen laufen mit Python ab 3.9 ohne Zusatzpakete; das gilt auch für die Skripte in den Checkpoints. Diagramme im Cockpit entstehen als Inline-SVG oder Canvas ohne Bibliotheken; die Präsentationsvorlage lädt ihre Bibliotheken aus `praesentation/lib/`.
- Die Präsentation (`meine-ergebnisse/praesentation.html`) findet ihre Bibliotheken über `../praesentation/lib/`. Sie muss deshalb direkt in `meine-ergebnisse/` liegen und als Datei geöffnet werden, nicht über einen Webserver, der nur `meine-ergebnisse/` ausliefert.
- Ergebnisse (`meine-ergebnisse/`), neue Notizen (`notizbuch/Vorbereitung/`), eigene Skills und der Obsidian-Arbeitsstand werden von `.gitignore` ausgeschlossen.
- Die Folien unter `folien/` stammen aus einem früheren Durchlauf des Kurses; was dort vom heutigen Stand abweicht, steht in `folien/README.md`.

Alle Personen, Firmen, Adressen, Verträge, Schäden, Kennzahlen und Ereignisse sind erfunden. Ähnlichkeiten mit realen Personen oder Unternehmen sind unbeabsichtigt. Aussagen zu Regeln sind vereinfacht und ersetzen keine Rechtsberatung.
