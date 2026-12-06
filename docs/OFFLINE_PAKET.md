# Offline-Paket (USB-Stick oder Netzlaufwerk)

Das Paket ist unser **Rückfall**, wenn Downloads oder Klonen auf den Geräten
der Teilnehmenden nicht klappen (WLAN langsam oder gesperrt, GitHub nicht
erreichbar, Git fehlt, viele Geräte laden gleichzeitig). Es ersetzt **nicht**
die Internetverbindung zu Claude: Die Claude-App braucht an beiden Tagen Zugang
zu `claude.ai` und `api.anthropic.com`.

Die ZIP-Datei im Paket enthält den ganzen Ordner `pfefferminzia-reworked`, also
das Material für **Montag** (Unterordner `tag1`) und für **Dienstag**
(Kommandozentrale). Ein Paket reicht für beide Tage.

## Inhalt

Alles liegt in einem Ordner **`pfefferminzia-offline`** auf mehreren USB-Sticks
(oder einer Freigabe, die auch im WLAN des Veranstaltungsorts erreichbar ist).

| Datei oder Ordner | Zweck | Quelle (Seite, nicht fester Link) | Version / geprüft am |
| --- | --- | --- | --- |
| `python-windows-x64.exe` | Python 3.12, „Windows installer (64-bit)“ | python.org/downloads/windows | ________ |
| `python-macos.pkg` | Python 3.12, „macOS 64-bit universal2 installer“ (nur Notweg, siehe unten) | python.org/downloads/macos | ________ |
| `git-windows-x64.exe` | Git for Windows, „64-bit Setup“ | git-scm.com/download/win | ________ |
| `Claude-Windows.exe` | Claude-App für Windows | claude.ai/download | ________ |
| `Claude-Mac.dmg` | Claude-App für Mac | claude.ai/download | ________ |
| `pfefferminzia-reworked.zip` | Repo-Stand (ohne `.git`), mit Ordner `pfefferminzia-reworked/` | selbst erzeugt (unten) | Commit ________ |
| `SHA256SUMS.txt` | Prüfsummen aller Dateien | selbst erzeugt | ________ |
| `LIESMICH.txt` | Kurzanleitung (Verweis auf `docs/INSTALL_*.md`, die als Ordner `docs/` mitliegen) | – | – |

Den Ordner `docs/` und die Datei `tag1/START.md` aus dem Repo mitkopieren,
damit die Anleitungen **ohne Internet** und schon vor dem Entpacken lesbar sind.

Mehr gehört nicht hinein: Der Workshop braucht kein pip, kein uv, kein Node und
kein npm, also auch keine Pakete dafür.

### Lizenz und Weitergabe

- **Python** (PSF-Lizenz) und **Git** (GPL v2) sind Open Source und dürfen
  unverändert weitergegeben werden. Die Lizenztexte liegen den Installern bei.
- **Claude-App:** Wir wissen **nicht sicher**, ob die Weitergabe des Installers
  durch Dritte erlaubt ist. Bitte vor dem Erstellen die Nutzungsbedingungen von
  Anthropic prüfen. Im Zweifel legen wir den Installer nur auf unsere eigenen
  Sticks, geben ihn nicht öffentlich weiter und löschen ihn nach dem Workshop.
- **Das Repo selbst:** Die Bedingungen stehen in `LICENSE` (Programm und
  Kursmaterial) und `tag1/LICENSE-DATA.md` (Datensatz und Dokumente).
- **Alle Daten im Paket sind erfunden.** Zugangsdaten gehören nicht auf den
  Stick. Der Workshop braucht auch keine: Es gibt weder Schlüssel noch
  Passwörter, und kein echtes Postfach.

## Paket erzeugen (Checkliste)

*(Ein Skript dafür gibt es nicht, die Schritte sind von Hand zu machen.)*

1. [ ] Aktuellen Stand von `main` ziehen, Prüfszenarien laufen lassen
   (`python -m unittest discover -s tests`) und `python check.py --offline`.
2. [ ] Repo-ZIP bauen, **mit** Ordner `pfefferminzia-reworked/` darin (so
   entpackt es sich ohne doppelte Verschachtelung). Im Ordner des Repos:

   ```
   git archive --format=zip --prefix=pfefferminzia-reworked/ -o pfefferminzia-reworked.zip HEAD
   ```

   Die Datei wird rund 13 MB groß, entpackt sind es rund 30 MB; der größte
   Teil ist der Ordner `tag1`. Der Befehl packt nur, was im Repo gespeichert
   (committet) ist. Der lokale Stand (`.data/`), die Verbindung zu Claude
   (`.mcp.json`) und der Postausgang (`postausgang/`) kommen nicht mit. Das ist
   gewollt: Jedes Gerät legt sie beim ersten Start selbst an.
