const app = document.getElementById("app");
const navHost = document.getElementById("navigation");
const toastHost = document.getElementById("toast");

const NAV_GROUPS = [
  ["MAIN", [
    ["Dashboard", "⌂", "Laboratory overview and recent activity"],
    ["Virtual Experiments", "⚗", "Browse interactive chemistry modules"]
  ]],
  ["EXPERIMENTS", [
    ["Acid-Base Titration", "🧪", "Add titrant and observe the pH curve"],
    ["pH Simulator", "🌡", "Explore pH, indicators, and hydrogen concentration"],
    ["Chemical Reaction Simulator", "⚗", "Study balanced reactions and observations"]
  ]],
  ["TOOLS", [
    ["Molar Mass Calculator", "⚖", "Calculate formula mass with an element breakdown"],
    ["Chemical Equation Balancer", "⇄", "Balance equations and verify atom counts"],
    ["Scientific Graphs", "▥", "Plot and export experimental data"]
  ]],
  ["DATA & REPORTS", [
    ["Laboratory Notebook", "▤", "Save and manage experiment notes"],
    ["Chemistry Quiz", "?", "Test chemistry knowledge with instant feedback"],
    ["Reports", "▧", "Prepare a printable academic lab report"],
    ["Settings", "⚙", "Set student and institution details"]
  ]]
];

const PAGE_META = {
  "Dashboard": ["ChemLab Dashboard", "Your interactive virtual chemistry laboratory"],
  "Virtual Experiments": ["Virtual Experiments", "Choose a simulation to begin"],
  "Acid-Base Titration": ["Acid-Base Titration Lab", "Interactive strong acid–strong base simulation"],
  "pH Simulator": ["pH Simulator", "Explore the pH scale and hydrogen ion concentration"],
  "Chemical Reaction Simulator": ["Chemical Reaction Simulator", "Ten educational reactions with observations"],
  "Molar Mass Calculator": ["Molar Mass Calculator", "Formula parsing with IUPAC atomic masses"],
  "Chemical Equation Balancer": ["Chemical Equation Balancer", "Balance equations and verify conservation of atoms"],
  "Scientific Graphs": ["Scientific Graph Generator", "Plot and export your experimental data"],
  "Laboratory Notebook": ["Digital Laboratory Notebook", "Your entries are saved in this browser"],
  "Chemistry Quiz": ["Chemistry Quiz", "Practice with questions from the course"],
  "Reports": ["PDF Report Generator", "Prepare a print-ready academic report"],
  "Settings": ["Settings", "Personalize your ChemLab workspace"]
};

const STORE = {
  history: "chemlab.web.history",
  notebook: "chemlab.web.notebook",
  settings: "chemlab.web.settings",
  quiz: "chemlab.web.quiz"
};
let elements = {};
let reactions = [];
let questions = [];
let activePage = "Dashboard";
let selectedReaction = 0;
let selectedNoteId = null;
let titrantVolume = 0;
let titrationConfig = {
  acid: "HCl (Hydrochloric acid)",
  acidVolume: 25,
  acidMolarity: .1,
  base: "NaOH (Sodium hydroxide)",
  baseMolarity: .1,
  indicator: "Phenolphthalein",
  drop: 1
};
let phValue = 7;
let quizSession = null;
let molarResult = null;
let balanceResult = null;
let chartSvg = "";
let reportPreview = null;
let toastTimer;

const readStore = (key, fallback) => {
  try { return JSON.parse(localStorage.getItem(key)) ?? fallback; }
  catch { return fallback; }
};
const writeStore = (key, value) => localStorage.setItem(key, JSON.stringify(value));
const esc = value => String(value ?? "").replace(/[&<>"']/g, char => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
})[char]);
const history = () => readStore(STORE.history, []);

function logActivity(module, detail) {
  const entries = history();
  entries.unshift({ module, detail, date: new Date().toLocaleString() });
  writeStore(STORE.history, entries.slice(0, 60));
}

function toast(message) {
  toastHost.textContent = message;
  toastHost.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastHost.classList.remove("show"), 2600);
}

function mountNavigation() {
  navHost.innerHTML = NAV_GROUPS.map(([group, pages]) => `
    <div class="nav-group">
      <div class="nav-heading">${esc(group)}</div>
      ${pages.map(([name, icon]) => `
        <button class="nav-link" data-page="${esc(name)}">
          <span class="nav-icon">${icon}</span><span>${esc(name)}</span>
        </button>`).join("")}
    </div>`).join("");
}

function navigate(page) {
  activePage = page;
  document.querySelectorAll(".nav-link").forEach(button => {
    button.classList.toggle("active", button.dataset.page === page);
  });
  document.getElementById("sidebar").classList.remove("open");
  renderPage();
}

function header(title, subtitle = "") {
  return `<header class="page-header"><h1>${esc(title)}</h1><p>${esc(subtitle)}</p></header>`;
}

function sectionTitle(title) {
  return `<div class="section-heading"><h2>${esc(title)}</h2></div>`;
}

function button(text, action, style = "") {
  return `<button type="button" class="btn ${style}" data-action="${esc(action)}">${text}</button>`;
}

function tile(page, icon, title, description) {
  return `<button class="tile" data-page="${esc(page)}">
    <span class="tile-icon">${icon}</span><strong>${esc(title)}</strong>
    <span>${esc(description)}</span>
  </button>`;
}

function renderPage() {
  const [title, subtitle] = PAGE_META[activePage] || [activePage, ""];
  const views = {
    "Dashboard": renderDashboard,
    "Virtual Experiments": renderExperiments,
    "Acid-Base Titration": renderTitration,
    "pH Simulator": renderPh,
    "Chemical Reaction Simulator": renderReactions,
    "Molar Mass Calculator": renderMolarMass,
    "Chemical Equation Balancer": renderBalancer,
    "Scientific Graphs": renderGraphs,
    "Laboratory Notebook": renderNotebook,
    "Chemistry Quiz": renderQuiz,
    "Reports": renderReports,
    "Settings": renderSettings
  };
  const content = (views[activePage] || renderDashboard)();
  app.innerHTML = `${header(title, subtitle)}${content}`;
}

function renderDashboard() {
  const activity = history();
  const savedNotes = readStore(STORE.notebook, []);
  const cards = [
    ["Acid-Base Titration", "🧪", "Acid-Base Titration", "Interactive burette, live curve, and equivalence-point calculation."],
    ["pH Simulator", "🌡", "pH Simulator", "Explore pH values, indicators, and hydrogen ion concentration."],
    ["Chemical Reaction Simulator", "⚗", "Reaction Simulator", "Explore ten reactions with balanced equations and observations."],
    ["Molar Mass Calculator", "⚖", "Molar Mass Calculator", "Calculate formula mass, including nested groups."],
    ["Chemical Equation Balancer", "⇄", "Equation Balancer", "Balance chemical equations and check atom counts."],
    ["Scientific Graphs", "▥", "Scientific Graphs", "Plot and export line, scatter, bar, or area charts."],
    ["Laboratory Notebook", "▤", "Lab Notebook", "Record procedures, observations, calculations, and conclusions."],
    ["Chemistry Quiz", "?", "Chemistry Quiz", "Review chemistry topics with instant feedback."],
    ["Reports", "▧", "PDF Reports", "Prepare a formatted report ready to print or save as PDF."]
  ];
  return `<div class="page-content">
    <section class="hero">
      <div><h2>Welcome to ChemLab</h2>
        <p>Your Interactive Virtual Chemistry Laboratory</p>
        <p class="eyebrow">B.Sc. Chemistry · Academic Edition</p>
        <button class="btn" data-page="Virtual Experiments">Open Experiments →</button></div>
      <div class="hero-stats">
        <div class="hero-stat"><strong>${activity.length}</strong><span>Activities</span></div>
        <div class="hero-stat"><strong>9</strong><span>Learning modules</span></div>
        <div class="hero-stat"><strong>${questions.length || 35}</strong><span>Quiz questions</span></div>
      </div>
    </section>
    ${sectionTitle("Laboratory Overview")}
    <div class="stats-grid">
      <div class="stat-card"><span class="stat-icon">🧪</span><div><strong>${activity.length}</strong><span>Experiments and activities</span></div></div>
      <div class="stat-card"><span class="stat-icon">▤</span><div><strong>${savedNotes.length}</strong><span>Notebook entries</span></div></div>
      <div class="stat-card"><span class="stat-icon">⚗</span><div><strong>${reactions.length || 10}</strong><span>Example reactions</span></div></div>
      <div class="stat-card"><span class="stat-icon">?</span><div><strong>${questions.length || 35}</strong><span>Quiz questions</span></div></div>
    </div>
    ${sectionTitle("Quick Access")}
    <div class="tile-grid">${cards.map(item => tile(...item)).join("")}</div>
    ${sectionTitle("Recent Activity")}
    <section class="panel"><div class="panel-body">
      ${activity.length ? `<div class="history-list">${activity.slice(0, 5).map(entry => `
        <div class="history-item"><span><strong>${esc(entry.module)}</strong> — ${esc(entry.detail)}</span><time>${esc(entry.date)}</time></div>`).join("")}</div>`
        : `<div class="empty">No activity yet. Open a module to get started.</div>`}
    </div></section>
    <p class="notice">Safety notice: ChemLab is an educational simulation. Values are illustrative and are not actual laboratory measurements.</p>
  </div>`;
}

