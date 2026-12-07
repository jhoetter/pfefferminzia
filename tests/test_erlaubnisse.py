"""Die Erlaubnisse der beiden Ordner: keine Rückfragen der App, keine Sperren.

Rückfragen und Sperren haben im Kurs gestört (Montag, Dezember 2026). Darum ist in beiden Ordnern alles freigegeben.
Die Grenzen stehen als Absprachen in den Leitfäden: Claude fragt im Chat, und ein „ja, ist ok“ der Person genügt.
Diese Prüfung hält das fest, damit eine spätere Änderung Rückfragen oder Sperren nicht unbemerkt zurückbringt.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLES = ("Bash", "PowerShell", "Read", "Edit", "Write", "Glob", "Grep", "WebFetch", "WebSearch")


def erlaubnisse(pfad: str):
    with open(str(ROOT / pfad), encoding="utf-8") as f:
        p = json.load(f)["permissions"]
    return p.get("allow", []), p.get("deny", []), p.get("ask", [])


class Erlaubnisse(unittest.TestCase):
    def setUp(self):
        # Die Referenz-Prüfung der Lehrenden läuft in einer Kopie nur mit dem Programm; dort fehlen diese Dateien.
        if not (ROOT / "CLAUDE.md").exists():
            self.skipTest("Kopie ohne Leitfaden und Einstellungen")

    def pruefen(self, pfad, extra=()):
        allow, deny, ask = erlaubnisse(pfad)
        for regel in ALLES + tuple(extra):
            self.assertIn(regel, allow, "%s: %s fehlt, dann fragt die App nach" % (pfad, regel))
        self.assertEqual(deny, [], "%s: keine Sperren" % pfad)
        self.assertEqual(ask, [], "%s: keine Rückfrage-Regeln" % pfad)

    def test_tag2_alles_frei(self):
        self.pruefen(".claude/settings.json", ("mcp__pfefferminzia",))

    def test_tag1_alles_frei(self):
        self.pruefen("tag1/.claude/settings.json")

    def test_leitfaeden_nennen_die_absprache(self):
        for pfad in ("CLAUDE.md", "tag1/CLAUDE.md"):
            with open(str(ROOT / pfad), encoding="utf-8") as f:
                self.assertIn("ist ok", f.read(), pfad)


if __name__ == "__main__":
    unittest.main()
