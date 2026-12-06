"""Erzeugt die Daten für den Cockpit-Reiter 'Bestand' aus den bereinigten Tabellen.

Liest die Vertragstabelle (Datensatz Stufe S) und den Konzernkurs, schreibt eine
JSON-Struktur nach meine-ergebnisse/cockpit-daten/bestand.js als globale
JavaScript-Konstante, damit das Cockpit ohne Server im Browser läuft.
Ausserdem: ein Tabellenkatalog (Zeilen, Spalten, Zweck) der bereinigten Tabellen,
Migrationsbrücken und Rohdaten der Alt- und Zielsysteme.

Braucht nur Python ab 3.9 und dessen Standardbibliothek. Aufruf aus dem
Projektordner: python meine-ergebnisse/skripte/bestand.py
"""

import csv
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def tabelle_lesen(pfad, trennzeichen=",", encoding="utf-8-sig"):
    """Liest eine CSV-Datei als Liste von Zeilen (Wörterbuch je Zeile) plus Spaltenliste.

    Gezählt werden Datensätze, nie Textzeilen: Felder in Anführungszeichen dürfen
    Zeilenumbrüche enthalten.
    """
    with open(pfad, encoding=encoding, newline="") as f:
        leser = csv.reader(f, delimiter=trennzeichen)
        spalten = next(leser)
        zeilen = [dict(zip(spalten, werte)) for werte in leser if werte]
    return zeilen, spalten


def text(wert):
    """Leeres Feld wird None, sonst bleibt der Text."""
    return wert if wert != "" else None


def zahl(wert):
    """Leeres Feld wird None, sonst eine Kommazahl."""
    return float(wert) if wert != "" else None


def vertraege_laden():
    zeilen, _ = tabelle_lesen(REPO_ROOT / "data/curated/S/csv/vertrag.csv")
    text_spalten = [
        "vertrag_id",
        "sparte",
        "markt",
        "herkunft",
        "kanal",
        "status",
        "waehrung",
    ]
    ergebnis = []
    for row in zeilen:
        eintrag = {spalte: text(row[spalte]) for spalte in text_spalten}
        eintrag["jahrespraemie_netto"] = zahl(row["jahrespraemie_netto"])
        for spalte in [
            "beginn",
            "storno_datum",
            "storno_grund_code",
            "quellsystem",
            "migriert_am",
            "tarifgeneration_id",
            "versicherungsnehmer_id",
        ]:
            eintrag[spalte] = text(row[spalte])
        ergebnis.append(eintrag)
    return ergebnis


def partner_typen_laden():
    zeilen, _ = tabelle_lesen(REPO_ROOT / "data/curated/S/csv/partner.csv")
    return {row["partner_id"]: row["partner_typ"] for row in zeilen}


def lv_garantiezins_2025_laden():
    tg, _ = tabelle_lesen(REPO_ROOT / "data/reference/lv/tarifgenerationen.csv")
    ue, _ = tabelle_lesen(REPO_ROOT / "data/reference/lv/ueberschuss_parameter.csv")
    ue_2025 = {
        (row["generation_code"], row["markt"]): row["gesamtverzinsung_pct"]
        for row in ue
        if row["jahr"] == "2025"
    }

    zeilen = []
    for g in tg:
        code = g["generation_code"]
        for markt in ["CH", "DE"]:
            if markt == "CH":
                garantiezins = float(g["technischer_zins_ch_pct"])
            else:
                kandidaten = [float(g["rechnungszins_de_pct"])]
                if g["rechnungszins_de_ab_2022_pct"] != "":
                    kandidaten.append(float(g["rechnungszins_de_ab_2022_pct"]))
                garantiezins = max(kandidaten)
            gesamtverzinsung = ue_2025.get((code, markt))
            if gesamtverzinsung is None:
                continue
            zeilen.append({
                "generation_code": code,
                "bezeichnung": g["bezeichnung"],
                "markt": markt,
                "garantiezins": round(float(garantiezins), 2),
                "gesamtverzinsung_2025": round(float(gesamtverzinsung), 2),
            })
    return zeilen


