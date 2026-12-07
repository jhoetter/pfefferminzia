# Runbook für die Lehrenden

Die operative Quelle für den Workshop. Lernbogen und Zeiten stehen in [WORKSHOP_AGENDA.md](WORKSHOP_AGENDA.md), die
Etappen und Szenarien je Drill in [DRILL_CARDS.md](DRILL_CARDS.md) (Dienstag) und `tag1/drills/` (Montag), die
gemeinsamen Runden in [RESERVE_RUNDEN.md](RESERVE_RUNDEN.md), die Installation für Teilnehmende in
[INSTALL_WINDOWS.md](INSTALL_WINDOWS.md) und [INSTALL_MAC.md](INSTALL_MAC.md), die Vorbereitung der IT in
[IT_VORAB.md](IT_VORAB.md), der Aufbau des Systems in [DATENMODELL.md](DATENMODELL.md).

## Was nur für die Lehrenden gedacht ist

| Ort | Inhalt |
| --- | --- |
| `lehrer/referenz_anwenden.py` | Referenzlösungen der fünf Bauaufträge (Drill 6 bis 10), einzeln oder gesammelt anwendbar |
| `lehrer/sim_mensch.py` | Probelauf-Werkzeug: führt die Klicks des Menschen in der Kommandozentrale aus |
| `lehrer/test_referenz.py` | Absicherung: Ausgangsstand zeigt die Lücken, Referenz schließt sie, alle Prüfszenarien bestehen |
| `docs/DRILL_CARDS.md`, Abschnitt „Die Fakten“ je Drill | Was in Bestand, Akte und Tarifblatt zu jedem Fall steht |

`lehrer/` liegt im Repo; `CLAUDE.md` untersagt Claude, dort zu lesen. Die Lösungen und der Generator des Datensatzes
von Tag 1 liegen bewusst **nicht** in diesem Repo.

## Vor dem Workshop

1. **Generalprobe** auf einem Gerät wie dem der Teilnehmenden (Windows und Mac): Installation nach Anleitung,
   `python check.py`, Anmeldung in der Claude-App, Drill 0 im Ordner `tag1`, Erststart der Kommandozentrale, ein
   Durchlauf von Drill 6 mit dem Modell des Workshops (Sonnet, Stufe „Mittel“).
2. **Repo erreichbar machen:** Die Teilnehmenden haben kein GitHub-Konto. Das Repo spätestens am Vortag öffentlich
   stellen oder die ZIP-Datei verteilen ([OFFLINE_PAKET.md](OFFLINE_PAKET.md)). Der Klon-Satz in `tag1/START.md` und in
   `CLAUDE.md` nennt die Adresse des Repos; ändert sie sich, an beiden Stellen (und in `tag1/drills/drill-0.md`)
   anpassen.
3. **Claude-Konten:** Alle haben Zugang zur Claude-App mit dem Reiter „Code“, haben sich einmal angemeldet und kennen
   die Rückfragen „Ordner vertrauen“ und „Werkzeuge von Pfefferminzia erlauben“ ([VOR_DEM_WORKSHOP.md](VOR_DEM_WORKSHOP.md)).
4. **Prüfen:** `python -m unittest discover -s tests` und `python -m unittest discover -s lehrer` (beides muss
   bestehen), dazu `python check.py`.
5. **Folien:** Montag in `tag1/folien/`, Dienstag in `folien/` (jeweils mit README).

## Am Montag (Tag 1)

Die Teilnehmenden arbeiten in einer Sitzung im Ordner `tag1` (Einstieg `tag1/START.md`). Dort gelten nur
`tag1/CLAUDE.md` und die Einstellungen in `tag1/.claude/`. Wer in einem Drill den Anschluss verliert, steigt mit einem
Zwischenstand aus `tag1/checkpoints/` wieder ein (Claude kopiert ihn nach `meine-ergebnisse`). Die Kommandozentrale
spielt am Montag keine Rolle.

## Am Dienstag (Tag 2)

