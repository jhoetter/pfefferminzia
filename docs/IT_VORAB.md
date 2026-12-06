# Für die IT: Vorbereitung der Geräte und des Netzes

Dieses Dokument richtet sich an die IT. Die Kurzfassung auf einer Seite steht in [IT_CHECKLISTE.md](IT_CHECKLISTE.md). Es
beschreibt, was die Geräte der Teilnehmenden und das WLAN für die beiden Übungstage des Pfefferminzia-Workshops brauchen:
**Montag (Tag 1, Drills 0 bis 5)** arbeiten die Teilnehmenden mit Claude an einem Übungsdatensatz im Unterordner `tag1`,
**Dienstag (Tag 2, Drills 6 bis 10)** bauen sie ein agentisches System mit der „Kommandozentrale“, einer Webseite auf dem
eigenen Gerät. Beide Tage nutzen dieselben Geräte, dieselbe Software und denselben Ordner `pfefferminzia-reworked`; das
Profil sollte also über Nacht erhalten bleiben. Folgt ein dritter Tag mit eigenen Fällen der Teilnehmenden (Mittwoch),
gilt für ihn dasselbe: gleiche Geräte, gleiches Profil, gleiches Netz. Das Dokument ist bewusst kurz und enthält eine Checkliste zum Abhaken.
„Wir“ ist hier die Kursleitung.

**Worum es geht:** Die Teilnehmenden sind Führungskräfte aus Versicherungen ohne Programmiererfahrung. Sie arbeiten an
Laptops (eigenes Dienstgerät oder ein Gerät mit **Gastbenutzer**, das die IT bereitstellt) im WLAN des Veranstaltungsorts.
Sie brauchen **Python 3** und **Git**, laden ein Übungs-Repo mit **ausschließlich erfundenen Daten** und benutzen die
**Claude-App** (Claude Pro oder höher, Reiter „Code“). Alles läuft lokal auf dem Gerät. Es gibt **keine** Anbindung an
Systeme des Hauses, keine echten Daten, keine echten E-Mails und keinen Mailversand. Die „Pfefferminzia Versicherungen AG“
ist ein erfundenes Unternehmen.

> **Ehrlicher Stand:** Die Domainliste unten stammt aus unserem Kenntnisstand,
> nicht aus einer Messung. Wir bitten darum, sie **mit einem Probe-Konto vor dem
> Workshop zu prüfen** (siehe Abschnitt 5). Was wir nicht sicher wissen, ist
> markiert.

## 1. Was ein Benutzerkonto können muss

| Anforderung | Warum | Wenn nicht möglich |
| --- | --- | --- |
| **Software für den eigenen Benutzer installieren** (ohne Administratorrechte) | Python und Git lassen sich pro Benutzer installieren, die Claude-App ebenfalls (zu prüfen) | **Besser:** Die IT installiert Python (ab 3.9, empfohlen 3.12, für alle Benutzer, „Add to PATH“), Git for Windows und die Claude-App **vorab** auf den Geräten. Dann entfällt der Installationsteil für die Teilnehmenden. |
| **Programme aus dem Benutzerprofil ausführen** (`%LocalAppData%\Programs\...`) | Die Benutzer-Installation legt Python und Git dorthin | Bei **AppLocker/WDAC**-Regeln, die nur `Program Files` erlauben, läuft eine Benutzer-Installation **nicht**. Dann vorab für alle installieren (siehe oben). |
| **Schreibrecht im Benutzerprofil** | Der Ordner liegt unter `C:\Users\<Name>\pfefferminzia-reworked` (Mac: `~/pfefferminzia-reworked`), darin der lokale Stand `.data` mit einer SQLite-Datei und am Montag die Ergebnisse unter `tag1/meine-ergebnisse` | – |
| **Skripte (Python, `.py`) dürfen laufen** | `check.py`, die Kommandozentrale (`pfefferminzia.py`) und die Auswertungen vom Montag sind Python-Skripte. Die Claude-App startet außerdem `pfefferminzia.py` als Unterprozess, um ihre Werkzeuge zu verbinden (kein Netzwerk, nur Standard-Ein- und -Ausgabe) | Freigabe oder Vorab-Installation |
| **Lokaler Webserver auf 127.0.0.1** (Dienstag: Port 3006, bei Belegung der nächste freie) | Die Kommandozentrale ist eine Webseite auf dem eigenen Gerät. Sie bindet nur an 127.0.0.1 und baut keine Verbindung ins Netz auf | Die lokale Firewall darf Loopback nicht blockieren. Ein eingehender Port wird nicht gebraucht. |
| **Montag: optionaler Webserver auf Port 8137** | Nur auf Wunsch zeigt Claude Ergebnisseiten über den einfachen Webserver von Python; im Normalfall werden die Seiten direkt als Datei geöffnet | Er ist wie die Kommandozentrale an 127.0.0.1 gebunden und nur vom eigenen Gerät aus erreichbar. Es ist keine Freigabe in der Firewall nötig |
| **Vorhandenen Chrome oder Edge ohne Fenster starten** (Montag) | Claude erzeugt damit in Drill 5 ein PDF der Präsentation | Ohne das speichern die Teilnehmenden das PDF von Hand über „Drucken“. |
| **Ein Profil, das an beiden Tagen bestehen bleibt** | Temporäre Gast- oder „TEMP“-Profile löschen beim Abmelden alles: den Ordner, die Ergebnisse vom Montag und die Anmeldung in Claude | Zwischen Montag und Dienstag nicht abmelden. Sonst holen die Teilnehmenden den Ordner am Dienstag neu und melden sich neu in Claude an; die Ergebnisse vom Montag fehlen dann. |

