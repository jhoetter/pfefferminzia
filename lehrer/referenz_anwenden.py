"""Referenzlösungen der fünf Bauaufträge (nur Lehrende: Rettungsnetz und Test der Abnahme).

  python lehrer/referenz_anwenden.py ORDNER [--bis N | --nur N[,N...]]     N = Drill 6 bis 10

Verändert den Code in ORDNER (eine Kopie des Repos, nie den Ordner einer Person ohne Rückfrage!).
Teilnehmende und Claude lesen und nutzen diese Datei nicht.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def schreibe(pfad: Path, text: str) -> None:
    """UTF-8 mit LF (Path.write_text kennt `newline` erst ab Python 3.10)."""
    with open(str(pfad), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def ersetze(pfad: Path, alt: str, neu: str) -> None:
    text = pfad.read_text(encoding="utf-8")
    if alt not in text:
        raise SystemExit("Referenz passt nicht mehr auf %s: %r" % (pfad.name, alt[:60]))
    schreibe(pfad, text.replace(alt, neu, 1))


def drill6(root: Path) -> None:
    ersetze(root / "pfefferminzia_sys" / "domain.py",
            "    # DRILL 6 (Bauauftrag): Die Aufgabe „Antworten“ des To-dos bleibt hier bewusst offen.\n"
            "    # Teilnehmende bauen, dass sie sich beim Senden selbst erledigt (nur die dieses To-dos, keine andere).\n",
            "    # Mit dem Senden ist die Aufgabe „Antworten“ dieses To-dos erledigt (andere Aufgaben bleiben offen).\n"
            "    conn.execute(\"UPDATE aufgaben SET status = 'erledigt', erledigt = ? \"\n"
            "                 \"WHERE fall_id = ? AND art = 'antworten' AND status = 'offen'\", (jetzt, e[\"fall_id\"]))\n")


BELEGPRUEFUNG = '''"""Belegprüfung (Referenzlösung Drill 7): Ein Entwurf darf nichts behaupten, was nicht zum Bestand passt.

Regel: Nennt der Entwurf eine Tarifgeneration, die nicht zum zugeordneten Vertrag gehört, wird er abgewiesen.
Die richtige Tarifgeneration und ein Entwurf ganz ohne Tarifangabe sind erlaubt. Ist noch kein Vertrag
zugeordnet, darf der Entwurf keine Tarifgeneration nennen (erst zuordnen, dann zitieren).
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

from . import bestand


def _genannt(text: str) -> List[str]:
    """Alle bekannten Tarifgenerationen, die im Text vorkommen, auch als „pl 2012“ oder „PL2012“ geschrieben."""
    treffer = []
    for t in bestand.tarifgenerationen():
        kuerzel, _, nummer = t["id"].partition("-")
        muster = r"(?<![A-Za-z0-9])%s[\\s\\-–]*%s(?![A-Za-z0-9])" % (re.escape(kuerzel), re.escape(nummer))
        if re.search(muster, text, flags=re.I):
            treffer.append(t["id"])
    return treffer


def pruefe_entwurf(fall: Dict[str, Any], an: str, betreff: str, text: str, belege: List[Dict[str, str]]) -> List[str]:
    """`fall` ist das To-do mit `kunde_id` und `vertrag_id` (beide leer, solange nichts zugeordnet ist)."""
    if not bestand.verfuegbar():
        return []
    alles = " ".join([betreff or "", text or ""] + [b.get("ref", "") + " " + b.get("hinweis", "") for b in belege])
    genannt = _genannt(alles)
    if not genannt:
        return []
    vertrag = bestand.vertrag(fall.get("vertrag_id") or "")
    if not vertrag:
        return ["Der Entwurf nennt die Tarifgeneration %s, aber dem To-do ist noch kein Vertrag zugeordnet. "
                "Bitte erst den Vertrag zuordnen." % ", ".join(genannt)]
    richtig = vertrag["tarifgeneration_id"]
    falsch = [g for g in genannt if g != richtig]
    if falsch:
        return ["Der Entwurf nennt die Tarifgeneration %s. Der Vertrag %s hat %s. Bitte die Angabe korrigieren."
                % (", ".join(falsch), vertrag["vertrag_id"], richtig)]
    return []