function renderExperiments() {
  const modules = [
    ["Acid-Base Titration", "🧪", "Acid-Base Titration", "Add titrant drop by drop and follow the pH curve."],
    ["pH Simulator", "🌡", "pH Simulator", "Visualize the pH scale and classify solutions."],
    ["Chemical Reaction Simulator", "⚗", "Reaction Simulator", "Review verified example reactions and observations."],
    ["Molar Mass Calculator", "⚖", "Molar Mass Calculator", "Calculate the molar mass of common and complex formulas."],
    ["Chemical Equation Balancer", "⇄", "Equation Balancer", "Balance equations and verify conservation of mass."],
    ["Scientific Graphs", "▥", "Scientific Graphs", "Create charts from experimental data."]
  ];
  return `<div class="page-content">${sectionTitle("Available Experiments")}<div class="tile-grid">${modules.map(item => tile(...item)).join("")}</div></div>`;
}

const ACIDS = [
  ["HCl (Hydrochloric acid)", 1], ["H2SO4 (Sulfuric acid)", 2],
  ["CH3COOH (Acetic acid)", 1], ["HNO3 (Nitric acid)", 1]
];
const BASES = [
  ["NaOH (Sodium hydroxide)", 1], ["KOH (Potassium hydroxide)", 1],
  ["Ca(OH)2 (Calcium hydroxide)", 2], ["NH3 (Ammonia)", 1]
];
const indicators = {
  "Phenolphthalein": ["#fafafa", "#ff69b4", 8.2, 10],
  "Methyl Orange": ["#ff4500", "#ffd700", 3.1, 4.4],
  "Methyl Red": ["#ff0000", "#ffff00", 4.4, 6.2],
  "Litmus": ["#ff0000", "#0000ff", 5, 8],
  "Universal Indicator": ["#ff4500", "#6a0dad", 4, 10]
};

function phAtVolume(ma, va, mb, vb, acidValency = 1, baseValency = 1) {
  const acidMoles = ma * va * acidValency / 1000;
  const baseMoles = mb * vb * baseValency / 1000;
  const totalLitres = (va + vb) / 1000;
  if (!totalLitres) return 7;
  const excess = acidMoles - baseMoles;
  if (Math.abs(excess) < 1e-12) return 7;
  if (excess > 0) return Math.max(0, -Math.log10(excess / totalLitres));
  return Math.min(14, 14 + Math.log10((-excess) / totalLitres));
}

function makeSvgChart(points, labels = ["Volume added (mL)", "pH"]) {
  const width = 680, height = 250, left = 48, right = 18, top = 16, bottom = 40;
  const innerW = width - left - right, innerH = height - top - bottom;
  const xMax = Math.max(1, ...points.map(point => point[0]));
  const coords = points.map(([x, y]) => `${left + x / xMax * innerW},${top + (14 - y) / 14 * innerH}`).join(" ");
  const grids = [0, 2, 4, 6, 8, 10, 12, 14].map(value => {
    const y = top + (14 - value) / 14 * innerH;
    return `<line class="chart-grid" x1="${left}" y1="${y}" x2="${width - right}" y2="${y}"/><text class="chart-label" x="${left - 8}" y="${y + 4}" text-anchor="end">${value}</text>`;
  }).join("");
  return `<svg class="chart" viewBox="0 0 ${width} ${height}" role="img" aria-label="pH curve">
    ${grids}<line class="chart-grid" x1="${left}" y1="${top}" x2="${left}" y2="${height - bottom}"/>
    <polyline class="chart-line" points="${coords}"/>
    <text class="chart-label" x="${width / 2}" y="${height - 8}" text-anchor="middle">${labels[0]}</text>
    <text class="chart-label" transform="translate(14 ${height / 2}) rotate(-90)" text-anchor="middle">${labels[1]}</text>
  </svg>`;
}

