"""Menschen-Aktionen laufen nur im Cockpit, solange die Person es nicht anders entscheidet.

Senden, Freigeben, Ablehnen, Übungsuhr vorspulen und spätere Runden abrufen sind Entscheidungen des Menschen. Das
Cockpit schaltet sie beim Start frei (`freischalten`); in jedem anderen Prozess, zum Beispiel einem Python-Skript, das
Claude startet, werfen die Funktionen einen Fehler. Das ist keine Sicherheitsgrenze gegen jemanden, der den Code absichtlich
ändert, sondern verhindert den versehentlichen Abkürzer: Ein Umgehen wäre eine bewusste, sichtbare Handlung.

Die Person darf das ändern. Was Claude zusätzlich selbst darf, steht in CLAUDE_DARF; dazu gehört ein Werkzeug, das die
Aktion mit akteur="claude" aufruft (damit das Protokoll zeigt, wer es war). Die Prüfszenarien richten sich nach dieser Liste.

Ausnahmen: Die Tests und die Akzeptanzprüfung setzen PFEFFERMINZIA_MENSCH=1, die Kommandozeile der Person (`welle`) schaltet selbst frei.
"""
from __future__ import annotations

import os

# Was Claude zusätzlich selbst darf. Im Ausgangsstand nichts: Claude bereitet vor, der Mensch löst aus.
# Möglich: "Senden", "Freigeben", "Ablehnen", "Die Uhr vorspulen", "Weitere Mails abrufen", "Automatisches Senden".
# Beispiel, wenn Claude senden soll: CLAUDE_DARF = {"Senden"}
CLAUDE_DARF = set()

_frei = False


def freischalten() -> None:
    global _frei
    _frei = True


def erlaubt() -> bool:
    return _frei or os.environ.get("PFEFFERMINZIA_MENSCH") == "1"


def pruefen(was: str) -> None:
    if was in CLAUDE_DARF:
        return
    if not erlaubt():
        from .domain import FachFehler  # spät importieren: domain importiert dieses Modul
        raise FachFehler("%s kann nur der Mensch im Cockpit. In einem anderen Programm ist das gesperrt." % was)
