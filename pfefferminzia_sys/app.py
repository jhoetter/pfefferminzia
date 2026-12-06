"""Cockpit-Server: nur 127.0.0.1, nur Standardbibliothek.

Schutz gegen versehentliche Fremdzugriffe: Host-Prüfung (gegen DNS-Rebinding),
Token für alle Aktionen des Menschen (Senden usw.) und Content-Type-Prüfung.
Das ist eine Kontrolle für den Workshop, kein Ersatz für getrennte Rechte in
einem echten System.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, Dict, Optional, Tuple
from urllib.error import URLError
from urllib.parse import parse_qs, unquote
from urllib.request import ProxyHandler, build_opener, urlopen

from . import DEFAULT_PORT, SERVICE, domain, nachladen, schutz
from .paths import ROOT, state_dir, web_dir

MAX_BODY = 1_000_000
TYPEN = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png"}


def _token_laden() -> str:
    """Das Token bleibt über Neustarts gleich, damit ein schon offener Browser-Tab weiter funktioniert."""
    pfad = state_dir() / "token.txt"
    try:
        alt = pfad.read_text(encoding="utf-8").strip()
        if len(alt) >= 16:
            return alt
    except OSError:
        pass
    neu = secrets.token_urlsafe(16)
    try:
        state_dir().mkdir(parents=True, exist_ok=True)
        with open(str(pfad), "w", encoding="utf-8", newline="\n") as f:
            f.write(neu + "\n")
    except OSError:
        pass
    return neu


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"  # unter Windows würde das doppeltes Binden erlauben

    def __init__(self, adresse: Tuple[str, int]):
        super().__init__(adresse, Handler)
        self.token = _token_laden()
        self.port = adresse[1]


class Handler(BaseHTTPRequestHandler):
    server_version = SERVICE
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args: Any) -> None:  # ruhig; Fehler gehen nach stderr
        pass

    # ------------------------------------------------------------ Hilfen
    def _senden(self, status: int, body: bytes, typ: str = "application/json; charset=utf-8") -> None:
        self.send_response(status)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj: Any, status: int = 200) -> None:
        self._senden(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def _fehler(self, status: int, text: str) -> None:
        self._json({"fehler": text}, status)

    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").lower()
        return host in ("127.0.0.1", "localhost")

    def _origin_ok(self) -> bool:
        origin = self.headers.get("Origin")
        if not origin:
            return True
        port = self.server.server_address[1]
        return origin in ("http://127.0.0.1:%d" % port, "http://localhost:%d" % port)

    # ------------------------------------------------------------ GET
    def do_GET(self) -> None:  # noqa: N802
        nachladen.pruefen(globals())
        if not self._host_ok():
            return self._fehler(403, "Host nicht erlaubt.")
        pfad, _, qs = self.path.partition("?")
        try:
            if pfad.startswith("/api/"):
                return self._get_api(pfad[5:], {k: v[0] for k, v in parse_qs(qs).items()})
            return self._statisch(pfad)
        except domain.FachFehler as e:
            self._fehler(400, str(e))
        except FileNotFoundError as e:
            self._fehler(404, str(e))
        except Exception as e:
            sys.stderr.write("Fehler bei %s: %r\n" % (pfad, e))
            self._fehler(500, "Interner Fehler (siehe Konsole).")

    def _statisch(self, pfad: str) -> None:
        name = "index.html" if pfad in ("/", "") else pfad.lstrip("/")
        datei = (web_dir() / name).resolve()
        if web_dir().resolve() not in datei.parents or not datei.is_file() or datei.suffix not in TYPEN:
            return self._fehler(404, "Nicht gefunden.")
        body = datei.read_bytes()
        if name == "index.html":
            body = body.replace(b"{{TOKEN}}", self.server.token.encode("ascii"))  # type: ignore[attr-defined]
        self._senden(200, body, TYPEN[datei.suffix])

    def _get_api(self, route: str, q: Dict[str, str]) -> None:
        teile = route.strip("/").split("/")
        k = teile[0]
        arg = unquote(teile[1]) if len(teile) > 1 else None
        if k == "health":
            return self._json({"ok": True, "service": SERVICE, "root": str(ROOT), "pid": os.getpid(),
                               "code_geladen": nachladen.geladen(), "code_fehler": nachladen.fehler()})
        if k == "status":
            return self._json(dict(domain.status(), code_fehler=nachladen.fehler()))
        if k == "nachrichten":
            return self._json(domain.eingang())
        if k == "nachricht" and arg:
            return self._json(domain.nachricht(arg))
        if k == "faelle":
            return self._json(domain.faelle())
        if k == "fall" and arg and arg.isdigit():
            return self._json(domain.fall(int(arg)))
        if k == "entwuerfe":
            return self._json(domain.entwuerfe())
        if k == "entscheidung" and arg and arg.isdigit():
            return self._json(domain.entscheidung(int(arg)))
        if k == "bestand":
            return self._json(domain.bestand_uebersicht())
        if k == "kunden":
            return self._json(domain.kunden_suche(q.get("suche", ""), int(q.get("limit", "60") or 60)))
        if k == "kunde" and arg:
            return self._json(domain.kunde_detail(arg))
        if k == "vertrag" and arg:
            return self._json(domain.vertrag_detail(arg))
        if k == "tarife":
            return self._json(domain.tarife())
        if k == "tarifblatt" and arg:
            return self._json(domain.tarifblatt(dokument_id=arg))
        if k == "vorstand":
            return self._json(domain.vorstand())
        if k == "postausgang":
            return self._json(domain.postausgang())
        if k == "protokoll":
            return self._json(domain.protokoll())
        self._fehler(404, "Unbekannte Adresse.")

    # ------------------------------------------------------------ POST (Aktionen des Menschen)
    def do_POST(self) -> None:  # noqa: N802
        nachladen.pruefen(globals())
        if not self._host_ok() or not self._origin_ok():
            return self._fehler(403, "Nicht erlaubt.")
        if not secrets.compare_digest(self.headers.get("X-Pfefferminzia-Token") or "", self.server.token):  # type: ignore[attr-defined]
            return self._fehler(403, "Aktion nur über das Cockpit im Browser möglich.")
        if "application/json" not in (self.headers.get("Content-Type") or ""):
            return self._fehler(415, "JSON erwartet.")
        try:
            laenge = int(self.headers.get("Content-Length") or 0)
            if laenge > MAX_BODY:
                return self._fehler(413, "Zu groß.")
            roh = self.rfile.read(laenge) if laenge else b"{}"
            body = json.loads(roh.decode("utf-8") or "{}")
            if not isinstance(body, dict):
                return self._fehler(400, "Objekt erwartet.")
            return self._json(self._post_api(self.path.split("?", 1)[0], body))
        except domain.FachFehler as e:
            self._fehler(400, str(e))
        except (ValueError, KeyError) as e:
            self._fehler(400, "Ungültige Eingabe: %s" % e)
        except Exception as e:
            sys.stderr.write("Fehler bei POST %s: %r\n" % (self.path, e))
            self._fehler(500, "Interner Fehler (siehe Konsole).")

    def _post_api(self, pfad: str, body: Dict[str, Any]) -> Any:
        m = re.fullmatch(r"/api/(welle|fall|notiz|entwurf|senden|freigeben|ablehnen|stoppen|uhr|sparte|vorsortieren)(?:/(\d+))?", pfad)
        if not m:
            raise domain.FachFehler("Unbekannte Aktion.")
        art, nr = m.group(1), m.group(2)
        if art == "welle":
            return domain.welle_freischalten(int(body["welle"]), akteur="mensch")
        if art == "fall":
            return domain.fall_anlegen(str(body["nachricht_id"]), akteur="mensch")
        if art == "notiz":
            return domain.notiz(int(body["fall_id"]), body.get("text"), akteur="mensch")
        if art == "sparte":
            return domain.sortieren(str(body["nachricht_id"]), body.get("sparte") or None, body.get("grund"), akteur="mensch")
        if art == "vorsortieren":
            return domain.vorsortieren()
        if art == "entwurf" and nr:
            return domain.entwurf_aendern(int(nr), body, akteur="mensch")
        if art == "senden" and nr:
            return domain.senden(int(nr), akteur="mensch")
        if art == "freigeben" and nr:
            return domain.freigeben(int(nr), akteur="mensch")
        if art == "ablehnen" and nr:
            return domain.ablehnen(int(nr), body.get("grund"), akteur="mensch")
        if art == "stoppen" and nr:
            return domain.stoppen(int(nr), body.get("grund"), akteur="mensch")
        if art == "uhr":
            return domain.uhr_vorspulen(body.get("stunden"), akteur="mensch")
        raise domain.FachFehler("Unbekannte Aktion.")


# ---------------------------------------------------------------- Start

_OHNE_PROXY = build_opener(ProxyHandler({}))  # lokale Adresse nie über einen Proxy (Proxy-Einstellungen von Firmen-Geräten)


def laeuft_schon(port: int) -> Optional[Dict[str, Any]]:
    try:
        with _OHNE_PROXY.open("http://127.0.0.1:%d/api/health" % port, timeout=0.7) as r:
            info = json.loads(r.read().decode("utf-8"))
        return info if info.get("service") == SERVICE else None
    except (URLError, OSError, ValueError):
        return None


def _gleiche_kopie(root: str) -> bool:
    try:
        return bool(root) and os.path.exists(root) and os.path.samefile(root, str(ROOT))
    except OSError:
        return False


def _worker() -> None:
    """Prüft alle 5 Sekunden, ob eine eingeplante Mail nach Übungsuhr fällig ist (nur dieser Prozess sendet)."""
    import time
    while True:
        try:
            nachladen.pruefen(globals())
            domain.faellige_senden()
        except Exception as e:  # nie abbrechen
            try:
                sys.stderr.write("Worker-Fehler: %r\n" % (e,))
            except Exception:
                pass  # auch eine geschlossene Ausgabe beendet den Worker nicht
        time.sleep(5)


def starten(port: int = DEFAULT_PORT, oeffnen: bool = False) -> int:
    """Cockpit starten. Läuft diese Kopie schon, wird sie nur geöffnet."""
    # Nur die zwei wahrscheinlichen Ports fragen (der gemerkte und der Standard), nicht 20: auf Windows dauert jede Absage
    kandidaten = []
    try:
        with open(str(state_dir() / "server.json"), "r", encoding="utf-8") as f:
            kandidaten.append(int(json.load(f).get("port")))
    except (OSError, ValueError, TypeError):
        pass
    if port not in kandidaten:
        kandidaten.append(port)
    for p in kandidaten:
        info = laeuft_schon(p)
        if info and _gleiche_kopie(info.get("root", "")):
            print("Die Kommandozentrale läuft schon: http://127.0.0.1:%d" % p)
            if oeffnen:
                webbrowser.open("http://127.0.0.1:%d" % p)
            return 0
    server = None
    # Binden scheitert sofort und kostet nichts; gesperrte Bereiche (Hyper-V, WSL) sind oft breit, dann nimmt das System einen freien Port
    for p in list(range(port, port + 20)) + [0]:
        try:
            server = Server(("127.0.0.1", p))
            server.port = server.server_address[1]
            break
        except OSError:
            continue
    if server is None:
        print("Kein freier Port gefunden.", file=sys.stderr)
        return 1
    url = "http://127.0.0.1:%d" % server.port
    state_dir().mkdir(parents=True, exist_ok=True)
    schutz.freischalten()  # nur dieser Prozess darf senden, freigeben, ablehnen, die Uhr vorspulen
    threading.Thread(target=_worker, daemon=True).start()
    with open(str(state_dir() / "server.json"), "w", encoding="utf-8") as f:
        json.dump({"port": server.port, "pid": os.getpid(), "url": url}, f)
    print("Kommandozentrale läuft: %s  (beenden mit Strg+C)" % url, flush=True)
    if oeffnen:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBeendet.")
    finally:
        server.server_close()
    return 0
