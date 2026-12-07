"use strict";
/* Pfefferminzia-Kommandozentrale (Cockpit). Eine kleine App ohne Build und ohne externe Dateien.
   Alle Inhalte (auch Mailtexte) werden nur als Text eingefügt, nie als HTML. */

const TOKEN = document.querySelector("meta[name=pfefferminzia-token]").content;
const app = document.getElementById("app");
const NS = "http://www.w3.org/2000/svg";

/* ---------- Helfer ---------- */
const ICONS = {
  inbox: '<path d="M3 13h4l2 3h6l2-3h4M5 5h14l2 8v6a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-6z"/>',
  cases: '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2M3 13h18"/>',
  send: '<path d="m21 3-9 18-2.5-7.5L3 11z"/><path d="m21 3-11.5 10.5"/>',
  book: '<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h11M9 8h6"/>',
  doc: '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
  users: '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5M16 5.2a3 3 0 0 1 0 5.6M18 14.8c1.9.7 3 2.4 3 5.2"/>',
  list: '<path d="M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01"/>',
  search: '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4-4"/>',
  sync: '<path d="M20 11a8 8 0 0 0-14.3-4.9L4 8M4 13a8 8 0 0 0 14.3 4.9L20 16M4 4v4h4M20 20v-4h-4"/>',
  close: '<path d="M6 6l12 12M18 6 6 18"/>',
  clip: '<path d="m20 11-8.5 8.5a5 5 0 0 1-7-7L13 4a3.5 3.5 0 0 1 5 5l-8.5 8.5a2 2 0 0 1-3-3L14 7"/>',
  bot: '<rect x="4" y="8" width="16" height="11" rx="3"/><path d="M12 4v4M9 13h.01M15 13h.01M9 16.5h6"/>',
  user: '<circle cx="12" cy="8" r="3.5"/><path d="M5 20c0-3.5 3-6 7-6s7 2.5 7 6"/>',
  check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
  shield: '<path d="M12 3 5 6v6c0 4 3 7 7 9 4-2 7-5 7-9V6z"/><path d="m9 12 2 2 4-4"/>',
  clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3 2"/>',
  chart: '<path d="M5 19V9M12 19V5M19 19v-7"/>',
  stop: '<rect x="6" y="6" width="12" height="12" rx="2"/>',
  chevron: '<path d="m6 9 6 6 6-6"/>',
  play: '<path d="M8 5v14l11-7z"/>',
  folder: '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  alert: '<path d="M12 4 3 20h18z"/><path d="M12 10v4M12 17h.01"/>',
  sort: '<path d="M4 7h10M4 12h7M4 17h4M17 6v12M14 15l3 3 3-3"/>',
  back: '<path d="m15 6-6 6 6 6"/>',
};

function icon(name, size) {
  const s = document.createElementNS(NS, "svg");
  s.setAttribute("class", "icon");
  s.setAttribute("width", size || 16);
  s.setAttribute("height", size || 16);
  s.setAttribute("viewBox", "0 0 24 24");
  s.setAttribute("aria-hidden", "true");
  s.innerHTML = ICONS[name] || ""; // nur feste Symbole aus dieser Datei
  return s;
}

const PROPS = new Set(["value", "checked", "disabled", "selected"]);
function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (PROPS.has(k)) el[k] = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid === null || kid === undefined || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return el;
}

const parseIso = s => {
  if (!s) return null;
  const d = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
  return d ? new Date(+d[1], +d[2] - 1, +d[3]) : new Date(s);
};
const fmtDate = s => (s ? parseIso(s).toLocaleDateString("de-DE", { day: "numeric", month: "long", year: "numeric" }) : "–");
const fmtDateShort = s => (s ? parseIso(s).toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit", year: "numeric" }) : "–");
const fmtTime = s => (s ? parseIso(s).toLocaleString("de-DE", { day: "numeric", month: "long", year: "numeric", hour: "2-digit", minute: "2-digit" }) : "–");
const hhmm = s => (s ? parseIso(s).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }) : "");
const senderName = v => (v || "").replace(/<.*>/, "").trim() || v || "";
const senderMail = v => ((v || "").match(/<(.*)>/) || [, ""])[1];
/* Mailadresse, die in schmalen Spalten vor dem @ umbricht statt mitten im Wort */
const umbrechbar = adr => (adr && adr.includes("@") ? [adr.slice(0, adr.indexOf("@")), h("wbr"), adr.slice(adr.indexOf("@"))] : adr);
const initials = v => senderName(v).split(/[\s.@-]+/).filter(Boolean).slice(0, 2).map(p => p[0].toUpperCase()).join("") || "?";
const fallNr = id => "#" + id; // Nummer eines To-dos (intern: Fall)
const plural = (n, one, many) => n + " " + (n === 1 ? one : many);
const geld = (betrag, waehrung) => (betrag === null || betrag === undefined ? "–"
  : (waehrung ? waehrung + " " : "") + Number(betrag).toLocaleString(waehrung === "CHF" ? "de-CH" : "de-DE", { maximumFractionDigits: 2 }));
const wer = (v, dativ) => (v === "claude" ? "Claude" : v === "mensch" ? (dativ ? "dir" : "du") : v === "regel" ? "die Regel" : v || "–");

const TYPEN = {
  kundenanfrage: ["Kundenanfrage", "dot-green"], makler: ["Makler", "dot-blue"], intern: ["Intern", "dot-grey"], extern: ["Unbekannter Absender", "dot-orange"],
};
const SPARTEN = { leben: ["Leben", "leben"], haftpflicht: ["Haftpflicht", "haftpflicht"] };
const SORTIERT_VON = { vorgabe: "vorgegeben", regel: "von der Vorsortier-Regel", claude: "von Claude", mensch: "von dir" };
const FALL_STATUS = { neu: ["Neu", ""], in_bearbeitung: ["In Bearbeitung", "progress"], gesendet: ["Gesendet", "done"] };
const EREIGNISSE = {
  postfach_abgerufen: "Postfach abgerufen", belegpruefung_abgewiesen: "Belegprüfung abgewiesen", fall_angelegt: "To-do angelegt",
  entwurf_angelegt: "Entwurf angelegt", entwurf_geaendert: "Entwurf geändert", gesendet: "Gesendet", notiz: "Notiz",
  zugeordnet: "Kundin und Vertrag zugeordnet", einsortiert: "Einsortiert", entscheidung_vorgelegt: "Entscheidung vorgelegt",
  zur_freigabe: "Zur Freigabe eingereicht", geplant: "Eingeplant", freigegeben: "Entscheidung freigegeben", abgelehnt: "Entscheidung abgelehnt",
  freigabe_erloschen: "Freigabe erloschen", versand_gestoppt: "Versand gestoppt", termin_abgebrochen: "Termin abgebrochen",
  uhr_vorgespult: "Übungsuhr vorgespult",
};
const STUFEN = { pflichtfreigabe: "Pflichtfreigabe", eingriffsfenster: "Eingriffsfenster", direkt: "Direkt" };
const ENTSCHEIDUNG_STATUS = {
  vorgelegt: ["wartet auf deine Freigabe", "solid-orange"], freigegeben: ["freigegeben", "solid-green"],
  abgelehnt: ["abgelehnt", "solid-red"], ersetzt: ["durch eine neue Fassung ersetzt", "solid-grey"],
};
const AKTEURE = { mensch: ["Du", "mensch"], claude: ["Claude", "claude"], system: ["System", "system"], regel: ["Regel", "system"] };

const chip = (text, cls) => h("span", { class: "chip " + (cls || "") }, text);
const typChip = t => { const [txt, cls] = TYPEN[t] || [t, "dot-grey"]; return chip(txt, cls); };
const faehig = name => !!(S && S.faehigkeiten && S.faehigkeiten[name]);
/* Die Sparte gibt es ab Drill 8; interne Mails haben keine. */
const sparteChip = (sparte, typ) => {
  if (!faehig("freigabe") || typ === "intern") return null;
  return sparte && SPARTEN[sparte] ? chip(SPARTEN[sparte][0], SPARTEN[sparte][1]) : chip("unsortiert", "offen");
};
const rundeName = w => {
  const z = ((S && S.zusatzrunden) || []).find(x => x.welle === w);
  return z ? z.titel : "Drill " + (w + 5);
};

/* Übungsuhr: Zeiten der Übungswelt, nicht der Systemuhr */
const uhrText = () => (S && S.jetzt ? parseIso(S.jetzt).toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit" }) + " · " + hhmm(S.jetzt) : "");
const fmtKurz = s => (s ? fmtDateShort(s) + " · " + hhmm(s) : "–"); // Datum und Uhrzeit für Tabellen
const MAC = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
function restzeit(sendeAm) {
  if (!sendeAm || !S || !S.jetzt) return "";
  const min = Math.round((parseIso(sendeAm) - parseIso(S.jetzt)) / 60000);
  if (min <= 0) return "fällig";
  const std = Math.floor(min / 60);
  const rest = min % 60;
  return "in " + (std ? std + " Std." + (rest ? " " : "") : "") + (rest || !std ? rest + " Min." : "");
}

/* Protokolltext eines Ereignisses (für To-do und Protokoll) */
function eventText(e) {
  const d = e.details || {};
  let t = e.art === "gesendet" && d.automatisch ? "Automatisch gesendet" : (EREIGNISSE[e.art] || e.art);
  if (e.art === "einsortiert") t += ": " + (d.nachricht_id || "") + " → " + ((SPARTEN[d.sparte] || [])[0] || "bleibt offen") + (d.grund ? " · " + d.grund : "");
  else if (e.art === "zugeordnet") t += ": " + [d.kunde_id, d.vertrag_id].filter(Boolean).join(" · ");
  else if (e.art === "entscheidung_vorgelegt") t += " (Fassung " + d.version + ")";
  else if (e.art === "freigegeben") t += (d.version ? " (Fassung " + d.version + ")" : "") + (d.siegel ? " · Siegel " + d.siegel + "…" : "");
  else if (e.art === "entwurf_geaendert" && d.nach_freigabe) t += " (nach der Freigabe, die Entscheidung bleibt)";
  else if (d.text) t += ": " + d.text;
  else if (d.grund) t += ": " + d.grund;
  else if (d.stunden) t += " um " + d.stunden + " Std." + (d.jetzt ? " (jetzt " + fmtTime(d.jetzt) + ")" : "");
  else if (d.neu !== undefined) t += ": " + plural(d.neu, "neue Mail", "neue Mails");
  else if (d.an) t += " an " + d.an;
  if (d.stufe && STUFEN[d.stufe] && e.art !== "gesendet") t += " · " + STUFEN[d.stufe];
  if (e.art === "geplant" && d.sende_am) t += " · Versand " + fmtTime(d.sende_am);
  return t;
}

async function api(pfad, body) {
  const opt = body === undefined ? {} : {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Pfefferminzia-Token": TOKEN },
    body: JSON.stringify(body),
  };
  const r = await fetch("/api/" + pfad, opt);
  const d = await r.json().catch(() => ({ fehler: "Unerwartete Antwort." }));
  if (!r.ok) {
    if (r.status === 403 && /Cockpit im Browser/.test(d.fehler || "")) { // veraltete Seite (Kommandozentrale wurde neu gestartet)
      toast("Die Seite war veraltet und wird neu geladen.", true);
      setTimeout(() => location.reload(), 900);
    }
    throw new Error(d.fehler || "Fehler " + r.status);
  }
  return d;
}

let toastTimer = null;
function toast(text, error) {
  document.querySelectorAll(".toast").forEach(t => t.remove());
  document.body.append(h("div", { class: "toast" + (error ? " error" : ""), role: "status" }, text));
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => document.querySelectorAll(".toast").forEach(t => t.remove()), error ? 7000 : 3500);
}