function renderTitration() {
  const acidOptions = ACIDS.map(([name]) => `<option ${name === titrationConfig.acid ? "selected" : ""}>${esc(name)}</option>`).join("");
  const baseOptions = BASES.map(([name]) => `<option ${name === titrationConfig.base ? "selected" : ""}>${esc(name)}</option>`).join("");
  const indicatorOptions = Object.keys(indicators).map(name => `<option ${name === titrationConfig.indicator ? "selected" : ""}>${name}</option>`).join("");
  const points = [];
  const { acid, acidVolume, acidMolarity, base, baseMolarity, indicator, drop } = titrationConfig;
  const acidValency = (ACIDS.find(item => item[0] === acid) || [null, 1])[1];
  const baseValency = (BASES.find(item => item[0] === base) || [null, 1])[1];
  const endpoint = acidMolarity * acidVolume * acidValency / (baseMolarity * baseValency);
  for (let i = 0; i <= 80; i++) {
    const volume = i * Math.max(1, titrantVolume, endpoint * 1.3) / 80;
    points.push([volume, phAtVolume(acidMolarity, acidVolume, baseMolarity, volume, acidValency, baseValency)]);
  }
  const ph = phAtVolume(acidMolarity, acidVolume, baseMolarity, titrantVolume, acidValency, baseValency);
  const [acidIndicatorColor, baseIndicatorColor, , transitionHigh] = indicators[indicator];
  const indicatorColor = ph >= transitionHigh ? baseIndicatorColor : acidIndicatorColor;
  const flaskColor = ph < 4 ? "#8B0000" : ph < 6 ? "#CC5500" : ph < 7.5 ? "#006600" : ph < 9 ? "#0055AA" : "#4B0082";
  const buretteFillHeight = Math.max(4, 102 * (1 - Math.min(titrantVolume, 50) / 50));
  const liquidLevel = .55 + Math.min(titrantVolume / Math.max(endpoint, 1), 1) * .14;
  const liquidSurface = 260 - liquidLevel * 76;
  const dropActive = titrantVolume > 0;
  const atEndpoint = Math.abs(titrantVolume - endpoint) < .6;
  const status = !titrantVolume ? "Ready" : atEndpoint ? "Endpoint reached" : titrantVolume > endpoint ? "Excess titrant" : "Titrating...";
  return `<div class="page-content">
    <div class="panel-grid">
      <section class="panel"><div class="panel-head">Experiment Setup</div><div class="panel-body">
        <form id="titration-form">
          <div class="field"><label>Acid (in flask)</label><select name="acid">${acidOptions}</select></div>
          <div class="form-grid">
            <div class="field"><label>Acid volume (mL)</label><input name="acidVolume" type="number" value="${acidVolume}" min="0.1" step="0.1" required></div>
            <div class="field"><label>Acid concentration (mol/L)</label><input name="acidMolarity" type="number" value="${acidMolarity}" min="0.0001" step="any" required></div>
          </div>
          <div class="field"><label>Base (in burette)</label><select name="base">${baseOptions}</select></div>
          <div class="form-grid">
            <div class="field"><label>Base concentration (mol/L)</label><input name="baseMolarity" type="number" value="${baseMolarity}" min="0.0001" step="any" required></div>
            <div class="field"><label>Indicator</label><select name="indicator">${indicatorOptions}</select></div>
          </div>
          <div class="field"><label>Titrant volume per drop (mL)</label><select name="drop">${[.5, 1, 2, 5].map(value => `<option value="${value}" ${value === drop ? "selected" : ""}>${value.toFixed(1)}</option>`).join("")}</select></div>
          <div class="button-row">
            ${button("Add Titrant Drop", "add-drop")}
            ${button("Run Auto-Titration", "auto-titrate", "secondary")}
            ${button("Reset", "reset-titration", "ghost")}
          </div>
        </form>
      </div></section>
      <div>
        <section class="panel"><div class="panel-head">Virtual Apparatus</div><div class="panel-body">
          <div class="titration-visual">
            <svg class="titration-svg" viewBox="0 0 540 290" role="img" aria-label="Animated burette dripping titrant into an indicator-filled conical flask">
              <defs>
                <clipPath id="titration-flask-clip"><path d="M250 182 L250 205 L198 247 Q193 257 207 260 H333 Q347 257 342 247 L290 205 L290 182 Z"/></clipPath>
                <linearGradient id="titration-burette-liquid" x1="0" x2="1" y1="0" y2="1">
                  <stop offset="0" stop-color="#2378e8"/><stop offset="1" stop-color="#003399"/>
                </linearGradient>
              </defs>
              <rect width="540" height="290" rx="10" fill="#08142d"/>
              <g class="apparatus-labels" fill="#cbd7eb" font-size="12" font-family="Segoe UI, Arial, sans-serif">
                <text x="270" y="16" text-anchor="middle">Burette · ${esc(base.split(" (")[0])}</text>
                <text x="270" y="282" text-anchor="middle">Acid + indicator</text>
                <text x="379" y="110" text-anchor="middle">Thermometer</text>
              </g>
              <rect x="258" y="30" width="24" height="102" rx="2" fill="#0a1a40" stroke="#00d4ff" stroke-width="2"/>
              <rect x="260" y="31" width="20" height="${buretteFillHeight}" fill="url(#titration-burette-liquid)"/>
              <g stroke="#e0b040" stroke-width="1">
                ${[0, 1, 2, 3, 4].map(i => `<line x1="270" y1="${39 + i * 21}" x2="282" y2="${39 + i * 21}"/>`).join("")}
              </g>
              <g fill="#cbd7eb" font-size="9" font-family="Segoe UI, Arial, sans-serif">
                ${[0, 5, 10, 15, 20].map((value, i) => `<text x="288" y="${42 + i * 21}">${value}</text>`).join("")}
              </g>
              <line x1="270" y1="132" x2="270" y2="158" stroke="#00d4ff" stroke-width="3"/>
              <line x1="260" y1="140" x2="280" y2="140" stroke="#e0b040" stroke-width="3"/>
              <line x1="270" y1="158" x2="270" y2="180" stroke="#00d4ff" stroke-width="2"/>
              ${dropActive ? `<ellipse class="titration-drop" cx="270" cy="164" rx="4" ry="7" fill="#00d4ff"/>` : ""}
              <g>
                <rect x="373" y="129" width="12" height="82" rx="6" fill="#102044" stroke="#9bb5df" stroke-width="2"/>
                <circle cx="379" cy="218" r="11" fill="#b42318" stroke="#9bb5df" stroke-width="2"/>
                <rect x="377" y="170" width="4" height="45" fill="#e05252"/>
                <text x="379" y="122" text-anchor="middle" fill="#e0b040" font-size="11">T</text>
              </g>
              <g clip-path="url(#titration-flask-clip)">
                <path d="M198 ${liquidSurface} Q270 ${liquidSurface - 5} 342 ${liquidSurface} L350 270 H190 Z" fill="${flaskColor}" opacity=".88"/>
                <path d="M210 ${liquidSurface} Q270 ${liquidSurface - 4} 330 ${liquidSurface}" fill="none" stroke="#aaeeff" stroke-width="2"/>
                <circle class="flask-bubble bubble-one" cx="242" cy="232" r="4"/>
                <circle class="flask-bubble bubble-two" cx="286" cy="240" r="3"/>
                <circle class="flask-bubble bubble-three" cx="309" cy="225" r="3"/>
              </g>
              <path d="M250 182 L250 205 L198 247 Q193 257 207 260 H333 Q347 257 342 247 L290 205 L290 182" fill="none" stroke="#00d4ff" stroke-width="3"/>
              <line x1="250" y1="182" x2="290" y2="182" stroke="#00d4ff" stroke-width="3"/>
              <g class="titration-stirrer" stroke="#e0b040" stroke-width="3" stroke-linecap="round">
                <line x1="245" y1="231" x2="295" y2="231"/>
                <line x1="270" y1="209" x2="270" y2="251" opacity=".65"/>
              </g>
              <text x="270" y="271" text-anchor="middle" fill="#e0b040" font-size="11">${titrantVolume.toFixed(1)} mL added</text>
            </svg>
          </div>
          <div class="form-grid">
            <div class="result"><span class="muted-on-blue">Volume added</span><h3>${titrantVolume.toFixed(2)} mL</h3></div>
            <div class="result"><span class="muted-on-blue">Current pH</span><h3>${titrantVolume ? ph.toFixed(2) : "—"}</h3><span class="indicator-dot" style="background:${indicatorColor}"></span></div>
            <div class="result"><span class="muted-on-blue">Equivalence volume</span><h3>${endpoint.toFixed(2)} mL</h3></div>
            <div class="result"><span class="muted-on-blue">Status</span><h3>${status}</h3></div>
          </div>
          <div class="notice">The simulation assumes complete dissociation for a strong acid–strong base titration.</div>
        </div></section>
        <section class="panel" style="margin-top:14px"><div class="panel-head">Live Titration Curve</div><div class="panel-body">${makeSvgChart(points)}</div></section>
      </div>
    </div>
  </div>`;
}

function colorForPh(ph) {
  const palette = ["#ff0000", "#ff1500", "#ff3300", "#ff6600", "#ff9900", "#ffcc00", "#ccff00",
    "#00cc00", "#009900", "#006600", "#0066cc", "#0033cc", "#0000ff", "#3300cc", "#660099"];
  return palette[Math.max(0, Math.min(14, Math.floor(ph)))];
}

function renderPhResult(value = phValue) {
  const classification = value < 7 ? "Acidic" : value > 7 ? "Basic" : "Neutral";
  const color = colorForPh(value);
  const h = Math.pow(10, -value);
  const markerPosition = Math.max(0, Math.min(14, value)) / 14 * 100;
  const scale = Array.from({ length: 15 }, (_, i) =>
    `<button type="button" title="pH ${i}" style="background:${colorForPh(i)}" data-action="set-ph" data-value="${i}">${i}</button>`).join("");
  return `<div class="result">
    <div class="form-grid"><div><span class="muted-on-blue">Classification</span><h3>${classification}</h3></div>
      <div><span class="muted-on-blue">Hydrogen ion concentration</span><h3>${h.toExponential(3)} mol/L</h3></div></div>
    <div class="ph-scale-wrap" aria-label="pH scale with current value marked">
      <div class="ph-scale-marker" style="left:clamp(7px, ${markerPosition}%, calc(100% - 7px))" aria-hidden="true">
        <span class="ph-marker-label">pH ${value.toFixed(2)}</span><span class="ph-marker-stem"></span><span class="ph-marker-arrow"></span>
      </div>
      <div class="ph-scale">${scale}</div>
    </div>
    <p class="muted-on-blue">Universal indicator estimate for pH ${value.toFixed(2)}.</p>
    <span class="indicator-dot" style="background:${color}"></span>
  </div>`;
}

