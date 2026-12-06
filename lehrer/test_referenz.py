"""Lehrer-Absicherung: Die Abnahme findet auf dem Ausgangsstand die Lücken und besteht mit den Referenzlösungen,
und mit der Referenz bleiben ALLE Prüfszenarien in tests/ bestanden.

Läuft nur bei den Lehrenden und in der CI: python -m unittest discover -s lehrer
Teilnehmende lassen nur tests/ laufen (nach ihrem korrekten Bau würde der Ausgangsstand-Teil sonst scheitern)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tests.helpers import kopie, kopie_env  # noqa: E402

DRILLS = (6, 7, 8, 9, 10)


class ReferenzTest(unittest.TestCase):
    def lauf(self, env, skript, *args):
        return subprocess.run([sys.executable, str(skript)] + list(args), capture_output=True, timeout=300,
                              encoding="utf-8", errors="replace", env=env)

    def test_ausgangsstand_hat_die_luecken_und_die_referenz_schliesst_sie(self):
        with tempfile.TemporaryDirectory(prefix="Pfefferminzia Referenz ") as t:
            wurzel = kopie(Path(t) / "kopie")
            env = kopie_env(wurzel)
            for n in DRILLS:
                r = self.lauf(env, wurzel / "scripts" / "akzeptanz.py", str(n), "--root", str(wurzel))
                self.assertEqual(r.returncode, 1, "Drill %d sollte auf dem Ausgangsstand NICHT bestehen:\n%s" % (n, r.stdout))
                self.assertNotIn("ohne Absturz", r.stdout, "Drill %d: Die Abnahme ist abgestürzt:\n%s" % (n, r.stdout))
            r = self.lauf(env, wurzel / "lehrer" / "referenz_anwenden.py", str(wurzel))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            for n in DRILLS:
                r = self.lauf(env, wurzel / "scripts" / "akzeptanz.py", str(n), "--root", str(wurzel))
                self.assertEqual(r.returncode, 0, "Drill %d mit Referenz:\n%s%s" % (n, r.stdout, r.stderr))
                self.assertNotIn("OPTIONAL ", r.stdout, "Drill %d: optionales Szenario offen:\n%s" % (n, r.stdout))
            r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=str(wurzel), capture_output=True,
                               timeout=900, encoding="utf-8", errors="replace", env=env)
            self.assertEqual(r.returncode, 0, "Mit der Referenz müssen alle Prüfszenarien in tests/ bestehen:\n" + r.stderr[-3000:])

    def test_jede_referenz_laesst_sich_einzeln_anwenden(self):
        """Rettungsweg: Eine Person hängt in einem Drill fest und bekommt nur diese eine Lösung."""
        for n in DRILLS:
            with tempfile.TemporaryDirectory(prefix="Pfefferminzia Referenz ") as t:
                wurzel = kopie(Path(t) / "kopie")
                env = kopie_env(wurzel)
                r = self.lauf(env, wurzel / "lehrer" / "referenz_anwenden.py", str(wurzel), "--nur", str(n))
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                r = self.lauf(env, wurzel / "scripts" / "akzeptanz.py", str(n), "--root", str(wurzel))
                self.assertEqual(r.returncode, 0, "Drill %d nur mit der eigenen Referenz:\n%s%s" % (n, r.stdout, r.stderr))


if __name__ == "__main__":
    unittest.main()
