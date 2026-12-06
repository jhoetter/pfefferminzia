# Bibliotheken der Präsentationsvorlage

Die Vorlage `vorlage.html` und jede Kopie `meine-ergebnisse/praesentation.html` laden ihre
Bibliotheken und die Schrift aus diesem Ordner, nicht aus dem Internet. Der Pfad in der Vorlage
heisst `../praesentation/lib/…`; er stimmt für die Vorlage und für eine Kopie, die direkt im Ordner
`meine-ergebnisse` liegt.

Nichts in diesem Ordner ändern.

| Ordner | Inhalt | Version | Lizenz | Herkunft |
|---|---|---|---|---|
| `reveal.js@5.2.1/` | `reset.min.css`, `reveal.min.css`, `reveal.min.js`, `plugin/notes/notes.min.js` (Sprecheransicht) | 5.2.1 | MIT, siehe `reveal.js@5.2.1/LICENSE` | `https://cdnjs.cloudflare.com/ajax/libs/reveal.js/5.2.1/` |
| `d3@7.9.0/` | `d3.min.js` (Diagramm) | 7.9.0 | ISC, siehe `d3@7.9.0/LICENSE` | `https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js` |
| `inter/` | `inter.css`: Schrift Inter, variable Strichstärke 400 bis 800, Teilmengen latin und latin-ext, als Base64 in die Datei eingebettet | Google Fonts, Inter v20 | SIL Open Font License 1.1, siehe `inter/OFL.txt` | `https://fonts.googleapis.com/css2?family=Inter:wght@400..800` |

Die Schrift ist eingebettet statt als eigene Datei abgelegt, weil manche Browser bei lokal geöffneten
Seiten keine Schriftdateien aus einem anderen Ordner laden.

## Prüfsummen (SHA-256)

| Datei | SHA-256 |
|---|---|
| `reveal.js@5.2.1/reset.min.css` | `5bdbe39e006b125a90f7d0b7ef148281f0641fb2291c235add95b186e0bff274` |
| `reveal.js@5.2.1/reveal.min.css` | `f53a3970149454ebbaa1440df76c85d6fd1f50ace8fb0f10fe09e63538ae0ab6` |
| `reveal.js@5.2.1/reveal.min.js` | `95348793ac9c85db462dc06b621bca36c3d98307564075f438a6cef69b292778` |
| `reveal.js@5.2.1/plugin/notes/notes.min.js` | `f372647651ef54c9c2ac8d582470be59d5f5732a99bd39006090063250101a08` |
| `d3@7.9.0/d3.min.js` | `f2094bbf6141b359722c4fe454eb6c4b0f0e42cc10cc7af921fc158fceb86539` |
| Inter latin (vor dem Einbetten, 48'432 Bytes) | `c940764593d0fe5d596be327ca7558855e018039fb78509aa21921fd3644c3e4` |
| Inter latin-ext (vor dem Einbetten, 85'272 Bytes) | `a28eb6d3ccb534ae0c94ca999371df024aab60b08c3c8a5720ee9e32fa0faaa2` |

Die Dateien von reveal.js und D3 sind Byte für Byte dieselben wie unter `folien/artefakte/lib/`.
