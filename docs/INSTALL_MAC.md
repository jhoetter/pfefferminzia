# Installation auf dem Mac

Diese Anleitung bringt deinen Mac in etwa **20 Minuten** an den Start
(plus Wartezeit beim Herunterladen). Du brauchst kein Vorwissen. Nach jedem
Schritt steht, woran du erkennst, dass es geklappt hat. Alle Daten im Workshop
sind erfunden, auch die Pfefferminzia Versicherungen AG selbst.

Du brauchst: **Git**, **Python 3**, die **Claude-App** und **unseren Ordner**
`pfefferminzia`. Die „Befehlszeilentools“ von Apple bringen Git **und**
Python 3 in einem Rutsch mit. Das reicht für uns. Mehr wird nicht installiert:
kein pip, kein uv, kein Node, kein npm.

**Im Workshop arbeitest du nur in der Claude-App, ohne Terminal.** Nur für
diese Einrichtung tippst du ein paar Befehle in ein Terminal. Hat die IT deinen
Mac schon vorbereitet (Git, Python und die Claude-App sind installiert),
brauchst du nur noch Schritt 2 (anmelden) und Schritt 5 (der erste Start).

> **Gastkonto auf dem Mac:** Ist dein Konto das eingebaute macOS-**„Gast“**-Konto,
> werden beim Abmelden **alle Dateien gelöscht**. Melde dich deshalb zwischen
> Montag und Dienstag nicht ab, oder sag der Kursleitung vorher Bescheid: Sonst
> sind dein Ordner vom Montag und deine Anmeldung in Claude am Dienstag weg.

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

1. Drücke **Cmd + Leertaste** (Spotlight).
2. Tippe **Terminal** und drücke **Enter**.

**So erkennst du, dass es geklappt hat:** Ein Fenster mit einer Textzeile
öffnet sich. Befehle tippst du dort ein und bestätigst mit **Enter**.

---

## Schritt 1: Git und Python (Befehlszeilentools)

Tippe im Terminal:

```
git --version
```

- Erscheint `git version 2.xx …`: Die Tools sind schon da. Weiter zu Schritt 2.
- Erscheint ein Fenster, das die **„Befehlszeilen-Entwicklertools“** (englisch
  „Command Line Developer Tools“) installieren möchte: Klicke
  **„Installieren“**, stimme den Bedingungen zu und warte. Das dauert je nach
  WLAN **5 bis 20 Minuten**. Das Fenster zeigt einen Fortschrittsbalken.
  Es verlangt in der Regel ein **Administrator-Kennwort**. Hast du das nicht
  (Gastkonto), **geht es hier nicht weiter: Git und Python kommen mit diesen
  Tools, die IT muss sie vorab installieren** (siehe
  [IT_CHECKLISTE.md](IT_CHECKLISTE.md)). Sag dann der Kursleitung Bescheid.

**So erkennst du, dass es geklappt hat:** Nach der Installation:

```
git --version
python3 --version
```

Beide zeigen eine Version. `python3` zeigt meist **Python 3.9.x**: Das ist
genug für uns (nötig ist 3.9 oder neuer).

Wir empfehlen genau dieses Python der Befehlszeilentools. Ein Python von
python.org brauchen wir nicht: Es verlangt zusätzlich einmal die Datei
**„Install Certificates.command“**, und die lädt ein Zusatzpaket aus dem
Internet, was in manchen Netzen gesperrt ist. Zusatzpakete brauchst du ohnehin
nicht: Es ist kein pip install nötig.

## Schritt 2: Claude-App installieren und anmelden

1. Öffne im Browser **claude.ai/download** und lade die App für **Mac** herunter.
2. Öffne die heruntergeladene Datei (`.dmg`) und **ziehe Claude in den Ordner
   „Programme“**.
3. Öffne Claude aus „Programme“. macOS fragt beim ersten Start:
   **„Claude ist eine aus dem Internet geladene App. Möchtest du sie öffnen?“**
   Klicke **„Öffnen“**. (Das ist der übliche Sicherheitsdialog, kein Problem.)
