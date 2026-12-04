"use strict";
/* core: DOM helpers, data, i18n, money/number formatting, preferences, icons, brand mark, mascot. */
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const KC = JSON.parse(document.getElementById("kc-data").textContent);
const I18N = JSON.parse(document.getElementById("i18n").textContent);
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const LANGS = [["pt-BR", "Português", "Brasil"], ["en", "English", "US"], ["es", "Español", "LatAm"], ["zh-CN", "简体中文", "中国大陆"]];

/* ---------- preferences: kmpstudio.prefs.v4, migrated once from v3 ---------- */
const PREF_KEY = "kmpstudio.prefs.v4", PREF_V3 = "kmpstudio.prefs.v3";
const THEMES = ["studio-dark", "studio-light", "github-dark", "github-light", "dracula", "nord", "one-dark", "solarized-dark", "tokyo-night", "catppuccin-mocha"];
const DEF = {diffSplit: false, model: "Sonnet 5.5", theme: "auto", appearance: "system", frame: "theme", material: "translucent", lang: "pt-BR", mascot: true, budgetOn: true, budget: 2, allow: ["./gradlew :app:shared:*"],
  reasoning: "hidden", sideW: 248, rightW: 400, sideOff: false, rightOff: true, dayLimit: 20, onePlatform: false, platform: "both", iosMode: "live", roles: {fast: "Haiku 5.5", balanced: "Sonnet 5.5", hard: "Opus 5.5"}, codeInChat: false};
function loadPrefs() {
  let p = null;
  try { p = JSON.parse(localStorage.getItem(PREF_KEY) || "null"); } catch (e) { p = null; }
  if (!p) {
    let v3 = null;
    try { v3 = JSON.parse(localStorage.getItem(PREF_V3) || "null"); } catch (e) { v3 = null; }
    p = v3 ? {model: v3.model, theme: v3.theme, lang: v3.lang, mascot: v3.mascot, budgetOn: v3.budgetOn, budget: v3.budget, allow: v3.allow, migrated: "v3"} : {};
    Object.keys(p).forEach(k => p[k] === undefined && delete p[k]);
    if (v3) try { localStorage.setItem(PREF_KEY, JSON.stringify(p)); } catch (e) { /* storage off: keep defaults */ }
  }
  const o = Object.assign({}, DEF, p, {roles: Object.assign({}, DEF.roles, p.roles || {})});
  if (o.theme !== "auto" && !THEMES.includes(o.theme)) o.theme = DEF.theme;
  [["reasoning", ["hidden", "collapsed", "expanded"]], ["platform", ["both", "android", "ios"]], ["iosMode", ["live", "window"]],
   ["appearance", ["system", "light", "dark"]], ["frame", ["system", "theme"]], ["material", ["translucent", "opaque"]]]
    .forEach(([k, ok]) => { if (!ok.includes(o[k])) o[k] = DEF[k]; });
  ["mascot", "budgetOn", "sideOff", "rightOff", "onePlatform", "codeInChat"].forEach(k => { if (typeof o[k] !== "boolean") o[k] = DEF[k]; });
  if (!LANGS.some(l => l[0] === o.lang)) o.lang = DEF.lang;
  if (!MODELS.some(m => m.id === o.model)) o.model = DEF.model;
  if (!Array.isArray(o.allow)) o.allow = DEF.allow.slice();
  o.budget = Math.min(50, Math.max(0.5, +o.budget || DEF.budget));
  return o;
}
function savePrefs() { try { localStorage.setItem(PREF_KEY, JSON.stringify(P)); } catch (e) { /* private mode: keep in memory */ } }