3. [ ] Installer von den Seiten in der Tabelle herunterladen; bei Python
   die **Version 3.12** wählen, nicht „Python install manager“.
4. [ ] Prüfsummen erzeugen und in `SHA256SUMS.txt` speichern:
   - Mac: `shasum -a 256 *.exe *.pkg *.dmg *.zip > SHA256SUMS.txt`
   - Windows: `certutil -hashfile <Datei> SHA256`
5. [ ] Den Stick auf **einem sauberen Windows-Gerät und einem Mac** durchspielen
   (Abschnitt „Ablauf“), einmal bis zur Sitzung im Ordner `tag1` und einmal bis
   zur Kommandozentrale.
6. [ ] Stick mehrfach kopieren und beschriften.
7. [ ] Version und Datum in der Tabelle oben eintragen.

## Ablauf der Offline-Installation (für Teilnehmende)

**Windows**

1. Stick einstecken, Ordner `pfefferminzia-offline` öffnen.
2. `python-windows-x64.exe` starten: **„Add python.exe to PATH“** anhaken,
   „Use admin privileges when installing py.exe“ **AUS**, **Install Now**.
3. `git-windows-x64.exe` starten: überall **Next**, beim Editor
   **„Use Notepad“** wählen.
4. `Claude-Windows.exe` starten, anmelden (Internet nötig).
5. `pfefferminzia-reworked.zip` in den Benutzerordner `C:\Users\<du>` kopieren,
   **Rechtsklick → Alle extrahieren…**, als Ziel `C:\Users\<du>` eintragen
   (Windows schlägt einen Unterordner vor: den Zusatz am Ende löschen). Es
   entsteht `C:\Users\<du>\pfefferminzia-reworked`.
6. Neues Terminal öffnen: `cd pfefferminzia-reworked`, dann `python check.py`.
7. Weiter wie in `docs/INSTALL_WINDOWS.md`, **Schritt 6**. Den Satz zum Klonen
   lässt du weg: Der Ordner liegt schon da.

**Mac**

1. Terminal öffnen und `git --version` tippen. Erscheint der
   Befehlszeilentools-Dialog, ist das die Installation von Git und Python
   (Internet nötig). Nur wenn das nicht geht: `python-macos.pkg` doppelklicken
   und installieren. Das bringt Python, aber kein Git, und verlangt in der
   Regel ein Administrator-Kennwort.
2. `Claude-Mac.dmg` öffnen, App nach „Programme“ ziehen, öffnen, anmelden.
3. `pfefferminzia-reworked.zip` in den Benutzerordner kopieren und doppelklicken.
   Es entsteht `~/pfefferminzia-reworked`.
4. Terminal: `cd ~/pfefferminzia-reworked`, dann `python3 check.py`.
5. Weiter wie in `docs/INSTALL_MAC.md`, **Schritt 5**. Den Satz zum Klonen
   lässt du weg: Der Ordner liegt schon da.

## Was im ZIP-Betrieb anders ist

- Der Systemcheck zeigt bei „Git-Ordner“ den Hinweis „Kein Git-Repo
  (ZIP-Betrieb)“. Das ist in Ordnung.
- Neuere Stände kommen nicht automatisch von GitHub. Ändert sich das Repo nach
  dem Erzeugen des Pakets, braucht es ein neues ZIP.
- Am Dienstag speichert Claude den Stand der Teilnehmenden mit Git. Ist Git
  installiert, legt das Einrichten der Kommandozentrale den nötigen Git-Ordner
  selbst an. Fehlt Git ganz, läuft die Kommandozentrale trotzdem, der Stand
  lässt sich dann aber nicht speichern.

## Prüfung der Dateien (empfohlen)

Wer sichergehen will, vergleicht die Prüfsumme (SHA-256) einer Datei mit
`SHA256SUMS.txt`:

- Windows: `certutil -hashfile python-windows-x64.exe SHA256`
- Mac: `shasum -a 256 python-macos.pkg`

Stimmen die Werte nicht überein: Datei **nicht** ausführen, der Kursleitung
Bescheid sagen.

## Was wir noch nicht wissen

- Ob die Claude-App sich ohne Administratorrechte installieren lässt (klären
  wir im Testlauf, siehe [IT_VORAB.md](IT_VORAB.md)).
- Ob die Dateinamen der Installer beim Download von den Seiten so ausfallen,
  wie wir sie oben benannt haben (wir benennen sie beim Kopieren um).