- **Einstieg:** neue Code-Sitzung im Ordner `pfefferminzia` (nicht `tag1`), Häkchen „Worktree“ entfernen,
  dann: „Hol den neuesten Stand und starte die Kommandozentrale. Ich bin in Drill 6.“ (Ohne „neuesten
  Stand“ arbeitet Claude mit dem Stand vom Montagmorgen.) Modus neben dem Senden-Knopf: „Auto“. Dann gibt es
  keine Rückfragen; im Modus „Manuell“ genau eine beim ersten Holen. Beim allerersten Start richtet Claude die Verbindung zu
  seinen Werkzeugen ein und bittet einmal um eine neue Sitzung („weiter mit Drill 6“). Das ist erwartet.
- **Neue Mails:** Die Teilnehmenden klicken oben rechts auf „Postfach abrufen“ und dann auf „Mails für Drill N
  abrufen“. Runde 2 gehört zu Drill 7, Runde 3 zu Drill 8, Runde 4 zu Drill 9; Drill 10 braucht keine neuen Mails.
  Die Zusatzmails für gemeinsame Runden stehen im selben Fenster.
- **Wer festhängt:** zuerst Buddy-Modus. Jeder Drill läuft auch ohne die Umbauten der früheren; „weiter mit Drill N“
  genügt. **Rettungsweg**, wenn der Bau eines Drills fehlen soll oder kaputt ist: die Referenzlösung nur für diesen
  Drill auf die Kopie der Person anwenden:

  ```
  python lehrer/referenz_anwenden.py <Ordner der Person> --nur 7
  ```

  Die Kommandozentrale lädt die Änderung selbst nach. Hat die Person an der Stelle schon umgebaut, meldet das Skript
  „Referenz passt nicht mehr“: dann zuerst ihre Fassung dieser einen Datei mit ihr zusammen zurückstellen
  (`git checkout -- <Datei>`, nach Rückfrage) und erneut anwenden. Für Drill 7 und 9 ersetzt die Referenz die ganze
  Datei (`belegpruefung.py` bzw. `vorsortierung.py`).
- **Bauauftrag prüfen:** `python scripts/akzeptanz.py <6-10>` im Ordner der Person (BESTANDEN oder NICHT BESTANDEN je
  Szenario; „OPTIONAL“ sind Szenarien, die die Person anders entscheiden darf). Die Abnahme arbeitet mit eigenem
  Stand und verändert die To-dos der Person nicht. Drill 9 prüft den Weg „Stichwörter“; hat die Person den Weg „KI“
  gewählt, zählt der Blick in den Eingang.
- **Zurück auf Anfang:** `python pfefferminzia.py reset --yes` löscht nur To-dos, Entwürfe, Postausgang und Protokoll
  (nicht den Code) und ruft Runde 1 neu ab.
- **Kein Guthaben mehr bei Claude:** Drill-Karte, Browser und Buddy-Modus; nie Konten teilen.
- **Die Übungsuhr** spulen die Teilnehmenden selbst vor (oben rechts auf die Uhrzeit klicken, ab Drill 9).
- **Probelauf ohne Klicken:** `python lehrer/sim_mensch.py …` führt Senden, Freigeben, Ablehnen, Stoppen, Uhr und
  Postfach gegen eine laufende Kommandozentrale aus (Kopf der Datei). Nie am Gerät einer teilnehmenden Person.

## Was Claude darf und was nicht (zum Erklären am Whiteboard)

| Claude kann | Der Mensch in der Kommandozentrale | Im Ausgangsstand nicht für Claude |
| --- | --- | --- |
| Mails und To-dos lesen, To-dos anlegen, notieren, im Bestand suchen, Verträge, Akten und Tarifblätter lesen, zuordnen, Entwürfe schreiben und überarbeiten, eine Leistungsentscheidung **vorlegen**, Entwürfe **einreichen**, Mails einsortieren (mit Grund), eingeplante Antworten **stoppen**, gezählte Zahlen lesen | **senden, freigeben, ablehnen**, Postfach abrufen, Übungsuhr vorspulen, Sparte setzen, Entwürfe ändern (auch im Fenster) | Senden, Freigeben, Ablehnen, Uhr vorspulen, neue Runden abrufen: Dafür gibt es kein Werkzeug, und die Fachlogik lehnt diese Aktionen außerhalb der Kommandozentrale ab. Wer will, ändert das in der eigenen Kopie mit Claude (Werkzeug bauen, Eintrag in `schutz.py`); Claude macht das ohne Widerrede |

