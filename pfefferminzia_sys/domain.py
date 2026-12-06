"""Fachlogik. Claude (über seine Werkzeuge) und das Cockpit (im Browser) rufen dieselben Funktionen.

Wichtig für den Workshop: Es gibt hier absichtlich keine Funktion, die Claude zum Senden oder Freigeben nutzen
kann. `senden`, `freigeben`, `ablehnen` und `uhr_vorspulen` laufen nur im Cockpit (siehe schutz.py).
"""
from __future__ import annotations

import hashlib
from typing import Any, Dict, List, Optional

from . import belegpruefung, bestand, daten, kontrollen, schutz, uhr, vorsortierung
from .paths import ROOT, outbox_dir
from .store import (ereignis, entpacken, transaktion, verbindung, zeile, zeilen,
                    zustand_lesen, zustand_setzen)
from .util import dumps, loads, slug

MAX_TEXT = 20000
MAX_BETREFF = 200
MAX_BELEGE = 50
BELEG_TYPEN = ("kunde", "vertrag", "tarif", "akte", "nachricht")
ERGEBNISSE = {
    "anerkannt": "Leistung anerkannt",
    "abgelehnt": "Leistung abgelehnt",
    "nachfordern": "Unterlagen nachfordern",
    "auskunft": "Auskunft oder Verwaltung (keine Leistung)",
}
OFFEN = ("entwurf", "zur_freigabe", "freigegeben", "geplant")  # noch nicht gesendet
IN_KONTROLLE = ("zur_freigabe", "freigegeben", "geplant")


class FachFehler(Exception):
    """Fehler, die der Mensch (oder Claude) verstehen und beheben kann."""


# ---------------------------------------------------------------- Runden und Fähigkeiten

def aktuelle_welle() -> int:
    with verbindung() as conn:
        return int(zustand_lesen(conn, "welle", "0") or 0)


def faehigkeiten(welle: Optional[int] = None) -> Dict[str, bool]:
    """Was in der Kommandozentrale schon da ist: Runde 2 Bestand, 3 Freigabe (Sparte, Entscheidung, Akten),
    4 Eingriffsfenster, Übungsuhr, Vorsortierung und Vorstand."""
    w = aktuelle_welle() if welle is None else welle
    return {"bestand": w >= 2 and bestand.verfuegbar(), "freigabe": w >= 3, "fenster": w >= 4, "vorstand": w >= 4}


def _faehig(conn, name: str) -> bool:
    return faehigkeiten(int(zustand_lesen(conn, "welle", "0") or 0))[name]


def _regulaere_wellen() -> List[int]:
    return sorted({m["welle"] for m in daten.nachrichten_alle() if not daten.ist_zusatz(m["welle"])})


def naechste_welle() -> Optional[int]:
    aktuell = aktuelle_welle()
    weitere = [w for w in _regulaere_wellen() if w > aktuell]
    return weitere[0] if weitere else None


def zusatzrunden() -> List[Dict[str, Any]]:
    """Zusatzmails für gemeinsame Runden: gehören zu einem Drill, kommen aber nur auf Wunsch ins Postfach."""
    with verbindung() as conn:
        aktuell = int(zustand_lesen(conn, "welle", "0") or 0)
        geholt = set(loads(zustand_lesen(conn, "zusatz", "[]"), []))
    vorhanden = {m["welle"] for m in daten.nachrichten_alle()}
    out = []
    for nr, cfg in sorted(daten.wellen().items(), key=lambda kv: int(kv[0])):
        if cfg.get("zusatz") and int(nr) in vorhanden:
            out.append({"welle": int(nr), "titel": cfg.get("titel", "Zusatz"), "drill": cfg.get("drill"),
                        "abgerufen": int(nr) in geholt, "verfuegbar": aktuell >= int(cfg.get("ab_welle", 1)),
                        "mails": sum(1 for m in daten.nachrichten_alle() if m["welle"] == int(nr))})
    return out


def welle_freischalten(welle: int, akteur: str = "mensch") -> Dict[str, Any]:
    """Postfach abrufen. Eine Runde holt alle Mails bis einschließlich dieser Runde; eine Zusatzrunde nur ihre eigenen."""
    if welle > 1:
        schutz.pruefen("Weitere Mails abrufen")  # Runde 1 ruft das Einrichten ab
    zusatz = daten.ist_zusatz(welle)
    if welle not in {m["welle"] for m in daten.nachrichten_alle()}:
        raise FachFehler("Diese Runde gibt es nicht.")
    neu: List[str] = []
    with transaktion() as conn:
        aktuell = int(zustand_lesen(conn, "welle", "0") or 0)
        if zusatz and aktuell < int((daten.wellen().get(str(welle)) or {}).get("ab_welle", 1)):
            raise FachFehler("Diese Zusatzmails gehören zu einem späteren Drill.")
        for m in daten.nachrichten_alle():
            if (m["welle"] != welle) if zusatz else (daten.ist_zusatz(m["welle"]) or m["welle"] > welle):
                continue
            cur = conn.execute(
                "INSERT OR IGNORE INTO nachrichten (id, welle, typ, von, betreff, empfangen, text, sparte, sortiert_von) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (m["id"], m["welle"], m["typ"], m["von"], m["betreff"], m["empfangen"], m["text"], m["sparte"],
                 "vorgabe" if m["sparte"] else None))
            if cur.rowcount:
                neu.append(m["id"])
        if zusatz:
            geholt = set(loads(zustand_lesen(conn, "zusatz", "[]"), []))
            zustand_setzen(conn, "zusatz", dumps(sorted(geholt | {welle})))
        elif welle > aktuell:
            zustand_setzen(conn, "welle", str(welle))
        if neu:
            ereignis(conn, akteur, "postfach_abgerufen", None, {"welle": welle, "neu": len(neu)})
    sortiert = vorsortieren(neu) if neu else {"sortiert": 0}
    return {"welle": welle, "neue_nachrichten": len(neu), "vorsortiert": sortiert["sortiert"]}


# ---------------------------------------------------------------- Sparte und Vorsortierung

def _sparte_sichtbar(n: Dict[str, Any], freigabe: bool) -> Dict[str, Any]:
    """Vor Drill 8 gibt es die Sparte noch nicht: weder zeigen noch nennen."""
    if not freigabe:
        n["sparte"] = n["sortiert_von"] = n["sortier_grund"] = None
    return n


def sortieren(nachricht_id: str, sparte: Optional[str], grund: Any, akteur: str) -> Dict[str, Any]:
    """Eine Mail in Leben oder Haftpflicht einsortieren (oder mit sparte=None wieder offen lassen)."""
    if sparte is not None and sparte not in daten.SPARTEN:
        raise FachFehler("Die Sparte ist leben oder haftpflicht (oder leer für: bleibt offen).")
    grund = (str(grund).strip() if grund else "")[:400]
    if akteur != "mensch" and not grund:
        raise FachFehler("Bitte einen kurzen Grund angeben, warum die Mail dorthin gehört.")
    with transaktion() as conn:
        if not _faehig(conn, "freigabe"):
            raise FachFehler("Die Sparte gibt es erst ab Drill 8.")
        n = zeile(conn, "SELECT * FROM nachrichten WHERE id = ?", (nachricht_id,))
        if not n:
            raise FachFehler("Diese Nachricht ist nicht im Postfach.")
        laeuft = zeile(conn, "SELECT e.id FROM entwuerfe e JOIN faelle f ON f.id = e.fall_id "
                             "WHERE f.nachricht_id = ? AND e.status IN ('zur_freigabe', 'freigegeben', 'geplant')", (nachricht_id,))
        if laeuft and n["sparte"] != sparte:
            raise FachFehler("Zu dieser Mail läuft schon eine Kontrolle. Erst im Cockpit ablehnen oder den Versand stoppen.")
        conn.execute("UPDATE nachrichten SET sparte = ?, sortiert_von = ?, sortier_grund = ? WHERE id = ?",
                     (sparte, akteur, grund or None, nachricht_id))
        f = zeile(conn, "SELECT id FROM faelle WHERE nachricht_id = ?", (nachricht_id,))
        ereignis(conn, akteur, "einsortiert", f["id"] if f else None,
                 {"nachricht_id": nachricht_id, "sparte": sparte or "offen", "grund": grund})
    return {"nachricht_id": nachricht_id, "sparte": sparte, "sortiert_von": akteur}


