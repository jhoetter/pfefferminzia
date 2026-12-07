# Vor dem Workshop: deine Checkliste

Ein paar Dinge brauchen **etwas Vorlauf**. Erledige sie **eine Woche vorher**,
dann starten die Workshop-Tage ohne Wartezeit. Alles ist in 20 bis 30 Minuten
gemacht.

Der Workshop hat zwei Übungstage mit vorbereitetem Material. Am **Montag** (Tag 1, Drills 0 bis 5) arbeitest du
mit Claude an einem Übungsdatensatz. Am **Dienstag** (Tag 2, Drills 6 bis 10)
baust du mit Claude ein kleines System, die „Kommandozentrale“. An beiden Tagen
arbeitest du nur in der Claude-App. Programmieren musst du nicht können. Am
**Mittwoch** überträgst du das Gelernte auf einen eigenen Fall aus deinem Haus.

## Eine Woche vorher

1. **Claude-Konto anlegen und Claude Pro aktivieren.**
   - Du brauchst ein Claude-Konto mit **Claude Pro oder höher**. Ob du dafür
     eine Einladung bekommst oder den Zugang selbst einrichtest, sagt dir die
     Kursleitung. Erledige es, bevor der Workshop beginnt.
   - Lege das Konto an einem Gerät an, an dem du **deine Mails lesen kannst**.
     Auf einem Leihgerät kommst du am Workshop-Tag vielleicht nicht an dein
     Postfach.
   - Halte dein **Handy bereit**: Beim Anlegen des Kontos kann eine
     **Telefon-Bestätigung** (SMS-Code) verlangt werden. Das passiert in der
     Regel nur dieses eine Mal.
2. **Anmeldung testen.** Öffne **claude.ai** im Browser, melde dich an und
   stelle eine Frage („Erkläre mir in drei Sätzen, was eine
   Haftpflichtversicherung ist“). Schau in den Einstellungen nach, dass dein
   Konto als **Pro** oder höher geführt wird (die Bezeichnung kann leicht
   abweichen). Klappt etwas nicht: Sag der Kursleitung noch in dieser Woche
   Bescheid, nicht erst am Workshop-Tag.
3. **Zugriff auf deine Mail am Handy** prüfen. Die Anmeldung in der Claude-App
   funktioniert über einen **Code oder Link per Mail**. Du brauchst also die
   Mail-App auf dem Handy, mit dem Postfach, das du für Claude angegeben hast.
4. **Gerät vorbereiten.** Das Workshop-Gerät braucht die Claude-App, Git und
   Python. Richtest du es selbst ein, folge [INSTALL_WINDOWS.md](INSTALL_WINDOWS.md)
   bzw. [INSTALL_MAC.md](INSTALL_MAC.md). Auf einem Dienstgerät hilft dir deine
   IT; für sie gibt es [IT_CHECKLISTE.md](IT_CHECKLISTE.md). Bist du unsicher,
   welches Gerät du nutzt, frag die Kursleitung.
5. **Nichts Echtes mitbringen.** Im Workshop sind **alle Daten erfunden**, auch
   das Unternehmen, die Pfefferminzia Versicherungen AG. Bring bitte **keine
   echten Kunden-, Vertrags- oder Schadendaten** mit und kopiere nichts Internes
   in Claude. Wenn du Beispiele aus deinem eigenen Haus im Kopf hast, über die
   du sprechen möchtest: Notiere sie in Stichworten ohne echte Namen.
6. **Ladekabel** einpacken.

Nicht nötig sind ein GitHub-Konto, ein Postfach-Passwort oder ein Schlüssel:
Echte E-Mails gibt es im Workshop nicht. Alle Mails sind Übungsmails in der
Kommandozentrale, und nichts davon geht ins Netz.

## An den Workshop-Tagen: Test 5 Minuten vorher

Am Workshop-Gerät, **bevor es losgeht** (so fallen Probleme früh auf):