4. Melde dich an: Du gibst deine E-Mail-Adresse ein, und Claude schickt dir einen
   **Code oder Link per Mail**. Kommst du auf dem Workshop-Gerät nicht an dieses
   Postfach, schau auf deinem **Handy** nach.
5. Du brauchst ein Konto mit **Claude Pro oder höher** (siehe
   [VOR_DEM_WORKSHOP.md](VOR_DEM_WORKSHOP.md)).

**So erkennst du, dass es geklappt hat:** In der App siehst du oben den Reiter
**„Code“**, und du bist angemeldet.

*Meldet macOS eine App als „nicht verifiziert“ und lässt sich nicht öffnen:*
**Systemeinstellungen → Datenschutz & Sicherheit**, ganz unten bei der
gesperrten App auf **„Trotzdem öffnen“** klicken. Fehlt dieser Knopf, ist es
gesperrt: Sag der Kursleitung Bescheid.

## Schritt 3: Unseren Ordner holen

Im Kurs holt Claude den Ordner für dich: Das ist der erste Schritt am Montag
(siehe Schritt 5). Du kannst ihn auch jetzt schon selbst holen, zum Beispiel
um deinen Mac vorab mit dem Systemcheck aus Schritt 4 zu prüfen. Liegt der
Ordner am Montag schon da, lässt du im Kurs den Satz zum Klonen weg und
öffnest gleich den Ordner `tag1`.

Der Ordner liegt in deinem **Benutzerordner**: `~/pfefferminzia`
(nicht auf dem Schreibtisch, nicht in iCloud Drive).

Tippe im Terminal:

```
cd ~
git clone https://github.com/jhoetter/pfefferminzia
cd pfefferminzia
```

**So erkennst du, dass es geklappt hat:** Der Befehl endet ohne rote
Fehlermeldung, und `ls` zeigt unter anderem `check.py`, `pfefferminzia.py` und
den Ordner `tag1`. Der Ordner ist rund 30 MB groß; das Herunterladen dauert je
nach WLAN einen Moment.

**Geht Klonen nicht** (GitHub fragt nach einem Kennwort, oder das WLAN
blockiert es)? Nimm den **ZIP-Weg**: Die Kursleitung gibt dir die Datei
`pfefferminzia.zip` (siehe [OFFLINE_PAKET.md](OFFLINE_PAKET.md)).
Lege sie in deinen Benutzerordner und doppelklicke sie. Es entsteht ein Ordner;
heißt er anders, benenne ihn in `pfefferminzia` um. Der richtige
Ordner ist der, in dem direkt `check.py` und der Ordner `tag1` liegen. Dann im
Terminal: `cd ~/pfefferminzia`.

## Schritt 4: Den Systemcheck laufen lassen

Im Terminal, im Ordner `pfefferminzia`:

```
python3 check.py
```

Der Check prüft Python, Git, den Ablageort des Ordners, Schreibrechte, Umlaute,
den lokalen Port der Kommandozentrale und das Internet (GitHub, Claude,
python.org, git-scm.com). Jede Zeile beginnt mit **OK**, **ACHTUNG** oder
**FEHLER**. Zeilen mit `--` wurden übersprungen.

- **Alles OK / nur ACHTUNG:** weiter zu Schritt 5. Lies die Zeile
  „Was tun?“ unter jeder Warnung.
- **FEHLER:** Lies „Was tun?“. Kommst du nicht weiter, sag der Kursleitung
  Bescheid und lies ihr den **Support-Code** vor (eine Zeile aus Buchstaben und
  Zeichen ganz am Ende der Ausgabe).
- **`--` bei „Verbindung zu Claude (.mcp.json)“:** Das ist vor dem ersten Start
  der Kommandozentrale normal. Die Verbindung richtet Claude am Dienstag ein.

**So erkennst du, dass es geklappt hat:** Am Ende steht „Alles grün“ oder
„Fast alles gut“, und es gibt keine Zeile mit FEHLER.

