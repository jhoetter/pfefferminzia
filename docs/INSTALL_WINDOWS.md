# Installation auf Windows

Diese Anleitung bringt dein Gerät in etwa **20 Minuten** an den Start. Du
brauchst **keine Administratorrechte** und **kein Vorwissen**. Nach jedem
Schritt steht, woran du erkennst, dass es geklappt hat. Klappt etwas nicht:
Ganz unten steht die Fehlerbehebung, und die Kursleitung hilft dir am
Workshop-Tag.

Du brauchst vier Dinge: **Python**, **Git**, die **Claude-App** und **unseren
Ordner** `pfefferminzia`. Mehr wird nicht installiert: kein pip, kein
uv, kein Node, kein npm. Alle Daten im Workshop sind erfunden, auch die
Pfefferminzia Versicherungen AG selbst.

**Im Workshop arbeitest du nur in der Claude-App, ohne Terminal.** Nur für
diese Einrichtung tippst du ein paar Befehle in ein Terminal. Hat die IT dein
Gerät schon vorbereitet (Python, Git und die Claude-App sind installiert),
brauchst du nur noch Schritt 3 (anmelden) und Schritt 6 (der erste Start).

> Die Download-Seiten ändern sich. Wir nennen deshalb nur die Seiten, nicht
> die genauen Dateinamen. Sieht ein Fenster anders aus als hier beschrieben:
> Nimm die Standardwerte und frag die Kursleitung.

## Was du an welchem Tag brauchst

| | Montag (Tag 1, Drills 0 bis 5) | Dienstag (Tag 2, Drills 6 bis 10) |
| --- | --- | --- |
| Programme | Claude-App, Git, Python | dieselben |
| Ordner für die Sitzung in Claude | `tag1` (liegt im Ordner `pfefferminzia`) | `pfefferminzia` selbst |
| Kommandozentrale | nein | ja, eine Seite im Browser auf deinem eigenen Gerät |
| Browser | Chrome oder Edge (damit erzeugt Claude in Drill 5 ein PDF; ohne geht es von Hand über „Drucken“) | ein aktueller Browser |
| Optional | das Notizprogramm Obsidian; es geht auch ohne (siehe `tag1/START.md`) | nichts |

Die Installation ist für beide Tage dieselbe. Du machst sie nur einmal.

## Vorweg: das Terminal öffnen

Ein „Terminal“ ist ein Fenster, in das du Befehle tippst.

1. Drücke die **Windows-Taste**.
2. Tippe **Eingabeaufforderung** (oder **PowerShell**).
3. Drücke **Enter**.

**So erkennst du, dass es geklappt hat:** Ein schwarzes oder blaues Fenster
öffnet sich. Davor steht etwas wie `C:\Users\dein-name>`.

Befehle tippst du dort ein und bestätigst sie mit **Enter**. Du kannst sie auch
aus dieser Anleitung kopieren und mit Rechtsklick einfügen.

---

## Schritt 1: Python installieren

Der Workshop läuft mit jedem Python ab Version 3.9. Ist auf deinem Gerät schon
eines da (`python --version` im Terminal zeigt 3.9 oder höher), geh weiter zu
Schritt 2. Wenn du neu installierst, nimm **Python 3.12**.

1. Öffne im Browser **python.org/downloads**.
2. Lade **Python 3.12** (nicht 3.13: es prüft Zertifikate strenger und macht
   hinter einer Firmen-Prüfung eher Probleme) als **„Windows installer (64-bit)“**
   herunter. (Auf der Seite „Download Python“ siehst du oft nur die neueste
   Version. Geh dann auf **python.org/downloads/windows** und wähle dort die
   Version 3.12.)
3. Starte die heruntergeladene Datei.
4. Im ersten Fenster:
   - Setze das Häkchen **„Add python.exe to PATH“** (unten im Fenster).
   - Lass das Häkchen **„Use admin privileges when installing py.exe“** bzw.
     **„Install launcher for all users“** **AUS**. So braucht die Installation
     keine Administratorrechte.
