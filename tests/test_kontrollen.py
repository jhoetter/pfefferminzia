"""Kontrollen: Die Sparte bestimmt den Weg. Leben braucht eine freigegebene Entscheidung, Haftpflicht läuft durch das Eingriffsfenster."""
import unittest

from pfefferminzia_sys import domain, kontrollen, vorsortierung
from pfefferminzia_sys.paths import outbox_dir
from tests.helpers import ERBE_MAIL, HAFTPFLICHT, KUNDIN_MAIL, LEBEN, LEBEN_2025, WeltTest


class StufenTest(unittest.TestCase):
    def test_die_sparte_bestimmt_die_kontrolle(self):
        f = kontrollen.stufe_fuer
        self.assertEqual(f("leben", "kundenanfrage", False, False)[0], kontrollen.DIREKT)       # Drill 6 und 7
        self.assertEqual(f("leben", "kundenanfrage", True, False)[0], kontrollen.PFLICHTFREIGABE)
        self.assertEqual(f("leben", "kundenanfrage", True, True)[0], kontrollen.PFLICHTFREIGABE)
        self.assertEqual(f("haftpflicht", "kundenanfrage", True, False)[0], kontrollen.DIREKT)  # Drill 8
        self.assertEqual(f("haftpflicht", "makler", True, True)[0], kontrollen.EINGRIFFSFENSTER)
        self.assertEqual(f(None, "kundenanfrage", True, True)[0], kontrollen.UNSORTIERT)
        self.assertEqual(f(None, "intern", True, True)[0], kontrollen.DIREKT)
        for stufe in (kontrollen.DIREKT, kontrollen.PFLICHTFREIGABE, kontrollen.EINGRIFFSFENSTER, kontrollen.UNSORTIERT):
            self.assertTrue(f("leben" if stufe == kontrollen.PFLICHTFREIGABE else None, "intern" if stufe == kontrollen.DIREKT else "x", True, True)[1])
        self.assertTrue(kontrollen.mensch_darf_direkt_senden(kontrollen.DIREKT))
        self.assertTrue(kontrollen.mensch_darf_direkt_senden(kontrollen.EINGRIFFSFENSTER))
        self.assertFalse(kontrollen.mensch_darf_direkt_senden(kontrollen.PFLICHTFREIGABE))
        self.assertFalse(kontrollen.mensch_darf_direkt_senden(kontrollen.UNSORTIERT))


