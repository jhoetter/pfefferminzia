/* Johannes' talk "Jede Aufgabe zuerst agentisch" (June 2026), numbers as of November 2026, plus the start into the drills. No build step. */
(() => {
  const picture = (id, eyebrow, title, subtitle, file, caption) => ({
    id, type: 'Praxisbild', eyebrow, title, subtitle, visual: true,
    body: `<a class="day-evidence" href="./assets/agentisch/${file}.webp" target="_blank" rel="noopener" aria-label="${caption} in voller Größe öffnen"><img src="./assets/agentisch/${file}.webp" alt="${caption}"></a>`,
    notes: `${caption}. Aus Johannes’ PDF (Juni 2026); für Details das Originalbild öffnen.`
  });

  // Zahlen auf Stand November 2026, wie im Vortrag für Dr. Sthamer (26.11.2026).
  const hle = [
    ['GPT-4o<br>Nov 24', 2.7], ['Gemini 2.5 Pro<br>Jun 25', 21.6], ['Gemini 3 Pro<br>Nov 25', 37.5],
    ['Gemini 3.1 Pro<br>Anfang 26', 46.4], ['Claude Fable 5.2<br>Nov 26', 74.2]
  ];
  const hleChart = `<div class="day-benchmark-bars" style="grid-template-columns:repeat(${hle.length},1fr)">${hle.map(([label, value]) =>
    `<div class="day-benchmark-column"><span>${String(value).replace('.', ',')} %</span><div style="height:${Math.max(15, Math.round(value / 74.2 * 250))}px"></div><small style="text-align:center;white-space:normal">${label}</small></div>`
  ).join('')}</div>`;
  const metrChart = `<div class="day-metr"><div class="day-metr-number">3,6 <small>Monate</small></div><p>Verdopplungszeit des <strong>50%-Time-Horizon</strong> laut METR (Q4-Update vom 20. November 2026; 95-%-Intervall 2,1 bis 4,9 Monate).</p><div class="day-metr-track"><span>Mär 2025 · ≈ 1 h</span><span>Jan 2026 · ältere Aufgaben ausgereizt</span><span>Nov 2026 · bis zu 27 h*</span></div></div>`;

  window.PFEFFERMINZIA_AGENTISCH_SLIDES = [
    {
      id: 'AgentischTitel', type: 'Titel', eyebrow: 'Johannes Hötter · Impuls', cover: true,
      body: `<div class="day-cover-title">JEDE AUFGABE<br>ZUERST AGENTISCH</div><div class="day-cover-sub">Arbeiten in agentischen Teams.</div><div class="day-cover-ribbon">EIN MENSCH · VIELE AGENTEN</div>`,
      notes: 'Überführung des Originalvortrags „Arbeiten in Agentischen Teams“, Juni 2026. Der Inhalt bleibt ein persönlicher Praxisbericht.'
    },
    {
      id: 'AgentischProfil', type: 'Statement', eyebrow: 'Kurz zu mir · Stand Juni 2026',
      title: 'Kern AI gegründet. Verkauft. Wieder am Bauen.',
      subtitle: 'Gründungen sind mein Labor für neue Formen der Arbeit.',
      body: `<div class="day-hero-line">Johannes Hötter<br>Gründer &amp; Builder</div>`,
      notes: 'Originalfolie 2: Kern AI 2020 gegründet, 2025 verkauft. Angekündigte spätere Rollen bewusst nicht als gegenwärtige Fakten behaupten.'
    },
    {
      id: 'AgentischHLE', type: 'Diagramm', eyebrow: 'Humanity’s Last Exam · Stand November 2026',
      title: '2,7 → 74 %: ein starkes Signal, kein sauberer Zeitvergleich.',
      subtitle: 'Schwierige, geschlossene Expertenfragen. Letzter Wert: Herstellerangabe mit Werkzeugen.',
      body: hleChart,
      source: 'Balken 1–4: <a href="https://labs.scale.com/leaderboard/humanitys_last_exam" target="_blank" rel="noopener">Scale Labs HLE</a> · Balken 5: <a href="https://www.anthropic.com/claude-fable-and-mythos-5-2" target="_blank" rel="noopener">Anthropic, 9. Nov 2026 (mit Werkzeugen)</a> · ohne Werkzeuge 74,3 % laut <a href="https://artificialanalysis.ai/evaluations/humanitys-last-exam" target="_blank" rel="noopener">Artificial Analysis</a>',
      notes: 'Stand 25. November 2026. Claude Fable 5.2: 74,2 % „mit Werkzeugen“ laut Anthropic (Herstellerangabe, 9. Nov 2026); Artificial Analysis nennt 74,3 % (Max-Stufe, Fragenset nur Text, Werkzeugbedingung nicht angegeben). Die Balken 1–4 stammen aus der Scale-Rangliste (GPT-4o 2,7; Gemini 2.5 Pro 21,6; Gemini 3 Pro 37,5; Gemini 3.1 Pro 46,4) und vergleichen verschiedene Modelle verschiedener Hersteller, nicht eine Messreihe. Die Scale-Rangliste vom 17. Sept. 2026 kennt Fable 5.2 noch nicht. Der Wert hängt an Fragenset, Werkzeugen und Aufwandsstufe; deshalb die Überschrift „kein sauberer Zeitvergleich“. Wer tiefer einsteigen will: hier kann ich auf der Tonspur beliebig einstreuen (Benchmarks sind lösbar und Teil der Entwicklung, aber nicht die Realität im Büro).'
    },
    {
      id: 'AgentischMETR', type: 'Diagramm', eyebrow: 'METR · Task-Completion Time Horizon · Stand 20. November 2026',
      title: 'Der gemessene Aufgabenhorizont wächst schnell.',
      subtitle: 'Doppelt so lange Aufgaben etwa alle 3,6 Monate. Die Schätzung ist unsicher.',
      body: metrChart,
      source: '<a href="https://metr.org/blog/2026-11-20-q4-2026-capability-update/" target="_blank" rel="noopener">METR, Q4-2026 Capability Update</a> · *auf der prüfbaren Teilmenge der TH2-Aufgaben · nur 9 % der Zeitangaben aus echten Menschen-Messungen · Jan 2026: <a href="https://metr.org/blog/2026-1-29-time-horizon-1-1/" target="_blank" rel="noopener">Time Horizon 1.1</a>',
      notes: 'METR Q4-2026-Update (20. Nov 2026): Verdopplungszeit des 50%-Time-Horizon über die Aufgabensätze TH1.1 und TH2 etwa 3,61 Monate (≈110 Tage; 95-%-Intervall 2,08–4,93), vorher auf TH1.1 etwa 105 Tage. Auf der prüfbaren TH2-Teilmenge bis zu 27 Stunden für aktuelle öffentliche Spitzenmodelle. Zum Vergleich: Als der Time Horizon im März 2025 vorgestellt wurde, lag das beste Modell bei etwa einer Stunde; TH1.1 (Aufgaben bis 30 Stunden) war innerhalb eines Jahres ausgereizt. Die Unsicherheit ist groß: nur 9 % der Zeitangaben stammen aus direkten Menschen-Messungen, formale Baselines gibt es für 3 von 12 Aufgabenfamilien, das Intervall für die Spitzenmodelle ist sehr weit, und die schnellere TH2-Verdopplung (1,65 Monate) kann mit weniger vielfältigen Aufgaben zusammenhängen. Die Zeit bezeichnet, wie lange ein Mensch für die Aufgabe bräuchte, nicht wie lange die KI arbeitet.'
    },
    {
      id: 'AgentischPraxisKapitel', type: 'Kapitel', eyebrow: '01 · Aus der Praxis',
      title: 'Was hat sich für mich konkret verändert?',
      body: `<div class="day-hero-line">Weniger Übergaben.<br>Mehr Iteration.</div>`,
      notes: 'Originalfolie 6. Die folgenden Zahlen und Beispiele sind persönliche Erfahrung, keine allgemeine Wirksamkeitsstudie.'
    },
    {
      id: 'AgentischPraxis', type: 'Statement', eyebrow: 'Meine Praxis',
      title: 'Früher 15 Mitarbeitende. Heute ich und viele Agenten.',
      subtitle: 'Produktivität, Qualität und Kommunikations-Overhead neu erleben.',
      body: `<div class="day-hero-line">Ich führe Arbeit,<br>nicht nur Prompts.</div>`,
      notes: 'Originalfolie 7. Persönliche Erfahrung; die Zahl 15 bezeichnet Johannes’ früheres Team. Kein universeller Produktivitätsvergleich.'
    },
    picture('AgentischTokens', 'Aus der Praxis', 'Wie viele Token dabei durchlaufen',
      'Das Original-Dashboard macht die Größenordnung sichtbar.', 'token-usage', 'Token-Dashboard mit Nutzungsdiagrammen'),
    picture('AgentischVolvo', 'Aus der Praxis', 'Zwei Jahre KI-Kosten: ungefähr ein gebrauchter Volvo.',
      'Ein persönlicher Investmentmaßstab. Kein Budgetrezept.', 'volvo', 'Foto eines gebrauchten Volvo XC40'),
    {
      id: 'AgentischIterieren', type: 'Statement', eyebrow: 'Recommendation',
      title: 'Aufbauen. Abreißen. Besser neu bauen.',
      subtitle: 'Wenn Varianten billig werden, wird gutes Urteil wertvoller.',
      body: `<div class="day-hero-line">Mut zum zweiten Entwurf.</div>`,
      notes: 'Originalfolie 10. Das Hausbau-Bild als Arbeitsmuster: ausprobieren, prüfen, verwerfen. Nicht ungeprüft produktiv setzen.'
    },
    {
      id: 'AgentischGalerie', type: 'Kapitel', eyebrow: '01 · Aus der Praxis',
      title: 'Und ehrlich: Da entsteht viel.',
      subtitle: 'Ein Querschnitt aus Johannes’ Originalbeispielen.',
      body: `<div class="day-hero-line">Nicht erzählen.<br>Zeigen.</div>`,
      notes: 'Originalfolie 11. Die nächsten sechs Slides zeigen wieder die tatsächlichen Screenshots aus dem PDF statt sie in einen abstrakten Satz aufzulösen.'
    },
    picture('AgentischArchitektur', 'Aus der Praxis', 'Vom Prompt zum 3D-Werkzeug',
      'Ein visuelles Produkt als konkretes Ergebnis.', 'architecture', '3D-Hausansicht in einem Architekturwerkzeug'),
    picture('AgentischRisiko', 'Aus der Praxis', 'Auch Tabellen werden Arbeitsflächen.',
      'Risikoszenarien als bearbeitbares Artefakt.', 'risk-scenarios', 'Risikotabelle in einer Tabellenanwendung'),
    picture('AgentischThese', 'Aus der Praxis', 'Research und Storytelling gehören dazu.',
      'Die eigene Masterarbeit als Beispiel.', 'thesis', 'Präsentationsentwurf zur Masterarbeit'),
    picture('AgentischExpenses', 'Aus der Praxis', 'Operative Software: Ausgaben im Blick.',
      'Daten, Kategorien und Visualisierung in einer Oberfläche.', 'expenses', 'Ausgaben-Dashboard mit Tabelle und Diagrammen'),
    picture('AgentischMail', 'Aus der Praxis', 'E-Mail ist nicht bloß Textausgabe.',
      'Eine echte, bedienbare Arbeitsumgebung.', 'mail', 'E-Mail-Oberfläche mit Postfach und geöffnetem Thread'),
    picture('AgentischDrive', 'Aus der Praxis', 'Dokumente gehören in denselben Workflow.',
      'Dateien, Kontext und Weitergabe.', 'drive', 'Dateiablage mit Dokumentliste'),
    {
      id: 'AgentischPrinzip', type: 'Kapitel', eyebrow: '02 · Das Prinzip',
      title: 'Jede Aufgabe wird zuerst agentisch versucht. Jede.',
      body: `<div class="day-hero-line">Erst fragen, dann entscheiden.</div>`,
      notes: 'Originalfolie 18. Das ist eine Suchheuristik, keine Aufforderung, jede Entscheidung abzugeben.'
    },
    {
      id: 'AgentischFrage', type: 'Statement', eyebrow: 'Recommendation',
      title: 'Kann ich diesen Teil nicht mit KI lösen?',
      subtitle: 'Sobald etwas Struktur hat, kann ein Agent oft mit Code helfen.',
      body: `<div class="day-hero-line">Eine Frage vor jedem Schritt.</div>`,
      notes: 'Originalfolie 19. „Meist kann sie das auch noch besser als ich“ als persönliche Erfahrung einordnen; Prüfbarkeit bleibt Voraussetzung.'
    },
    {
      id: 'AgentischBeispiele', type: 'Inhalt', eyebrow: 'Drei laufende Beispiele',
      title: 'Zuerst gefragt, dann agentisch gelöst.',
      subtitle: 'Kein Experiment mehr, sondern laufender Betrieb bei mir.',
      body: `<div class="day-grid three">
        <div class="day-card mint-card"><h3>Google Ads</h3><p>Kampagnensteuerung an Claude übergeben.</p><p class="day-emphasis">CPC von 4,50&nbsp;€ auf 2,60&nbsp;€.</p></div>
        <div class="day-card"><h3>DWH &amp; Dashboards</h3><p>Unser Data Warehouse und interne Analytics-Dashboards entstehen mit Claude.</p></div>
        <div class="day-card mint-card"><h3>Release-Videos</h3><p>Produktvideos entstehen mit Claude, z.&nbsp;B. das <a href="https://www.privatemode.ai/de" target="_blank" rel="noopener">Privatemode-Decisions-Video</a>.</p></div>
      </div>`,
      notes: 'Konkrete, laufende Beispiele statt nur die Prinzip-Aussage. Zahlen sind persönliche Erfahrung, keine Fallstudie oder Werbeaussage für Dritte.'
    },
    picture('AgentischExposure', 'Das Prinzip', 'Welche Arbeit verändert sich?',
      'Die Originalfolie nutzt eine Job-Exposure-Treemap als Diskussionsanstoß.', 'exposure', 'Treemap zu Job-Exposure'),
    picture('AgentischCode', 'Das Prinzip', 'Der Agent arbeitet an echtem Code.',
      'Diffs und Tests machen den Eingriff überprüfbar.', 'code-review', 'Agenten-Session mit Code-Diff'),
    picture('AgentischTracker', 'Das Prinzip', 'Arbeit braucht Status und Eigentümer.',
      'Ein Tracker macht Agenten- und Menschenarbeit gemeinsam sichtbar.', 'tracker', 'Sonaloop-Aufgaben-Tracker'),
    {
      id: 'AgentischVerifier', type: 'Diagramm', eyebrow: 'Verifier’s Law', visual: true,
      title: 'Leicht überprüfbare Aufgaben werden leichter delegierbar.',
      subtitle: 'Vorab geschriebene Testfälle oder ein Antwortschlüssel machen eine schwer prüfbare Aufgabe günstig prüfbar.',
      body: `<a class="day-evidence" href="./assets/agentisch/verifiers-law.png" target="_blank" rel="noopener" aria-label="Streudiagramm zur Asymmetrie von Erzeugung und Prüfung in voller Größe öffnen"><img src="./assets/agentisch/verifiers-law.png" alt="Streudiagramm: Aufgaben nach Erzeugungs- und Prüfaufwand, mit und ohne privilegierte Information"></a>`,
      source: '<a href="https://www.jasonwei.net/blog/asymmetry-of-verification-and-verifiers-law" target="_blank" rel="noopener">Jason Wei, Asymmetry of Verification and Verifier’s Law (2025)</a>',
      notes: 'Wei: leicht erzeugbare, aber schwer prüfbare Aufgaben (Best diet) sind für RL kaum trainierbar; leicht prüfbare (Sudoku, Wettbewerbsmathe mit Antwortschlüssel) sehr wohl. Vorab Testfälle oder einen Answer Key schreiben verschiebt eine Aufgabe von schwer nach leicht prüfbar – „privilegierte Information“. Übertragung: eine gute Quellenangabe leistet für eine Kundenantwort dasselbe.'
    },
    {
      id: 'AgentischSystemKapitel', type: 'Kapitel', eyebrow: '03 · Größer gedacht',
      title: 'Warum jetzt System-Denken entscheidet.',
      body: `<div class="day-hero-line">Ein Prompt ist noch kein System.</div>`,
      notes: 'Originalfolie 25. Von der einzelnen Agenteninteraktion zum gemeinsamen Arbeits- und Qualitätssystem überleiten.'
    },
    {
      id: 'AgentischSystem', type: 'Inhalt', eyebrow: 'System-Denken ist Pflicht',
      title: 'Drei Bausteine halten Agentenarbeit zusammen.',
      body: `<div class="day-flow"><div class="day-flow-step"><b>Design-System</b><span>eine Sprache</span></div><div class="day-arrow">+</div><div class="day-flow-step"><b>Aufgaben-Tracker</b><span>sichtbare Zustände</span></div><div class="day-arrow">+</div><div class="day-flow-step"><b>Über Code hinaus</b><span>gemeinsame Arbeit</span></div></div>`,
      notes: 'Originalfolie 26. Drei Komponenten und ihre Rolle. Die nächste Folie zeigt das Design-System tatsächlich.'
    },
    picture('AgentischDesignSystem', 'Größer gedacht', 'Eine Sprache für Mensch und Agent.',
      'Das Sonaloop-Design-System als konkrete Quelle der Wahrheit.', 'design-system', 'Sonaloop-Design-System mit Komponenten und Farben'),
    {
      id: 'AgentischNeuBauen', type: 'Inhalt', eyebrow: 'Warum so viel möglich ist',
      title: 'Bestehendes neu bauen ≠ Neues erfinden.',
      body: `<div class="day-grid two"><div class="day-card"><h3>Bekanntes</h3><p class="day-emphasis">Die Form ist schon da.</p><p>Agenten können Struktur und Umsetzung rasch variieren.</p></div><div class="day-card mint-card"><h3>Neues</h3><p class="day-emphasis">Die Frage ist noch offen.</p><p>Ziel, Geschmack und Grenzen brauchen menschliches Urteil.</p></div></div>`,
      notes: 'Originalfolie 28. Cleanroom Engineering versus etwas Neues schaffen; nicht als harte Trennung, sondern als unterschiedliche Designarbeit.'
    },
    {
      id: 'AgentischSchnittstelle', type: 'Statement', eyebrow: 'Meine Produktregel',
      title: 'Ich baue keine Software ohne agentische Schnittstelle.',
      subtitle: 'API, MCP und CLI machen dieselben Funktionen für Mensch und Agent nutzbar.',
      body: `<div class="day-hero-line">API · MCP · CLI</div>`,
      notes: 'Originalfolie 29. Die Pfefferminzia-Kommandozentrale ist die praktische Brücke: Das Cockpit im Browser und Claude nutzen dasselbe Python-System.'
    },
    {
      id: 'AgentischQualitaet', type: 'Inhalt', eyebrow: 'Law of Amplification',
      title: 'Wenn Durchsatz ×100 wird: Wie hält Qualität mit?',
      subtitle: 'Die Zahl ist ein Gedankenexperiment, keine gemessene Prognose. Der Engpass wandert – er verschwindet nicht.',
      body: `<div class="day-flow"><div class="day-flow-step"><b>Erzeugen</b><span>wird ×100<br>schneller</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Prüfen</b><span>bleibt menschlich<br>begrenzt</span></div><div class="day-arrow">→</div><div class="day-flow-step"><b>Vertrauen</b><span>entsteht über Belege,<br>nicht über Tempo</span></div></div>`,
      notes: 'Originalfolie 30. Den 100-fachen Durchsatz als rhetorisches Szenario kennzeichnen. Frage: Welche Kontrollen skalieren, welche bleiben bewusst menschlich?'
    },
    picture('AgentischPersonas', 'Größer gedacht', 'Personas machen Unterschiede sichtbar.',
      'Nicht „der Nutzer“, sondern Menschen mit gegensätzlichen Lebenslagen.', 'personas', 'Persona-Karten verschiedener Berufe und Alltagssituationen'),
    picture('AgentischCouncil', 'Größer gedacht', 'Personas können Ideen widersprechen.',
      'Die Council-Ansicht zeigt Stimmen, Einwände und Belege.', 'council', 'Projektansicht mit Persona-Stimmen und Skepsis'),
    {
      id: 'AgentischSprache', type: 'Inhalt', eyebrow: 'Interface-Shift',
      title: 'Manchmal ist Zeigen schneller als Tippen.',
      subtitle: 'Von Tippen über Sprechen bis Zeigen: Kontext ersetzt Klicks.',
      body: `<div class="day-grid two">
        <div class="day-card mint-card"><h3>Sprache statt Maus</h3><p>Kontext und Absicht diktieren, statt in Menüs zusammenzusuchen.</p></div>
        <div class="day-card"><h3>Noch eine Stufe: Video</h3><p>Ich teile Bildschirmaufnahmen direkt mit Claude – <strong>capture.sonaloop.com</strong>.</p><p>Das Video ersetzt die Beschreibung.</p></div>
      </div>`,
      notes: 'Originalfolie 33. Persönliche Arbeitsweise, keine universelle Regel. Zugänglichkeit, Umgebungen und Textkorrektur mitdenken.'
    },
    {
      id: 'AgentischTeam', type: 'Statement', eyebrow: 'Offene Organisationsfrage',
      title: 'Heute ein Mensch, viele Agenten. Morgen?',
      subtitle: 'Wie arbeiten mehrere Menschen mit mehreren Agenten zusammen?',
      body: `<div class="day-hero-line">Wer koordiniert?<br>Wer verantwortet?</div>`,
      notes: 'Originalfolie 34. Diese Frage führt direkt zur Governance-Diskussion im Workshop.'
    },
    {
      id: 'AgentischBausteine', type: 'Inhalt', eyebrow: 'Das Raster für heute',
      title: 'Sechs Bausteine hat jedes agentische System.',
      subtitle: 'Wir bauen sie heute an einem Fall: der Post der Pfefferminzia Versicherungen.',
      body: `<div class="day-grid three" style="grid-template-rows:1fr 1fr">
        <div class="day-card"><h3>Eingänge</h3><p>Was hereinkommt: Mails von Kundinnen, Leistungsfälle, Schäden.</p></div>
        <div class="day-card"><h3>Wissen</h3><p>Was das System weiß: der Bestand von gestern, Verträge, 28 Tarifblätter.</p></div>
        <div class="day-card"><h3>Werkzeuge</h3><p>Was Claude tun darf: nachschlagen, To-do anlegen, Entwurf schreiben, Entscheidung vorlegen.</p></div>
        <div class="day-card mint-card"><h3>Kontrollen</h3><p>Wann etwas rausgehen darf. <strong>Das baut ihr selbst.</strong></p></div>
        <div class="day-card"><h3>Oberfläche</h3><p>Die Kommandozentrale: Hier seht, prüft und sendet der Mensch.</p></div>
        <div class="day-card"><h3>Protokoll</h3><p>Wer hat wann was getan, Mensch oder Claude.</p></div>
      </div>`,
      notes: 'ZEIT: ca. 4 Minuten. Die Bausteine sind das Raster für alle fünf Drills; jeder Drill rückt einige in den Fokus. Wichtigster Satz: Ein Werkzeug, das fehlt, ist eine Kontrolle. Im Ausgangsstand hat Claude kein Werkzeug, um zu senden oder freizugeben; das tut der Mensch in der Kommandozentrale. Wer Claude doch senden lassen will, baut sich das Werkzeug in der eigenen Kopie: eine bewusste Entscheidung, die das Protokoll dann auch zeigt.'
    },
    {
      id: 'AgentischKontrollen', type: 'Inhalt', eyebrow: 'Zwei Kontrollen',
      title: 'Wann darf eine Antwort das Haus verlassen?',
      subtitle: 'Die Sparte entscheidet, nicht Claude. Ihr baut daran in Drill 8 und 9.',
      body: `<div class="day-grid two">
        <div class="day-card mint-card"><span class="day-kicker">Drill 8 · Leben</span><h3>Pflichtfreigabe</h3><p>Claude legt eine Leistungsentscheidung vor: Ergebnis, Betrag, Fundstelle im Tarifblatt.</p><p class="day-emphasis">Ein Mensch gibt frei oder lehnt mit Begründung ab.</p></div>
        <div class="day-card"><span class="day-kicker">Drill 9 · Haftpflicht</span><h3>Eingriffsfenster</h3><p>Claude reicht die Antwort ein, sie wird eingeplant.</p><p class="day-emphasis">Geht nach 24 Stunden von selbst raus. Bis dahin kann man stoppen.</p></div>
      </div>`,
      notes: 'ZEIT: ca. 3 Minuten. Pflichtfreigabe ist wie das Vier-Augen-Prinzip: Freigegeben wird die Entscheidung, nicht der Text; beim Freigeben entsteht ein versiegelter Beleg. Eingriffsfenster ist wie eine Wiedervorlage, die von selbst läuft, wenn niemand eingreift; Claude darf bremsen, nie beschleunigen. Wer es tiefer will: Warum nicht alles automatisch? Warum nicht alles freigeben? Die Kosten der Prüfung gegen das Risiko. Die Übungsuhr wird vorgespult, damit niemand 24 Stunden wartet.'
    },
    {
      id: 'AgentischBruecke', type: 'Schluss', eyebrow: 'Nächster Schritt',
      title: 'Nimm eine Aufgabe und frag: Geht das agentisch?',
      subtitle: 'Und danach: Welchen Beleg brauche ich? Wer darf wirken?',
      body: `<div class="day-hero-line">Wo darf der Agent handeln?</div>`,
      notes: 'Originalfolie 35 mit dem Call to Action. Für diesen Workshop: direkt zur Pfefferminzia und den zwei Kontrollen (Pflichtfreigabe, Eingriffsfenster) überleiten. Kontakt laut Original-PDF: Johannes Hötter, LinkedIn und E-Mail.'
    },
    {
      id: 'AgentischStartHeute', type: 'Inhalt', eyebrow: 'Jetzt seid ihr dran',
      title: 'So startet ihr heute: zwei Schritte in der Claude-App.',
      subtitle: 'Den Ordner pfefferminzia von gestern nicht löschen: Claude holt nur das Neue, eure Ergebnisse bleiben.',
      body: `<div class="day-grid two">
        <div class="day-card mint-card"><span class="day-kicker">Schritt 1 · neue Sitzung im Ordner pfefferminzia</span><h3>Stand holen</h3><p class="day-emphasis">„Hol mit git pull den neuesten Stand und starte die Kommandozentrale. Ich bin in Drill 6.“</p><p class="day-small">Den Ordner <strong>pfefferminzia</strong> wählen, nicht tag1 darin. Häkchen bei <strong>Worktree</strong> weg, Modus <strong>Auto</strong>. Fragt die App nach Vertrauen: Ja.</p></div>
        <div class="day-card"><span class="day-kicker">Schritt 2 · noch eine neue Sitzung, gleicher Ordner</span><h3>Loslegen</h3><p class="day-emphasis">„Weiter mit Drill 6.“</p><p class="day-small">Erst in dieser Sitzung hat Claude seine Werkzeuge. Wieder ohne <strong>Worktree</strong>; fragt die App nach Vertrauen: Ja.</p></div>
      </div>`,
      source: 'Gestern nicht dabei? Schritt 1 in einer Sitzung im Benutzerordner: „Klone https://github.com/jhoetter/pfefferminzia in den Ordner pfefferminzia in meinem Benutzerordner und starte die Kommandozentrale. Ich bin in Drill 6.“ Dann Schritt 2.',
      notes: 'Nichts löschen, nicht neu klonen: Gestern lag die Sitzung im Unterordner tag1, heute im Ordner pfefferminzia darüber. Claude holt in Schritt 1 den neuen Stand mit git pull; blockieren eigene Änderungen von gestern, legt Claude sie beiseite und holt sie danach zurück (tag1/meine-ergebnisse bleibt ohnehin unberührt). Dann richtet Claude die Kommandozentrale ein und startet sie. Die Werkzeuge erscheinen erst in einer neuen Sitzung, deshalb Schritt 2. Rechts unter Umgebung darf kein Worktree stehen; in einer Nebenkopie hält Claude an und sagt das. Drill 6 beginnt um 10:00.'
    }
  ];
})();