5. Klicke auf **„Install Now“** (nicht „Customize“).
6. Wenn „Setup was successful“ erscheint: **Close**.

**So erkennst du, dass es geklappt hat:** **Beende die Claude-App und öffne sie
neu**, falls sie schon lief (sie kennt neu installierte Programme erst nach dem
Neustart). Öffne außerdem ein **neues** Terminal (ein altes kennt Python noch
nicht) und tippe:

```
python --version
```

Es erscheint `Python 3.12.x`.

- Öffnet sich stattdessen der **Microsoft Store**: siehe Fehlerbehebung
  „python öffnet den Store“.
- Fragt der Installer nach einem **Administrator-Kennwort**: Abbrechen und der
  Kursleitung Bescheid sagen. Die IT kann Python vorab installieren.

*Alternative, falls Schritt 1 nicht klappt:* Im **Microsoft Store** nach
**„Python 3.12“** suchen und installieren (braucht keinen Administrator).

Zusatzpakete brauchst du nicht: Es ist kein pip install nötig, der Workshop
kommt mit dem aus, was Python mitbringt.

## Schritt 2: Git installieren

Git holt unseren Ordner auf dein Gerät, und die Claude-App braucht es auf
Windows. Am Dienstag speichert Claude damit außerdem deinen Stand.

1. Öffne im Browser **git-scm.com/download/win**.
2. Lade den **„64-bit Git for Windows Setup“** herunter (der erste Link).
3. Starte die Datei.
   Fragt Windows nach einem Administrator-Kennwort, **klicke „Abbrechen“**: Git
   lässt sich auch **nur für dich** installieren. Starte die Datei dann noch
   einmal, am besten direkt aus dem Download-Ordner per Doppelklick, ohne
   „Als Administrator ausführen“.
4. Klicke dich durch die Fenster mit **„Next“**. **Alle Standardeinstellungen
   sind richtig.** Nur eine Frage ist wichtig:
   **„Choosing the default editor used by Git“**: Wähle
   **„Use Notepad as Git's default editor“**. (Der Standard-Editor „Vim“ ist
   für Einsteiger verwirrend.)
   Hinter einer **Firmen-Prüfung des Datenverkehrs (TLS-Inspektion)** wähle bei
   **„Choosing the HTTPS transport backend“** die Option **„Use the native
   Windows Secure Channel library“**, sonst vertraut Git dem Firmenzertifikat nicht.
5. Am Ende: **„Install“**, dann **„Finish“**. Danach die Claude-App beenden und
   neu öffnen, falls sie schon lief.

**So erkennst du, dass es geklappt hat:** Öffne ein **neues** Terminal und tippe:

```
git --version
```

Es erscheint `git version 2.xx.x.windows.x`.

## Schritt 3: Claude-App installieren und anmelden

1. Öffne im Browser **claude.ai/download** und lade die App für **Windows** herunter.
2. Starte die Datei und folge den Fenstern. Fragt die Installation nach einem
   Administrator-Kennwort: Abbrechen und der Kursleitung Bescheid sagen.
3. Öffne die **Claude-App** und melde dich an. Die Anmeldung geht meist so:
   Du gibst deine E-Mail-Adresse ein, und Claude schickt dir einen **Code oder
   Link per Mail**. Kommst du auf dem Workshop-Gerät nicht an dieses Postfach
   (zum Beispiel auf einem Leihgerät), schau auf deinem **Handy** nach.
4. Du brauchst ein Konto mit **Claude Pro oder höher** (siehe
   [VOR_DEM_WORKSHOP.md](VOR_DEM_WORKSHOP.md)).

**So erkennst du, dass es geklappt hat:** In der App siehst du oben den Reiter
**„Code“**, und du bist mit deinem Namen angemeldet.

## Schritt 4: Unseren Ordner holen (klonen)