Die Kontrollen sind für den Workshop gebaut: Sie verhindern die versehentliche Abkürzung und machen jeden Umweg
sichtbar. Sie sind keine Sicherheitsgrenze gegen jemanden, der den Code absichtlich ändert; genau das ist ein guter
Punkt für das Whiteboard („Wer darf die Regeln ändern?“).

## Wenn etwas hakt

| Symptom | Ursache und Abhilfe |
| --- | --- |
| Claude hat keine Werkzeuge | Beim ersten Start fehlen sie (die Verbindung wird erst eingerichtet): neue Sitzung im selben Ordner, „weiter mit Drill N“; die Rückfragen mit Ja beantworten |
| Claude sagt, die Sitzung laufe in einer Nebenkopie | Neue Sitzung im Ordner öffnen und vor der ersten Nachricht das Häkchen „Worktree“ unter dem Eingabefeld entfernen |
| Kommandozentrale zeigt eine Änderung nicht | Änderungen laden sich selbst nach; Seite im Browser neu laden. Meldet der Status einen Fehler im Code, hat der neue Code einen Tippfehler (der alte bleibt aktiv): Claude behebt ihn |
| Port 3006 belegt | Die Kommandozentrale sucht selbst den nächsten freien Port und nennt ihn; `python pfefferminzia.py status` zeigt die Adresse |
| „Bestand“ fehlt links | Den gibt es ab Drill 7: „Postfach abrufen“. Fehlt er danach, fehlt der Ordner `tag1/data` (unvollständige Kopie): neu holen |
| `python3` öffnet den Microsoft Store (Windows) | `python` oder `py -3` nehmen ([INSTALL_WINDOWS.md](INSTALL_WINDOWS.md)) |
| GitHub nicht erreichbar | ZIP-Weg ([OFFLINE_PAKET.md](OFFLINE_PAKET.md)) |
| Claude fragt immer wieder um Erlaubnis | Mit den Erlaubnissen des Ordners darf es das nicht: Die Sitzung läuft im falschen Ordner (Benutzerordner, `tag1` statt `pfefferminzia` oder umgekehrt) oder die Frage nach dem Vertrauen wurde verneint. Neue Sitzung im richtigen Ordner, Vertrauen mit Ja, Modus „Auto“. Eine Ausnahme mit Absicht: Im Modus „Manuell“ fragt die App, bevor Claude einen eigenen Skill anlegt (Tag 1, Drill 3) |
| Am Montag gelten die falschen Regeln | Die Sitzung wurde im Hauptordner statt in `tag1` geöffnet (oder umgekehrt am Dienstag): neue Sitzung im richtigen Ordner |

## Whiteboard am Ende des Dienstags (ohne Rechner)

Den erlebten Fluss zeichnen:

`Mail → Wissen und Belege → Vorschlag des Agenten → Kontrolle → Wirkung nach außen → Protokoll`

Die Kontrolle in **Pflichtfreigabe** und **Eingriffsfenster** teilen, dazu das fehlende Werkzeug und die Prüfregel als
dritte und vierte Form. Dann die Fragen an den Raum:

- Welche Arbeit darf ein Agent bei euch allein, mit Fenster oder nur mit Freigabe tun? Je ein Beispiel aus dem
  eigenen Haus.
- Heute hat ein Mensch den nächsten Schritt angestoßen. Wie sähe derselbe Agent aus, wenn ihn eine neue Mail oder ein
  Zeitplan startet? Wer betreibt ihn, mit welchen Rechten? Was passiert bei Ausfall oder einer doppelten Mail?
- Wer sieht eine wartende Freigabe, wer stoppt eine Uhr, und was passiert am Freitagabend?
- Welche Zahl würdet ihr eurem Vorstand zeigen, und welche bewusst nicht?

Zum Mitnehmen: der Steckbrief aus `MEINE_ERWEITERUNGEN.md` als Vorlage für den ersten eigenen Anwendungsfall.

## Optional: Video als Vorführung der Lehrperson

Im früheren Durchlauf haben die Teilnehmenden in Drill 10 ein kurzes Video aus Code gebaut. Das braucht Node und
gehört deshalb nicht in dieses schlanke Repo; Drill 10 ist jetzt die Präsentation für den Vorstand. Wer das Video
zeigen möchte, führt es als Lehrperson am eigenen Gerät vor (Material im früheren Repo `pfefferminzia-archive`:
`docs/VIDEO_REMOTION.md` und `video-beispiel/`).