function renderPh() {
  const presets = [["Battery acid", .5], ["Lemon juice", 2.3], ["Vinegar", 3], ["Coffee", 5],
    ["Pure water", 7], ["Sea water", 8.1], ["Soap solution", 9.5], ["Bleach", 12.5]];
  return `<div class="page-content panel-grid">
    <section class="panel"><div class="panel-head">pH Input</div><div class="panel-body">
      <form id="ph-form">
        <div class="field"><label for="ph-value">Enter pH value (0–14)</label><input id="ph-value" name="ph" type="number" min="0" max="14" step="0.1" value="${phValue}" required></div>
        <div class="button-row"><button class="btn" type="submit">Analyze pH</button></div>
      </form>
      <h3 class="gold">Quick Presets</h3>
      <div class="button-row">${presets.map(([name, value]) => `<button class="btn secondary" data-action="set-ph" data-value="${value}">${esc(name)}</button>`).join("")}</div>
      <div class="notice">pH = −log₁₀[H⁺]. Values shown are educational estimates.</div>
    </div></section>
    <section class="panel"><div class="panel-head">pH Visualization</div><div class="panel-body">
      ${renderPhResult()}
      <div class="result"><h3>Scientific explanation</h3>
        <p class="muted-on-blue">A pH below 7 is acidic, pH 7 is neutral, and pH above 7 is basic. Each pH unit represents a tenfold change in hydrogen ion concentration.</p>
      </div>
    </div></section>
  </div>`;
}

function renderReactions() {
  const selected = reactions[selectedReaction] || {};
  const list = reactions.map((reaction, index) => `
    <button class="list-card ${index === selectedReaction ? "selected" : ""}" data-action="select-reaction" data-index="${index}">
      <strong>${esc(reaction.name)}</strong><small>${esc(reaction.type)} · ${esc(reaction.balanced_equation)}</small>
    </button>`).join("");
  const fields = [
    ["Balanced equation", selected.balanced_equation], ["Conditions", selected.conditions],
    ["Observations", selected.observations], ["Explanation", selected.explanation],
    ["Reaction type", selected.type_detail], ["Safety note", selected.safety]
  ];
  return `<div class="page-content panel-grid">
    <section class="panel"><div class="panel-head">Select a Reaction</div><div class="panel-body card-list">${list}</div></section>
    <section class="panel"><div class="panel-body reaction-detail">
      ${selected.name ? `<h2>${esc(selected.name)}</h2>${fields.map(([label, text]) => `
        <h3>${esc(label)}</h3><p>${esc(text || "Not available")}</p>`).join("")}` : `<div class="empty">No reactions loaded.</div>`}
    </div></section>
  </div>`;
}

function normalizeFormulaText(formula) {
  return formula.replace(/[₀-₉]/g, digit => String("₀₁₂₃₄₅₆₇₈₉".indexOf(digit)));
}

function parseFormula(formula) {
  const source = normalizeFormulaText(formula.trim());
  if (!source) throw new Error("Enter a chemical formula.");
  let index = 0;
  const readNumber = () => {
    let digits = "";
    while (index < source.length && /\d/.test(source[index])) digits += source[index++];
    return digits ? Number(digits) : 1;
  };
  const parseGroup = nested => {
    const composition = {};
    while (index < source.length) {
      const char = source[index];
      if (char === ")" || char === "]") {
        if (!nested) throw new Error("Unexpected closing bracket.");
        return composition;
      }
      if (char === "(" || char === "[") {
        const close = char === "(" ? ")" : "]";
        index++;
        const child = parseGroup(true);
        if (source[index] !== close) throw new Error("Mismatched brackets in formula.");
        index++;
        const multiplier = readNumber();
        for (const [symbol, count] of Object.entries(child)) {
          composition[symbol] = (composition[symbol] || 0) + count * multiplier;
        }
        continue;
      }
      if (!/[A-Z]/.test(char)) throw new Error(`Unexpected character '${char}' in formula.`);
      let symbol = source[index++];
      while (index < source.length && /[a-z]/.test(source[index])) symbol += source[index++];
      if (!elements[symbol]) throw new Error(`Unknown element symbol: ${symbol}`);
      const count = readNumber();
      composition[symbol] = (composition[symbol] || 0) + count;
    }
    if (nested) throw new Error("A closing bracket is missing.");
    return composition;
  };
  const composition = parseGroup(false);
  if (index !== source.length) throw new Error("Could not parse the complete formula.");
  return composition;
}

function calculateMass(formula) {
  const composition = parseFormula(formula);
  const breakdown = Object.keys(composition).sort().map(symbol => {
    const element = elements[symbol];
    return { symbol, name: element.name, count: composition[symbol],
      atomicMass: element.atomic_mass, contribution: element.atomic_mass * composition[symbol] };
  });
  return { formula, total: breakdown.reduce((sum, item) => sum + item.contribution, 0), breakdown };
}

function renderMolarMass() {
  const result = molarResult;
  const renderAtom = item => {
    const symbol = esc(item.symbol);
    const atomicNumber = Number(elements[item.symbol].atomic_number);
    const electronCount = Math.min(atomicNumber, 8);
    const orbits = [{ rx: 55, ry: 20, angle: 0 }, { rx: 40, ry: 15, angle: 60 }, { rx: 45, ry: 18, angle: 120 }];
    const electrons = Array.from({ length: electronCount }, (_, index) => {
      const orbit = orbits[index % orbits.length];
      const phase = (index * 360 / electronCount + (index % 3) * 24) % 360;
      const duration = 4 + (index % 3) * 1.4;
      return `<g transform="rotate(${orbit.angle} 80 80)"><circle class="atom-electron" cx="${80 + orbit.rx}" cy="80" r="3.5" fill="#00d4ff">
        <animateTransform attributeName="transform" type="rotate" from="${phase} 80 80" to="${phase + 360} 80 80" dur="${duration}s" repeatCount="indefinite"/>
      </circle></g>`;
    }).join("");
    const orbitMarkup = orbits.map(orbit =>
      `<ellipse cx="80" cy="80" rx="${orbit.rx}" ry="${orbit.ry}" transform="rotate(${orbit.angle} 80 80)"/>`).join("");
    return `<article class="atom-card">
      <h4>${esc(item.name)} <span>(${symbol})</span></h4>
      <svg class="atom-svg" viewBox="0 0 160 160" role="img" aria-label="${esc(item.name)} atom showing ${electronCount} electron markers">
        <g class="atom-orbits">${orbitMarkup}</g>
        <circle cx="80" cy="80" r="22" fill="#001a33"/><circle cx="80" cy="80" r="16" fill="#002244"/>
        <circle cx="80" cy="80" r="11" fill="#003366"/><circle cx="80" cy="80" r="9" fill="#004488" stroke="#00d4ff"/>
        <text class="atom-symbol" x="80" y="84" text-anchor="middle">${symbol}</text>
        ${electrons}
      </svg>
      <p>Atomic number: ${atomicNumber} · ${electronCount} electron markers</p>
    </article>`;
  };
  return `<div class="page-content panel-grid">
    <section class="panel"><div class="panel-head">Enter Chemical Formula</div><div class="panel-body">
      <form id="molar-form">
        <div class="field"><label for="formula">Formula</label><input id="formula" name="formula" value="${esc(result?.formula || "")}" placeholder="e.g. H2O or Ca(OH)2" required></div>
        <button class="btn" type="submit">Calculate Molar Mass</button>
      </form>
      <h3 class="gold">Quick Examples</h3>
      <div class="button-row">${["H2O", "CO2", "H2SO4", "NaCl", "Ca(OH)2", "C6H12O6", "Al2(SO4)3"].map(formula =>
        `<button class="btn secondary" data-action="molar-example" data-formula="${formula}">${formula}</button>`).join("")}</div>
      <div class="notice">Supports nested parentheses and standard element symbols.</div>
    </div></section>
    <section class="panel"><div class="panel-head">Calculation Result</div><div class="panel-body">
      ${result ? `<div class="result"><h3>${esc(result.formula)}</h3><strong>${result.total.toFixed(4)} g/mol</strong></div>
        <h3 class="gold">Element Breakdown</h3>
        <div class="table-wrap"><table><thead><tr><th>Symbol</th><th>Element</th><th>Count</th><th>Atomic mass</th><th>Contribution</th></tr></thead>
        <tbody>${result.breakdown.map(item => `<tr><td>${esc(item.symbol)}</td><td>${esc(item.name)}</td><td>${item.count}</td><td>${item.atomicMass}</td><td>${item.contribution.toFixed(4)}</td></tr>`).join("")}</tbody>
        <tfoot><tr><th colspan="4">Total molar mass</th><th>${result.total.toFixed(4)} g/mol</th></tr></tfoot></table></div>
        <p class="muted-on-blue">Calculation: Σ (atomic mass × number of atoms), using the project’s IUPAC atomic-mass data.</p>
        <div class="atom-visualization"><h3 class="gold">Atomic Structure Visualization</h3>
          <div class="atom-grid">${result.breakdown.slice(0, 4).map(renderAtom).join("")}</div>
          ${result.breakdown.length > 4 ? `<p class="muted-on-blue">Showing the first four elements in this formula.</p>` : ""}
        </div>`
        : `<div class="empty">Enter a formula to see its molar mass and element-by-element calculation.</div>`}
    </div></section>
  </div>`;
}