Im Kurs holt Claude den Ordner für dich: Das ist der erste Schritt am Montag
(siehe Schritt 6). Du kannst ihn auch jetzt schon selbst holen, zum Beispiel
um dein Gerät vorab mit dem Systemcheck aus Schritt 5 zu prüfen. Liegt der
Ordner am Montag schon da, lässt du im Kurs den Satz zum Klonen weg und
öffnest gleich den Ordner `tag1`.

Wichtig ist, **wo** der Ordner liegt: direkt in deinem **Benutzerordner**
(`C:\Users\dein-name\pfefferminzia`), **nicht** auf dem Schreibtisch,
nicht in Dokumenten und nicht in OneDrive. Diese Ordner werden oft umgeleitet
und machen Probleme.

1. Öffne ein **neues** Terminal. Es startet schon in deinem Benutzerordner
   (`C:\Users\dein-name`).
2. Tippe:

```
git clone https://github.com/jhoetter/pfefferminzia
```

3. Danach:

```
cd pfefferminzia
```

**So erkennst du, dass es geklappt hat:** Der Befehl endet ohne rote
Fehlermeldung, und vor dem Cursor steht jetzt
`C:\Users\dein-name\pfefferminzia>`. Der Ordner ist rund 30 MB groß;
das Herunterladen dauert je nach WLAN einen Moment.

- Fragt GitHub nach **Benutzername und Passwort**: Fenster schließen und den
  **ZIP-Weg** unten nehmen. Du brauchst kein GitHub-Konto.
- Kommt eine rote Fehlermeldung: siehe Fehlerbehebung.

### Alternative: ZIP-Weg (wenn Klonen nicht geht)

Ist GitHub gesperrt oder fehlt Git noch, kommst du auch mit einer ZIP-Datei an
den Ordner:

1. Die Kursleitung gibt dir die Datei **pfefferminzia.zip** (per
   Stick oder Link, siehe [OFFLINE_PAKET.md](OFFLINE_PAKET.md)). Auch von GitHub
   geht es: Seite `github.com/jhoetter/pfefferminzia` → grüner Knopf
   **„Code“** → **„Download ZIP“**.
2. Lege die ZIP-Datei in deinen Benutzerordner `C:\Users\dein-name`.
3. **Rechtsklick auf die Datei → „Alle extrahieren …“**, Ziel
   `C:\Users\dein-name`, **„Extrahieren“**.
4. Heißt der entstandene Ordner anders (von GitHub oft
   `pfefferminzia-main`), benenne ihn in **`pfefferminzia`** um.
5. Öffne den Ordner. **Der richtige Ordner ist der, in dem direkt die Datei
   `check.py` und der Ordner `tag1` liegen.** Manchmal liegt er einen Ordner
   tiefer (doppelt verschachtelt): Dann zieh den inneren Ordner nach oben.
6. Öffne ein Terminal und tippe `cd pfefferminzia`.

Git solltest du trotzdem installieren, sobald es geht: Die Claude-App braucht
es auf Windows, und am Dienstag speichert Claude damit deinen Stand.

## Schritt 5: Den Systemcheck laufen lassen

Im Terminal, im Ordner `pfefferminzia`:

```
python check.py
```

Der Check prüft Python, Git, den Ablageort des Ordners, Schreibrechte, Umlaute,
den lokalen Port der Kommandozentrale und das Internet (GitHub, Claude,
python.org, git-scm.com). Jede Zeile beginnt mit **OK**, **ACHTUNG** oder
**FEHLER**. Zeilen mit `--` wurden übersprungen.

- **Alles OK:** Super, weiter zu Schritt 6.
- **ACHTUNG:** meist kein Hindernis. Lies die Zeile „Was tun?“ darunter.
  Ein Hinweis zu OneDrive oder zum Schreibtisch heißt: Ordner verschieben
  (siehe Schritt 4).
- **FEHLER:** Lies die Zeile „Was tun?“. Löse sie, wenn du kannst, und sag
  sonst der Kursleitung Bescheid. Ganz am Ende steht unter **„Support-Code“**
  eine Zeile aus Buchstaben und Zeichen: Lies sie vor oder tipp sie ab, dann
  sieht die Kursleitung sofort, was auf deinem Gerät nicht passt.