1. **Im WLAN anmelden.** Öffne den Browser und rufe eine beliebige Seite
   auf. Zeigt das WLAN eine Anmeldeseite, melde dich dort an.
2. **Claude-App öffnen.** Du bist angemeldet? Dann erscheint dein Konto, und du
   siehst oben den Reiter **„Code“**.
3. **Systemcheck, falls der Ordner `pfefferminzia` schon auf deinem
   Gerät liegt.** Öffne ein Terminal (siehe `docs/INSTALL_WINDOWS.md` bzw.
   `docs/INSTALL_MAC.md`, Abschnitt „Das Terminal öffnen“). Im Ordner
   `pfefferminzia`:

   ```
   python check.py
   ```

   (Mac: `python3 check.py`.)

   Liegt der Ordner noch nicht da, entfällt dieser Punkt: Du holst ihn am
   Montag im ersten Drill zusammen mit Claude.
4. **Ergebnis lesen:** Jede Zeile beginnt mit OK, ACHTUNG oder FEHLER. Bei
   FEHLER: Hand heben und den **Support-Code** vom Ende der Ausgabe nennen.

**Bereit am Montag, wenn:** die Claude-App geöffnet und angemeldet ist, du den
Reiter „Code“ siehst und dein Handy für einen eventuellen Anmeldecode zur Hand
hast. Lief der Systemcheck, endet er ohne FEHLER.

**Bereit am Dienstag, wenn:** dasselbe gilt und der Ordner
`pfefferminzia` vom Montag noch in deinem Benutzerordner liegt. Warst
du am Montag nicht dabei, holt Claude ihn am Dienstag mit dem ersten Satz.

## Wenn etwas nicht klappt

- **Konto oder Einladung:** Schreib der Kursleitung noch in der Woche vorher.
- **Installation auf dem Gerät:** Die Anleitung steht in
  [INSTALL_WINDOWS.md](INSTALL_WINDOWS.md) bzw. [INSTALL_MAC.md](INSTALL_MAC.md).
- **GitHub ist gesperrt oder Git fehlt:** Es gibt einen Weg mit einer
  ZIP-Datei, siehe [OFFLINE_PAKET.md](OFFLINE_PAKET.md).
- **Am Tag selbst:** Hand heben. Zur Not arbeitest du zu zweit an einem Gerät
  („Buddy-Modus“), das ist im Workshop völlig in Ordnung.

## Beim ersten Öffnen in der Claude-App

**Am Montag** beginnst du in einer Sitzung im Ordner `tag1`. Den genauen
Einstieg mit dem ersten Satz findest du in `tag1/START.md`. Die App fragt,
**ob du dem Ordner vertraust**, und Claude fragt, bevor es einen Befehl
ausführt. Lies die Frage und erlaube sie.

**Am Dienstag** öffnest du eine neue Sitzung im Ordner `pfefferminzia`
(nicht `tag1`). Entferne vor der ersten Nachricht das Häkchen **„Worktree“**
unter dem Eingabefeld und schreibe: „Hol den neuesten Stand und starte die
Kommandozentrale. Ich bin in Drill 6.“ Stell vorher den Modus neben dem
Senden-Knopf auf **„Auto“**; dann fragt Claude nicht um Erlaubnis (im Modus
„Manuell“ einmal beim Holen: erlauben). Die App stellt zwei Rückfragen: **„Vertraust du diesem Ordner?“** und
ob die **Werkzeuge von „pfefferminzia“** verwendet werden dürfen. Beide Male
**Ja**. Ohne diese Zustimmung kann Claude die Werkzeuge nicht benutzen. Beim
allerersten Start fehlen sie ohnehin noch: Claude bittet dich dann, eine **neue
Sitzung im selben Ordner** zu öffnen (wieder ohne „Worktree“) und „weiter mit
Drill 6“ zu schreiben.

Der Ablauf des Workshops steht in `docs/WORKSHOP_AGENDA.md`.