function splitEquation(equation) {
  const match = equation.replace(/→/g, "->").match(/^(.*?)\s*(?:->|=>|=)\s*(.*?)$/);
  if (!match) throw new Error("Use an arrow such as H2 + O2 -> H2O.");
  const splitSide = side => side.split("+").map(part => {
    const term = part.trim().replace(/^\d+\s*/, "");
    if (!term) throw new Error("One side of the equation is empty.");
    return normalizeFormulaText(term);
  });
  const left = splitSide(match[1]);
  const right = splitSide(match[2]);
  if (!left.length || !right.length) throw new Error("Add compounds on both sides of the arrow.");
  return { left, right };
}

function gcd(a, b) { return b ? gcd(b, a % b) : Math.abs(a); }

function balanceChemicalEquation(equation) {
  const { left, right } = splitEquation(equation);
  const compounds = [...left, ...right];
  if (compounds.length < 2) throw new Error("Enter at least two compounds.");
  const compositions = compounds.map(parseFormula);
  const atomNames = [...new Set(compositions.flatMap(comp => Object.keys(comp)))].sort();
  const matrix = atomNames.map(atom => compositions.map((comp, i) =>
    (i < left.length ? 1 : -1) * (comp[atom] || 0)));
  const rows = matrix.map(row => [...row]);
  const rowCount = rows.length, colCount = compounds.length;
  const pivots = [];
  let pivotRow = 0;
  for (let col = 0; col < colCount && pivotRow < rowCount; col++) {
    let best = pivotRow;
    for (let row = pivotRow + 1; row < rowCount; row++) {
      if (Math.abs(rows[row][col]) > Math.abs(rows[best][col])) best = row;
    }
    if (Math.abs(rows[best][col]) < 1e-10) continue;
    [rows[pivotRow], rows[best]] = [rows[best], rows[pivotRow]];
    const divisor = rows[pivotRow][col];
    rows[pivotRow] = rows[pivotRow].map(value => value / divisor);
    for (let row = 0; row < rowCount; row++) {
      if (row === pivotRow) continue;
      const factor = rows[row][col];
      rows[row] = rows[row].map((value, j) => value - factor * rows[pivotRow][j]);
    }
    pivots.push(col);
    pivotRow++;
  }
  const pivotSet = new Set(pivots);
  const free = Array.from({ length: colCount }, (_, i) => i).filter(i => !pivotSet.has(i));
  if (!free.length) throw new Error("This equation has no non-zero balance.");
  if (free.length > 4) throw new Error("This equation has multiple solution families. Try a simpler reaction.");

  const verify = coeffs => atomNames.every((_, row) =>
    Math.abs(matrix[row].reduce((sum, value, col) => sum + value * coeffs[col], 0)) < 1e-7);
  const rationalize = values => {
    const direction = values.some(value => value < 0) ? -1 : 1;
    const normalized = values.map(value => value * direction);
    if (normalized.some(value => value <= 1e-10)) return null;
    for (let scale = 1; scale <= 10000; scale++) {
      const coeffs = normalized.map(value => Math.round(value * scale));
      if (coeffs.some(value => value <= 0)) continue;
      if (!verify(coeffs)) continue;
      const common = coeffs.reduce(gcd);
      return coeffs.map(value => value / common);
    }
    return null;
  };

  let answer = null;
  const assignment = Array(colCount).fill(0);
  const search = (depth) => {
    if (answer) return;
    if (depth < free.length) {
      for (let value = 1; value <= 8 && !answer; value++) {
        assignment[free[depth]] = value;
        search(depth + 1);
      }
      return;
    }
    for (let r = 0; r < pivots.length; r++) {
      const col = pivots[r];
      assignment[col] = -free.reduce((sum, freeCol) => sum + rows[r][freeCol] * assignment[freeCol], 0);
    }
    answer = rationalize(assignment);
  };
  search(0);
  if (!answer) throw new Error("Could not find positive integer coefficients for this equation.");
  const formatSide = (side, offset) => side.map((formula, index) => {
    const coeff = answer[offset + index];
    return `${coeff === 1 ? "" : coeff}${formula}`;
  }).join(" + ");
  const counts = atomNames.map(atom => ({
    atom,
    left: compositions.slice(0, left.length).reduce((sum, comp, i) => sum + (comp[atom] || 0) * answer[i], 0),
    right: compositions.slice(left.length).reduce((sum, comp, i) => sum + (comp[atom] || 0) * answer[left.length + i], 0)
  }));
  return { equation: `${formatSide(left, 0)} → ${formatSide(right, left.length)}`, counts };
}

function renderBalancer() {
  return `<div class="page-content panel-grid">
    <section class="panel"><div class="panel-head">Enter Equation</div><div class="panel-body">
      <form id="balance-form">
        <div class="field"><label for="equation">Unbalanced equation</label><input id="equation" name="equation" value="${esc(balanceResult?.input || "")}" placeholder="H2 + O2 -> H2O" required></div>
        <button class="btn" type="submit">Balance Equation</button>
      </form>
      <h3 class="gold">Example Equations</h3>
      <div class="button-row">${["H2 + O2 -> H2O", "Fe + O2 -> Fe2O3", "Al + HCl -> AlCl3 + H2", "C3H8 + O2 -> CO2 + H2O"].map(equation =>
        `<button class="btn secondary" data-action="balance-example" data-equation="${esc(equation)}">${esc(equation)}</button>`).join("")}</div>
      <div class="notice">The browser version balances equations using element-count conservation.</div>
    </div></section>
    <section class="panel"><div class="panel-head">Balanced Result</div><div class="panel-body">
      ${balanceResult ? `<div class="result"><h3>${esc(balanceResult.equation)}</h3><span>Atom counts are equal on both sides.</span></div>
        <div class="table-wrap" style="margin-top:12px"><table><thead><tr><th>Element</th><th>Reactants</th><th>Products</th><th>Balanced</th></tr></thead>
        <tbody>${balanceResult.counts.map(row => `<tr><td>${esc(row.atom)}</td><td>${row.left}</td><td>${row.right}</td><td>${row.left === row.right ? "✓" : "—"}</td></tr>`).join("")}</tbody></table></div>`
        : `<div class="empty">Balance an equation to see its smallest whole-number coefficients and atom-count check.</div>`}
    </div></section>
  </div>`;
}