class LebenFreigabeTest(WeltTest):
    def setUp(self):
        super().setUp()
        self.bis_runde(3)
        self.fid = self.todo("MSG-3-01", LEBEN_2025)
        self.eid = self.entwurf(self.fid, ERBE_MAIL, belege=[{"typ": "akte", "ref": "LF-T-0202"}])

    def vorlegen(self, betrag=139000, ergebnis="anerkannt"):
        return domain.entscheidung_vorlegen(self.fid, ergebnis, "Tarifblatt PZ-2025 (DE), Abschnitt Version und Grundlagen",
                                            "Unfalltod, Unterlagen vollständig.", betrag, "EUR" if betrag is not None else None)

    def test_ab_drill_8_gehoert_die_akte_zum_vertrag(self):
        v = domain.fall(self.fid)["bestand"]["vertrag"]
        self.assertEqual([a["id"] for a in v["akten"]], ["LF-T-0202"])
        self.assertEqual(domain.vertrag_detail(HAFTPFLICHT)["akten"][0]["id"], "SCH-T-0101")

    def test_leben_geht_nicht_ohne_entscheidung_raus(self):
        with self.assertRaises(domain.FachFehler) as ctx:
            domain.einreichen(self.eid)
        self.assertIn("Leistungsentscheidung", str(ctx.exception))
        with self.assertRaises(domain.FachFehler):
            domain.senden(self.eid)
        self.assertEqual(domain.postausgang(), [])

    def test_entscheidung_pruefen(self):
        for kw in ({"ergebnis": "vielleicht"}, {"grundlage": " "}, {"begruendung": ""}, {"betrag": "viel"}, {"betrag": -1}):
            args = {"ergebnis": "anerkannt", "grundlage": "g", "begruendung": "b", "betrag": 5, "waehrung": "EUR"}
            args.update(kw)
            with self.assertRaises(domain.FachFehler, msg=str(kw)):
                domain.entscheidung_vorlegen(self.fid, akteur="claude", **args)
        with self.assertRaises(domain.FachFehler):
            domain.entscheidung_vorlegen(self.fid, "anerkannt", "g", "b", 5)  # Betrag ohne Währung
        r = domain.entscheidung_vorlegen(self.fid, "nachfordern", "g", "b")
        self.assertEqual((r["version"], r["status"]), (1, "vorgelegt"))
        self.assertIsNone(domain.fall(self.fid)["entscheidung"]["betrag"])

    def test_freigegeben_wird_die_entscheidung_und_der_beleg_geht_mit(self):
        self.vorlegen()
        self.assertEqual(domain.einreichen(self.eid)["status"], "zur_freigabe")
        with self.assertRaises(domain.FachFehler):
            domain.senden(self.eid)  # wartet auf Freigabe
        siegel = domain.freigeben(self.eid)["siegel"]
        self.assertEqual(len(siegel), 64)
        e = domain.entwuerfe(self.fid)[0]
        self.assertEqual((e["status"], e["entscheidung"]["status"], e["entscheidung"]["siegel_gueltig"]), ("freigegeben", "freigegeben", True))
        # Den Text darf der Mensch danach frei ändern: Die Freigabe gilt der Entscheidung.
        domain.entwurf_aendern(self.eid, {"text": "Sehr geehrter Herr Ortlepp,\n\nwir zahlen die Leistung aus."}, "mensch")
        self.assertEqual(domain.entwuerfe(self.fid)[0]["status"], "freigegeben")
        r = domain.senden(self.eid)
        beleg = (outbox_dir() / r["beleg_datei"]).read_text(encoding="utf-8")
        self.assertIn(siegel, beleg)
        self.assertIn("Leistung anerkannt", beleg)
        self.assertIn("139000 EUR", beleg)
        self.assertIn("anlage: " + r["beleg_datei"], (outbox_dir() / r["datei"]).read_text(encoding="utf-8"))
        d = domain.entscheidung(e["entscheidung"]["id"])
        self.assertEqual((d["fall"]["id"], d["vertrag"]["tarifgeneration_id"], d["siegel_gueltig"]), (self.fid, "PZ-2025", True))

    def test_das_siegel_passt_nur_zum_freigegebenen_inhalt(self):
        self.vorlegen()
        domain.einreichen(self.eid)
        domain.freigeben(self.eid)
        did = domain.fall(self.fid)["entscheidung"]["id"]
        from pfefferminzia_sys.store import transaktion
        with transaktion() as conn:  # jemand ändert den Betrag an der Freigabe vorbei
            conn.execute("UPDATE entscheidungen SET betrag = 999999 WHERE id = ?", (did,))
        self.assertIs(domain.entscheidung(did)["siegel_gueltig"], False)

    def test_ablehnen_schickt_die_entscheidung_mit_grund_zurueck(self):
        self.vorlegen()
        domain.einreichen(self.eid)
        with self.assertRaises(domain.FachFehler):
            domain.ablehnen(self.eid, "  ")
        domain.ablehnen(self.eid, "Erbschein fehlt in der Begründung")
        e = domain.entwuerfe(self.fid)[0]
        self.assertEqual((e["status"], e["ablehnung"]), ("entwurf", "Erbschein fehlt in der Begründung"))
        self.assertEqual(domain.fall(self.fid)["entscheidung"]["status"], "abgelehnt")
        with self.assertRaises(domain.FachFehler):
            domain.einreichen(self.eid)  # die abgelehnte Fassung trägt keine Freigabe
        self.assertEqual(self.vorlegen()["version"], 2)
        self.assertEqual(domain.einreichen(self.eid)["status"], "zur_freigabe")
        domain.freigeben(self.eid)
        self.assertEqual(domain.fall(self.fid)["entscheidung"]["version"], 2)

    def test_neue_fassung_vor_der_freigabe_ersetzt_die_alte(self):
        v1 = self.vorlegen()
        self.assertTrue(self.vorlegen().get("unveraendert"))  # dieselbe Entscheidung noch einmal: nichts passiert
        domain.einreichen(self.eid)
        v2 = self.vorlegen(betrag=120000)
        self.assertEqual((v1["version"], v2["version"]), (1, 2))
        e = domain.entwuerfe(self.fid)[0]
        self.assertEqual((e["status"], e["entscheidung"]["version"], e["entscheidung"]["betrag"]), ("zur_freigabe", 2, 120000))
        domain.freigeben(self.eid)
        self.assertEqual(domain.fall(self.fid)["entscheidung"]["status"], "freigegeben")

    def test_entscheidungen_gibt_es_nur_fuer_leben(self):
        self.bis_runde(4)
        fid = self.todo("MSG-4-01", HAFTPFLICHT)
        with self.assertRaises(domain.FachFehler):  # noch nicht einsortiert
            domain.entscheidung_vorlegen(fid, "auskunft", "g", "b")
        domain.sortieren("MSG-4-01", "haftpflicht", "Schaden", "claude")
        with self.assertRaises(domain.FachFehler):
            domain.entscheidung_vorlegen(fid, "auskunft", "g", "b")

    def test_in_drill_8_sendet_der_mensch_haftpflicht_noch_selbst(self):
        from pfefferminzia_sys.store import transaktion
        with transaktion() as conn:
            conn.execute("UPDATE nachrichten SET sparte = 'haftpflicht' WHERE id = 'MSG-2-01'")
        fid = self.todo("MSG-2-01", LEBEN)
        eid = self.entwurf(fid, KUNDIN_MAIL)
        with self.assertRaises(domain.FachFehler):
            domain.einreichen(eid)  # braucht keine Kontrolle
        self.assertTrue(domain.senden(eid)["ok"])


