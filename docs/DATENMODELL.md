# Datenmodell und Aufbau der Kommandozentrale (Tag 2)

Für Lehrende und Neugierige. Teilnehmende brauchen das nicht; Claude liest es nur, wenn ein Umbau es verlangt.

## Aufbau in einem Bild

```
Übungsmails (data/eingang)        Bestand von Tag 1 (tag1/data, nur lesen)
          │  „Postfach abrufen“                │
          ▼                                    ▼
   ┌───────────────────── pfefferminzia_sys/domain.py ─────────────────────┐
   │  To-dos, Entwürfe, Entscheidungen, Kontrollen, Protokoll (SQLite)     │
   └──────────────┬──────────────────────────────────────┬─────────────────┘
                  │                                      │
     Kommandozentrale im Browser              Werkzeuge für Claude
     (app.py, web/, nur 127.0.0.1)            (mcp_server.py, 23 Werkzeuge)
     Mensch: senden, freigeben, ablehnen,     Claude: lesen, nachschlagen, entwerfen,
     Postfach abrufen, Uhr vorspulen          vorlegen, einreichen, bremsen
```

Beide Seiten rufen dieselbe Fachlogik auf. Was nur der Mensch darf, prüft `schutz.py`: Diese Aktionen laufen nur im
Prozess der Kommandozentrale, nicht im Prozess der Werkzeuge. Ein Werkzeug, das fehlt, ist die Kontrolle.

## Dateien

| Datei | Aufgabe |
| --- | --- |
| `pfefferminzia.py` | Einstieg: `setup`, `start`, `serve`, `status`, `reset`, `mcp` |
| `pfefferminzia_sys/domain.py` | Die Fachlogik: Runden, To-dos, Entwürfe, Entscheidungen, Kontrollen, Zahlen |
| `pfefferminzia_sys/kontrollen.py` | Welche Kontrolle gilt für welche Sparte (reine Regel) |
| `pfefferminzia_sys/belegpruefung.py` | Belegprüfung beim Speichern eines Entwurfs (**Bauauftrag Drill 7**) |
| `pfefferminzia_sys/vorsortierung.py` | Vorsortierung neuer Mails nach Sparte (**Bauauftrag Drill 9**) |
| `pfefferminzia_sys/bestand.py` | Liest Kundinnen, Verträge und Tarifblätter aus `tag1/data` (nur lesen) |
| `pfefferminzia_sys/daten.py` | Liest die Übungswelt aus `data/` (Mails, Runden, Akten) |
| `pfefferminzia_sys/store.py` | SQLite-Speicher für den lokalen Stand |
| `pfefferminzia_sys/app.py` | Kommandozentrale: lokaler Webserver mit Token |
| `pfefferminzia_sys/mcp_server.py` | Werkzeuge für Claude |
| `pfefferminzia_sys/schutz.py` | Sperrt Aktionen des Menschen außerhalb der Kommandozentrale |
| `pfefferminzia_sys/nachladen.py` | Lädt geänderten Code ohne Neustart nach |
| `web/` | Oberfläche der Kommandozentrale (ohne Build, ohne fremde Bibliotheken) |
| `vorstand.md` | Text der Präsentation für den Vorstand (**Bauauftrag Drill 10**) |
| `check.py` | Systemcheck für die Geräte der Teilnehmenden |
| `scripts/akzeptanz.py` | Abnahme der Bauaufträge je Drill |
| `tests/` | Prüfszenarien des Gerüsts; `test_meine_szenarien.py` für die eigenen |
| `lehrer/` | Referenzlösungen, Probelauf-Werkzeug (nur Lehrende) |

Die Stellen der Bauaufträge sind im Code mit „DRILL 6“ bis „DRILL 10“ markiert.

## Die Übungswelt (`data/`)

- `welt.json`: Name der Firma, Übungsdatum (29. September 2026), Länge des Eingriffsfensters (24 Stunden), interne
  Mail-Domain.
- `wellen.json`: die Runden. Runde 1 bis 4 gehören zu Drill 6 bis 9 (Drill = Runde + 5) und werden der Reihe nach
  abgerufen. Die Runden 6 bis 9 sind **Zusatzmails** für gemeinsame Runden (`"zusatz": true`); sie lassen sich einzeln
  holen und ändern den Stand des Drills nicht.
- `eingang/*.md`: je Mail eine Datei mit Kopf (Nummer, Runde, Typ, Absender, Betreff, Zeit, Sparte) und Text. Mails
  der Runden 2, 3, 7 und 8 bringen ihre Sparte mit (Leben); die Mails der Runden 4 und 9 kommen unsortiert.