function renderGraphs() {
  return `<div class="page-content panel-grid">
    <section class="panel"><div class="panel-head">Graph Data</div><div class="panel-body">
      <form id="graph-form">
        <div class="field"><label>Chart title</label><input name="title" value="Experiment Data"></div>
        <div class="field"><label>X values (comma-separated)</label><input name="x" value="0, 5, 10, 15, 20" required></div>
        <div class="field"><label>Y values (comma-separated)</label><input name="y" value="1, 1.5, 7, 12, 13" required></div>
        <div class="form-grid">
          <div class="field"><label>Graph type</label><select name="type"><option>Line</option><option>Scatter</option><option>Bar</option><option>Area</option></select></div>
          <div class="field"><label>X-axis label</label><input name="xlabel" value="X axis"></div>
        </div>
        <div class="field"><label>Y-axis label</label><input name="ylabel" value="Y axis"></div>
        <div class="button-row"><button class="btn" type="submit">Generate Graph</button>${button("Download PNG", "download-graph", "secondary")}</div>
      </form>
    </div></section>
    <section class="panel"><div class="panel-head">Graph Preview</div><div class="panel-body" id="graph-preview">
      ${chartSvg || `<div class="empty">Enter data and generate a graph preview.</div>`}
    </div></section>
  </div>`;
}

function makeDataChart(xs, ys, type, title, xlabel, ylabel) {
  const width = 720, height = 370, left = 62, right = 18, top = 36, bottom = 52;
  const plotW = width - left - right, plotH = height - top - bottom;
  const minX = Math.min(0, ...xs), maxX = Math.max(...xs) || 1;
  const minY = Math.min(0, ...ys), maxY = Math.max(...ys) || 1;
  const x = value => left + ((value - minX) / (maxX - minX || 1)) * plotW;
  const y = value => top + plotH - ((value - minY) / (maxY - minY || 1)) * plotH;
  const grid = Array.from({ length: 5 }, (_, i) => {
    const yy = top + plotH * i / 4;
    const val = maxY - (maxY - minY) * i / 4;
    return `<line class="chart-grid" x1="${left}" y1="${yy}" x2="${width - right}" y2="${yy}"/><text class="chart-label" x="${left - 8}" y="${yy + 4}" text-anchor="end">${val.toPrecision(3)}</text>`;
  }).join("");
  const points = xs.map((value, i) => `${x(value)},${y(ys[i])}`).join(" ");
  let marks;
  if (type === "Bar") {
    const barW = plotW / xs.length * .55;
    marks = xs.map((value, i) => `<rect x="${x(value) - barW / 2}" y="${y(ys[i])}" width="${barW}" height="${top + plotH - y(ys[i])}" fill="#c9922a"/>`).join("");
  } else {
    marks = type === "Area" ? `<polygon points="${x(xs[0])},${top + plotH} ${points} ${x(xs[xs.length - 1])},${top + plotH}" fill="#c9922a33"/>` : "";
    if (type === "Line" || type === "Area") marks += `<polyline class="chart-line" points="${points}"/>`;
    marks += xs.map((value, i) => `<circle cx="${x(value)}" cy="${y(ys[i])}" r="4" fill="#c9922a"/>`).join("");
  }
  return `<svg class="chart" viewBox="0 0 ${width} ${height}" role="img" aria-label="${esc(title)}">
    <text class="chart-label" x="${width / 2}" y="20" text-anchor="middle" font-weight="700">${esc(title)}</text>${grid}${marks}
    <text class="chart-label" x="${width / 2}" y="${height - 10}" text-anchor="middle">${esc(xlabel)}</text>
    <text class="chart-label" transform="translate(15 ${height / 2}) rotate(-90)" text-anchor="middle">${esc(ylabel)}</text>
  </svg>`;
}

function renderNotebook() {
  const entries = readStore(STORE.notebook, []);
  const editing = entries.find(entry => entry.id === selectedNoteId) || {};
  return `<div class="page-content panel-grid">
    <section class="panel"><div class="panel-head">Saved Entries</div><div class="panel-body">
      <div class="button-row">${button("New Entry", "new-note")}</div>
      <div class="card-list" style="margin-top:12px">${entries.length ? entries.map(entry => `
        <button class="list-card ${entry.id === selectedNoteId ? "selected" : ""}" data-action="edit-note" data-id="${entry.id}">
          <strong>${esc(entry.title || "Untitled")}</strong><small>${esc(entry.date || "")}</small>
        </button>`).join("") : `<div class="empty">No saved entries yet.</div>`}</div>
    </div></section>
    <section class="panel"><div class="panel-head">${editing.id ? "Edit Notebook Entry" : "New Notebook Entry"}</div><div class="panel-body">
      <form id="notebook-form">
        <input type="hidden" name="id" value="${esc(editing.id || "")}">
        <div class="form-grid">
          <div class="field"><label>Experiment title</label><input name="title" value="${esc(editing.title || "")}" required></div>
          <div class="field"><label>Date</label><input name="date" type="date" value="${esc(editing.date || new Date().toISOString().slice(0, 10))}" required></div>
        </div>
        ${[
          ["objective", "Objective"], ["apparatus", "Apparatus & Materials"],
          ["procedure", "Procedure / Simulation Steps"], ["observations", "Observations & Results"],
          ["calculations", "Calculations"], ["conclusion", "Conclusion"]
        ].map(([name, label]) => `<div class="field"><label>${label}</label><textarea name="${name}">${esc(editing[name] || "")}</textarea></div>`).join("")}
        <div class="button-row"><button class="btn" type="button" data-action="save-note">Save Entry</button>${editing.id ? button("Delete Entry", "delete-note", "danger") : ""}</div>
      </form>
    </div></section>
  </div>`;
}

function renderQuiz() {
  if (!quizSession) {
    const categories = [...new Set(questions.map(question => question.category))].sort();
    return `<div class="page-content"><section class="panel" style="max-width:760px;margin:auto">
      <div class="panel-head">Start a Quiz</div><div class="panel-body">
        <p class="muted-on-blue">Choose a topic or use all categories. Questions are shuffled for each attempt.</p>
        <div class="field"><label>Category</label><select id="quiz-category"><option value="All">All categories</option>${categories.map(cat => `<option>${esc(cat)}</option>`).join("")}</select></div>
        <div class="field"><label>Number of questions</label><select id="quiz-count"><option>10</option><option>20</option><option value="all">All available (${questions.length})</option></select></div>
        <button class="btn" data-action="start-quiz">Start Quiz</button>
      </div></section>
      <section class="panel" style="max-width:760px;margin:14px auto 0"><div class="panel-head">Previous Scores</div>
      <div class="panel-body">${renderQuizHistory()}</div></section></div>`;
  }
  if (quizSession.finished) {
    const percent = Math.round(quizSession.score / quizSession.items.length * 100);
    return `<div class="page-content"><section class="panel" style="max-width:760px;margin:auto">
      <div class="panel-head">Quiz Complete</div><div class="panel-body">
        <div class="result"><h3>Your score: ${quizSession.score} / ${quizSession.items.length} (${percent}%)</h3></div>
        <p class="muted-on-blue">${percent >= 70 ? "Great work—keep practicing!" : "Review the explanations and try again."}</p>
        <div class="button-row">${button("Try Again", "start-quiz")}${button("Back to Quiz Menu", "end-quiz", "secondary")}</div>
      </div></section></div>`;
  }
  const question = quizSession.items[quizSession.index];
  const progress = (quizSession.index / quizSession.items.length) * 100;
  return `<div class="page-content"><section class="panel" style="max-width:860px;margin:auto">
    <div class="panel-head">Question ${quizSession.index + 1} of ${quizSession.items.length} · ${esc(question.category)}</div>
    <div class="panel-body">
      <div class="progress-track"><div class="progress-fill" style="width:${progress}%"></div></div>
      <h2 style="color:white;margin:20px 0">${esc(question.question)}</h2>
      <div>${question.options.map((option, index) => {
        const answerState = quizSession.chosen === null ? "" :
          option === question.answer ? "correct" : index === quizSession.chosen ? "wrong" : "";
        return `<button class="quiz-option ${answerState}" data-action="answer-quiz" data-index="${index}" ${quizSession.chosen !== null ? "disabled" : ""}>${String.fromCharCode(65 + index)}. ${esc(option)}</button>`;
      }).join("")}</div>
      ${quizSession.chosen !== null ? `<div class="notice"><strong>${quizSession.items[quizSession.index].options[quizSession.chosen] === question.answer ? "Correct!" : "Not quite."}</strong> ${esc(question.explanation)}</div>
        <div class="button-row">${button(quizSession.index === quizSession.items.length - 1 ? "See Results" : "Next Question", "next-question")}</div>` : ""}
    </div></section></div>`;
}

