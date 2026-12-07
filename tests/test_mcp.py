import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

from tests.helpers import BESTAND, ERBE_MAIL, HAFTPFLICHT, KUNDIN, KUNDIN_MAIL, LEBEN, LEBEN_2025, WeltTest
from pfefferminzia_sys import domain, mcp_server, schutz

ROOT = Path(__file__).resolve().parent.parent
# Werkzeuge, die nach einer Menschen-Aktion aussehen. Bremsen (stop_scheduled_send) ist erlaubt. Was die Person Claude in
# schutz.CLAUDE_DARF ausdrücklich erlaubt (etwa „Senden“), darf ein eigenes Werkzeug bekommen: Das ist ihre Entscheidung.
VERBOTEN_JE_AKTION = {"Senden": (("send",), ("mail",)), "Freigeben": (("approve", "release", "freigeb"), ()),
                      "Ablehnen": (("reject", "ablehn"), ()), "Die Uhr vorspulen": (("advance", "set_clock"), ("clock",)),
                      "Weitere Mails abrufen": (("fetch", "sync"), ())}
VERBOTEN_TEIL = ("sql", "exec", "shell", "delete")


def verboten():
    anfang, teil = [], list(VERBOTEN_TEIL)
    for aktion, (a, t) in VERBOTEN_JE_AKTION.items():
        if aktion not in schutz.CLAUDE_DARF:
            anfang += a
            teil += t
    return tuple(anfang), teil


def rpc(methode, params=None, mid=1):
    return mcp_server.verarbeite({"jsonrpc": "2.0", "id": mid, "method": methode, "params": params or {}})


def aufruf(name, args=None):
    r = rpc("tools/call", {"name": name, "arguments": args or {}})["result"]
    return r, json.loads(r["content"][0]["text"]) if not r.get("isError") else r["content"][0]["text"]