- **`--` bei „Verbindung zu Claude (.mcp.json)“:** Das ist vor dem ersten Start
  der Kommandozentrale normal. Die Verbindung richtet Claude am Dienstag ein.

Zeigt `python` einen Fehler, probiere `py check.py`.

**So erkennst du, dass es geklappt hat:** Am Ende steht „Alles grün“ oder
„Fast alles gut“, und es gibt **keine** Zeile mit FEHLER.

## Schritt 6: Der erste Start im Workshop

Ab hier brauchst du kein Terminal mehr. Du schreibst Claude einen Satz, den
Rest macht Claude.

### Montag (Tag 1): Sitzung im Ordner `tag1`

Der ganze Einstieg steht in `tag1/START.md`. In Kürze:

1. Öffne die **Claude-App** und wähle den Reiter **„Code“**.
2. **Liegt der Ordner noch nicht auf deinem Gerät:** Starte eine neue Sitzung
   in deinem Benutzerordner und schreibe:

> Klone https://github.com/jhoetter/pfefferminzia in den Ordner pfefferminzia in meinem Benutzerordner und öffne den Ordner tag1.

3. Starte eine **neue Sitzung** und wähle als Ordner genau **`tag1`**, nicht
   `pfefferminzia` darüber. Fragt die App, ob du dem Ordner vertraust:
   **Ja**.
4. Schreibe: „Ich möchte mit Drill 0 weitermachen.“

**So erkennst du, dass es geklappt hat:** Claude begrüßt dich in Drill 0 und
kennt den Datensatz der Pfefferminzia. Eine Kommandozentrale gibt es am Montag
noch nicht.

### Dienstag (Tag 2): die Kommandozentrale

1. Öffne die **Claude-App** und wähle den Reiter **„Code“**.
2. Starte eine **neue Sitzung** und wähle als Ordner **`pfefferminzia`**
   in deinem Benutzerordner (diesmal nicht `tag1`). **Entferne vor der ersten
   Nachricht das Häkchen „Worktree“** unter dem Eingabefeld und stelle den
   Modus neben dem Senden-Knopf auf **„Auto“**.
3. Schreibe in das Eingabefeld:

> Hol den neuesten Stand und starte die Kommandozentrale. Ich bin in Drill 6.

Im Modus „Auto“ fragt Claude nicht um Erlaubnis. Fragt Claude doch einmal, ob es
den neuesten Stand holen darf: **Erlauben**.

Claude richtet alles ein und öffnet die Kommandozentrale im Browser
(`http://127.0.0.1:3006`). Fragt die App, ob du dem **Ordner** vertraust:
**Ja**. Fragt sie, ob die Werkzeuge von **„pfefferminzia“** verwendet werden
dürfen: **Ja**.

Beim allerersten Start bittet dich Claude einmal um eine **neue Sitzung im
selben Ordner** (wieder ohne das Häkchen „Worktree“). Dort schreibst du
„weiter mit Drill 6“. Das ist erwartet: Erst dann sind Claudes Werkzeuge
verbunden.

*Wenn der Ordner am Dienstag noch fehlt* (du warst am Montag nicht dabei):
Starte die Sitzung in deinem Benutzerordner und schreibe:

> Klone https://github.com/jhoetter/pfefferminzia in den Ordner pfefferminzia in meinem Benutzerordner und starte die Kommandozentrale. Ich bin in Drill 6.

**So erkennst du, dass es geklappt hat:** Du siehst die Kommandozentrale mit
dem Eingang, im Browser oder rechts in der Claude-App. Echte E-Mails gibt es
nicht: Alle Mails darin sind Übungsmails, und nichts geht ins Netz.

---

## Fehlerbehebung