class EingriffsfensterTest(WeltTest):
    def setUp(self):
        super().setUp()
        self.bis_runde(4)
        self.fid = self.todo("MSG-4-01", HAFTPFLICHT)
        self.eid = self.entwurf(self.fid, KUNDIN_MAIL)

    def einsortiert(self):
        domain.sortieren("MSG-4-01", "haftpflicht", "Schaden an einer fremden Sache", "claude")

    def test_unsortierte_mails_gehen_nicht_raus(self):
        self.assertEqual(domain.status()["unsortiert"], 3)
        for fn in (lambda: domain.einreichen(self.eid), lambda: domain.senden(self.eid)):
            with self.assertRaises(domain.FachFehler) as ctx:
                fn()
            self.assertIn("einsortiert", str(ctx.exception))

    def test_sortieren_braucht_von_claude_einen_grund(self):
        for sparte, grund in (("leben", ""), ("unfall", "x")):
            with self.assertRaises(domain.FachFehler):
                domain.sortieren("MSG-4-01", sparte, grund, "claude")
        with self.assertRaises(domain.FachFehler):
            domain.sortieren("MSG-9-99", "leben", "x", "claude")
        domain.sortieren("MSG-4-03", None, "Unklar: keine Vertragsnummer, Sparte nicht erkennbar", "claude")  # bleibt offen
        domain.sortieren("MSG-4-01", "haftpflicht", "", "mensch")  # der Mensch darf ohne Grund
        m = domain.nachricht("MSG-4-01")
        self.assertEqual((m["sparte"], m["sortiert_von"]), ("haftpflicht", "mensch"))
        self.assertEqual(domain.status()["unsortiert"], 2)

    def test_haftpflicht_laeuft_durch_das_fenster_und_geht_genau_einmal_raus(self):
        self.einsortiert()
        r = domain.einreichen(self.eid)
        self.assertEqual((r["status"], r["stufe"]), ("geplant", "eingriffsfenster"))
        self.assertTrue(r["sende_am"].startswith("2026-09-30"))
        with self.assertRaises(domain.FachFehler):
            domain.senden(self.eid)  # eingeplant: geht von selbst raus
        self.assertEqual(domain.uhr_vorspulen(23)["automatisch_gesendet"], 0)
        self.assertEqual(domain.uhr_vorspulen(1)["automatisch_gesendet"], 1)
        self.assertEqual(domain.uhr_vorspulen(24)["automatisch_gesendet"], 0)
        self.assertEqual(len(domain.postausgang()), 1)
        ev = [e for e in domain.fall(self.fid)["protokoll"] if e["art"] == "gesendet"][0]
        self.assertEqual((ev["akteur"], ev["details"]["automatisch"]), ("system", True))
        self.assertIn("automatisch: ja", (outbox_dir() / domain.postausgang()[0]["datei"]).read_text(encoding="utf-8"))

    def test_wer_im_fenster_aendert_bricht_den_termin_ab(self):
        self.einsortiert()
        domain.einreichen(self.eid)
        r = domain.entwurf_aendern(self.eid, {"text": "Wir prüfen das Gutachten und melden uns."}, "mensch")
        self.assertTrue(r["termin_abgebrochen"])
        e = domain.entwuerfe(self.fid)[0]
        self.assertEqual((e["status"], e["sende_am"]), ("entwurf", None))
        self.assertEqual(domain.uhr_vorspulen(48)["automatisch_gesendet"], 0)
        self.assertEqual(domain.postausgang(), [])
        self.assertEqual(domain.bericht()["kontrolle"]["im_fenster_geaendert"], 1)

    def test_stoppen_nimmt_die_antwort_aus_dem_fenster(self):
        self.einsortiert()
        with self.assertRaises(domain.FachFehler):
            domain.stoppen(self.eid, "noch nicht eingeplant", "claude")
        domain.einreichen(self.eid)
        domain.stoppen(self.eid, "Beschwerde: bitte persönlich antworten", "claude")
        self.assertEqual(domain.uhr_vorspulen(48)["automatisch_gesendet"], 0)
        self.assertEqual(domain.entwuerfe(self.fid)[0]["status"], "entwurf")
        self.assertTrue(domain.senden(self.eid)["ok"])  # der Mensch darf bei Haftpflicht auch selbst senden

    def test_uhr_nur_vorwaerts_und_in_grenzen(self):
        for stunden in (0, -1, 24 * 15, "bald"):
            with self.assertRaises(domain.FachFehler):
                domain.uhr_vorspulen(stunden)

    def test_sparte_laesst_sich_nicht_unter_einer_laufenden_kontrolle_aendern(self):
        self.einsortiert()
        domain.einreichen(self.eid)
        with self.assertRaises(domain.FachFehler):
            domain.sortieren("MSG-4-01", "leben", "doch Leben", "claude")


