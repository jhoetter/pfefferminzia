"""Vorsortierung (Drill 9): In welchen Arbeitskorb gehört eine neue Mail, Leben oder Haftpflicht?

Die Regel läuft, sobald neue Mails im Postfach ankommen, und auf Wunsch noch einmal über alle Mails, die noch
nicht einsortiert sind. Sie gibt die Sparte und einen kurzen Grund zurück. Der Grund steht später im Cockpit
und im Protokoll, damit jeder sieht, warum die Mail dort gelandet ist.

DRILL 9 (Bauauftrag): Die Regel ist absichtlich noch leer, jede neue Mail bleibt unsortiert liegen.
Teilnehmende legen mit Claude fest, woran man Leben und Haftpflicht erkennt und was bei Unklarheit passiert
(zum Beispiel: Passt nichts oder beides, bleibt die Mail offen, und ein Mensch oder Claude entscheidet).
"""
from __future__ import annotations

from typing import Optional, Tuple


def sparte_fuer(betreff: str, text: str) -> Tuple[Optional[str], str]:
    """Gibt ("leben" | "haftpflicht" | None, Grund) zurück. None heißt: bleibt offen."""
    return None, ""