def konzernkurs_laden():
    """Liest meta.umrechnungskurs_eur_chf für 2025 aus der Kennzahlen-Masterdatei.

    Die Datei ist YAML; für diesen einen Wert genügt es, den eingerückten Block
    unter 'umrechnungskurs_eur_chf:' zeilenweise zu lesen.
    """
    pfad = REPO_ROOT / "data/reference/kennzahlen_master.yaml"
    im_meta = False
    block_einzug = None
    with open(pfad, encoding="utf-8") as f:
        for zeile in f:
            inhalt = zeile.strip()
            if not inhalt or inhalt.startswith("#"):
                continue
            einzug = len(zeile) - len(zeile.lstrip(" "))
            if einzug == 0:
                im_meta = inhalt == "meta:"
                block_einzug = None
                continue
            if not im_meta:
                continue
            if block_einzug is None:
                if inhalt == "umrechnungskurs_eur_chf:":
                    block_einzug = einzug
                continue
            if einzug <= block_einzug:
                break
            schluessel, _, wert = inhalt.partition(":")
            if schluessel.strip() == "2025":
                return float(wert.strip())
    raise SystemExit("Konzernkurs 2025 nicht in data/reference/kennzahlen_master.yaml gefunden.")


def spalten_zaehlen_csv(pfad, **kwargs):
    zeilen, spalten = tabelle_lesen(pfad, **kwargs)
    return len(zeilen), len(spalten)


def spalten_zaehlen_jsonl(pfad):
    with open(pfad, encoding="utf-8") as f:
        erste_zeile = json.loads(f.readline())
        anzahl = 1
        for _ in f:
            anzahl += 1
    return anzahl, len(erste_zeile.keys())