**`python` öffnet den Microsoft Store.**
Windows hat einen „Platzhalter“ für Python. Schließe den Store. Dann entweder
Schritt 1 wiederholen (mit dem Häkchen „Add python.exe to PATH“) oder `py`
statt `python` benutzen (`py check.py`). Ganz sicher geht es so:
**Windows-Taste → „App-Ausführungsaliase“** tippen → die Schalter bei
**„python.exe“** und **„python3.exe“** auf **Aus** stellen.

**`git` oder `python` wird „nicht erkannt“, obwohl ich es installiert habe.**
Du hast noch das **alte** Terminal. Schließe es und öffne ein **neues**.
Hilft das nicht: Gerät einmal neu starten.

**Der Installer fragt nach einem Administrator-Kennwort.**
Abbrechen. Python und Git gehen auch nur für dich. Fragt es trotzdem: Sag der
Kursleitung Bescheid, die IT kann beides vorab installieren.

**Windows meldet „Der Computer wurde durch Windows geschützt“ (SmartScreen).**
Klicke **„Weitere Informationen“** und dann **„Trotzdem ausführen“**. Fehlt
dieser Knopf, ist es durch die IT gesperrt: Sag der Kursleitung Bescheid.

**„Die Ausführung von Skripts ist auf diesem System deaktiviert“ (PowerShell).**
Öffne stattdessen die **Eingabeaufforderung** (Windows-Taste, „Eingabeaufforderung“
tippen). Dort tritt der Fehler nicht auf.

**`git clone` meldet einen Netzwerk- oder Zertifikatsfehler / GitHub nicht erreichbar.**
Das WLAN verlangt vielleicht eine Anmeldung: Öffne einen Browser, rufe
irgendeine Seite auf und melde dich im WLAN an. Geht es dann immer noch
nicht: **ZIP-Weg** (Schritt 4).

**`python check.py` zeigt bei „Internet“ ACHTUNG oder FEHLER.**
Gleiche Ursache wie oben: erst im Browser im WLAN anmelden, dann den Check
wiederholen. Bleibt es dabei: Support-Code notieren und der Kursleitung
Bescheid sagen. Entscheidend ist, dass Claude in der App antwortet. Ist nur
GitHub gesperrt, hilft der ZIP-Weg.

**Der Check meldet „Port 3006 ist von einem anderen Programm belegt“.**
Kein Problem: Die Kommandozentrale sucht sich automatisch einen freien Port
und öffnet sich dann unter der passenden Adresse. Öffnet sich kein Browser,
frag Claude nach der Adresse.

**Ein Sicherheitsprogramm blockiert Python oder die Kommandozentrale.**
Sag der Kursleitung Bescheid und nenne die Meldung. Mach nichts Eigenes an den
Sicherheitseinstellungen.

**Im Browser öffnet sich nichts.**
Öffne selbst einen Browser und tippe in die Adresszeile `127.0.0.1:3006`.

**Claude sagt, die Sitzung läuft in einer Nebenkopie (Worktree).**
Öffne eine neue Code-Sitzung im Ordner `pfefferminzia` und entferne
**vor der ersten Nachricht** das Häkchen „Worktree“ unter dem Eingabefeld.

**Claude sagt am Dienstag, ihm fehlen die Werkzeuge.**
Beim allerersten Start ist das normal. Öffne eine neue Code-Sitzung im selben
Ordner (ohne „Worktree“), bestätige die Rückfragen mit **Ja** und schreibe
„weiter mit Drill 6“.

**Claude kennt am Montag den Datensatz nicht.**
Schau in der App nach, welcher Ordner gewählt ist. Am Montag muss es genau
`tag1` sein, am Dienstag `pfefferminzia`. Neue Sitzung, richtigen
Ordner wählen, Frage wiederholen.

**Gar nichts geht.**
Setz dich zu einer Nachbarin oder einem Nachbarn („Buddy-Modus“): Zu zweit an
einem Gerät kommt ihr genauso durch den Workshop. Die Kursleitung kümmert sich
in der Pause um dein Gerät.