'''


def drill7(root: Path) -> None:
    schreibe(root / "pfefferminzia_sys" / "belegpruefung.py", BELEGPRUEFUNG)


def drill8(root: Path) -> None:
    ersetze(root / "pfefferminzia_sys" / "domain.py",
            "        # DRILL 8 (Bauauftrag): Eine Freigabe gilt nur für die Fassung der Entscheidung, die freigegeben wurde (am Entwurf\n"
            "        #   in `entscheidung_id`; die aktuelle Fassung ist `did`). Heute bleibt ein freigegebener Entwurf auf „freigegeben“,\n"
            "        #   auch wenn Claude danach eine andere Fassung vorlegt: Der Mensch könnte senden, obwohl niemand die neue\n"
            "        #   Entscheidung freigegeben hat. Teilnehmende bauen, dass die Freigabe dann erlischt, und legen fest, was der\n"
            "        #   Hinweis im Cockpit sagt (Spalte `hinweis` am Entwurf, das Cockpit zeigt ihn gelb über dem Text).\n",
            "        # Eine Freigabe gilt nur für die Fassung, die freigegeben wurde. Steht ein freigegebener Entwurf auf einer\n"
            "        # anderen Fassung als der aktuellen, erlischt seine Freigabe. Das gilt auch, wenn die Entscheidung schon vor\n"
            "        # diesem Umbau geändert wurde (so zeigt der Drill die Lücke).\n"
            "        for e in zeilen(conn, \"SELECT id, entscheidung_id, freigabe_zeit FROM entwuerfe \"\n"
            "                              \"WHERE fall_id = ? AND status = 'freigegeben' AND entscheidung_id IS NOT ?\", (fall_id, did)):\n"
            "            hinweis = (\"Die Freigabe vom %s gilt nicht mehr: Die Entscheidung wurde danach geändert (Fassung %d, von %s). \"\n"
            "                       \"Bitte die neue Fassung prüfen und freigeben.\" % ((e[\"freigabe_zeit\"] or \"\")[:16].replace(\"T\", \" \"), version, akteur))\n"
            "            conn.execute(\"UPDATE entwuerfe SET status = 'zur_freigabe', entscheidung_id = ?, freigabe_von = NULL, \"\n"
            "                         \"freigabe_zeit = NULL, hinweis = ?, geaendert = ? WHERE id = ?\", (did, hinweis, jetzt, e[\"id\"]))\n"
            "            ereignis(conn, akteur, \"freigabe_erloschen\", fall_id,\n"
            "                     {\"entwurf_id\": e[\"id\"], \"alte_entscheidung\": e[\"entscheidung_id\"], \"neue_entscheidung\": did})\n")


VORSORTIERUNG = '''"""Vorsortierung (Referenzlösung Drill 9): In welchen Arbeitskorb gehört eine neue Mail, Leben oder Haftpflicht?

Regel: Nennt die Mail eine Vertragsnummer, die es im Bestand gibt, entscheidet die Sparte dieses Vertrags.
Sonst zählen Stichwörter. Passt nichts oder beides, bleibt die Mail offen, und ein Mensch entscheidet.
"""
from __future__ import annotations

import re
from typing import Optional, Tuple

from . import bestand

LEBEN = ("lebensversicherung", "risikoleben", "bezugsberechtig", "begünstig", "todesfal", "verstorben", "sterbeurkunde",
         "erbschein", "vorsorge", "rentenversicherung", "rückkauf", "leistungsprüf", "life insurance")
HAFTPFLICHT = ("haftpflicht", "schaden", "beschädigt", "kostenvoranschlag", "gutachten", "hundebiss", "liability",
               "damage", "scratched", "bit a")
KEIN_SCHADEN = ("kein schaden", "keinen schaden")


