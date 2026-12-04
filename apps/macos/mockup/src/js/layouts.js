"use strict";
/* ---------- layouts (stage V, F35): interface mode, templates, panels that move between areas, saved arrangements ----------
   After the Hermes layouts sheet. Simple shows the sidebar and the chat; Advanced adds the inspector, the status line and the
   areas. A template sets every panel at once; a panel moves by drag or by arrow keys between Left, Right and Hidden (one panel
   per side, so dropping on a taken side swaps them); Save keeps the arrangement under a name. The window opens from
   View > Layouts… (⌃⌘L) and the palette; View lists the templates with a tick on the current one. */
const LAYOUTS = [
  {id: "default", c: {sideOff: false, insp: "rail", swap: false, sideW: 248, rightW: 400}},
  {id: "focus", c: {sideOff: true, insp: "hidden", swap: false}},
  {id: "review", c: {sideOff: true, insp: "open", swap: false, rtab: "changes", rightW: 560, lmode: "advanced"}},
  {id: "device", c: {sideOff: false, insp: "open", swap: false, rtab: "device", rightW: 400, lmode: "advanced"}},
  {id: "ide", c: {sideOff: false, insp: "open", swap: true, rtab: "files", rightW: 320, lmode: "advanced"}}];
const simpleUI = () => P.lmode === "simple";
const inspState = () => !P.rightOff ? "open" : P.rail ? "rail" : "hidden";
const layNow = () => ({sideOff: !!P.sideOff, insp: inspState(), swap: !!P.swap, rtab: S.rtab, sideW: P.sideW, rightW: P.rightW, lmode: P.lmode});
/* a layout is current when its panels, sides, tab and mode match; widths are applied but not compared, so a nudge keeps the tick */
const layMatch = c => { const n = layNow(); return ["sideOff", "insp", "swap", "rtab", "lmode"].every(k => c[k] == null || (k === "rtab" && n.insp !== "open") || c[k] === n[k]); };
const zoneOf = p => p === "side" ? (P.sideOff ? "hidden" : P.swap ? "right" : "left") : inspState() === "hidden" || (simpleUI() && P.rightOff) ? "hidden" : P.swap ? "left" : "right";
function layLive(msg) {
  let el = $("#layLive");
  if (!el) { el = document.createElement("p"); el.id = "layLive"; el.className = "sr"; el.setAttribute("aria-live", "polite"); document.body.appendChild(el); }
  el.textContent = ""; setTimeout(() => (el.textContent = msg), 60);
}
function applyLayout(c, name) {
  if (c.lmode) P.lmode = c.lmode;
  P.sideOff = !!c.sideOff; P.swap = !!c.swap; P.rightOff = c.insp !== "open"; P.rail = c.insp !== "hidden";
  if (c.sideW) P.sideW = clampW(COL.side, c.sideW);
  if (c.rightW) P.rightW = clampW(COL.right, c.rightW);
  if (c.rtab && c.insp === "open") { S.rtab = c.rtab; S.code.cur = null; }
  S.insp = c.insp === "open";  /* the drawer, below the three-column width */
  savePrefs(); renderAll(); layLive(t("lay_applied", {n: name}));
}
function setLmode(m) {
  P.lmode = m; if (m === "simple") P.rightOff = true;
  savePrefs(); renderAll(); layLive(t(m === "simple" ? "lay_simple" : "lay_advanced"));
}
/* one panel per side: a drop on the other side swaps the two; a hidden inspector comes back open */
function movePanel(p, z) {
  if (p === "side") { if (z === "hidden") P.sideOff = true; else { P.sideOff = false; P.swap = z === "right"; } }
  else if (z === "hidden") { P.rightOff = true; P.rail = false; }
  else { if (zoneOf("insp") === "hidden") P.rightOff = false; P.rail = true; P.swap = z === "left"; if (simpleUI()) P.lmode = "advanced"; }
  savePrefs(); renderAll();
  const n = $(`.lay-chip[data-p="${p}"]`); if (n) n.focus();
  layLive(t("lay_moved", {p: t("lay_p_" + p), z: t("lay_z_" + zoneOf(p))}));
}
function saveLayout() {
  const i = $("#layName"), name = (i && i.value.trim()) || t("lay_untitled", {n: P.layouts.length + 1});
  P.layouts = P.layouts.filter(x => x.name !== name).concat([{name, c: layNow()}]).slice(-6);
  S.layName = ""; savePrefs(); renderWin(); toast(t("lay_saved", {n: name}));
  const f = $("#layName"); if (f) f.focus();
}
function delLayout(n) {
  const s = P.layouts[n]; if (!s) return;
  P.layouts.splice(n, 1); savePrefs(); renderWin();
  const f = $("#layName"); if (f) f.focus();
  toastUndo(t("lay_deleted", {n: s.name}), () => { P.layouts.splice(n, 0, s); savePrefs(); renderWin(); });
}
/* the thumbnail: a little window drawn from the arrangement, so templates and saved layouts read the same way */
function layThumb(c) {
  const simple = (c.lmode || P.lmode) === "simple", y0 = 6, y1 = simple ? 38 : 34, h = y1 - y0, rw = c.rightW || 400;
  const iw = c.insp === "open" && !(simple && !c.lmode) ? (rw >= 520 ? 26 : rw <= 320 ? 15 : 20) : c.insp === "rail" && !simple ? 3 : 0;
  const sw = c.sideOff ? 0 : 14, l = c.swap ? iw : sw, r = c.swap ? sw : iw, mx = 2 + l + (l ? 1.5 : 0), mw = 60 - l - r - (l ? 1.5 : 0) - (r ? 1.5 : 0);
  const box = (x, w, k) => w > 0 ? `<rect class="${k}" x="${x}" y="${y0}" width="${w}" height="${h}" rx="1.5"/>` : "";
  const ix = c.swap ? 2 : 62 - iw, side = c.swap ? 62 - sw : 2;
  const line = (x, y, w, k = "tx") => `<rect class="${k}" x="${x}" y="${y}" width="${Math.max(2, w)}" height="1.5" rx=".75"/>`;
  const sideLines = sw ? [0, 1, 2, 3].map(i => line(side + 2.5, y0 + 4 + i * 4, sw - (i % 2 ? 7 : 5))).join("") : "";
  const insp = iw < 10 ? "" : c.rtab === "device" ? `<rect class="tp" x="${ix + iw / 2 - 4}" y="${y0 + 4}" width="8" height="${Math.min(15, h - 8)}" rx="1.5"/>`
    : c.rtab === "changes" ? [0, 1, 2, 3, 4].map(i => line(ix + 2.5, y0 + 4 + i * 3.5, iw - (i % 3 ? 8 : 5), i === 1 || i === 3 ? "ta" : i === 2 ? "td" : "tx")).join("")
    : [0, 1, 2, 3].map(i => line(ix + 2.5 + (i % 2) * 2, y0 + 4 + i * 4, iw - 7 - (i % 2) * 2)).join("");
  const main = mw < 12 ? "" : line(mx + 3, y0 + 4, mw * .55) + line(mx + 3, y0 + 8, mw * .4) + `<rect class="tb2" x="${mx + mw - 3 - mw * .32}" y="${y0 + 12.5}" width="${mw * .32}" height="4" rx="2"/>`
    + `<rect class="tc" x="${mx + 3}" y="${y1 - 7}" width="${mw - 6}" height="4.5" rx="2"/>`;
  return `<svg class="lthumb" viewBox="0 0 64 40" aria-hidden="true"><rect class="tf" x=".5" y=".5" width="63" height="39" rx="3.5"/><circle class="tl" cx="4.5" cy="3.25" r="1"/><circle class="tl" cx="7.5" cy="3.25" r="1"/><circle class="tl" cx="10.5" cy="3.25" r="1"/>`
    + `${box(side, sw, "ts")}${box(mx, mw, "tm")}${box(ix, iw, iw < 5 ? "tr" : "ti")}${sideLines}${insp}${main}${simple ? "" : `<rect class="tsb" x="2" y="35.5" width="60" height="2" rx="1"/>`}</svg>`;
}
function layoutsWin() {
  const roving = (items, on) => { const k = items.findIndex(on); return i => (i === (k < 0 ? 0 : k) ? 0 : -1); };
  const modes = ["simple", "advanced"], mt = roving(modes, m => P.lmode === m);
  const mode = modes.map((m, i) => `<button class="lay-mode" role="radio" id="lay-mode-${m}" data-lay="mode" data-lid="${m}" aria-checked="${P.lmode === m}" tabindex="${mt(i)}" aria-describedby="lay-mode-${m}-d"><span class="lay-tick" aria-hidden="true">${icon("check", "s")}</span><b>${t("lay_" + m)}</b><span id="lay-mode-${m}-d">${t("lay_" + m + "D")}</span></button>`).join("");
  const tt = roving(LAYOUTS, l => layMatch(l.c));
  const tpl = LAYOUTS.map((l, i) => `<button class="lay-tile" role="radio" id="lay-tpl-${l.id}" data-lay="tpl" data-lid="${l.id}" aria-checked="${layMatch(l.c)}" tabindex="${tt(i)}" data-tip="${esc(t("lay_" + l.id + "D"))}">${layThumb(l.c)}<span>${t("lay_" + l.id)}</span></button>`).join("");
  const st = roving(P.layouts, s => layMatch(s.c));
  const saved = P.layouts.length ? `<div class="lay-tiles" role="radiogroup" aria-labelledby="lay-cus-h">${P.layouts.map((s, i) => `<div class="lay-tw"><button class="lay-tile" role="radio" id="lay-sv-${i}" data-lay="saved" data-n="${i}" aria-checked="${layMatch(s.c)}" tabindex="${st(i)}">${layThumb(s.c)}<span>${esc(s.name)}</span></button><button class="lay-del" data-lay="del" data-n="${i}" aria-label="${esc(t("lay_del", {n: s.name}))}" data-tip="${esc(t("lay_del", {n: s.name}))}">${icon("x", "s")}</button></div>`).join("")}</div>`
    : `<p class="note">${t("lay_none")}</p>`;
  const chip = p => `<button class="lay-chip" id="lay-chip-${p}" data-lay="chip" data-p="${p}" aria-label="${esc(t("lay_p_" + p) + ", " + t("lay_z_" + zoneOf(p)))}" aria-describedby="lay-arr-d" aria-keyshortcuts="ArrowLeft ArrowRight ArrowDown ArrowUp">${icon("grip", "s")}<span>${t("lay_p_" + p)}</span></button>`;
  const zone = z => { const ps = ["side", "insp"].filter(p => zoneOf(p) === z); return `<div class="lay-zone z-${z}" data-zone="${z}"><span class="lay-zl">${t("lay_z_" + z)}</span>${ps.map(chip).join("") || `<span class="lay-ze">${t("lay_zEmpty")}</span>`}</div>`; };
  return winFrame(t("lay_title"), "", `<div class="swin-b lay-b">
    <p class="lay-lede">${t("lay_lede")} <kbd class="kbd">⌃⌘L</kbd></p>
    <section aria-labelledby="lay-mode-h"><h3 class="lay-h" id="lay-mode-h">${t("lay_mode")}</h3><div class="lay-modes" role="radiogroup" aria-labelledby="lay-mode-h">${mode}</div><p class="note">${t("lay_modeNote")}</p></section>
    <section aria-labelledby="lay-tpl-h"><h3 class="lay-h" id="lay-tpl-h">${t("lay_templates")}</h3><div class="lay-tiles" role="radiogroup" aria-labelledby="lay-tpl-h">${tpl}</div></section>
    <section aria-labelledby="lay-arr-h"><h3 class="lay-h" id="lay-arr-h">${t("lay_arrange")}</h3><p class="note" id="lay-arr-d">${t("lay_arrangeD")}</p><div class="lay-map" id="layMap">${zone("left")}<div class="lay-mid" aria-hidden="true"><span>${t("lay_p_chat")}</span></div>${zone("right")}${zone("hidden")}</div></section>
    <section aria-labelledby="lay-cus-h"><h3 class="lay-h" id="lay-cus-h">${t("lay_custom")}</h3>${saved}<div class="lay-save"><input class="inp" id="layName" maxlength="24" autocomplete="off" value="${esc(S.layName || "")}" placeholder="${esc(t("lay_namePh"))}" aria-label="${esc(t("lay_name"))}"><button class="btn sm" data-lay="save">${icon("plus", "s")}<span>${t("lay_save")}</span></button></div></section>
  </div><div class="lay-foot"><button class="btn" data-lay="reset" data-tip="${esc(t("lay_resetTip"))}">${t("lay_reset")}</button><button class="btn primary" data-act="closewin">${t("done")}</button></div>`);
}
const layFocus = id => { const n = document.getElementById(id); if (n) n.focus(); };
document.addEventListener("click", e => {
  const b = e.target.closest && e.target.closest("[data-lay]"); if (!b || b.dataset.lay === "chip") return;
  const a = b.dataset.lay, id = b.id;
  if (a === "mode") { setLmode(b.dataset.lid); layFocus(id); }
  if (a === "tpl") { const l = LAYOUTS.find(x => x.id === b.dataset.lid); applyLayout(l.c, t("lay_" + l.id)); layFocus(id); }
  if (a === "saved") { const s = P.layouts[+b.dataset.n]; if (s) { applyLayout(s.c, s.name); layFocus(id); } }
  if (a === "del") delLayout(+b.dataset.n);
  if (a === "save") saveLayout();
  if (a === "reset") { applyLayout(Object.assign({}, LAYOUTS[0].c, {lmode: "advanced"}), t("lay_default")); layFocus("lay-tpl-default"); }
});
document.addEventListener("input", e => { if (e.target.id === "layName") S.layName = e.target.value; });
document.addEventListener("keydown", e => {
  if (e.key === "Enter" && e.target.id === "layName") { e.preventDefault(); saveLayout(); return; }
  const c = e.target.closest && e.target.closest(".lay-chip"); if (!c || e.metaKey || e.ctrlKey || e.altKey) return;
  const p = c.dataset.p, home = p === "side" ? (P.swap ? "right" : "left") : (P.swap ? "left" : "right");
  const z = {ArrowLeft: "left", ArrowRight: "right", ArrowDown: "hidden", ArrowUp: home}[e.key];
  if (!z) return;
  e.preventDefault(); e.stopPropagation();
  if (z !== zoneOf(p)) movePanel(p, z);
});
/* drag a chip to another zone; the zones light up while it moves, Escape puts it back */
document.addEventListener("pointerdown", e => {
  const chip = e.target.closest && e.target.closest(".lay-chip"); if (!chip || e.button !== 0) return;
  e.preventDefault(); chip.focus({preventScroll: true});
  const map = $("#layMap"), x0 = e.clientX, y0 = e.clientY; let over = null, moved = false;
  const zoneAt = ev => { const h = document.elementFromPoint(ev.clientX, ev.clientY); return h && h.closest(".lay-zone"); };
  const end = () => { document.removeEventListener("pointermove", move); document.removeEventListener("pointerup", up); document.removeEventListener("keydown", esc_, true);
    chip.style.transform = ""; chip.classList.remove("lift"); if (map) map.classList.remove("drag"); if (over) over.classList.remove("over"); };
  const move = ev => {
    if (!moved && Math.hypot(ev.clientX - x0, ev.clientY - y0) < 4) return;
    moved = true; chip.classList.add("lift"); if (map) map.classList.add("drag");
    chip.style.transform = `translate(${ev.clientX - x0}px,${ev.clientY - y0}px)`;
    const z = zoneAt(ev); if (z !== over) { if (over) over.classList.remove("over"); over = z; if (over) over.classList.add("over"); }
  };
  const up = ev => { const z = moved ? zoneAt(ev) : null; end(); if (z && z.dataset.zone !== zoneOf(chip.dataset.p)) movePanel(chip.dataset.p, z.dataset.zone); };
  const esc_ = ev => { if (ev.key === "Escape") { ev.preventDefault(); ev.stopPropagation(); end(); } };
  document.addEventListener("pointermove", move); document.addEventListener("pointerup", up); document.addEventListener("keydown", esc_, true);
});