/* ---------- i18n ---------- */
function t(k, v) {
  let s = (I18N[P.lang] || {})[k];
  if (s == null) s = I18N.en[k];
  if (s == null) s = I18N["pt-BR"][k];
  if (s == null) { (window.__miss = window.__miss || new Set()).add(k); return k; }
  return v ? s.replace(/\{(\w+)\}/g, (m, n) => (n in v ? v[n] : m)) : s;
}
/* inline markup in strings: `code`, **bold**; everything else escaped */
const md = s => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");
const tm = (k, v) => md(t(k, v));
/* md() escapes its input, so HTML values (source tooltips) are spliced in after markdown via placeholders. */
const mdv = (k, v) => { const ks = Object.keys(v); let s = md(t(k, Object.fromEntries(ks.map((x, i) => [x, "\u0007" + i + "\u0007"])))); ks.forEach((x, i) => { s = s.split("\u0007" + i + "\u0007").join(v[x]); }); return s; };
const commaLang = () => P.lang === "pt-BR" || P.lang === "es";
function num(v, d = 1) { const s = (+v).toFixed(d); return commaLang() ? s.replace(".", ",") : s; }
function usd(v, d) {
  if (d == null && v > 0 && v < 0.01) return "< " + usd(0.01, 2);
  if (d == null) d = 2;
  const s = num(v, d);
  return commaLang() ? "US$ " + s : "$" + s;
}
const secs = v => t("unitS", {n: num(v, 1)});
const kTok = v => num(v, v < 10 ? 1 : 0) + "k";
/* a number with its source: hover or focus shows the row it comes from (R-34) */
const src = (text, key, v) => `<span data-src tabindex="0" title="${esc(t(key, v))}">${text}</span>`;

/* ---------- models, prices (verify/pricing-landscape.md:13-15, 56, 90), groups ---------- */
const MODELS = [
  {id: "Haiku 5.5", g: "api", vendor: "Anthropic", p: [0.10, 0.50, 0.01], ctx: 500},
  {id: "Sonnet 5.5", g: "api", vendor: "Anthropic", p: [2, 10, 0.10]},
  {id: "Opus 5.5", g: "api", vendor: "Anthropic", p: [4, 20, 0.20]},
  {id: "GPT 6.1 Sol", g: "api", vendor: "OpenAI", p: null},
  {id: "Gemini 4 Neon", g: "api", vendor: "Google", p: [3, 15, 0.15]},
  {id: "Ollama", g: "local", vendor: "localhost:11434"},
  {id: "LM Studio", g: "local", vendor: "localhost:1234"},
  {id: "Claude Agent", g: "acp", vendor: "Anthropic", hook: 115, flags: "--max-turns, --max-budget-usd"},
  {id: "Codex", g: "acp", vendor: "OpenAI", hook: 110},
  {id: "GitHub Copilot CLI", g: "acp", vendor: "GitHub", hook: 110},
  {id: "Gemini CLI", g: "acp", vendor: "Google", hook: 110},
  {id: "OpenCode", g: "acp", vendor: "OpenCode", hook: 110}];
const model = id => MODELS.find(m => m.id === id) || MODELS[1];
/* stage V (F19): real context windows, in thousands of tokens: Haiku 500k, local models 128k, the rest 1M */
const ctxMax = id => model(id).ctx || (model(id).g === "local" ? 128 : 1000);
const kMax = k => k >= 1000 ? num(k / 1000, 0) + "M" : num(k, 0) + "k";
/* cost of one turn from its token counts: [input, cache read, output] */
function costOf(mid, tok) { const m = model(mid); return m.p ? (tok[0] * m.p[0] + tok[1] * m.p[2] + tok[2] * m.p[1]) / 1e6 : null; }
const priceLine = m => m.g === "api" ? (m.p ? t("mPrice", {i: usd(m.p[0], 2), o: usd(m.p[1], 2), c: usd(m.p[2], 2)}) : t("mNoPrice")) : m.g === "local" ? t("estLocalShort") : t("estSubShort");