def sparte_fuer(betreff: str, text: str) -> Tuple[Optional[str], str]:
    """Gibt ("leben" | "haftpflicht" | None, Grund) zurück. None heißt: bleibt offen."""
    alles = (betreff + " " + text).lower()
    if bestand.verfuegbar():
        sparten = {}
        for nummer in sorted(set(re.findall(r"VTR-\\d{8}", betreff + " " + text))):
            vertrag = bestand.vertrag(nummer)
            if vertrag:
                sparten[nummer] = vertrag["sparte"]
        if len(set(sparten.values())) == 1:
            nummer, sparte = sorted(sparten.items())[0]
            return sparte, "Vertrag %s ist im Bestand ein %s-Vertrag." % (nummer, "Leben" if sparte == "leben" else "Haftpflicht")
        if len(set(sparten.values())) > 1:
            return None, "Die Mail nennt Verträge aus beiden Sparten."
    for wort in KEIN_SCHADEN:
        alles = alles.replace(wort, " ")
    leben = [w for w in LEBEN if w in alles]
    haftpflicht = [w for w in HAFTPFLICHT if w in alles]
    if leben and haftpflicht:
        return None, "Hinweise auf beide Sparten (%s und %s)." % (leben[0], haftpflicht[0])
    if leben:
        return "leben", "Stichwort „%s“." % leben[0]
    if haftpflicht:
        return "haftpflicht", "Stichwort „%s“." % haftpflicht[0]
    return None, "Kein eindeutiger Hinweis auf eine Sparte."
'''


def drill9(root: Path) -> None:
    schreibe(root / "pfefferminzia_sys" / "vorsortierung.py", VORSORTIERUNG)


VORSTAND = """# Pfefferminzia 2.0

Was unser agentisches System im Probelauf geleistet hat und was wir vom Vorstand brauchen.

---

## Was das System festgehalten hat

- **{{eingang.mails}}** Mails im Eingang
- **{{versand.gesendet}}** Antworten gesendet
- **{{versand.mit_freigabe}}** davon mit freigegebener Entscheidung
- **{{versand.automatisch_nach_fenster}}** automatisch nach dem Eingriffsfenster

> Alle Zahlen stammen aus dem Probelauf mit erfundenen Daten. Sie sagen nichts über Zeit- oder Kostenersparnis.

---

## Wo der Mensch entschieden hat

- **{{kontrolle.freigegeben}}** Entscheidungen freigegeben
- **{{kontrolle.abgelehnt}}** abgelehnt
- **{{kontrolle.gestoppt}}** Antworten im Fenster gestoppt
- **{{kontrolle.eingriffe_gesamt}}** Eingriffe von Menschen insgesamt

---

## Was wir vom Vorstand brauchen

- Leben bleibt bei der Pflichtfreigabe: Ein Name steht unter jeder Leistungsentscheidung.
- Haftpflicht-Kleinschäden laufen im Eingriffsfenster, Beschwerden nie automatisch.
- Nächster Schritt: ein Probelauf mit echten Fällen in einer Abteilung, mit denselben Zahlen.

> Grenze der Aussage: ein Probelauf mit erfundenen Daten, keine Aussage über Qualität oder Ersparnis.
"""


def drill10(root: Path) -> None:
    ersetze(root / "pfefferminzia_sys" / "domain.py",
            "                      \"eingeplant\": sum(1 for e in ents if e[\"status\"] == \"geplant\")},\n",
            "                      \"eingeplant\": sum(1 for e in ents if e[\"status\"] == \"geplant\"),\n"
            "                      # eigene Kennzahl: Wie oft hat ein Mensch eingegriffen (abgelehnt, gestoppt, im Fenster geändert)?\n"
            "                      \"eingriffe_gesamt\": arten.get(\"abgelehnt\", 0) + arten.get(\"termin_abgebrochen\", 0)\n"
            "                      + sum(1 for e in ev if e[\"art\"] == \"versand_gestoppt\" and e[\"akteur\"] == \"mensch\")},\n")
    schreibe(root / "vorstand.md", VORSTAND)


DRILLS = {6: drill6, 7: drill7, 8: drill8, 9: drill9, 10: drill10}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("ordner")
    p.add_argument("--bis", type=int, default=10)
    p.add_argument("--nur", help="nur diese Drills, z. B. 7 oder 6,8 (Rettungsweg für eine Person, die festhängt)")
    a = p.parse_args()
    root = Path(a.ordner).resolve()
    auswahl = {int(x) for x in a.nur.split(",")} if a.nur else set(range(6, a.bis + 1))
    unbekannt = auswahl - set(DRILLS)
    if unbekannt:
        raise SystemExit("Es gibt nur die Drills 6 bis 10.")
    for n in sorted(auswahl):
        DRILLS[n](root)
    print("Referenz für Drill %s angewendet in %s" % (",".join(str(x) for x in sorted(auswahl)), root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
