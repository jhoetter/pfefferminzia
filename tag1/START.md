# Einstieg für Teilnehmende – Tag 1 «AI Augmentation»

Willkommen bei Pfefferminzia, einem frei erfundenen Versicherer, an dem du Arbeiten mit KI-Unterstützung übst. Alles hier ist synthetisch: Personen, Firmen, Verträge, Schäden, Zahlen. Du kannst nichts kaputt machen.

## In der Claude-App (so arbeiten wir im Kurs)

Du arbeitest im Kurs nur in der Claude-App, im Reiter «Code». Ein Terminal brauchst du nicht, ein GitHub-Konto auch nicht.

1. **App einstellen:** Claude-App öffnen, Reiter «Code», Modell Sonnet, Modus neben dem Senden-Knopf «Auto». Dann fragt Claude im Ordner `tag1` nicht um Erlaubnis.
2. **Arbeitsstand holen:** im Reiter «Code» eine neue Sitzung in deinem Benutzerordner beginnen (Windows: `C:\Users\<dein Name>`, nicht OneDrive, nicht Desktop) und schreiben: «Klone https://github.com/jhoetter/pfefferminzia in den Ordner pfefferminzia in meinem Benutzerordner und öffne den Ordner tag1.» Claude holt den Arbeitsstand mit dem Programm Git; die Vertrauensfrage der App und die Erlaubnis für den Befehl bestätigst du. Du lädst nur herunter und arbeitest danach lokal auf deinem Rechner; nichts wird hochgeladen.
3. **Ordner öffnen:** neue Sitzung im Reiter «Code» und genau den Ordner `tag1` wählen, nicht `pfefferminzia` darüber. Fragt die App, ob du dem Ordner vertraust: Ja.
4. **Claude kennt den Ordner:** Claude liest die Datei `CLAUDE.md` und kennt damit den Datensatz. Braucht Claude für eine Auswertung Python, prüft es selbst, was auf deinem Rechner da ist; du installierst nichts.
5. **Erste Frage stellen**, zum Beispiel: «Erkläre mir, was in diesem Datensatz steckt, und zeige mir die fünf grössten Tabellen.»
6. **Mit einem Drill beginnen:** «Ich möchte mit Drill 0 weitermachen.» Claude zeigt dir Rolle, Ziel und den ersten Schritt.

## Die Tage des Kurses

Tag 1 (Montag, Falk Uebernickel, Drills 0 bis 5) findet in diesem Ordner statt. Tag 2 (Dienstag, Johannes Hötter, Drills 6 bis 10) arbeitet im Ordner darüber mit der Kommandozentrale und lädt dort «den Bestand von gestern»: die Daten, mit denen du heute arbeitest. Am Mittwoch überträgst du beides auf einen eigenen Fall aus deinem Haus; dafür braucht es kein weiteres Material.

## Die Geschichte in einem Absatz

Die Pfefferminz Versicherung, 1924 in Olten gegründet, hat am 1. Januar 2025 das Berliner KI-Start-up Minzia übernommen. Seither heisst die Gruppe Pfefferminzia. Sie verkauft Haftpflicht- und Lebensversicherungen in der Schweiz und in Deutschland. Der Bestand kommt aus zwei Welten: den Host-Systemen HAPO und VERA aus Olten und der Cloud-Plattform MINT aus Berlin. Beide wurden 2025 zusammengeführt, mit allen Nebenwirkungen, die eine Fusion in den Daten hinterlässt. Stichtag der Daten ist der 31. Dezember 2025.

## Die Drills des Tages

| Drill | Thema | Du bist | Dein Ergebnis |
|---|---|---|---|
| 0 | Arbeitsumgebung | Tiago Almeida, Trainee Datenqualität | Notiz zur Kundenzahl |
| 1 | Bestand verstehen | Dr. Lena Mbatha-Keller, Chief Data & AI Officer | Cockpit mit dem Reiter «Bestand», Management-Summary |
| 2 | Die Kundenakte | Aylin Demirci, Teamleiterin Schaden Haftpflicht Deutschland | Reiter «Akte», Brief an den Kunden, Faktencheck |
| 3 | Underwriting mit Assistenz | Renato Bernasconi, Senior Underwriter | Entscheidungsvorlagen, Reiter «Underwriting», eigener Skill |
| 4 | Das Notizbuch des Managers | Aylin Demirci | Drei Vorbereitungsnotizen im Notizbuch |
| 5 | Management-Präsentation | Dr. Lena Mbatha-Keller | Präsentation für den Verwaltungsrat als HTML und PDF |

