"""`reset` leert den lokalen Stand, auch wenn die Datenbankdatei gerade von der Kommandozentrale benutzt wird."""
import unittest

from pfefferminzia_sys import cli, domain
from pfefferminzia_sys.paths import outbox_dir
from tests.helpers import ERBE_MAIL, LEBEN_2025, WeltTest


class ResetTest(WeltTest):
    def test_reset_leert_alles_und_ruft_runde_1_neu_ab(self):
        self.bis_runde(3)
        domain.welle_freischalten(6)
        fid = self.todo("MSG-3-01", LEBEN_2025)
        eid = self.entwurf(fid, ERBE_MAIL)
        domain.entscheidung_vorlegen(fid, "anerkannt", "Tarifblatt PZ-2025", "Unterlagen vollständig.", 139000, "EUR")
        domain.einreichen(eid)
        domain.freigeben(eid)
        domain.senden(eid)
        self.assertEqual(len(list(outbox_dir().glob("*.md"))), 2)  # Antwort und Beleg
        self.assertEqual(cli.main(["reset"]), 1)  # ohne --yes passiert nichts
        self.assertEqual(domain.status()["faelle"], 1)
        self.assertEqual(cli.main(["reset", "--yes"]), 0)
        s = domain.status()
        self.assertEqual((s["faelle"], s["gesendet"], s["welle"], s["nachrichten"]), (0, 0, 1, 2))
        self.assertEqual([z["abgerufen"] for z in s["zusatzrunden"]], [False])
        self.assertEqual(list(outbox_dir().glob("*.md")), [])
        # Nummern beginnen wieder bei 1
        self.assertEqual(domain.fall_anlegen("MSG-1-02")["fall_id"], 1)


if __name__ == "__main__":
    unittest.main()
