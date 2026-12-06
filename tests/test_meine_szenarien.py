"""Deine eigenen Prüfszenarien für das, was du in den Drills baust.

Jedes Szenario ist ein Satz „Wenn …, dann …“ und eine kurze Prüfung dazu. Claude ergänzt sie hier, wenn ihr
gemeinsam festgelegt habt, was gelten soll und was nie passieren darf. Anders als die Szenarien des Gerüsts
laufen diese mit deinen gebauten Regeln (`EIGENER_BAU = True`).

Die kleine Übungswelt der Szenarien (tests/helpers.py): MSG-1-01 und MSG-1-02 sind interne Mails, MSG-2-01 und
MSG-3-01 Lebensanfragen, MSG-4-01 bis MSG-4-03 kommen unsortiert an. Kundinnen und Verträge stammen aus dem
echten Bestand von Tag 1.
"""
import unittest

from pfefferminzia_sys import domain
from tests.helpers import WeltTest


class MeineSzenarien(WeltTest):
    EIGENER_BAU = True

    def test_wenn_ich_eine_mail_zum_todo_mache_dann_gibt_es_die_aufgabe_antworten(self):
        """Beispiel, wie ein Szenario aussieht. Deine eigenen kommen darunter."""
        self.bis_runde(1)
        todo = self.todo("MSG-1-01")
        self.assertEqual([a["titel"][:9] for a in domain.fall(todo)["aufgaben"]], ["Antworten"])


if __name__ == "__main__":
    unittest.main()
