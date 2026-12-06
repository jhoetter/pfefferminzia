"""Übungsdaten aus data/ lesen (schreibgeschützt): Welt, Runden, Mails und Akten. Nur Standardbibliothek.

Der Bestand (Kunden, Verträge, Tarifblätter) kommt aus dem Kursdatensatz von Tag 1 und wird in `bestand.py` gelesen.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from .paths import data_dir

_cache: Dict[str, Any] = {}

SPARTEN = ("leben", "haftpflicht")


def _lesen_json(name: str) -> Any:
    pfad = data_dir() / name
    key = "%s|%s" % (pfad, pfad.stat().st_mtime_ns if pfad.exists() else 0)
    if key not in _cache:
        with open(str(pfad), "r", encoding="utf-8") as f:
            _cache[key] = json.load(f)
    return _cache[key]


def leeren() -> None:
    _cache.clear()
    from . import bestand
    bestand.leeren()


def welt() -> Dict[str, Any]:
    return _lesen_json("welt.json")


def wellen() -> Dict[str, Any]:
    """Runden: {"1": {"titel": ..., "drill": 6}, "8": {"titel": ..., "zusatz": true, "ab_welle": 3}, ...}"""
    pfad = data_dir() / "wellen.json"
    if not pfad.exists():
        return {}
    return _lesen_json("wellen.json")


def ist_zusatz(welle: int) -> bool:
    return bool((wellen().get(str(welle)) or {}).get("zusatz"))


def akten() -> List[Dict[str, Any]]:
    """Leistungs- und Schadenakten der Übungsfälle (ab Drill 8 sichtbar)."""
    pfad = data_dir() / "akten.json"
    if not pfad.exists():
        return []
    return _lesen_json("akten.json")


def akte(akte_id: str) -> Optional[Dict[str, Any]]:
    for a in akten():
        if a["id"] == akte_id:
            return a
    return None


def akten_zu_vertrag(vertrag_id: str) -> List[Dict[str, Any]]:
    return [a for a in akten() if a.get("vertrag_id") == vertrag_id]


def _normalisieren(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _parse_nachricht(pfad: Path) -> Dict[str, Any]:
    text = _normalisieren(pfad.read_text(encoding="utf-8")).lstrip("﻿")
    if not text.startswith("---\n"):
        raise ValueError("%s: Kopfzeilen fehlen" % pfad.name)
    kopf, _, rest = text[4:].partition("\n---\n")
    felder: Dict[str, str] = {}
    for zeile in kopf.split("\n"):
        if not zeile.strip() or ":" not in zeile:
            continue
        k, _, v = zeile.partition(":")
        felder[k.strip()] = v.strip()
    sparte = (felder.get("sparte") or "").lower() or None
    if sparte is not None and sparte not in SPARTEN:
        raise ValueError("%s: unbekannte Sparte %r" % (pfad.name, sparte))
    return {
        "id": felder["id"],
        "welle": int(felder["welle"]),
        "typ": felder["typ"],
        "von": felder["von"],
        "betreff": felder["betreff"],
        "empfangen": felder["empfangen"],
        "sparte": sparte,
        "text": rest.strip("\n"),
    }


def nachrichten_alle() -> List[Dict[str, Any]]:
    ordner = data_dir() / "eingang"
    if not ordner.is_dir():
        return []
    key = "eingang|%s|%s" % (ordner, max([p.stat().st_mtime_ns for p in ordner.glob("*.md")] or [0]))
    if key not in _cache:
        out = [_parse_nachricht(p) for p in sorted(ordner.glob("*.md"))]
        out.sort(key=lambda m: (m["welle"], m["empfangen"], m["id"]))
        _cache[key] = out
    return _cache[key]


def interne_domain() -> str:
    return welt().get("interne_domain", "pfefferminzia.example")


def adresse(von: str) -> str:
    """Die reine E-Mail-Adresse aus „Name <adresse>“ (klein geschrieben)."""
    v = (von or "").strip()
    if "<" in v and v.endswith(">"):
        v = v[v.rindex("<") + 1:-1]
    return v.strip().lower()