/* ---------- icons (stroke, 24 grid) ---------- */
const IC = {
  chat: '<path d="M4 5h16v11H9l-5 4z"/>', files: '<path d="M4 4h6l2 2h8v13H4z"/>', gear: '<circle cx="12" cy="12" r="3"/><path d="M19 12a7 7 0 0 0-.1-1.2l2-1.6-2-3.4-2.4 1a7 7 0 0 0-2-1.2L14 3h-4l-.5 2.6a7 7 0 0 0-2 1.2l-2.4-1-2 3.4 2 1.6a7 7 0 0 0 0 2.4l-2 1.6 2 3.4 2.4-1a7 7 0 0 0 2 1.2L10 21h4l.5-2.6a7 7 0 0 0 2-1.2l2.4 1 2-3.4-2-1.6c.1-.4.1-.8.1-1.2z"/>',
  play: '<path d="M7 4.5v15l12-7.5z"/>', stop: '<rect x="6" y="6" width="12" height="12" rx="1.5"/>', check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>', x: '<path d="M6 6l12 12M18 6L6 18"/>',
  alert: '<path d="M12 3.5l9.5 16.5h-19z"/><path d="M12 10v4.5M12 17.5v.01"/>', clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
  shield: '<path d="M12 3l7.5 3v6c0 4.5-3.2 7.8-7.5 9-4.3-1.2-7.5-4.5-7.5-9V6z"/>', branch: '<circle cx="6" cy="5.5" r="2"/><circle cx="6" cy="18.5" r="2"/><circle cx="18" cy="8" r="2"/><path d="M6 7.5v9M18 10c0 4-6 3-11.2 7"/>',
  coin: '<circle cx="12" cy="12" r="8.5"/><path d="M14.8 9.2c-.6-.9-1.6-1.4-2.8-1.4-1.6 0-2.8.8-2.8 2.1 0 3 5.8 1.4 5.8 4.3 0 1.3-1.3 2.1-3 2.1-1.3 0-2.4-.5-3-1.5M12 6v1.8M12 16.3V18"/>',
  layers: '<path d="M12 3.5l9 4.5-9 4.5-9-4.5z"/><path d="M3 12.5l9 4.5 9-4.5"/>', chev: '<path d="M9 5.5l6.5 6.5L9 18.5"/>', chevd: '<path d="M5.5 9l6.5 6.5L18.5 9"/>',
  plus: '<path d="M12 5v14M5 12h14"/>', pin: '<path d="M9 3.5h6l-1 5 3.5 3.5h-11L10 8.5z"/><path d="M12 12v8.5"/>', book: '<path d="M5 4.5h10a3 3 0 0 1 3 3v12H8a3 3 0 0 1-3-3z"/><path d="M5 16.5a3 3 0 0 1 3-3h10"/>',
  phone: '<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M11 18.5h2"/>', term: '<rect x="3" y="4.5" width="18" height="15" rx="2"/><path d="M7 9.5l3 2.5-3 2.5M12.5 15h4.5"/>',
  refresh: '<path d="M19.5 7.5A8 8 0 1 0 20 13"/><path d="M20 3.5v4.5h-4.5"/>', undo: '<path d="M9 14L4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
  eye: '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="2.8"/>', code: '<path d="M8.5 7L3.5 12l5 5M15.5 7l5 5-5 5"/>',
  ext: '<path d="M14 4.5h5.5V10M19.5 4.5L11 13"/><path d="M18 14v5.5H4.5V6H10"/>', send: '<path d="M4 12l16-8-6 16-2.5-6.5z"/>', hour: '<path d="M7 3.5h10M7 20.5h10M8 3.5c0 5 8 5 8 8.5s-8 3.5-8 8.5M16 3.5c0 5-8 5-8 8.5"/>',
  flask: '<path d="M9.5 3.5h5M10.5 3.5v6L5 19a1.3 1.3 0 0 0 1.1 2h11.8a1.3 1.3 0 0 0 1.1-2l-5.5-9.5v-6"/><path d="M7.5 15h9"/>', key: '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M16.5 6.5l2.5 2.5"/>',
  globe: '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.5 3.5 5.5 3.5 8.5s-1 6-3.5 8.5c-2.5-2.5-3.5-5.5-3.5-8.5s1-6 3.5-8.5z"/>',
  monitor: '<rect x="3" y="4.5" width="18" height="12" rx="1.5"/><path d="M9 20h6M12 16.5V20"/>', panel: '<rect x="3.5" y="4.5" width="17" height="15" rx="2"/><path d="M14.5 4.5v15"/>', widen: '<path d="M9.5 4.5h-5v5M14.5 4.5h5v5M9.5 19.5h-5v-5M14.5 19.5h5v-5"/>', narrow: '<path d="M4.5 9.5h5v-5M19.5 9.5h-5v-5M4.5 14.5h5v5M19.5 14.5h-5v5"/>',
  info: '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5M12 7.8v.01"/>', back: '<path d="M15 5.5L8.5 12l6.5 6.5"/>', file: '<path d="M6 3.5h8l4.5 4.5v12.5H6z"/><path d="M14 3.5V8h4.5"/>',
  folder: '<path d="M3.5 6.5h6l2 2h9v10h-17z"/>', pause: '<path d="M9 6v12M15 6v12"/>', folderOpen: '<path d="M3.5 18.5v-12h6l2 2h7v2"/><path d="M3.5 18.5l2.5-8h15l-2.5 8z"/>', trash: '<path d="M5 7h14M10 7V4.5h4V7M7 7l1 13h8l1-13"/>', user: '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5s6.2 1.9 7 5.5"/>',
  cpu: '<rect x="6.5" y="6.5" width="11" height="11" rx="1.5"/><path d="M9.5 3.5v3M14.5 3.5v3M9.5 17.5v3M14.5 17.5v3M3.5 9.5h3M3.5 14.5h3M17.5 9.5h3M17.5 14.5h3"/>',
  list: '<path d="M9 6.5h11M9 12h11M9 17.5h11M4.5 6.5v.01M4.5 12v.01M4.5 17.5v.01"/>', wand: '<path d="M4.5 19.5L15 9M13 5.5V3M18.5 11h2.5M16.5 7.5l2-2M9.5 5.5l-1-1"/>',
  lock: '<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>', dots: '<path d="M5.5 12h.01M12 12h.01M18.5 12h.01"/>',
  menu: '<path d="M4 7h16M4 12h16M4 17h16"/>', flag: '<path d="M5 21V4.5M5 4.5h11l-2 4 2 4H5"/>', box: '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5M12 12v9"/>',
  sparkle: '<path d="M12 3.5l1.8 5 5 1.8-5 1.8-1.8 5-1.8-5-5-1.8 5-1.8z"/>', swap: '<path d="M7 7.5h12l-3.5-3.5M17 16.5H5l3.5 3.5"/>'};
const icon = (n, cls = "") => `<svg class="i ${cls}" viewBox="0 0 24 24" aria-hidden="true">${IC[n] || ""}</svg>`;

/* ---------- brand slot (F11): one logo and one mascot, each from one file (src/brand/logo.svg, src/brand/mascot.svg),
   inlined once by build-mockup.py as <symbol id="brand-logo"> and <symbol id="brand-mascot">. The brand kit swaps
   those two files; nothing else in the app draws a logo or a mascot. ---------- */
const MARK = (cls = "mark") => `<svg class="${cls}" viewBox="0 0 64 64" aria-hidden="true"><use href="#brand-logo"/></svg>`;

/* toast */
let toastT = 0;
function toast(msg) {
  let el = $(".toast:not(.undo)");
  if (!el) { el = document.createElement("div"); el.className = "toast"; el.setAttribute("role", "status"); document.body.appendChild(el); }
  el.textContent = msg; el.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => (el.hidden = true), 2600);
}
const reduced = () => window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