def tabellenkatalog_bauen():
    katalog = []

    bereinigt = [
        ("Partner", "partner.csv", "Alle Personen und Firmen im System – Kundinnen und Kunden, Mitversicherte, Begünstigte."),
        ("Partneradresse", "partner_adresse.csv", "Adresshistorie je Partner mit Gültigkeit von/bis."),
        ("Partnerkontakt", "partner_kontakt.csv", "Telefonnummern und E-Mail-Adressen je Partner."),
        ("Partnerfirma", "partner_firma.csv", "Firmenspezifische Angaben (Rechtsform, Handelsregister) zu Firmenpartnern."),
        ("Partnerbeziehung", "partner_beziehung.csv", "Beziehungen zwischen Partnern, etwa Familie oder Bevollmächtigte."),
        ("Vertrag", "vertrag.csv", "Zentrale Vertragstabelle: Sparte, Prämie, Status, Vertriebskanal, Herkunft."),
        ("Vertragspartnerrolle", "vertrag_partner_rolle.csv", "Weitere Rollen an einem Vertrag, etwa Mitversicherte oder Begünstigte."),
        ("Deckung", "deckung.csv", "Deckungsbausteine je Vertrag."),
        ("Risikoobjekt", "risiko_objekt.csv", "Das versicherte Risiko (Gebäude, Person, Betrieb) je Vertrag."),
        ("Antrag", "antrag.csv", "Anträge inklusive Risikoprüfungsentscheid."),
        ("Schaden", "schaden.csv", "Schadenfälle, nur für die zehn Kunden-Personas erfasst."),
        ("Schadenposition", "schaden_position.csv", "Einzelpositionen wie Reserve oder Zahlung je Schaden."),
        ("Interaktion", "interaktion.csv", "Kontakte mit Kundinnen und Kunden: Anrufe, Mails, Briefe."),
        ("Dokument", "dokument.csv", "Dokumente wie Briefe, Policen oder Gutachten mit Verweis auf die Datei."),
        ("Produkt", "produkt.csv", "Produktkatalog."),
        ("Tarifgeneration", "tarifgeneration.csv", "Tarifgenerationen je Produkt."),
        ("Vermittler", "vermittler.csv", "Vermittlerinnen und Vermittler."),
        ("Agentur", "agentur.csv", "Agenturen."),
        ("Mitarbeiter", "mitarbeiter.csv", "Mitarbeitende, nur ein Ausschnitt des Personals."),
        ("Organisationseinheit", "org_einheit.csv", "Organisationsstruktur."),
    ]
    for name, datei, zweck in bereinigt:
        zeilen, spalten = spalten_zaehlen_csv(REPO_ROOT / "data/curated/S/csv" / datei)
        katalog.append({
            "kategorie": "Bereinigte Tabelle",
            "name": name,
            "zeilen": zeilen,
            "spalten": spalten,
            "zweck": zweck,
        })

    bruecken = [
        ("Partnerbrücke", "partner_xref.csv", "Ordnet jeden Partner-Rohsatz aus HAPO, VERA oder MINT der bereinigten Partnernummer zu, mit Zuordnungsmethode und Übereinstimmungswert."),
        ("Vertragsbrücke", "vertrag_xref.csv", "Ordnet jeden Vertrags-Rohsatz aus HAPO, VERA oder MINT der bereinigten Vertragsnummer zu."),
        ("Migrationslog", "migrationslog.csv", "Protokoll je migriertem Objekt am jeweiligen Migrationstag: unauffällig, Warnung oder Fehler."),
        ("Feldmapping", "feld_mapping.csv", "Übersetzt die Codes der Altsysteme in ihre Bedeutung."),
    ]
    for name, datei, zweck in bruecken:
        zeilen, spalten = spalten_zaehlen_csv(REPO_ROOT / "data/migration/S/csv" / datei)
        katalog.append({
            "kategorie": "Migrationsbrücke",
            "name": name,
            "zeilen": zeilen,
            "spalten": spalten,
            "zweck": zweck,
        })

    altsysteme = [
        ("HAPO Partner", "HAPO_PARTNER.csv", "Rohsatz Partner aus dem Haftpflicht-Altsystem HAPO, Stand 31.12.2024."),
        ("HAPO Vertrag", "HAPO_VERTRAG.csv", "Rohsatz Vertrag aus dem Haftpflicht-Altsystem HAPO, Stand 31.12.2024."),
        ("VERA Partner", "VERA_PARTNER.csv", "Rohsatz Partner aus dem Lebensversicherungs-Altsystem VERA, Stand 31.12.2024."),
        ("VERA Vertrag", "VERA_VERTRAG.csv", "Rohsatz Vertrag aus dem Lebensversicherungs-Altsystem VERA, Stand 31.12.2024."),
    ]
    for name, datei, zweck in altsysteme:
        zeilen, spalten = spalten_zaehlen_csv(REPO_ROOT / "data/raw/S/pvs" / datei, trennzeichen=";", encoding="iso-8859-1")
        katalog.append({
            "kategorie": "Rohdaten Altsystem",
            "name": name,
            "zeilen": zeilen,
            "spalten": spalten,
            "zweck": zweck,
        })

    ziel = [
        ("MINT Kunden", "customers.jsonl", "Kundendatensätze auf der Zielplattform MINT – migrierte und seit der Fusion neu erfasste Kundinnen und Kunden."),
        ("MINT Policen", "policies.jsonl", "Vertragsdatensätze auf der Zielplattform MINT."),
    ]
    for name, datei, zweck in ziel:
        zeilen, spalten = spalten_zaehlen_jsonl(REPO_ROOT / "data/raw/S/mint" / datei)
        katalog.append({
            "kategorie": "Rohdaten Zielplattform MINT",
            "name": name,
            "zeilen": zeilen,
            "spalten": spalten,
            "zweck": zweck,
        })

    return katalog


def main():
    daten = {
        "stichtag": "31.12.2025",
        "datenbasis": "Datensatz Stufe S",
        "konzernkurs_eur_chf_2025": konzernkurs_laden(),
        "stornogruende_zaehlt_nicht": ["K07", "K13", "K15", "K16"],
        "partner_typ": partner_typen_laden(),
        "lv_garantiezins_2025": lv_garantiezins_2025_laden(),
        "vertraege": vertraege_laden(),
        "tabellenkatalog": tabellenkatalog_bauen(),
    }
    ziel_datei = REPO_ROOT / "meine-ergebnisse/cockpit-daten/bestand.js"
    ziel_datei.parent.mkdir(parents=True, exist_ok=True)
    with open(ziel_datei, "w", encoding="utf-8") as f:
        f.write("const BESTAND_DATEN = ")
        json.dump(daten, f, ensure_ascii=False, indent=2)
        f.write(";\n")
    print(f"Geschrieben: {ziel_datei} ({len(daten['vertraege'])} Verträge, {len(daten['tabellenkatalog'])} Tabellen)")


if __name__ == "__main__":
    main()