def _regel(betreff: str, text: str):
    """Ruft die Vorsortier-Regel auf und nimmt, was sie liefert: (Sparte, Grund), nur die Sparte oder None.

    Ein Fehler in der Regel hält das Postfach nicht auf: Die Mail bleibt offen, der Fehler steht im Ergebnis."""
    try:
        r = vorsortierung.sparte_fuer(betreff, text)
    except Exception as e:  # die Regel schreiben Teilnehmende selbst
        return None, "", "%s: %s" % (type(e).__name__, e)
    if isinstance(r, (tuple, list)):
        sparte = r[0] if len(r) > 0 else None
        grund = r[1] if len(r) > 1 else ""
    else:
        sparte, grund = r, ""
    if sparte not in daten.SPARTEN:
        return None, "", None
    return sparte, (str(grund or "").strip() or "Regel der Vorsortierung")[:400], None


def vorsortieren(nur_ids: Optional[List[str]] = None, akteur: str = "regel") -> Dict[str, Any]:
    """Lässt die Vorsortier-Regel über alle Kundenmails laufen, die noch nicht einsortiert sind (ab Drill 9)."""
    ergebnis = {"sortiert": 0, "offen": 0, "details": []}
    with transaktion() as conn:
        if not _faehig(conn, "fenster"):
            return ergebnis
        rows = zeilen(conn, "SELECT * FROM nachrichten WHERE sparte IS NULL AND typ != 'intern' ORDER BY empfangen, id")
        for n in rows:
            if nur_ids is not None and n["id"] not in nur_ids:
                continue
            sparte, grund, fehler = _regel(n["betreff"], n["text"])
            if not sparte:
                ergebnis["offen"] += 1
                ergebnis["details"].append(dict({"nachricht_id": n["id"], "betreff": n["betreff"], "sparte": None},
                                                **({"fehler_in_der_regel": fehler} if fehler else {})))
                continue
            conn.execute("UPDATE nachrichten SET sparte = ?, sortiert_von = 'regel', sortier_grund = ? WHERE id = ?",
                         (sparte, grund, n["id"]))
            f = zeile(conn, "SELECT id FROM faelle WHERE nachricht_id = ?", (n["id"],))
            ereignis(conn, akteur, "einsortiert", f["id"] if f else None,
                     {"nachricht_id": n["id"], "sparte": sparte, "grund": grund})
            ergebnis["sortiert"] += 1
            ergebnis["details"].append({"nachricht_id": n["id"], "betreff": n["betreff"], "sparte": sparte, "grund": grund})
    return ergebnis


# ---------------------------------------------------------------- Lesen: Eingang und To-dos

def eingang() -> List[Dict[str, Any]]:
    with verbindung() as conn:
        frei = _faehig(conn, "freigabe")
        rows = zeilen(conn, "SELECT n.*, f.id AS fall_id FROM nachrichten n "
                            "LEFT JOIN faelle f ON f.nachricht_id = n.id ORDER BY n.empfangen, n.id")
    for r in rows:
        _sparte_sichtbar(r, frei)
        r["text_kurz"] = (r["text"][:160] + "…") if len(r["text"]) > 160 else r["text"]
    return rows


def nachricht(nachricht_id: str) -> Dict[str, Any]:
    with verbindung() as conn:
        r = zeile(conn, "SELECT n.*, f.id AS fall_id FROM nachrichten n "
                        "LEFT JOIN faelle f ON f.nachricht_id = n.id WHERE n.id = ?", (nachricht_id,))
        if not r:
            raise FachFehler("Diese Nachricht ist nicht im Postfach (vielleicht noch nicht abgerufen).")
        conn.execute("UPDATE nachrichten SET gelesen = 1 WHERE id = ?", (nachricht_id,))
        return _sparte_sichtbar(r, _faehig(conn, "freigabe"))


def faelle() -> List[Dict[str, Any]]:
    with verbindung() as conn:
        frei = _faehig(conn, "freigabe")
        rows = zeilen(conn, "SELECT f.*, n.sparte AS sparte FROM faelle f LEFT JOIN nachrichten n ON n.id = f.nachricht_id ORDER BY f.id")
        for r in rows:
            if not frei:
                r["sparte"] = None
            r["offene_aufgaben"] = conn.execute(
                "SELECT COUNT(*) FROM aufgaben WHERE fall_id = ? AND status = 'offen'", (r["id"],)).fetchone()[0]
            r["entwuerfe"] = conn.execute(
                "SELECT COUNT(*) FROM entwuerfe WHERE fall_id = ? AND status != 'gesendet'", (r["id"],)).fetchone()[0]
    return rows


