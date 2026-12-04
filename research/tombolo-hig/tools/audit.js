/* In-page audit: overflow, text under 12px outside device screens, missing i18n keys, untranslated leftovers.
   v3.1 (F2): computed padding, margin and gap on the 4 px scale; list rows, line-height, adjacent controls,
   panel padding and section gaps. Device screens (.dev .scr .shot .frame .pv) and 1 px hairlines are exempt. */
(() => {
  const vw = document.documentElement.clientWidth, desk = vw >= 720;
  const name = el => (el.id ? "#" + el.id : "") + (typeof el.className === "string" && el.className ? "." + el.className.trim().split(/\s+/).slice(0, 2).join(".") : "") || el.tagName.toLowerCase();
  const path = el => { const p = el.parentElement; return (p && p !== document.body ? name(p) + ">" : "") + name(el); };
  const vis = el => { const r = el.getBoundingClientRect(); if (!r.width || !r.height) return null; const cs = getComputedStyle(el); return cs.visibility === "hidden" || cs.display === "none" ? null : r; };
  const over = [];
  document.querySelectorAll("body *").forEach(el => {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) return;
    if (el.closest(".dev,.scr,.shot,.frame,.pv,.sr,svg,.codev,.ctabs,.tree,.tblw")) return;
    if (r.right > vw + 1 && getComputedStyle(el).position !== "fixed") over.push((el.id ? "#" + el.id : el.className && el.className.baseVal === undefined ? "." + String(el.className).split(" ")[0] : el.tagName) + " r=" + Math.round(r.right));
  });
  const small = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const n = walker.currentNode; if (!n.textContent.trim()) continue;
    const el = n.parentElement; if (!el || el.closest(".dev,.scr,.shot,.frame,.pv,.sr,[hidden],noscript,script,style")) continue;
    const cs = getComputedStyle(el); if (cs.display === "none" || cs.visibility === "hidden") continue;
    const r = el.getBoundingClientRect(); if (!r.width) continue;
    const fs = parseFloat(cs.fontSize);
    if (fs < 12) small.push(fs + "px " + (el.className || el.tagName) + ": " + n.textContent.trim().slice(0, 30));
  }
  /* F2: every computed padding, margin and gap is on the scale */
  const SCALE = new Set([0, 1, 4, 8, 12, 16, 24, 32, 48]);
  const EXEMPT = ".dev,.scr,.shot,.frame,.pv,.sr,svg,noscript,script,style,template";
  const PROPS = ["padding-top", "padding-right", "padding-bottom", "padding-left", "margin-top", "margin-right", "margin-bottom", "margin-left", "row-gap", "column-gap"];
  const off = [];
  document.querySelectorAll("body *").forEach(el => {
    if (el.closest(EXEMPT)) return;
    const r = el.getBoundingClientRect(); if (!r.width && !r.height) return;
    const cs = getComputedStyle(el); if (cs.display === "none" || cs.display === "contents") return;
    const m = el.computedStyleMap ? el.computedStyleMap() : null;
    for (const p of PROPS) {
      if (p.endsWith("gap") && !/flex|grid/.test(cs.display)) continue;
      let px = null;
      const v = m && m.get(p);
      if (v && v instanceof CSSKeywordValue) continue; /* auto, normal */
      if (v && v instanceof CSSUnitValue && v.unit === "px") px = v.value;
      else { const s = cs.getPropertyValue(p); if (s === "normal" || s === "auto") continue; px = parseFloat(s); if (v && v instanceof CSSUnitValue && v.unit === "percent" && v.value !== 0) { off.push(path(el) + " " + p + ":" + v.value + "%"); continue; } }
      if (px == null || isNaN(px)) continue;
      const a = Math.round(Math.abs(px) * 100) / 100;
      if (!SCALE.has(a)) off.push(path(el) + " " + p + ":" + (Math.round(px * 100) / 100));
    }
  });
  /* list rows at least 32 px tall on desktop */
  const rows = [];
  if (desk) document.querySelectorAll(".chats .chat,.tree button,[role=menuitem],[role=menuitemradio],[role=menuitemcheckbox],[role=option],.frow,.mrow,.trow,.skrow,.botrow,.chg-row,.task").forEach(el => {
    if (el.closest(EXEMPT)) return; const r = vis(el); if (r && r.height < 31.5) rows.push(path(el) + " h=" + Math.round(r.height));
  });
  /* body line-height at least 1.4 */
  const lh = [];
  document.querySelectorAll("p,li,dd,.tx-in .ans,.reason-b").forEach(el => {
    if (el.closest(EXEMPT + ",.kbd,pre")) return; if (!vis(el) || !el.textContent.trim()) return;
    const cs = getComputedStyle(el), f = parseFloat(cs.fontSize), l = cs.lineHeight === "normal" ? f * 1.2 : parseFloat(cs.lineHeight);
    if (l / f < 1.395) lh.push(path(el) + " " + (l / f).toFixed(2));
  });
  /* at least 8 px between adjacent controls (joined groups such as segmented controls and tab lists are one control) */
  const adj = [];
  const CTRL = "button,a[href],input,select,textarea,[role=button],[role=switch],[role=tab],[role=radio],summary";
  const JOINED = "[role=menubar],.seg,[role=tablist],.vsw,.stepper,.split,.runsplit,.mbar,.mact,.ctab,.langs,.themes";
  document.querySelectorAll(CTRL).forEach(el => {
    if (el.closest(EXEMPT) || el.parentElement.closest(JOINED)) return;
    const r = vis(el); if (!r) return;
    let n = el.nextElementSibling;
    while (n && !vis(n)) n = n.nextElementSibling;
    if (!n || !n.matches(CTRL)) return;
    const q = n.getBoundingClientRect(), ov = Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top);
    if (ov > Math.min(r.height, q.height) * 0.5) { const g = q.left - r.right; if (g >= 0 && g < 7.5) adj.push(path(el) + " -> " + name(n) + " gap=" + Math.round(g)); }
  });
  /* panel padding at least 16 px at desktop widths; section gaps at least 24 px */
  const pad = [], sec = [];
  if (vw >= 1200) {
    document.querySelectorAll(".pane,.page-in,.panel,.side-h,.agent-b").forEach(el => {
      if (el.closest(EXEMPT) || !vis(el)) return; const cs = getComputedStyle(el);
      if (parseFloat(cs.paddingLeft) < 16 || parseFloat(cs.paddingRight) < 16) pad.push(path(el) + " " + cs.paddingLeft + "/" + cs.paddingRight);
    });
    document.querySelectorAll(".page-in > h2,.pane > .sec + .sec,.pane h3.sec-h").forEach(el => {
      if (!vis(el) || !el.previousElementSibling) return; const prev = el.previousElementSibling.getBoundingClientRect(), r = el.getBoundingClientRect();
      if (r.top - prev.bottom < 23.5) sec.push(path(el) + " gap=" + Math.round(r.top - prev.bottom));
    });
  }
  const docW = document.documentElement.scrollWidth;
  const uniq = a => [...new Set(a)];
  return {vw, docW, hOverflow: docW > vw, over: over.slice(0, 15), small: uniq(small).slice(0, 15), smallN: small.length,
    miss: window.__miss ? [...window.__miss] : [], lang: document.documentElement.lang, theme: document.documentElement.dataset.theme,
    spacing: {n: off.length, list: uniq(off).slice(0, 60)}, rows: uniq(rows).slice(0, 20), lh: uniq(lh).slice(0, 20), adj: uniq(adj).slice(0, 20), pad: uniq(pad).slice(0, 20), sec: uniq(sec).slice(0, 20)};
})()
