# Pfefferminzia-Workshop: Was die IT bereitstellen muss

Kurzfassung für die IT-Leitung. Alle Details, Domainlisten und die Fehlersuche stehen in [IT_VORAB.md](IT_VORAB.md).
„Wir“ ist in diesem Dokument die Kursleitung.

**Worum es geht:** Zwei Workshop-Tage für Führungskräfte aus Versicherungen, ohne Programmiererfahrung. Die Teilnehmenden
arbeiten an Laptops mit der **Claude-App** (Reiter „Code“) und einer kleinen Übungs-Software, die lokal auf dem Gerät läuft.
Alle Daten im Workshop sind **erfunden**, auch das Unternehmen „Pfefferminzia Versicherungen AG“. Es gibt keine Anbindung an
Systeme des Hauses, keine echten E-Mails und keinen Mailversand.

| | |
| --- | --- |
| Termin | ____ (zwei aufeinanderfolgende Tage, Montag und Dienstag) |
| Montag (Tag 1, Drills 0 bis 5) | Arbeiten mit Claude an einem Übungsdatensatz, im Unterordner `tag1`. Keine Kommandozentrale. |
| Dienstag (Tag 2, Drills 6 bis 10) | Ein agentisches System bauen, mit der „Kommandozentrale“: einer Webseite, die nur auf dem eigenen Gerät läuft (`http://127.0.0.1:3006`). |
| Teilnehmende | ____ , dazu Reservegeräte: ____ |
| Ansprechperson der Kursleitung | ______________ |
| Ansprechperson der IT (an beiden Tagen erreichbar) | ______________ |

## Das brauchen wir

**1. Geräte und Benutzerprofile**
- Ein Laptop pro teilnehmender Person: Windows 10 oder 11, oder ein Mac. Das kann das eigene Dienstgerät sein oder ein Gerät
  mit Gastbenutzer, das die IT bereitstellt. Was unten steht, gilt in beiden Fällen.
- Das Profil **bleibt an beiden Tagen bestehen**, auch über Nacht (kein Löschen beim Abmelden): Am Dienstag arbeiten alle im
  Ordner weiter, den sie am Montag angelegt haben. Geht er verloren, lässt er sich am Dienstag neu holen; die eigenen
  Ergebnisse vom Montag und die Anmeldung in Claude sind dann aber weg.
- Der Benutzerordner liegt **lokal**, **nicht in OneDrive**, und ist nicht umgeleitet; die Person darf in ihr Profil schreiben.

**2. Software, bitte vorab auf allen Geräten installieren**

| Software | Hinweis |
| --- | --- |
| **Claude-App** (Desktop, Reiter „Code“) | Download über `claude.ai/download`. Sie muss im **Profil der teilnehmenden Person nutzbar** sein: für alle Benutzer installieren, falls die App das kann (siehe „Offen“). |
| **Git** | Windows: „Git for Windows“ (`git-scm.com`) mit den Standardeinstellungen, also mit Git Bash. Mac: die Apple-Befehlszeilentools, **bitte vorab** (sie brauchen in der Regel Administratorrechte). |
| **Python 3** | **Version 3.9 oder neuer**, nur mit seiner Standardbibliothek. Bei einer Neuinstallation empfehlen wir **3.12** (3.13 prüft Zertifikate strenger; hinter einer TLS-Inspektion meldet dann der Internet-Teil unseres Systemchecks eher Fehler). Windows: „Add python.exe to PATH“ aktivieren, **nicht** nur den Platzhalter aus dem Microsoft Store. Am Mac reicht das Python der Apple-Befehlszeilentools (3.9, kommt mit Git zusammen, also ebenfalls vorab). |
| Ein aktueller **Browser** (Chrome oder Edge) | Die Kommandozentrale (Dienstag) öffnet sich im Browser auf dem eigenen Gerät. Am Montag erzeugt Claude außerdem ein PDF mit dem vorhandenen Chrome oder Edge im Hintergrund (nichts zu installieren). |
| **Obsidian** (optional, nur Montag) | Ein Notizprogramm als Ansicht für ein Notizbuch. Nichts Pflichtiges: Es geht auch ohne, Näheres in `tag1/START.md`. |