## Schritt 5: Der erste Start im Workshop

Ab hier brauchst du kein Terminal mehr. Du schreibst Claude einen Satz, den
Rest macht Claude.

### Montag (Tag 1): Sitzung im Ordner `tag1`

Der ganze Einstieg steht in `tag1/START.md`. In Kürze:

1. Öffne die **Claude-App** und wähle den Reiter **„Code“**.
2. **Liegt der Ordner noch nicht auf deinem Mac:** Starte eine neue Sitzung in
   deinem Benutzerordner und schreibe:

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
2. Starte eine **neue Sitzung** mit dem Ordner **`pfefferminzia`** in
   deinem Benutzerordner (diesmal nicht `tag1`). **Entferne vor der ersten
   Nachricht das Häkchen „Worktree“** unter dem Eingabefeld und stelle den
   Modus neben dem Senden-Knopf auf **„Auto“**.
3. Schreibe:

> Hol den neuesten Stand und starte die Kommandozentrale. Ich bin in Drill 6.

Im Modus „Auto“ fragt Claude nicht um Erlaubnis. Fragt Claude doch einmal, ob es
den neuesten Stand holen darf: **Erlauben**.

Fragt die App, ob du dem **Ordner** vertraust: **Ja**. Fragt sie, ob die
Werkzeuge von **„pfefferminzia“** verwendet werden dürfen: **Ja**.

Beim allerersten Start bittet dich Claude einmal um eine **neue Sitzung im
selben Ordner** (wieder ohne das Häkchen „Worktree“). Dort schreibst du
„weiter mit Drill 6“. Das ist erwartet: Erst dann sind Claudes Werkzeuge
verbunden.

*Wenn der Ordner am Dienstag noch fehlt* (du warst am Montag nicht dabei):
Starte die Sitzung in deinem Benutzerordner und schreibe:

> Klone https://github.com/jhoetter/pfefferminzia in den Ordner pfefferminzia in meinem Benutzerordner und starte die Kommandozentrale. Ich bin in Drill 6.

**So erkennst du, dass es geklappt hat:** Du siehst die Kommandozentrale unter
`http://127.0.0.1:3006` mit dem Eingang, im Browser oder rechts in der
Claude-App. Echte E-Mails gibt es nicht: Alle Mails darin sind Übungsmails,
und nichts geht ins Netz.

---

## Fehlerbehebung

**Das Fenster „Befehlszeilentools“ erscheint nicht.**
Tippe im Terminal `xcode-select --install`. Erscheint wieder nichts oder
kommt eine Fehlermeldung, sag der Kursleitung Bescheid.

**`python3` zeigt „command not found“.**
Die Befehlszeilentools fehlen noch (Schritt 1), oder die Installation läuft noch.
Warte auf das Ende, öffne ein **neues** Terminal und versuche es erneut.

**Der Check meldet bei „Internet“ einen Zertifikatsfehler, obwohl der Browser geht.**
Hast du Python von python.org installiert? Dann einmal **„Install Certificates.command“**
im Ordner **Programme → Python 3.xx** ausführen (siehe Schritt 1). Sonst: Das
WLAN verlangt vielleicht eine Anmeldung im Browser. Öffne eine Seite und
melde dich an. Danach den Check wiederholen.

**Der Check meldet „Port 3006 ist von einem anderen Programm belegt“.**
Kein Problem: Die Kommandozentrale sucht sich automatisch einen freien Port
und öffnet sich dann unter der passenden Adresse. Öffnet sich kein Browser,
frag Claude nach der Adresse.

**Eine Meldung „… möchte Zugriff auf Dateien im Ordner Dokumente/Schreibtisch“.**
Das kannst du **„Erlauben“**. Besser ist: Der Ordner liegt gar nicht dort,
sondern direkt in `~/pfefferminzia`.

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
Setz dich zu jemandem dazu („Buddy-Modus“). Zu zweit an einem Gerät kommt ihr
genauso durch den Workshop. Die Kursleitung kümmert sich in der Pause um dein
Gerät.
