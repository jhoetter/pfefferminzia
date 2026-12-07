# Pfefferminzia: mit Claude am fiktiven Versicherer

Kursmaterial für die beiden Übungstage eines dreitägigen Workshops für Führungskräfte aus Versicherungen, **ohne
Programmiererfahrung**.
Gearbeitet wird in der Claude-App (Reiter „Code“) im Gespräch mit Claude. Alles ist erfunden: die Pfefferminzia
Versicherungen AG, ihre Kundinnen, Verträge, Schäden und Mails.

| | Montag · Tag 1 | Dienstag · Tag 2 |
| --- | --- | --- |
| Thema | Mit Claude arbeiten (AI Augmentation) | Ein agentisches System bauen (Automation) |
| Leitung | Falk Uebernickel | Johannes Hötter |
| Drills | 0 bis 5 | 6 bis 10 |
| Ordner für die Sitzung | `tag1` | Hauptordner `pfefferminzia` |
| Leitfaden für Claude | `tag1/CLAUDE.md` | `CLAUDE.md` |
| Einstieg | `tag1/START.md` | Abschnitt „So startest du am Dienstag“ unten |

Beide Tage arbeiten mit demselben Bestand (`tag1/data`): Am Montag untersuchen die Teilnehmenden ihn, am Dienstag
schlägt ein Agent darin nach, während sie entscheiden, was er tun darf. Am Mittwoch übertragen die Teilnehmenden die
Muster auf einen eigenen Fall aus ihrem Haus; dafür gibt es hier kein eigenes Material, nur die Steckbrief-Vorlage in
`MEINE_ERWEITERUNGEN.md`.

## Was man braucht

- die Claude-App mit dem Reiter „Code“
- Git und Python 3.9 oder neuer (nur die Standardbibliothek)

Es wird nichts installiert: kein pip, kein uv, kein Node. Es gibt keine echten E-Mails, keine Schlüssel und keine
Konten außer dem bei Claude. Anleitungen: [docs/INSTALL_WINDOWS.md](docs/INSTALL_WINDOWS.md),
[docs/INSTALL_MAC.md](docs/INSTALL_MAC.md); für die IT [docs/IT_VORAB.md](docs/IT_VORAB.md) und
[docs/IT_CHECKLISTE.md](docs/IT_CHECKLISTE.md); ohne Git oder GitHub [docs/OFFLINE_PAKET.md](docs/OFFLINE_PAKET.md).
Ob ein Gerät bereit ist, zeigt `python check.py`.

## So startest du am Montag

Siehe [tag1/START.md](tag1/START.md): In der Claude-App eine Code-Sitzung im Benutzerordner beginnen, Claude das
Repository holen lassen und dann eine Sitzung im Ordner `tag1` öffnen.

## So startest du am Dienstag

1. In der Claude-App eine **neue Code-Sitzung im Ordner `pfefferminzia`** öffnen (er liegt seit Montag im
   Benutzerordner). Vor der ersten Nachricht unter dem Eingabefeld das Häkchen bei „Worktree“ entfernen und den
   Modus neben dem Senden-Knopf auf „Auto“ stellen.
2. Schreiben: **„Hol den neuesten Stand und starte die Kommandozentrale. Ich bin in Drill 6.“** Im Modus „Auto“
   fragt Claude nicht um Erlaubnis; im Modus „Manuell“ einmal beim Holen: erlauben.
3. Claude richtet alles ein und öffnet die Kommandozentrale im Browser. Beim ersten Mal bittet Claude einmal um eine
   neue Sitzung, damit seine Werkzeuge verbunden sind; dort genügt „weiter mit Drill 6“.

Wer am Montag nicht dabei war, beginnt in einer Sitzung im Benutzerordner mit: „Klone
https://github.com/jhoetter/pfefferminzia in den Ordner pfefferminzia in meinem Benutzerordner und
starte die Kommandozentrale. Ich bin in Drill 6.“

## Der Dienstag in fünf Drills

