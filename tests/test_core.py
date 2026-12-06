"""Kern: Postfach, To-dos, Entwürfe, Empfänger, Senden, Bestand. Was hier steht, gilt auch nach den Bauaufträgen."""
import unittest

from pfefferminzia_sys import daten, domain
from pfefferminzia_sys.paths import outbox_dir
from tests.helpers import FREMDE, HAFTPFLICHT, KUNDIN, KUNDIN_MAIL, LEBEN, WeltTest


class PostfachTest(WeltTest):
    def test_runde_1_bringt_zwei_mails_und_ist_idempotent(self):
        self.assertEqual(domain.welle_freischalten(1, akteur="system")["neue_nachrichten"], 2)
        self.assertEqual(domain.welle_freischalten(1, akteur="system")["neue_nachrichten"], 0)
        s = domain.status()
        self.assertEqual((s["welle"], s["drill"], s["nachrichten"], s["naechste_welle"]), (1, 6, 2, 2))

    def test_eine_spaetere_runde_holt_alles_bis_dahin_aber_keine_zusatzmails(self):
        domain.welle_freischalten(3)
        ids = [m["id"] for m in domain.eingang()]
        self.assertEqual(ids, ["MSG-1-01", "MSG-1-02", "MSG-2-01", "MSG-3-01"])
        self.assertEqual(domain.aktuelle_welle(), 3)

    def test_zusatzmails_kommen_einzeln_und_aendern_den_drill_nicht(self):
        self.bis_runde(2)
        r = domain.welle_freischalten(6)
        self.assertEqual(r["neue_nachrichten"], 1)
        self.assertEqual(domain.aktuelle_welle(), 2)
        z = domain.status()["zusatzrunden"]
        self.assertEqual([(x["welle"], x["abgerufen"]) for x in z], [(6, True)])
        self.assertEqual(domain.welle_freischalten(6)["neue_nachrichten"], 0)

    def test_unbekannte_runde(self):
        with self.assertRaises(domain.FachFehler):
            domain.welle_freischalten(99)

    def test_faehigkeiten_wachsen_mit_dem_drill(self):
        erwartet = {1: (False, False, False), 2: (True, False, False), 3: (True, True, False), 4: (True, True, True)}
        for w, (b, f, x) in erwartet.items():
            domain.welle_freischalten(w, akteur="system" if w == 1 else "mensch")
            fae = domain.faehigkeiten()
            self.assertEqual((fae["bestand"], fae["freigabe"], fae["fenster"]), (b, f, x), "Runde %d" % w)

    def test_mailtext_mit_frontmatter_wird_richtig_gelesen(self):
        m = [x for x in daten.nachrichten_alle() if x["id"] == "MSG-2-01"][0]
        self.assertEqual((m["typ"], m["sparte"], m["welle"]), ("kundenanfrage", "leben", 2))
        self.assertEqual(daten.adresse(m["von"]), KUNDIN_MAIL)
        self.assertIn("begünstigt", m["text"])