Sind die Programme vorinstalliert, entfällt der Installationsteil für die Teilnehmenden. Ist das nicht möglich, müssen
Benutzer-Installationen **ohne Administratorrechte** erlaubt sein (siehe Punkt 5). Die Anleitungen dafür stehen in
[INSTALL_WINDOWS.md](INSTALL_WINDOWS.md) und [INSTALL_MAC.md](INSTALL_MAC.md).

**3. Claude-Konten**
- Jede teilnehmende Person hat ein Claude-Konto mit **Claude Pro oder höher**. Die Anmeldung läuft per E-Mail-Code oder Link.
  Ist das Postfach auf dem Workshop-Gerät nicht erreichbar (zum Beispiel bei einem Gastbenutzer), muss der Code auf dem
  **Handy** oder in einem Webmail-Zugang ankommen.
- Die Anmeldung bitte **etwa eine Woche vorher** testen lassen (siehe [VOR_DEM_WORKSHOP.md](VOR_DEM_WORKSHOP.md)).
- Nach dem Installieren die **Claude-App beenden und neu öffnen**, sonst kennt sie die neuen Programme nicht.

**4. Netzwerk (WLAN am Veranstaltungsort)**
- Freigabe von **`claude.ai`**, **`api.anthropic.com`** (am einfachsten `*.claude.ai` und `*.anthropic.com`) und **`github.com`**
  (dazu `codeload.github.com` und `*.githubusercontent.com`) auf Port 443.
- **Repo, das wir nutzen: `https://github.com/jhoetter/pfefferminzia-reworked`** (rund 30 MB). Die Teilnehmenden laden es einmal
  per HTTPS (Port 443) herunter; SSH (Port 22) und ein GitHub-Konto sind nicht nötig.
- Netz braucht es nur für Claude selbst und einmal für das Klonen von GitHub. Die Übungs-Software baut keine Verbindung ins
  Netz auf: Alle Mails sind Übungsmails auf dem Gerät, es gibt kein Postfach, kein Passwort und keinen Schlüssel.
- **TLS-Inspektion** für diese Domains ausnehmen oder das Prüfzertifikat im Windows-Zertifikatspeicher verteilen. Bei Git for
  Windows dann „Windows Secure Channel“ als HTTPS-Backend wählen; am Mac liest das Apple-Python das Zertifikat nicht aus dem
  Schlüsselbund, deshalb dort besser ausnehmen.
- Hat das WLAN eine Anmeldeseite: Sitzungsdauer **mindestens 10 Stunden**, an beiden Tagen. Das WLAN muss **alle Geräte
  gleichzeitig** tragen (Downloads, laufende Claude-Sitzungen).
- Falls ein **Proxy** Pflicht ist: Adresse und Anmeldeart vorab nennen.

**5. Rechte und Sicherheitssoftware**
- **Python-Skripte** aus dem Benutzerprofil dürfen laufen (bei AppLocker oder WDAC prüfen), ebenso ein **lokaler Webserver auf
  127.0.0.1** (Port 3006 am Dienstag). Ein eingehender Port wird nicht gebraucht.
- Am Montag startet Claude nur auf Wunsch einen kleinen Webserver auf Port 8137 für Ergebnisseiten; im Normalfall werden
  diese Seiten direkt als Datei geöffnet. Einzelheiten dazu in [IT_VORAB.md](IT_VORAB.md), Abschnitt 1.
- Virenschutz und EDR: Ein Ausschluss ist nicht nötig, aber bitte **im Testlauf** auf Warnungen achten.

**6. Testlauf vor dem Workshop (eine Stunde, bitte unbedingt)**
- Ein **Probe-Konto** je Gerätetyp (einmal Windows, einmal Mac) im selben WLAN und mit denselben Regeln wie an den
  Workshop-Tagen, mit einer Ansprechperson der IT. Am besten einige Werktage vorher, damit Freigaben noch möglich sind.
- Wir spielen den Anfang beider Tage durch (Anmeldung in Claude, Ordner holen, Sitzung im Ordner `tag1`, Kommandozentrale
  starten) und halten Blockierungen aus dem Proxy- oder Firewall-Protokoll fest. Das ist die wichtigste Einzelmaßnahme.