Die **Kommandozentrale** ist ein kleines System auf dem eigenen Rechner (http://127.0.0.1:3006): Mails kommen herein,
Claude bereitet vor, der Mensch entscheidet. In jedem Drill baut die Person mit Claude eine kleine Kontrolle ein.

| Drill | Was passiert | Was die Person baut |
| --- | --- | --- |
| 6 Die Kommandozentrale | Die Person sagt, was sie antworten will, Claude bereitet vor, der Mensch sendet | Das To-do hakt sich beim Senden ab |
| 7 Leben mit Bestand | Kundin, Vertrag und Tarifgeneration im Bestand von Montag prüfen | Eine Belegprüfung gegen falsche Tarifangaben |
| 8 Leben mit Freigabe | Claude legt Leistungsentscheidungen vor, der Mensch gibt frei oder lehnt ab | Eine geänderte Entscheidung braucht eine neue Freigabe |
| 9 Haftpflicht mit Eingriffsfenster | Antworten gehen nach 24 Stunden von selbst raus, wenn niemand eingreift | Die Vorsortierung neuer Mails nach Sparte |
| 10 Vor dem Vorstand | Eine Präsentation nur mit gezählten Zahlen | Eine eigene Kennzahl und eigene Folien |

Senden, Freigeben, Ablehnen, neue Mails abrufen und die Übungsuhr vorspulen kann nur der Mensch in der
Kommandozentrale: Claude hat dafür keine Werkzeuge. „Senden“ legt die Antwort als Datei im Ordner `postausgang` ab;
es geht nichts ins Netz.

## Aufbau des Repos

| Ordner/Datei | Inhalt |
| --- | --- |
| `tag1/` | Montag: Leitfaden, Drills 0 bis 5, Datensatz, Notizbuch, Präsentationsvorlage, Zwischenstände, Folien |
| `CLAUDE.md` | Dienstag: Leitfaden für Claude als Tutor |
| `docs/DRILL_CARDS.md` | Dienstag: die fünf Drills mit Gesprächsfaden, Bauauftrag und Szenarien |
| `docs/` | Agenda, Runbook, gemeinsame Runden, Installation, IT, Datenmodell |
| `pfefferminzia.py`, `pfefferminzia_sys/`, `web/` | Die Kommandozentrale (Python-Standardbibliothek, SQLite, ohne Build) |
| `data/` | Die Übungsmails und Akten des Dienstags |
| `vorstand.md` | Die Präsentation für den Vorstand (Drill 10) |
| `wissen/` | Texte, die die Teilnehmenden ihrem Agenten als Wissen mitgeben (anfangs leer) |
| `tests/`, `scripts/akzeptanz.py` | Prüfszenarien und die Abnahme je Drill |
| `lehrer/` | Referenzlösungen und Probelauf-Werkzeug (nur Lehrende) |
| `folien/` | Folien für den Dienstag |
| `check.py` | Systemcheck für die Geräte |
| `MEINE_ERWEITERUNGEN.md` | Steckbriefe eigener Erweiterungen der Teilnehmenden |

## Für Lehrende und Entwickelnde

```
python check.py                              # ist dieses Gerät bereit?
python pfefferminzia.py start                # einrichten und die Kommandozentrale öffnen
python pfefferminzia.py status               # Stand anzeigen
python -m unittest discover -s tests         # Prüfszenarien des Gerüsts
python -m unittest discover -s lehrer        # Referenzlösungen gegen die Abnahme
python scripts/akzeptanz.py 6                # Abnahme eines Bauauftrags (6 bis 10)
python lehrer/referenz_anwenden.py . --nur 7 # Referenzlösung eines Drills einspielen (verändert Code!)
python pfefferminzia.py reset --yes          # To-dos, Entwürfe, Postausgang und Protokoll leeren
```

Ablauf, Rettungswege und Moderation stehen in [docs/WORKSHOP_RUNBOOK.md](docs/WORKSHOP_RUNBOOK.md), der Aufbau des
Systems in [docs/DATENMODELL.md](docs/DATENMODELL.md).

## Lizenz und Herkunft

Programm und Kursmaterial: MIT ([LICENSE](LICENSE)). Der synthetische Datensatz und die Dokumente unter `tag1/data`
und `tag1/docs`: CC BY 4.0, „Pfefferminzia – synthetischer Lehr-Datensatz, Falk Uebernickel“
([tag1/LICENSE-DATA.md](tag1/LICENSE-DATA.md)). Die Bibliotheken der Präsentationsvorlage von Tag 1 tragen ihre
eigenen Lizenzen (`tag1/praesentation/lib/README.md`).

Pfefferminzia ist ein frei erfundenes Unternehmen für Lehrzwecke. Alle Personen, Firmen, Verträge, Schäden und
Nachrichten sind erzeugt; Ähnlichkeiten mit echten Personen oder Unternehmen sind unbeabsichtigt. Rechtliche Aussagen
sind vereinfacht und ersetzen keine Rechtsberatung.
