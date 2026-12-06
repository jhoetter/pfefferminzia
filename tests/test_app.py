import json
import os
import threading
import unittest
from http.client import HTTPConnection
from urllib.parse import quote

from tests.helpers import ERBE_MAIL, HAFTPFLICHT, KUNDIN, KUNDIN_MAIL, LEBEN, LEBEN_2025, WeltTest
from pfefferminzia_sys import app, domain


class AppTest(WeltTest):
    def setUp(self):
        super().setUp()
        domain.welle_freischalten(1, akteur="system")
        self.srv = app.Server(("127.0.0.1", 0))
        self.srv.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        super().tearDown()

    def anfrage(self, methode, pfad, body=None, header=None):
        c = HTTPConnection("127.0.0.1", self.srv.port, timeout=10)
        h = {"Host": "127.0.0.1:%d" % self.srv.port}
        h.update(header or {})
        c.request(methode, pfad, body=json.dumps(body).encode("utf-8") if body is not None else None, headers=h)
        r = c.getresponse()
        data = r.read()
        c.close()
        return r.status, data

    def get(self, pfad):
        s, d = self.anfrage("GET", pfad)
        return s, json.loads(d)

    def post(self, pfad, body, token=True, **header):
        h = {"Content-Type": "application/json"}
        if token:
            h["X-Pfefferminzia-Token"] = self.srv.token
        h.update(header)
        s, d = self.anfrage("POST", pfad, body, h)
        return s, json.loads(d)

    def test_laeuft_schon_wird_trotz_proxy_einstellung_erkannt(self):
        from unittest import mock
        with mock.patch.dict(os.environ, {"HTTP_PROXY": "http://127.0.0.1:9", "http_proxy": "http://127.0.0.1:9"}):
            info = app.laeuft_schon(self.srv.port)
        self.assertIsNotNone(info)
        self.assertEqual(info["service"], "pfefferminzia-sys")

    def test_token_bleibt_nach_neustart_gleich(self):
        zweiter = app.Server(("127.0.0.1", 0))
        try:
            self.assertEqual(zweiter.token, self.srv.token)
        finally:
            zweiter.server_close()

    def test_health_und_index_mit_token(self):
        s, d = self.get("/api/health")
        self.assertEqual((s, d["service"]), (200, "pfefferminzia-sys"))
        s, d = self.anfrage("GET", "/")
        self.assertEqual(s, 200)
        self.assertIn(self.srv.token.encode(), d)
        self.assertNotIn(b"{{TOKEN}}", d)
        for datei, anfang in (("/app.js", b'"use strict"'), ("/style.css", b"/*"), ("/logo.svg", b"<svg"), ("/favicon.svg", b"<svg")):
            s, d = self.anfrage("GET", datei)
            self.assertEqual(s, 200, datei)
            self.assertTrue(d.startswith(anfang), datei)

    def test_das_cockpit_laedt_nichts_von_aussen(self):
        for datei in ("/", "/app.js", "/style.css"):
            text = self.anfrage("GET", datei)[1].decode("utf-8")
            for fremd in ("https://", "http://", "@import", "//cdn"):
                rest = text.replace("http://www.w3.org/2000/svg", "").replace("http://127.0.0.1", "")
                self.assertNotIn(fremd, rest, "%s lädt etwas von außen: %s" % (datei, fremd))

    def test_fremde_hosts_und_pfade_werden_abgelehnt(self):
        self.assertEqual(self.anfrage("GET", "/api/health", header={"Host": "evil.example.com"})[0], 403)
        self.assertEqual(self.anfrage("GET", "/../pfefferminzia.py")[0], 404)
        self.assertEqual(self.anfrage("GET", "/%2e%2e/pfefferminzia.py")[0], 404)
        self.assertEqual(self.anfrage("GET", "/api/gibtsnicht")[0], 404)

    def test_aktionen_brauchen_token_und_json(self):
        self.assertEqual(self.post("/api/fall", {"nachricht_id": "MSG-1-01"}, token=False)[0], 403)
        self.assertEqual(self.post("/api/fall", {"nachricht_id": "MSG-1-01"}, Origin="http://evil.example.com")[0], 403)
        s, _ = self.anfrage("POST", "/api/fall", {"nachricht_id": "MSG-1-01"},
                            {"X-Pfefferminzia-Token": self.srv.token, "Content-Type": "text/plain"})
        self.assertEqual(s, 415)
        self.assertEqual(domain.faelle(), [])

    def test_drill_6_todo_entwurf_senden(self):
        s, d = self.post("/api/fall", {"nachricht_id": "MSG-1-01"})
        fid = d["fall_id"]
        eid = domain.entwurf_anlegen(fid, "leitung@pfefferminzia.example", "Antwort", "Text", [], "claude")["entwurf_id"]
        self.assertEqual(self.post("/api/entwurf/%d" % eid, {"text": "Geändert"})[0], 200)
        self.assertEqual(self.post("/api/senden/%d" % eid, {})[0], 200)
        s, d = self.post("/api/senden/%d" % eid, {})
        self.assertEqual(s, 400)
        self.assertIn("schon gesendet", d["fehler"])
        self.assertEqual(self.get("/api/postausgang")[1][0]["text"], "Geändert")
        self.assertEqual(self.get("/api/fall/%d" % fid)[1]["status"], "gesendet")
        self.assertEqual(self.post("/api/notiz", {"fall_id": fid, "text": "erledigt"})[0], 200)
        self.assertEqual(self.get("/api/protokoll")[1][0]["art"], "notiz")

    def test_runden_und_zusatzmails_ueber_die_oberflaeche(self):
        self.assertEqual(self.get("/api/status")[1]["naechste_welle"], 2)
        self.assertEqual(self.post("/api/welle", {"welle": 6})[1]["neue_nachrichten"], 1)
        self.assertEqual(self.post("/api/welle", {"welle": 2})[0], 200)
        s = self.get("/api/status")[1]
        self.assertEqual((s["welle"], s["drill"], s["faehigkeiten"]["bestand"], len(self.get("/api/nachrichten")[1])), (2, 7, True, 4))
        self.assertEqual(self.post("/api/welle", {"welle": 99})[0], 400)

    def test_bestand_gibt_es_erst_ab_drill_7(self):
        self.assertEqual(self.get("/api/kunden?suche=Niederberger")[0], 400)
        self.post("/api/welle", {"welle": 2})
        s, d = self.get("/api/kunden?suche=" + quote("Niederberger Simone") + "&limit=5")
        self.assertEqual((s, d["treffer"][0]["id"]), (200, KUNDIN))
        self.assertEqual(self.get("/api/kunde/" + KUNDIN)[1]["name"], "Simone Niederberger")
        v = self.get("/api/vertrag/" + LEBEN)[1]
        self.assertEqual(v["tarifgeneration_id"], "PL-2017")
        self.assertIn("PL-2017", self.get("/api/tarifblatt/" + v["tarifblatt"]["dokument_id"])[1]["text"])
        self.assertIn("PL-2017", [t["id"] for t in self.get("/api/tarife")[1]["tarifgenerationen"]])
        self.assertGreater(self.get("/api/bestand")[1]["kunden"], 500)
        for pfad in ("/api/kunde/PTR-99999999", "/api/vertrag/VTR-99999999", "/api/tarifblatt/..%2Fwelt"):
            self.assertEqual(self.get(pfad)[0], 400, pfad)

    def test_drill_8_freigeben_und_senden_nur_im_cockpit(self):
        self.post("/api/welle", {"welle": 3})
        fid = domain.fall_anlegen("MSG-3-01", akteur="claude")["fall_id"]
        domain.zuordnen(fid, None, LEBEN_2025, "claude")
        eid = domain.entwurf_anlegen(fid, ERBE_MAIL, "Ihre Leistung", "Text", [], "claude")["entwurf_id"]
        did = domain.entscheidung_vorlegen(fid, "anerkannt", "Tarifblatt PZ-2025", "Unterlagen vollständig.", 139000, "EUR")["entscheidung_id"]
        domain.einreichen(eid)
        self.assertEqual(self.post("/api/senden/%d" % eid, {})[0], 400)
        self.assertEqual(self.post("/api/ablehnen/%d" % eid, {"grund": ""})[0], 400)
        s, d = self.post("/api/freigeben/%d" % eid, {})
        self.assertEqual((s, len(d["siegel"])), (200, 64))
        self.assertIs(self.get("/api/entscheidung/%d" % did)[1]["siegel_gueltig"], True)
        self.assertEqual(self.post("/api/entwurf/%d" % eid, {"text": "Vom Menschen geändert"})[0], 200)
        s, d = self.post("/api/senden/%d" % eid, {})
        self.assertEqual(s, 200)
        self.assertTrue(d["beleg_datei"].endswith("-beleg.md"))
        e = [x for x in self.get("/api/entwuerfe")[1] if x["id"] == eid][0]
        self.assertEqual((e["status"], e["sparte"], e["kunde_name"]), ("gesendet", "leben", "Jana Ortlepp"))

    def test_drill_9_sortieren_fenster_und_uhr(self):
        self.post("/api/welle", {"welle": 4})
        self.assertEqual(self.post("/api/vorsortieren", {})[1]["offen"], 3)
        self.assertEqual(self.post("/api/sparte", {"nachricht_id": "MSG-4-01", "sparte": "unfall"})[0], 400)
        self.assertEqual(self.post("/api/sparte", {"nachricht_id": "MSG-4-01", "sparte": "haftpflicht"})[0], 200)
        fid = domain.fall_anlegen("MSG-4-01", akteur="claude")["fall_id"]
        domain.zuordnen(fid, None, HAFTPFLICHT, "claude")
        eid = domain.entwurf_anlegen(fid, KUNDIN_MAIL, "Ihr Schaden", "Text", [], "claude")["entwurf_id"]
        domain.einreichen(eid)
        self.assertEqual(self.get("/api/status")[1]["geplant"], 1)
        self.assertEqual(self.post("/api/stoppen/%d" % eid, {})[0], 200)
        domain.einreichen(eid)
        self.assertEqual(self.post("/api/uhr", {"stunden": 0})[0], 400)
        self.assertEqual(self.post("/api/uhr", {"stunden": 25})[1]["automatisch_gesendet"], 1)
        s, d = self.get("/api/vorstand")
        self.assertEqual((s, d["zahlen"]["versand"]["automatisch_nach_fenster"]), (200, 1))
        self.assertEqual(self.post("/api/sparte", {"nachricht_id": "MSG-4-03", "sparte": None})[0], 200)

    def test_ungueltige_eingaben_geben_400_nicht_500(self):
        self.assertEqual(self.post("/api/welle", {})[0], 400)
        self.assertEqual(self.post("/api/entwurf/9999", {"text": "x"})[0], 400)
        self.assertEqual(self.post("/api/unbekannt", {})[0], 400)
        self.assertEqual(self.post("/api/fall", {})[0], 400)
        self.assertEqual(self.get("/api/fall/9999")[0], 400)
        self.assertEqual(self.get("/api/vorstand")[0], 400)  # gibt es erst später


if __name__ == "__main__":
    unittest.main()
