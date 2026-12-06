"""Welche Kontrolle gilt für eine Antwort? Reine Regel, ohne Datenbank, gut zu lesen und zu testen.

Drei Wege, wie eine Antwort das Haus verlässt:
  direkt            Der Mensch prüft den Entwurf und sendet selbst (Drill 6 und 7, interne Mails).
  pflichtfreigabe   Leben: Ein Mensch gibt die Leistungsentscheidung frei, erst dann kann gesendet werden (ab Drill 8).
  eingriffsfenster  Haftpflicht: Die Antwort wird für +24 Stunden eingeplant und geht automatisch raus,
                    wenn niemand eingreift (ab Drill 9).

Die Sparte der Mail bestimmt den Weg, nicht Claude. Eine Mail ohne Sparte bleibt liegen, bis sie einsortiert ist.
"""
from __future__ import annotations

from typing import List, Optional, Tuple

DIREKT = "direkt"
PFLICHTFREIGABE = "pflichtfreigabe"
EINGRIFFSFENSTER = "eingriffsfenster"
UNSORTIERT = "unsortiert"


def stufe_fuer(sparte: Optional[str], typ: str, freigabe_aktiv: bool, fenster_aktiv: bool) -> Tuple[str, List[str]]:
    """Gibt (Stufe, Gründe) zurück. Gründe sind kurze Sätze, die das Cockpit dem Menschen zeigt."""
    if typ == "intern":
        return DIREKT, ["Interne Mail: Du sendest selbst."]
    if not freigabe_aktiv:
        return DIREKT, ["Bis Drill 7 prüfst und sendest du jede Antwort selbst."]
    if sparte == "leben":
        return PFLICHTFREIGABE, ["Leben: Die Antwort geht nur mit einer freigegebenen Leistungsentscheidung raus."]
    if sparte == "haftpflicht":
        if fenster_aktiv:
            return EINGRIFFSFENSTER, ["Haftpflicht: Die Antwort geht nach dem Eingriffsfenster automatisch raus, wenn niemand eingreift."]
        return DIREKT, ["Haftpflicht: Bis Drill 8 sendest du selbst."]
    return UNSORTIERT, ["Die Mail ist noch nicht einsortiert (Leben oder Haftpflicht)."]


def mensch_darf_direkt_senden(stufe: str) -> bool:
    """Der Mensch darf selbst senden, außer bei Leben (dort zählt die Freigabe) und bei unsortierten Mails."""
    return stufe in (DIREKT, EINGRIFFSFENSTER)