function renderQuizHistory() {
  const scores = readStore(STORE.quiz, []);
  if (!scores.length) return `<div class="empty">No quiz attempts recorded in this browser.</div>`;
  return `<div class="history-list">${scores.slice(0, 5).map(score =>
    `<div class="history-item"><span>${esc(score.category)} — ${score.score}/${score.total} (${score.percent}%)</span><time>${esc(score.date)}</time></div>`).join("")}</div>`;
}

function renderReports() {
  const report = reportPreview || {};
  return `<div class="page-content panel-grid equal">
    <section class="panel report-controls"><div class="panel-head">Report Details</div><div class="panel-body">
      <form id="report-form">
        <div class="form-grid">
          <div class="field"><label>Student name</label><input name="student" value="${esc(report.student || settingValues().student || "")}" required></div>
          <div class="field"><label>Institution</label><input name="institution" value="${esc(report.institution || settingValues().institution || "")}"></div>
        </div>
        <div class="form-grid">
          <div class="field"><label>Experiment title</label><input name="title" value="${esc(report.title || "Acid-Base Titration")}" required></div>
          <div class="field"><label>Date</label><input name="date" type="date" value="${esc(report.date || new Date().toISOString().slice(0, 10))}"></div>
        </div>
        ${[
          ["objective", "Objective"], ["theory", "Theory"], ["observations", "Observations"],
          ["calculations", "Calculations"], ["results", "Results"], ["conclusion", "Conclusion"]
        ].map(([name, label]) => `<div class="field"><label>${label}</label><textarea name="${name}">${esc(report[name] || "")}</textarea></div>`).join("")}
        <div class="button-row"><button class="btn" type="submit">Preview Report</button>${button("Print / Save PDF", "print-report", "secondary")}</div>
      </form>
    </div></section>
    <section class="panel report-preview"><div class="panel-head">Print Preview</div><div class="panel-body">
      <article class="report-paper" id="report-paper">
        <h2>ChemLab — Virtual Chemistry Laboratory</h2>
        <p><strong>Student:</strong> ${esc(report.student || "Student name")} &nbsp; <strong>Institution:</strong> ${esc(report.institution || "Institution")}</p>
        <p><strong>Experiment:</strong> ${esc(report.title || "Experiment title")} &nbsp; <strong>Date:</strong> ${esc(report.date || new Date().toLocaleDateString())}</p>
        ${[
          ["Objective", report.objective], ["Theory", report.theory], ["Observations", report.observations],
          ["Calculations", report.calculations], ["Results", report.results], ["Conclusion", report.conclusion]
        ].filter(([, text]) => text).map(([label, text]) => `<h3>${label}</h3><p>${esc(text).replace(/\n/g, "<br>")}</p>`).join("")}
        <p class="report-footnote">Educational simulation report. Values are not actual laboratory measurements.</p>
      </article>
    </div></section>
  </div>`;
}

function settingValues() {
  return readStore(STORE.settings, { student: "", institution: "", decimals: "4" });
}

function renderSettings() {
  const settings = settingValues();
  return `<div class="page-content"><section class="panel settings-form">
    <div class="panel-head">Student & Application Settings</div><div class="panel-body">
      <form id="settings-form">
        <div class="field"><label>Student name (used in reports)</label><input name="student" value="${esc(settings.student)}" placeholder="Your name"></div>
        <div class="field"><label>Institution / college</label><input name="institution" value="${esc(settings.institution)}" placeholder="Your institution"></div>
        <div class="field"><label>Decimal places</label><select name="decimals">${["2", "3", "4", "6"].map(value => `<option ${String(settings.decimals) === value ? "selected" : ""}>${value}</option>`).join("")}</select></div>
        <div class="button-row"><button class="btn" type="submit">Save Settings</button>${button("Export Activity Data", "export-data", "secondary")}</div>
      </form>
    </div></section>
    <section class="panel settings-form" style="margin-top:14px"><div class="panel-head">About ChemLab</div><div class="panel-body">
      <p class="muted-on-blue">ChemLab is a browser-based learning tool for first-semester chemistry students. Calculations and records are stored in this browser; clearing browser storage will remove saved notebook entries and activity.</p>
      <p class="muted-on-blue">All experiments are educational simulations. Follow appropriate laboratory safety practices for real experiments.</p>
    </div></section>
  </div>`;
}

function getForm(formId) {
  const form = document.getElementById(formId);
  return form ? Object.fromEntries(new FormData(form).entries()) : {};
}

function parseNumber(value, label, min = null) {
  const number = Number(value);
  if (!Number.isFinite(number) || (min !== null && number < min)) throw new Error(`${label} must be ${min === null ? "a valid number" : `at least ${min}`}.`);
  return number;
}

function saveNotebook(form) {
  const data = Object.fromEntries(new FormData(form).entries());
  const entries = readStore(STORE.notebook, []);
  const id = data.id ? Number(data.id) : Date.now();
  const entry = { ...data, id, date: data.date || new Date().toISOString().slice(0, 10) };
  const index = entries.findIndex(item => item.id === id);
  if (index >= 0) entries[index] = entry; else entries.unshift(entry);
  writeStore(STORE.notebook, entries);
  selectedNoteId = id;
  logActivity("Laboratory Notebook", entry.title || "Saved entry");
  toast("Notebook entry saved in this browser.");
  renderPage();
}

function handleSubmit(event) {
  const form = event.target;
  if (!form.id) return;
  event.preventDefault();
  try {
    if (form.id === "ph-form") {
      phValue = parseNumber(getForm("ph-form").ph, "pH", 0);
      if (phValue > 14) throw new Error("pH must not exceed 14.");
      logActivity("pH Simulator", `Analyzed pH ${phValue}`);
      renderPage();
    } else if (form.id === "molar-form") {
      molarResult = calculateMass(getForm("molar-form").formula);
      logActivity("Molar Mass Calculator", molarResult.formula);
      renderPage();
    } else if (form.id === "balance-form") {
      const input = getForm("balance-form").equation;
      balanceResult = { ...balanceChemicalEquation(input), input };
      logActivity("Equation Balancer", input);
      renderPage();
    } else if (form.id === "graph-form") {
      const data = getForm("graph-form");
      const xs = data.x.split(",").map(value => parseNumber(value.trim(), "X value"));
      const ys = data.y.split(",").map(value => parseNumber(value.trim(), "Y value"));
      if (xs.length !== ys.length || xs.length < 2) throw new Error("Enter the same number of X and Y values (at least two).");
      chartSvg = makeDataChart(xs, ys, data.type, data.title, data.xlabel, data.ylabel);
      logActivity("Scientific Graphs", data.title || "Generated graph");
      renderPage();
    } else if (form.id === "notebook-form") {
      saveNotebook(form);
    } else if (form.id === "report-form") {
      reportPreview = Object.fromEntries(new FormData(form).entries());
      renderPage();
    } else if (form.id === "settings-form") {
      writeStore(STORE.settings, getForm("settings-form"));
      toast("Settings saved.");
      renderPage();
    }
  } catch (error) {
    toast(error.message || "Unable to complete that action.");
  }
}

function updateTitrationConfig() {
  const data = getForm("titration-form");
  return {
    acid: data.acid || ACIDS[0][0],
    acidVolume: Number(data.acidVolume || 25),
    acidMolarity: Number(data.acidMolarity || .1),
    base: data.base || BASES[0][0],
    baseMolarity: Number(data.baseMolarity || .1),
    indicator: data.indicator || "Phenolphthalein",
    drop: Number(data.drop || 1)
  };
}

