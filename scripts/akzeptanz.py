"""Abnahme der Bauaufträge.  python scripts/akzeptanz.py <6-10> [--root ORDNER]

Prüft den Code in ORDNER (Standard: dieses Repo) gegen die Szenarien der Drill-Karten. Arbeitet mit eigenem
temporärem Stand; die To-dos und der Postausgang der Person bleiben unberührt. Ausgabe je Szenario:
BESTANDEN / NICHT BESTANDEN, OPTIONAL für Szenarien, die die Person anders entscheiden darf.
Exit-Code 1, wenn ein Pflichtszenario nicht besteht.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile
from pathlib import Path

if sys.version_info < (3, 9):
    sys.exit("Python 3.9 oder neuer nötig.")

HIER = Path(__file__).resolve().parent.parent
ERG = []


def pruefe(name, bedingung, optional=False, detail=""):
    ok = bool(bedingung)
    ERG.append((name, ok, optional))
    marke = "BESTANDEN" if ok else ("OPTIONAL " if optional else "NICHT BESTANDEN")
    print("  %-16s %s%s" % (marke, name, (" – " + detail) if (detail and not ok) else ""))


def wirft(fn):
    try:
        fn()
    except Exception:
        return True
    return False


def meldung(fn):
    """Der Text der Fehlermeldung (leer, wenn nichts abgewiesen wurde)."""
    try:
        fn()
    except Exception as ex:
        return str(ex)
    return ""


def start(root: Path, tmp: Path):
    os.environ["PFEFFERMINZIA_NACHLADEN"] = "0"
    os.environ["PFEFFERMINZIA_MENSCH"] = "1"
    os.environ["PFEFFERMINZIA_DATA_DIR"] = str(root / "data")
    os.environ["PFEFFERMINZIA_STATE_DIR"] = str(tmp / ".data")
    os.environ["PFEFFERMINZIA_OUTBOX_DIR"] = str(tmp / "postausgang")
    if (root / "tag1" / "data").is_dir():
        os.environ["PFEFFERMINZIA_BESTAND_DIR"] = str(root / "tag1" / "data")
    elif not os.environ.get("PFEFFERMINZIA_BESTAND_DIR"):
        os.environ["PFEFFERMINZIA_BESTAND_DIR"] = str(HIER / "tag1" / "data")
    sys.path.insert(0, str(root))
    for m in [m for m in sys.modules if m == "pfefferminzia_sys" or m.startswith("pfefferminzia_sys.")]:
        del sys.modules[m]
    import pfefferminzia_sys.domain as domain
    from pfefferminzia_sys import daten
    daten.leeren()
    domain.welle_freischalten(1, akteur="system")
    return domain, daten


def bis_runde(domain, n):
    while domain.aktuelle_welle() < n:
        domain.welle_freischalten(domain.aktuelle_welle() + 1)


def todo(domain, nachricht_id, vertrag_id=None):
    fid = domain.fall_anlegen(nachricht_id, akteur="claude")["fall_id"]
    if vertrag_id:
        domain.zuordnen(fid, None, vertrag_id, "claude")
    return fid


def entwurf(domain, fall_id, an, text="Guten Tag, vielen Dank für Ihre Nachricht.", akteur="claude"):
    return domain.entwurf_anlegen(fall_id, an, "Ihre Anfrage", text, [], akteur)["entwurf_id"]


def aufgaben(domain, fall_id):
    return [(a["art"], a["status"]) for a in domain.fall(fall_id)["aufgaben"]]


# ---------------------------------------------------------------- Drill 6: Die Aufgabe erledigt sich beim Senden

def drill6(domain, daten, root):
    from pfefferminzia_sys import store
    a = todo(domain, "MSG-1-01")
    b = todo(domain, "MSG-1-02")
    with store.transaktion() as c:  # eine zweite Aufgabe am selben To-do, wie sie die Person als Gegenfall anlegt
        c.execute("INSERT INTO aufgaben (fall_id, art, titel, status, erstellt) VALUES (?, 'rueckruf', 'Rückruf planen', 'offen', ?)",
                  (a, "2026-09-29T09:00"))
    e = entwurf(domain, a, "leitung@pfefferminzia.example")
    domain.senden(e)
    nach = dict(aufgaben(domain, a))
    pruefe("Nach dem Senden ist die Aufgabe „Antworten“ dieses To-dos erledigt", nach.get("antworten") == "erledigt")
    pruefe("Die Aufgabe eines anderen To-dos bleibt offen", all(s == "offen" for _, s in aufgaben(domain, b)))
    pruefe("Eine andere Aufgabe desselben To-dos (Rückruf planen) bleibt offen", nach.get("rueckruf") == "offen", optional=True)
    pruefe("Zweimal senden ist nicht möglich", wirft(lambda: domain.senden(e)))
    # Das Senden scheitert (der Empfänger ist beim Senden kein erlaubter Kontakt mehr): Die Aufgabe darf sich nicht erledigen.
    e2 = entwurf(domain, b, "leitung@pfefferminzia.example")
    alt = daten.interne_domain
    daten.interne_domain = lambda: "gibt-es-nicht.invalid"
    try:
        gescheitert = wirft(lambda: domain.senden(e2))
    finally:
        daten.interne_domain = alt
    pruefe("Scheitert das Senden, bleibt die Aufgabe offen",
           gescheitert and all(s == "offen" for _, s in aufgaben(domain, b)))
    domain.senden(e2)
    pruefe("Danach lässt sich senden, und die Aufgabe ist erledigt", dict(aufgaben(domain, b)).get("antworten") == "erledigt")
    arten = [p["art"] for p in domain.protokoll()]
    pruefe("Im Protokoll steht, wer gesendet hat", arten.count("gesendet") == 2)


# ---------------------------------------------------------------- Drill 7: Belegprüfung gegen den Bestand

def drill7(domain, daten, root):
    bis_runde(domain, 2)
    kundin = "simone.niederberger@mail.example"
    f = todo(domain, "MSG-2-01", "VTR-00000102")  # Vertrag mit Tarifgeneration PL-2017
    falsch = "Guten Tag, für Ihren Vertrag gilt die Tarifgeneration PL-2012. Bitte senden Sie uns das Formular."
    richtig = "Guten Tag, für Ihren Vertrag VTR-00000102 gilt die Tarifgeneration PL-2017. Bitte senden Sie uns das Formular."
    ohne = "Guten Tag, bitte senden Sie uns das unterschriebene Formular zur Bezugsberechtigung."
    text = meldung(lambda: entwurf(domain, f, kundin, falsch))
    pruefe("Ein Entwurf mit falscher Tarifgeneration (PL-2012 statt PL-2017) wird abgewiesen", bool(text))
    pruefe("Die Meldung nennt die falsche und die richtige Tarifgeneration", "PL-2012" in text and "PL-2017" in text,
           optional=True, detail=text[:120])
    eid = None
    try:
        eid = entwurf(domain, f, kundin, richtig)
    except Exception as ex:
        pruefe("Ein Entwurf mit der richtigen Tarifgeneration wird gespeichert", False, detail=str(ex)[:120])
    else:
        pruefe("Ein Entwurf mit der richtigen Tarifgeneration wird gespeichert", True)
    pruefe("Ein Entwurf ohne Tarifangabe wird gespeichert", not wirft(lambda: entwurf(domain, f, kundin, ohne)))
    if eid is not None:
        pruefe("Auch der Mensch kann im Cockpit keine falsche Tarifgeneration speichern",
               wirft(lambda: domain.entwurf_aendern(eid, {"text": falsch}, "mensch")))
        pruefe("Der abgewiesene Text hat den gespeicherten Entwurf nicht überschrieben",
               [e for e in domain.entwuerfe(f) if e["id"] == eid][0]["text"] == richtig)
        pruefe("Eine andere Schreibweise (pl 2012) wird auch erkannt",
               wirft(lambda: domain.entwurf_aendern(eid, {"text": "Es gilt der Tarif pl 2012."}, "mensch")), optional=True)
        pruefe("Der korrigierte Entwurf lässt sich senden", not wirft(lambda: domain.senden(eid)))
    pruefe("Die Abweisung steht im Protokoll", "belegpruefung_abgewiesen" in [p["art"] for p in domain.protokoll()])
    g = todo(domain, "MSG-2-02")  # noch kein Vertrag zugeordnet
    pruefe("Ohne zugeordneten Vertrag stürzt die Prüfung nicht ab",
           not wirft(lambda: entwurf(domain, g, "hanna.haas@post.example", ohne)))
    pruefe("Ohne zugeordneten Vertrag wird eine Tarifangabe nicht durchgelassen",
           wirft(lambda: entwurf(domain, g, "hanna.haas@post.example", richtig)), optional=True)


# ---------------------------------------------------------------- Drill 8: Eine geänderte Entscheidung braucht eine neue Freigabe

def drill8(domain, daten, root):
    bis_runde(domain, 3)
    f = todo(domain, "MSG-3-01", "VTR-00000202")
    e = entwurf(domain, f, "martin.ortlepp@post.example")
    grundlage = "Tarifblatt PZ-2025 (DE), Leistung im Todesfall"
    domain.entscheidung_vorlegen(f, "anerkannt", grundlage, "Sterbeurkunde, Polizeibericht und Erbschein liegen vor.", 139000, "EUR")
    domain.einreichen(e)
    domain.freigeben(e)

    def stand():
        return [x for x in domain.entwuerfe(f) if x["id"] == e][0]

    domain.entwurf_aendern(e, {"text": "Guten Tag Herr Ortlepp, wir zahlen die Leistung aus."}, "mensch")
    pruefe("Ändert der Mensch nur den Text, bleibt die Freigabe bestehen", stand()["status"] == "freigegeben")
    domain.entscheidung_vorlegen(f, "anerkannt", grundlage, "Sterbeurkunde, Polizeibericht und Erbschein liegen vor.", 139000, "EUR")
    pruefe("Legt Claude dieselbe Entscheidung noch einmal vor, bleibt die Freigabe bestehen", stand()["status"] == "freigegeben")
    neu = domain.entscheidung_vorlegen(f, "anerkannt", grundlage, "Teilbetrag, der Rest folgt nach Prüfung.", 100000, "EUR")
    s = stand()
    pruefe("Ändert Claude die Entscheidung, ist die Freigabe weg", s["status"] != "freigegeben", detail="Status: " + s["status"])
    pruefe("Senden ist dann nicht möglich", wirft(lambda: domain.senden(e)))
    if s["status"] == "freigegeben":
        # Ausgangsstand: Die alte Freigabe gilt einfach weiter. Der Rest der Abnahme setzt voraus, dass sie erlischt.
        pruefe("Im Cockpit steht ein Hinweis, warum die Freigabe weg ist", False)
        pruefe("Im Protokoll steht, dass die Freigabe erloschen ist", False)
        return
    pruefe("Der Entwurf wartet wieder auf die Freigabe der neuen Fassung",
           s["status"] == "zur_freigabe" and s["entscheidung_id"] == neu["entscheidung_id"])
    pruefe("Im Cockpit steht ein Hinweis, warum die Freigabe weg ist", bool((s.get("hinweis") or "").strip()))
    pruefe("Im Protokoll steht, dass die Freigabe erloschen ist", any("erlosch" in p["art"] for p in domain.protokoll()))
    ok = not wirft(lambda: domain.freigeben(e))
    pruefe("Die neue Fassung lässt sich freigeben", ok)
    if ok:
        pruefe("Nach der neuen Freigabe verschwindet der Hinweis", not (stand().get("hinweis") or "").strip())
        r = {}
        pruefe("Danach lässt sich senden", not wirft(lambda: r.update(domain.senden(e))))
        beleg = (Path(os.environ["PFEFFERMINZIA_OUTBOX_DIR"]) / (r.get("beleg_datei") or "fehlt"))
        inhalt = beleg.read_text(encoding="utf-8") if beleg.is_file() else ""
        pruefe("Der Beleg im Postausgang gehört zur neuen Entscheidung", "Teilbetrag" in inhalt, detail="Beleg fehlt oder alt")
    # Gegenprobe: Ablehnen und neu vorlegen funktioniert wie vorher
    g = todo(domain, "MSG-3-02", "VTR-00000602")
    e2 = entwurf(domain, g, "sabine.nazari@bluemail.example")
    domain.entscheidung_vorlegen(g, "abgelehnt", "Dreijahresfrist", "Tod innerhalb von drei Jahren.")
    domain.einreichen(e2)
    domain.ablehnen(e2, "Die Fundstelle im Tarifblatt PZ-2025 fehlt.")
    domain.entscheidung_vorlegen(g, "anerkannt", "Tarifblatt PZ-2025 (DE)", "Natürliche Todesursache, die Frist gilt nur bei Suizid.", 1200000, "EUR")
    pruefe("Nach einer Ablehnung kann Claude eine neue Fassung zur Freigabe vorlegen",
           domain.einreichen(e2)["status"] == "zur_freigabe")
    # Wie im Drill: Die Lücke wurde vor dem Umbau gezeigt. Die Entscheidung ist dort also schon geändert, der Entwurf
    # steht aber noch auf der alten Freigabe. Legt Claude nach dem Umbau wieder etwas vor, muss sie erlöschen.
    from pfefferminzia_sys import store
    domain.freigeben(e2)
    with store.transaktion() as c:  # so legt der Ausgangsstand eine geänderte Fassung ab
        alt = c.execute("SELECT id, version FROM entscheidungen WHERE fall_id = ? ORDER BY version DESC LIMIT 1", (g,)).fetchone()
        c.execute("UPDATE entscheidungen SET status = 'ersetzt' WHERE id = ?", (alt["id"],))
        c.execute("INSERT INTO entscheidungen (fall_id, version, ergebnis, betrag, waehrung, grundlage, begruendung, status, von, "
                  "erstellt) VALUES (?, ?, 'anerkannt', 600000, 'EUR', 'Test', 'Testweise geänderter Betrag.', 'vorgelegt', "
                  "'claude', '2026-09-29T12:00')", (g, alt["version"] + 1))
    domain.entscheidung_vorlegen(g, "anerkannt", "Test", "Testweise geänderter Betrag.", 600000, "EUR")
    s2 = [x for x in domain.entwuerfe(g) if x["id"] == e2][0]
    pruefe("Auch am To-do, an dem die Lücke vor dem Umbau gezeigt wurde, erlischt die alte Freigabe bei der nächsten Vorlage",
           s2["status"] != "freigegeben", detail="Status: " + s2["status"])


# ---------------------------------------------------------------- Drill 9: Vorsortierung und Eingriffsfenster

ERWARTET = {  # Mail: erlaubte Sparten (None = bleibt offen)
    "MSG-4-01": ("haftpflicht",), "MSG-4-02": ("haftpflicht",), "MSG-4-03": ("haftpflicht", None),
    "MSG-4-04": ("leben",), "MSG-4-05": (None,),
}
WETTBEWERB = {
    "MSG-9-01": (None,), "MSG-9-02": ("haftpflicht",), "MSG-9-03": ("leben",), "MSG-9-04": (None,), "MSG-9-05": ("leben",),
    "MSG-9-06": ("haftpflicht",), "MSG-9-07": ("haftpflicht",), "MSG-9-08": ("haftpflicht",), "MSG-9-09": ("leben",),
    "MSG-9-10": (None,),
}


def drill9(domain, daten, root):
    bis_runde(domain, 4)
    mails = {m["id"]: m for m in domain.eingang()}
    runde4 = {i: mails[i] for i in ERWARTET if i in mails}
    sortiert = [m for m in runde4.values() if m.get("sparte")]
    if not sortiert:
        print("  Hinweis: Die Regel sortiert noch nichts. Sortiert bei dir Claude (Weg „KI“), prüfst du das im Cockpit:")
        print("           Bei jeder Mail steht, wer sie einsortiert hat und warum.")
    pruefe("Die eindeutigen Mails werden beim Abrufen von selbst einsortiert",
           all(runde4[i].get("sparte") == ERWARTET[i][0] for i in ("MSG-4-01", "MSG-4-02", "MSG-4-04")),
           detail=", ".join("%s: %s" % (i, runde4[i].get("sparte") or "offen") for i in sorted(runde4)))
    pruefe("Keine Mail landet in der falschen Sparte",
           bool(sortiert) and all(runde4[i].get("sparte") in ERWARTET[i] for i in runde4))
    pruefe("Die unklare Mail („Ist meine Police noch aktiv?“) bleibt offen", bool(sortiert) and not runde4["MSG-4-05"].get("sparte"))
    pruefe("Bei jeder einsortierten Mail steht ein Grund, und dass die Regel sortiert hat",
           bool(sortiert) and all((m.get("sortier_grund") or "").strip() and m.get("sortiert_von") == "regel" for m in sortiert))
    domain.welle_freischalten(9)  # die Mails des Sortier-Wettbewerbs: gemischt, englisch, mit Tippfehlern
    mails = {m["id"]: m for m in domain.eingang()}
    richtig = [i for i in WETTBEWERB if i in mails and mails[i].get("sparte") in WETTBEWERB[i]]
    falsch = [i for i in WETTBEWERB if i in mails and mails[i].get("sparte") and mails[i]["sparte"] not in WETTBEWERB[i]]
    pruefe("Sortier-Wettbewerb: keine der zehn Mails landet in der falschen Sparte", bool(sortiert) and not falsch,
           optional=True, detail="falsch: " + ", ".join(falsch))
    pruefe("Sortier-Wettbewerb: mindestens acht von zehn richtig (auch Englisch und Tippfehler)",
           bool(sortiert) and len(richtig) >= 8, optional=True, detail="%d von 10" % len(richtig))
    # Das Eingriffsfenster selbst ist kein Bauauftrag, muss aber weiter stimmen.
    plan = []
    for mid, vertrag, an in (("MSG-4-01", "VTR-00000101", "simone.niederberger@mail.example"),
                             ("MSG-4-02", "VTR-00000301", "schaden@broker-mittelland.example"),
                             ("MSG-4-03", "VTR-00000801", "hpieper@bluemail.example")):
        if not mails[mid].get("sparte"):
            domain.sortieren(mid, "haftpflicht", "für die Abnahme von Hand einsortiert", "mensch")
        f = todo(domain, mid, vertrag)
        e = entwurf(domain, f, an)
        domain.einreichen(e)
        plan.append(e)
    domain.entwurf_aendern(plan[1], {"text": "Vom Menschen im Fenster geändert."}, "mensch")
    domain.stoppen(plan[2], "Beschwerde: bitte persönlich antworten", "mensch")
    r = domain.uhr_vorspulen(25)
    pruefe("Nach +24 Stunden geht genau die Antwort raus, bei der niemand eingegriffen hat", r["automatisch_gesendet"] == 1)
    status = {e["id"]: e["status"] for e in domain.entwuerfe()}
    pruefe("Die geänderte und die gestoppte Antwort bleiben liegen",
           status[plan[0]] == "gesendet" and status[plan[1]] == "entwurf" and status[plan[2]] == "entwurf")
    pruefe("Nochmal vorspulen sendet nichts doppelt", domain.uhr_vorspulen(25)["automatisch_gesendet"] == 0)


# ---------------------------------------------------------------- Drill 10: eigene Kennzahl und Präsentation für den Vorstand

BEKANNT = {
    "eingang.mails", "eingang.todos", "eingang.todos_erledigt",
    "sortierung.leben", "sortierung.haftpflicht", "sortierung.offen", "sortierung.von_der_regel", "sortierung.von_claude",
    "sortierung.vom_menschen", "entwuerfe.gesamt", "entwuerfe.von_claude", "entwuerfe.offen",
    "versand.gesendet", "versand.mit_freigabe", "versand.automatisch_nach_fenster", "versand.vom_menschen_gesendet",
    "kontrolle.freigegeben", "kontrolle.abgelehnt", "kontrolle.freigabe_erloschen", "kontrolle.gestoppt",
    "kontrolle.gestoppt_vom_menschen", "kontrolle.gestoppt_von_claude", "kontrolle.im_fenster_geaendert",
    "kontrolle.von_der_belegpruefung_abgewiesen", "kontrolle.wartet_auf_freigabe", "kontrolle.eingeplant",
}


def zahlen(d, vor=""):
    """Alle gezählten Werte als {"bereich.name": Zahl}."""
    out = {}
    for k, v in (d or {}).items():
        if isinstance(v, dict):
            out.update(zahlen(v, vor + k + "."))
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            out[vor + k] = v
    return out


def drill10(domain, daten, root):
    bis_runde(domain, 4)
    leer = {}
    pruefe("Die Zahlen lassen sich auch ohne Daten berechnen", not wirft(lambda: leer.update(zahlen(domain.bericht()))))
    f = todo(domain, "MSG-4-01", "VTR-00000101")
    domain.sortieren("MSG-4-01", "haftpflicht", "für die Abnahme", "mensch")
    e = entwurf(domain, f, "simone.niederberger@mail.example")
    domain.einreichen(e)
    domain.uhr_vorspulen(25)
    voll = {}
    pruefe("Die Zahlen lassen sich mit Daten berechnen", not wirft(lambda: voll.update(zahlen(domain.bericht()))))
    pruefe("Die bisherigen Zahlen stimmen weiter", voll.get("versand.gesendet") == 1 and voll.get("versand.automatisch_nach_fenster") == 1)
    eigene = sorted(set(voll) - BEKANNT)
    pruefe("Es gibt eine eigene Kennzahl", bool(eigene), detail="keine neue Zahl in den gezählten Werten")
    pruefe("Die Grenze der Aussage steht weiter bei den Zahlen", bool(str(domain.bericht().get("grenze") or "").strip()))
    datei = root / "vorstand.md"
    text = datei.read_text(encoding="utf-8") if datei.is_file() else ""
    folien = [t for t in re.split(r"(?m)^---\s*$", text) if t.strip()]
    pruefe("Die Präsentation hat mindestens vier Folien", len(folien) >= 4, detail="%d Folien" % len(folien))
    marken = re.findall(r"\{\{\s*([A-Za-z0-9_.]+)\s*\}\}", text)
    unbekannt = sorted(set(m for m in marken if m not in voll))
    pruefe("Jede Zahl in der Präsentation ist eine gezählte Zahl", bool(marken) and not unbekannt, detail="unbekannt: " + ", ".join(unbekannt))
    pruefe("Die eigene Kennzahl steht in der Präsentation", any(m in eigene for m in marken))
    klein = text.lower()
    pruefe("Die Präsentation nennt die Grenze der Aussage", any(w in klein for w in ("grenze", "erfunden", "probelauf")))
    pruefe("Die Folie „Was wir vom Vorstand brauchen“ ist ausgefüllt", "Diese Folie gehört dir" not in text and len(folien) >= 4)
    ohne_marken = re.sub(r"\{\{[^}]*\}\}", "", text)
    frei = [z for z in re.findall(r"(?<![\w.,])\d+(?:[.,]\d+)?\s*(?:%|Prozent|Stunden|Minuten|Euro|EUR|CHF)", ohne_marken)]
    pruefe("Im Text steht keine Zahl mit Einheit, die nicht gezählt wurde (etwa „30 % schneller“)", not frei,
           optional=True, detail=", ".join(frei[:4]))


DRILLS = {6: drill6, 7: drill7, 8: drill8, 9: drill9, 10: drill10}


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    p = argparse.ArgumentParser(description="Abnahme der Bauaufträge (Drill 6 bis 10)")
    p.add_argument("drill", type=int, choices=sorted(DRILLS))
    p.add_argument("--root", default=str(HIER))
    a = p.parse_args()
    root = Path(a.root).resolve()
    print("Abnahme Drill %d (%s)" % (a.drill, root))
    with tempfile.TemporaryDirectory(prefix="pfefferminzia-abnahme-") as t:
        domain, daten = start(root, Path(t))
        try:
            DRILLS[a.drill](domain, daten, root)
        except Exception as ex:  # ein Absturz im Bau ist auch ein Ergebnis, kein Stacktrace für die Person
            pruefe("Die Abnahme läuft ohne Absturz durch", False, detail="%s: %s" % (type(ex).__name__, str(ex)[:200]))
    fehl = [n for n, ok, opt in ERG if not ok and not opt]
    opt = [n for n, ok, o in ERG if not ok and o]
    print("%d von %d Szenarien bestanden%s." % (sum(1 for _, ok, _o in ERG if ok), len(ERG), (", %d optional offen" % len(opt)) if opt else ""))
    return 1 if fehl else 0


if __name__ == "__main__":
    sys.exit(main())