**Nicht nötig:** `pip`, PyPI, `uv`, Node.js, npm, Docker, Administratorrechte zur
Laufzeit, offene eingehende Ports.

**Hinweise zu Windows und Mac (aus der Prüfung des Programms):**

- **Python 3.9 oder neuer** genügt. Bei einer Neuinstallation **3.12** nehmen, nicht 3.13: Es prüft Zertifikate strenger, und hinter einer TLS-Inspektion meldet dann der Internet-Teil des Systemchecks eher Fehler.
- **Git Bash** muss mitinstalliert sein („Git for Windows“ mit den Standardeinstellungen). Die Claude-App führt Befehle auf Windows darüber aus; fehlt es, geht es nicht. Der Systemcheck meldet ein fehlendes Git Bash.
- Nach dem Installieren die **Claude-App beenden und neu öffnen**, sonst kennt sie die neuen Programme nicht.
- **TLS-Inspektion:** Windows-Python nutzt den Windows-Zertifikatspeicher, ein verteiltes Prüfzertifikat greift also. Git for Windows braucht dazu das HTTPS-Backend „Windows Secure Channel“. Das Apple-Python am Mac nutzt den Schlüsselbund nicht: dort die Domains ausnehmen.
- **Mac:** Die Apple-Befehlszeilentools (Git **und** Python 3 kommen damit) brauchen in der Regel Administratorrechte, in einem Konto ohne diese Rechte also **vorab installieren**.
- Der Benutzerordner liegt **lokal** (kein Netzlaufwerk, nicht in OneDrive), die Datenbank macht sonst Fehler.
- **PAC- und WPAD-Dateien** zur automatischen Proxy-Erkennung wertet Python nicht aus. Das betrifft nur den Internet-Teil des Systemchecks; die Kommandozentrale selbst braucht kein Netz. Ist ein Proxy Pflicht, dann bitte als feste Adresse nennen.
- Die Kommandozentrale läuft als **Hintergrundprozess** des Benutzers (Python) und schreibt ein Protokoll nach `.data/server.log`. Sie endet spätestens mit dem Neustart des Geräts, in der Regel schon mit der Abmeldung.

## 2. WLAN: Domains, die erreichbar sein müssen (HTTPS, Port 443)

Bitte **vollständig mit Unterdomains** freigeben (Wildcard), wo angegeben.

**Pflicht für den Ablauf (Claude und Repo):**

