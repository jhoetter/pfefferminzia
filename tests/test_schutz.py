"""Menschen-Aktionen laufen nur im Cockpit-Prozess, nicht in einem Skript, das Claude startet."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from urllib.request import Request, urlopen

from tests.helpers import kopie, kopie_env
from tests.test_nachladen import anfassen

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

    def test_in_einem_skript_sind_menschen_aktionen_gesperrt(self):
        r = subprocess.run([sys.executable, "-c", SKRIPT], cwd=str(self.wurzel), env=self.env, capture_output=True, timeout=60,
                           encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, r.stderr)
        erg = json.loads(r.stdout.strip().splitlines()[-1])
        for name in ("senden", "freigeben", "ablehnen", "uhr", "runde2", "zusatz", "faellige"):
            self.assertTrue(erg[name].startswith("gesperrt"), "%s: %s" % (name, erg[name]))
        self.assertFalse((self.wurzel / "postausgang").exists() and any((self.wurzel / "postausgang").iterdir()), "nichts gesendet")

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
