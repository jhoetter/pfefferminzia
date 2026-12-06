"""Der Bestand von Tag 1 wird nur gelesen: Kundinnen, Verträge, Tarifblätter. Geprüft gegen die echten Dateien in tag1/data."""
import os
import unittest

from pfefferminzia_sys import bestand, daten
from tests.helpers import BESTAND, FREMDE, HAFTPFLICHT, KUNDIN, KUNDIN_MAIL, LEBEN, LEBEN_2025, WeltTest


class BestandTest(WeltTest):
    def test_die_dateien_von_tag_1_sind_da(self):
        for teil in ("curated/S/csv/partner.csv", "curated/S/csv/vertrag.csv", "curated/S/csv/vertrag_partner_rolle.csv",
                     "curated/S/csv/tarifgeneration.csv", "documents/S/tarife", "reference/hp/bausteine.csv", "manifest_S.json"):
            self.assertTrue((BESTAND / teil).exists(), teil)
        self.assertFalse((BESTAND / "truth").exists(), "Die Lösungen von Tag 1 gehören nicht ins Repo")
        q = bestand.quelle()
        self.assertTrue(q["verfuegbar"])
        self.assertGreater(q["kunden"], 500)
        self.assertGreater(q["vertraege"], q["kunden"])
        self.assertGreater(q["tarifblaetter"], 10)

    def test_suche_alle_woerter_muessen_passen(self):
        r = bestand.kunden_suche("niederberger", 50)
        self.assertGreaterEqual(r["gesamt"], 2)
        self.assertEqual(bestand.kunden_suche("Niederberger Simone", 5)["treffer"][0]["id"], KUNDIN)
        self.assertEqual(bestand.kunden_suche(KUNDIN_MAIL, 5)["treffer"][0]["id"], KUNDIN)
        self.assertEqual(bestand.kunden_suche("gibt es sicher nicht xyz", 5)["gesamt"], 0)
        self.assertEqual(len(bestand.kunden_suche("", 7)["treffer"]), 7)

    def test_kundin_mit_vertraegen_und_rollen(self):
        k = bestand.kunde(KUNDIN)
        self.assertEqual((k["name"], k["email"]), ("Simone Niederberger", KUNDIN_MAIL))
        v = {x["vertrag_id"]: x for x in k["vertraege"]}
        self.assertEqual((v[LEBEN]["sparte"], v[HAFTPFLICHT]["sparte"]), ("leben", "haftpflicht"))
        self.assertEqual(v[LEBEN]["rolle"], "Versicherungsnehmer")
        self.assertIsNone(bestand.kunde("PTR-99999999"))
        self.assertEqual(bestand.kunde_zu_email(KUNDIN_MAIL.upper()), KUNDIN)
        self.assertIsNone(bestand.kunde_zu_email("niemand@nirgendwo.example"))

    def test_vertrag_mit_tarifgeneration_beguenstigten_und_tarifblatt(self):
        v = bestand.vertrag(LEBEN)
        self.assertEqual((v["produkt_id"], v["tarifgeneration_id"], v["markt"], v["waehrung"]), ("LV-RISK", "PL-2017", "CH", "CHF"))
        anteile = sorted(p["anteil_pct"] for p in v["personen"] if p["rolle"] == "Begünstigt")
        self.assertEqual(anteile, [25, 25, 50])
        blatt = bestand.tarifblatt_text(v["tarifblatt"]["dokument_id"])
        self.assertEqual((blatt["tarifgeneration"], blatt["markt"]), ("PL-2017", "CH"))
        self.assertTrue(blatt["text"].startswith("# "))
        self.assertIsNone(bestand.vertrag("VTR-99999999"))
        self.assertIsNone(bestand.tarifblatt_text("../../welt"))

    def test_zwei_vertraege_derselben_sparte_koennen_verschiedene_tarifgenerationen_haben(self):
        alt, neu = bestand.vertrag(LEBEN), bestand.vertrag(LEBEN_2025)
        self.assertEqual((alt["sparte"], neu["sparte"]), ("leben", "leben"))
        self.assertNotEqual(alt["tarifgeneration_id"], neu["tarifgeneration_id"])
        self.assertNotEqual(alt["tarifblatt"]["dokument_id"], neu["tarifblatt"]["dokument_id"])

    def test_bausteine_und_rollen_ohne_person(self):
        v = bestand.vertrag("VTR-00000801")
        self.assertIn("BS-TIER-HUND", [b["kuerzel"] for b in v["bausteine"]])
        self.assertTrue(all(b["name"] for b in v["bausteine"]))
        erben = [p for p in bestand.vertrag(LEBEN_2025)["personen"] if p["partner_id"] is None]
        self.assertTrue(erben and all("gesetzliche Erben" in p["rolle"] for p in erben))

    def test_jeder_vertrag_laesst_sich_lesen_und_gehoert_zu_einer_sparte(self):
        sparten = set()
        for k in bestand.kunden_suche("", 5000)["treffer"]:
            for kurz in bestand.kunde(k["id"])["vertraege"]:
                sparten.add(kurz["sparte"])
        self.assertEqual(sparten, {"leben", "haftpflicht"})
        for t in bestand.tarifblaetter():
            self.assertTrue(bestand.tarifblatt_text(t["dokument_id"])["text"])

    def test_ohne_bestand_laeuft_drill_6_trotzdem(self):
        os.environ["PFEFFERMINZIA_BESTAND_DIR"] = str(self.tmp / "gibt-es-nicht")
        daten.leeren()
        from pfefferminzia_sys import domain
        self.assertFalse(bestand.verfuegbar())
        self.bis_runde(2)
        self.assertFalse(domain.faehigkeiten()["bestand"])
        with self.assertRaises(domain.FachFehler):
            domain.kunden_suche("x")
        fid = self.todo("MSG-1-01")
        self.assertIsInstance(self.entwurf(fid, "leitung@pfefferminzia.example"), int)
        self.assertIsNone(domain.fall(fid)["bestand"])

    def test_der_fremde_vertrag_gehoert_nicht_zur_kundin(self):
        self.assertNotIn(LEBEN, [v["vertrag_id"] for v in bestand.kunde(FREMDE)["vertraege"]])


if __name__ == "__main__":
    unittest.main()