Die Anleitungen stehen in `drills/`. Du musst sie nicht öffnen: Sag Claude «Zeig mir den Prompt für Etappe 1» oder «Was ist mein nächster Schritt? Nur den ersten Hinweis.» Kommst du zu spät oder hängst du fest: «Ich möchte mit Drill 3 weitermachen.» Claude lädt dann einen Zwischenstand.

## Wo was liegt

| Ordner | Inhalt |
|---|---|
| `drills/` | Die Anleitungen zu den Drills 0 bis 5 |
| `data/curated/S/csv/` | Die bereinigten Tabellen: Partner, Verträge, Anträge, Deckungen, Organisation |
| `data/raw/S/` | Die Rohdaten der drei Systeme, so wie sie ein Migrationsprojekt vorfindet |
| `data/migration/S/` | Zuordnung zwischen Rohdaten und bereinigten Tabellen, Migrationslog |
| `data/reference/` | Codes und Stammdaten beider Sparten |
| `data/documents/S/personas/` | Die Fallakten der Kunden-Personas: Briefe, E-Mails, Notizen, Berichte |
| `data/documents/S/tarife/` | Tarifblätter je Tarifgeneration und Markt als Markdown und PDF |
| `docs/datensatz/` | Data Dictionary: was in welcher Tabelle steht |
| `docs/personas/` | Die Menschen hinter den Daten: Mitarbeitende und Kunden mit ihren Geschichten |
| `docs/unternehmen/` | Wer Pfefferminzia ist: Profil, Geschichte, Organisation, Systeme |
| `docs/regelwerke/` | Annahmerichtlinie Leben, Kompetenzordnung, Beschwerderichtlinie |
| `antragseingang/` | Drei neue Anträge für die Risikoprüfung Leben |
| `notizbuch/` | Das Notizbuch einer Teamleiterin als Obsidian-Vault (geht auch ohne Obsidian) |
| `praesentation/` | Auftrag der CEO, Vorlage und Regeln für die Management-Präsentation |
| `checkpoints/` | Zwischenstände zum Einsteigen nach einem Drill |
| `folien/` | Die Folien des Tages zum Nachlesen |
| `meine-ergebnisse/` | Deine eigenen Ergebnisse: Cockpit, Berichte, Schreiben, Präsentation (legt Claude beim ersten Ergebnis an) |

In `meine-ergebnisse/` entstehen dein Cockpit `cockpit.html` (eine Seite mit Reitern, die von Übung zu Übung wächst), Berichte und Schreiben sowie der Foliensatz `praesentation.html`. Notizen zum Notizbuch legt Claude unter `notizbuch/Vorbereitung/` ab.

Lösungen und Dozentenmaterial liegen nicht in diesem Ordner. Du findest hier den Datensatz, die Unterlagen des Unternehmens und das Kursmaterial, aber keine Musterlösungen.

## Ein paar Fragen zum Warmwerden

- Wie viele Kunden leben in der Schweiz, wie viele in Deutschland?
- Welche Verträge hat Simone Niederberger, und in welchen Systemen taucht sie auf?
- Warum haben so viele Verträge im Altsystem den Stornogrund ZZ?
- Welche Tarifgeneration der Lebensversicherung hat den höchsten Garantiezins, und wie viele Verträge gehören dazu?

## Notizbuch ohne Obsidian

Ist Obsidian nicht installiert, sag Claude: «Zeig mir das Notizbuch im Browser.» Claude erzeugt dann eine Seite, auf der du durch die Notizen klicken kannst.

## Für Fortgeschrittene: im Terminal

Im Kurs nicht nötig. Wer lieber im Terminal arbeitet:

```bash
git clone https://github.com/jhoetter/pfefferminzia
cd pfefferminzia/tag1
claude
```

## Hinweis

Pfefferminzia ist ein frei erfundenes Unternehmen für Lehrzwecke. Ähnlichkeiten mit real existierenden Personen, Unternehmen oder Marken, insbesondere mit gleichnamigen Medien oder Dienstleistern, sind unbeabsichtigt. Rechtliche Aussagen sind vereinfacht und ersetzen keine Rechtsberatung.
