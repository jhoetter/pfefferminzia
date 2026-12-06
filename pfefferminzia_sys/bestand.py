"""Der Bestand von Tag 1: Kunden, Verträge, Bausteine und Tarifblätter. Nur lesen, nur Standardbibliothek.

Die Daten liegen als CSV-Dateien und Markdown-Tarifblätter im Ordner `tag1/data` (dieselben Dateien, mit denen am
Montag gearbeitet wurde). Hier wird nichts kopiert und nichts geändert: Jede Auskunft liest die Dateien, einmal
eingelesen bleiben sie im Speicher, bis sich eine Datei ändert.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from .paths import bestand_dir

SPARTE = {"LV": "leben", "HP": "haftpflicht"}
ROLLEN = {
    "VERSICHERUNGSNEHMER": "Versicherungsnehmer",
    "VERSICHERTE_PERSON": "Versicherte Person",
    "BEGUENSTIGT": "Begünstigt",
    "BEGUENSTIGT_GESETZLICHE_ERBEN": "Begünstigt: gesetzliche Erben",
    "MITVERSICHERT": "Mitversichert",
}
STATUS = {
    "AKTIV": "aktiv", "GEKUENDIGT_VN": "gekündigt (Kunde)", "GEKUENDIGT_VU": "gekündigt (Versicherer)",
    "RUECKKAUF": "Rückkauf", "ABGELAUFEN": "abgelaufen", "STORNIERT": "storniert", "LEISTUNG_ERBRACHT": "Leistung erbracht",
    "INAKTIV": "inaktiv",
}

_cache: Dict[str, Any] = {}


def leeren() -> None:
    _cache.clear()


def _csv_ordner() -> Path:
    return bestand_dir() / "curated" / "S" / "csv"


def _tarif_ordner() -> Path:
    return bestand_dir() / "documents" / "S" / "tarife"


def verfuegbar() -> bool:
    return (_csv_ordner() / "partner.csv").is_file() and (_csv_ordner() / "vertrag.csv").is_file()


def _tabelle(name: str) -> List[Dict[str, str]]:
    pfad = _csv_ordner() / (name + ".csv")
    if not pfad.is_file():
        return []
    with open(str(pfad), "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _stand() -> str:
    """Ändert sich, sobald eine Datei des Bestands neuer ist (dann wird neu eingelesen)."""
    teile = []
    for ordner, muster in ((_csv_ordner(), "*.csv"), (_tarif_ordner(), "*.md")):
        try:
            teile.append(str(max([p.stat().st_mtime_ns for p in ordner.glob(muster)] or [0])))
        except OSError:
            teile.append("0")
    return "%s|%s" % (bestand_dir(), "|".join(teile))


def _zahl(wert: str) -> Any:
    """'974000.0' -> 974000, '' -> None."""
    if wert is None or str(wert).strip() == "":
        return None
    try:
        z = float(wert)
    except ValueError:
        return wert
    return int(z) if z == int(z) else z


def _name(p: Dict[str, str]) -> str:
    person = ("%s %s" % (p.get("vorname", ""), p.get("nachname", ""))).strip()
    return person or p.get("firmenname", "") or p.get("partner_id", "")


def _index() -> Dict[str, Any]:
    stand = _stand()
    if _cache.get("stand") == stand:
        return _cache["index"]
    partner = {p["partner_id"]: p for p in _tabelle("partner")}
    kontakte: Dict[str, Dict[str, str]] = {}
    for k in _tabelle("partner_kontakt"):
        d = kontakte.setdefault(k["partner_id"], {})
        typ = k["kontakt_typ"].lower()
        if typ not in d or k.get("ist_primaer", "").lower() in ("true", "1", "ja"):
            d[typ] = k["wert"]
    adressen: Dict[str, Dict[str, str]] = {}
    for a in _tabelle("partner_adresse"):
        if a["partner_id"] not in adressen or a.get("ist_aktuell", "").lower() in ("true", "1", "ja"):
            adressen[a["partner_id"]] = a
    vertraege = {v["vertrag_id"]: v for v in _tabelle("vertrag")}
    rollen_v: Dict[str, List[Dict[str, str]]] = {}
    rollen_p: Dict[str, List[Dict[str, str]]] = {}
    for r in _tabelle("vertrag_partner_rolle"):
        rollen_v.setdefault(r["vertrag_id"], []).append(r)
        if r.get("partner_id"):
            rollen_p.setdefault(r["partner_id"], []).append(r)
    deckungen: Dict[str, List[Dict[str, str]]] = {}
    for d in _tabelle("deckung"):
        deckungen.setdefault(d["vertrag_id"], []).append(d)
    produkte = {p["produkt_id"]: p for p in _tabelle("produkt")}
    generationen = {t["tarifgeneration_id"]: t for t in _tabelle("tarifgeneration")}
    schaeden: Dict[str, List[Dict[str, str]]] = {}
    for s in _tabelle("schaden"):
        schaeden.setdefault(s["vertrag_id"], []).append(s)
    vn: Dict[str, List[str]] = {}
    for v in vertraege.values():
        vn.setdefault(v["versicherungsnehmer_id"], []).append(v["vertrag_id"])
    bausteine: Dict[str, Dict[str, str]] = {}
    pfad = bestand_dir() / "reference" / "hp" / "bausteine.csv"
    if pfad.is_file():
        with open(str(pfad), "r", encoding="utf-8-sig", newline="") as f:
            bausteine = {b["kuerzel"]: b for b in csv.DictReader(f)}
    emails = {}
    for pid, k in kontakte.items():
        if k.get("email") and pid in partner:
            emails[k["email"].lower()] = pid
    # Suchtext je Kunde: Name, Nummer, E-Mail, Ort und die eigenen Vertragsnummern
    suchtext = {}
    for pid, p in partner.items():
        a = adressen.get(pid, {})
        suchtext[pid] = " ".join([_name(p), pid, kontakte.get(pid, {}).get("email", ""), a.get("ort", ""), a.get("plz", "")]
                                 + vn.get(pid, [])).lower()
    index = {"partner": partner, "kontakte": kontakte, "adressen": adressen, "vertraege": vertraege, "rollen_v": rollen_v,
             "rollen_p": rollen_p, "deckungen": deckungen, "produkte": produkte, "generationen": generationen,
             "schaeden": schaeden, "vn": vn, "bausteine": bausteine, "emails": emails, "suchtext": suchtext,
             "tarifblaetter": _tarifblaetter_lesen()}
    _cache["stand"] = stand
    _cache["index"] = index
    return index


# ---------------------------------------------------------------- Tarifblätter

def _kopf(text: str) -> Dict[str, str]:
    felder: Dict[str, str] = {}
    if not text.startswith("---\n"):
        return felder
    kopf, _, _ = text[4:].partition("\n---\n")
    for zeile in kopf.split("\n"):
        if ":" in zeile:
            k, _, v = zeile.partition(":")
            felder[k.strip()] = v.strip().strip('"')
    return felder


def _tarifblaetter_lesen() -> List[Dict[str, Any]]:
    out = []
    ordner = _tarif_ordner()
    if not ordner.is_dir():
        return out
    for pfad in sorted(ordner.glob("*.md")):
        text = pfad.read_text(encoding="utf-8").replace("\r\n", "\n").lstrip("﻿")
        k = _kopf(text)
        if not k.get("tarifgeneration"):
            continue
        out.append({"dokument_id": k.get("dokument_id") or pfad.stem, "titel": k.get("titel") or pfad.stem,
                    "tarifgeneration": k["tarifgeneration"], "sparte": SPARTE.get(k.get("sparte", ""), k.get("sparte", "")),
                    "markt": k.get("markt", ""), "gueltig_ab": k.get("gueltig_ab") or None,
                    "gueltig_bis": None if k.get("gueltig_bis") in (None, "", "null") else k.get("gueltig_bis"),
                    "datei": pfad.name})
    return out


def tarifblaetter() -> List[Dict[str, Any]]:
    return list(_index()["tarifblaetter"])


def tarifgenerationen() -> List[Dict[str, Any]]:
    out = []
    for t in _index()["generationen"].values():
        out.append({"id": t["tarifgeneration_id"], "bezeichnung": t.get("bezeichnung", ""),
                    "sparte": SPARTE.get(t.get("sparte", ""), t.get("sparte", "")),
                    "gueltig_ab": t.get("gueltig_ab") or None,
                    "gueltig_bis": None if t.get("gueltig_bis") in ("", "NaT", None) else t.get("gueltig_bis"),
                    "maerkte": [m for m in (t.get("maerkte") or "").split(";") if m]})
    return sorted(out, key=lambda t: (t["sparte"], t["gueltig_ab"] or ""))


def tarifgeneration(tg_id: str) -> Optional[Dict[str, Any]]:
    for t in tarifgenerationen():
        if t["id"] == tg_id:
            return t
    return None


def tarifblatt_fuer(tg_id: str, markt: str = "") -> Optional[Dict[str, Any]]:
    """Das Tarifblatt einer Tarifgeneration, wenn möglich für den Markt des Vertrags (CH oder DE)."""
    treffer = [t for t in _index()["tarifblaetter"] if t["tarifgeneration"] == tg_id]
    for t in treffer:
        if markt and t["markt"] == markt:
            return t
    return treffer[0] if treffer else None


def tarifblatt_text(dokument_id: str) -> Optional[Dict[str, Any]]:
    """Ein Tarifblatt im Wortlaut (ohne die Kopfzeilen)."""
    for t in _index()["tarifblaetter"]:
        if t["dokument_id"] == dokument_id:
            text = (_tarif_ordner() / t["datei"]).read_text(encoding="utf-8").replace("\r\n", "\n").lstrip("﻿")
            if text.startswith("---\n"):
                text = text[4:].partition("\n---\n")[2]
            return dict(t, text=text.strip())
    return None


# ---------------------------------------------------------------- Kunden und Verträge

def _vertrag_kurz(v: Dict[str, str], rolle: str = "Versicherungsnehmer") -> Dict[str, Any]:
    ix = _index()
    produkt = ix["produkte"].get(v["produkt_id"], {})
    return {"vertrag_id": v["vertrag_id"], "produkt_id": v["produkt_id"], "produkt": produkt.get("marktname") or v["produkt_id"],
            "sparte": SPARTE.get(v.get("sparte", ""), v.get("sparte", "")), "tarifgeneration_id": v.get("tarifgeneration_id", ""),
            "markt": v.get("markt", ""), "status": STATUS.get(v.get("status", ""), v.get("status", "")),
            "beginn": v.get("beginn") or None, "versicherungssumme": _zahl(v.get("versicherungssumme", "")),
            "waehrung": v.get("waehrung", ""), "rolle": rolle}


def _kunde_kurz(pid: str) -> Dict[str, Any]:
    ix = _index()
    p = ix["partner"][pid]
    a = ix["adressen"].get(pid, {})
    return {"id": pid, "name": _name(p), "typ": "Firma" if not p.get("nachname") else "Person",
            "ort": a.get("ort", ""), "land": p.get("land_wohnsitz") or a.get("land", ""),
            "status": STATUS.get(p.get("status", ""), p.get("status", "")), "vertraege": len(ix["vn"].get(pid, [])),
            "email": ix["kontakte"].get(pid, {}).get("email")}


def anzahl() -> Dict[str, int]:
    ix = _index()
    return {"kunden": len(ix["partner"]), "vertraege": len(ix["vertraege"]), "tarifblaetter": len(ix["tarifblaetter"])}


def kunden_suche(suche: str = "", limit: int = 25) -> Dict[str, Any]:
    """Kunden suchen nach Name, Nummer, E-Mail, Ort oder Vertragsnummer. Alle Wörter müssen vorkommen."""
    ix = _index()
    woerter = [w for w in (suche or "").lower().split() if w]
    ids = [pid for pid, text in ix["suchtext"].items() if all(w in text for w in woerter)]
    ids.sort()
    limit = max(1, min(int(limit or 25), 200))
    return {"gesamt": len(ids), "treffer": [_kunde_kurz(pid) for pid in ids[:limit]]}


def kunde(partner_id: str) -> Optional[Dict[str, Any]]:
    ix = _index()
    p = ix["partner"].get(partner_id)
    if not p:
        return None
    a = ix["adressen"].get(partner_id, {})
    k = ix["kontakte"].get(partner_id, {})
    vertraege = [_vertrag_kurz(ix["vertraege"][vid]) for vid in ix["vn"].get(partner_id, [])]
    eigene = {v["vertrag_id"] for v in vertraege}
    for r in ix["rollen_p"].get(partner_id, []):  # Verträge anderer, in denen diese Person eine Rolle hat
        if r["vertrag_id"] in eigene or r["rolle"] == "VERSICHERUNGSNEHMER" or r["vertrag_id"] not in ix["vertraege"]:
            continue
        eigene.add(r["vertrag_id"])
        vertraege.append(_vertrag_kurz(ix["vertraege"][r["vertrag_id"]], ROLLEN.get(r["rolle"], r["rolle"])))
    strasse = ("%s %s" % (a.get("strasse", ""), a.get("hausnummer", ""))).strip()
    return dict(_kunde_kurz(partner_id), anrede=p.get("anrede", ""), geburtsdatum=p.get("geburtsdatum") or None,
                sprache=p.get("sprache", ""), segment=p.get("kundensegment", ""), kunde_seit=p.get("kunde_seit") or None,
                telefon=k.get("mobil") or k.get("telefon"),
                adresse=", ".join(t for t in (strasse, ("%s %s" % (a.get("plz", ""), a.get("ort", ""))).strip()) if t),
                vertraege=sorted(vertraege, key=lambda v: v["vertrag_id"]))


def _baustein_name(kuerzel: str, markt: str) -> str:
    if kuerzel == "LV-EU":
        return "Erwerbsunfähigkeit" if markt == "CH" else "Berufsunfähigkeit"
    b = _index()["bausteine"].get(kuerzel)
    if not b:
        return kuerzel
    return (b.get("name_de_ch") if markt == "CH" else b.get("name_de_de")) or b.get("name_de_de") or kuerzel


def vertrag(vertrag_id: str) -> Optional[Dict[str, Any]]:
    ix = _index()
    v = ix["vertraege"].get(vertrag_id)
    if not v:
        return None
    kurz = _vertrag_kurz(v)
    kurz.pop("rolle")
    vn_id = v["versicherungsnehmer_id"]
    personen = []
    for r in ix["rollen_v"].get(vertrag_id, []):
        if r["rolle"] == "VERSICHERUNGSNEHMER":
            continue
        pid = r.get("partner_id") or None
        personen.append({"rolle": ROLLEN.get(r["rolle"], r["rolle"]), "partner_id": pid,
                         "name": _name(ix["partner"][pid]) if pid and pid in ix["partner"] else None,
                         "anteil_pct": _zahl(r.get("anteil_pct", ""))})
    bausteine = []
    haupt_selbstbehalt = None
    for d in ix["deckungen"].get(vertrag_id, []):
        if d.get("baustein"):
            bausteine.append({"kuerzel": d["baustein"], "name": _baustein_name(d["baustein"], v.get("markt", "")),
                              "summe": _zahl(d.get("summe", "")), "seit": d.get("gueltig_von") or None,
                              "bis": d.get("gueltig_bis") or None})
        elif haupt_selbstbehalt is None:
            haupt_selbstbehalt = _zahl(d.get("selbstbehalt", ""))
    tg = ix["generationen"].get(v.get("tarifgeneration_id", ""), {})
    blatt = tarifblatt_fuer(v.get("tarifgeneration_id", ""), v.get("markt", ""))
    return dict(kurz, policennummer=v.get("policennummer_anzeige", ""), tarifgeneration=tg.get("bezeichnung", ""),
                ablauf=v.get("ablauf") or None, zahlungsweise=(v.get("zahlungsweise") or "").lower(),
                jahrespraemie=_zahl(v.get("jahrespraemie_brutto", "")), selbstbehalt=haupt_selbstbehalt,
                versicherungsnehmer={"id": vn_id, "name": _name(ix["partner"][vn_id]) if vn_id in ix["partner"] else vn_id},
                personen=personen, bausteine=bausteine,
                tarifblatt={"dokument_id": blatt["dokument_id"], "titel": blatt["titel"]} if blatt else None)


def frueherer_schaeden(vertrag_id: str) -> List[Dict[str, Any]]:
    """Abgeschlossene Schäden zum Vertrag aus dem Bestand (Kurzform)."""
    out = []
    for s in _index()["schaeden"].get(vertrag_id, []):
        out.append({"id": s["schaden_id"], "datum": s.get("schadendatum") or None, "beschreibung": s.get("beschreibung_kurz", ""),
                    "status": (s.get("status") or "").lower(), "ergebnis": (s.get("deckung_ergebnis") or "").lower(),
                    "bezahlt": _zahl(s.get("bezahlt_total", "")), "waehrung": s.get("waehrung", "")})
    return out


def kunde_zu_email(email: str) -> Optional[str]:
    """Die Kundennummer zu einer E-Mail-Adresse aus dem Bestand (oder None)."""
    return _index()["emails"].get((email or "").strip().lower())


def quelle() -> Dict[str, Any]:
    """Woher der Bestand kommt (für die Anzeige im Cockpit)."""
    stichtag = None
    pfad = bestand_dir() / "manifest_S.json"
    if pfad.is_file():
        try:
            with open(str(pfad), "r", encoding="utf-8") as f:
                stichtag = json.load(f).get("stichtag")
        except (OSError, ValueError):
            pass
    return dict(anzahl(), stichtag=stichtag, ordner="tag1/data", verfuegbar=True) if verfuegbar() else {
        "verfuegbar": False, "ordner": "tag1/data", "kunden": 0, "vertraege": 0, "tarifblaetter": 0, "stichtag": None}