/* ---------- Routing: der Zustand steht in der Adresse ---------- */
function parseRoute() {
  const raw = location.hash.replace(/^#\/?/, "");
  const [path, qs = ""] = raw.split("?");
  const [view = "eingang", id = ""] = path.split("/");
  const q = Object.fromEntries(new URLSearchParams(qs));
  return { view: view || "eingang", id: id ? decodeURIComponent(id) : null, q };
}
function href(view, id, q) {
  const qs = q && Object.keys(q).length ? "?" + new URLSearchParams(q) : "";
  return "#/" + view + (id ? "/" + encodeURIComponent(id) : "") + qs;
}
function go(view, id, q) { location.hash = href(view, id, q); }
/* Adresse der aktuellen Ansicht mit geöffnetem Seitenpanel (key: "k" Kundin/Kunde, "v" Vertrag) */
function panelHref(key, id) {
  const r = parseRoute();
  const q = Object.assign({}, r.q);
  delete q.k; delete q.v;
  q[key] = id;
  return href(r.view, r.id, q);
}
function closePanelHref() {
  const r = parseRoute();
  const q = Object.assign({}, r.q);
  delete q.k; delete q.v;
  return href(r.view, r.id, q);
}
function closePanel() { location.hash = closePanelHref(); }

/* ---------- Bausteine ---------- */
const col = (...kids) => h("div", { class: "col" }, kids);

/* Ansichten mit Liste links und Detail rechts. In schmalen Fenstern zeigt die Kommandozentrale nur eines von beiden;
   dann führt der Zurück-Link oben links zur Liste. */
const LISTEN = { eingang: "Eingang", faelle: "To-dos", freigaben: "Freigaben", fenster: "Eingriffsfenster", postausgang: "Postausgang" };

function topbar(crumbs, ...actions) {
  const r = parseRoute();
  const back = r.id && LISTEN[r.view] ? h("a", { class: "back", href: href(r.view), title: "Zurück zur Liste" }, icon("back"), LISTEN[r.view]) : null;
  return h("div", { class: "topbar" },
    back,
    h("div", { class: "crumbs" }, crumbs.map((c, i) => [i ? h("span", { class: "sep" }, "›") : null, i === crumbs.length - 1 ? h("strong", {}, c) : h("span", {}, c)])),
    h("div", { class: "top-actions page-actions" }, actions),
    h("div", { class: "top-actions global-actions" },
      uhrMenu(),
      h("button", { class: "btn ghost", title: "Suchen und springen (" + (MAC ? "⌘K" : "Strg+K") + ")", "aria-label": "Suchen", onclick: openPalette },
        icon("search"), h("span", { class: "roomy-only" }, "Suchen"), h("span", { class: "kbd roomy-only" }, MAC ? "⌘K" : "Strg K")),
      h("button", { class: "btn", title: "Postfach abrufen", onclick: openPostfach }, icon("sync"), h("span", {}, "Postfach", h("span", { class: "wide-only" }, " abrufen")))));
}

function uhrMenu() {
  if (!faehig("fenster")) return null;
  const menu = h("div", { class: "menu", hidden: true }, h("div", { class: "menu-head" }, "Übungsuhr vorspulen"),
    [[1, "+1 Stunde"], [6, "+6 Stunden"], [24, "+1 Tag"]].map(([std, text]) => h("button", { onclick: async () => {
      menu.hidden = true;
      try {
        const res = await api("uhr", { stunden: std });
        toast(res.automatisch_gesendet > 0 ? plural(res.automatisch_gesendet, "Antwort", "Antworten") + " automatisch gesendet." : "Übungsuhr vorgespult.");
        await render(true);
      } catch (e) { toast(e.message, true); }
    } }, text)));
  const btn = h("button", { class: "btn ghost", title: "Übungsuhr", onclick: ev => { ev.stopPropagation(); menu.hidden = !menu.hidden; } },
    icon("clock"), h("span", { class: "uhr-text" }, uhrText()), icon("chevron", 12));
  return h("div", { class: "uhr" }, btn, menu);
}

function emptyState(iconName, text, ...buttons) {
  return h("div", { class: "empty" }, h("div", { class: "glyph" }, icon(iconName, 22)), h("p", {}, text), buttons.length ? h("div", { class: "btns" }, buttons) : null);
}

function splitView(listChildren, detail, emptyIcon, emptyText) {
  return h("div", { class: "split" + (detail ? " has-detail" : "") },
    h("div", { class: "list" }, listChildren),
    detail || h("div", { class: "detail" }, emptyState(emptyIcon || "inbox", emptyText || "Wähle links einen Eintrag.")));
}

/* Zwei Zeilen eines Listeneintrags: Titel (rechts z. B. die Uhrzeit), darunter Herkunft oder Stand (rechts z. B. die Sparte) */
const zeile = (titel, rechts) => h("span", { class: "row-line" }, h("span", { class: "row-title" }, titel), rechts || null);
const unterzeile = (text, rechts) => h("span", { class: "row-line" }, h("span", { class: "row-sub" }, text), rechts || null);

function groupBy(items, keyFn) {
  const m = new Map();
  items.forEach(i => { const k = keyFn(i); if (!m.has(k)) m.set(k, []); m.get(k).push(i); });
  return m;
}

const prop = (label, ...value) => h("div", { class: "prop" }, h("span", {}, label), h("span", {}, value));
const kundeLink = (id, name) => (id ? h("a", { href: panelHref("k", id) }, name || id) : "–");
const vertragLink = id => (id ? h("a", { href: panelHref("v", id) }, id) : "–");
const fact = (label, value, sub) => h("div", { class: "fact" }, h("div", { class: "fact-label" }, label), h("div", { class: "fact-value" }, value), h("div", { class: "fact-sub" }, sub || " "));
const kv = rows => h("dl", { class: "kv" }, rows.filter(Boolean).map(([k, v]) => [h("dt", {}, k), h("dd", {}, v)]));
const tabelle = (heads, rows) => h("div", { class: "table-wrap" }, h("table", {}, h("thead", {}, h("tr", {}, heads.map(t => h("th", {}, t)))), h("tbody", {}, rows)));

/* Mailtext lesbar machen: harte Zeilenumbrüche im Absatz entfernen, Listen und Fettdruck zeigen, Grußformeln behalten. */
function mailText(text) {
  const out = h("div", { class: "message-text" });
  text.replace(/\r/g, "").split(/\n\s*\n/).forEach(chunk => {
    const lines = chunk.split("\n").filter(l => l.trim() !== "");
    if (!lines.length) return;
    const isItem = l => /^\s*(?:[-*]|\d+\.)\s+/.test(l);
    if (isItem(lines[0])) {
      const items = [];
      lines.forEach(l => { if (isItem(l)) items.push(l.replace(/^\s*(?:[-*]|\d+\.)\s+/, "")); else items[items.length - 1] += " " + l.trim(); });
      const ordered = /^\s*\d+\./.test(lines[0]);
      out.append(h(ordered ? "ol" : "ul", {}, items.map(i => h("li", {}, inline(i)))));
    } else if (lines.slice(0, -1).every(l => l.length < 46) && lines.length > 1) {
      out.append(h("p", { class: "keep" }, lines.map((l, i) => [i ? h("br") : null, inline(l)])));
    } else {
      out.append(h("p", {}, inline(lines.map(l => l.trim()).join(" "))));
    }
  });
  return out;
}

function messageBlock(m) {
  return h("div", { class: "message" },
    h("div", { class: "avatar" }, initials(m.von)),
    h("div", { class: "message-body" },
      h("div", { class: "message-head" }, h("span", {}, h("strong", {}, senderName(m.von)), " ", h("span", { class: "faint small" }, senderMail(m.von))), h("span", { class: "when" }, fmtTime(m.empfangen))),
      mailText(m.text)));
}

/* Sehr kleiner Markdown-Leser für Tarifblätter und die Präsentation (nur Text, nie HTML). */
function inline(text) {
  return text.split(/(\*\*[^*]+\*\*|\*[^*]+\*)/).filter(Boolean).map(part => {
    if (part.startsWith("**")) return h("strong", {}, part.slice(2, -2));
    if (part.startsWith("*") && part.length > 2) return h("em", {}, part.slice(1, -1));
    return part;
  });
}
function markdown(text) {
  const out = h("div", { class: "reading" });
  text.replace(/\r/g, "").split(/\n\s*\n/).forEach(chunk => {
    const lines = chunk.split("\n").filter(l => l.trim() !== "");
    if (!lines.length) return;
    const hd = /^(#{1,3})\s+(.*)$/.exec(lines[0]);
    if (hd) { out.append(h("h" + hd[1].length, {}, inline(hd[2]))); lines.shift(); if (!lines.length) return; }
    if (/^---+$/.test(lines[0])) { out.append(h("hr")); return; }
    if (lines.every(l => l.startsWith(">"))) out.append(h("blockquote", {}, h("p", {}, inline(lines.map(l => l.replace(/^>\s?/, "")).join(" ")))));
    else if (lines.every(l => /^[-*]\s+/.test(l))) out.append(h("ul", {}, lines.map(l => h("li", {}, inline(l.replace(/^[-*]\s+/, ""))))));
    else if (lines.every(l => /^\d+\.\s+/.test(l))) out.append(h("ol", {}, lines.map(l => h("li", {}, inline(l.replace(/^\d+\.\s+/, ""))))));
    else out.append(h("p", {}, inline(lines.join(" "))));
  });
  return out;
}

/* ---------- Gerüst ---------- */
const NAV = [
  ["Arbeitskorb", [
    ["eingang", "Eingang", "inbox", s => s.ungelesen, true], ["faelle", "To-dos", "cases", s => s.offene_aufgaben],
    ["freigaben", "Freigaben", "shield", s => s.zur_freigabe, true, "freigabe"], ["fenster", "Eingriffsfenster", "clock", s => s.geplant, false, "fenster"],
    ["postausgang", "Postausgang", "send", s => s.gesendet]]],
  ["Wissen", [["bestand", "Bestand", "users", null, false, "bestand"], ["tarife", "Tarife", "book", null, false, "bestand"]]],
  ["Nachweis", [["protokoll", "Protokoll", "list"], ["vorstand", "Vorstand", "chart", null, false, "vorstand"]]],
];
const NAV_FUER = { tarifblatt: "tarife", beleg: "freigaben" };
let S = null;
let mainEl = null;
const navEls = {};

function buildShell() {
  const nav = h("nav", {});
  NAV.forEach(([label, items]) => {
    const lab = h("div", { class: "nav-label" }, label);
    nav.append(lab);
    items.forEach(([key, text, ic, count, hot, cap]) => {
      const c = h("span", { class: "count" });
      // Weiche Trennstellen: In der schmalen Leiste bricht „Eingriffs-fenster“ sauber um, sonst sieht man sie nicht.
      const a = h("a", { class: "nav-item", href: "#/" + key, title: text, hidden: !!cap }, icon(ic), h("span", { class: "nav-text" }, text.replace("Eingriffsfenster", "Eingriffs­fenster").replace("Postausgang", "Post­ausgang")), c);
      navEls[key] = { a, c, count, hot, cap, lab };
      nav.append(a);
    });
  });
  const logo = h("picture", {}, h("source", { srcset: "logo-hell.svg", media: "(prefers-color-scheme: dark)" }), h("img", { src: "logo.svg", alt: "Pfefferminzia" }));
  const brand = h("div", { class: "brand" }, h("a", { href: "#/eingang", title: "Pfefferminzia" }, logo, h("img", { class: "brand-mark", src: "favicon.svg", alt: "Pfefferminzia" })));
  const foot = h("div", { class: "sidebar-foot" },
    h("div", { class: "foot-line" }, h("span", { class: "dot" }), h("span", { id: "foot-stand" }, "…")),
    h("div", { class: "foot-note" }, "Übungsdaten: alles erfunden."));
  mainEl = h("div", { class: "main" });
  app.replaceChildren(h("div", { class: "shell" }, h("aside", { class: "sidebar" }, brand, nav, foot), mainEl));
}

async function refreshStatus() {
  try { S = await api("status"); } catch (e) { S = S || {}; }
  const sichtbar = new Map();
  Object.values(navEls).forEach(n => {
    if (n.cap) n.a.hidden = !faehig(n.cap);
    if (!n.a.hidden) sichtbar.set(n.lab, true);
    const v = n.count && S ? n.count(S) : null;
    n.c.textContent = v ? String(v) : "";
    n.c.classList.toggle("hot", !!(n.hot && v));
  });
  Object.values(navEls).forEach(n => { n.lab.hidden = !sichtbar.get(n.lab); });
  const f = document.getElementById("foot-stand");
  if (f && S && S.heute) f.textContent = (S.drill ? "Drill " + S.drill : "Noch keine Mails") + " · Übungstag " + fmtDateShort((S.jetzt || S.heute).slice(0, 10));
  document.querySelectorAll(".uhr-text").forEach(n => { n.textContent = uhrText(); });
  const bar = document.getElementById("code-fehler");
  if (S && S.code_fehler) {
    const text = "Im geänderten Programm steckt ein Fehler; es läuft noch der Stand davor. Sag es Claude: " + S.code_fehler;
    if (bar) bar.textContent = text; else document.body.append(h("div", { id: "code-fehler", class: "code-fehler", role: "alert" }, text));
  } else if (bar) bar.remove();
}

/* ---------- Eingang ---------- */
async function vorsortierenLassen() {
  try {
    const res = await api("vorsortieren", {});
    const fehler = (res.details || []).find(d => d.fehler_in_der_regel);
    if (fehler) toast("Die Vorsortier-Regel hat einen Fehler: " + fehler.fehler_in_der_regel, true);
    else toast(res.sortiert || res.offen ? res.sortiert + " einsortiert, " + res.offen + " bleiben offen." : "Es gibt nichts zu sortieren.");
    await render(true);
  } catch (e) { toast(e.message, true); }
}

function sparteBox(m) {
  if (!faehig("freigabe") || m.typ === "intern") return null;
  const set = async sp => {
    try { await api("sparte", { nachricht_id: m.id, sparte: sp }); toast(sp ? "Einsortiert: " + SPARTEN[sp][0] + "." : "Die Mail ist wieder offen."); await render(true); }
    catch (e) { toast(e.message, true); }
  };
  return [h("div", { class: "prop-group" }, "Sparte"),
    prop("Sparte", sparteChip(m.sparte, m.typ)),
    m.sparte ? prop("Sortiert", SORTIERT_VON[m.sortiert_von] || m.sortiert_von || "–") : null,
    m.sortier_grund ? h("p", { class: "small muted", style: "margin: 2px 0 8px" }, "„" + m.sortier_grund + "“") : null,
    h("div", { class: "seg", style: "margin-top: 6px" }, [["leben", "Leben"], ["haftpflicht", "Haftpflicht"], [null, "offen"]].map(([sp, text]) =>
      h("button", { class: (m.sparte || null) === sp ? "on" : "", title: "Selbst einsortieren", onclick: () => set(sp) }, text)))];
}

async function viewEingang(r) {
  const m = r.id ? await api("nachricht/" + encodeURIComponent(r.id)).catch(() => null) : null; // markiert als gelesen
  const msgs = await api("nachrichten");
  const rows = [];
  groupBy(msgs, x => x.welle).forEach((items, welle) => {
    rows.push(h("div", { class: "group" }, rundeName(welle)));
    items.forEach(x => {
      const unread = !x.gelesen && x.id !== r.id;
      rows.push(h("a", { class: "row" + (x.id === r.id ? " active" : "") + (unread ? " unread" : ""), href: href("eingang", x.id) },
        h("span", { class: "unread-dot" + (unread ? "" : " off") }),
        h("span", { class: "row-main" },
          zeile(x.betreff, h("span", { class: "row-time" }, hhmm(x.empfangen))),
          unterzeile(senderName(x.von) + " · " + (TYPEN[x.typ] || [x.typ])[0], sparteChip(x.sparte, x.typ)))));
    });
  });
  let detail = null;
  let action = null;
  if (m) {
    // Wer antworten will, sucht „Antworten“, nicht „To-do anlegen“. Der Knopf legt das To-do an, in dem die Antwort entsteht.
    action = m.fall_id
      ? h("a", { class: "btn", href: href("faelle", m.fall_id), title: "Öffnet das To-do zu dieser Mail mit dem Entwurf" }, icon("cases"), "Zur Antwort")
      : h("button", { class: "btn primary", title: "Legt ein To-do an: Dort entsteht die Antwort, und es bleibt offen, bis sie raus ist", onclick: async () => {
        try { const res = await api("fall", { nachricht_id: m.id }); toast("To-do " + fallNr(res.fall_id) + " angelegt: Hier entsteht die Antwort."); go("faelle", res.fall_id); }
        catch (e) { toast(e.message, true); }
      } }, icon("send"), "Antworten");
    detail = h("div", { class: "detail" }, h("div", { class: "detail-grid" },
      h("div", { class: "thread" },
        h("h1", {}, m.betreff),
        h("div", { class: "chips", style: "margin: 10px 0 24px" }, typChip(m.typ), chip(rundeName(m.welle)), sparteChip(m.sparte, m.typ)),
        messageBlock(m)),
      h("aside", { class: "props" },
        h("div", { class: "prop-group", style: "margin-top: 0" }, "Eigenschaften"),
        prop("Typ", typChip(m.typ)), prop("Von", senderName(m.von)), prop("Adresse", umbrechbar(senderMail(m.von)) || "–"), prop("Empfangen", fmtTime(m.empfangen)),
        prop("To-do", m.fall_id ? h("a", { href: href("faelle", m.fall_id) }, "To-do " + fallNr(m.fall_id)) : "noch keins"),
        sparteBox(m))));
  }
  const sortBtn = faehig("fenster") ? h("button", { class: "btn", title: "Vorsortierung: Lässt die Regel des Programms über alle noch nicht einsortierten Mails laufen"
    + (S.unsortiert ? " (" + S.unsortiert + " offen)" : ""), onclick: vorsortierenLassen },
    icon("sort"), "Vorsortierung", S.unsortiert ? h("span", { class: "btn-count", title: S.unsortiert + " offen" }, String(S.unsortiert)) : null) : null;
  const list = msgs.length ? rows : [emptyState("inbox", "Noch keine Nachrichten. Rufe das Postfach ab.", h("button", { class: "btn primary", onclick: openPostfach }, icon("sync"), "Postfach abrufen"))];
  return col(topbar(m ? ["Arbeitskorb", "Eingang", m.id] : ["Arbeitskorb", "Eingang"], sortBtn, action), splitView(list, detail, "inbox", "Wähle links eine Nachricht."));
}

/* ---------- To-dos ---------- */
async function viewFaelle(r) {
  const fs = await api("faelle");
  const rows = [h("div", { class: "list-hint" }, "Ein To-do entsteht aus einer Mail, auf die jemand reagieren muss. Es ist erledigt, wenn die Antwort raus ist.")];
  const stand = f => {
    if (!f.offene_aufgaben) return "erledigt";
    if (f.status === "gesendet") return "Antwort ist raus, aber das To-do ist noch nicht abgehakt";
    return f.entwuerfe ? plural(f.entwuerfe, "Entwurf liegt vor", "Entwürfe liegen vor") : "noch kein Entwurf";
  };
  [[f => f.offene_aufgaben > 0, "Offen"], [f => !f.offene_aufgaben, "Erledigt"]].forEach(([test, label]) => {
    const items = fs.filter(test);
    if (!items.length) return;
    rows.push(h("div", { class: "group" }, label + " · " + items.length));
    items.forEach(f => rows.push(h("a", { class: "row" + (String(f.id) === r.id ? " active" : "") + (f.offene_aufgaben ? "" : " row-done"), href: href("faelle", f.id) },
      h("span", { class: "check" + (f.offene_aufgaben ? "" : " on") }),
      h("span", { class: "row-main" }, zeile(f.titel),
        unterzeile([h("span", { class: "row-num" }, fallNr(f.id)), " · ", stand(f)], f.sparte && SPARTEN[f.sparte] ? chip(SPARTEN[f.sparte][0], SPARTEN[f.sparte][1]) : null)))));
  });
  let detail = null;
  if (r.id && /^\d+$/.test(r.id)) {
    const f = await api("fall/" + r.id).catch(() => null);
    if (f) detail = fallDetail(f);
  }
  const list = fs.length ? rows : [emptyState("cases", "Noch kein To-do. Ein To-do entsteht aus einer Mail im Eingang, auf die jemand reagieren muss: Claude legt es an, wenn es dir eine Antwort vorbereitet, oder du mit dem Knopf „Antworten“ in der Mail.", h("a", { class: "btn primary", href: "#/eingang" }, icon("inbox"), "Zum Eingang"))];
  return col(topbar(detail ? ["Arbeitskorb", "To-dos", fallNr(r.id)] : ["Arbeitskorb", "To-dos"]), splitView(list, detail, "cases", "Wähle links ein To-do."));
}

/* Manche Rollen haben keine Person im Bestand, etwa „Begünstigt: gesetzliche Erben“. */
const personName = p => p.name || (String(p.rolle).includes(":") ? String(p.rolle).split(":")[1].trim() : "ohne Namen");

function kundeCard(k) {
  return h("a", { class: "card", href: panelHref("k", k.id), title: "Im Bestand ansehen" },
    h("div", { class: "card-kicker" }, icon("user", 13), "Kundin/Kunde · " + k.id),
    h("div", { class: "card-title" }, k.name),
    h("div", { class: "card-sub" }, [[k.ort, k.land].filter(Boolean).join(", "), k.email, k.status !== "aktiv" ? "Status: " + k.status : null].filter(Boolean).join(" · ")));
}

function vertragCard(v) {
  const beg = (v.personen || []).filter(p => /Begünstigt/.test(p.rolle));
  const andere = (v.personen || []).filter(p => !/Begünstigt/.test(p.rolle));
  const person = p => personName(p) + (p.anteil_pct != null ? " (" + p.anteil_pct + " %)" : "");
  return h("div", { class: "card" },
    h("div", { class: "card-kicker" }, icon("doc", 13), "Vertrag · " + v.vertrag_id),
    h("div", { class: "card-title" }, v.produkt, " ", chip(SPARTEN[v.sparte] ? SPARTEN[v.sparte][0] : v.sparte, SPARTEN[v.sparte] ? SPARTEN[v.sparte][1] : "")),
    kv([
      ["Tarifgeneration", h("span", {}, h("strong", {}, v.tarifgeneration_id), v.tarifgeneration ? " · " + v.tarifgeneration : "", " (" + v.markt + ")")],
      ["Versicherungssumme", geld(v.versicherungssumme, v.waehrung)],
      ["Beginn", fmtDateShort(v.beginn) + (v.ablauf ? " · Ablauf " + fmtDateShort(v.ablauf) : "")],
      ["Status", v.status],
      ["Versicherungsnehmer", kundeLink(v.versicherungsnehmer.id, v.versicherungsnehmer.name)],
      andere.length ? ["Weitere Personen", andere.map(p => p.rolle + ": " + person(p)).join(" · ")] : null,
      beg.length ? ["Begünstigte", beg.map(person).join(" · ")] : null,
      (v.bausteine || []).length ? ["Bausteine", h("span", { class: "chips" }, v.bausteine.map(b => chip(b.name + (b.seit ? " (seit " + b.seit.slice(0, 4) + ")" : "") + (b.bis ? ", beendet " + b.bis.slice(0, 4) : ""))))] : null,
    ]),
    h("div", { class: "card-links" },
      h("a", { href: panelHref("v", v.vertrag_id) }, icon("doc", 14), "Vertrag ansehen"),
      v.tarifblatt ? h("a", { href: href("tarifblatt", v.tarifblatt.dokument_id) }, icon("book", 14), "Tarifblatt " + v.tarifgeneration_id + " lesen") : null));
}

/* Leistungs- oder Schadenakte: die Fakten zum laufenden Fall (ab Drill 8) */
function akteCard(a) {
  const alt = a.bisherige_entscheidung;
  return h("div", { class: "akte" },
    h("div", { class: "akte-head" }, icon("folder"), h("strong", {}, (a.art === "leistung" ? "Leistungsakte " : "Schadenakte ") + a.id), h("span", { class: "right" }, chip(a.status, "solid-grey"))),
    h("div", { class: "akte-title" }, a.titel),
    h("p", {}, a.sachverhalt),
    kv([["Ereignis", fmtDateShort(a.ereignis_datum)], ["Gemeldet", fmtDateShort(a.gemeldet_am)], ["Betrag", geld(a.betrag, a.waehrung)], ["Zuständig", a.zustaendig]]),
    h("div", { class: "akte-label" }, "Unterlagen"),
    h("ul", { class: "akte-list" }, (a.unterlagen || []).map(u => h("li", { class: u.liegt_vor ? "ok" : "fehlt" }, u.name, h("span", { class: "faint" }, u.liegt_vor ? " · liegt vor seit " + fmtDateShort(u.seit) : " · fehlt")))),
    h("div", { class: "akte-label" }, "Verlauf"),
    h("ul", { class: "akte-verlauf" }, (a.verlauf || []).map(x => h("li", {}, h("span", { class: "faint mono" }, fmtDateShort(x.datum)), " ", h("strong", {}, x.wer + ": "), x.was))),
    alt ? h("div", { class: "akte-alt" }, h("div", { class: "akte-label", style: "margin-top: 0" }, "Bisherige Entscheidung"),
      h("div", {}, h("strong", {}, alt.ergebnis), " · " + alt.von + " · " + fmtDateShort(alt.datum)),
      h("div", {}, alt.begruendung), alt.hinweis ? h("div", { class: "muted" }, alt.hinweis) : null) : null,
    a.offen ? h("p", { class: "akte-offen" }, h("strong", {}, "Offen: "), a.offen) : null);
}

function bestandBlock(f) {
  if (!faehig("bestand")) return null;
  const b = f.bestand || {};
  const meta = f.zugeordnet_von ? "zugeordnet von " + wer(f.zugeordnet_von, true) + " · bitte selbst prüfen" : "noch nicht zugeordnet";
  const head = h("div", { class: "section-head" }, "Aus dem Bestand", h("span", { class: "meta" }, meta));
  if (!b.kunde) return h("div", { class: "section" }, head, h("p", { class: "muted" }, "Noch keine Kundin und kein Vertrag zugeordnet. Bitte Claude, im Bestand nachzuschlagen, wer hier schreibt und um welchen Vertrag es geht."));
  const akten = (b.vertrag && b.vertrag.akten) || [];
  return h("div", { class: "section" }, head,
    h("div", { class: "cards" }, kundeCard(b.kunde), b.vertrag ? vertragCard(b.vertrag) : h("div", { class: "card muted" }, "Noch kein Vertrag zugeordnet.")),
    akten.map(akteCard));
}

function entscheidungCard(d) {
  const st = ENTSCHEIDUNG_STATUS[d.status] || [d.status, "solid-grey"];
  return h("div", { class: "decision" + (d.status === "ersetzt" || d.status === "abgelehnt" ? " alt" : "") },
    h("div", { class: "decision-head" }, icon("shield"), h("strong", {}, "Leistungsentscheidung"),
      h("span", { class: "faint" }, "Fassung " + d.version + " · vorgelegt von " + wer(d.von, true)), h("span", { class: "right" }, chip(st[0], st[1]))),
    h("div", { class: "decision-main" }, h("div", { class: "decision-result" }, d.ergebnis_text), d.betrag != null ? h("div", { class: "decision-amount" }, geld(d.betrag, d.waehrung)) : null),
    kv([["Rechtsgrundlage", d.grundlage], ["Begründung", d.begruendung],
      d.status === "freigegeben" ? ["Freigabe", "von " + wer(d.freigabe_von, true) + " am " + fmtTime(d.freigabe_zeit)] : null,
      d.siegel ? ["Siegel", h("span", {}, h("span", { class: "mono" }, d.siegel.slice(0, 16) + "…"), " ",
        d.siegel_gueltig ? chip("passt zum Inhalt", "solid-green") : chip("passt nicht zum Inhalt", "solid-red"), " ", h("a", { href: href("beleg", d.id) }, "Beleg ansehen"))] : null,
      d.ablehnung ? ["Abgelehnt", d.ablehnung] : null]));
}

function fallDetail(f) {
  const m = f.nachricht;
  const typ = m ? m.typ : "";
  const offen = f.aufgaben.filter(a => a.status === "offen").length;
  const auto = new Set(f.protokoll.filter(e => e.art === "gesendet" && e.details && e.details.automatisch).map(e => e.details.entwurf_id));
  const d = f.entscheidung;
  const inEntwurf = d && f.entwuerfe.some(e => e.entscheidung_id === d.id);
  return h("div", { class: "detail" }, h("div", { class: "detail-grid" },
    h("div", { class: "thread" },
      h("h1", {}, f.titel),
      h("p", { class: "lead" }, "To-do " + fallNr(f.id), m ? [" · entstanden aus der ", h("a", { href: href("eingang", m.id) }, "Mail im Eingang")] : null),
      m ? messageBlock(m) : null,
      h("div", { class: "section" }, h("div", { class: "section-head" }, "Was zu tun ist", h("span", { class: "meta" }, offen ? "offen" : "erledigt")),
        f.aufgaben.map(a => h("div", { class: "task" + (a.status === "erledigt" ? " done" : "") }, h("span", { class: "check" + (a.status === "erledigt" ? " on" : "") }), h("span", { class: "task-title" }, a.titel)))),
      bestandBlock(f),
      d ? h("div", { class: "section" }, h("div", { class: "section-head" }, "Entscheidung", h("span", { class: "meta" }, "Claude legt vor, du gibst frei")),
        entscheidungCard(d),
        !inEntwurf && d.status === "vorgelegt" && f.entwuerfe.some(e => e.status === "freigegeben")
          ? h("p", { class: "muted small" }, "Diese Fassung ist neuer als die Entscheidung, die du freigegeben hast.") : null) : null,
      h("div", { class: "section" }, h("div", { class: "section-head" }, "Entwürfe", h("span", { class: "meta" }, "Claude bereitet vor, du entscheidest")),
        f.entwuerfe.length ? f.entwuerfe.map(e => draftBlock(Object.assign({ entscheidung: d && e.entscheidung_id === d.id ? d : null }, e), { auto: auto.has(e.id), sparte: f.sparte, typ: typ, kompakt: true }))
          : h("p", { class: "muted" }, "Noch kein Entwurf. Bitte Claude in der Claude-App, einen vorzubereiten.")),
      h("div", { class: "section" }, h("div", { class: "section-head" }, "Protokoll", h("span", { class: "meta" }, plural(f.protokoll.length, "Eintrag", "Einträge"))),
        f.protokoll.slice().reverse().map(eventRow))),
    h("aside", { class: "props" },
      h("div", { class: "prop-group", style: "margin-top: 0" }, "Eigenschaften"),
      prop("Status", h("span", { class: "chips" }, h("span", { class: "check" + (offen ? "" : " on") }), offen ? "Offen" : "Erledigt")),
      prop("Antwort", f.status === "gesendet" ? "gesendet" : (f.entwuerfe.length ? "Entwurf liegt vor" : "noch kein Entwurf")),
      faehig("freigabe") && typ !== "intern" ? prop("Sparte", sparteChip(f.sparte, typ)) : null,
      faehig("bestand") ? [prop("Kunde", kundeLink(f.kunde_id, f.bestand && f.bestand.kunde ? f.bestand.kunde.name : null)), prop("Vertrag", vertragLink(f.vertrag_id))] : null,
      prop("Erstellt", fmtTime(f.erstellt)),
      prop("Entwürfe", String(f.entwuerfe.length)))));
}

function eventRow(e) {
  const [who, cls] = AKTEURE[e.akteur] || [e.akteur, "system"];
  return h("div", { class: "event" }, h("span", { class: "pt " + cls }), h("span", {}, h("strong", {}, who), " · ", eventText(e)), h("span", { class: "when" }, fmtTime(e.zeit)));
}

/* Belege als anklickbare Marken (Kundin, Vertrag, Tarif, Akte, Nachricht) */
function belegChips(belege) {
  return (belege || []).map(b => {
    const ic = b.typ === "tarif" ? "book" : b.typ === "kunde" ? "user" : b.typ === "vertrag" ? "doc" : b.typ === "akte" ? "folder" : "clip";
    const content = [icon(ic, 13), b.ref, b.hinweis ? h("span", { class: "hint-text" }, "– " + b.hinweis) : null];
    if (b.typ === "kunde") return h("a", { href: panelHref("k", b.ref) }, content);
    if (b.typ === "vertrag") return h("a", { href: panelHref("v", b.ref) }, content);
    if (b.typ === "tarif") return h("a", { href: /^RW-/.test(b.ref) ? href("tarifblatt", b.ref) : href("tarife", null, { tg: b.ref }) }, content);
    if (b.typ === "nachricht") return h("a", { href: href("eingang", b.ref) }, content);
    return h("span", { class: "ev" }, content);
  });
}

/* Entwurf mit Kontrollband. Die Oberfläche zeigt nur den Status aus dem Programm; sie entwertet keine Freigabe und
   bricht keinen Termin von sich aus ab. */
function draftBlock(e, opts) {
  opts = opts || {};
  const sent = e.status === "gesendet";
  const sparte = opts.sparte !== undefined ? opts.sparte : e.sparte;
  const direkt = !faehig("freigabe") || opts.typ === "intern" || sparte === "haftpflicht";
  const an = h("input", { value: e.an, disabled: sent, "aria-label": "An" });
  const betreff = h("input", { value: e.betreff, disabled: sent, "aria-label": "Betreff" });
  const text = h("textarea", { disabled: sent, "aria-label": "Text" });
  text.value = e.text;
  const fit = () => { text.style.height = "auto"; text.style.height = Math.max(text.scrollHeight + 2, 200) + "px"; };
  const dirty = () => an.value !== e.an || betreff.value !== e.betreff || text.value !== e.text;
  const box = h("div", { class: "draft" });
  const mark = () => { if (dirty()) box.dataset.dirty = "1"; else delete box.dataset.dirty; };
  [an, betreff, text].forEach(el => el.addEventListener("input", mark));
  text.addEventListener("input", fit);
  requestAnimationFrame(fit);
  const speichern = async () => {
    const res = await api("entwurf/" + e.id, { an: an.value, betreff: betreff.value, text: text.value });
    delete box.dataset.dirty;
    return res;
  };
  const saveIfDirty = async () => { if (dirty()) await speichern(); };
  const act = async (fn, msg) => {
    try { const res = await fn(); delete box.dataset.dirty; toast(typeof msg === "function" ? msg(res) : msg); await render(true); } catch (x) { toast(x.message, true); }
  };

  const stufeChip = e.stufe ? chip(STUFEN[e.stufe] || e.stufe) : null;
  const band = (cls, ic, textNodes, ...right) => h("div", { class: "draft-notice " + cls }, icon(ic), h("span", {}, textNodes), h("span", { class: "right" }, right));
  let notice;
  if (sent) notice = band("sent", "check", opts.auto ? "Automatisch gesendet, nachdem das Eingriffsfenster abgelaufen war. Die Mail liegt im Postausgang; es ging nichts ins Netz."
    : e.entscheidung_id && e.stufe === "pflichtfreigabe" ? "Gesendet, zusammen mit dem versiegelten Entscheidungsbeleg. Die Mail liegt im Postausgang; es ging nichts ins Netz."
      : "Gesendet. Die Mail liegt im Postausgang; es ging nichts ins Netz.", stufeChip);
  else if (e.status === "geplant") notice = band("plan", "clock", "Eingeplant: geht automatisch am " + fmtTime(e.sende_am) + " raus (" + restzeit(e.sende_am) + "). Bis dahin kannst du ändern oder stoppen.", stufeChip);
  else if (e.status === "freigegeben") notice = band("sent", "check", "Entscheidung freigegeben" + (e.freigabe_zeit ? " am " + fmtTime(e.freigabe_zeit) : "") + (e.freigabe_von ? " von " + wer(e.freigabe_von, true) : "") + ". Den Text darfst du noch ändern, dann senden.", stufeChip);
  else if (e.status === "zur_freigabe") notice = band("warn", "shield", "Wartet auf deine Freigabe. Du gibst die Entscheidung frei, nicht den Text.", stufeChip);
  else if (!faehig("freigabe") || opts.typ === "intern") notice = band("", e.von === "claude" ? "bot" : "user", e.von === "claude" ? "Entwurf von Claude. Du prüfst, änderst und sendest. Claude kann nicht senden." : "Dein Entwurf.");
  else if (sparte === "leben") notice = band("", "bot", "Entwurf für Leben. Raus geht er erst, wenn du die Leistungsentscheidung dazu freigegeben hast.");
  else if (sparte === "haftpflicht") notice = band("", "bot", faehig("fenster") ? "Entwurf für Haftpflicht. Reicht Claude ihn ein, läuft das Eingriffsfenster; du kannst auch selbst senden."
    : "Entwurf für Haftpflicht. Du prüfst, änderst und sendest. Claude kann nicht senden.");
  else notice = band("warn", "alert", "Die Mail ist noch nicht einsortiert. Erst Leben oder Haftpflicht zuordnen, dann geht es weiter.");

  const reasons = (e.stufe_gruende || []).length && !sent && e.status !== "entwurf"
    ? h("div", { class: "draft-reasons" }, h("div", { class: "evidence-title" }, "Warum diese Kontrolle"), h("ul", {}, e.stufe_gruende.map(g => h("li", {}, g)))) : null;
  const hinweis = e.hinweis && !sent ? h("div", { class: "draft-note hinweis" }, icon("alert", 14), e.hinweis) : null;
  const abgelehnt = e.status === "entwurf" && e.ablehnung ? h("div", { class: "draft-note" }, "Abgelehnt: " + e.ablehnung) : null;
  const entscheidung = e.entscheidung && !opts.kompakt ? h("div", { class: "draft-decision" }, entscheidungCard(e.entscheidung)) : null;

  const ev = belegChips(e.belege);
  const evidence = h("div", { class: "evidence" }, h("div", { class: "evidence-title" }, "Belege"),
    ev.length ? ev : h("span", { class: "muted small" }, "Keine Belege angegeben. Aussagen ohne Beleg solltest du nicht senden."));

  /* Knöpfe */
  const save = h("button", { class: "btn", onclick: () => act(speichern, res => (res && res.termin_abgebrochen ? "Geändert. Der Termin ist abgebrochen; der neue Text braucht ein neues Fenster." : "Gespeichert.")) }, "Speichern");

  let armed = false;
  let timer = null;
  const cancel = h("button", { class: "btn ghost", style: "display:none" }, "Abbrechen");
  const send = h("button", { class: "btn primary" }, icon("send"), "Senden");
  const disarm = () => {
    armed = false; clearTimeout(timer);
    send.replaceChildren(icon("send"), "Senden"); send.classList.remove("danger"); send.classList.add("primary"); cancel.style.display = "none";
  };
  cancel.addEventListener("click", disarm);
  send.addEventListener("click", async () => {
    if (!armed) {
      armed = true; send.replaceChildren(icon("send"), "Wirklich senden?"); send.classList.remove("primary"); send.classList.add("danger"); cancel.style.display = "";
      timer = setTimeout(disarm, 7000);
      return;
    }
    try {
      await saveIfDirty(); // gesendet wird, was du siehst
      await api("senden/" + e.id, {});
      delete box.dataset.dirty;
      toast("Im Postausgang abgelegt.");
      await render(true);
    } catch (x) { disarm(); toast(x.message, true); }
  });

  const grund = h("input", { placeholder: "Begründung", "aria-label": "Begründung" });
  const rejectMsg = h("span", { class: "small muted" });
  const rejectGo = h("button", { class: "btn" }, "Ablehnen");
  const rejectBox = h("div", { class: "reject-row", hidden: true }, grund, rejectGo, rejectMsg);
  rejectGo.addEventListener("click", () => {
    if (!grund.value.trim()) { rejectMsg.textContent = "Bitte kurz begründen."; grund.focus(); return; }
    act(() => api("ablehnen/" + e.id, { grund: grund.value }), "Zurück an Claude.");
  });
  const rejectToggle = label => h("button", { class: "btn ghost", onclick: () => { rejectBox.hidden = !rejectBox.hidden; if (!rejectBox.hidden) grund.focus(); } }, label);
  const approve = h("button", { class: "btn primary", onclick: () => act(async () => { await saveIfDirty(); await api("freigeben/" + e.id, {}); }, "Entscheidung freigegeben und versiegelt.") }, icon("check"), "Entscheidung freigeben");
  const stop = h("button", { class: "btn", onclick: () => act(() => api("stoppen/" + e.id, {}), "Versand gestoppt. Der Entwurf liegt wieder bei dir.") }, icon("stop", 14), "Stoppen");

  let foot = null;
  if (!sent) {
    if (e.status === "zur_freigabe") foot = [h("span", { class: "hint" }, "Prüfe die Entscheidung gegen Akte und Tarifblatt."), rejectToggle("Ablehnen"), save, approve];
    else if (e.status === "freigegeben") foot = [h("span", { class: "hint" }, "Geht nur in den Ordner „postausgang“."), rejectToggle("Zurückziehen"), cancel, save, send];
    else if (e.status === "geplant") foot = [h("span", { class: "hint" }, "Wer hier ändert, bricht den Termin ab. Die Übungsuhr steht oben."), save, stop];
    else if (direkt) foot = [h("span", { class: "hint" }, "Gesendet wird nur in den Ordner „postausgang“."), cancel, save, send];
    else foot = [h("span", { class: "hint" }, sparte === "leben" ? "Ändern kannst du hier. Senden geht nach deiner Freigabe." : "Ändern kannst du hier."), save];
  }

  box.append(...[notice, hinweis, abgelehnt, reasons, entscheidung,
    h("div", { class: "field" }, h("label", {}, "An"), an),
    h("div", { class: "field" }, h("label", {}, "Betreff"), betreff),
    text, evidence,
    foot ? h("div", { class: "draft-foot" }, foot) : null,
    foot && (e.status === "zur_freigabe" || e.status === "freigegeben") ? rejectBox : null].filter(Boolean));
  return box;
}

/* ---------- Freigaben und Eingriffsfenster: Entwürfe mit ihrer Kontrolle ---------- */
function queueDetail(e) {
  return h("div", { class: "detail" }, h("div", { class: "detail-grid" },
    h("div", { class: "thread" },
      h("h1", {}, e.betreff),
      h("p", { class: "lead" }, fallNr(e.fall_id) + " · ", h("a", { href: href("faelle", e.fall_id) }, e.fall_titel)),
      draftBlock(e)),
    h("aside", { class: "props" },
      h("div", { class: "prop-group", style: "margin-top: 0" }, "Eigenschaften"),
      prop("Status", e.status === "zur_freigabe" ? "Wartet auf Freigabe" : e.status === "freigegeben" ? "Freigegeben" : "Eingeplant"),
      prop("Kontrolle", STUFEN[e.stufe] || "–"),
      prop("Sparte", e.sparte && SPARTEN[e.sparte] ? chip(SPARTEN[e.sparte][0], SPARTEN[e.sparte][1]) : "–"),
      prop("To-do", h("a", { href: href("faelle", e.fall_id) }, "To-do " + fallNr(e.fall_id))),
      e.status === "geplant" ? [prop("Versand", fmtTime(e.sende_am)), prop("Restzeit", restzeit(e.sende_am))] : null,
      e.freigabe_zeit && e.status === "freigegeben" ? prop("Freigabe", fmtTime(e.freigabe_zeit)) : null,
      h("div", { class: "prop-group" }, "Zum Prüfen"),
      prop("Kunde", kundeLink(e.kunde_id, e.kunde_name)),
      prop("Vertrag", vertragLink(e.vertrag_id)),
      h("p", { class: "small muted", style: "margin: 8px 0 0" }, "Im Vertrag findest du Tarifblatt und Akte."))));
}

async function viewQueue(r, kind) {
  const es = await api("entwuerfe");
  const frei = kind === "freigaben";
  const items = es.filter(e => (frei ? e.status === "zur_freigabe" || e.status === "freigegeben" : e.status === "geplant"));
  if (!frei) items.sort((a, b) => String(a.sende_am).localeCompare(String(b.sende_am)));
  const row = e => h("a", { class: "row" + (String(e.id) === r.id ? " active" : ""), href: href(kind, e.id) },
    h("span", { class: "status-icon " + (e.status === "zur_freigabe" ? "review" : e.status === "freigegeben" ? "done" : "scheduled") }),
    h("span", { class: "row-main" }, zeile(e.betreff, frei ? null : h("span", { class: "countdown" }, restzeit(e.sende_am))),
      unterzeile([h("span", { class: "row-num" }, fallNr(e.fall_id)), " · an " + (e.kunde_name || e.an) + (e.entscheidung ? " · " + e.entscheidung.ergebnis_text : "")])));
  const rows = [];
  if (frei) {
    [["zur_freigabe", "Wartet auf Freigabe"], ["freigegeben", "Freigegeben, noch nicht gesendet"]].forEach(([st, label]) => {
      const g = items.filter(e => e.status === st);
      if (g.length) { rows.push(h("div", { class: "group" }, label)); g.forEach(e => rows.push(row(e))); }
    });
  } else if (items.length) {
    rows.push(h("div", { class: "list-hint" }, "Diese Antworten gehen von selbst raus, wenn ihr Fenster abläuft. Du kannst jede lesen, ändern oder stoppen."));
    rows.push(h("div", { class: "group" }, "Eingeplant")); items.forEach(e => rows.push(row(e)));
  }
  const sel = items.find(e => String(e.id) === r.id);
  const label = frei ? "Freigaben" : "Eingriffsfenster";
  const list = items.length ? rows : [emptyState(frei ? "shield" : "clock", frei ? "Nichts wartet auf deine Freigabe. Entscheidungen für Leben erscheinen hier, sobald Claude sie einreicht."
    : "Nichts eingeplant. Antworten für Haftpflicht erscheinen hier, sobald Claude sie einreicht.")];
  return col(topbar(sel ? ["Arbeitskorb", label, fallNr(sel.fall_id)] : ["Arbeitskorb", label]),
    splitView(list, sel ? queueDetail(sel) : null, frei ? "shield" : "clock", frei ? "Wähle links eine Entscheidung zur Freigabe." : "Wähle links eine eingeplante Antwort."));
}

async function viewPostausgang(r) {
  const ps = await api("postausgang");
  const rows = ps.map(p => h("a", { class: "row" + (String(p.id) === r.id ? " active" : ""), href: href("postausgang", p.id) },
    h("span", { class: "status-icon done" }),
    h("span", { class: "row-main" }, zeile(p.betreff, h("span", { class: "row-time" }, hhmm(p.gesendet))), unterzeile("an " + p.an))));
  const sel = ps.find(p => String(p.id) === r.id);
  const detail = sel ? h("div", { class: "detail" }, h("div", { class: "thread" },
    h("h1", {}, sel.betreff),
    h("div", { class: "chips", style: "margin: 10px 0 24px" }, chip("Gesendet", "solid-green"), chip(fmtTime(sel.gesendet)),
      sel.fall_id ? h("a", { class: "chip", href: href("faelle", sel.fall_id) }, "To-do " + fallNr(sel.fall_id)) : null),
    sel.beleg_datei && sel.entscheidung_id ? h("div", { class: "attachments", style: "margin: 0 0 18px" }, h("span", { class: "muted small", style: "align-self: center" }, "Anlage:"),
      h("a", { class: "attach", href: href("beleg", sel.entscheidung_id) }, icon("shield", 14), "Versiegelter Entscheidungsbeleg")) : null,
    h("div", { class: "message" }, h("div", { class: "avatar" }, initials(sel.an)),
      h("div", { class: "message-body" }, h("div", { class: "message-head" }, h("span", {}, "An ", h("strong", {}, sel.an))), mailText(sel.text))),
    sel.datei ? h("p", { class: "muted small", style: "margin-top: 28px" }, "Gespeichert als " + sel.datei + (sel.beleg_datei ? " (mit Beleg " + sel.beleg_datei + ")" : "") + " im Ordner „postausgang“.") : null)) : null;
  const list = ps.length ? rows : [emptyState("send", "Noch nichts gesendet. Gesendete Mails erscheinen hier und als Datei im Ordner „postausgang“.")];
  return col(topbar(["Arbeitskorb", "Postausgang"]), splitView(list, detail, "send", "Wähle links eine gesendete Mail."));
}

/* ---------- Entscheidungsbeleg: das versiegelte Blatt, das mit der Antwort mitgeht ---------- */
async function viewBeleg(r) {
  const d = r.id && /^\d+$/.test(r.id) ? await api("entscheidung/" + r.id).catch(() => null) : null;
  if (!d) return col(topbar(["Arbeitskorb", "Freigaben", "Beleg"]), emptyState("shield", "Diesen Beleg gibt es nicht."));
  const v = d.vertrag;
  const body = d.siegel ? h("div", { class: "paper beleg" },
    h("div", { class: "paper-head" }, h("span", {}, "Pfefferminzia · Entscheidungsbeleg"), h("span", {}, "Übungsbeleg, alle Angaben erfunden")),
    h("div", { class: "reading" },
      h("h1", {}, d.ergebnis_text),
      d.betrag != null ? h("p", { class: "beleg-betrag" }, geld(d.betrag, d.waehrung)) : null,
      kv([["To-do", d.fall ? fallNr(d.fall.id) + " · " + d.fall.titel : "–"],
        ["Vertrag", v ? v.vertrag_id + " · " + v.produkt + " · Tarifgeneration " + v.tarifgeneration_id : "nicht zugeordnet"],
        ["Fassung", String(d.version)], ["Rechtsgrundlage", d.grundlage], ["Begründung", d.begruendung],
        ["Vorgelegt von", wer(d.von, true)], ["Freigegeben von", wer(d.freigabe_von, true) + " am " + fmtTime(d.freigabe_zeit)]]),
      h("div", { class: "siegel " + (d.siegel_gueltig ? "ok" : "bruch") }, icon("shield", 20),
        h("div", {}, h("strong", {}, d.siegel_gueltig ? "Siegel passt zum Inhalt" : "Siegel passt nicht mehr zum Inhalt"),
          h("div", { class: "mono small" }, d.siegel),
          h("div", { class: "small" }, "Das Siegel ist eine Prüfsumme über Ergebnis, Betrag, Rechtsgrundlage, Begründung und Freigabe. Ändert sich ein Zeichen, passt es nicht mehr."))),
      d.status !== "freigegeben" ? h("p", { class: "muted" }, "Stand: " + (ENTSCHEIDUNG_STATUS[d.status] || [d.status])[0] + ".") : null))
    : emptyState("shield", "Zu dieser Entscheidung gibt es noch keinen Beleg: Sie ist nicht freigegeben.");
  return col(topbar(["Arbeitskorb", "Freigaben", "Beleg zu To-do " + (d.fall ? fallNr(d.fall.id) : "")], d.fall ? h("a", { class: "btn", href: href("faelle", d.fall.id) }, icon("cases"), "To-do öffnen") : null),
    h("div", { class: "page" }, h("div", { class: "page-inner" }, body)));
}

/* ---------- Bestand (von Tag 1): Kundinnen, Verträge, Tarife ---------- */
async function viewBestand(r) {
  const info = await api("bestand");
  const tbody = h("tbody", {});
  const count = h("span", { class: "muted small" });
  let lauf = 0;
  const load = async q => {
    const meins = ++lauf;
    let d;
    try { d = await api("kunden?suche=" + encodeURIComponent(q) + "&limit=60"); } catch (e) { toast(e.message, true); return; }
    if (meins !== lauf) return; // eine neuere Suche läuft schon
    count.textContent = (q ? plural(d.gesamt, "Treffer", "Treffer") : d.gesamt + " Kundinnen und Kunden") + (d.gesamt > d.treffer.length ? " · die ersten " + d.treffer.length : "");
    tbody.replaceChildren(...(d.treffer.length ? d.treffer.map(k => h("tr", { class: "click", onclick: () => { location.hash = panelHref("k", k.id); } },
      h("td", { class: "faint mono" }, k.id), h("td", {}, k.name), h("td", { class: "muted opt" }, k.typ), h("td", {}, [k.ort, k.land].filter(Boolean).join(", ")),
      h("td", { class: "mono" }, String(k.vertraege)), h("td", { class: "muted opt" }, k.email || "–"),
      h("td", {}, k.status === "aktiv" ? h("span", { class: "muted" }, "aktiv") : chip(k.status, "solid-orange"))))
      : [h("tr", {}, h("td", { colspan: 7, class: "muted" }, "Nichts gefunden. Suche nach Name, Kundennummer, E-Mail, Ort oder Vertragsnummer."))]));
  };
  const input = h("input", { placeholder: "Name, Kundennummer, E-Mail, Ort oder Vertragsnummer …", "aria-label": "Im Bestand suchen", value: r.q.suche || "" });
  let t = null;
  input.addEventListener("input", () => { clearTimeout(t); t = setTimeout(() => load(input.value.trim()), 180); });
  await load(r.q.suche || "");
  return col(topbar(["Wissen", "Bestand"]), h("div", { class: "page" }, h("div", { class: "page-inner" },
    h("h1", {}, "Bestand"),
    h("p", { class: "lead" }, "Die Kundinnen, Kunden und Verträge von Tag 1, Stand " + fmtDate(info.stichtag) + ". Claude schlägt hier nach, ändern kann hier niemand."),
    h("div", { class: "facts" }, fact("Kundinnen und Kunden", String(info.kunden)), fact("Verträge", String(info.vertraege)), fact("Tarifblätter", String(info.tarifblaetter), h("a", { href: "#/tarife" }, "Tarife ansehen")),
      fact("Quelle", "Tag 1", "Ordner " + info.ordner)),
    h("div", { class: "toolbar" }, h("label", { class: "search wide" }, icon("search", 15), input), count),
    h("div", { class: "table-wrap" }, h("table", {}, h("thead", {}, h("tr", {}, ["Nummer", "Name", "Art", "Ort", "Verträge", "E-Mail", "Status"].map(x => h("th", { class: x === "Art" || x === "E-Mail" ? "opt" : null }, x)))), tbody)))));
}

async function viewTarife(r) {
  const d = await api("tarife");
  const markiert = r.q.tg || "";
  const rows = d.tarifgenerationen.map(t => h("tr", { class: t.id === markiert ? "marked" : "" },
    h("td", { class: "mono" }, h("strong", {}, t.id)), h("td", {}, t.bezeichnung),
    h("td", {}, chip(SPARTEN[t.sparte] ? SPARTEN[t.sparte][0] : t.sparte, SPARTEN[t.sparte] ? SPARTEN[t.sparte][1] : "")),
    h("td", { class: "muted mono" }, fmtDateShort(t.gueltig_ab) + " – " + (t.gueltig_bis ? fmtDateShort(t.gueltig_bis) : "heute")),
    h("td", {}, h("span", { class: "chips" }, t.tarifblaetter.length ? t.tarifblaetter.map(b => h("a", { class: "chip", href: href("tarifblatt", b.dokument_id) }, "Tarifblatt " + b.markt))
      : h("span", { class: "faint" }, "kein Tarifblatt")))));
  return col(topbar(["Wissen", "Tarife"]), h("div", { class: "page" }, h("div", { class: "page-inner" },
    h("h1", {}, "Tarife"),
    h("p", { class: "lead" }, "Jeder Vertrag gehört zu einer Tarifgeneration. Was für einen Vertrag gilt, steht im Tarifblatt seiner Generation, nicht im neuesten."),
    tabelle(["Tarifgeneration", "Bezeichnung", "Sparte", "Neugeschäft", "Tarifblätter"], rows))));
}

async function viewTarifblatt(r) {
  const t = r.id ? await api("tarifblatt/" + encodeURIComponent(r.id)).catch(() => null) : null;
  if (!t) return col(topbar(["Wissen", "Tarife", "Tarifblatt"]), emptyState("book", "Dieses Tarifblatt gibt es nicht.", h("a", { class: "btn", href: "#/tarife" }, "Zu den Tarifen")));
  return col(topbar(["Wissen", "Tarife", t.dokument_id], h("a", { class: "btn", href: href("tarife", null, { tg: t.tarifgeneration }) }, icon("list"), "Alle Tarife")),
    h("div", { class: "page" }, h("div", { class: "page-inner" },
      h("div", { class: "paper" },
        h("div", { class: "paper-mark" }, "ÜBUNG"),
        h("div", { class: "paper-head" }, h("span", {}, "Pfefferminzia · Tarifgeneration " + t.tarifgeneration + " · " + t.markt), h("span", {}, "erfunden für den Workshop")),
        markdown(t.text || "")))));
}

/* ---------- Protokoll ---------- */
async function viewProtokoll() {
  const es = await api("protokoll");
  const body = es.length
    ? tabelle(["Zeit", "Wer", "Was", "To-do"], es.map(e => {
      const [who, cls] = AKTEURE[e.akteur] || [e.akteur, "system"];
      return h("tr", {}, h("td", { class: "muted mono", style: "white-space:nowrap" }, fmtKurz(e.zeit)),
        h("td", {}, h("span", { class: "event", style: "padding:0" }, h("span", { class: "pt " + cls }), h("strong", {}, who))),
        h("td", {}, eventText(e)),
        h("td", {}, e.fall_id ? h("a", { href: href("faelle", e.fall_id) }, fallNr(e.fall_id)) : h("span", { class: "faint" }, "–")));
    }))
    : emptyState("list", "Noch nichts protokolliert. Jeder Schritt von dir und von Claude erscheint hier.");
  return col(topbar(["Nachweis", "Protokoll"]), h("div", { class: "page" }, h("div", { class: "page-inner" },
    h("h1", {}, "Protokoll"), h("p", { class: "lead" }, "Was Claude vorbereitet hat und was du entschieden hast, mit Zeit und Urheber."), body)));
}

/* ---------- Vorstand: Präsentation aus vorstand.md, Zahlen nur aus dem Protokoll ---------- */
const BERICHT_TITEL = { eingang: "Eingang", sortierung: "Sortierung", entwuerfe: "Entwürfe", versand: "Versand", kontrolle: "Kontrolle" };
const humanize = k => { const t = String(k).replace(/_/g, " "); return t.charAt(0).toUpperCase() + t.slice(1); };
function berichtWert(v) {
  if (v === null || v === undefined) return "–";
  if (typeof v === "boolean") return v ? "ja" : "nein";
  if (/^\d{4}-\d{2}-\d{2}T/.test(String(v))) return fmtTime(String(v));
  if (/^\d{4}-\d{2}-\d{2}$/.test(String(v))) return fmtDateShort(String(v));
  return String(v).replace(/^(-?\d+)\.(\d+)$/, "$1,$2");
}
/* Zerlegt vorstand.md in Folien (getrennt durch ---) und setzt gezählte Zahlen für {{bereich.name}} ein. */
function folienAus(text, zahlen) {
  const unbekannt = [];
  const fuellen = s => s.replace(/\{\{\s*([\w.]+)\s*\}\}/g, (m, key) => {
    const v = key.split(".").reduce((o, k) => (o && typeof o === "object" ? o[k] : undefined), zahlen);
    if (v === undefined || v === null || typeof v === "object") { unbekannt.push(key); return "⚠ " + key; }
    return berichtWert(v);
  });
  const teile = String(text || "").replace(/\r/g, "").split(/\n\s*-{3,}\s*\n/).map(t => t.trim()).filter(Boolean);
  return { folien: teile.map(fuellen), unbekannt: [...new Set(unbekannt)] };
}
function folieEl(md, i, n) {
  const body = markdown(md);
  body.className = "slide-body";
  body.querySelectorAll("ul").forEach(ul => { // Liste, in der jede Zeile fett beginnt: Kennzahl-Kacheln
    const lis = [...ul.children];
    if (lis.length && lis.length <= 4 && lis.every(li => li.firstChild && li.firstChild.nodeName === "STRONG")) ul.classList.add("tiles");
  });
  const titel = i === 0;
  return h("section", { class: "slide" + (titel ? " title" : "") },
    h("img", { class: "slide-logo", src: titel ? "logo-hell.svg" : "logo.svg", alt: "" }),
    body,
    h("div", { class: "slide-foot" }, h("span", {}, "Pfefferminzia · Probelauf mit erfundenen Daten"), h("span", {}, (i + 1) + " / " + n)));
}

let buehne = null; // { folien, i }
function praesentieren(folien, start) {
  schliessePraesentation();
  buehne = { folien, i: start || 0 };
  const stage = h("div", { class: "present-stage" });
  const zeigen = () => { stage.replaceChildren(folieEl(buehne.folien[buehne.i], buehne.i, buehne.folien.length)); };
  buehne.weiter = d => { buehne.i = Math.max(0, Math.min(buehne.folien.length - 1, buehne.i + d)); zeigen(); };
  zeigen();
  document.body.append(h("div", { class: "present", role: "dialog", "aria-label": "Präsentation" },
    h("button", { class: "present-nav left", title: "Zurück (←)", onclick: () => buehne.weiter(-1) }, "‹"),
    stage,
    h("button", { class: "present-nav right", title: "Weiter (→)", onclick: () => buehne.weiter(1) }, "›"),
    h("button", { class: "present-close", title: "Schließen (Esc)", onclick: schliessePraesentation }, icon("close", 18))));
}
function schliessePraesentation() { document.querySelectorAll(".present").forEach(n => n.remove()); buehne = null; }

async function viewVorstand(r) {
  const d = await api("vorstand");
  const z = d.zahlen || {};
  const { folien, unbekannt } = folienAus(d.text, z);
  const zahlen = Object.keys(z).filter(k => k !== "stand" && k !== "grenze").map(k => {
    const v = z[k];
    const entries = v !== null && typeof v === "object" ? Object.entries(v).map(([ek, ev]) => [k + "." + ek, ek, ev]) : [[k, k, v]];
    return h("div", { class: "section" }, h("div", { class: "section-head" }, BERICHT_TITEL[k] || humanize(k)),
      h("div", { class: "facts compact" }, entries.map(([pfad, ek, ev]) => h("div", { class: "fact" }, h("div", { class: "fact-label" }, humanize(ek)),
        h("div", { class: "fact-value" }, typeof ev === "object" && ev !== null ? JSON.stringify(ev) : berichtWert(ev)), h("div", { class: "fact-sub mono" }, "{{" + pfad + "}}")))));
  });
  const start = Math.max(0, Math.min(folien.length - 1, (parseInt(r.q.folie, 10) || 1) - 1));
  const deck = folien.length
    ? h("div", { class: "deck" }, folien.map((f, i) => h("button", { class: "deck-item", title: "Ab hier präsentieren", onclick: () => praesentieren(folien, i) }, folieEl(f, i, folien.length))))
    : emptyState("chart", "Noch keine Präsentation. Bitte Claude, mit dir eine vorzubereiten; sie steht dann hier.");
  return col(topbar(["Nachweis", "Vorstand"], folien.length ? h("button", { class: "btn primary", onclick: () => praesentieren(folien, start) }, icon("play", 14), "Präsentieren") : null),
    h("div", { class: "page" }, h("div", { class: "page-inner wide" },
      h("h1", {}, "Präsentation für den Vorstand"),
      h("p", { class: "lead" }, plural(folien.length, "Folie", "Folien") + ". Zahlen kommen nur aus dem, was das System gezählt hat" + (z.stand ? ", Stand " + fmtTime(z.stand) : "") + "."),
      unbekannt.length ? h("div", { class: "warnbox" }, icon("alert"), h("span", {}, "Diese Zahlen gibt es nicht: " + unbekannt.join(", ") + ". In die Präsentation gehören nur gezählte Zahlen aus der Liste unten.")) : null,
      deck,
      h("div", { class: "section" }, h("div", { class: "section-head" }, "Gezählte Zahlen", h("span", { class: "meta" }, "so heißen sie in der Präsentation")), zahlen),
      z.grenze ? h("p", { class: "muted small", style: "margin-top: 32px" }, z.grenze) : null)));
}

const VIEWS = {
  eingang: viewEingang, faelle: viewFaelle, freigaben: r => viewQueue(r, "freigaben"), fenster: r => viewQueue(r, "fenster"), postausgang: viewPostausgang,
  beleg: viewBeleg, bestand: viewBestand, tarife: viewTarife, tarifblatt: viewTarifblatt, protokoll: viewProtokoll, vorstand: viewVorstand,
};
/* Was erst mit einem späteren Drill dazukommt: [Fähigkeit, Drill, Bereich, Titel, Symbol] */
const GATE = {
  bestand: ["bestand", 7, "Wissen", "Bestand", "users"], tarife: ["bestand", 7, "Wissen", "Tarife", "book"], tarifblatt: ["bestand", 7, "Wissen", "Tarife", "book"],
  freigaben: ["freigabe", 8, "Arbeitskorb", "Freigaben", "shield"], beleg: ["freigabe", 8, "Arbeitskorb", "Freigaben", "shield"],
  fenster: ["fenster", 9, "Arbeitskorb", "Eingriffsfenster", "clock"], vorstand: ["vorstand", 9, "Nachweis", "Vorstand", "chart"],
};

/* ---------- Seitenpanel (Kundin/Kunde, Vertrag) ---------- */
async function renderPanel(r) {
  document.querySelectorAll(".scrim:not(.dlg):not(.pal), .panel").forEach(n => n.remove());
  if (!r.q.k && !r.q.v) return;
  let panel;
  try { panel = r.q.v ? await contractPanel(r.q.v) : await customerPanel(r.q.k); }
  catch (e) { toast(e.message, true); return; }
  document.body.append(h("div", { class: "scrim", onclick: closePanel }), panel);
}

function panelShell(idText, ...body) {
  return h("aside", { class: "panel", role: "dialog", "aria-modal": "true" },
    h("div", { class: "panel-head" }, h("span", { class: "faint mono" }, idText), h("div", { class: "spacer" }),
      h("button", { class: "icon-btn", title: "Schließen (Esc)", onclick: closePanel }, icon("close"))),
    h("div", { class: "panel-body" }, body));
}

async function customerPanel(id) {
  const k = await api("kunde/" + encodeURIComponent(id));
  return panelShell(k.id,
    h("h2", {}, k.name),
    h("div", { class: "chips", style: "margin-top: 8px" }, chip(k.typ), k.land ? chip(k.land) : null, k.segment ? chip(k.segment) : null, k.status !== "aktiv" ? chip(k.status, "solid-orange") : null),
    kv([
      k.anrede ? ["Anrede", k.anrede] : null, k.geburtsdatum ? ["Geboren", fmtDate(k.geburtsdatum)] : null,
      ["Adresse", k.adresse || "–"], ["E-Mail", k.email || "keine hinterlegt"], ["Telefon", k.telefon || "–"],
      k.sprache ? ["Sprache", String(k.sprache).toUpperCase()] : null, k.kunde_seit ? ["Kunde seit", fmtDate(k.kunde_seit)] : null,
    ]),
    h("div", { class: "section" }, h("div", { class: "section-head" }, "Verträge", h("span", { class: "meta" }, plural(k.vertraege.length, "Vertrag", "Verträge"))),
      k.vertraege.length ? tabelle(["Vertrag", "Produkt", "Tarifgeneration", "Rolle", "Status"], k.vertraege.map(v => h("tr", { class: "click", onclick: () => { location.hash = panelHref("v", v.vertrag_id); } },
        h("td", { class: "mono" }, h("a", { href: panelHref("v", v.vertrag_id) }, v.vertrag_id)), h("td", {}, v.produkt, h("div", { class: "faint small" }, (SPARTEN[v.sparte] || [v.sparte])[0])),
        h("td", { class: "mono" }, v.tarifgeneration_id), h("td", { class: "muted" }, v.rolle), h("td", { class: "muted" }, v.status))))
        : h("p", { class: "muted" }, "Keine Verträge.")),
    (k.todos || []).length ? h("div", { class: "section" }, h("div", { class: "section-head" }, "To-dos zu dieser Person"),
      k.todos.map(t => h("div", { class: "task" }, h("a", { href: href("faelle", t.id) }, "To-do " + fallNr(t.id) + " · " + t.titel)))) : null);
}

async function contractPanel(id) {
  const v = await api("vertrag/" + encodeURIComponent(id));
  const frueher = v.fruehere_schaeden || [];
  return panelShell(v.vertrag_id,
    h("h2", {}, v.produkt),
    h("div", { class: "chips", style: "margin-top: 8px" }, chip(SPARTEN[v.sparte] ? SPARTEN[v.sparte][0] : v.sparte, SPARTEN[v.sparte] ? SPARTEN[v.sparte][1] : ""), chip(v.markt), v.status === "aktiv" ? chip("aktiv", "solid-green") : chip(v.status, "solid-orange")),
    kv([
      ["Versicherungsnehmer", kundeLink(v.versicherungsnehmer.id, v.versicherungsnehmer.name)],
      ["Tarifgeneration", h("span", {}, h("strong", {}, v.tarifgeneration_id), v.tarifgeneration ? " · " + v.tarifgeneration : "")],
      ["Tarifblatt", v.tarifblatt ? h("a", { href: href("tarifblatt", v.tarifblatt.dokument_id) }, v.tarifblatt.titel + " (" + v.markt + ") lesen") : "keins hinterlegt"],
      ["Versicherungssumme", geld(v.versicherungssumme, v.waehrung)],
      ["Beginn", fmtDate(v.beginn)], v.ablauf ? ["Ablauf", fmtDate(v.ablauf)] : null,
      v.jahrespraemie != null ? ["Jahresprämie", geld(v.jahrespraemie, v.waehrung) + (v.zahlungsweise ? " · " + v.zahlungsweise : "")] : null,
      v.selbstbehalt != null ? ["Selbstbehalt", geld(v.selbstbehalt, v.waehrung)] : null,
    ]),
    (v.personen || []).length ? h("div", { class: "section" }, h("div", { class: "section-head" }, "Personen im Vertrag"),
      tabelle(["Rolle", "Person", "Anteil"], v.personen.map(p => h("tr", {}, h("td", {}, String(p.rolle).split(":")[0]),
        h("td", {}, p.partner_id ? kundeLink(p.partner_id, p.name) : h("span", { class: "muted" }, personName(p))), h("td", { class: "mono" }, p.anteil_pct != null ? p.anteil_pct + " %" : "–"))))) : null,
    (v.bausteine || []).length ? h("div", { class: "section" }, h("div", { class: "section-head" }, "Bausteine"),
      tabelle(["Baustein", "Seit", "Bis"], v.bausteine.map(b => h("tr", {}, h("td", {}, b.name, h("div", { class: "faint small mono" }, b.kuerzel)),
        h("td", { class: "mono" }, fmtDateShort(b.seit)), h("td", { class: "mono" }, b.bis ? fmtDateShort(b.bis) : "läuft"))))) : null,
    (v.akten || []).length ? h("div", { class: "section" }, h("div", { class: "section-head" }, "Laufende Akte"), v.akten.map(akteCard)) : null,
    frueher.length ? h("div", { class: "section" }, h("div", { class: "section-head" }, "Frühere Schäden", h("span", { class: "meta" }, "aus dem Bestand von Tag 1")),
      tabelle(["Schaden", "Datum", "Was", "Ergebnis"], frueher.map(s => h("tr", {}, h("td", { class: "mono faint" }, s.id), h("td", { class: "mono" }, fmtDateShort(s.datum)),
        h("td", {}, s.beschreibung), h("td", { class: "muted" }, [s.ergebnis, s.bezahlt != null ? geld(s.bezahlt, s.waehrung) : null].filter(Boolean).join(" · ")))))) : null);
}

/* ---------- Postfach-Dialog ---------- */
function closeDialog() { document.querySelectorAll(".scrim.dlg, .dialog").forEach(n => n.remove()); }
function openPostfach() {
  closeDialog();
  const next = S && S.naechste_welle;
  const zusatz = ((S && S.zusatzrunden) || []).filter(z => z.verfuegbar && !z.abgerufen);
  const err = h("div", { class: "err" });
  const abrufen = async welle => {
    try {
      const res = await api("welle", { welle });
      closeDialog();
      toast(plural(res.neue_nachrichten, "neue Mail", "neue Mails") + " im Eingang." + (res.vorsortiert ? " " + res.vorsortiert + " davon hat die Regel einsortiert." : ""));
      go("eingang");
      await render(true);
    } catch (e) { err.textContent = e.message; }
  };
  const teile = [h("h2", {}, "Postfach abrufen")];
  if (next) {
    teile.push(h("p", {}, "Die nächsten Mails gehören zu Drill " + (next + 5) + ". Ruf sie ab, sobald ihr dort seid."),
      h("div", { class: "actions", style: "justify-content: flex-start; margin-top: 0" }, h("button", { class: "btn primary", onclick: () => abrufen(next) }, icon("sync"), "Mails für Drill " + (next + 5) + " abrufen")));
  } else {
    teile.push(h("p", {}, "Alle Mails der Drills sind abgerufen."));
  }
  if (zusatz.length) {
    teile.push(h("div", { class: "dialog-label" }, "Zusatzmails für gemeinsame Runden"),
      h("p", { class: "small" }, "Nur abrufen, wenn die Runde ausgerufen wird."),
      zusatz.map(z => h("div", { class: "dialog-row" }, h("span", {}, z.titel, h("span", { class: "faint" }, " · " + plural(z.mails, "Mail", "Mails"))),
        h("button", { class: "btn", onclick: () => abrufen(z.welle) }, "Abrufen"))));
  }
  teile.push(err, h("div", { class: "actions" }, h("button", { class: "btn ghost", onclick: closeDialog }, "Schließen")));
  document.body.append(h("div", { class: "scrim dlg", style: "z-index:40", onclick: closeDialog }), h("div", { class: "dialog" }, teile));
}

/* ---------- Befehlspalette (⌘K / Strg+K) ---------- */
function closePalette() { document.querySelectorAll(".scrim.pal, .palette").forEach(n => n.remove()); }
async function openPalette() {
  closePalette();
  const fs = await api("faelle");
  const fest = [
    ["Eingang", "Ansicht", () => go("eingang")], ["To-dos", "Ansicht", () => go("faelle")],
    faehig("freigabe") ? ["Freigaben", "Ansicht", () => go("freigaben")] : null, faehig("fenster") ? ["Eingriffsfenster", "Ansicht", () => go("fenster")] : null,
    ["Postausgang", "Ansicht", () => go("postausgang")],
    faehig("bestand") ? ["Bestand", "Ansicht", () => go("bestand")] : null, faehig("bestand") ? ["Tarife", "Ansicht", () => go("tarife")] : null,
    ["Protokoll", "Ansicht", () => go("protokoll")], faehig("vorstand") ? ["Vorstand", "Ansicht", () => go("vorstand")] : null,
    ["Postfach abrufen", "Aktion", openPostfach],
  ].filter(Boolean).concat(fs.map(f => ["To-do " + fallNr(f.id) + " · " + f.titel, "To-do", () => go("faelle", f.id)]));
  const input = h("input", { placeholder: "Springen zu …", "aria-label": "Suchen" });
  const ul = h("ul", {});
  let sel = 0;
  let shown = [];
  const draw = () => {
    const q = input.value.trim();
    const ql = q.toLowerCase();
    shown = fest.filter(i => !ql || i[0].toLowerCase().includes(ql)).slice(0, 40);
    if (q && faehig("bestand")) shown.push(["Im Bestand suchen: „" + q + "“", "Bestand", () => go("bestand", null, { suche: q })]);
    sel = Math.min(sel, Math.max(shown.length - 1, 0));
    ul.replaceChildren(...(shown.length ? shown.map((i, n) => h("li", { class: n === sel ? "sel" : "", onclick: () => { closePalette(); i[2](); } }, i[0], h("span", { class: "kind" }, i[1]))) : [h("li", { class: "none" }, "Nichts gefunden.")]));
  };
  input.addEventListener("input", () => { sel = 0; draw(); });
  input.addEventListener("keydown", ev => {
    if (ev.key === "ArrowDown") { sel = Math.min(sel + 1, shown.length - 1); draw(); ev.preventDefault(); }
    else if (ev.key === "ArrowUp") { sel = Math.max(sel - 1, 0); draw(); ev.preventDefault(); }
    else if (ev.key === "Enter" && shown[sel]) { closePalette(); shown[sel][2](); }
  });
  draw();
  document.body.append(h("div", { class: "scrim pal", style: "z-index:40", onclick: closePalette }), h("div", { class: "palette" }, input, ul));
  input.focus();
}

/* ---------- Start ---------- */
let lastKey = null;
let lastStand = null;
let rendering = Promise.resolve();
function render(force) {
  rendering = rendering.then(() => doRender(force)).catch(e => toast((e && e.message) || String(e), true));
  return rendering;
}
async function doRender(force) {
  const r = parseRoute();
  const key = r.view + "/" + (r.id || "") + "?" + (r.q.suche || "") + "|" + (r.q.tg || "") + "|" + (r.q.folie || "");
  if (force || key !== lastKey) {
    const sameView = lastKey && lastKey.split("/")[0] === r.view;
    // Scrollpositionen merken: Je nach Fensterbreite scrollt die Liste, der Text, das ganze Detail oder die Seite.
    const SCROLLER = [".list", ".thread", ".detail-grid", ".props", ".page"];
    const vorher = {};
    SCROLLER.forEach(sel => {
      const el = mainEl.querySelector(sel);
      if (el && el.scrollTop && (sel === ".list" ? sameView : lastKey === key)) vorher[sel] = el.scrollTop;
    });
    Object.entries(navEls).forEach(([k, n]) => n.a.classList.toggle("active", k === (NAV_FUER[r.view] || r.view)));
    await refreshStatus();
    let node;
    const gate = GATE[r.view];
    if (gate && !faehig(gate[0])) {
      node = col(topbar([gate[2], gate[3]]), emptyState(gate[4], "Das kommt mit Drill " + gate[1] + " dazu."));
    } else {
      try { node = await (VIEWS[r.view] || viewEingang)(r); }
      catch (e) { node = col(topbar(["Fehler"]), emptyState("list", e.message)); }
    }
    mainEl.replaceChildren(node);
    Object.entries(vorher).forEach(([sel, top]) => { const el = mainEl.querySelector(sel); if (el) el.scrollTop = top; });
    lastKey = key;
    await refreshStatus();
    lastStand = S && S.stand_nr;
  }
  await renderPanel(r);
}

window.addEventListener("hashchange", () => render(false));
document.addEventListener("click", () => document.querySelectorAll(".uhr .menu").forEach(m => { m.hidden = true; }));
/* Auffrischen, wenn Claude oder die Übungsuhr etwas geändert haben, ohne Eingaben zu stören */
const beschaeftigt = () => (document.activeElement && /^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName))
  || document.querySelector(".dialog, .palette, .present, .draft[data-dirty], .reject-row:not([hidden])");
let tick = 0;
setInterval(async () => {
  if (document.hidden) return;
  await refreshStatus();
  tick += 1;
  const neu = S && S.stand_nr !== undefined && S.stand_nr !== lastStand;
  const fensterUhr = parseRoute().view === "fenster" && tick % 6 === 0; // Restzeiten laufen mit
  if ((neu || fensterUhr) && !beschaeftigt()) render(true);
}, 5000);
window.addEventListener("keydown", ev => {
  if (buehne) {
    if (ev.key === "Escape") schliessePraesentation();
    else if (["ArrowRight", "PageDown", " ", "Enter"].includes(ev.key)) { buehne.weiter(1); ev.preventDefault(); }
    else if (["ArrowLeft", "PageUp", "Backspace"].includes(ev.key)) { buehne.weiter(-1); ev.preventDefault(); }
    return;
  }
  if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === "k") { ev.preventDefault(); openPalette(); }
  else if (ev.key === "Escape") {
    if (document.querySelector(".palette")) closePalette();
    else if (document.querySelector(".dialog")) closeDialog();
    else if (document.querySelector(".panel")) closePanel();
  }
});
window.addEventListener("error", e => toast("Fehler: " + e.message, true));
window.addEventListener("unhandledrejection", e => toast("Fehler: " + ((e.reason && e.reason.message) || e.reason), true));

buildShell();
render(true);