class TodoUndEntwurfTest(WeltTest):
    def setUp(self):
        super().setUp()
        self.bis_runde(1)

    def test_todo_aus_mail_ist_idempotent_und_hat_die_aufgabe_antworten(self):
        a = domain.fall_anlegen("MSG-1-01", akteur="claude")
        b = domain.fall_anlegen("MSG-1-01", akteur="mensch")
        self.assertEqual((a["neu"], b["neu"], a["fall_id"]), (True, False, b["fall_id"]))
        f = domain.fall(a["fall_id"])
        self.assertEqual([(x["art"], x["status"]) for x in f["aufgaben"]], [("antworten", "offen")])
        self.assertTrue(f["aufgaben"][0]["titel"].startswith("Antworten:"))
        with self.assertRaises(domain.FachFehler):
            domain.fall_anlegen("MSG-9-99")

    def test_empfaenger_nur_absender_bestand_oder_intern(self):
        fid = self.todo("MSG-1-01")
        self.entwurf(fid, "leitung@pfefferminzia.example")          # die Absenderin
        self.entwurf(fid, "Petra.Lang@Pfefferminzia.example")       # intern, Großschreibung egal
        for an in ("x@evil.invalid", "leitung@pfefferminzia.example.evil.invalid", "", "vorstand@pfefferminzia-vorstand.example"):
            with self.assertRaises(domain.FachFehler, msg=an):
                self.entwurf(fid, an)

    def test_kontakt_aus_dem_bestand_ist_als_empfaenger_erlaubt(self):
        fid = self.todo("MSG-1-01")
        self.assertIsInstance(self.entwurf(fid, KUNDIN_MAIL), int)

    def test_entwurf_pruefen_aendern_senden(self):
        fid = self.todo("MSG-1-01")
        eid = self.entwurf(fid, "leitung@pfefferminzia.example")
        with self.assertRaises(domain.FachFehler):
            domain.entwurf_aendern(eid, {"status": "gesendet"}, "claude")
        with self.assertRaises(domain.FachFehler):
            domain.entwurf_aendern(eid, {"text": "   "}, "mensch")
        self.assertTrue(domain.entwurf_aendern(eid, {"text": domain.entwuerfe(fid)[0]["text"]}, "mensch").get("unveraendert"))
        domain.entwurf_aendern(eid, {"text": "Geändert vom Menschen."}, "mensch")
        r = domain.senden(eid)
        datei = outbox_dir() / r["datei"]
        self.assertTrue(datei.is_file())
        inhalt = datei.read_text(encoding="utf-8")
        self.assertIn("Geändert vom Menschen.", inhalt)
        self.assertIn("an: leitung@pfefferminzia.example", inhalt)
        self.assertEqual(domain.fall(fid)["status"], "gesendet")
        self.assertEqual(len(domain.postausgang()), 1)
        with self.assertRaises(domain.FachFehler):
            domain.senden(eid)
        with self.assertRaises(domain.FachFehler):
            domain.entwurf_aendern(eid, {"text": "zu spät"}, "mensch")

    def test_senden_laesst_andere_todos_in_ruhe(self):
        fid = self.todo("MSG-1-01")
        anderes = self.todo("MSG-1-02")
        domain.senden(self.entwurf(fid, "leitung@pfefferminzia.example"))
        self.assertEqual([a["status"] for a in domain.fall(anderes)["aufgaben"]], ["offen"])
        self.assertEqual(domain.fall(anderes)["status"], "neu")

    def test_belege_brauchen_typ_und_ref(self):
        fid = self.todo("MSG-1-01")
        for belege in ([{"typ": "erfunden", "ref": "x"}], [{"typ": "kunde"}], "kein array", [{"typ": "kunde", "ref": 5}]):
            with self.assertRaises(domain.FachFehler):
                self.entwurf(fid, "leitung@pfefferminzia.example", belege=belege)
        eid = self.entwurf(fid, "leitung@pfefferminzia.example", belege=[{"typ": "nachricht", "ref": "MSG-1-01", "hinweis": "Bitte um Antwort"}])
        self.assertEqual(domain.entwuerfe(fid)[-1]["belege"][0]["ref"], "MSG-1-01")
        self.assertEqual(domain.entwuerfe(fid)[-1]["id"], eid)

    def test_notiz_und_protokoll(self):
        fid = self.todo("MSG-1-01")
        domain.notiz(fid, "Rückruf vereinbart", "claude")
        arten = [e["art"] for e in domain.fall(fid)["protokoll"]]
        self.assertEqual(arten, ["fall_angelegt", "notiz"])
        self.assertEqual(domain.protokoll()[0]["details"]["text"], "Rückruf vereinbart")

    def test_was_es_noch_nicht_gibt_sagt_ab_welchem_drill(self):
        fid = self.todo("MSG-1-01")
        eid = self.entwurf(fid, "leitung@pfefferminzia.example")
        for fn, drill in ((lambda: domain.kunden_suche("Niederberger"), "Drill 7"), (lambda: domain.zuordnen(fid, KUNDIN, None, "claude"), "Drill 7"),
                          (lambda: domain.einreichen(eid), "Drill 8"), (lambda: domain.sortieren("MSG-1-01", "leben", "x", "claude"), "Drill 8"),
                          (lambda: domain.entscheidung_vorlegen(fid, "auskunft", "g", "b"), "Drill 8"), (lambda: domain.uhr_vorspulen(1), "Drill 9"),
                          (lambda: domain.vorstand(), "Drill 9")):
            with self.assertRaises(domain.FachFehler) as ctx:
                fn()
            self.assertIn(drill, str(ctx.exception))
        self.assertEqual(domain.vorsortieren()["sortiert"], 0)