| Domain | Wofür | Sicherheit der Angabe |
| --- | --- | --- |
| `claude.ai` | Anmeldung, Claude-App und Reiter „Code“ | sicher |
| `api.anthropic.com` | Claude-Modellzugriff | sicher |
| `github.com` | Repo klonen (`https://github.com/jhoetter/pfefferminzia-reworked`, rund 30 MB) | sicher |
| `codeload.github.com` | ZIP-Download des Repos | wahrscheinlich |
| `raw.githubusercontent.com` | einzelne Dateien | wahrscheinlich, evtl. nicht nötig |
| `objects.githubusercontent.com`, `release-assets.githubusercontent.com` | Release-Dateien (Git for Windows) | wahrscheinlich: GitHub hat die Hosts für Release-Downloads geändert |

**Nur nötig, wenn die Teilnehmenden selbst installieren:**

| Domain | Wofür | Sicherheit der Angabe |
| --- | --- | --- |
| `python.org`, `www.python.org` | Python-Installer | sicher |
| `git-scm.com` | Git-Downloadseite | sicher |
| `github.com/git-for-windows/...` und die GitHub-Release-Hosts oben | Git-for-Windows-Installer | wahrscheinlich |
| Download-Host der Claude-App (Link von `claude.ai/download`) | Installer der Claude-App | **unbekannt**: wir ermitteln den Host beim Testlauf (Browser-Entwicklertools, Reiter „Netzwerk“) |

**Möglicherweise zusätzlich nötig (nicht verifiziert):** weitere Hosts von
`anthropic.com`/`claude.com` für Anmeldung und Auto-Update der Claude-App
(z. B. Dienst-Subdomains), außerdem Telemetrie-Hosts. Bitte beim Testlauf
Blockierungen im Proxy- oder Firewall-Protokoll ansehen und dort nachfreigeben.
Eine pauschale Freigabe von `*.anthropic.com` und `*.claude.ai` ist die
einfachste Lösung, falls eure Richtlinie das zulässt.

**Nicht nötig:** `pypi.org`, `files.pythonhosted.org`, `npmjs.org`, ein Mailserver oder eine Mail-Domain. Es gibt keine
echten E-Mails: Alle Mails im Workshop sind Übungsmails in der Kommandozentrale, ohne Postfach, Passwort oder Schlüssel.
Netz braucht es nur für Claude selbst und einmal für das Klonen von GitHub.

Zum Nachprüfen: `python check.py --netz` im Ordner `pfefferminzia-reworked` testet die Erreichbarkeit von `github.com`,
`claude.ai`, `api.anthropic.com`, `www.python.org` und `git-scm.com` und zeigt, ob ein Proxy eingestellt ist.

## 3. Proxy, TLS-Inspektion, Anmeldeseite

- **TLS-Inspektion** (Aufbrechen von HTTPS): Claude und Git können damit
  Zertifikatsfehler melden, wenn das Zertifikat der Prüfinstanz auf dem Gerät
  nicht vertraut wird. Bitte **für die oben genannten Domains ausnehmen** oder
  das Prüfzertifikat auf den Geräten installieren.
- **Anmeldeseite des WLANs (Captive Portal):** Teilnehmende melden sich
  einmal im Browser an. Bitte eine **Sitzungsdauer von mindestens 10 Stunden**
  einstellen, damit niemand mitten im Workshop herausfliegt, und keine
  Begrenzung pro Gerät unter dem, was die Downloads brauchen: einige hundert MB
  je Gerät, wenn die Teilnehmenden selbst installieren (Python, Git,
  Claude-App), dazu rund 30 MB für das Repo.
- **Proxy:** Falls ein Proxy Pflicht ist, bitte die Adresse und die Frage der
  Anmeldung am Proxy vorab nennen. Wir sehen im Systemcheck nur, **ob** ein
  Proxy eingestellt ist, nie seine Zugangsdaten.
- **Client-Isolation** im WLAN ist unproblematisch: Die Geräte müssen sich
  nicht gegenseitig erreichen.

## 4. Sicherheitssoftware

- **Defender / Virenschutz:** Ein Ausschluss ist **nicht nötig**, aber bitte am
  Probegerät prüfen, ob `python.exe` Skripte aus dem Benutzerprofil ausführen
  darf und ob der lokale Webserver (127.0.0.1) nicht gestört wird.