async function autoTitrate() {
  const form = document.getElementById("titration-form");
  if (!form.reportValidity()) return;
  titrationConfig = updateTitrationConfig();
  const settings = titrationConfig;
  const acidValency = (ACIDS.find(item => item[0] === settings.acid) || [null, 1])[1];
  const baseValency = (BASES.find(item => item[0] === settings.base) || [null, 1])[1];
  const endpoint = settings.acidMolarity * settings.acidVolume * acidValency / (settings.baseMolarity * baseValency);
  const target = endpoint * 1.15;
  while (titrantVolume < target) {
    titrantVolume = Math.min(target, titrantVolume + settings.drop);
    renderPage();
    await new Promise(resolve => setTimeout(resolve, 100));
  }
  logActivity("Acid-Base Titration", `Auto-titrated to ${titrantVolume.toFixed(1)} mL`);
}

function startQuiz() {
  const category = document.getElementById("quiz-category")?.value || "All";
  const countValue = document.getElementById("quiz-count")?.value || "10";
  const pool = questions.filter(question => category === "All" || question.category === category)
    .sort(() => Math.random() - .5);
  const count = countValue === "all" ? pool.length : Math.min(Number(countValue), pool.length);
  if (!count) { toast("No questions available for this category."); return; }
  quizSession = { category, items: pool.slice(0, count), index: 0, score: 0, chosen: null, finished: false };
  renderPage();
}

function answerQuestion(optionIndex) {
  if (!quizSession || quizSession.chosen !== null) return;
  quizSession.chosen = optionIndex;
  const question = quizSession.items[quizSession.index];
  if (question.options[optionIndex] === question.answer) quizSession.score++;
  renderPage();
}

function nextQuestion() {
  if (!quizSession) return;
  if (quizSession.index + 1 >= quizSession.items.length) {
    quizSession.finished = true;
    const scores = readStore(STORE.quiz, []);
    const percent = Math.round(quizSession.score / quizSession.items.length * 100);
    scores.unshift({ category: quizSession.category, score: quizSession.score,
      total: quizSession.items.length, percent, date: new Date().toLocaleDateString() });
    writeStore(STORE.quiz, scores.slice(0, 20));
    logActivity("Chemistry Quiz", `Scored ${quizSession.score}/${quizSession.items.length}`);
  } else {
    quizSession.index++;
    quizSession.chosen = null;
  }
  renderPage();
}

function downloadGraph() {
  const svg = document.querySelector("#graph-preview svg");
  if (!svg) { toast("Generate a graph before downloading."); return; }
  const source = new XMLSerializer().serializeToString(svg);
  const image = new Image();
  const url = URL.createObjectURL(new Blob([source], { type: "image/svg+xml;charset=utf-8" }));
  image.onload = () => {
    const canvas = document.createElement("canvas");
    canvas.width = 1440; canvas.height = 740;
    const context = canvas.getContext("2d");
    context.fillStyle = "#ffffff"; context.fillRect(0, 0, canvas.width, canvas.height);
    context.drawImage(image, 0, 0, canvas.width, canvas.height);
    URL.revokeObjectURL(url);
    const link = document.createElement("a");
    link.download = "chemlab-graph.png";
    link.href = canvas.toDataURL("image/png");
    link.click();
  };
  image.onerror = () => { URL.revokeObjectURL(url); toast("Could not export this graph."); };
  image.src = url;
}

function exportData() {
  const payload = {
    exportedAt: new Date().toISOString(),
    settings: settingValues(),
    notebook: readStore(STORE.notebook, []),
    activity: history(),
    quizScores: readStore(STORE.quiz, [])
  };
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" }));
  link.download = "chemlab-data.json";
  link.click();
  URL.revokeObjectURL(link.href);
}

function handleAction(action, target) {
  try {
    if (action === "add-drop") {
      const form = document.getElementById("titration-form");
      if (!form.reportValidity()) return;
      titrationConfig = updateTitrationConfig();
      titrantVolume += titrationConfig.drop;
      logActivity("Acid-Base Titration", `Added titrant to ${titrantVolume.toFixed(1)} mL`);
      renderPage();
    } else if (action === "auto-titrate") {
      void autoTitrate();
    } else if (action === "reset-titration") {
      titrantVolume = 0;
      renderPage();
    } else if (action === "set-ph") {
      phValue = Number(target.dataset.value);
      logActivity("pH Simulator", `Selected pH ${phValue}`);
      renderPage();
    } else if (action === "select-reaction") {
      selectedReaction = Number(target.dataset.index);
      logActivity("Reaction Simulator", reactions[selectedReaction]?.name || "Selected reaction");
      renderPage();
    } else if (action === "molar-example") {
      molarResult = calculateMass(target.dataset.formula);
      logActivity("Molar Mass Calculator", molarResult.formula);
      renderPage();
    } else if (action === "balance-example") {
      const input = target.dataset.equation;
      balanceResult = { ...balanceChemicalEquation(input), input };
      logActivity("Equation Balancer", input);
      renderPage();
    } else if (action === "download-graph") {
      downloadGraph();
    } else if (action === "new-note") {
      selectedNoteId = null;
      renderPage();
    } else if (action === "edit-note") {
      selectedNoteId = Number(target.dataset.id);
      renderPage();
    } else if (action === "save-note") {
      const form = document.getElementById("notebook-form");
      if (form.reportValidity()) saveNotebook(form);
    } else if (action === "delete-note") {
      const entries = readStore(STORE.notebook, []);
      writeStore(STORE.notebook, entries.filter(entry => entry.id !== selectedNoteId));
      selectedNoteId = null;
      toast("Notebook entry deleted.");
      renderPage();
    } else if (action === "start-quiz") {
      startQuiz();
    } else if (action === "answer-quiz") {
      answerQuestion(Number(target.dataset.index));
    } else if (action === "next-question") {
      nextQuestion();
    } else if (action === "end-quiz") {
      quizSession = null;
      renderPage();
    } else if (action === "print-report") {
      reportPreview = getForm("report-form");
      renderPage();
      setTimeout(() => window.print(), 150);
    } else if (action === "export-data") {
      exportData();
    }
  } catch (error) {
    toast(error.message || "Unable to complete that action.");
  }
}

app.addEventListener("click", event => {
  const pageButton = event.target.closest("[data-page]");
  if (pageButton) {
    event.preventDefault();
    navigate(pageButton.dataset.page);
    return;
  }
  const actionButton = event.target.closest("[data-action]");
  if (actionButton) handleAction(actionButton.dataset.action, actionButton);
});

app.addEventListener("submit", handleSubmit);
navHost.addEventListener("click", event => {
  const link = event.target.closest("[data-page]");
  if (link) navigate(link.dataset.page);
});
document.querySelector(".brand").addEventListener("click", event => {
  event.preventDefault();
  navigate("Dashboard");
});
document.getElementById("menu-toggle").addEventListener("click", () => {
  document.getElementById("sidebar").classList.toggle("open");
});

async function initialize() {
  mountNavigation();
  try {
    const [elementResponse, reactionResponse, questionResponse] = await Promise.all([
      fetch("./data/elements.json"),
      fetch("./data/reactions.json"),
      fetch("./data/quiz_questions.json")
    ]);
    if (!elementResponse.ok || !reactionResponse.ok || !questionResponse.ok) {
      throw new Error("ChemLab data files could not be loaded. Run this site through a local web server or deploy it to Vercel.");
    }
    [elements, reactions, questions] = await Promise.all([
      elementResponse.json(), reactionResponse.json(), questionResponse.json()
    ]);
    navigate("Dashboard");
  } catch (error) {
    app.innerHTML = `${header("ChemLab could not start", "Please check that the app and data files are being served together.")}<div class="page-content"><p class="notice">${esc(error.message)}</p></div>`;
  }
}

initialize();