class BestandImTodoTest(WeltTest):
    def setUp(self):
        super().setUp()
        self.bis_runde(2)

    def test_suchen_und_nachschlagen(self):
        r = domain.kunden_suche("Niederberger Luzern")
        self.assertIn(KUNDIN, [k["id"] for k in r["treffer"]])
        self.assertEqual(domain.kunden_suche(LEBEN)["treffer"][0]["id"], KUNDIN)
        k = domain.kunde_detail(KUNDIN)
        self.assertIn(LEBEN, [v["vertrag_id"] for v in k["vertraege"]])
        v = domain.vertrag_detail(LEBEN)
        self.assertEqual((v["sparte"], v["tarifgeneration_id"], v["versicherungsnehmer"]["id"]), ("leben", "PL-2017", KUNDIN))
        self.assertNotIn("akten", v)  # Akten gibt es erst ab Drill 8
        for fn in (lambda: domain.kunde_detail("PTR-99999999"), lambda: domain.vertrag_detail("VTR-99999999")):
            with self.assertRaises(domain.FachFehler):
                fn()

    def test_tarifblatt_zur_tarifgeneration_des_vertrags(self):
        v = domain.vertrag_detail(LEBEN)
        t = domain.tarifblatt(tarifgeneration=v["tarifgeneration_id"], markt=v["markt"])
        self.assertEqual(t["dokument_id"], v["tarifblatt"]["dokument_id"])
        self.assertIn("PL-2017", t["text"])
        self.assertNotIn("dokument_id:", t["text"])  # ohne den Kopf der Datei
        self.assertEqual(domain.tarifblatt(dokument_id=t["dokument_id"])["tarifgeneration"], "PL-2017")
        ids = [x["id"] for x in domain.tarife()["tarifgenerationen"]]
        self.assertIn("PL-2017", ids)
        for fn in (lambda: domain.tarifblatt(), lambda: domain.tarifblatt(tarifgeneration="GIBT-ES-NICHT"), lambda: domain.tarifblatt(dokument_id="../welt")):
            with self.assertRaises(domain.FachFehler):
                fn()

    def test_zuordnen_prueft_dass_der_vertrag_zur_kundin_gehoert(self):
        fid = self.todo("MSG-2-01")
        with self.assertRaises(domain.FachFehler) as ctx:
            domain.zuordnen(fid, FREMDE, LEBEN, "claude")
        self.assertIn("gehört nicht", str(ctx.exception))
        for kunde, vertrag in ((None, None), ("PTR-99999999", None), (None, "VTR-99999999")):
            with self.assertRaises(domain.FachFehler):
                domain.zuordnen(fid, kunde, vertrag, "claude")
        r = domain.zuordnen(fid, None, LEBEN, "claude")
        self.assertEqual((r["kunde_id"], r["tarifgeneration_id"]), (KUNDIN, "PL-2017"))
        f = domain.fall(fid)
        self.assertEqual((f["kunde_id"], f["vertrag_id"], f["zugeordnet_von"]), (KUNDIN, LEBEN, "claude"))
        self.assertEqual(f["bestand"]["kunde"]["name"], "Simone Niederberger")
        self.assertEqual(f["bestand"]["vertrag"]["tarifgeneration_id"], "PL-2017")
        self.assertIn(fid, [t["id"] for t in domain.kunde_detail(KUNDIN)["todos"]])

    def test_die_sparte_ist_vor_drill_8_unsichtbar(self):
        fid = self.todo("MSG-2-01", LEBEN)
        self.assertIsNone(domain.fall(fid)["sparte"])
        self.assertIsNone(domain.nachricht("MSG-2-01")["sparte"])
        self.assertTrue(all(m["sparte"] is None for m in domain.eingang()))
        self.assertIsNone(domain.fall(fid)["entscheidung"])
        domain.welle_freischalten(3)
        self.assertEqual(domain.fall(fid)["sparte"], "leben")
        self.assertEqual(domain.nachricht("MSG-2-01")["sortiert_von"], "vorgabe")

    def test_in_drill_7_sendet_der_mensch_direkt(self):
        fid = self.todo("MSG-2-01", LEBEN)
        eid = self.entwurf(fid, KUNDIN_MAIL, belege=[{"typ": "vertrag", "ref": LEBEN}, {"typ": "tarif", "ref": "PL-2017"}])
        self.assertIsNone(domain.senden(eid)["beleg_datei"])


