"""Belegprüfung (Drill 7): Ein Entwurf darf nichts behaupten, was nicht zum Bestand passt.

Beim Speichern eines Entwurfs (von Claude oder vom Menschen im Cockpit) wird hier geprüft. Die Funktion gibt eine
Liste von Problemen zurück (leer = in Ordnung). Ein Problem ist ein kurzer Satz, den die Sachbearbeitung versteht.

DRILL 7 (Bauauftrag): Die Funktion ist absichtlich noch leer. Teilnehmende legen mit Claude fest, was gelten soll,
zum Beispiel: Nennt der Entwurf eine Tarifgeneration (etwa PL-2012), die nicht zum zugeordneten Vertrag gehört
(PL-2017), wird er mit einer klaren Meldung abgewiesen. Ein Entwurf mit der richtigen Tarifgeneration und ein
Entwurf ganz ohne Tarifangabe bleiben erlaubt.

Hilfen: `bestand.vertrag(vertrag_id)` liefert den Vertrag mit `tarifgeneration_id`, `bestand.tarifgenerationen()`
alle bekannten Tarifgenerationen, `bestand.kunde(kunde_id)` die Kundin oder den Kunden.
"""
from __future__ import annotations

from typing import Any, Dict, List

from . import bestand  # noqa: F401  (wird im Bauauftrag gebraucht)


def pruefe_entwurf(fall: Dict[str, Any], an: str, betreff: str, text: str, belege: List[Dict[str, str]]) -> List[str]:
    """`fall` ist das To-do mit `kunde_id` und `vertrag_id` (beide leer, solange nichts zugeordnet ist)."""
    return []