**7. An den Workshop-Tagen**
- Die IT-Ansprechperson ist an **beiden Tagen erreichbar** (Name, Telefon oben eintragen).
- Wenn möglich stehen Reservegeräte bereit (zu zweit an einem Gerät arbeiten ist unser Notfallweg).
- Wir bringen ein **Offline-Paket** auf USB-Sticks mit (Installer und Übungs-Software, siehe
  [OFFLINE_PAKET.md](OFFLINE_PAKET.md)), falls Downloads oder GitHub nicht klappen. Bitte prüfen, ob USB-Speicher auf den
  Geräten per Richtlinie erlaubt ist.

**8. Nach dem Workshop**
- In der Claude-App abmelden. Gastprofile löschen oder zurücksetzen.
- Der Ordner `pfefferminzia-reworked` enthält nur erfundene Daten und kann gelöscht werden. Wer eigene Ergebnisse vom Montag
  behalten will, kopiert vorher den Ordner `tag1/meine-ergebnisse`.

## Was **nicht** nötig ist

`pip`, PyPI, `uv`, Node.js, npm, Docker, Administratorrechte zur Laufzeit, eingehende Ports, Zugriff auf Systeme des Hauses,
ein Mailserver oder Postfach, Schlüssel oder Passwörter für die Übungs-Software.

## Welche Daten wohin gehen

- Was Teilnehmende in Claude schreiben und was Claude dabei aus dem Übungsordner liest, geht an **Anthropic** (über `claude.ai`
  und `api.anthropic.com`). Es sind **erfundene Daten**; echte Kunden-, Vertrags- oder Schadendaten bitte nicht eingeben (wir
  weisen im Workshop ausdrücklich darauf hin).
- Die Übungs-Software kommt von **GitHub** (`https://github.com/jhoetter/pfefferminzia-reworked`) und läuft **nur lokal** auf
  dem Gerät. Es wird nur heruntergeladen, nichts hochgeladen.
- Es gibt **keine echten E-Mails**. „Senden“ in der Kommandozentrale legt eine Antwort nur als Datei im Ordner `postausgang`
  ab; es verlässt nichts das Gerät. Der lokale Stand liegt im Ordner `.data` (im Kern die SQLite-Datei `pfefferminzia.db`).

## Offen, das wir beim Testlauf klären

- Ob sich die **Claude-App ohne Administratorrechte** installieren lässt, welche Download-Hosts sie nutzt und ob sie sich **für
  alle Benutzer** installieren lässt oder nur pro Benutzer (dann muss sie im Profil der teilnehmenden Person installiert werden).
- Ob der Reiter „Code“ der App auf Windows **zwingend Git** voraussetzt (nach unserem Kenntnisstand ja, deshalb Git vorab).
- Ob weitere Anthropic-Hosts für Anmeldung und Aktualisierung freigegeben werden müssen.
- Wie sich Gastprofile bei Neustart und Abmeldung verhalten (falls Gastbenutzer eingesetzt werden).

## Checkliste zum Abhaken

- [ ] Ein Gerät je teilnehmender Person, wenn möglich Reservegeräte; Profile bleiben an beiden Tagen bestehen
- [ ] Claude-App, Git und Python 3 (ab 3.9) auf allen Geräten installiert (oder Benutzer-Installation erlaubt)
- [ ] Browser vorhanden (Chrome oder Edge), Benutzerordner lokal und nicht in OneDrive
- [ ] Claude-Konten mit Claude Pro oder höher vorhanden, Anmeldung vorher getestet, E-Mail-Code auf dem Handy erreichbar
- [ ] Domains freigegeben (`claude.ai`, `api.anthropic.com`, `github.com`), TLS-Inspektion ausgenommen
- [ ] WLAN: Sitzung mindestens 10 Stunden an beiden Tagen, Kapazität für alle Geräte gleichzeitig
- [ ] Python-Skripte und lokaler Webserver (127.0.0.1, Port 3006) erlaubt, Sicherheitssoftware geprüft
- [ ] Testlauf mit Windows- und Mac-Konto durchgeführt (Montag und Dienstag angespielt), Blockierungen freigegeben
- [ ] IT-Ansprechperson für beide Workshop-Tage benannt und erreichbar