- **AppLocker / WDAC / Intune-Richtlinien:** siehe Abschnitt 1, Zeile 2.
- **EDR-Produkte:** Python-Skripte, die einen lokalen Server als
  Hintergrundprozess starten, und ein Browser, der ohne Fenster gestartet wird,
  lösen bei manchen Produkten Warnungen aus. Bitte Warnungen beim Testlauf
  ansehen.
- **SmartScreen:** Installer können „Der Computer wurde durch Windows geschützt“
  melden. Die Teilnehmenden klicken „Weitere Informationen → Trotzdem
  ausführen“. Falls das gesperrt ist: Vorab-Installation (Abschnitt 1).

## 5. Testlauf vor dem Workshop (bitte unbedingt)

Wir bitten um **ein Probe-Konto** mit demselben Gerätetyp und denselben
WLAN-Regeln wie an den Workshop-Tagen (am besten einmal Windows und einmal Mac)
und eine Stunde Zeit mit einer Ansprechperson der IT. Am besten einige Werktage
vorher, damit Freigaben noch möglich sind:

1. Im WLAN anmelden.
2. Installation nach `docs/INSTALL_WINDOWS.md` bzw. `docs/INSTALL_MAC.md`.
3. `python check.py` ausführen (Mac: `python3 check.py`); Ergebnis und Support-Code festhalten.
4. In der Claude-App anmelden, Reiter „Code“ öffnen.
5. Montag anspielen: Sitzung im Ordner `tag1` öffnen und den Anfang von Drill 0 durchgehen (Einstieg in `tag1/START.md`).
6. Dienstag anspielen: Sitzung im Ordner `pfefferminzia-reworked` öffnen, die Kommandozentrale starten und einen Durchlauf von Drill 6 machen.
7. Alles Blockierte im Proxy- oder Firewall-Protokoll notieren und freigeben.

## 6. Checkliste zum Abhaken

**Geräte und Konten**

- [ ] Ein Gerät pro teilnehmender Person vorbereitet, wenn möglich Reservegeräte
- [ ] Profil bleibt an beiden Tagen bestehen (kein Löschen beim Abmelden)
- [ ] Benutzer-Installation erlaubt **oder** Python (ab 3.9), Git, Claude-App vorab installiert
- [ ] AppLocker/WDAC-Regeln geprüft (Programme aus dem Benutzerprofil)
- [ ] Skripte und lokaler Webserver auf 127.0.0.1 (Port 3006) erlaubt
- [ ] Chrome oder Edge vorhanden

**Netzwerk**

- [ ] Domains aus Abschnitt 2 freigegeben (mit Probe-Konto geprüft)
- [ ] TLS-Inspektion für diese Domains ausgenommen oder Zertifikat verteilt
- [ ] WLAN-Sitzung mindestens 10 Stunden an beiden Tagen, Bandbreite für alle Geräte gleichzeitig geprüft
- [ ] Proxy-Angaben (falls vorhanden) an die Kursleitung übermittelt

**Testlauf**

- [ ] Probe-Konto (Windows) durchgespielt, Montag und Dienstag
- [ ] Probe-Konto (Mac) durchgespielt, Montag und Dienstag
- [ ] Support-Codes und Blockierungen notiert und an die Kursleitung gesendet

**An den Workshop-Tagen**

- [ ] Ansprechperson der IT (Name, Telefon): ______________________
- [ ] Erreichbar an beiden Tagen von __:__ bis __:__ Uhr, Ersatzperson: ______________________
- [ ] Reservegeräte bereit, wenn möglich (Buddy-Modus)
- [ ] Offline-Paket (USB-Stick) liegt bereit (siehe `docs/OFFLINE_PAKET.md`)

## 7. Was wir *nicht* wissen (und beim Testlauf klären)

- Die genauen Download-Hosts der Claude-App und weitere benötigte Anthropic-Domains.
- Ob die Claude-App sich **ohne Administratorrechte** installieren lässt.
- Ob die Claude-App im Reiter „Code“ auf Windows **zwingend Git** voraussetzt
  (nach unserem Kenntnisstand ja).
- Wie sich Gastprofile bei Neustart und Abmeldung verhalten (falls Gastbenutzer eingesetzt werden).
- Wie das WLAN mit vielen gleichzeitigen Downloads umgeht.
