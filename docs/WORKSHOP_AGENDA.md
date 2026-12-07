# Workshop-Agenda: Pfefferminzia

Drei Tage für Führungskräfte aus Versicherungen ohne Programmiererfahrung: zwei Übungstage am fiktiven Versicherer
**Pfefferminzia Versicherungen AG** (Material in diesem Repository) und ein Tag mit eigenen Fällen. Alle Übungen verwenden ausschließlich erfundene Daten. Echte Kunden-, Vertrags-, Schaden-,
Gesundheits- oder E-Mail-Daten gehören nicht hinein.

| Tag | Thema | Leitung | Leitfrage | Ergebnis |
| --- | --- | --- | --- | --- |
| Montag (Tag 1, Drills 0 bis 5) | Mit Claude arbeiten: AI Augmentation | Falk Uebernickel | Wie hilft KI Menschen, einen geerbten, zersplitterten Bestand zu verstehen und zu bearbeiten? | Auswertungen zum Bestand, eine Kundenakte, ein eigener Skill für das Underwriting, ein Notizbuch, eine Management-Präsentation |
| Dienstag (Tag 2, Drills 6 bis 10) | Ein agentisches System bauen: Automation | Johannes Hötter | Wie baue ich ein System, in dem ein Agent vorbereitet, und wo darf er selbst handeln? | Eigene Kommandozentrale mit fünf selbst gebauten Kontrollen und eine Präsentation für den Vorstand |
| Mittwoch (Tag 3) | Vom System in die eigene Firma: eigener Fall | Johannes Hötter, Falk Uebernickel | Wo lassen sich die Muster verantwortbar im eigenen Haus einsetzen? | Ein eigener Fall mit Zielbild und nächstem Schritt (ohne Material in diesem Repository) |

Beide Tage arbeiten mit **demselben Bestand** (Kundinnen, Verträge, Tarifblätter unter `tag1/data`). Der Montag fragt:
Was steht in den Daten? Der Dienstag fragt: Was darf ein Agent damit tun?

## Montag: Augmentation (Ordner `tag1`)

Material, Leitfaden und Drill-Karten liegen in `tag1/` (Einstieg: `tag1/START.md`, Drills: `tag1/drills/`). Die
Teilnehmenden öffnen die Claude-App im Ordner `tag1`.

| Drill | Titel | Zeitbox |
| --- | --- | --- |
| 0 | Arbeitsumgebung | 30 Minuten |
| 1 | Bestand verstehen | 75 Minuten |
| 2 | Die Kundenakte | 60 Minuten |
| 3 | Underwriting mit Assistenz | 60 Minuten |
| 4 | Das Notizbuch des Managers | 70 Minuten |
| 5 | Management-Präsentation | 60 Minuten |

Die Anleitungen je Drill liegen in `tag1/drills/`, Zwischenstände zum Einsteigen in `tag1/checkpoints/`, die Folien in
`tag1/folien/`; Näheres steht in `tag1/README.md`.

## Dienstag: Automation (Hauptordner, Kommandozentrale)

Die Teilnehmenden öffnen eine neue Code-Sitzung im Hauptordner `pfefferminzia`. Jeder Drill folgt demselben
Bogen: Claude bereitet vor, der Mensch prüft und entscheidet, beide bauen eine kleine Kontrolle, der Mensch belegt die
Wirkung in der Kommandozentrale.

