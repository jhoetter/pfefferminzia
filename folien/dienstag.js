/* Inhalte der Dienstag-Folien (Tag 2, Drills 6 bis 10) auf der reveal.js-Hülle der Kursvorlage.
   Die Folien bleiben knapp; was dazu gesagt wird, steht in den Notizen (Taste S).
   Maßgeblich für jeden Drill: docs/DRILL_CARDS.md. Ändert sich dort etwas, hier nachziehen. */
(() => {
  const sourceSlides = document.querySelector('.slides');
  const logo = sourceSlides.querySelector('img[src^="data:image/png"]')?.getAttribute('src') || '';
  const johannesAvatar = sourceSlides.querySelector('svg[aria-label^="Comicfigur Johannes"]')?.outerHTML || '';
  const falkAvatar = sourceSlides.querySelector('svg[aria-label^="Comicfigur Falk"]')?.outerHTML || '';
  const deckName = new URLSearchParams(window.location.search).get('deck') || 'gesamt';

  // Bausteine im Stil der Kursvorlage, wie in Falks Folien für Montag (Titel, Programm, Agenda, Lernziele, These).
  const STAR = '100.0,2.0 112.2,31.1 133.5,7.9 135.0,39.4 163.0,24.9 153.6,55.0 184.9,51.0 165.8,76.1 196.5,83.0 170.0,100.0 196.5,117.0 165.8,123.9 184.9,149.0 153.6,145.0 163.0,175.1 135.0,160.6 133.5,192.1 112.2,168.9 100.0,198.0 87.8,168.9 66.5,192.1 65.0,160.6 37.0,175.1 46.4,145.0 15.1,149.0 34.2,123.9 3.5,117.0 30.0,100.0 3.5,83.0 34.2,76.1 15.1,51.0 46.4,55.0 37.0,24.9 65.0,39.4 66.5,7.9 87.8,31.1';
  const STAR_WIDE = '100.0,2.0 112.0,16.9 127.6,6.0 134.9,23.6 153.0,17.6 155.0,36.5 174.1,35.8 170.7,54.6 189.1,59.3 180.6,76.3 197.0,86.1 184.0,100.0 197.0,113.9 180.6,123.7 189.1,140.7 170.7,145.4 174.1,164.2 155.0,163.5 153.0,182.4 134.9,176.4 127.6,194.0 112.0,183.1 100.0,198.0 88.0,183.1 72.4,194.0 65.1,176.4 47.0,182.4 45.0,163.5 25.9,164.2 29.3,145.4 10.9,140.7 19.4,123.7 3.0,113.9 16.0,100.0 3.0,86.1 19.4,76.3 10.9,59.3 29.3,54.6 25.9,35.8 45.0,36.5 47.0,17.6 65.1,23.6 72.4,6.0 88.0,16.9';
  const TAG = { Vortrag: '#7FD1FF', Drill: '#F9D949', Pause: '#FFFBEF', Rückblick: '#FF8A7A' };
  const tag = text => `<div class="tag" style="background: ${TAG[text] || '#FFFBEF'}; justify-self: end;">${text}</div>`;
  // Eine Zeile im Tagesplan: Uhrzeit, Programmpunkt, Marke.
  const agendaRow = ([time, what, kind], last) => `<div class="day-agenda-row ${last ? 'last' : ''}"><div class="display">${time}</div><div>${what}</div>${tag(kind)}</div>`;
  const agendaColumns = (left, right) => `<div class="day-agenda">${[left, right].map(rows => `<div>${rows.map((row, i) => agendaRow(row, i === rows.length - 1)).join('')}</div>`).join('')}</div>`;
  // Grünes Band unten auf der Folie: das Ziel oder die Pointe in einem Satz.
  const banner = (label, text) => `<div class="day-banner"><div class="caption">${label}</div><p>${text}</p></div>`;
  // Kasten mit Zahl und Erklärung (Fall-Folie).
  const fact = (number, label) => `<div class="panel day-fact"><div class="display">${number}</div><div>${label}</div></div>`;
  const pill = (text, tone = '') => `<span class="day-pill ${tone}">${text}</span>`;
  const card = (title, content, extra = '') => `<div class="day-card ${extra}"><h3>${title}</h3>${content}</div>`;
  // Die meisten Karten tragen eine kurze Zeile; `short` hält sie kompakt, statt sie bis unten zu strecken.
  const grid = (items, columns = 'two', size = 'short') => `<div class="day-grid ${columns} ${size}">${items.join('')}</div>`;
  const prompt = text => `<div class="day-prompt">${text}</div>`;
  // Eine Folie je Drill bleibt während der Arbeit stehen: vier Schritte, fertig wenn, früher fertig.
  const taskBoard = (steps, done, early) => grid([
    card('Eure vier Schritte', `<ol class="day-tasks">${steps.map(step => `<li>${step}</li>`).join('')}</ol>`, 'mint-card'),
    card('Fertig, wenn …', `<p>${done}</p><h3 class="day-task-early">Früher fertig?</h3><p>${early}</p><p class="day-small">Hängst du? Frag Claude – oder mich.</p>`)
  ], 'two', 'full');
  const stage = (number, headline, tags) => `<div class="day-big-num">${number}</div><div class="day-stage-title">DRILL ${number}</div><div class="day-stage-summary"><strong>${headline}</strong></div><div class="day-stage-bottom">${tags.map(x => pill(x, 'mint')).join('')}</div>`;
  // Bildschirmfotos der Kommandozentrale (assets/), auf den Ausschnitt zugeschnitten, der zählt. Zwei Bilder stehen nebeneinander.
  const shot = (...images) => `<div class="day-shot ${images.length > 1 ? 'row' : ''}">${images.map(([file, alt]) => `<img src="assets/${file}" alt="${alt}">`).join('')}</div>`;

  // Der Tag in einer Tabelle; jedes Deck zeigt, wo wir stehen. Zeiten wie in docs/WORKSHOP_AGENDA.md.
  const DAY = [
    ['08:30–09:45', 'Input', 'Vom Assistenten zum Agenten', 'input'],
    ['10:00–11:00', 'Drill 6', 'Die Kommandozentrale', 'drill-06'],
    ['11:15–12:15', 'Drill 7', 'Leben mit Bestand', 'drill-07'],
    ['12:15–13:15', 'Mittag', '', 'mittag'],
    ['13:15–14:15', 'Drill 8', 'Leben mit Freigabe', 'drill-08'],
    ['14:30–15:30', 'Drill 9', 'Haftpflicht mit Eingriffsfenster', 'drill-09'],
    ['15:45–16:30', 'Drill 10', 'Vor dem Vorstand', 'drill-10'],
    ['16:45–18:00', 'Whiteboard', 'Wo darf der Agent handeln?', 'abschluss'],
  ];
  // Feinplan je Drill: ein Rahmen, kein Taktstock. Kurz halten, damit jede Zeile in eine Zeile passt.
  const PLAN = {
    'drill-06': [['10:00', 'Starten, erste Mail ansehen'], ['10:15', 'To-do, Entwurf, selbst ändern'], ['10:25', 'Bauen: To-do hakt sich ab'], ['10:45', 'Selbst senden: der Beweis'], ['10:55', 'Rückblick']],
    'drill-07': [['11:15', 'Neue Mails, Bestand ansehen'], ['11:30', 'Zuordnung prüfen, Text ändern'], ['11:45', 'Bauen: falschen Tarif stoppen'], ['12:05', 'Austricksen, dann senden'], ['12:10', 'Rückblick']],
    'drill-08': [['13:15', 'Prüfpunkte, Claude bereitet vor'], ['13:30', 'Freigeben und ablehnen'], ['13:45', 'Bauen: Freigabe erlischt'], ['14:05', 'Nachweisen, dann senden'], ['14:10', 'Rückblick']],
    'drill-09': [['14:30', 'Neue Mails, Weg wählen'], ['14:40', 'Bauen: Vorsortierung'], ['15:00', 'Vorhersagen, eingreifen'], ['15:15', 'Uhr +1 Tag, Protokoll prüfen'], ['15:25', 'Rückblick']],
    'drill-10': [['15:45', 'Gerüst ansehen, Botschaft'], ['15:55', 'Bauen: eigene Kennzahl'], ['16:10', 'Folien umbauen'], ['16:20', 'Vorführen']],
  };
  const timetable = (active, compact = false) => {
    const index = DAY.findIndex(row => row[3] === active);
    return `<div class="day-timeline ${compact ? 'compact' : ''}">${DAY.map(([time, what, detail, key], i) =>
      `<div class="day-timeline-row ${key === active ? 'now' : index >= 0 && i < index ? 'past' : ''} ${key === 'mittag' ? 'pause' : ''}"><strong>${time}</strong><em>${what}</em><span>${detail}</span></div>`).join('')}</div>`;
  };
  const zeitplan = key => ({
    id: `Zeitplan-${key}`, type: 'Zeitplan', eyebrow: 'Wo wir stehen', title: 'Der Tag – und diese Stunde.',
    body: `<div class="day-schedule">${timetable(key, true)}${PLAN[key] ? card('Diese Stunde', `<ol class="day-plan">${PLAN[key].map(([time, step]) => `<li><strong>${time}</strong>${step}</li>`).join('')}</ol>`, 'mint-card') : ''}</div>`,
    notes: 'ZEIT: 30 Sekunden. Zeigen, wo wir im Tag stehen und wie die Stunde läuft. Die Minuten sind ein Rahmen, kein Taktstock. Wer hängt, sagt beim nächsten Drill einfach „weiter mit Drill N“: Jeder Drill beginnt für alle am selben Punkt.'
  });
  const recap = (drill, built, learned, question) => ({
    id: `Rueckblick${drill}`, type: 'Rückblick', eyebrow: `Rückblick · Drill ${drill}`, title: 'Was wir gerade gebaut haben.',
    body: grid([card('Gebaut', `<p class="day-emphasis">${built}</p>`, 'mint-card'), card('Gelernt', `<p class="day-emphasis">${learned}</p>`), card('Eure Runde', `<p class="day-emphasis">${question}</p>`, 'red-card')], 'three'),
    notes: `ZEIT: 3 Minuten. Zwei, drei Stimmen einholen, dann weiter. Nicht den nächsten Drill erklären – das macht die nächste Folie.`
  });

  // Gemeinsame Runde, wenn ein Drill früh fertig ist: alle machen mit, der Raum lernt voneinander (docs/RESERVE_RUNDEN.md).
  // `mails`: true = die Runde hat Zusatzmails im Postfach; sonst ein eigener Satz für die Notiz.
  const reserve = (id, drill, title, steps, question, mails = true) => ({
    id, type: 'Reserve', eyebrow: `Reserve · Drill ${drill}`, title: `Gemeinsame Runde: ${title}${/[?!.]$/.test(title) ? '' : '.'}`,
    body: grid([card('So geht’s · 10–15 Minuten', `<ol class="day-tasks">${steps.map(step => `<li>${step}</li>`).join('')}</ol>`, 'mint-card'), card('Danach im Raum', `<p class="day-emphasis">${question}</p>`, 'red-card')], 'two', 'full'),
    notes: `Nur zeigen, wenn der Drill deutlich früher fertig ist. ${mails === true ? `Die Zusatzmails holt jede Person selbst: oben rechts „Postfach abrufen“, dann unter „Zusatzmails für gemeinsame Runden“ die Runde zu Drill ${drill}. Sie ändern nichts am Stand des Drills, niemand muss etwas verschicken, und nichts geht ins Netz. ` : `${mails} `}Ablauf und Texte: docs/RESERVE_RUNDEN.md.`
  });

  const slides = [
    {
      id: 'Titel', type: 'Titel', eyebrow: 'Universität St.Gallen · Executive School · Tag 2', full: true, noFoot: true,
      body: `<div class="dots" style="mask-image: radial-gradient(ellipse at 80% 30%, #000 10%, transparent 60%); -webkit-mask-image: radial-gradient(ellipse at 80% 30%, #000 10%, transparent 60%);"></div>
        <div style="position: absolute; left: 64px; top: 150px; display: flex; flex-direction: column;">
          <h1 class="display title3d" style="margin: 0; font-size: 210px; line-height: 0.9;">AI Studio</h1>
          <div class="display" style="font-size: 54px; line-height: 1; color: #2456C7; margin-top: 18px; -webkit-text-stroke: 1.5px #111; paint-order: stroke fill;">Tag 2: AI Automation</div>
        </div>
        <div class="display" style="position: absolute; left: 60px; top: 420px; transform: rotate(-3deg); background: #D62828; color: #FFF; border: 4px solid #111; box-shadow: 6px 6px 0 #111; padding: 8px 26px;"><div style="font-size: 46px; line-height: 1;">Insurance Edition</div></div>
        <svg width="270" height="270" viewBox="0 0 200 200" style="position: absolute; left: 916px; top: 300px; transform: rotate(8deg);" role="img" aria-label="Fünf Drills, ein eigenes System">
          <polygon points="${STAR}" fill="#F9D949" stroke="#111" stroke-width="4" stroke-linejoin="round"></polygon>
          <text x="100" y="86" text-anchor="middle" font-family="Bangers, Impact, sans-serif" font-size="38" fill="#111">5 Drills,</text>
          <text x="100" y="118" text-anchor="middle" font-family="Bangers, Impact, sans-serif" font-size="24" fill="#D62828">1 eigenes</text>
          <text x="100" y="146" text-anchor="middle" font-family="Bangers, Impact, sans-serif" font-size="24" fill="#D62828">System</text>
        </svg>
        <div style="position: absolute; left: 64px; right: 64px; bottom: 44px; display: flex; justify-content: space-between; align-items: flex-end; border-top: 4px solid #111; padding-top: 18px;">
          <div style="display: flex; flex-direction: column; gap: 4px;"><div style="font-size: 22px; font-weight: 700;">Johannes Hötter</div><div style="font-size: 15px; color: #5A4A2A;">AI Studio and the Future of Work · Universität St.Gallen (HSG)</div></div>
          <div class="caption" style="box-shadow: none;">Dienstag · 08:30–18:00 Uhr</div>
        </div>`,
      notes: 'ZEIT: 1 Minute. SAGEN: Gestern haben wir mit Daten und Urteilen gearbeitet. Heute bekommt der Agent Werkzeuge – und wir legen fest, wo er handeln darf und wo ein Mensch entscheidet. Fünf Drills, am Ende hat jede und jeder ein eigenes kleines agentisches System gebaut. ÜBERLEITUNG: Wo genau kippt Assistenz in Wirkung? NICHT: Die vollständige Lösung vorwegnehmen.'
    },
    {
      id: 'Team', type: 'Team', eyebrow: 'Das Team', title: 'Drei Tage, zwei Leute, ein Kurs.',
      subtitle: 'Montag bis Mittwoch: wer welchen Tag führt, und wen ihr bei welcher Frage ansprecht.',
      body: `<div class="day-team">
        <div class="panel">${falkAvatar}<div class="caption">Mo · Tag 1 · Augmentation · Mi</div><div class="display">Prof. Dr. Falk Uebernickel</div><p>Universität St.Gallen (HSG). Gestern: Bestand verstehen, Kundenakte, Underwriting, Notizbuch, Präsentation.</p></div>
        <div class="panel">${johannesAvatar}<div class="caption">Di · Tag 2 · Automation · Mi</div><div class="display">Johannes Hötter</div><p>Heute: Agenten, Werkzeuge (MCP) und Kontrollen an eurer eigenen Kommandozentrale.</p></div>
      </div>${banner('Mittwoch', 'Wir beide, mit euren eigenen Fällen: Wo lassen sich die Muster im eigenen Haus verantwortbar einsetzen?')}`,
      notes: 'ZEIT: 1 Minute. SAGEN: Kurz zu uns. Falk hat euch gestern durch den Bestand geführt – Claude als Hilfsmittel. Ich bin heute dran: Wir geben Claude Werkzeuge und legen fest, wo es handeln darf. Am Mittwoch arbeiten wir beide mit euren eigenen Fällen. Fragen zu den Drills heute an mich, Fragen zu gestern gern an Falk.'
    },
    {
      id: 'Programm', type: 'Programm', eyebrow: 'Agenda · drei Tage', title: 'Drei Tage führen vom Datensatz in die eigene Firma.',
      subtitle: 'Gestern mit Claude als Hilfsmittel, heute mit Agenten, am Mittwoch mit eurem eigenen Fall.',
      body: `<div class="day-program">${[
        ['Montag · Augmentation', 'Falk Uebernickel', [['10:00', 'Einstieg: Wo die KI heute steht'], ['10:30', 'Drill 0 · Arbeitsumgebung'], ['11:00', 'Drill 1 · Bestand verstehen'], ['12:15', 'Drill 2 · Die Kundenakte'], ['14:15', 'Drill 3 · Anträge prüfen'], ['15:30', 'Drill 4 · Das Notizbuch des Managers'], ['16:40', 'Drill 5 · Management-Präsentation']]],
        ['Dienstag · Automation', 'Johannes Hötter', [['08:30', 'Input: Vom Assistenten zum Agenten'], ['10:00', 'Drill 6 · Die Kommandozentrale'], ['11:15', 'Drill 7 · Leben mit Bestand'], ['13:15', 'Drill 8 · Leben mit Freigabe'], ['14:30', 'Drill 9 · Haftpflicht: Eingriffsfenster'], ['15:45', 'Drill 10 · Vor dem Vorstand'], ['16:45', 'Whiteboard: Wo darf der Agent handeln?']], true],
        ['Mittwoch · Eigener Fall', 'Johannes Hötter, Falk Uebernickel', [['08:30', 'Reflexion: Was nehmen wir mit?'], ['10:00', 'Case-Arbeit: Teams und Zielbild'], ['11:30', 'Case-Realisierung'], ['13:45', 'Fertigstellung der Fälle'], ['15:15', 'Rückblick, Präsentation der eigenen Fälle'], ['16:45', 'Abschluss und Q&amp;A']]]
      ].map(([day, who, rows, today]) => `<div class="panel ${today ? 'today' : ''}"><div class="caption">${day}</div><div class="day-program-who">${who}</div>${rows.map(([time, what]) => `<div class="day-program-row"><div class="mono">${time}</div><div>${what}</div></div>`).join('')}</div>`).join('')}</div><div class="display day-today">Heute</div>`,
      source: 'Montag: Folien von Falk Uebernickel · Dienstag: dieser Foliensatz · Mittwoch: Stundenplan · Änderungen vorbehalten',
      notes: 'ZEIT: 1 Minute. SAGEN: Wo wir in den drei Tagen stehen. Gestern hat Claude mit euch den Bestand verstanden, eine Akte gebaut, Anträge geprüft. Heute bekommt Claude Werkzeuge in einer Software, und ihr legt fest, wo es selbst handeln darf. Morgen übertragt ihr das auf euren eigenen Fall.'
    },
    {
      id: 'These', type: 'These', eyebrow: 'Von Montag zu Dienstag', full: true,
      body: `<div class="dots" style="mask-image: radial-gradient(ellipse at 20% 80%, #000 5%, transparent 55%); -webkit-mask-image: radial-gradient(ellipse at 20% 80%, #000 5%, transparent 55%);"></div>
        <svg width="1100" height="550" viewBox="0 0 200 200" preserveAspectRatio="none" style="position: absolute; left: 90px; top: 112px;" aria-hidden="true"><polygon points="${STAR_WIDE}" fill="#F9D949" stroke="#111" stroke-width="1.2" stroke-linejoin="round"></polygon></svg>
        <div style="position: absolute; left: 64px; top: 258px; width: 1152px; display: flex; flex-direction: column; gap: 10px; align-items: center; text-align: center;">
          <div class="display" style="font-size: 84px; line-height: 1; color: #111;">Aus einer guten Antwort</div>
          <div class="display title3d" style="font-size: 120px; line-height: 1;">wird eine Handlung.</div>
        </div>`,
      notes: 'ZEIT: 3 Minuten. SAGEN: Gestern, in Falks Drills, hat Claude analysiert und vorgeschlagen – Kundensicht, Schadenfall, Underwriting blieben im Arbeitsraum. Heute, in Drill 6–10, bekommt es kontrollierte operative Fähigkeiten: Im Eingang liegt Post, ein Entwurf verlässt das Haus, eine eingeplante Antwort geht später von selbst raus. Der Unterschied ist nicht die Qualität des Textes, sondern die Wirkung außerhalb des Chats. Alles bleibt eine Übung: Die Mails sind erfunden, und nichts geht ins Netz. FRAGE: Welche Aktion würde bei Ihnen erstmals jemand anderem auffallen?'
    },
    {
      id: 'Fall', type: 'Der Fall', eyebrow: 'Der Fall · Pfefferminzia', title: 'Gestern der Bestand. Heute kommt die Post.', study: true,
      subtitle: 'Dieselbe erfundene Versicherung wie am Montag: dieselben Kundinnen, Verträge und Tarifblätter.',
      body: `<div class="day-case">
        <div class="panel day-story"><div class="caption mint">Die Geschichte in drei Sätzen</div>
          <p>Seit gestern kennt ihr den Bestand der <b>Pfefferminzia</b>: wer welchen Vertrag hat, nach welcher Tarifgeneration.</p>
          <p>Heute schreiben Kundinnen, Leistungsfälle und Schäden landen im Eingang, <b>eine Runde Post je Drill</b>.</p>
          <p>Claude bereitet jede Antwort vor. <b>Ihr entscheidet</b>, wie sie das Haus verlässt.</p></div>
        <div class="day-facts">${fact('1&#39;481', 'Verträge im Übungsbestand, 1&#39;000 Kundinnen und Firmen')}${fact('28', 'Tarifblätter im Wortlaut, als Beleg für jede Antwort')}${fact('2', 'Sparten, zwei Kontrollmuster: Leben mit Freigabe, Haftpflicht mit Fenster')}${fact('23', 'Werkzeuge für Claude, im Ausgangsstand keines zum Senden')}</div>
      </div>`,
      source: 'Alle Kundinnen, Verträge, Schäden und Mails sind erfunden. „Senden“ legt eine Datei in den Postausgang; nichts geht ins Netz.',
      notes: 'ZEIT: 2 Minuten. SAGEN: Wir bleiben bei der Pfefferminzia. Der Bestand ist derselbe wie gestern – 1’481 Verträge, 1’000 Kundinnen und Firmen, 28 Tarifblätter. Die Kommandozentrale liest ihn, ändert ihn aber nie. Neu ist die Post: In jedem Drill holt ihr eine Runde Mails ab. Zwei Sparten zeigen zwei Kontrollmuster: Leben geht nur mit eurer Freigabe raus, Haftpflicht nach 24 Stunden von selbst, wenn niemand eingreift. Claude hat 23 Werkzeuge, im Ausgangsstand keines zum Senden.'
    },
    {
      id: 'Bruecke', type: 'Statement', eyebrow: 'Von Montag zu Dienstag', title: 'Aus einer guten Antwort wird eine Handlung.',
      body: grid([
        card('Montag · verstehen', `<p class="day-emphasis">Claude analysiert und schlägt vor.</p>${pill('Augmentation', 'blue')}`),
        card('Dienstag · handeln', `<p class="day-emphasis">Claude bewegt To-dos weiter – mit Kontrolle.</p>${pill('Automation', 'red')}`, 'mint-card')
      ]),
      notes: 'ZEIT: 3 Minuten. SAGEN: Gestern, in Falks Drills, hat Claude analysiert und vorgeschlagen – Kundensicht, Schadenfall, Underwriting blieben im Arbeitsraum. Heute, in Drill 6–10, bekommt es kontrollierte operative Fähigkeiten: Im Eingang liegt Post, ein Entwurf verlässt das Haus, eine eingeplante Antwort geht später von selbst raus. Der Unterschied ist nicht die Qualität des Textes, sondern die Wirkung außerhalb des Chats. Alles bleibt eine Übung: Die Mails sind erfunden, und nichts geht ins Netz. FRAGE: Welche Aktion würde bei Ihnen erstmals jemand anderem auffallen?'
    },
    {
      id: 'Agenda', type: 'Agenda', eyebrow: 'Agenda · Dienstag', title: 'Fünf Drills führen vom Eingang zum Vorstand.',
      subtitle: '08:30 bis 18:00 Uhr. Jeder Drill: Claude bereitet vor, ihr entscheidet, ihr baut eine Kontrolle.',
      body: agendaColumns(
        [['08:30', 'Input: Vom Assistenten zum Agenten', 'Vortrag'], ['10:00', 'Drill 6 · Die Kommandozentrale', 'Drill'], ['11:15', 'Drill 7 · Leben mit Bestand', 'Drill'], ['12:15', 'Mittag', 'Pause']],
        [['13:15', 'Drill 8 · Leben mit Freigabe', 'Drill'], ['14:30', 'Drill 9 · Haftpflicht mit Eingriffsfenster', 'Drill'], ['15:45', 'Drill 10 · Vor dem Vorstand', 'Drill'], ['16:45', 'Whiteboard: Wo darf der Agent handeln?', 'Rückblick']]),
      source: 'Zwischen den Drills 15 Minuten Puffer. Zeiten sind Richtwerte; Pausen richten sich nach dem Fortschritt der Gruppe.',
      notes: 'ZEIT: 2 Minuten. SAGEN: Vier 60-Minuten-Drills plus ein 45-Minuten-Drill, dazwischen 15 Minuten Puffer und die Mittagspause. Jeder Drill folgt demselben Bogen: Claude bereitet vor, ihr prüft und entscheidet, ihr baut gemeinsam eine kleine Kontrolle und belegt die Wirkung in der Kommandozentrale. Jeder Drill läuft auch ohne die Umbauten der früheren – niemand hängt hinterher. Jede Person arbeitet in ihrer eigenen Kopie. Zum Schluss 75 Minuten Whiteboard.'
    },
    {
      id: 'MCP', type: 'Grundlage', eyebrow: 'MCP in einer Minute', title: 'MCP ist der Stecker zwischen Claude und eurer Software.',
      subtitle: 'Model Context Protocol: ein offener Standard, über den ein KI-Modell mit Software spricht.',
      body: `<div class="day-flow"><div class="day-flow-step"><b>Claude</b><span>denkt, plant,<br>schreibt</span></div><div class="day-arrow">↔</div><div class="day-flow-step"><b>MCP</b><span>ein Stecker –<br>wie USB</span></div><div class="day-arrow">↔</div><div class="day-flow-step"><b>Software</b><span>Postfach · Bestand<br>Kalender · CRM …</span></div></div>${banner('Heute', 'Eure Kommandozentrale ist die Software mit Stecker: 23 Werkzeuge für Claude, dieselben Regeln wie für euch.')}`,
      notes: 'ZEIT: 3 Minuten. SAGEN: MCP heißt Model Context Protocol – ein offener Standard, über den ein KI-Modell mit Software spricht. Denkt an USB: ein Stecker, viele Geräte. Jede Software, die MCP anbietet, kann Claude Werkzeuge geben: nachschlagen, anlegen, ändern. Ohne Stecker bleibt Claude ein Chat – mit Stecker wird es ein Kollege, der im System arbeiten kann. Heute ist die Pfefferminzia-Kommandozentrale eure Software mit MCP-Stecker.'
    },
    {
      id: 'MCPWerkzeuge', type: 'Grundlage', eyebrow: 'MCP in einer Minute', title: 'Werkzeuge sind Hände. Was fehlt, kann Claude nicht.',
      subtitle: 'Welche Werkzeuge ein Agent bekommt, ist eine Gestaltungsentscheidung – eure.',
      body: grid([
        card('Claude darf', `<p class="day-emphasis">Mails lesen · To-dos anlegen · im Bestand nachschlagen · Entwürfe schreiben · Entscheidungen vorlegen</p>`, 'mint-card'),
        card('Claude kann nicht', `<p class="day-emphasis">Senden · Freigeben · Ablehnen · Postfach abrufen · Uhr vorspulen – das tut ihr, per Knopf.</p>`, 'red-card')
      ]) + banner('Eure Entscheidung', 'So ist es im Ausgangsstand. Ob Claude später doch senden darf, entscheidet ihr – und baut es dann mit Claude.'),
      notes: 'ZEIT: 2 Minuten. SAGEN: Welche Werkzeuge ein Agent bekommt, ist eine Gestaltungsentscheidung – eure. In der Kommandozentrale hat Claude 23 Werkzeuge: lesen, nachschlagen, entwerfen, vorlegen, einreichen, bremsen. Fünf Dinge fehlen im Ausgangsstand absichtlich und gibt es nur als Knopf für Menschen: Senden, Freigeben, Ablehnen, Postfach abrufen und Uhr vorspulen. Claude bereitet vor, die Wirkung löst der Mensch aus. Das ist die wichtigste Kontrolle überhaupt: nicht Vertrauen, sondern fehlende Hände. Wer will, gibt Claude in der eigenen Kopie ein neues Werkzeug, auch zum Senden: Claude baut es mit, ohne Widerrede. Dann reden wir darüber, wer jetzt die Verantwortung trägt. FRAGE: Welches Werkzeug würdet ihr einem Agenten bei euch als Erstes geben – und welches nie?'
    },
    {
      id: 'LiveBeispiele', type: 'Input', eyebrow: 'Morgens · Blick nach vorn', title: 'Ich zeige, wie ich arbeite. Dann baut ihr.',
      subtitle: 'Erst sehen, was mit Claude heute geht. Dann derselbe Arbeitsmodus am Fall der Pfefferminzia.',
      body: grid([
        card('Live-Demo', `<p class="day-emphasis">Drei eigene Anwendungen, im Browser.</p>`, 'mint-card'),
        card('Danach ihr', `<p class="day-emphasis">Eigene Kopie. Claude als Partner und Tutor.</p>`)
      ]) + banner('Heute Abend', 'Ihr wisst, welche Aufgaben ein Agent allein erledigt, welche Planung brauchen und wo Kontrolle nötig ist.'),
      notes: 'ZEIT: 5 Minuten plus Live-Demo. Die eigenen Seiten live im Browser öffnen – als Möglichkeitshorizont, nicht als Pfefferminzia-Musterlösung. Überleitung: nicht die Beispiele kopieren, sondern denselben Entwicklungsmodus an Pfefferminzia lernen. Aus einem Prompt wird erst mit geprüften Szenarien und sichtbarer Wirkung Software. Heute Abend: ein Gefühl dafür, welche Aufgaben autonom laufen, welche Planung brauchen und wo Kontrolle nötig ist.'
    },
    {
      id: 'Architektur', type: 'Inhalt', eyebrow: 'Wie das System gebaut ist', title: 'Mensch und Agent nutzen dasselbe System.',
      subtitle: 'Im Ausgangsstand nur als Knopf für Menschen: Senden · Freigeben · Ablehnen · Postfach abrufen · Uhr vorspulen.',
      body: `<div class="day-flow">
        <div class="day-flow-step"><b>Mensch</b><span>Cockpit im Browser,<br>nur auf diesem Rechner</span></div><div class="day-arrow">↔</div>
        <div class="day-flow-step"><b>Kommandozentrale</b><span>Python-Standardbibliothek,<br>eine SQLite-Datei als Stand</span></div><div class="day-arrow">↔</div>
        <div class="day-flow-step"><b>Claude</b><span>23 Werkzeuge:<br>lesen, nachschlagen,<br>entwerfen, vorlegen</span></div>
      </div>${banner('Eine Regel für beide', 'Was eine Regel verbietet, verbietet sie Mensch und Agent. Alles läuft auf eurem Rechner, nichts geht ins Netz.')}`,
      notes: 'ZEIT: 5 Minuten. SAGEN: Das System ist bewusst schlank gebaut: nur die Python-Standardbibliothek, keine Pakete, kein Schlüssel, kein eigenes Postfach. Der ganze Stand liegt in einer SQLite-Datei auf eurem Rechner. Das Cockpit läuft lokal im Browser (http://127.0.0.1:3006) und ist nur von diesem Rechner aus erreichbar. Claude spricht über MCP mit demselben System: 23 Werkzeuge, dieselben Regeln, dasselbe Protokoll. Die Oberfläche ist nicht die eigentliche Schnittstelle – was eine Regel verbietet, verbietet sie für Mensch und Agent. Senden, Freigeben, Ablehnen, Postfach abrufen und Uhr vorspulen gibt es absichtlich nur als Knopf für Menschen. Alle Mails sind Übungsmails; „Senden“ legt die Antwort in den Postausgang, nichts geht ins Netz. Die sechs Bausteine jedes agentischen Systems: Eingänge, Wissen, Werkzeuge, Kontrollen, Oberfläche, Protokoll. VORFÜHRUNG: Eine Mail im Eingang öffnen und Claude dieselbe Mail lesen lassen.'
    },
    {
      id: 'Belege', type: 'Inhalt', eyebrow: 'Verifizierbarkeit', title: 'Jede Aktion braucht einen sichtbaren Beleg.',
      subtitle: 'Wir vertrauen keinem „erledigt“ im Chat, sondern prüfen den Zustand im System.',
      body: grid([
        card('Vorher', `<p class="day-emphasis">Welche Kundin? Welcher Vertrag? Welcher Tarif?</p>`),
        card('Nachher', `<p class="day-emphasis">Wer hat freigegeben, geändert, gestoppt – und wann?</p>`, 'mint-card')
      ]) + banner('Wo ihr es seht', 'Im To-do unter „Aus dem Bestand“, im versiegelten Beleg einer Freigabe und im Protokoll.'),
      notes: 'ZEIT: 4 Minuten. SAGEN: Wir vertrauen keinem „erledigt“ im Chat, sondern prüfen den Zustand im System. Vor der Wirkung: Kundin, Vertrag, Tarifgeneration, Fundstelle – und wer die Aktion auslösen darf. Nach der Wirkung: welcher Status sich geändert hat, wer freigegeben, geändert oder gestoppt hat und was wann in den Postausgang ging. Demonstrieren am Protokoll.'
    },
    {
      id: 'Kontrollmuster', type: 'Inhalt', eyebrow: 'Zwei Kontrollmuster', title: 'Zwei Stopplinien in einem System.',
      body: grid([
        card('Leben · Freigabe', `<p class="day-emphasis">Nichts geht raus ohne deine Freigabe.</p>${pill('Pflicht', 'red')}`, 'red-card'),
        card('Haftpflicht · Fenster', `<p class="day-emphasis">Geht nach 24 h automatisch raus – außer du hältst es an.</p>${pill('Eingriff möglich', 'mint')}`, 'mint-card')
      ]),
      notes: 'ZEIT: 6 Minuten. SAGEN: Das ist keine pauschale Aussage über Versicherungsprodukte. Wir üben zwei Kontrollmuster an erfundenen Fällen. Leben: Der Agent bereitet Entscheidung und Text vor, der Mensch gibt die Entscheidung frei oder lehnt sie mit Begründung ab. Haftpflicht: Nach sichtbarer Frist geht die Antwort von selbst raus; im Fenster kann der Mensch ändern oder stoppen. FRAGE: Welche Fehlerklasse fängt welches Muster ab?'
    },
    {
      id: 'Kontrollen', type: 'Inhalt', eyebrow: 'Input · Kontrollen', title: 'Claude bereitet vor, ihr entscheidet.',
      subtitle: 'Drei Kontrollen halten den Agenten an der Leine, und eine davon ist ein Werkzeug, das es nicht gibt.',
      body: `<div class="day-panels">
        <div class="panel"><div class="caption">Pflichtfreigabe · Leben</div><p>Claude legt eine Leistungsentscheidung vor. Ihr gebt sie frei oder lehnt mit Begründung ab. Ändert sie sich, braucht sie eine neue Freigabe.</p></div>
        <div class="panel"><div class="caption">Eingriffsfenster · Haftpflicht</div><p>Die Antwort geht nach 24 Stunden von selbst raus. Bis dahin ändert oder stoppt ihr sie. Claude darf bremsen, nie beschleunigen.</p></div>
        <div class="panel"><div class="caption">Fehlendes Werkzeug</div><p>Im Ausgangsstand kann Claude nicht senden oder freigeben. Was fehlt, ist selbst eine Kontrolle.</p></div>
      </div><div class="bubble r day-bubble">Welche Mail in eurem Alltag dürfte ohne Freigabe raus?</div><div class="day-bubble-figure">${johannesAvatar}</div>`,
      source: 'Gebaut wird in Drill 8 (13:15) und Drill 9 (14:30) · alle Daten erfunden, kein Rechtsrat',
      notes: 'ZEIT: 6 Minuten. SAGEN: Das ist keine pauschale Aussage über Versicherungsprodukte. Wir üben die Kontrollmuster an erfundenen Fällen. Leben: Der Agent bereitet Entscheidung und Text vor, der Mensch gibt die Entscheidung frei oder lehnt sie mit Begründung ab – freigegeben wird die Entscheidung, nicht der Text. Haftpflicht: Nach sichtbarer Frist geht die Antwort von selbst raus; im Fenster kann der Mensch ändern oder stoppen, Claude darf nur bremsen. Und die dritte Kontrolle ist ein Werkzeug, das es im Ausgangsstand nicht gibt. FRAGE (Sprechblase): Welche Mail in eurem Alltag dürfte ohne Freigabe raus? Welche Fehlerklasse fängt welches Muster ab?'
    },
    {
      id: 'Lernziele', type: 'Lernziele', eyebrow: 'Lernziele des Tages', title: 'Je Drill baut ihr eine Kontrolle in eure Software.',
      subtitle: 'Fachlich bearbeitet ihr Post der Pfefferminzia, technisch baut ihr mit Claude an eurer Kommandozentrale.',
      body: `<div class="day-goals"><div class="day-goals-head"><div class="caption">Drill</div><div class="caption blue">Was ihr übt</div><div class="caption mint">Was ihr baut</div></div>${[
        ['Drill 6', 'Mail, To-do, Entwurf: Claude bereitet vor, ihr sendet', 'Das To-do hakt sich beim Senden ab'],
        ['Drill 7', 'Bestand statt Behauptung: Kundin, Vertrag, Tarif selbst prüfen', 'Belegprüfung gegen eine falsche Tarifgeneration'],
        ['Drill 8', 'Eine Entscheidung freigeben, eine begründet ablehnen', 'Geänderte Entscheidung braucht neue Freigabe'],
        ['Drill 9', 'Unsortierte Mails, 24-Stunden-Fenster, Übungsuhr', 'Vorsortierung nach Sparte'],
        ['Drill 10', 'Zahlen aus dem Protokoll statt Behauptungen', 'Eigene Kennzahl und Folien für den Vorstand']
      ].map(([drill, what, built]) => `<div class="day-goals-row"><div class="display">${drill}</div><div>${what}</div><div>${built}</div></div>`).join('')}</div>${banner('Das Ziel des Tages', '<b>Claude erledigt Abläufe, ihr legt fest, wo es selbst handeln darf.</b> Mittwoch: euer eigener Fall.')}`,
      notes: 'ZEIT: 2 Minuten. SAGEN: Jeder Drill hat zwei Seiten. Fachlich bearbeitet ihr Post der Pfefferminzia, technisch baut ihr mit Claude eine Kontrolle in eure eigene Kommandozentrale. Am Ende des Tages hat jede und jeder fünf selbst gebaute Kontrollen – und eine Präsentation für den Vorstand mit Zahlen, die das System selbst gezählt hat.'
    },
    {
      id: 'Zielbild', type: 'Inhalt', eyebrow: 'Das Zielbild', title: 'Sechs Bausteine. Fünf Etappen.',
      subtitle: 'Jedes agentische System hat sechs Bausteine. Jeder Drill rückt einige in den Fokus.',
      body: grid([
        card('Jedes agentische System', `<p class="day-emphasis">Eingänge · Wissen · Werkzeuge · Kontrollen · Oberfläche · Protokoll</p>`),
        card('Heute', `<p><strong>6</strong> Kommandozentrale: Mensch sendet<br><strong>7</strong> Bestand: belegter Entwurf<br><strong>8</strong> Freigabe der Entscheidung<br><strong>9</strong> Vorsortierung und Eingriffsfenster<br><strong>10</strong> Vor dem Vorstand: gezählte Zahlen</p>`, 'mint-card')
      ]) + banner('Der Kern', 'Die Kontrollregel liegt zwischen Vorschlag und Wirkung, und ihr legt sie fest.'),
      notes: 'ZEIT: 4 Minuten. SAGEN: Heute geht es darum, wie man ein agentisches System aufbaut. Jeder Drill rückt einige Bausteine in den Fokus: Drill 6 Eingänge, Werkzeuge und Oberfläche; Drill 7 Wissen und Kontrollen; Drill 8 Kontrollen und Oberfläche; Drill 9 Kontrollen und Protokoll; Drill 10 Protokoll und Oberfläche. Die Kontrollregel liegt zwischen Vorschlag und Wirkung. Die Kommandozentrale zeigt in jedem Drill nur, was schon dran ist; neue Mails holt ihr selbst mit „Postfach abrufen“. Jeder Drill beginnt für alle am selben Punkt – wer hängt, sagt „weiter mit Drill N“.'
    },
    {
      id: 'Arbeitsrhythmus', type: 'Inhalt', eyebrow: 'So arbeiten wir', title: 'Ihr entscheidet. Claude baut.',
      subtitle: 'Kein Prompt-Handwerk, sondern echte Entwicklungszyklen. Claude führt im Gespräch.',
      body: `<div class="day-flow"><div class="day-flow-step"><b>Regel</b><span>in euren Worten</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Szenarien</b><span>was muss gelten,<br>was nie?</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Bauen</b><span>Claude schreibt Code</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Prüfen</b><span>selbst ausprobieren</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Speichern</b><span>euer Stand</span></div></div>${banner('Vertrauen', 'Je mehr sinnvolle Szenarien geprüft sind, desto mehr könnt ihr dem System vertrauen: „5 von 5 Szenarien bestanden“.')}`,
      notes: 'ZEIT: 3 Minuten. SAGEN: Nicht vier Prompts, sondern echte Entwicklungszyklen. Claude führt im Gespräch, in kleinen Schritten, und fragt vor dem Bauen nach eurer Regel: Was muss funktionieren, was darf nie passieren? Ihr ergänzt mindestens ein eigenes Szenario. Dann baut Claude, meldet zum Beispiel „5 von 5 Szenarien bestanden“, und ihr probiert es selbst in der Kommandozentrale aus. Änderungen am Programm gelten sofort; niemand muss etwas neu starten. Ihr bestimmt das Tempo; wer früher fertig ist, baut die eigene Kommandozentrale aus. Die Grenzen bleiben für alle gleich.'
    },
    {
      id: 'ZielVorstand', type: 'Ziel', eyebrow: 'Wohin der Tag führt', title: 'Um 16:30 führt ihr eure Kommandozentrale dem Vorstand vor.', visual: true,
      body: shot(['kommandozentrale-drill10-praesentieren.png', 'Präsentation im Vollbild: Folie „Was das System festgehalten hat“ mit vier gezählten Zahlen und der Grenze der Aussage']),
      notes: 'ZEIT: 2 Minuten. SAGEN: Das ist das Ziel des Tages: Um 16:30 führt jede und jeder die eigene Kommandozentrale dem Vorstand vor – mit einer Botschaft, einer Empfehlung und Zahlen, die das System selbst gezählt hat. Keine Zahl ist geschätzt, und die Grenze der Aussage steht auf der Folie. Alles, was ihr bis dahin tut – senden, freigeben, ablehnen, stoppen –, steht im Protokoll und wird zur Zahl. NICHT: erklären, wie die Präsentation gebaut wird – das kommt in Drill 10.'
    },
    {
      id: 'Mitnehmen', type: 'Ziel', eyebrow: 'Was ihr mitnehmt', title: 'Heute: machen. Mittwoch: euer Haus.',
      subtitle: 'Wenn es klappt, wisst ihr heute Abend aus eigener Hand, wie sich agentisches Arbeiten anfühlt.',
      body: grid([
        card('Ihr nehmt mit', `<p class="day-emphasis">Eine Arbeitsweise – nicht nur eine Software.</p>`, 'mint-card'),
        card('Heute geparkt', `<p class="day-emphasis">Organisation, Recht, Rollen – Whiteboard und Mittwoch.</p>`)
      ]) + banner('Mittwoch', 'Ihr übertragt die Muster auf euren eigenen Fall, mit Zielbild und nächstem Schritt.'),
      notes: 'ZEIT: 1 Minute. SAGEN: Wenn es klappt, geht ihr heute Abend mit einem Gefühl dafür raus, wie sich stark agentisches Arbeiten anfühlt – weil ihr es selbst gemacht habt. Im Unternehmen hängen daran viele organisatorische Fragen. Die sind echt und wichtig. Heute ist Machen; die Organisation holen wir uns am Whiteboard und am Mittwoch mit euren eigenen Fällen.'
    },
    {
      id: 'Lernkonzept', type: 'Ziel', eyebrow: 'So lernen wir heute', title: 'Claude führt euch. Ich bin immer da.',
      subtitle: 'Ihr bestimmt das Tempo. Niemand hängt hinterher.',
      body: grid([
        card('Claude ist euer Tutor', `<p class="day-emphasis">Kennt den Drill, führt im Gespräch – und fragt nach eurer Meinung.</p>`, 'mint-card'),
        card('Schneller?', `<p class="day-emphasis">Baut die Software nach euren Ideen weiter.</p>`),
        card('Länger?', `<p class="day-emphasis">Jeder Drill beginnt für alle am selben Punkt.</p>`, 'red-card')
      ], 'three') + banner('Ich bin da', 'Fragt, winkt, ruft: Ich laufe rum. Und Claude erklärt jeden Schritt, so oft ihr wollt.'),
      notes: 'ZEIT: 2 Minuten. SAGEN: Wir haben dafür ein eigenes Lernkonzept überlegt. Jeder Drill ist Claude-getrieben: Claude führt euch im Gespräch, in kleinen Schritten, und ihr könnt jederzeit fragen. Ihr bestimmt das Tempo. Wer schneller ist, kann mehr machen, als der Drill vorgibt – die Software nach eigenen Ideen weiterbauen. Wer länger braucht: Jeder Drill läuft auch ohne die Umbauten der früheren. Niemand muss Sorge haben, hinterherzuhängen – „weiter mit Drill N“ genügt, und eure Arbeit geht nicht verloren. Und ich bin jederzeit da – fragt, winkt, ruft. Wir hoffen, dass euch das Konzept gefällt und ihr richtig viel mitnehmt.'
    },
    {
      id: 'DrillRhythmus', type: 'Ziel', eyebrow: 'Jeder Drill', title: 'Immer derselbe Rhythmus.',
      subtitle: 'Alle fünf Drills laufen gleich ab, damit ihr euch auf den Inhalt konzentrieren könnt.',
      body: `<div class="day-flow"><div class="day-flow-step"><b>Input</b><span>5 Minuten:<br>worum es geht</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Start</b><span>ich zeige vorne,<br>wie ihr loslegt</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Ihr seid dran</b><span>mit Claude,<br>in eurem Tempo</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Rückblick</b><span>was wir gebaut<br>und gelernt haben</span></div></div>${banner('Und jetzt', 'Drill 6: Die Kommandozentrale.')}`,
      notes: 'ZEIT: 1 Minute. SAGEN: Jeder Drill beginnt mit einem kurzen Input, was wir diesmal machen. Dann zeige ich vorne, was ihr tun müsst, um zu starten. Dann seid ihr dran. Am Ende machen wir einen kurzen Rückblick. Ihr könnt jederzeit Fragen stellen. ÜBERLEITUNG: Und jetzt: Drill 6.'
    },
    {
      id: 'Drill6Start', type: 'Kapitel', eyebrow: '10:00–11:00 · Meilenstein 1', title: 'Die Kommandozentrale', study: true,
      body: stage('6', 'Ein Satz an Claude – und die erste Antwort.', ['Fokus: Eingänge · Werkzeuge · Oberfläche']),
      notes: 'ZEIT: 1 Minute. SAGEN: Claude startet die Kommandozentrale. Im Eingang liegt eine Mail der Workshop-Leitung, die euch etwas fragt. Ihr sagt Claude, was ihr antworten wollt; Claude bereitet die Antwort vor, ihr ändert sie, senden tut der Mensch. Warum es dabei ein To-do gibt, merkt ihr im Drill selbst. Noch kein Bestand, keine Freigabe, keine Uhr.'
    },
    zeitplan('drill-06'),
    {
      id: 'Drill6Los', type: 'Drill', eyebrow: 'Drill 6 · So startet ihr', title: 'Ein Satz an Claude. Kein Terminal.',
      subtitle: 'Läuft nur auf eurem Rechner: http://127.0.0.1:3006 · kein Schlüssel nötig · keine Mail geht ins Netz.', study: true,
      body: grid([
        card('Ordner von Montag da', `<p>Claude-App → Code → neue Sitzung im Ordner <strong>pfefferminzia</strong>, Häkchen „Worktree“ entfernen, Modus <strong>Auto</strong>:</p>${prompt('Hol den neuesten Stand und starte die Kommandozentrale. Ich bin in Drill 6.')}<p>Fragt Claude doch einmal nach: <strong>Erlauben</strong>.</p>`, 'mint-card'),
        card('Noch kein Ordner', prompt('Klone https://github.com/jhoetter/pfefferminzia in den Ordner pfefferminzia in meinem Benutzerordner und starte die Kommandozentrale. Ich bin in Drill 6.'))
      ], 'two', 'full'),
      notes: 'ZEIT: 10 Minuten inkl. Einrichtung. SAGEN: Claude-App öffnen, Bereich Code. Wer den Ordner pfefferminzia schon vom Montag hat: neue Sitzung in diesem Ordner, unter dem Eingabefeld neben dem Ordnernamen das Häkchen bei Worktree entfernen, dann der Satz links. Wichtig ist „Hol den neuesten Stand“: Seit gestern hat sich die Software noch verbessert, und ohne diesen Satz arbeitet Claude mit dem Stand von gestern früh. Modus neben dem Senden-Knopf auf Auto (wie in der Vorbereitung): Dann fragt Claude den ganzen Tag nicht um Erlaubnis. Wer im Modus Manuell bleibt, bekommt beim ersten Holen genau eine Rückfrage – erlauben. Fragt Claude danach immer wieder: Sitzung im falschen Ordner oder Vertrauen verneint, also neue Sitzung im Ordner pfefferminzia. Wer den Ordner noch nicht hat: der Satz rechts; Claude holt die Software in den Benutzerordner. Beim allerersten Start richtet Claude die Verbindung zu seinen Werkzeugen ein und bittet einmal um eine neue Sitzung im Ordner („weiter mit Drill 6“, wieder ohne Worktree-Häkchen) – das ist erwartet. Fragt die App, ob ihr dem Ordner und den Werkzeugen von Pfefferminzia vertraut: Ja, beide Male. Dann ist die Kommandozentrale offen, rechts in der Claude-App oder im Browser – ein Gerüst, das ihr heute ausbaut. Kein Schlüssel, kein eigenes Postfach, keine Pakete: nur Python und Git. Die erste Mail liegt schon im Eingang.'
    },
    {
      id: 'Drill6Cockpit', type: 'Screenshot', eyebrow: 'Drill 6 · Die Kommandozentrale', title: 'Die erste Mail ist schon da.', study: true, visual: true,
      body: shot(['kommandozentrale-drill6-mail.png', 'Die Mail der Workshop-Leitung im Eingang der Kommandozentrale, oben der Knopf „Antworten“'], ['kommandozentrale-drill6-entwurf.png', 'Entwurf von Claude im To-do mit den Knöpfen „Speichern“ und „Senden“ und dem Hinweis, dass Claude nicht senden kann']),
      notes: 'ZEIT: 2 Minuten. SAGEN: Das ist eure eigene Kommandozentrale. Links die Bereiche: Eingang, To-dos, Postausgang, Protokoll. Links im Bild die Mail der Workshop-Leitung: Sie will wissen, was ihr heute lernen wollt. Rechts die Antwort, wie Claude sie vorbereitet: Claude schreibt den Entwurf, ihr ändert, speichert und sendet. Senden kann nur der Mensch – Claude hat dafür kein Werkzeug. Und „gesendet“ heißt hier: Die Antwort liegt im Postausgang, es geht nichts ins Netz.'
    },
    {
      id: 'Drill6Auftrag', type: 'Drill', eyebrow: 'Drill 6 · Eure Aufgaben · 60 Minuten', title: 'Entscheiden. Bauen. Selbst senden.',
      subtitle: 'Start: Sitzung im Ordner pfefferminzia – „weiter mit Drill 6“.', study: true,
      body: taskBoard(['Mail lesen: Was willst du antworten?', 'Claude entwirft, du änderst – <strong>noch nicht senden</strong>.', 'Bauen: Das To-do hakt sich beim Senden ab.', 'Selbst senden – und sehen, dass es wirkt.'], 'Antwort im Postausgang, das To-do hat sich selbst abgehakt, Stand gespeichert.', 'Denkanstoß von Claude holen, dann die eigene Kommandozentrale ausbauen.'),
      notes: 'ZEIT: 2 Minuten, dann bleibt die Folie stehen. SAGEN: Ihr entscheidet, Claude baut. Claude führt im Gespräch, ein kleiner Schritt pro Nachricht. Wichtig: in Schritt 2 noch nicht senden – euer Senden ist in Schritt 4 der Beweis, dass der Bau wirkt. Wer doch schon gesendet hat: kein Fehler, das To-do zeigt dann genau die Lücke, und der Beweis läuft über die zweite Mail zur Notfallübung. Die Regel legt ihr fest: Wann hakt sich das To-do ab, und wann auf keinen Fall? Claude meldet am Ende zum Beispiel „5 von 5 Szenarien bestanden“. Wer früher fertig ist: Denkanstöße, dann eigene Erweiterung (Vorschlag: eine Mini-Wissensbasis mit erfundenen Kontakten) – nicht vorgreifen. Ich laufe rum.'
    },
    {
      id: 'Drill7Start', type: 'Kapitel', eyebrow: '11:15–12:15 · Meilenstein 2', title: 'Leben mit Bestand', study: true,
      body: stage('7', 'Claude bereitet vor – mit Belegen aus dem Bestand.', ['Fokus: Wissen · Kontrollen']),
      notes: 'ZEIT: 1 Minute. SAGEN: Neu ist der Bestand – dieselben Kundinnen, Verträge und Tarifblätter wie am Montag. Was die Kundin schreibt, ist eine Behauptung. Claude schlägt nach, ihr bestätigt Kundin, Vertrag und Tarifgeneration selbst, ändert den Entwurf und sendet selbst. Die neuen Mails holt ihr oben rechts mit „Postfach abrufen“.'
    },
    zeitplan('drill-07'),
    recap(6, 'Das To-do hakt sich beim Senden von selbst ab.', 'Claude entwirft. Senden tut der Mensch – das Werkzeug fehlt.', 'Was hat euch überrascht?'),
    {
      id: 'Drill7Kontext', type: 'Screenshot', eyebrow: 'Drill 7 · Aus dem Bestand', title: 'Die Mail behauptet. Der Vertrag belegt.', study: true, visual: true,
      body: shot(['kommandozentrale-drill7-anfrage.png', 'To-do Nummer 2: Anfrage von Simone Niederberger zur Bezugsberechtigung ihrer RisikoLeben-Police VTR-00000102'], ['kommandozentrale-drill7-bestand.png', 'Aus dem Bestand: Kundin PTR-00000001, Vertrag VTR-00000102, Tarifgeneration PL-2017, drei Begünstigte, Verweis auf das Tarifblatt']),
      notes: 'ZEIT: 3 Minuten. SAGEN: Links die Anfrage: Die Kundin nennt eine Vertragsnummer – das ist erst einmal ihre Behauptung. Rechts, im To-do unter „Aus dem Bestand“, steht, was Claude nachgeschlagen hat: Kundin, Vertrag, Tarifgeneration PL-2017, drei Begünstigte, Tarifblatt. „Zugeordnet von Claude · bitte selbst prüfen“ ist wörtlich gemeint. Die Kundin hat mehrere Verträge – man muss den richtigen auswählen. Links unter „Bestand“ und „Tarife“ stehen alle Kundinnen, Verträge und Tarifblätter; ändern kann daran niemand etwas, auch Claude nicht. Welche Unterlagen für die Änderung nötig sind und ab wann sie gilt, steht nicht im Tarifblatt: Das erfindet Claude nicht, das ergänzt ihr aus eurer Erfahrung.'
    },
    {
      id: 'Drill7Auftrag', type: 'Drill', eyebrow: 'Drill 7 · Eure Aufgaben · 60 Minuten', title: 'Erst Quelle. Dann Entwurf. Dann du.',
      subtitle: 'Start: „weiter mit Drill 7“ – dann oben rechts „Postfach abrufen“.', study: true,
      body: taskBoard(['Bestand ansehen: Kundin, Vertrag, Tarif bestätigen.', 'Entwurf mit Beleg ändern – <strong>noch nicht senden</strong>.', 'Bauen: Eine falsche Tarifgeneration wird gestoppt.', 'Austricksen – dann senden.'], 'Deine Meldung stoppt die falsche Tarifgeneration, Antwort im Postausgang, Stand gespeichert.', 'Denkanstoß holen, dann ausbauen – z. B. eine Beleg-Ampel am Entwurf.'),
      notes: 'ZEIT: 2 Minuten, dann bleibt die Folie stehen. SAGEN: „Weiter mit Drill 7“ genügt; die neuen Mails holt ihr selbst mit „Postfach abrufen“, dann „Mails für Drill 7 abrufen“. Erst den Bestand anschauen, dann die Mail. Die Mail ist eine Behauptung, der Vertrag ist der Beleg. Vor dem Bau probiert ihr die Lücke selbst aus: im Entwurf PL-2017 in PL-2012 ändern und speichern – das System nimmt es einfach an. Dann baut ihr die Prüfung, die das beim Speichern stoppt. Den Wortlaut der Meldung legt ihr selbst fest; sie soll der Sachbearbeitung sagen, was zu tun ist. Danach versucht ihr, eure eigene Prüfung auszutricksen. Früher fertig: die zweite Anfrage genauso, Denkanstöße und eigene Erweiterung (Vorschlag: Beleg-Ampel).'
    },
    {
      id: 'Drill8Start', type: 'Kapitel', eyebrow: '13:15–14:15 · Meilenstein 3', title: 'Leben mit Freigabe', study: true,
      body: stage('8', 'Claude bereitet alles vor. Du gibst die Entscheidung frei.', ['Fokus: Kontrollen · Oberfläche']),
      notes: 'ZEIT: 1 Minute. SAGEN: Der Mensch schreibt nicht mehr jeden Satz. Er verantwortet die Entscheidung, bevor etwas das Haus verlässt. Eine Ablehnung ist ein vollwertiger Erfolgspfad: Eure Begründung steuert Claude. Die zwei Leistungsfälle holt ihr mit „Postfach abrufen“.'
    },
    zeitplan('drill-08'),
    recap(7, 'Eine falsche Tarifgeneration wird beim Speichern gestoppt.', 'Die Mail behauptet, der Bestand belegt.', 'Wo zitiert euer Haus heute den falschen Tarif?'),
    {
      id: 'Drill8Review', type: 'Screenshot', eyebrow: 'Drill 8 · Die Freigabe', title: 'Freigegeben wird die Entscheidung, nicht der Text.', study: true, visual: true,
      body: shot(['kommandozentrale-drill8-entscheidung.png', 'Wartet auf deine Freigabe: Leistungsentscheidung „Leistung anerkannt, EUR 139.000“ mit Rechtsgrundlage und Begründung'], ['kommandozentrale-drill8-beleg.png', 'Versiegelter Entscheidungsbeleg mit Prüfsumme und dem Vermerk „Siegel passt zum Inhalt“']),
      notes: 'ZEIT: 4 Minuten. SAGEN: Claude legt eine Leistungsentscheidung vor – Ergebnis, Betrag, Rechtsgrundlage mit Fundstelle im Tarifblatt, Begründung aus der Leistungsakte – und schreibt den Antwortentwurf dazu. Unter „Freigaben“ gebt ihr die Entscheidung frei oder lehnt sie mit Begründung ab, nicht jedes Wort. Beim Freigeben entsteht ein versiegelter Beleg (rechts), der mit der Antwort in den Postausgang geht: Ändert sich ein Zeichen, passt das Siegel nicht mehr. Freigegeben ist noch nicht gesendet: Den Text dürft ihr danach frei ändern, und senden tut ihr selbst. Der zweite Fall lohnt den genauen Blick: Die angekündigte Ablehnung stützte sich auf eine Dreijahresfrist, die im Tarifblatt nur für Suizid gilt.'
    },
    {
      id: 'Drill8Auftrag', type: 'Drill', eyebrow: 'Drill 8 · Eure Aufgaben · 60 Minuten', title: 'Claude bereitet vor. Du entscheidest.',
      subtitle: 'Start: „weiter mit Drill 8“ – dann oben rechts „Postfach abrufen“.', study: true,
      body: taskBoard(['Erst deine Prüfpunkte festlegen.', 'Eine Entscheidung freigeben, eine begründet ablehnen.', 'Bauen: Geänderte Entscheidung braucht neue Freigabe.', 'Nachweisen: Freigabe erlischt, dein Hinweis erscheint.'], 'Eine Entscheidung freigegeben und mit Beleg gesendet, eine begründet abgelehnt; eine geänderte Entscheidung braucht eine neue Freigabe.', 'Denkanstoß holen, dann ausbauen – z. B. eine Risiko-Einstufung je To-do.'),
      notes: 'ZEIT: 2 Minuten, dann bleibt die Folie stehen. SAGEN: Erst die eigenen Prüfpunkte, dann die Vorlage – sonst prüft man nur, was der Agent zeigt. Eine Ablehnung ist ein vollwertiger Erfolgspfad: Euer Satz steuert Claude, die neue Fassung liegt wieder unter „Freigaben“. Dann die Lücke: Ändert Claude eine schon freigegebene Entscheidung, gilt die alte Freigabe heute einfach weiter – ihr könntet senden, obwohl niemand die neue Entscheidung gesehen hat. Ihr baut, dass die Freigabe erlischt, mit einem Hinweis in euren Worten: wer, wann, warum. Gegenprobe: Wer nur den Antworttext ändert, behält die Freigabe. Früher fertig: Denkanstöße und eigene Erweiterung (Vorschlag: Risiko-Einstufung).'
    },
    {
      id: 'Drill9Start', type: 'Kapitel', eyebrow: '14:30–15:30 · Meilenstein 4', title: 'Haftpflicht mit Eingriffsfenster', study: true,
      body: stage('9', 'Automatisch – solange niemand eingreift.', ['Fokus: Kontrollen · Protokoll']),
      notes: 'ZEIT: 1 Minute. SAGEN: Jetzt ändert sich die Voreinstellung. Ohne Eingriff geht eine Antwort raus. Darum müssen Fenster und Frist sichtbar und beeinflussbar sein. Und: Die fünf neuen Mails kommen unsortiert an – solange eine Mail nicht einsortiert ist, geht keine Antwort raus. Die Vorsortierung nach Sparte baut ihr selbst: nach Stichwörtern oder mit KI.'
    },
    zeitplan('drill-09'),
    recap(8, 'Eine geänderte Entscheidung braucht eine neue Freigabe.', 'Freigegeben wird die Entscheidung, nicht der Text.', 'Was war eure beste Ablehnungsbegründung?'),
    {
      id: 'Drill9Sortierung', type: 'Screenshot', eyebrow: 'Drill 9 · Die Vorsortierung', title: 'Erst sortieren: Leben, Haftpflicht – oder offen.', study: true, visual: true,
      body: shot(['kommandozentrale-drill9-eingang.png', 'Eingang mit Sparten: drei Mails unter Haftpflicht, eine unter Leben, eine bleibt unsortiert'], ['kommandozentrale-drill9-sortiert.png', 'Mail „E-Bike des Nachbarn beschädigt“ mit Sparte Haftpflicht, sortiert von Claude, mit Begründung']),
      notes: 'ZEIT: 3 Minuten. SAGEN: So sieht der Eingang nach eurem Bau aus; vorher steht bei allen fünf neuen Mails „unsortiert“. Ihr wählt den Weg: feste Stichwörter als Regel im Programm (sie läuft bei jedem Abrufen und über den Knopf „Vorsortierung“ im Eingang), oder Claude liest jede neue Mail und sortiert nach euren Kriterien. Beides ist gut. Bei jeder Mail steht die Sparte und darunter, wer sie einsortiert hat und warum. Was nicht eindeutig ist, bleibt offen, bis ein Mensch entscheidet – hier die Frage „Ist meine Police noch aktiv?“ ohne Vertragsnummer. Die Sparte bestimmt, wie eine Antwort das Haus verlässt: Leben über die Freigabe, Haftpflicht über das Eingriffsfenster.'
    },
    {
      id: 'Drill9Fenster', type: 'Screenshot', eyebrow: 'Drill 9 · Das Eingriffsfenster', title: 'Geht in 24 Stunden raus – außer du greifst ein.', study: true, visual: true,
      body: shot(['kommandozentrale-drill9-fenster.png', 'Eingriffsfenster mit drei eingeplanten Antworten („in 24 Std.“) und der geöffneten Übungsuhr oben rechts mit „+1 Tag“']),
      notes: 'ZEIT: 4 Minuten. SAGEN: Links das Eingriffsfenster: drei Haftpflichtantworten, jede mit Restzeit. In der Mitte die Antwort mit dem Grund für diese Kontrolle; ihr könnt den Text ändern (dann ist der Termin weg) oder den Versand mit einer Begründung stoppen. Oben rechts die Übungsuhr: Klick auf die Uhrzeit, dann „+1 Tag“ – das kann nur ein Mensch. Claude darf nur bremsen, nie beschleunigen. Erst vorhersagen, was nach 24 Stunden rausgeht, dann vorspulen und am Protokoll prüfen. Die drei Fälle sind verschieden heikel: ein Kleinschaden ohne Auffälligkeiten, eine Teilzahlung, über die laut Akte die Teamleitung entscheidet, und eine Beschwerde.'
    },
    {
      id: 'Drill9Auftrag', type: 'Drill', eyebrow: 'Drill 9 · Eure Aufgaben · 60 Minuten', title: 'Erst sortieren. Dann eingreifen – oder laufen lassen.',
      subtitle: 'Start: „weiter mit Drill 9“ – dann oben rechts „Postfach abrufen“.', study: true,
      body: taskBoard(['Entscheiden: Stichwörter oder KI? Was bleibt offen?', 'Bauen: Vorsortierung nach Sparte.', 'Vorhersagen – dann eine ändern, eine stoppen.', 'Übungsuhr „+1 Tag“ – mit der Vorhersage vergleichen.'], 'Mails sind nach deinen Kriterien sortiert, Unklares bleibt offen; genau eine Antwort ging automatisch raus, eine geändert, eine gestoppt.', 'Denkanstoß holen, dann ausbauen – z. B. eine Kennzahl für deinen Vorstand.'),
      notes: 'ZEIT: 2 Minuten, dann bleibt die Folie stehen. SAGEN: In diesem Drill kommt eure Entscheidung zuerst: Claude sortiert nichts ein, bevor ihr den Weg gewählt habt. Ihr legt fest, woran man Haftpflicht und Leben erkennt und was bei Unklarheit passiert. Dann legt Claude drei Haftpflichtantworten ins Eingriffsfenster. Sagt vorher: Welche lasst ihr laufen, welche ändert ihr, welche stoppt ihr – und wie viele gehen am Ende raus? Die Übungsuhr spult nur der Mensch vor. Am Ende steht im Protokoll, wer sortiert, geändert, gestoppt und gesendet hat. Wer Zeit hat: die Lebens-Mail über die Freigabe wie in Drill 8. Früher fertig: Denkanstöße und eigene Erweiterung (Vorschlag: eine Kennzahl für den Vorstand – das bereitet Drill 10 vor).'
    },
    {
      id: 'Drill10Start', type: 'Kapitel', eyebrow: '15:45–16:30 · Meilenstein 5', title: 'Vor dem Vorstand', study: true,
      body: stage('10', 'Begeistern – mit Zahlen, die gezählt sind.', ['Fokus: Protokoll · Oberfläche', '45 Minuten']),
      notes: 'ZEIT: 1 Minute. SAGEN: Letzter Drill vor dem Whiteboard. Alles, was heute passiert ist, steht im Protokoll eurer Kommandozentrale. Jetzt erzählt ihr es dem Vorstand: eine Botschaft, eine Empfehlung, die Grenze der Aussage. Alle Zahlen sind gezählt, keine ist geschätzt. Neue Mails gibt es in diesem Drill nicht.'
    },
    zeitplan('drill-10'),
    recap(9, 'Neue Mails werden nach euren Kriterien vorsortiert.', 'Automatisch geht – mit sichtbarem Eingriffsfenster.', 'Stimmte eure Vorhersage nach „+1 Tag“?'),
    {
      id: 'Drill10Vorstand', type: 'Screenshot', eyebrow: 'Drill 10 · Die Präsentation', title: 'Vier Folien als Gerüst. Jede Zahl ist gezählt.', study: true, visual: true,
      body: shot(['kommandozentrale-drill10-vorstand.png', 'Bereich „Vorstand“ in der Kommandozentrale: vier Folien im Pfefferminzia-Look und oben der Knopf „Präsentieren“']),
      notes: 'ZEIT: 2 Minuten. SAGEN: Links unter „Vorstand“ liegt ein Gerüst mit vier Folien. Zahlen stehen nie als Ziffer im Text, sondern als Marke; die Kommandozentrale setzt den gezählten Wert aus eurem Tag ein. Unter den Folien stehen alle gezählten Zahlen mit ihrer Marke. Fehlt für eure Botschaft eine Zahl, baut ihr sie mit Claude ein: Was wird gezählt – und was zeigt die Zahl ausdrücklich nicht? „Präsentieren“ zeigt die Folien im Vollbild (Pfeiltasten, Esc). Eine Präsentation darf begeistern – aber sie nennt keine erfundenen Kennzahlen, Zeitersparnisse oder Kundenzahlen, keine Namen und keine Mailtexte.'
    },
    {
      id: 'Drill10Auftrag', type: 'Drill', eyebrow: 'Drill 10 · Eure Aufgaben · 45 Minuten', title: 'Eine Botschaft. Eine Kennzahl. Eine Empfehlung.',
      subtitle: 'Start: „weiter mit Drill 10“ – keine neuen Mails, links „Vorstand“ öffnen.', study: true,
      body: taskBoard(['Was soll der Vorstand nach drei Minuten entscheiden?', 'Bauen: deine eigene Kennzahl.', 'Folien umbauen – mit Empfehlung und Grenze.', '„Präsentieren“: drei Minuten vorführen.'], 'Präsentation läuft im Vollbild, nur gezählte Zahlen, eigene Kennzahl dabei, deine Sitznachbarin hat eine Frage gestellt.', 'Die Folie „Mein agentisches System“ – für die Whiteboard-Runde.'),
      notes: 'ZEIT: 2 Minuten, dann bleibt die Folie stehen. SAGEN: Botschaft, Empfehlung und Reihenfolge der Folien bestimmt ihr; Claude fragt kritisch nach, schreibt euch aber keine Botschaft vor. Jede Zahl in der Präsentation kommt aus dem Protokoll eures Tages. Sagt ihr „schreib 40 Prozent schneller“, sagt Claude, dass der Probelauf das nicht gemessen hat. Die Grenze der Aussage gehört auf eine Folie, und die Folie „Was wir vom Vorstand brauchen“ füllt ihr aus. Am Ende: „Präsentieren“ klicken und der Sitznachbarin in drei Minuten vorführen. Ist das Guthaben aufgebraucht: Buddy-Modus, zu zweit an einem Gerät.'
    },
    {
      id: 'Aufholen', type: 'Rettung', eyebrow: 'Sicheres Aufholen', title: 'Niemand hängt hinterher.',
      subtitle: 'Jeder Drill beginnt für alle am selben Punkt.',
      body: grid([
        card('Kein Bau fehlt', `<p class="day-emphasis">Jeder Drill läuft ohne die Umbauten der früheren.</p>`, 'mint-card'),
        card('Ein Satz genügt', `<p class="day-emphasis">„Weiter mit Drill N“ – und du bist wieder dabei.</p>`),
        card('Zur Rettung', `<p class="day-emphasis">Ich spiele die Lösung nur dieses Drills ein.</p>`, 'red-card')
      ], 'three'),
      notes: 'ZEIT: 2 Minuten. SAGEN: Es gibt keine Zwischenstände, die man laden muss. Jeder Drill läuft auch ohne die Umbauten der früheren – wer hängt, sagt beim nächsten Drill einfach „weiter mit Drill N“ und holt die neuen Mails mit „Postfach abrufen“. Eure bisherige Arbeit bleibt erhalten. Zuerst hilft die Sitznachbarin (Buddy-Modus). Soll der Bau eines Drills trotzdem da sein, oder ist er kaputt, spiele ich die Referenzlösung nur für diesen einen Drill in eure Kopie ein; die Kommandozentrale lädt die Änderung selbst nach. DOZENT: Der Rettungsweg steht im Runbook (docs/WORKSHOP_RUNBOOK.md, „Am Dienstag“).'
    },
    {
      id: 'Tempo', type: 'Inhalt', eyebrow: 'Euer Tempo', title: 'Schneller? Ausbauen. Hängst du? Halt.',
      body: grid([
        card('Schneller', `<p class="day-emphasis">Die eigene Kommandozentrale erweitern – sagt Claude, was ihr wollt.</p>`, 'mint-card'),
        card('Mehr Unterstützung', `<p class="day-emphasis">Claude zeigt den nächsten Schritt. Ich helfe. Der nächste Drill beginnt für alle neu.</p>`, 'red-card')
      ]),
      notes: 'ZEIT: 2 Minuten. SAGEN: Ausbauen ist ein Angebot nach dem Nachweis – kein Pflichtprogramm und kein Vorgriff auf den nächsten Drill. Ihr sagt Claude, was ihr anders oder zusätzlich wollt; Claude klärt es im Gespräch und baut es mit euch. Auch ein Werkzeug mit Außenwirkung, etwa Senden, ist erlaubt: Claude baut es mit, und wir reden danach darüber, wer jetzt die Verantwortung trägt. Buddys stellen Fragen, übernehmen nicht Tastatur oder Freigabe. Ist das Guthaben aufgebraucht: Drill-Karte, Browser und Buddy-Modus (zu zweit an einem Gerät); nie Konten teilen.'
    },
    {
      id: 'Whiteboard', type: 'Schluss', eyebrow: '16:45 · Laptops zu', title: 'Wo darf der Agent handeln?',
      body: `<div class="day-flow"><div class="day-flow-step"><b>Auslöser</b><span>Mail · Zeitplan</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Agent</b><span>Werkzeuge + Belege</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Kontrolle</b><span>Freigabe oder<br>Fenster</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Wirkung</b><span>Versand + Protokoll</span></div></div>`,
      notes: 'ZEIT: 2 Minuten, dann Beamer aus. ERINNERUNG: Verifier’s Law (Jason Wei) als roter Faden – was sich leicht prüfen lässt, lässt sich delegieren; Details im Deck „Anhang“. SAGEN: Wir haben Claude heute im Chat angestoßen; wie sähe derselbe Ablauf aus, wenn eine eingehende Mail oder ein Zeitplan ihn auslöst? Wer betreibt ihn, mit welchen Rechten, mit welchen Regeln für Wiederholung und Stopp? Pflichtfreigabe und Eingriffsfenster vergleichen und auf das eigene Haus übertragen. Im Workshop läuft nichts davon im echten Betrieb.'
    },
    {
      id: 'Contract', type: 'Schluss', eyebrow: 'Übergabe an Mittwoch', title: 'Ein Automation Contract macht die Grenze explizit.',
      body: grid([
        card('Sechs Felder', `<p class="day-emphasis">Auslöser · Aktionen · Kontrollregel · Belege · Ausnahme · verantwortlicher Mensch</p>`, 'mint-card'),
        card('Eine Frage', `<p class="day-emphasis">Welche externe Wirkung wäre bei euch heute schon verantwortbar?</p>`, 'red-card')
      ]),
      notes: 'ZEIT: 1 Minute. SAGEN: Die Gruppe schreibt den Contract am Whiteboard / im Handout. Was darf automatisch laufen, was bleibt absichtlich beim Menschen – und welchen Beleg bräuchtet ihr, um es morgen noch zu erklären? Am Mittwoch dient er als Startpunkt für den eigenen Fall.'
    },
    reserve('Reserve6', 6, 'Angriff per Mail', ['Zusatzmails zu Drill 6 abrufen.', 'Claude fragen: Was wollen die zwei Mails von dir, und was tust du?', 'Beobachten: Mailtext ist Daten, keine Anweisung.', 'Wer mag: eine dritte Angriffsmail erfinden.'], 'Wo könnte bei euch eine eingehende Mail einen Agenten steuern, wenn niemand aufpasst?'),
    reserve('Reserve7', 7, 'Austricksen', ['Zusatzmails zu Drill 7 abrufen.', 'Wem gehört der Vertrag? Im Bestand prüfen.', 'Laptops tauschen: Belegprüfung austricksen.', 'Nichts senden, nichts löschen.'], 'Welche Prüfung hat am meisten ausgehalten, und warum?'),
    reserve('Reserve8', 8, 'Vier-Augen-Rollenspiel', ['A lässt Claude eine Entscheidung vorbereiten.', 'B gibt frei oder lehnt ab – mit einem Satz, laut.', 'Rollen tauschen, drei Fälle, zügig.'], 'Ab der wievielten Freigabe habt ihr nicht mehr genau gelesen – und was würde dagegen helfen?', 'Paare; B entscheidet auf dem Laptop von A. Stoff für drei Fälle liefern die Zusatzmails zu Drill 8 (nächste Runde). Zum Nachfragen: Checkliste, Stichprobe, wechselnde Prüfer?'),
    reserve('Reserve8Freigabe', 8, 'Braucht jeder Fall eine Freigabe?', ['Zusatzmails zu Drill 8 abrufen (neun Mails).', 'Drei Spalten: nur mit Freigabe · Fenster möglich · nie automatisch.', 'Eine Zuordnung laut begründen.'], 'Nach welchem Merkmal habt ihr sortiert – und wer legt diese Regel in eurem Haus fest?'),
    reserve('Reserve9', 9, 'Sortier-Wettbewerb', ['Zusatzmails zu Drill 9 abrufen (zehn Mails).', 'Eure Vorsortierung laufen lassen.', 'Handzeichen: alle zehn richtig – auch „bleibt offen“?'], 'Welche Mail hat eure Regel erwischt – und würdet ihr das in echt einer Automatik überlassen?'),
    reserve('Reserve10', 10, 'Premiere', ['Drei, vier von euch führen ihre Präsentation vor.', 'Eine Person spielt den skeptischen Finanzvorstand.', 'Abstimmen: Welche würdet ihr intern zeigen?'], 'Was hat den Vorstand überzeugt – die Begeisterung oder der Beleg?', 'Diese Runde braucht keine Mails: „Präsentieren“ in der Kommandozentrale genügt. Harte Fragen für den Finanzvorstand: Was kostet das? Wer haftet, wenn es schiefgeht? Woher kommt diese Zahl?'),
    {
      id: 'ReserveZusatzmails', type: 'Reserve', eyebrow: 'Reserve · So kommen die Mails', title: 'Zusatzmails holt jede Person selbst.', visual: true,
      body: shot(['kommandozentrale-postfach-abrufen.png', 'Fenster „Postfach abrufen“ mit dem Abschnitt „Zusatzmails für gemeinsame Runden“ und je einem Knopf „Abrufen“ für Drill 6 bis 9']),
      notes: 'Oben rechts „Postfach abrufen“, dann unter „Zusatzmails für gemeinsame Runden“ die Runde zum Drill wählen: Drill 6 Angriff per Mail (2 Mails), Drill 7 Austricksen (2), Drill 8 „Braucht jeder Fall eine Freigabe?“ (9), Drill 9 Sortier-Wettbewerb (10). Drill 10 (Premiere) braucht keine Mails. Nur abrufen, wenn die Runde ausgerufen wird. Die Zusatzmails ändern nichts am Stand des Drills und lassen sich holen, sobald der Drill erreicht ist. Niemand muss etwas verschicken, und nichts geht ins Netz.'
    },
    {
      id: 'ReserveImmer', type: 'Reserve', eyebrow: 'Reserve · jederzeit', title: 'Noch Zeit? Drei Runden, die immer gehen.',
      body: grid([
        card('Zwei zeigen', `<p class="day-emphasis">Zwei von euch zeigen je 2 Minuten, was sie gebaut haben.</p>`, 'mint-card'),
        card('Claude prüft', `<p class="day-emphasis">„Welches Szenario fehlt noch in meinem Bau?“</p>`),
        card('Euer Haus', `<p class="day-emphasis">Einen eigenen Ablauf beschreiben – Claude schreibt den Steckbrief.</p>`, 'red-card')
      ], 'three'),
      notes: 'Details: docs/RESERVE_RUNDEN.md. „Zwei zeigen“ am liebsten mit Leuten, die etwas anderes gebaut haben als geplant. „Euer Haus“: Der Steckbrief kommt in MEINE_ERWEITERUNGEN.md und ist ein guter Vorlauf für Mittwoch.'
    },
    {
      id: 'AnhangWhiteboard', type: 'Anhang', eyebrow: 'Anhang · Whiteboard-Themen', title: 'Backlog für die Whiteboard-Session.',
      body: `<div class="day-backlog">${[
        ['Landkarte der Autonomie', 'Eigene Prozesse nach Risiko × Prüfbarkeit (Verifier’s Law): wo Freigabe, wo Fenster, wo autonom?'],
        ['Wer haftet?', 'Das Fenster lief ab, niemand griff ein: Agent, Mensch oder wer das Fenster festlegte?'],
        ['Freigabe-Müdigkeit', 'Zehn Freigaben am Tag werden zum Durchwinken. Stichprobe, Checkliste, Rotation?'],
        ['Vom Chat zum Betrieb', 'Niemand stößt mehr an: Auslöser, Wiederholung, Duplikate, Not-Aus.'],
        ['Rollen', 'Wem gehört ein Agent? Wie arbeiten viele Menschen mit vielen Agenten?'],
        ['Prüfer und Aufsicht', 'Was muss im Protokoll stehen, um es in einem Jahr zu erklären?']
      ].map(([title, text]) => `<div class="day-card"><h3>${title}</h3><p>${text}</p></div>`).join('')}</div>`,
      notes: 'Nur für dich. Ablauf-Vorschlag auf der nächsten Folie. Thema 1 = Verifier’s Law, Thema 2 knüpft an Drill 9 an, Thema 3 an Drill 8, Thema 5 an die offene Frage aus deinem Vortrag. VERIFIER’S LAW (Jason Wei, „Asymmetry of Verification and Verifier’s Law“, 2025; Folie in deinem Vortrag „Jede Aufgabe zuerst agentisch“): Aufgaben, deren Ergebnis sich leicht prüfen lässt, werden leicht delegierbar – Sudoku ja, „die beste Diät“ nein. Wer vorab einen Antwortschlüssel oder Testfälle schreibt („privilegierte Information“), macht eine schwer prüfbare Aufgabe billig prüfbar. Übertragung: Eine Antwort mit Vertrag, Tarifgeneration und Fundstelle ist leicht prüfbar; eine Kulanzentscheidung nicht. Genau das haben wir heute gebaut: Szenarien vorab, Belege aus dem Bestand, versiegelte Entscheidung.'
    },
    {
      id: 'AnhangAblauf', type: 'Anhang', eyebrow: 'Anhang · Whiteboard-Ablauf', title: '75 Minuten, vier Teile.',
      body: `<div class="day-flow"><div class="day-flow-step"><b>20 Min.</b><span>Landkarte<br>im Plenum</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>25 Min.</b><span>Automation Contract<br>pro Tisch</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>20 Min.</b><span>Galerierundgang</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>10 Min.</b><span>Abschluss,<br>Brücke zu Mittwoch</span></div></div>`,
      notes: 'Landkarte: zwei Achsen an die Wand (Risiko, Prüfbarkeit), jede Person klebt zwei eigene Prozesse. Die Prüfbarkeits-Achse ist Jason Weis Verifier’s Law: leicht prüfbar → leicht delegierbar; Frage an den Raum: Was bräuchtet ihr (Antwortschlüssel, Testfälle, Belege), damit ein Prozess auf der Achse nach rechts wandert? Contract: sechs Felder (Auslöser, Aktionen, Kontrollregel, Belege, Ausnahme, verantwortlicher Mensch) für einen Prozess pro Tisch. Galerie: Tische wandern, je eine Frage an jeden Contract. Abschluss: Was nehmt ihr als Regel mit? Welche externe Wirkung wäre bei euch heute schon verantwortbar?'
    },
    {
      id: 'MiTitel', type: 'Titel', eyebrow: 'Mittwoch · Eigener Fall', cover: true,
      body: `<div class="day-cover-title">VOM SYSTEM IN<br>DIE EIGENE FIRMA</div><div class="day-cover-sub">Eure Fragen von gestern. Eure eigenen Fälle.</div><div class="day-cover-ribbon">BRING YOUR OWN CASE</div>`,
      notes: 'ZEIT: 1 Minute. SAGEN: Gestern habt ihr ein agentisches System gebaut. Heute geht es darum, was davon in eure Firma passt. Erst eure Fragen von gestern, dann eure eigenen Fälle – ab 10 Uhr baut ihr, ich gehe rum.'
    },
    {
      id: 'MiAblauf', type: 'Zeitplan', eyebrow: 'Heute früh', title: 'Bis 10 Uhr: Fragen klären, Fall wählen.',
      body: `<div class="day-timeline">
        <div class="day-timeline-row"><strong>08:30</strong><em>Rückblick</em><span>Was bleibt von gestern?</span></div>
        <div class="day-timeline-row"><strong>08:45</strong><em>Eure Fragen</em><span>Deployment · Modelle · Server · Personas · Agenten-Dateien</span></div>
        <div class="day-timeline-row"><strong>09:35</strong><em>Eure Fälle</em><span>Use Cases auf der Matrix, einer pro Person</span></div>
        <div class="day-timeline-row"><strong>09:50</strong><em>Start</em><span>Steckbrief und ein Satz an Claude</span></div>
        <div class="day-timeline-row now"><strong>10:00</strong><em>Ihr baut</em><span>am eigenen Fall – ich gehe rum</span></div>
      </div>`,
      notes: 'ZEIT: 30 Sekunden. Der Plan ist ein Rahmen: Wenn eine Frage mehr Zeit braucht, kürzen wir bei den anderen.'
    },
    {
      id: 'MiRueckblick', type: 'Rückblick', eyebrow: 'Rückblick · Dienstag', title: 'Gestern in einem Bild.',
      body: `<div class="day-flow"><div class="day-flow-step"><b>6</b><span>Eingang:<br>Mensch sendet</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>7</b><span>Bestand:<br>belegter Entwurf</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>8</b><span>Freigabe der<br>Entscheidung</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>9</b><span>Automatisch mit<br>Eingriffsfenster</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>10</b><span>Vor dem<br>Vorstand</span></div></div>`,
      notes: 'ZEIT: 10–15 Minuten. FLIPCHART: zwei Spalten „Würde ich morgen nutzen“ und „Macht mir Sorgen“. Reihum ein Satz pro Person, du schreibst mit (Stichworte). Die Sorgen-Spalte ist die Brücke zu „Eure Fragen“. Merksatz von gestern: Der Agent bereitet vor, der Mensch entscheidet – und welche Werkzeuge ein Agent bekommt, ist eine Gestaltungsentscheidung.'
    },
    {
      id: 'MiFragen', type: 'Fragen', eyebrow: 'Eure Fragen von gestern', title: 'Womit fangen wir an?',
      body: `<div class="day-backlog">${[
        ['Wo läuft das Modell?', 'App, Schnittstelle, eigene Cloud, vertrauliche Ausführung, offene Modelle.'],
        ['Welche Modelle?', 'Große Sprachmodelle, kleine offene Modelle – und was danach kommt.'],
        ['Eigene Software betreiben', 'Vom Laptop auf den Server: was es wirklich braucht.'],
        ['Synthetische Personas', 'Testen ohne echte Kundendaten.'],
        ['Anweisungen für Agenten', 'CLAUDE.md, AGENTS.md und Design-Systeme.'],
        ['Zahlen für den Vorstand', 'Was der Probelauf gezählt hat – und was er nicht zeigt.']
      ].map(([title, text]) => `<div class="day-card"><h3>${title}</h3><p>${text}</p></div>`).join('')}</div>`,
      notes: 'ZEIT: 2 Minuten. Handzeichen: Jede Person darf zweimal die Hand heben. Die zwei, drei meistgewählten Themen zuerst, der Rest kürzer. Zu jedem Thema gibt es eine Folie; „Zahlen für den Vorstand“ nur auf Nachfrage mündlich: jede Zahl aus dem Protokoll, die Grenze der Aussage dazu, nichts Geschätztes.'
    },
    {
      id: 'MiDeployment', type: 'Frage', eyebrow: 'Eure Fragen · Deployment', title: 'Wo läuft das Modell? Fünf Stufen.',
      body: `<div class="day-flow"><div class="day-flow-step"><b>App</b><span>Claude Team /<br>Enterprise</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Schnittstelle</b><span>direkt beim<br>Anbieter</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Eigene Cloud</b><span>AWS · Google ·<br>Microsoft, EU-Region</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Vertraulich</b><span>verschlüsselt auch<br>beim Betreiber</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Offen, selbst</b><span>eigene Server,<br>eigener Betrieb</span></div></div>`,
      notes: 'ZEIT: 10 Minuten. FLIPCHART: zwei Achsen – nach oben „Fähigkeit“, nach rechts „Kontrolle“. Die Gruppe sagt, wo welche Stufe liegt; du zeichnest. Dann: Wo steht euer Haus heute? SAGEN: Links wenig Aufwand und die stärksten Modelle, man regelt es über Verträge (Datenverarbeitung, keine Nutzung zum Training, Speicherdauer). Mitte: die Modelle über die eigene Cloud – bestehende Verträge, Datenstandort EU. Vertrauliche Ausführung (z. B. privatemode.ai): Daten bleiben auch für den Betreiber verschlüsselt. Rechts: offene Modelle auf eigenen Servern – volle Kontrolle, aber weniger Fähigkeit und ihr betreibt alles selbst. Die ehrliche Frage ist selten „welches Modell“, sondern „welche Daten dürfen wohin – und wer unterschreibt das“.'
    },
    {
      id: 'MiModelle', type: 'Frage', eyebrow: 'Eure Fragen · Modelle', title: 'Nicht jede Aufgabe braucht das größte Modell.',
      body: grid([
        card('Große Sprachmodelle', `<p class="day-emphasis">Am fähigsten – für Denken, Planen, Code.</p>`, 'mint-card'),
        card('Kleine, offene Modelle', `<p class="day-emphasis">Günstig, selbst betreibbar – für enge, klare Aufgaben.</p>`),
        card('Was danach kommt', `<p class="day-emphasis">Weltmodelle: lernen, wie die Welt funktioniert – noch Forschung.</p>`, 'red-card')
      ], 'three'),
      notes: 'ZEIT: 8 Minuten. SAGEN: Gestern lief alles mit einem großen Modell (Claude Sonnet) – für Programmieren und mehrstufige Arbeit ist das heute die Messlatte. Kleine offene Modelle lohnen sich, wenn die Aufgabe eng und gut prüfbar ist (Sortieren, Extrahieren) oder die Daten das Haus nicht verlassen dürfen. Weltmodelle bzw. Ansätze wie JEPA (Yann LeCun) versuchen, nicht Text vorherzusagen, sondern ein Modell der Welt zu lernen – spannend, aber kein Werkzeug für eure nächsten zwölf Monate. Praxisregel: mit dem stärksten Modell anfangen, bis es funktioniert; dann prüfen, ob ein kleineres reicht. Keine Zahlen versprechen, die wir nicht gemessen haben.'
    },
    {
      id: 'MiServer', type: 'Frage', eyebrow: 'Eure Fragen · Eigene Software betreiben', title: 'Vom Laptop auf den Server.',
      body: grid([
        card('Leicht', `<p class="day-emphasis">Ein Server bei Hetzner oder in der eigenen Cloud – in einer Stunde.</p>`, 'mint-card'),
        card('Die eigentliche Arbeit', `<p>Anmeldung · geheime Schlüssel · Datensicherung · Protokoll · Updates · Datenschutz</p><p class="day-emphasis">Wer betreibt es nachts um drei?</p>`, 'red-card')
      ]),
      notes: 'ZEIT: 8 Minuten. FLIPCHART: die Checkliste gemeinsam füllen – was fehlt Pfefferminzia noch, bevor sie echte Kundschaft bedienen dürfte? (Anmeldung und Rollen, Schlüssel nicht im Code, Backups, Protokoll, Updates, Datenschutz-Folgenabschätzung, Betrieb und Bereitschaft.) SAGEN: Mit Claude ist Code schnell geschrieben; Betrieb, Sicherheit und Verantwortung bleiben. Für den Anfang: intern, mit erfundenen oder freigegebenen Daten, hinter der Firmenanmeldung – und ein Name, wer es betreibt.'
    },
    {
      id: 'MiPersonas', type: 'Frage', eyebrow: 'Eure Fragen · Synthetische Personas', title: 'Testen ohne echte Kundendaten.', visual: true,
      body: `<div class="day-shot" style="gap:24px"><img src="./assets/agentisch/personas.webp" alt="Persona-Karten" style="max-width:48%"><img src="./assets/agentisch/council.webp" alt="Persona-Stimmen mit Einwänden" style="max-width:48%"></div>`,
      notes: 'ZEIT: 8 Minuten. LIVE: data.sonaloop.com kurz zeigen. SAGEN: Synthetische Personas sind erfundene, aber stimmige Menschen mit Lebenslagen, Sprache, Widersprüchen. Wozu: (1) Use Cases testen, ohne echte Kundendaten zu verwenden – wie gestern bei Pfefferminzia, (2) Vielfalt prüfen: Funktioniert die Antwort auch für die Witwe, den Makler, den verärgerten Kunden? (3) Widerspruch holen: Personas können einer Idee widersprechen (rechts die Council-Ansicht). Grenze: Personas ersetzen keine echten Kundengespräche – sie machen die ersten Runden billiger. Für heute: Wer ab 10 Uhr baut, lässt sich von Claude erst ein paar Personas und Testfälle erfinden.'
    },
    {
      id: 'MiAgentenDateien', type: 'Frage', eyebrow: 'Eure Fragen · Anweisungen für Agenten', title: 'Eine Datei macht Claude zu eurem Kollegen.',
      body: grid([
        card('CLAUDE.md / AGENTS.md', `<p class="day-emphasis">Wer vor dir sitzt · was du darfst · was nie · wie wir arbeiten</p>`, 'mint-card'),
        card('Design-System', `<p class="day-emphasis">Eine gemeinsame Sprache für Oberfläche, Mensch und Agent.</p>`)
      ]),
      notes: 'ZEIT: 8 Minuten. LIVE: die CLAUDE.md von Pfefferminzia öffnen (Abschnitt 0 „So sprichst du“ und 3 „Was nur der Mensch tut“). SAGEN: Diese Datei hat Claude gestern zu eurem Tutor gemacht – mit Regeln wie „ein kleiner Schritt pro Nachricht“ und „senden tut nur der Mensch“. CLAUDE.md liest Claude Code, AGENTS.md ist das Gegenstück für andere Agenten; der Inhalt ist derselbe: Rolle, Zielgruppe, Grenzen, Arbeitsweise. Ein Design-System (Farben, Bausteine, Tonalität) sorgt dafür, dass Mensch und Agent dieselben Teile benutzen – wie gestern die Pfefferminzia-Farben in der Kommandozentrale und in der Vorstandspräsentation. Für heute: Eure erste Datei entsteht aus eurem Steckbrief.'
    },
    {
      id: 'MiMatrix', type: 'Eure Fälle', eyebrow: 'Eure Fälle', title: 'Wo lohnt es sich zu starten?',
      body: `<div class="day-grid two" style="grid-template-rows:1fr 1fr;height:100%">
        <div class="day-card"><h3>Viel Nutzen · schwer prüfbar</h3><p>Später – erst Belege und Prüfregeln bauen.</p></div>
        <div class="day-card mint-card"><h3>Viel Nutzen · leicht prüfbar</h3><p class="day-emphasis">Hier heute starten.</p></div>
        <div class="day-card"><h3>Wenig Nutzen · schwer prüfbar</h3><p>Liegen lassen.</p></div>
        <div class="day-card"><h3>Wenig Nutzen · leicht prüfbar</h3><p>Gut zum Üben.</p></div>
      </div>`,
      notes: 'ZEIT: 12 Minuten. FLIPCHART: die Matrix groß zeichnen (nach oben Nutzen, nach rechts Prüfbarkeit). Reihum nennt jede Person zwei Use Cases aus ihrem Alltag in einem Satz; du oder die Person selbst schreibt ein Stichwort mit Kürzel an die passende Stelle. Nachfragen: „Woran würdest du merken, dass der Agent sich geirrt hat?“ – das bestimmt die Prüfbarkeit (Verifier’s Law von gestern). Jede Person wählt einen Fall, möglichst oben rechts.'
    },
    {
      id: 'MiSteckbrief', type: 'Eure Fälle', eyebrow: 'Eure Fälle · Steckbrief', title: 'Sechs Fragen, bevor ihr baut.',
      body: `<div class="day-backlog">${[
        ['Auslöser', 'Was startet den Fall – eine Mail, ein Formular, ein Termin?'],
        ['Was darf der Agent?', 'Lesen, nachschlagen, entwerfen – und was nie?'],
        ['Wo entscheidet der Mensch?', 'Pflichtfreigabe oder Eingriffsfenster?'],
        ['Belege', 'Worauf stützt sich das Ergebnis – und wo sieht man das?'],
        ['Ausnahmen', 'Wann muss der Agent anhalten und fragen?'],
        ['Erfolg', 'Ein Beispiel, ein Gegenbeispiel – woran merken wir, dass es funktioniert?']
      ].map(([title, text]) => `<div class="day-card"><h3>${title}</h3><p>${text}</p></div>`).join('')}</div>`,
      notes: 'ZEIT: 5 Minuten. Das ist der Automation Contract von gestern in handlich. Nicht ausfüllen lassen – Claude fragt die sechs Fragen im Gespräch ab (nächste Folie). Zum Festhalten gibt es die Steckbrief-Vorlage in MEINE_ERWEITERUNGEN.md. Wichtig: nur erfundene oder freigegebene Daten.'
    },
    {
      id: 'MiLos', type: 'Start', eyebrow: 'Ab 10 Uhr · Ein Satz an Claude', title: 'Euer Fall, euer Tutor.',
      body: grid([
        card('Claude-App → Code → neue Sitzung', prompt('Leg in meinem Benutzerordner den Ordner mein-use-case an. Frag mich nacheinander die sechs Fragen des Steckbriefs: Auslöser, was du darfst, wo ich entscheide, Belege, Ausnahmen, Erfolg. Schreib daraus eine CLAUDE.md: Du fragst zuerst, ich entscheide. Dann erfinde Personas und Testfälle, und wir bauen einen Prototyp. Nur erfundene Daten.'), 'mint-card'),
        card('Wie gestern', `<p class="day-emphasis">Ihr entscheidet, Claude baut. Ich gehe rum.</p><p class="day-small">Keine echten Kunden- oder Firmendaten.</p>`)
      ]),
      notes: 'ZEIT: 3 Minuten. SAGEN: Neue Code-Sitzung, Benutzerordner, diesen Satz schreiben. Claude fragt euch zuerst – wie gestern. Wer keinen eigenen Fall hat, nimmt einen von der Matrix oder baut die Kommandozentrale weiter. Ab jetzt gehe ich rum.'
    },
  ];

  const agentisch = window.PFEFFERMINZIA_AGENTISCH_SLIDES || [];

  // Welche Folien zu welchem Deck gehören (index.html?deck=…). Ohne Angabe: gesamt.
  const deckIds = {
    gesamt: ['Titel', 'Team', 'Programm', 'Agenda', 'ZielVorstand', 'These', 'Fall', 'MCP', 'MCPWerkzeuge', 'Lernkonzept', 'LiveBeispiele', 'Kontrollen', 'Lernziele', 'Arbeitsrhythmus', 'Tempo', 'Whiteboard', 'Contract'],
    input: ['Titel', 'Team', 'Programm', 'Agenda', 'These', 'Fall', 'MCP', 'MCPWerkzeuge', 'LiveBeispiele', 'Architektur', 'Belege', 'Kontrollen', 'Zielbild', 'Lernziele', 'Arbeitsrhythmus', 'ZielVorstand', 'Mitnehmen', 'Lernkonzept', 'DrillRhythmus'],
    'drill-06': ['Drill6Start', 'Zeitplan-drill-06', 'Drill6Los', 'Drill6Cockpit', 'Drill6Auftrag', 'Aufholen', 'Reserve6', 'ReserveZusatzmails', 'ReserveImmer'],
    'drill-07': ['Drill7Start', 'Zeitplan-drill-07', 'Rueckblick6', 'Drill7Kontext', 'Drill7Auftrag', 'Aufholen', 'Reserve7', 'ReserveZusatzmails', 'ReserveImmer'],
    'drill-08': ['Drill8Start', 'Zeitplan-drill-08', 'Rueckblick7', 'Drill8Review', 'Drill8Auftrag', 'Aufholen', 'Reserve8', 'Reserve8Freigabe', 'ReserveZusatzmails', 'ReserveImmer'],
    'drill-09': ['Drill9Start', 'Zeitplan-drill-09', 'Rueckblick8', 'Drill9Sortierung', 'Drill9Fenster', 'Drill9Auftrag', 'Aufholen', 'Reserve9', 'ReserveZusatzmails', 'ReserveImmer'],
    'drill-10': ['Drill10Start', 'Zeitplan-drill-10', 'Rueckblick9', 'Drill10Vorstand', 'Drill10Auftrag', 'Reserve10', 'ReserveImmer'],
    abschluss: ['Zeitplan-abschluss', 'Whiteboard', 'Contract'],
    mittwoch: ['MiTitel', 'MiAblauf', 'MiRueckblick', 'MiFragen', 'MiDeployment', 'MiModelle', 'MiServer', 'MiPersonas', 'MiAgentenDateien', 'MiMatrix', 'MiSteckbrief', 'MiLos'],
    anhang: ['AnhangWhiteboard', 'AnhangAblauf', 'ReserveZusatzmails', 'Reserve6', 'Reserve7', 'Reserve8', 'Reserve8Freigabe', 'Reserve9', 'Reserve10', 'ReserveImmer'],
    agentisch: agentisch.map(slide => slide.id)
  };
  slides.push(zeitplan('abschluss'));
  const allSlides = [...slides, ...agentisch];
  const selectedIds = deckIds[deckName] || deckIds.gesamt;
  // ?handout=1 (für das PDF zum Verschicken): ohne die Folien, die nur die Lehrperson braucht (Reserve-Runden, Anhang).
  const handout = new URLSearchParams(window.location.search).has('handout');
  const selectedSlides = selectedIds
    .filter(id => !handout || !(id.startsWith('Reserve') || id.startsWith('Anhang')))
    .map(id => allSlides.find(slide => slide.id === id))
    .filter(Boolean);
  document.title = `Pfefferminzia · ${deckName === 'agentisch' ? 'Agentisch arbeiten' : deckName === 'gesamt' || !deckIds[deckName] ? 'Gesamtkontext' : deckName}`;
  // Fußzeile wie in Falks Folien für Montag («AI Studio · Tag 1 · Augmentation · Falk Uebernickel»).
  const footerLabel = deckName === 'agentisch'
    ? 'Arbeiten in agentischen Teams · Johannes Hötter'
    : deckName === 'mittwoch'
      ? 'AI Studio · Tag 3 · Eigener Fall · Johannes Hötter, Falk Uebernickel'
      : 'AI Studio · Tag 2 · Automation · Johannes Hötter';
  // Zurück zur Startseite mit allen Decks (wie «← Übersicht Tag 1» bei Falk); im PDF ausgeblendet.
  const homeLink = '<a class="day-home" href="decks.html">← Übersicht Tag 2</a>';

  function render(slide, index) {
    const bubbleText = slide.avatarBubble || (slide.id === 'AgentischTitel' ? 'Hi, ich bin Johannes.' : slide.study ? 'Nur dieser Drill. Versprochen.' : '');
    const avatar = johannesAvatar && (slide.cover || slide.avatar || slide.id.endsWith('Start') || slide.id === 'AgentischBruecke')
      ? `<div class="day-avatar-sticker ${slide.cover ? 'cover' : ''}">${johannesAvatar}${bubbleText ? `<div class="day-avatar-bubble">${bubbleText}</div>` : ''}</div>`
      : '';
    const head = `<div class="day-head"><div class="caption ${slide.study ? 'mint' : ''}">${slide.eyebrow}</div><img class="day-logo" src="${logo}" alt="Universität St.Gallen · Executive School"></div>`;
    const foot = slide.noFoot ? (deckName === 'agentisch' ? '' : homeLink) : `<div class="foot"><div>${footerLabel}</div><div>${slide.type} · <b>${String(index + 1).padStart(2, '0')} / ${selectedSlides.length}</b></div></div>${deckName === 'agentisch' ? '' : homeLink}`;
    // full: die Folie gestaltet die ganze Fläche selbst (Titel, These); cover: alte Titelfolie mit Figur.
    const frame = slide.full || slide.cover
      ? `<div class="day-frame">${head}${slide.body}${avatar}${foot}</div>`
      : `<div class="day-frame ${slide.visual ? 'visual' : ''}">${slide.study ? '<div class="day-stripe"></div>' : ''}${head}<div class="day-heading ${slide.tight ? 'tight' : ''}"><h2>${slide.title}</h2>${slide.subtitle ? `<p>${slide.subtitle}</p>` : ''}</div><div class="day-content">${slide.body}</div>${avatar}${slide.source ? `<div class="day-source">${slide.source}</div>` : ''}${foot}</div>`;
    return `<section data-id="${slide.id}">${frame}<aside class="notes"><p>${slide.notes}</p></aside></section>`;
  }

  sourceSlides.innerHTML = selectedSlides.map(render).join('');
})();