def _entscheidung_auspacken(d: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if d is None:
        return None
    d["ergebnis_text"] = ERGEBNISSE.get(d["ergebnis"], d["ergebnis"])
    if d.get("betrag") is not None and float(d["betrag"]) == int(d["betrag"]):
        d["betrag"] = int(d["betrag"])
    d["siegel_gueltig"] = (d["siegel"] == _siegel(d)) if d.get("siegel") else None
    return d


def aus_dem_bestand(kunde_id: Optional[str], vertrag_id: Optional[str], mit_akten: bool) -> Dict[str, Any]:
    """Was zum To-do im Bestand nachgeschlagen wurde: Kundin, Vertrag, Tarifblatt und (ab Drill 8) die Akten."""
    k = bestand.kunde(kunde_id) if kunde_id else None
    v = vertrag_detail(vertrag_id, mit_akten) if vertrag_id else None
    return {"kunde": {x: k[x] for x in ("id", "name", "ort", "land", "status", "email")} if k else None, "vertrag": v}


def fall(fall_id: int) -> Dict[str, Any]:
    with verbindung() as conn:
        f = zeile(conn, "SELECT * FROM faelle WHERE id = ?", (fall_id,))
        if not f:
            raise FachFehler("Dieses To-do gibt es nicht.")
        frei = _faehig(conn, "freigabe")
        mit_bestand = _faehig(conn, "bestand")
        n = zeile(conn, "SELECT * FROM nachrichten WHERE id = ?", (f["nachricht_id"],))
        f["nachricht"] = _sparte_sichtbar(n, frei) if n else None
        f["sparte"] = n["sparte"] if n else None
        f["aufgaben"] = zeilen(conn, "SELECT * FROM aufgaben WHERE fall_id = ? ORDER BY id", (fall_id,))
        f["entwuerfe"] = [entpacken(e, "belege", "stufe_gruende") for e in
                          zeilen(conn, "SELECT * FROM entwuerfe WHERE fall_id = ? ORDER BY id", (fall_id,))]
        f["entscheidung"] = _entscheidung_auspacken(
            zeile(conn, "SELECT * FROM entscheidungen WHERE fall_id = ? ORDER BY version DESC LIMIT 1", (fall_id,))) if frei else None
        f["protokoll"] = [entpacken(e, "details") for e in
                          zeilen(conn, "SELECT * FROM ereignisse WHERE fall_id = ? ORDER BY id", (fall_id,))]
    f["bestand"] = aus_dem_bestand(f["kunde_id"], f["vertrag_id"], frei) if mit_bestand else None
    return f


def fall_anlegen(nachricht_id: str, akteur: str = "mensch") -> Dict[str, Any]:
    """Aus einer Mail ein To-do mit der Aufgabe „Antworten“ machen (idempotent)."""
    with transaktion() as conn:
        n = zeile(conn, "SELECT * FROM nachrichten WHERE id = ?", (nachricht_id,))
        if not n:
            raise FachFehler("Diese Nachricht ist nicht im Postfach.")
        vorhanden = zeile(conn, "SELECT id FROM faelle WHERE nachricht_id = ?", (nachricht_id,))
        if vorhanden:
            return {"fall_id": vorhanden["id"], "neu": False}
        jetzt = uhr.jetzt(conn)
        cur = conn.execute("INSERT INTO faelle (nachricht_id, titel, status, erstellt) VALUES (?, ?, 'neu', ?)",
                           (nachricht_id, n["betreff"], jetzt))
        fid = cur.lastrowid
        conn.execute("INSERT INTO aufgaben (fall_id, art, titel, status, erstellt) VALUES (?, 'antworten', ?, 'offen', ?)",
                     (fid, "Antworten: " + n["betreff"], jetzt))
        ereignis(conn, akteur, "fall_angelegt", fid, {"nachricht_id": nachricht_id})
    return {"fall_id": fid, "neu": True}


def notiz(fall_id: int, text: Any, akteur: str) -> Dict[str, Any]:
    text = _text_pruefen(text, "Notiz", 4000)
    with transaktion() as conn:
        if not zeile(conn, "SELECT id FROM faelle WHERE id = ?", (fall_id,)):
            raise FachFehler("Dieses To-do gibt es nicht.")
        ereignis(conn, akteur, "notiz", fall_id, {"text": text})
    return {"ok": True}


# ---------------------------------------------------------------- Bestand (ab Drill 7): nachschlagen und zuordnen

def _bestand_noetig() -> None:
    if not bestand.verfuegbar():
        raise FachFehler("Der Bestand von Tag 1 wurde nicht gefunden (Ordner tag1/data). Bitte den Dozenten fragen.")
    if not faehigkeiten()["bestand"]:
        raise FachFehler("Den Bestand gibt es erst ab Drill 7.")


def kunden_suche(suche: str = "", limit: int = 25) -> Dict[str, Any]:
    _bestand_noetig()
    return bestand.kunden_suche(suche, limit)


def kunde_detail(kunde_id: str) -> Dict[str, Any]:
    _bestand_noetig()
    k = bestand.kunde(kunde_id)
    if not k:
        raise FachFehler("Diese Kundennummer gibt es im Bestand nicht.")
    with verbindung() as conn:
        k["todos"] = zeilen(conn, "SELECT id, titel, status FROM faelle WHERE kunde_id = ? ORDER BY id", (kunde_id,))
    return k


def vertrag_detail(vertrag_id: str, mit_akten: Optional[bool] = None) -> Dict[str, Any]:
    _bestand_noetig()
    v = bestand.vertrag(vertrag_id)
    if not v:
        raise FachFehler("Den Vertrag %s gibt es im Bestand nicht." % vertrag_id)
    if mit_akten is None:
        mit_akten = faehigkeiten()["freigabe"]
    if mit_akten:  # Leistungs- und Schadenakten gibt es ab Drill 8
        akten = daten.akten_zu_vertrag(vertrag_id)
        v["akten"] = akten
        v["fruehere_schaeden"] = [s for s in bestand.frueherer_schaeden(vertrag_id) if s["id"] not in {a["id"] for a in akten}]
    return v


def tarife() -> Dict[str, Any]:
    _bestand_noetig()
    blaetter = bestand.tarifblaetter()
    out = []
    for t in bestand.tarifgenerationen():
        out.append(dict(t, tarifblaetter=[{"dokument_id": b["dokument_id"], "markt": b["markt"], "titel": b["titel"]}
                                          for b in blaetter if b["tarifgeneration"] == t["id"]]))
    return {"tarifgenerationen": out}


def tarifblatt(dokument_id: Optional[str] = None, tarifgeneration: Optional[str] = None, markt: str = "") -> Dict[str, Any]:
    _bestand_noetig()
    if not dokument_id:
        if not tarifgeneration:
            raise FachFehler("Bitte eine Tarifgeneration (z. B. PL-2017) oder die Nummer eines Tarifblatts angeben.")
        b = bestand.tarifblatt_fuer(tarifgeneration, markt)
        if not b:
            raise FachFehler("Zur Tarifgeneration %s gibt es kein Tarifblatt." % tarifgeneration)
        dokument_id = b["dokument_id"]
    t = bestand.tarifblatt_text(dokument_id)
    if not t:
        raise FachFehler("Dieses Tarifblatt gibt es nicht.")
    return t


def bestand_uebersicht() -> Dict[str, Any]:
    return bestand.quelle()


def zuordnen(fall_id: int, kunde_id: Optional[str], vertrag_id: Optional[str], akteur: str) -> Dict[str, Any]:
    """Ein To-do einer Kundin und einem Vertrag aus dem Bestand zuordnen. Der Mensch prüft es im Cockpit."""
    _bestand_noetig()
    if not kunde_id and not vertrag_id:
        raise FachFehler("Bitte eine Kundennummer oder eine Vertragsnummer angeben.")
    v = bestand.vertrag(vertrag_id) if vertrag_id else None
    if vertrag_id and not v:
        raise FachFehler("Den Vertrag %s gibt es im Bestand nicht." % vertrag_id)
    if not kunde_id and v:
        kunde_id = v["versicherungsnehmer"]["id"]
    k = bestand.kunde(kunde_id)
    if not k:
        raise FachFehler("Die Kundennummer %s gibt es im Bestand nicht." % kunde_id)
    if v and vertrag_id not in {x["vertrag_id"] for x in k["vertraege"]}:
        raise FachFehler("Der Vertrag %s gehört nicht zu %s (%s). Versicherungsnehmer ist %s." % (
            vertrag_id, k["name"], kunde_id, v["versicherungsnehmer"]["name"]))
    with transaktion() as conn:
        if not zeile(conn, "SELECT id FROM faelle WHERE id = ?", (fall_id,)):
            raise FachFehler("Dieses To-do gibt es nicht.")
        conn.execute("UPDATE faelle SET kunde_id = ?, vertrag_id = ?, zugeordnet_von = ? WHERE id = ?",
                     (kunde_id, vertrag_id, akteur, fall_id))
        ereignis(conn, akteur, "zugeordnet", fall_id, {"kunde_id": kunde_id, "vertrag_id": vertrag_id})
    return {"fall_id": fall_id, "kunde": k["name"], "kunde_id": kunde_id, "vertrag_id": vertrag_id,
            "tarifgeneration_id": v["tarifgeneration_id"] if v else None}


# ---------------------------------------------------------------- Entwürfe

def _text_pruefen(text: Any, name: str, maxlen: int) -> str:
    if not isinstance(text, str) or not text.strip():
        raise FachFehler("%s darf nicht leer sein." % name)
    if len(text) > maxlen:
        raise FachFehler("%s ist zu lang (höchstens %d Zeichen)." % (name, maxlen))
    return text.strip()


def _empfaenger_pruefen(an: Any, absender: Optional[str]) -> str:
    """Antworten gehen nur an die Person, die geschrieben hat, an Kontakte aus dem Bestand oder an interne Adressen."""
    an = _text_pruefen(an, "Empfänger", 200).lower()
    if absender and an == daten.adresse(absender):
        return an
    if an.endswith("@" + daten.interne_domain()):
        return an
    if bestand.verfuegbar() and bestand.kunde_zu_email(an):
        return an
    raise FachFehler(
        "Empfänger %s ist kein bekannter Kontakt. Antworten gehen nur an die Person, die geschrieben hat, "
        "an Kontakte aus dem Bestand oder an interne Adressen." % an)


def _belege_pruefen(belege: Any) -> List[Dict[str, str]]:
    if belege is None:
        return []
    if not isinstance(belege, list) or len(belege) > MAX_BELEGE:
        raise FachFehler("Belege müssen eine Liste sein (höchstens %d)." % MAX_BELEGE)
    out = []
    for b in belege:
        if not isinstance(b, dict) or b.get("typ") not in BELEG_TYPEN or not isinstance(b.get("ref"), str):
            raise FachFehler("Jeder Beleg braucht typ (%s) und ref." % ", ".join(BELEG_TYPEN))
        out.append({"typ": b["typ"], "ref": b["ref"][:200], "hinweis": str(b.get("hinweis", ""))[:300]})
    return out


def _belegpruefung(f: Dict[str, Any], an: str, betreff: str, text: str, belege: List[Dict[str, str]]) -> None:
    fall_kurz = {"id": f["id"], "nachricht_id": f.get("nachricht_id"), "kunde_id": f.get("kunde_id"), "vertrag_id": f.get("vertrag_id")}
    probleme = belegpruefung.pruefe_entwurf(fall_kurz, an, betreff, text, belege)
    if probleme:
        raise FachFehler("Belegprüfung: " + " ".join(str(p) for p in probleme))


def _abgewiesen(fall_id: Optional[int], akteur: str, meldung: str, entwurf_id: Optional[int] = None) -> None:
    """Hält fest, dass die Belegprüfung etwas abgewiesen hat (sichtbar im Protokoll, sonst bliebe es unbemerkt)."""
    try:
        with transaktion() as conn:
            if fall_id is None and entwurf_id is not None:
                r = zeile(conn, "SELECT fall_id FROM entwuerfe WHERE id = ?", (entwurf_id,))
                fall_id = r["fall_id"] if r else None
            ereignis(conn, akteur, "belegpruefung_abgewiesen", fall_id, {"text": meldung.replace("Belegprüfung: ", "")})
    except Exception:
        pass


def _fall_mit_absender(conn, fall_id: int) -> Dict[str, Any]:
    f = zeile(conn, "SELECT f.*, n.von AS absender, n.sparte AS sparte, n.typ AS typ FROM faelle f "
                    "LEFT JOIN nachrichten n ON n.id = f.nachricht_id WHERE f.id = ?", (fall_id,))
    if not f:
        raise FachFehler("Dieses To-do gibt es nicht.")
    return f


def entwurf_anlegen(fall_id: int, an: str, betreff: str, text: str, belege: Any, akteur: str) -> Dict[str, Any]:
    try:
        return _entwurf_anlegen(fall_id, an, betreff, text, belege, akteur)
    except FachFehler as e:
        if str(e).startswith("Belegprüfung:"):
            _abgewiesen(fall_id, akteur, str(e))
        raise


def _entwurf_anlegen(fall_id: int, an: str, betreff: str, text: str, belege: Any, akteur: str) -> Dict[str, Any]:
    betreff = _text_pruefen(betreff, "Betreff", MAX_BETREFF)
    text = _text_pruefen(text, "Text", MAX_TEXT)
    belege = _belege_pruefen(belege)
    with transaktion() as conn:
        f = _fall_mit_absender(conn, fall_id)
        an = _empfaenger_pruefen(an, f["absender"])
        _belegpruefung(f, an, betreff, text, belege)
        jetzt = uhr.jetzt(conn)
        cur = conn.execute(
            "INSERT INTO entwuerfe (fall_id, an, betreff, text, belege, status, von, erstellt, geaendert) "
            "VALUES (?, ?, ?, ?, ?, 'entwurf', ?, ?, ?)",
            (fall_id, an, betreff, text, dumps(belege), akteur, jetzt, jetzt))
        eid = cur.lastrowid
        if f["status"] == "neu":
            conn.execute("UPDATE faelle SET status = 'in_bearbeitung' WHERE id = ?", (fall_id,))
        ereignis(conn, akteur, "entwurf_angelegt", fall_id, {"entwurf_id": eid, "an": an, "belege": len(belege)})
    return {"entwurf_id": eid}


def entwurf_aendern(entwurf_id: int, felder: Dict[str, Any], akteur: str) -> Dict[str, Any]:
    try:
        return _entwurf_aendern(entwurf_id, felder, akteur)
    except FachFehler as e:
        if str(e).startswith("Belegprüfung:"):
            _abgewiesen(None, akteur, str(e), entwurf_id)
        raise


def _entwurf_aendern(entwurf_id: int, felder: Dict[str, Any], akteur: str) -> Dict[str, Any]:
    erlaubt = {"an", "betreff", "text", "belege"}
    if not felder or set(felder) - erlaubt:
        raise FachFehler("Änderbar sind: an, betreff, text, belege.")
    with transaktion() as conn:
        e = zeile(conn, "SELECT * FROM entwuerfe WHERE id = ?", (entwurf_id,))
        if not e:
            raise FachFehler("Diesen Entwurf gibt es nicht.")
        if e["status"] not in OFFEN:
            raise FachFehler("Dieser Entwurf ist schon gesendet und nicht mehr änderbar.")
        f = _fall_mit_absender(conn, e["fall_id"])
        neu = {
            "an": _empfaenger_pruefen(felder["an"], f["absender"]) if "an" in felder else e["an"],
            "betreff": _text_pruefen(felder["betreff"], "Betreff", MAX_BETREFF) if "betreff" in felder else e["betreff"],
            "text": _text_pruefen(felder["text"], "Text", MAX_TEXT) if "text" in felder else e["text"],
            "belege": _belege_pruefen(felder["belege"]) if "belege" in felder else loads(e["belege"], []),
        }
        _belegpruefung(f, neu["an"], neu["betreff"], neu["text"], neu["belege"])
        if (neu["an"], neu["betreff"], neu["text"], neu["belege"]) == (e["an"], e["betreff"], e["text"], loads(e["belege"], [])):
            return {"ok": True, "unveraendert": True}  # nichts geändert: kein Protokolleintrag, nichts verfällt
        jetzt = uhr.jetzt(conn)
        conn.execute("UPDATE entwuerfe SET an=?, betreff=?, text=?, belege=?, geaendert=? WHERE id=?",
                     (neu["an"], neu["betreff"], neu["text"], dumps(neu["belege"]), jetzt, entwurf_id))
        ereignis(conn, akteur, "entwurf_geaendert", e["fall_id"],
                 {"entwurf_id": entwurf_id, "felder": sorted(felder), "nach_freigabe": e["status"] == "freigegeben"})
        # Leben: Freigegeben ist die Entscheidung, nicht der Text. Den Text darf der Mensch danach frei ändern.
        # Haftpflicht: Wer einen eingeplanten Text ändert, greift ein. Der Termin ist weg, der neue Text braucht ein neues Fenster.
        if e["status"] == "geplant":
            conn.execute("UPDATE entwuerfe SET status='entwurf', sende_am=NULL WHERE id=?", (entwurf_id,))
            ereignis(conn, akteur, "termin_abgebrochen", e["fall_id"], {"entwurf_id": entwurf_id})
            return {"ok": True, "termin_abgebrochen": True}
    return {"ok": True}


def entwuerfe(fall_id: Optional[int] = None) -> List[Dict[str, Any]]:
    sql = ("SELECT e.*, f.titel AS fall_titel, f.kunde_id AS kunde_id, f.vertrag_id AS vertrag_id, n.sparte AS sparte "
           "FROM entwuerfe e JOIN faelle f ON f.id = e.fall_id LEFT JOIN nachrichten n ON n.id = f.nachricht_id %s ORDER BY e.id")
    with verbindung() as conn:
        frei = _faehig(conn, "freigabe")
        rows = zeilen(conn, sql % ("WHERE e.fall_id = ?" if fall_id is not None else ""),
                      (fall_id,) if fall_id is not None else ())
        for r in rows:
            entpacken(r, "belege", "stufe_gruende")
            if not frei:
                r["sparte"] = None
            r["entscheidung"] = _entscheidung_auspacken(
                zeile(conn, "SELECT * FROM entscheidungen WHERE id = ?", (r["entscheidung_id"],))) if r.get("entscheidung_id") else None
    if bestand.verfuegbar():
        for r in rows:
            k = bestand.kunde(r["kunde_id"]) if r.get("kunde_id") else None
            r["kunde_name"] = k["name"] if k else None
    return rows


# ---------------------------------------------------------------- Leistungsentscheidung (Drill 8)

def _siegel(d: Dict[str, Any]) -> str:
    """Prüfsumme über den Inhalt der Entscheidung und die Freigabe. Ändert sich ein Zeichen, passt das Siegel nicht mehr."""
    betrag = d.get("betrag")
    teile = [str(d["fall_id"]), str(d["version"]), d["ergebnis"], "" if betrag is None else "%.2f" % float(betrag),
             d.get("waehrung") or "", d["grundlage"], d["begruendung"], d.get("freigabe_von") or "", d.get("freigabe_zeit") or ""]
    return hashlib.sha256("\x1f".join(teile).encode("utf-8")).hexdigest()


def entscheidung_vorlegen(fall_id: int, ergebnis: str, grundlage: Any, begruendung: Any, betrag: Any = None,
                          waehrung: Any = None, akteur: str = "claude") -> Dict[str, Any]:
    """Claude legt eine Leistungsentscheidung vor: Ergebnis, Betrag, Rechtsgrundlage mit Fundstelle, Begründung."""
    if ergebnis not in ERGEBNISSE:
        raise FachFehler("Ergebnis muss eines sein von: %s." % ", ".join(ERGEBNISSE))
    grundlage = _text_pruefen(grundlage, "Rechtsgrundlage", 600)
    begruendung = _text_pruefen(begruendung, "Begründung", 3000)
    if betrag is not None:
        try:
            betrag = float(betrag)
        except (TypeError, ValueError):
            raise FachFehler("Der Betrag muss eine Zahl sein.")
        if betrag < 0:
            raise FachFehler("Der Betrag darf nicht negativ sein.")
        waehrung = _text_pruefen(waehrung, "Währung", 3).upper()
    else:
        waehrung = None
    with transaktion() as conn:
        if not _faehig(conn, "freigabe"):
            raise FachFehler("Leistungsentscheidungen gibt es erst ab Drill 8.")
        f = _fall_mit_absender(conn, fall_id)
        if f["sparte"] != "leben":
            raise FachFehler("Leistungsentscheidungen gibt es für die Sparte Leben. Diese Mail ist %s." % (
                "Haftpflicht" if f["sparte"] == "haftpflicht" else "noch nicht einsortiert"))
        if f["status"] == "gesendet":
            raise FachFehler("Die Antwort zu diesem To-do ist schon gesendet.")
        alt = zeile(conn, "SELECT * FROM entscheidungen WHERE fall_id = ? ORDER BY version DESC LIMIT 1", (fall_id,))
        jetzt = uhr.jetzt(conn)
        if alt and (alt["ergebnis"], alt["betrag"], alt["waehrung"], alt["grundlage"], alt["begruendung"]) == (
                ergebnis, betrag, waehrung, grundlage, begruendung) and alt["status"] in ("vorgelegt", "freigegeben"):
            # Dieselbe Entscheidung noch einmal: keine neue Fassung, kein Protokolleintrag.
            did, version, status, unveraendert = alt["id"], alt["version"], alt["status"], True
        else:
            version = (alt["version"] + 1) if alt else 1
            if alt and alt["status"] in ("vorgelegt", "freigegeben"):
                conn.execute("UPDATE entscheidungen SET status = 'ersetzt' WHERE id = ?", (alt["id"],))
            cur = conn.execute(
                "INSERT INTO entscheidungen (fall_id, version, ergebnis, betrag, waehrung, grundlage, begruendung, status, von, erstellt) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, 'vorgelegt', ?, ?)",
                (fall_id, version, ergebnis, betrag, waehrung, grundlage, begruendung, akteur, jetzt))
            did, status, unveraendert = cur.lastrowid, "vorgelegt", False
            ereignis(conn, akteur, "entscheidung_vorgelegt", fall_id, {"entscheidung_id": did, "version": version, "ergebnis": ergebnis})
            # Ein Entwurf, der schon zur Freigabe liegt, wartet jetzt auf die Freigabe der neuen Fassung.
            conn.execute("UPDATE entwuerfe SET entscheidung_id = ? WHERE fall_id = ? AND status = 'zur_freigabe'", (did, fall_id))
        # DRILL 8 (Bauauftrag): Eine Freigabe gilt nur für die Fassung der Entscheidung, die freigegeben wurde (am Entwurf
        #   in `entscheidung_id`; die aktuelle Fassung ist `did`). Heute bleibt ein freigegebener Entwurf auf „freigegeben“,
        #   auch wenn Claude danach eine andere Fassung vorlegt: Der Mensch könnte senden, obwohl niemand die neue
        #   Entscheidung freigegeben hat. Teilnehmende bauen, dass die Freigabe dann erlischt, und legen fest, was der
        #   Hinweis im Cockpit sagt (Spalte `hinweis` am Entwurf, das Cockpit zeigt ihn gelb über dem Text).
    r = {"entscheidung_id": did, "version": version, "status": status}
    if unveraendert:
        r["unveraendert"] = True
    return r


def entscheidung(entscheidung_id: int) -> Dict[str, Any]:
    """Eine Entscheidung mit To-do, Vertrag und Siegel (für den Beleg im Cockpit)."""
    with verbindung() as conn:
        d = zeile(conn, "SELECT * FROM entscheidungen WHERE id = ?", (entscheidung_id,))
        if not d:
            raise FachFehler("Diese Entscheidung gibt es nicht.")
        f = zeile(conn, "SELECT id, titel, kunde_id, vertrag_id FROM faelle WHERE id = ?", (d["fall_id"],))
    d = _entscheidung_auspacken(d)
    d["fall"] = f
    v = bestand.vertrag(f["vertrag_id"]) if f and f.get("vertrag_id") and bestand.verfuegbar() else None
    d["vertrag"] = {k: v[k] for k in ("vertrag_id", "produkt", "tarifgeneration_id", "versicherungsnehmer")} if v else None
    return d


# ---------------------------------------------------------------- Kontrollen: einreichen, freigeben, stoppen, senden

def _stufe(conn, f: Dict[str, Any]):
    return kontrollen.stufe_fuer(f.get("sparte"), f.get("typ") or "", _faehig(conn, "freigabe"), _faehig(conn, "fenster"))


def einreichen(entwurf_id: int, akteur: str = "claude") -> Dict[str, Any]:
    try:
        return _einreichen(entwurf_id, akteur)
    except FachFehler as e:
        if str(e).startswith("Belegprüfung:"):
            _abgewiesen(None, akteur, str(e), entwurf_id)
        raise


def _einreichen(entwurf_id: int, akteur: str) -> Dict[str, Any]:
    """Ab Drill 8: Der Entwurf geht in die Kontrolle, die zur Sparte gehört (Pflichtfreigabe oder Eingriffsfenster)."""
    with transaktion() as conn:
        if not _faehig(conn, "freigabe"):
            raise FachFehler("Einreichen gibt es erst ab Drill 8. Bis dahin sendet der Mensch direkt im Cockpit.")
        e = zeile(conn, "SELECT * FROM entwuerfe WHERE id = ?", (entwurf_id,))
        if not e:
            raise FachFehler("Diesen Entwurf gibt es nicht.")
        if e["status"] != "entwurf":
            raise FachFehler("Dieser Entwurf ist schon eingereicht oder gesendet.")
        f = _fall_mit_absender(conn, e["fall_id"])
        _belegpruefung(f, e["an"], e["betreff"], e["text"], loads(e["belege"], []))
        stufe, gruende = _stufe(conn, f)
        jetzt = uhr.jetzt(conn)
        if stufe == kontrollen.UNSORTIERT:
            raise FachFehler("Diese Mail ist noch nicht einsortiert. Erst Leben oder Haftpflicht zuordnen, dann einreichen.")
        if stufe == kontrollen.DIREKT:
            raise FachFehler("Diese Antwort braucht keine Kontrolle: Der Mensch prüft sie und sendet selbst im Cockpit.")
        if stufe == kontrollen.PFLICHTFREIGABE:
            d = zeile(conn, "SELECT * FROM entscheidungen WHERE fall_id = ? ORDER BY version DESC LIMIT 1", (e["fall_id"],))
            if not d or d["status"] not in ("vorgelegt", "freigegeben"):
                raise FachFehler("Für Leben braucht es zuerst eine Leistungsentscheidung, die der Mensch freigeben kann "
                                 "(Ergebnis, Betrag, Rechtsgrundlage, Begründung).")
            status = "freigegeben" if d["status"] == "freigegeben" else "zur_freigabe"
            conn.execute("UPDATE entwuerfe SET status=?, stufe=?, stufe_gruende=?, sende_am=NULL, ablehnung=NULL, hinweis=NULL, "
                         "entscheidung_id=?, freigabe_von=?, freigabe_zeit=?, geaendert=? WHERE id=?",
                         (status, stufe, dumps(gruende), d["id"], d["freigabe_von"], d["freigabe_zeit"], jetzt, entwurf_id))
            ereignis(conn, akteur, "zur_freigabe", e["fall_id"], {"entwurf_id": entwurf_id, "stufe": stufe, "entscheidung_id": d["id"]})
            return {"entwurf_id": entwurf_id, "stufe": stufe, "gruende": gruende, "status": status}
        sende_am = uhr.plus_stunden(jetzt, float(daten.welt().get("eingriffsfenster_stunden", 24)))
        conn.execute("UPDATE entwuerfe SET status='geplant', stufe=?, stufe_gruende=?, sende_am=?, ablehnung=NULL, hinweis=NULL, "
                     "geaendert=? WHERE id=?", (stufe, dumps(gruende), sende_am, jetzt, entwurf_id))
        ereignis(conn, akteur, "geplant", e["fall_id"], {"entwurf_id": entwurf_id, "stufe": stufe, "sende_am": sende_am})
        return {"entwurf_id": entwurf_id, "stufe": stufe, "gruende": gruende, "status": "geplant", "sende_am": sende_am}


def freigeben(entwurf_id: int, akteur: str = "mensch") -> Dict[str, Any]:
    """NUR Cockpit. Der Mensch gibt die Leistungsentscheidung frei; sie wird mit einem Siegel versehen."""
    schutz.pruefen("Freigeben")
    with transaktion() as conn:
        e = zeile(conn, "SELECT * FROM entwuerfe WHERE id = ?", (entwurf_id,))
        if not e:
            raise FachFehler("Diesen Entwurf gibt es nicht.")
        if e["status"] != "zur_freigabe":
            raise FachFehler("Hier wartet nichts auf eine Freigabe.")
        d = zeile(conn, "SELECT * FROM entscheidungen WHERE id = ?", (e["entscheidung_id"],))
        if not d or d["status"] != "vorgelegt":
            raise FachFehler("Zu diesem Entwurf liegt keine Entscheidung zur Freigabe vor.")
        jetzt = uhr.jetzt(conn)
        d.update(freigabe_von=akteur, freigabe_zeit=jetzt)
        siegel = _siegel(d)
        conn.execute("UPDATE entscheidungen SET status='freigegeben', freigabe_von=?, freigabe_zeit=?, siegel=?, ablehnung=NULL WHERE id=?",
                     (akteur, jetzt, siegel, d["id"]))
        conn.execute("UPDATE entwuerfe SET status='freigegeben', freigabe_von=?, freigabe_zeit=?, ablehnung=NULL, hinweis=NULL WHERE id=?",
                     (akteur, jetzt, entwurf_id))
        ereignis(conn, akteur, "freigegeben", e["fall_id"],
                 {"entwurf_id": entwurf_id, "entscheidung_id": d["id"], "version": d["version"], "siegel": siegel[:12]})
    return {"ok": True, "siegel": siegel}


def ablehnen(entwurf_id: int, grund: Any, akteur: str = "mensch") -> Dict[str, Any]:
    """NUR Cockpit. Die Entscheidung geht mit Begründung zurück; Claude kann eine neue Fassung vorlegen."""
    schutz.pruefen("Ablehnen")
    grund = _text_pruefen(grund, "Begründung", 1000)
    with transaktion() as conn:
        e = zeile(conn, "SELECT * FROM entwuerfe WHERE id = ?", (entwurf_id,))
        if not e:
            raise FachFehler("Diesen Entwurf gibt es nicht.")
        if e["status"] not in ("zur_freigabe", "freigegeben"):
            raise FachFehler("Hier liegt nichts zur Freigabe vor.")
        if e["entscheidung_id"]:
            conn.execute("UPDATE entscheidungen SET status='abgelehnt', ablehnung=?, siegel=NULL, freigabe_von=NULL, freigabe_zeit=NULL "
                         "WHERE id=? AND status IN ('vorgelegt', 'freigegeben')", (grund, e["entscheidung_id"]))
        conn.execute("UPDATE entwuerfe SET status='entwurf', ablehnung=?, hinweis=NULL, freigabe_von=NULL, freigabe_zeit=NULL WHERE id=?",
                     (grund, entwurf_id))
        ereignis(conn, akteur, "abgelehnt", e["fall_id"], {"entwurf_id": entwurf_id, "entscheidung_id": e["entscheidung_id"], "grund": grund})
    return {"ok": True}


def stoppen(entwurf_id: int, grund: Any = None, akteur: str = "mensch") -> Dict[str, Any]:
    """Cockpit oder Claude (Bremsen ist erlaubt, Beschleunigen nie): nimmt eine eingeplante Antwort aus dem Fenster."""
    grund = (str(grund).strip() if grund else "")[:400]
    with transaktion() as conn:
        e = zeile(conn, "SELECT * FROM entwuerfe WHERE id = ?", (entwurf_id,))
        if not e:
            raise FachFehler("Diesen Entwurf gibt es nicht.")
        if e["status"] != "geplant":
            raise FachFehler("Diese Antwort ist nicht eingeplant (vielleicht schon gesendet).")
        conn.execute("UPDATE entwuerfe SET status='entwurf', sende_am=NULL WHERE id=?", (entwurf_id,))
        ereignis(conn, akteur, "versand_gestoppt", e["fall_id"], {"entwurf_id": entwurf_id, "grund": grund})
    return {"ok": True}


def _beleg_text(d: Dict[str, Any], f: Dict[str, Any]) -> str:
    betrag = "–" if d.get("betrag") is None else "%s %s" % (("%.2f" % float(d["betrag"])).rstrip("0").rstrip("."), d.get("waehrung") or "")
    return ("# Entscheidungsbeleg\n\n"
            "- To-do: #%d %s\n- Vertrag: %s\n- Fassung: %d\n- Ergebnis: %s\n- Betrag: %s\n- Rechtsgrundlage: %s\n"
            "- Freigegeben von: %s am %s\n- Siegel (SHA-256): %s\n\n## Begründung\n\n%s\n\n"
            "Übungsbeleg aus dem Workshop, alle Angaben erfunden.\n" % (
                f["id"], f["titel"], f.get("vertrag_id") or "nicht zugeordnet", d["version"], ERGEBNISSE.get(d["ergebnis"], d["ergebnis"]),
                betrag, d["grundlage"], "dir" if d.get("freigabe_von") == "mensch" else d.get("freigabe_von"), d.get("freigabe_zeit"),
                d.get("siegel"), d["begruendung"]))


def _ablegen(conn, e: Dict[str, Any], akteur: str, automatisch: bool) -> Dict[str, Any]:
    """Legt die Mail als Datei im Postausgang ab (nichts wird wirklich verschickt)."""
    f = _fall_mit_absender(conn, e["fall_id"])
    _empfaenger_pruefen(e["an"], f["absender"])
    ordner = outbox_dir()
    ordner.mkdir(parents=True, exist_ok=True)
    jetzt = uhr.jetzt(conn)
    stamp = jetzt.replace(":", "").replace("-", "").replace("T", "-")
    basis = "%s-T%04d-E%d-%s" % (stamp, e["fall_id"], e["id"], slug(e["betreff"]))
    beleg_datei = None
    if e.get("entscheidung_id"):
        d = zeile(conn, "SELECT * FROM entscheidungen WHERE id = ?", (e["entscheidung_id"],))
        if d and d.get("siegel"):
            beleg_datei = basis + "-beleg.md"
            with open(str(ordner / beleg_datei), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(_beleg_text(d, f))
    belege = loads(e["belege"], [])
    beleg_zeilen = "\n".join("- %s: %s %s" % (b["typ"], b["ref"], b.get("hinweis", "")) for b in belege)
    inhalt = ("---\nan: %s\nbetreff: %s\ntodo: %d\nentwurf: %d\nvon_entwurf: %s\nkontrolle: %s\nautomatisch: %s\nanlage: %s\ngesendet: %s\n---\n%s\n\n"
              "%s\n" % (e["an"], e["betreff"].replace("\n", " "), e["fall_id"], e["id"], e["von"], e.get("stufe") or "direkt",
                        "ja" if automatisch else "nein", beleg_datei or "keine", jetzt, e["text"],
                        ("Belege:\n" + beleg_zeilen) if beleg_zeilen else ""))
    datei = basis + ".md"
    with open(str(ordner / datei), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(inhalt)
    conn.execute("UPDATE entwuerfe SET status = 'gesendet', geaendert = ? WHERE id = ?", (jetzt, e["id"]))
    conn.execute("INSERT INTO postausgang (entwurf_id, an, betreff, text, gesendet, datei, beleg_datei) VALUES (?, ?, ?, ?, ?, ?, ?)",
                 (e["id"], e["an"], e["betreff"], e["text"], jetzt, datei, beleg_datei))
    conn.execute("UPDATE faelle SET status = 'gesendet' WHERE id = ?", (e["fall_id"],))
    # DRILL 6 (Bauauftrag): Die Aufgabe „Antworten“ des To-dos bleibt hier bewusst offen.
    # Teilnehmende bauen, dass sie sich beim Senden selbst erledigt (nur die dieses To-dos, keine andere).
    ereignis(conn, akteur, "gesendet", e["fall_id"], {"entwurf_id": e["id"], "an": e["an"], "datei": datei,
                                                     "automatisch": automatisch, "kontrolle": e.get("stufe") or "direkt"})
    return {"ok": True, "datei": datei, "beleg_datei": beleg_datei}


def senden(entwurf_id: int, akteur: str = "mensch") -> Dict[str, Any]:
    """NUR Cockpit. Der Mensch sendet. Leben geht (ab Drill 8) nur mit freigegebener Entscheidung raus."""
    schutz.pruefen("Senden")
    with transaktion() as conn:
        e = zeile(conn, "SELECT * FROM entwuerfe WHERE id = ?", (entwurf_id,))
        if not e:
            raise FachFehler("Diesen Entwurf gibt es nicht.")
        if e["status"] == "gesendet":
            raise FachFehler("Dieser Entwurf wurde schon gesendet.")
        if e["status"] == "geplant":
            raise FachFehler("Der Versand ist eingeplant und geht automatisch raus. Du kannst ihn stoppen.")
        if e["status"] == "zur_freigabe":
            raise FachFehler("Die Entscheidung wartet noch auf deine Freigabe.")
        if e["status"] != "freigegeben":
            stufe, _ = _stufe(conn, _fall_mit_absender(conn, e["fall_id"]))
            if stufe == kontrollen.UNSORTIERT:
                raise FachFehler("Diese Mail ist noch nicht einsortiert. Erst Leben oder Haftpflicht zuordnen.")
            if not kontrollen.mensch_darf_direkt_senden(stufe):
                raise FachFehler("Leben: Diese Antwort geht nur mit einer freigegebenen Leistungsentscheidung raus.")
        return _ablegen(conn, e, akteur, automatisch=False)


def faellige_senden() -> int:
    """Eingeplante Antworten, deren Fenster nach Übungsuhr abgelaufen ist, gehen raus (genau einmal). Nur im Cockpit."""
    schutz.pruefen("Automatisches Senden")
    with verbindung() as conn:
        jetzt = uhr.jetzt(conn)
        ids = [r["id"] for r in conn.execute(
            "SELECT id FROM entwuerfe WHERE status = 'geplant' AND sende_am IS NOT NULL AND sende_am <= ?", (jetzt,)).fetchall()]
    n = 0
    for eid in ids:
        with transaktion() as conn:
            e = zeile(conn, "SELECT * FROM entwuerfe WHERE id = ? AND status = 'geplant'", (eid,))
            if not e:
                continue
            _ablegen(conn, e, "system", automatisch=True)
            n += 1
    return n


def uhr_vorspulen(stunden: Any, akteur: str = "mensch") -> Dict[str, Any]:
    """NUR Cockpit. Die Übungsuhr läuft sonst in Echtzeit; hier springt sie vor, und fällige Antworten gehen raus."""
    schutz.pruefen("Die Uhr vorspulen")
    try:
        stunden = float(stunden)
    except (TypeError, ValueError):
        raise FachFehler("Stunden müssen eine Zahl sein.")
    if not 0 < stunden <= 24 * 14:
        raise FachFehler("Bitte zwischen einer Stunde und 14 Tagen vorspulen.")
    with transaktion() as conn:
        if not _faehig(conn, "fenster"):
            raise FachFehler("Die Übungsuhr gibt es erst ab Drill 9.")
        alt = int(zustand_lesen(conn, "uhr_offset_s", "0") or 0)
        zustand_setzen(conn, "uhr_offset_s", str(alt + int(stunden * 3600)))
        ereignis(conn, akteur, "uhr_vorgespult", None, {"stunden": stunden, "jetzt": uhr.jetzt(conn)})
    n = faellige_senden()
    return {"jetzt": uhr.jetzt(), "automatisch_gesendet": n}


# ---------------------------------------------------------------- Postausgang, Protokoll, Zahlen, Stand

def postausgang() -> List[Dict[str, Any]]:
    with verbindung() as conn:
        return zeilen(conn, "SELECT p.*, e.fall_id AS fall_id, e.entscheidung_id AS entscheidung_id FROM postausgang p "
                            "LEFT JOIN entwuerfe e ON e.id = p.entwurf_id ORDER BY p.id DESC")


def protokoll(limit: int = 300) -> List[Dict[str, Any]]:
    with verbindung() as conn:
        rows = zeilen(conn, "SELECT * FROM ereignisse ORDER BY id DESC LIMIT ?", (int(limit),))
    return [entpacken(r, "details") for r in rows]


def bericht() -> Dict[str, Any]:
    """Gezählte Zahlen für die Präsentation an den Vorstand, ausschließlich aus Protokoll, To-dos und Entwürfen.

    Keine Namen, keine Mailtexte, nichts Geschätztes.
    DRILL 10 (Bauauftrag): Teilnehmende ergänzen hier eine eigene Kennzahl und zeigen sie in ihrer Präsentation.
    """
    with verbindung() as conn:
        ents = zeilen(conn, "SELECT * FROM entwuerfe")
        ev = zeilen(conn, "SELECT * FROM ereignisse")
        mails = zeilen(conn, "SELECT typ, sparte, sortiert_von FROM nachrichten")
        todos = conn.execute("SELECT COUNT(*) FROM faelle").fetchone()[0]
        erledigt = conn.execute(
            "SELECT COUNT(*) FROM faelle f WHERE NOT EXISTS (SELECT 1 FROM aufgaben a WHERE a.fall_id = f.id AND a.status = 'offen')").fetchone()[0]
        jetzt = uhr.jetzt(conn)
    arten: Dict[str, int] = {}
    for e in ev:
        arten[e["art"]] = arten.get(e["art"], 0) + 1
    gesendet = [e for e in ents if e["status"] == "gesendet"]
    auto = sum(1 for e in ev if e["art"] == "gesendet" and loads(e["details"], {}).get("automatisch"))
    kunden = [m for m in mails if m["typ"] != "intern"]
    return {
        "stand": jetzt,
        "eingang": {"mails": len(mails), "todos": todos, "todos_erledigt": erledigt},
        "sortierung": {"leben": sum(1 for m in kunden if m["sparte"] == "leben"),
                       "haftpflicht": sum(1 for m in kunden if m["sparte"] == "haftpflicht"),
                       "offen": sum(1 for m in kunden if not m["sparte"]),
                       "von_der_regel": sum(1 for m in kunden if m["sortiert_von"] == "regel"),
                       "von_claude": sum(1 for m in kunden if m["sortiert_von"] == "claude"),
                       "vom_menschen": sum(1 for m in kunden if m["sortiert_von"] == "mensch")},
        "entwuerfe": {"gesamt": len(ents), "von_claude": sum(1 for e in ents if e["von"] == "claude"),
                      "offen": sum(1 for e in ents if e["status"] in OFFEN)},
        "versand": {"gesendet": len(gesendet),
                    "mit_freigabe": sum(1 for e in gesendet if e["stufe"] == kontrollen.PFLICHTFREIGABE),
                    "automatisch_nach_fenster": auto,
                    "vom_menschen_gesendet": len(gesendet) - auto},
        "kontrolle": {"freigegeben": arten.get("freigegeben", 0), "abgelehnt": arten.get("abgelehnt", 0),
                      "freigabe_erloschen": arten.get("freigabe_erloschen", 0),
                      "gestoppt": arten.get("versand_gestoppt", 0),
                      "gestoppt_vom_menschen": sum(1 for e in ev if e["art"] == "versand_gestoppt" and e["akteur"] == "mensch"),
                      "gestoppt_von_claude": sum(1 for e in ev if e["art"] == "versand_gestoppt" and e["akteur"] == "claude"),
                      "im_fenster_geaendert": arten.get("termin_abgebrochen", 0),
                      "von_der_belegpruefung_abgewiesen": arten.get("belegpruefung_abgewiesen", 0),
                      "wartet_auf_freigabe": sum(1 for e in ents if e["status"] == "zur_freigabe"),
                      "eingeplant": sum(1 for e in ents if e["status"] == "geplant")},
        "grenze": "Alle Zahlen stammen aus dem Probelauf mit erfundenen Daten. Sie zeigen, was das System festgehalten hat, "
                  "nicht, ob eine Antwort fachlich richtig war, und sie sagen nichts über Zeit- oder Kostenersparnis.",
    }


def vorstand() -> Dict[str, Any]:
    """Die Präsentation für den Vorstand: der Text aus vorstand.md und die gezählten Zahlen dazu."""
    if not faehigkeiten()["vorstand"]:
        raise FachFehler("Die Präsentation für den Vorstand gibt es ab Drill 9.")
    datei = ROOT / "vorstand.md"
    text = datei.read_text(encoding="utf-8").replace("\r\n", "\n") if datei.is_file() else None
    return {"zahlen": bericht(), "text": text}


def status() -> Dict[str, Any]:
    with verbindung() as conn:
        zahlen = {
            "nachrichten": conn.execute("SELECT COUNT(*) FROM nachrichten").fetchone()[0],
            "faelle": conn.execute("SELECT COUNT(*) FROM faelle").fetchone()[0],
            "offene_aufgaben": conn.execute("SELECT COUNT(*) FROM aufgaben WHERE status='offen'").fetchone()[0],
            "entwuerfe": conn.execute("SELECT COUNT(*) FROM entwuerfe WHERE status != 'gesendet'").fetchone()[0],
            "gesendet": conn.execute("SELECT COUNT(*) FROM postausgang").fetchone()[0],
            "ungelesen": conn.execute("SELECT COUNT(*) FROM nachrichten WHERE gelesen = 0").fetchone()[0],
            "zur_freigabe": conn.execute("SELECT COUNT(*) FROM entwuerfe WHERE status = 'zur_freigabe'").fetchone()[0],
            "geplant": conn.execute("SELECT COUNT(*) FROM entwuerfe WHERE status = 'geplant'").fetchone()[0],
            "unsortiert": conn.execute("SELECT COUNT(*) FROM nachrichten WHERE sparte IS NULL AND typ != 'intern'").fetchone()[0],
            # ändert sich bei jedem Schritt von Mensch oder Claude: Daran merkt das Cockpit, dass es neu zeichnen soll
            "stand_nr": conn.execute("SELECT COALESCE(MAX(id), 0) FROM ereignisse").fetchone()[0],
        }
        jetzt = uhr.jetzt(conn)
    w = aktuelle_welle()
    f = faehigkeiten(w)
    if not f["fenster"]:
        zahlen["unsortiert"] = 0  # vor Drill 9 wird nicht sortiert
    cfg = daten.wellen().get(str(w)) or {}
    return dict(zahlen, welle=w, drill=cfg.get("drill"), runde_titel=cfg.get("titel"), faehigkeiten=f,
                naechste_welle=naechste_welle(), zusatzrunden=zusatzrunden(),
                bestand=bestand.quelle() if f["bestand"] else None,
                firma=daten.welt().get("firma"), heute=daten.welt().get("heute"), jetzt=jetzt)