| Zeit | Programmpunkt | Inhalt und Ergebnis |
| --- | --- | --- |
| 08:30–09:45 | **Input: Vom Assistenten zum Agenten** | Live-Beispiele, Bauen mit Claude, Werkzeuge als Grenze, die zwei Kontrollmuster (Pflichtfreigabe und Eingriffsfenster). |
| 10:00–11:00 | **Drill 6 · Die Kommandozentrale** | Claude holt und startet die Software. Die Leitung fragt per Mail, was ihr lernen wollt: Ihr sagt, was ihr antworten wollt, Claude bereitet die Antwort vor, ihr ändert. Bau: Das To-do hakt sich beim Senden ab. Der Mensch sendet selbst. |
| 11:15–12:15 | **Drill 7 · Leben mit Bestand** | Der Bestand von Montag kommt dazu. Kundin, Vertrag und Tarifgeneration selbst bestätigen, Entwurf mit Beleg ändern. Bau: Belegprüfung gegen eine falsche Tarifgeneration, dann austricksen. |
| 12:15–13:15 | Mittagspause | |
| 13:15–14:15 | **Drill 8 · Leben mit Freigabe** | Claude bereitet zwei Leistungsfälle komplett vor. Eine Entscheidung freigeben (versiegelter Beleg), eine begründet ablehnen. Bau: Eine geänderte Entscheidung braucht eine neue Freigabe. |
| 14:30–15:30 | **Drill 9 · Haftpflicht mit Eingriffsfenster** | Mails kommen unsortiert. Bau: Vorsortierung nach Sparte (Stichwörter oder KI). Dann drei Antworten im 24-Stunden-Fenster: eine laufen lassen, eine ändern, eine stoppen, Uhr vorspulen. |
| 15:45–16:30 | **Drill 10 · Vor dem Vorstand (45 Minuten)** | Eigene Kennzahl einbauen, Präsentation mit gezählten Zahlen, Empfehlung und Grenze der Aussage. Vorführen. |
| 16:45–18:00 | **Whiteboard: Wo darf der Agent handeln?** | Ohne Rechner: Pflichtfreigabe und Eingriffsfenster vergleichen, auf das eigene Haus übertragen (Moderation im Runbook). |

Zwischen den Drills liegen 15 Minuten Puffer. Wird ein Drill früh fertig, gibt es eine gemeinsame Runde
(`RESERVE_RUNDEN.md`); wer allein schneller ist, baut die eigene Kommandozentrale aus (Abschnitt „Ausbauen“ in den
Drill-Karten).

## Der rote Faden des Dienstags: sechs Bausteine

Jedes agentische System besteht aus sechs Bausteinen. Jeder Drill rückt einige in den Fokus.

| Baustein | Frage | Im Fokus in |
| --- | --- | --- |
| Eingänge | Woher kommen die Fälle? | Drill 6 |
| Wissen | Was darf der Agent nachschlagen? | Drill 7 |
| Werkzeuge | Was darf der Agent tun? Was fehlt, kann er nicht. | Drill 6 |
| Kontrollen | Wo prüft eine Regel, wo entscheidet ein Mensch? | Drill 7, 8, 9 |
| Oberfläche | Was sieht und tut der Mensch? | Drill 6, 8, 10 |
| Protokoll | Was wird festgehalten, damit man es belegen kann? | Drill 9, 10 |

## Was die Teilnehmenden nach dem Dienstag können

- Einem Agenten einen Auftrag mit Absicht, Grenze und Prüfung geben.
- Erklären, warum ein fehlendes Werkzeug die stärkste Kontrolle ist.
- Eine Fachregel so festlegen, dass sie prüfbar wird, mit Beispielen und Gegenbeispielen.
- Pflichtfreigabe und Eingriffsfenster für einen Ablauf im eigenen Haus abwägen.
- Zahlen von Behauptungen trennen: Was hat das System gezählt, was nicht?

## Wie die Tage zusammenhängen

- **Mittwoch:** Die Teilnehmenden übertragen die Muster beider Tage auf einen eigenen Fall. Der Ablauf steht auf der
  Programm-Folie in `tag1/folien/` („Einstieg“); als Vorlage dient der Steckbrief in `MEINE_ERWEITERUNGEN.md`.
- **Derselbe Ordner:** Am Montag holt Claude das Repository in den Benutzerordner; am Dienstag ist es schon da.
- **Derselbe Bestand:** Die Kundin, deren Verträge am Montag in der Auswertung auftauchen, schreibt am Dienstag eine
  Mail. Die Kommandozentrale liest die Dateien von Montag, ändert sie aber nie.
- **Derselbe Stil:** Claude führt im Gespräch, in kleinen Schritten, und die Person entscheidet. Die Leitfäden
  (`tag1/CLAUDE.md` und `CLAUDE.md`) sind getrennt, damit jeder Tag seine eigenen Regeln hat.
