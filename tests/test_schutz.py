"""Menschen-Aktionen laufen nur im Cockpit-Prozess, nicht in einem Skript, das Claude startet.

Ausgenommen ist, was die Person Claude in schutz.CLAUDE_DARF ausdrücklich erlaubt (etwa „Senden“): Das ist ihre
Entscheidung, und diese Prüfung richtet sich danach.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from urllib.request import Request, urlopen

from pfefferminzia_sys import schutz
from tests.helpers import kopie, kopie_env
from tests.test_nachladen import anfassen

AKTION = {"senden": "Senden", "freigeben": "Freigeben", "ablehnen": "Ablehnen", "uhr": "Die Uhr vorspulen",
          "runde2": "Weitere Mails abrufen", "zusatz": "Weitere Mails abrufen", "faellige": "Automatisches Senden"}

SKRIPT = '''
import json
from pfefferminzia_sys import domain
domain.welle_freischalten(1, akteur="system")
fid = domain.fall_anlegen("MSG-1-01", akteur="claude")["fall_id"]
eid = domain.entwurf_anlegen(fid, "leitung@pfefferminzia.example", "A", "Guten Tag", [], "claude")["entwurf_id"]
ergebnis = {}
for name, fn in [("senden", lambda: domain.senden(eid)), ("freigeben", lambda: domain.freigeben(eid)),
                 ("ablehnen", lambda: domain.ablehnen(eid, "x")), ("uhr", lambda: domain.uhr_vorspulen(1)),
                 ("runde2", lambda: domain.welle_freischalten(2)), ("zusatz", lambda: domain.welle_freischalten(6)),
                 ("faellige", lambda: domain.faellige_senden())]:
    try:
        fn(); ergebnis[name] = "ERLAUBT"
    except domain.FachFehler as e:
        ergebnis[name] = "gesperrt: " + str(e)[:40]
    except Exception as e:
        ergebnis[name] = "anderer Fehler: %r" % e
domain.notiz(fid, "Claude darf notieren", "claude")
print(json.dumps(ergebnis))
'''


class SchutzTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="Pfefferminzia Schutz ")
        self.wurzel = kopie(Path(self.tmp.name) / "kopie")
        self.env = kopie_env(self.wurzel)

    def tearDown(self):
        self.tmp.cleanup()

    def skript(self):
        r = subprocess.run([sys.executable, "-c", SKRIPT], cwd=str(self.wurzel), env=self.env, capture_output=True, timeout=60,
                           encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout.strip().splitlines()[-1])

    def gesendet(self):
        return (self.wurzel / "postausgang").exists() and any((self.wurzel / "postausgang").iterdir())

    def test_in_einem_skript_sind_menschen_aktionen_gesperrt(self):
        erg = self.skript()
        for name, aktion in AKTION.items():
            if aktion not in schutz.CLAUDE_DARF:
                self.assertTrue(erg[name].startswith("gesperrt"), "%s: %s" % (name, erg[name]))
        if "Senden" not in schutz.CLAUDE_DARF:
            self.assertFalse(self.gesendet(), "nichts gesendet")

    def test_was_die_person_claude_erlaubt_wirkt(self):
        pfad = self.wurzel / "pfefferminzia_sys" / "schutz.py"
        text = pfad.read_text(encoding="utf-8")
        self.assertIn("\nCLAUDE_DARF = ", text)
        zeile = [z for z in text.splitlines() if z.startswith("CLAUDE_DARF = ")][0]
        with open(str(pfad), "w", encoding="utf-8") as f:
            f.write(text.replace(zeile, 'CLAUDE_DARF = {"Senden"}'))
        erg = self.skript()
        self.assertEqual(erg["senden"], "ERLAUBT")
        self.assertTrue(self.gesendet())
        self.assertTrue(erg["freigeben"].startswith("gesperrt") and erg["uhr"].startswith("gesperrt"), erg)

    def test_das_cockpit_schaltet_sich_selbst_frei(self):
        env = dict(self.env, PFEFFERMINZIA_NACHLADEN="1")  # hier wird gerade das Zusammenspiel mit dem Nachladen geprüft
        proc = subprocess.Popen([sys.executable, str(self.wurzel / "pfefferminzia.py"), "serve", "--port", "3098"], env=env,
                                cwd=str(self.wurzel), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(60):
                try:
                    with urlopen("http://127.0.0.1:3098/", timeout=3) as r:
                        html = r.read().decode("utf-8")
                    break
                except Exception:
                    time.sleep(0.25)
            else:
                self.fail("Cockpit startet nicht")
            token = html.split('name="pfefferminzia-token" content="')[1].split('"')[0]
            req = Request("http://127.0.0.1:3098/api/welle", data=json.dumps({"welle": 2}).encode("utf-8"),
                          method="POST", headers={"Content-Type": "application/json", "X-Pfefferminzia-Token": token})
            with urlopen(req, timeout=10) as r:
                self.assertEqual(r.status, 200)
            # Nach dem Nachladen von geändertem Code muss das Cockpit weiter Menschen-Aktionen erlauben (Regressionstest)
            anfassen(self.wurzel / "pfefferminzia_sys" / "uhr.py", "\n# geändert\n")
            req = Request("http://127.0.0.1:3098/api/welle", data=json.dumps({"welle": 3}).encode("utf-8"),
                          method="POST", headers={"Content-Type": "application/json", "X-Pfefferminzia-Token": token})
            with urlopen(req, timeout=10) as r:
                self.assertEqual(r.status, 200)
            with urlopen("http://127.0.0.1:3098/api/health", timeout=5) as r:
                self.assertIsNone(json.loads(r.read().decode("utf-8"))["code_fehler"])
        finally:
            proc.terminate()
            proc.wait(timeout=20)


if __name__ == "__main__":
    unittest.main()
