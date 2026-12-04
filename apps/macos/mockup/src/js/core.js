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
  reasoning: "hidden", sideW: 248, rightW: 400, sideOff: false, rightOff: true, dayLimit: 20, onePlatform: false, platform: "both", iosMode: "live", roles: {fast: "Haiku 5.5", balanced: "Sonnet 5.5", hard: "Opus 5.5"}, codeInChat: false,
  lmode: "advanced", swap: false, rail: true, layouts: []};  /* stage V (F35): interface mode, sides swapped, inspector rail, saved layouts */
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
   ["appearance", ["system", "light", "dark"]], ["frame", ["system", "theme"]], ["material", ["translucent", "opaque"]], ["lmode", ["simple", "advanced"]]]
    .forEach(([k, ok]) => { if (!ok.includes(o[k])) o[k] = DEF[k]; });
  ["mascot", "budgetOn", "sideOff", "rightOff", "onePlatform", "codeInChat", "swap", "rail"].forEach(k => { if (typeof o[k] !== "boolean") o[k] = DEF[k]; });
  o.layouts = Array.isArray(o.layouts) ? o.layouts.filter(x => x && typeof x.name === "string" && x.c && typeof x.c === "object").slice(-6) : [];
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

/* ---------- icons (stroke, 16 grid; drawn in icons.js) ---------- */
const IC = {};  /* stage V (F37): the set is drawn in icons.js */
const icon = (n, cls = "") => `<svg class="i ${cls}" viewBox="0 0 16 16" aria-hidden="true">${IC[n] || ""}</svg>`;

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