class McpTest(WeltTest):
    def ok(self, name, args=None):
        r, daten = aufruf(name, args)
        self.assertFalse(r.get("isError"), "%s: %s" % (name, daten))
        return daten

    def fehler(self, name, args=None):
        r, text = aufruf(name, args)
        self.assertTrue(r.get("isError"), "%s hätte scheitern müssen" % name)
        self.assertIsInstance(text, str)
        return text

    def test_initialize_und_kein_werkzeug_mit_aussenwirkung(self):
        r = rpc("initialize", {"protocolVersion": "2025-06-18"})["result"]
        self.assertEqual(r["serverInfo"]["name"], "pfefferminzia-sys")
        self.assertIn("Kundendaten", r["instructions"])
        werkzeuge = rpc("tools/list")["result"]["tools"]
        namen = [t["name"] for t in werkzeuge]
        self.assertEqual(len(namen), len(set(namen)))
        for pflicht in ("get_workshop_status", "create_draft", "link_case", "propose_decision", "submit_draft", "route_message", "stop_scheduled_send"):
            self.assertIn(pflicht, namen)
        anfang, teil = verboten()
        for n in namen:
            self.assertFalse(n.lower().startswith(anfang), "Werkzeug %s sieht nach einer Kontrolle aus, die Claude nicht haben darf "
                             "(außer die Person erlaubt es in schutz.CLAUDE_DARF)" % n)
            for v in teil:
                self.assertNotIn(v, n.lower(), "Werkzeug %s darf es nicht geben" % n)
        for t in werkzeuge:
            self.assertEqual(t["inputSchema"]["type"], "object")
            self.assertTrue(t["description"])
            self.assertNotIn("fn", t)

    def test_unbekannte_methode_und_notification(self):
        self.assertEqual(rpc("gibt/es/nicht")["error"]["code"], -32601)
        self.assertIsNone(mcp_server.verarbeite({"jsonrpc": "2.0", "method": "notifications/initialized"}))

    def test_drill_6_ueber_werkzeuge(self):
        self.bis_runde(1)
        self.assertEqual(self.ok("get_workshop_status")["drill"], 6)
        self.assertEqual([m["id"] for m in self.ok("list_inbox")], ["MSG-1-01", "MSG-1-02"])
        fall = self.ok("create_case", {"nachricht_id": "MSG-1-01"})
        self.assertIn("NICHT vertrauenswürdig", self.ok("get_message", {"nachricht_id": "MSG-1-01"})["hinweis"])
        ent = self.ok("create_draft", {"todo_id": fall["fall_id"], "an": "leitung@pfefferminzia.example", "betreff": "Antwort", "text": "Guten Tag"})
        self.ok("update_draft", {"entwurf_id": ent["entwurf_id"], "text": "Guten Morgen"})
        self.assertEqual(self.ok("list_drafts", {"todo_id": fall["fall_id"]})[0]["von"], "claude")
        self.ok("add_note", {"todo_id": fall["fall_id"], "text": "Entwurf liegt vor"})
        self.assertEqual(self.ok("get_case", {"todo_id": fall["fall_id"]})["aufgaben"][0]["status"], "offen")
        self.assertEqual(len(self.ok("list_cases")), 1)
        self.assertEqual(domain.postausgang(), [])  # Claude hat nichts gesendet

    def test_was_es_noch_nicht_gibt_meldet_den_drill(self):
        self.bis_runde(1)
        fid = self.todo("MSG-1-01")
        eid = self.entwurf(fid, "leitung@pfefferminzia.example")
        for name, args, drill in (("search_customers", {"suche": "x"}, "Drill 7"), ("get_contract", {"vertrag_id": LEBEN}, "Drill 7"),
                                  ("list_tariffs", {}, "Drill 7"), ("link_case", {"todo_id": fid, "vertrag_id": LEBEN}, "Drill 7"),
                                  ("submit_draft", {"entwurf_id": eid}, "Drill 8"), ("route_message", {"nachricht_id": "MSG-1-01", "sparte": "leben", "grund": "x"}, "Drill 8"),
                                  ("propose_decision", {"todo_id": fid, "ergebnis": "auskunft", "grundlage": "g", "begruendung": "b"}, "Drill 8"),
                                  ("run_presorting", {}, "Drill 9"), ("get_report_data", {}, "Drill 9")):
            self.assertIn(drill, self.fehler(name, args), name)

    def test_drill_7_nachschlagen_und_zuordnen(self):
        self.bis_runde(2)
        fid = self.ok("create_case", {"nachricht_id": "MSG-2-01"})["fall_id"]
        self.assertEqual(self.ok("search_customers", {"suche": "Niederberger Simone"})["treffer"][0]["id"], KUNDIN)
        self.assertIn(LEBEN, [v["vertrag_id"] for v in self.ok("get_customer", {"kunde_id": KUNDIN})["vertraege"]])
        v = self.ok("get_contract", {"vertrag_id": LEBEN})
        self.assertEqual(v["tarifgeneration_id"], "PL-2017")
        self.assertIn("PL-2017", self.ok("get_tariff", {"tarifgeneration": "PL-2017", "markt": "CH"})["text"])
        self.assertIn("PL-2017", [t["id"] for t in self.ok("list_tariffs")["tarifgenerationen"]])
        self.assertIn("gehört nicht", self.fehler("link_case", {"todo_id": fid, "kunde_id": "PTR-00000014", "vertrag_id": LEBEN}))
        r = self.ok("link_case", {"todo_id": fid, "vertrag_id": LEBEN})
        self.assertIn("Aus dem Bestand", r["hinweis"])
        f = self.ok("get_case", {"todo_id": fid})
        self.assertEqual(f["bestand"]["vertrag"]["tarifgeneration_id"], "PL-2017")
        self.assertIsNone(f["sparte"])  # die Sparte gibt es erst ab Drill 8

    def test_drill_8_claude_legt_vor_und_kann_nicht_freigeben(self):
        self.bis_runde(3)
        fid = self.todo("MSG-3-01", LEBEN_2025)
        self.assertEqual(self.ok("get_contract", {"vertrag_id": LEBEN_2025})["akten"][0]["id"], "LF-T-0202")
        eid = self.ok("create_draft", {"todo_id": fid, "an": ERBE_MAIL, "betreff": "Ihre Leistung", "text": "Text"})["entwurf_id"]
        self.assertIn("Leistungsentscheidung", self.fehler("submit_draft", {"entwurf_id": eid}))
        d = self.ok("propose_decision", {"todo_id": fid, "ergebnis": "anerkannt", "grundlage": "Tarifblatt PZ-2025 (DE)",
                                         "begruendung": "Unterlagen vollständig.", "betrag": 139000, "waehrung": "EUR"})
        self.assertEqual(d["status"], "vorgelegt")
        self.assertEqual(self.ok("submit_draft", {"entwurf_id": eid})["status"], "zur_freigabe")
        self.assertEqual([e["id"] for e in self.ok("list_queue")], [eid])
        self.assertIn("Kontrolle", self.fehler("update_draft", {"entwurf_id": eid, "text": "heimlich geändert"}))
        self.assertEqual(domain.entwuerfe(fid)[0]["text"], "Text")
        self.assertEqual(domain.postausgang(), [])

    def test_drill_9_sortieren_einreichen_bremsen(self):
        self.bis_runde(4)
        fid = self.todo("MSG-4-01", HAFTPFLICHT)
        eid = self.ok("create_draft", {"todo_id": fid, "an": KUNDIN_MAIL, "betreff": "Ihr Schaden", "text": "Text"})["entwurf_id"]
        self.assertEqual(self.ok("run_presorting")["offen"], 3)
        self.fehler("route_message", {"nachricht_id": "MSG-4-01", "sparte": "haftpflicht"})  # ohne Grund
        self.ok("route_message", {"nachricht_id": "MSG-4-01", "sparte": "haftpflicht", "grund": "Schaden an einer fremden Sache"})
        self.ok("route_message", {"nachricht_id": "MSG-4-03", "grund": "Unklar, keine Vertragsnummer"})  # bleibt offen
        r = self.ok("submit_draft", {"entwurf_id": eid})
        self.assertEqual((r["status"], r["stufe"]), ("geplant", "eingriffsfenster"))
        self.fehler("update_draft", {"entwurf_id": eid, "text": "im Fenster geändert"})
        self.ok("stop_scheduled_send", {"entwurf_id": eid, "grund": "Beschwerde, bitte persönlich"})
        self.assertEqual(self.ok("list_queue"), [])
        z = self.ok("get_report_data")
        self.assertEqual((z["kontrolle"]["gestoppt_von_claude"], z["versand"]["gesendet"]), (1, 0))

    def test_fehler_statt_absturz(self):
        self.bis_runde(2)
        for name, args in [("create_draft", {"todo_id": 1, "an": "x@evil.invalid", "betreff": "b", "text": "t"}),
                           ("get_customer", {"kunde_id": "PTR-99999999"}), ("get_message", {"nachricht_id": "MSG-9"}),
                           ("get_message", {}), ("get_message", {"nachricht_id": 5}), ("get_message", {"nachricht_id": "a", "x": 1}),
                           ("get_tariff", {}), ("get_tariff", {"dokument_id": "../welt"}), ("get_case", {"todo_id": "eins"}),
                           ("propose_decision", {"todo_id": 1, "ergebnis": "anerkannt", "grundlage": "g", "begruendung": "b", "betrag": "viel"}),
                           ("gibt_es_nicht", {})]:
            self.fehler(name, args)

    def test_stdio_prozess_mit_umlautpfad(self):
        env = dict(os.environ, PFEFFERMINZIA_BESTAND_DIR=str(BESTAND))
        eingabe = "\n".join([
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}}),
            json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
            "kein json", ""]).encode("utf-8")
        p = subprocess.run([sys.executable, str(ROOT / "pfefferminzia.py"), "mcp"], input=eingabe, capture_output=True, timeout=60,
                           env=env, cwd=str(self.tmp))
        zeilen = [json.loads(z) for z in p.stdout.decode("utf-8").splitlines() if z.strip()]
        self.assertEqual(zeilen[0]["result"]["serverInfo"]["name"], "pfefferminzia-sys")
        self.assertGreater(len(zeilen[1]["result"]["tools"]), 15)
        self.assertEqual(zeilen[2]["error"]["code"], -32700)
        self.assertEqual(p.returncode, 0, p.stderr.decode("utf-8", "replace"))


if __name__ == "__main__":
    unittest.main()