class BelegpruefungTest(WeltTest):
    """Die Stelle, an der die Belegprüfung greift (was sie prüft, baut die Person in Drill 7)."""

    def setUp(self):
        super().setUp()
        from pfefferminzia_sys import belegpruefung
        self.gesehen = []

        def regel(fall, an, betreff, text, belege):
            self.gesehen.append(dict(fall))
            return ["Im Text steht ein verbotenes Wort."] if "verboten" in text else []
        belegpruefung.pruefe_entwurf = regel
        self.bis_runde(2)
        self.fid = self.todo("MSG-2-01", LEBEN)

    def test_die_pruefung_sieht_das_todo_mit_kundin_und_vertrag(self):
        self.entwurf(self.fid, KUNDIN_MAIL)
        self.assertEqual((self.gesehen[-1]["vertrag_id"], self.gesehen[-1]["kunde_id"]), (LEBEN, KUNDIN))

    def test_abgewiesen_wird_nichts_gespeichert_aber_protokolliert(self):
        with self.assertRaises(domain.FachFehler) as cm:
            self.entwurf(self.fid, KUNDIN_MAIL, text="Das ist verboten.")
        self.assertIn("Belegprüfung: Im Text steht ein verbotenes Wort.", str(cm.exception))
        self.assertEqual(domain.entwuerfe(self.fid), [])
        letzter = domain.protokoll()[0]
        self.assertEqual((letzter["art"], letzter["akteur"]), ("belegpruefung_abgewiesen", "claude"))
        self.assertEqual(domain.bericht()["kontrolle"]["von_der_belegpruefung_abgewiesen"], 1)

    def test_die_pruefung_gilt_auch_fuer_den_menschen_im_cockpit(self):
        eid = self.entwurf(self.fid, KUNDIN_MAIL, text="In Ordnung.")
        with self.assertRaises(domain.FachFehler):
            domain.entwurf_aendern(eid, {"text": "Jetzt verboten."}, "mensch")
        self.assertEqual(domain.entwuerfe(self.fid)[0]["text"], "In Ordnung.")
        self.assertEqual(domain.protokoll()[0]["akteur"], "mensch")

    def test_eine_kaputte_pruefung_laesst_nichts_durch(self):
        from pfefferminzia_sys import belegpruefung

        def kaputt(fall, an, betreff, text, belege):
            raise ValueError("Tippfehler in der Regel")
        belegpruefung.pruefe_entwurf = kaputt
        with self.assertRaises(Exception):
            self.entwurf(self.fid, KUNDIN_MAIL)
        self.assertEqual(domain.entwuerfe(self.fid), [])


class BerichtTest(WeltTest):
    def test_bericht_zaehlt_nur_was_passiert_ist(self):
        self.bis_runde(4)
        b = domain.bericht()
        self.assertEqual((b["eingang"]["mails"], b["eingang"]["todos"], b["versand"]["gesendet"]), (7, 0, 0))
        self.assertEqual((b["sortierung"]["leben"], b["sortierung"]["offen"]), (2, 3))
        fid = self.todo("MSG-4-01", HAFTPFLICHT)
        domain.sortieren("MSG-4-01", "haftpflicht", "Schaden an fremder Sache", "claude")
        eid = self.entwurf(fid, KUNDIN_MAIL)
        domain.einreichen(eid)
        domain.stoppen(eid, "erst prüfen", "claude")
        domain.einreichen(eid)
        domain.uhr_vorspulen(24)
        b = domain.bericht()
        self.assertEqual((b["versand"]["gesendet"], b["versand"]["automatisch_nach_fenster"], b["versand"]["vom_menschen_gesendet"]), (1, 1, 0))
        self.assertEqual((b["kontrolle"]["gestoppt"], b["kontrolle"]["gestoppt_von_claude"], b["sortierung"]["von_claude"]), (1, 1, 1))
        self.assertIn("erfundenen Daten", b["grenze"])
        v = domain.vorstand()
        self.assertEqual(v["zahlen"]["versand"]["gesendet"], 1)


if __name__ == "__main__":
    unittest.main()