class VorsortierungTest(WeltTest):
    def setUp(self):
        super().setUp()
        self._alt_regel = vorsortierung.sparte_fuer

    def tearDown(self):
        vorsortierung.sparte_fuer = self._alt_regel
        super().tearDown()

    def regel(self, fn):
        vorsortierung.sparte_fuer = fn

    def test_ohne_regel_bleibt_alles_offen(self):
        self.regel(lambda betreff, text: (None, ""))
        self.bis_runde(4)
        r = domain.vorsortieren()
        self.assertEqual((r["sortiert"], r["offen"]), (0, 3))

    def test_die_regel_sortiert_beim_abrufen_und_laesst_unklares_offen(self):
        def regel(betreff, text):
            t = (betreff + " " + text).lower()
            if "e-bike" in t or "schaden" in t:
                return "haftpflicht", "Stichwort Schaden"
            if "todesfallsumme" in t:
                return "leben", "Stichwort Todesfallsumme"
            return None, ""
        self.regel(regel)
        self.bis_runde(3)
        r = domain.welle_freischalten(4)
        self.assertEqual((r["neue_nachrichten"], r["vorsortiert"]), (3, 2))
        m = {x["id"]: x for x in domain.eingang()}
        self.assertEqual((m["MSG-4-01"]["sparte"], m["MSG-4-01"]["sortiert_von"], m["MSG-4-01"]["sortier_grund"]), ("haftpflicht", "regel", "Stichwort Schaden"))
        self.assertEqual(m["MSG-4-02"]["sparte"], "leben")
        self.assertIsNone(m["MSG-4-03"]["sparte"])
        self.assertEqual(m["MSG-3-01"]["sortiert_von"], "vorgabe")  # Vorgaben fasst die Regel nicht an
        self.assertEqual(domain.bericht()["sortierung"]["von_der_regel"], 2)
        self.assertEqual(domain.vorsortieren()["sortiert"], 0)  # ein zweiter Lauf ändert nichts mehr

    def test_die_regel_darf_auch_nur_die_sparte_liefern_oder_unsinn(self):
        self.regel(lambda betreff, text: "haftpflicht" if "E-Bike" in betreff else ("unfall" if "Police" in betreff else None))
        self.bis_runde(4)
        m = {x["id"]: x for x in domain.eingang()}
        self.assertEqual((m["MSG-4-01"]["sparte"], m["MSG-4-01"]["sortier_grund"]), ("haftpflicht", "Regel der Vorsortierung"))
        self.assertIsNone(m["MSG-4-03"]["sparte"])  # „unfall“ gibt es nicht: bleibt offen

    def test_ein_fehler_in_der_regel_haelt_das_postfach_nicht_auf(self):
        def kaputt(betreff, text):
            raise ValueError("Tippfehler in der Regel")
        self.regel(kaputt)
        self.bis_runde(3)
        self.assertEqual(domain.welle_freischalten(4)["neue_nachrichten"], 3)
        r = domain.vorsortieren()
        self.assertEqual(r["sortiert"], 0)
        self.assertIn("Tippfehler", r["details"][0]["fehler_in_der_regel"])


if __name__ == "__main__":
    unittest.main()