- `akten.json`: Leistungs- und Schadenakten zu fünf Verträgen (Sachverhalt, Unterlagen, Verlauf, bisherige
  Entscheidung). Sie sind ab Drill 8 sichtbar.

## Der Bestand (`tag1/data`, nur lesen)

`bestand.py` liest aus dem Kursdatensatz von Tag 1: Partner und Verträge (`curated/S/csv`), Rollen am Vertrag
(Versicherungsnehmer, versicherte Person, Begünstigte), Tarifgenerationen, Bausteine der Haftpflicht
(`reference/hp/bausteine.csv`), Tarifblätter als Text (`documents/S/tarife`) und den Stichtag aus `manifest_S.json`.
Der Ort lässt sich für Tests mit `PFEFFERMINZIA_BESTAND_DIR` umstellen. Fehlt der Bestand, läuft Drill 6 trotzdem.

## Der lokale Stand (`.data/pfefferminzia.db`)

| Tabelle | Inhalt |
| --- | --- |
| `nachrichten` | Abgerufene Mails mit Sparte, wer sie einsortiert hat (`vorgabe`, `regel`, `claude`, `mensch`) und warum |
| `faelle` | To-dos: eine Mail, ein To-do; dazu die Zuordnung zu Kundin und Vertrag aus dem Bestand |
| `aufgaben` | Aufgaben eines To-dos (jede neue Mail bringt „Antworten“ mit) |
| `entwuerfe` | Antwortentwürfe mit Belegen, Status, Kontrollstufe, Termin im Fenster, Hinweis |
| `entscheidungen` | Leistungsentscheidungen in Fassungen, mit Freigabe und Siegel |
| `postausgang` | Gesendete Antworten (zusätzlich als Dateien in `postausgang/`) |
| `ereignisse` | Das Protokoll: wer hat wann was getan |
| `zustand` | Runde, abgerufene Zusatzrunden, Stand der Übungsuhr |

Status eines Entwurfs: `entwurf` → (Leben) `zur_freigabe` → `freigegeben` → `gesendet`; (Haftpflicht) `geplant` →
`gesendet` oder zurück auf `entwurf` (gestoppt oder im Fenster geändert). Status einer Entscheidung: `vorgelegt` →
`freigegeben`, `abgelehnt` oder `ersetzt` (durch eine neuere Fassung).

## Die drei Wege einer Antwort (`kontrollen.py`)

| Stufe | Wann | Was passiert |
| --- | --- | --- |
| direkt | Drill 6 und 7, interne Mails | Der Mensch prüft und sendet selbst |
| Pflichtfreigabe | Leben, ab Drill 8 | Der Mensch gibt die Leistungsentscheidung frei; sie wird versiegelt (SHA-256 über Inhalt und Freigabe), der Beleg geht mit der Antwort in den Postausgang |
| Eingriffsfenster | Haftpflicht, ab Drill 9 | Die Antwort ist für 24 Stunden eingeplant und geht dann von selbst raus; ändern oder stoppen nimmt sie aus dem Fenster |

Eine Mail ohne Sparte geht nicht raus. Die Übungsuhr läuft in Echtzeit und springt nur vor, wenn der Mensch sie in der
Kommandozentrale vorspult; dabei gehen fällige Antworten genau einmal raus.

## Was es ab welchem Drill gibt

| Fähigkeit | ab Runde | Drill |
| --- | --- | --- |
| Bestand, Tarife, Zuordnung | 2 | 7 |
| Sparte, Akten, Leistungsentscheidung, Freigaben | 3 | 8 |
| Eingriffsfenster, Übungsuhr, Vorsortierung, Präsentation, gezählte Zahlen | 4 | 9 |

## Sicherheit der Kommandozentrale

Sie hört nur auf 127.0.0.1, prüft Host und Herkunft jeder Anfrage und verlangt für jede Aktion ein Token, das nur die
ausgelieferte Seite kennt. Sie lädt nichts aus dem Netz. „Senden“ schreibt eine Datei; es wird nie etwas verschickt.
Empfänger einer Antwort sind nur die Person, die geschrieben hat, Kontakte aus dem Bestand und interne Adressen.

## Umgebungsvariablen (für Tests und Probeläufe)

`PFEFFERMINZIA_STATE_DIR` (Ort von `.data`), `PFEFFERMINZIA_OUTBOX_DIR` (Ort des Postausgangs),
`PFEFFERMINZIA_DATA_DIR` (Übungswelt), `PFEFFERMINZIA_BESTAND_DIR` (Bestand), `PFEFFERMINZIA_NACHLADEN=0` (Code nicht
nachladen), `PFEFFERMINZIA_MENSCH=1` (Aktionen des Menschen ohne Kommandozentrale erlauben: **nur** für Tests und die
Abnahme, nie in einer Sitzung mit Teilnehmenden).
