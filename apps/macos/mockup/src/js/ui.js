"use strict";
/* ui: the shared interaction layer for v3.1. One menu component (F3), one tooltip layer, column splitters (F6),
   the Cmd/Ctrl+K palette and sidebar search helpers (F10), message actions (F5), the mascot slot (F11). */

/* ---------- icons added in v3.1 (24px grid, 1.6 stroke like the rest) ---------- */
Object.assign(IC, Object.fromEntries(Object.entries({
  search: '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
  more: '<circle cx="5.5" cy="12" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="18.5" cy="12" r="1.2"/>',
  copy: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5.5A1.5 1.5 0 0 0 14.5 4h-9A1.5 1.5 0 0 0 4 5.5v9A1.5 1.5 0 0 0 5.5 16H8"/>',
  edit: '<path d="M4 20h4L19.5 8.5a2.1 2.1 0 0 0-4-4L4 16z"/><path d="M13.5 6.5l4 4"/>',
  pin: '<path d="M9 4h6l-1 6 3 3v1H7v-1l3-3z"/><path d="M12 14v6"/>',
  archive: '<rect x="3.5" y="4.5" width="17" height="4" rx="1"/><path d="M5 8.5V19h14V8.5M10 12h4"/>',
  trash: '<path d="M4.5 7h15M9.5 7V4.5h5V7M6.5 7l1 13h9l1-13"/>',
  bot: '<rect x="5" y="8" width="14" height="11" rx="3"/><path d="M12 8V5M9.5 13v1.5M14.5 13v1.5"/><circle cx="12" cy="4" r="1"/>',
  plug: '<path d="M9 3v5M15 3v5M6.5 8h11v3a5.5 5.5 0 0 1-11 0zM12 16.5V21"/>',
  server: '<rect x="4" y="4.5" width="16" height="6" rx="1.5"/><rect x="4" y="13.5" width="16" height="6" rx="1.5"/><path d="M7.5 7.5h.01M7.5 16.5h.01"/>',
  term: '<rect x="3.5" y="4.5" width="17" height="15" rx="2"/><path d="M7 9.5l3 2.5-3 2.5M12.5 15h4.5"/>',
  back: '<path d="M14.5 6l-6 6 6 6"/>', fwd: '<path d="M9.5 6l6 6-6 6"/>',
  side: '<rect x="3.5" y="4.5" width="17" height="15" rx="2"/><path d="M9.5 4.5v15"/>',
  insp: '<rect x="3.5" y="4.5" width="17" height="15" rx="2"/><path d="M14.5 4.5v15"/>',
  cmd: '<path d="M9 9V6.5A2.5 2.5 0 1 0 6.5 9H9zm0 0v6m0-6h6m-6 6H6.5A2.5 2.5 0 1 0 9 17.5zm6-6V6.5A2.5 2.5 0 1 1 17.5 9H15zm0 0v6m0 0h2.5a2.5 2.5 0 1 1-2.5 2.5z"/>',
  moon: '<path d="M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z"/>',
  dots: '<circle cx="6" cy="12" r="1.3"/><circle cx="12" cy="12" r="1.3"/><circle cx="18" cy="12" r="1.3"/>',
  zap: '<path d="M13 3L5 13.5h6L10 21l8-10.5h-6z"/>', mail: '<rect x="3.5" y="5.5" width="17" height="13" rx="2"/><path d="M4 7l8 6 8-6"/>',
  send2: '<path d="M4 12l16-7-6 16-3-7z"/>', hash: '<path d="M9 4L7 20M17 4l-2 16M4.5 9h16M3.5 15h16"/>'
}).filter(([k]) => !IC[k])));

/* ---------- the mascot slot (F11): one symbol, a state mark with a word beside it where space allows ---------- */
const BOT_ICON = {idle: "moon", thinking: "dots", working: "play", waiting: "clock", blocked: "x", done: "check"};
function mascotSlot(size = "md", state, always) {
  if (!always && !P.mascot) return "";
  return `<span class="mascot ${size}"${state ? ` data-state="${state}"` : ""} aria-hidden="true"><svg viewBox="0 0 48 48"><use href="#brand-mascot"/></svg>${state && size !== "lg" ? `<i class="mst">${icon(BOT_ICON[state], "s")}</i>` : ""}</span>`;
}

/* ---------- search helpers: accent- and case-insensitive, highlights map back to the original text ---------- */
const fold = s => String(s).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
function foldMap(s) { let f = "", map = []; for (let i = 0; i < s.length; i++) { const x = fold(s[i]); for (const c of x) { f += c; map.push(i); } } return {f, map}; }
function findIn(s, q) { return q ? fold(s).indexOf(fold(q)) : -1; }
function markText(s, q) {
  const {f, map} = foldMap(s), fq = fold(q); if (!fq) return esc(s);
  let out = "", last = 0, j = f.indexOf(fq);
  while (j >= 0) { const a = map[j], b = map[j + fq.length - 1] + 1; out += esc(s.slice(last, a)) + "<mark>" + esc(s.slice(a, b)) + "</mark>"; last = b; j = f.indexOf(fq, j + fq.length); }
  return out + esc(s.slice(last));
}
function snippet(s, q) {
  const {f, map} = foldMap(s), j = f.indexOf(fold(q)); if (j < 0) return "";
  const a = Math.max(0, map[j] - 28), b = Math.min(s.length, map[j] + q.length + 44);
  return (a ? "…" : "") + markText(s.slice(a, b).replace(/\s+/g, " "), q) + (b < s.length ? "…" : "");
}

/* ---------- menus (F3): role=menu, menuitem / menuitemradio, keyboard and pointer ---------- */
const MENUS = {};
let MENU = null;
function menuTrig(menu, inner, o = {}) {
  return `<button class="sbtn mtrig${o.cls ? " " + o.cls : ""}" data-menu="${menu}" aria-haspopup="menu" aria-expanded="false"${o.id ? ` id="${o.id}"` : ""}${o.tip ? ` data-tip="${esc(o.tip)}"` : ""}${o.label ? ` aria-label="${esc(o.label)}"` : ""}${o.data ? " " + o.data : ""}>${inner}${icon("chevd", "s cd")}</button>`;
}
const menuItems = () => MENU ? $$("[data-mi]", MENU.el) : [];
function placeNear(el, trig, gap = 4) {
  const r = trig.getBoundingClientRect(), w = el.offsetWidth, hgt = el.offsetHeight;
  let top = r.bottom + gap;
  if (top + hgt > innerHeight - 8) top = r.top - hgt - gap >= 8 ? r.top - hgt - gap : Math.max(8, innerHeight - hgt - 8);
  let left = r.left;
  if (left + w > innerWidth - 8) left = Math.max(8, r.right - w);
  el.style.left = Math.round(left) + "px"; el.style.top = Math.round(top) + "px";
}
/* o.name opens a context menu (R09) for an element that is not the menu's trigger; o.at places it at the pointer and o.ret
   takes the focus back on close */
function placeAt(el, x, y) {
  const w = el.offsetWidth, hgt = el.offsetHeight;
  el.style.left = Math.round(Math.max(8, Math.min(x, innerWidth - w - 8))) + "px";
  el.style.top = Math.round(y + hgt > innerHeight - 8 ? Math.max(8, y - hgt) : y) + "px";
}
function openMenu(trig, focus = "checked", o = {}) {
  closeMenu(false); hideTip();
  const name = o.name || trig.dataset.menu, real = trig.dataset.menu === name;
  const def = MENUS[name]; if (!def) return;
  const m = def(trig), run = [];
  const el = document.createElement("div");
  el.className = "menu" + (m.wide ? " wide" : "") + (m.cls ? " " + m.cls : ""); el.id = "menu"; el.setAttribute("role", "menu"); el.setAttribute("aria-label", m.label || "");
  if (trig.id && real) el.setAttribute("aria-labelledby", trig.id);
  let k = 0;
  const item = it => {
    const i = k++; run[i] = it;
    const radio = it.checked != null;
    return `<button role="${radio ? "menuitemradio" : "menuitem"}" class="mi${it.danger ? " danger" : ""}" tabindex="-1" data-mi="${i}"${radio ? ` aria-checked="${!!it.checked}"` : ""}${it.disabled ? ' aria-disabled="true"' : ""}>
      <span class="ck" aria-hidden="true">${it.checked ? icon("check", "s") : it.icon ? icon(it.icon, "s") : ""}</span><span class="ml"><span class="mt${it.mono ? " mono" : ""}">${esc(it.label)}${it.tag ? `<i class="tag">${esc(it.tag)}</i>` : ""}</span>${it.sub ? `<small>${esc(it.sub)}</small>` : ""}</span>${it.kbd ? `<kbd class="kbd">${esc(it.kbd)}</kbd>` : ""}</button>`;
  };
  el.innerHTML = m.groups.filter(g => g.items.length).map((g, gi) => (gi ? '<div class="msep" role="separator"></div>' : "")
    + `<div role="group"${g.head ? ` aria-label="${esc(g.head)}"` : ""}>${g.head ? `<div class="mh" aria-hidden="true">${esc(g.head)}${g.note ? `<small>${esc(g.note)}</small>` : ""}</div>` : ""}${g.items.map(item).join("")}</div>`).join("")
    + (m.foot ? `<p class="mfoot">${esc(m.foot)}</p>` : "");
  document.body.appendChild(el);
  if (!o.at) trig.scrollIntoView({block: "nearest", inline: "nearest", behavior: "instant"});  /* ends a smooth scroll still bringing the trigger in */
  if (o.at) placeAt(el, o.at.x, o.at.y); else placeNear(el, trig, trig.closest("#menubar") ? 2 : 4);
  MENU = {el, trig, run, at: performance.now(), key: menuKey(trig), ret: o.ret || null, real};
  if (real) trig.setAttribute("aria-expanded", "true");
  if (o.ret) o.ret.classList.add("ctx-on");
  el.addEventListener("pointermove", e => { const b = e.target.closest("[data-mi]"); if (b && document.activeElement !== b) b.focus({preventScroll: true}); });
  const items = menuItems();
  const target = focus === "last" ? items[items.length - 1] : focus === "first" ? items[0] : (el.querySelector('[aria-checked="true"]') || items[0]);
  if (target) target.focus({preventScroll: true});
}
const menuKey = trig => ["menu", "id", "i", "from", "for", "plat"].filter(a => trig.dataset[a] != null).map(a => `[data-${a}="${trig.dataset[a]}"]`).join("");
function refocusTrig(key, trig) {
  if (trig && document.contains(trig) && trig.offsetParent !== null) { trig.focus(); return; }
  const again = key && $(key); if (again) again.focus();
}
function closeMenu(ret = true) {
  if (!MENU) return;
  const {el, trig, key, real} = MENU, back = MENU.ret; MENU = null; el.remove();
  if (back) back.classList.remove("ctx-on");
  if (real && document.contains(trig)) trig.setAttribute("aria-expanded", "false");
  if (ret) refocusTrig(key, back && document.contains(back) ? back : trig);
}
function pickMenu(i) {
  if (!MENU) return;
  const it = MENU.run[i], {key} = MENU, trig = MENU.ret && document.contains(MENU.ret) ? MENU.ret : MENU.trig;
  if (!it || it.disabled) return;
  closeMenu(false);
  if (it.run) it.run();
  if (!it.keepFocus) setTimeout(() => { if (!$(".pal-back") && !$("#ren") && document.activeElement === document.body) refocusTrig(key, trig); }, 0);
}

/* ---------- tooltip layer: 400 ms on hover, on keyboard focus too; Esc hides; native titles move here ---------- */
let TIP = null, tipT = 0, tipFor = null;
function showTip(el) {
  const s = el.getAttribute("data-tip"); if (!s || !document.contains(el) || MENU) return;
  if (!TIP) { TIP = document.createElement("div"); TIP.id = "tip"; TIP.setAttribute("role", "tooltip"); document.body.appendChild(TIP); }
  TIP.textContent = s; TIP.hidden = false; tipFor = el;
  const r = el.getBoundingClientRect(), w = TIP.offsetWidth, hgt = TIP.offsetHeight;
  let top = r.bottom + 8; if (top + hgt > innerHeight - 8) top = r.top - hgt - 8;
  const left = Math.min(innerWidth - w - 8, Math.max(8, r.left + r.width / 2 - w / 2));
  TIP.style.left = Math.round(left) + "px"; TIP.style.top = Math.round(Math.max(8, top)) + "px";
  const name = (el.getAttribute("aria-label") || el.textContent || "").trim();
  if (name !== s) el.setAttribute("aria-describedby", "tip");
}
function hideTip() { clearTimeout(tipT); if (TIP) TIP.hidden = true; if (tipFor) tipFor.removeAttribute("aria-describedby"); tipFor = null; }
function tipify(root) {
  if (!root.querySelectorAll) return;
  (root.matches("[title]") ? [root] : []).concat($$("[title]", root)).forEach(el => {
    if (el.closest("svg")) return;
    const s = el.getAttribute("title"); el.removeAttribute("title");
    if (s && !el.hasAttribute("data-tip")) { el.setAttribute("data-tip", s); if (!el.hasAttribute("aria-label")) el.setAttribute("aria-description", s); }
  });
}
new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => n.nodeType === 1 && tipify(n)))).observe(document.body, {childList: true, subtree: true});
document.addEventListener("pointerover", e => {
  const el = e.target.closest && e.target.closest("[data-tip]");
  if (el === tipFor) return;
  hideTip();
  if (el) tipT = setTimeout(() => showTip(el), 400);
});
document.addEventListener("pointerdown", hideTip, true);
document.addEventListener("focusin", e => {
  const el = e.target.closest && e.target.closest("[data-tip]");
  hideTip();
  if (el && el.matches(":focus-visible")) tipT = setTimeout(() => showTip(el), 400);
});
document.addEventListener("focusout", hideTip);
document.addEventListener("scroll", e => {
  hideTip();
  if (!MENU || MENU.el.contains(e.target)) return;
  /* the menu follows its trigger while the trigger stays in view (smooth scroll after focus, wheel);
     once the trigger leaves its scroller the menu closes and, if it held focus, focus goes back without scrolling */
  const {trig} = MENU, r = trig.getBoundingClientRect();
  const box = e.target.getBoundingClientRect ? e.target.getBoundingClientRect() : {top: 0, bottom: innerHeight};
  if (trig.isConnected && r.width && r.bottom > box.top && r.top < box.bottom) return placeNear(MENU.el, trig);
  const had = MENU.el.contains(document.activeElement);
  closeMenu(false);
  if (had && trig.isConnected) trig.focus({preventScroll: true});
}, true);

/* ---------- column splitters (F6) ---------- */
/* stage V (F22): a narrow sidebar and an inspector that rests as a 32 px rail, so the chat takes the free space */
const COL = {side: {min: 200, max: 360, def: 248, w: "sideW", off: "sideOff"}, right: {min: 320, max: 560, def: 400, w: "rightW", off: "rightOff"}};
const MAIN_MIN = 480, RAIL = 0, RRAIL = 32, COLLAPSE_PAST = 48;  /* RAIL: the 52 px icon rail is gone (HIG round, R03) */
const clampW = (c, v) => Math.min(c.max, Math.max(c.min, Math.round(v)));
/* stage V (F32): the project inspector belongs to chats; Agent and Bots have none */
const insMode = () => !!S.page || S.view === "chat" || (S.view === "bots" && S.botChat);
const railMode = () => insMode() && innerWidth >= 720 && innerWidth >= RAIL + COL.side.min + MAIN_MIN + COL.right.min && P.rightOff;
function layout() {
  const app = $("#app"); if (!app) return;
  const vw = innerWidth, desk = vw >= 720, wide = vw >= RAIL + COL.side.min + MAIN_MIN + COL.right.min;
  let sw = P.sideOff ? 0 : clampW(COL.side, P.sideW), rw = P.rightOff || !insMode() ? 0 : clampW(COL.right, S.rtab === "files" && P.rightW === DEF.rightW ? COL.right.min : P.rightW);  /* F34: the tree opens narrow */
  if (desk) {
    const avail = vw - RAIL - MAIN_MIN;
    if (!wide) { rw = 0; }                                             /* the inspector becomes a drawer (toggle) */
    if (sw + rw > avail && rw) rw = Math.max(COL.right.min, avail - sw);
    if (sw + rw > avail && sw) sw = Math.max(COL.side.min, avail - rw);
    if (sw > avail) sw = Math.max(0, Math.min(sw, vw - RAIL - 400));
  }
  const rail = railMode(); if (rail) rw = RRAIL;
  app.style.setProperty("--side-w", sw + "px"); app.style.setProperty("--right-w", rw + "px");
  app.classList.toggle("side-off", desk && !sw); app.classList.toggle("right-off", rail); app.classList.toggle("no-insp", !insMode());
  if (app.dataset.rail !== String(rail)) { const was = app.dataset.rail; app.dataset.rail = rail; if (was != null && $("#right").childElementCount) renderRight(); }
  app.classList.toggle("drawer", desk && !wide);
  [["splitSide", COL.side, sw], ["splitRight", COL.right, rw]].forEach(([id, c, w]) => {
    const h = $("#" + id); if (!h) return;
    h.setAttribute("aria-valuenow", w); h.setAttribute("aria-valuetext", w ? t("widthPx", {n: w}) : t("collapsed"));
    h.hidden = !desk || (id === "splitRight" && !wide);
  });
}
function setCol(name, w, collapse) {
  const c = COL[name];
  if (collapse != null) P[c.off] = collapse;
  if (w != null) P[c.w] = clampW(c, w);
  layout();
}
function initSplitters() {
  const app = $("#app");
  [["splitSide", "side", "side", "resizeSide"], ["splitRight", "right", "right", "resizeRight"]].forEach(([id, name, ctl, lbl]) => {
    if ($("#" + id)) return;
    const c = COL[name], h = document.createElement("div");
    h.id = id; h.className = "split"; h.tabIndex = 0;
    Object.entries({role: "separator", "aria-orientation": "vertical", "aria-controls": ctl, "aria-label": t(lbl), "aria-valuemin": c.min, "aria-valuemax": c.max, "data-tip": t("splitTip")}).forEach(([k, v]) => h.setAttribute(k, v));
    app.appendChild(h);
    const sign = name === "side" ? 1 : -1;
    h.addEventListener("pointerdown", e => {
      if (e.button !== 0) return;
      e.preventDefault(); h.setPointerCapture(e.pointerId); h.focus({preventScroll: true});
      const r = app.getBoundingClientRect(); document.body.classList.add("dragging");
      const move = ev => {
        const raw = name === "side" ? ev.clientX - r.left - RAIL : r.right - ev.clientX;
        if (raw < c.min - COLLAPSE_PAST) setCol(name, null, true); else setCol(name, raw, false);
      };
      const up = () => { h.removeEventListener("pointermove", move); h.removeEventListener("pointerup", up); h.removeEventListener("pointercancel", up); document.body.classList.remove("dragging"); savePrefs(); };
      h.addEventListener("pointermove", move); h.addEventListener("pointerup", up); h.addEventListener("pointercancel", up);
    });
    h.addEventListener("dblclick", () => { setCol(name, c.def, false); savePrefs(); toast(t("widthReset")); });
    h.addEventListener("keydown", e => {
      const cur = P[c.off] ? 0 : clampW(c, P[c.w]), step = e.shiftKey ? 32 : 8;
      let w = null;
      if (e.key === "ArrowRight") w = cur + sign * step; else if (e.key === "ArrowLeft") w = cur - sign * step;
      else if (e.key === "Home") w = c.min; else if (e.key === "End") w = c.max;
      else if (e.key === "Enter") { e.preventDefault(); setCol(name, null, !P[c.off]); savePrefs(); return; }
      else return;
      e.preventDefault(); e.stopPropagation();
      if (P[c.off] && w > 0) setCol(name, Math.max(c.min, w), false); else setCol(name, w, false);
      savePrefs();
    });
  });
  layout();
}
function togglePanel(name) {
  const c = COL[name];
  if (name === "right" && $("#app").classList.contains("drawer")) { S.insp = !S.insp; renderAll(); return; }
  P[c.off] = !P[c.off]; savePrefs(); layout(); renderTop();
}
addEventListener("resize", () => { layout(); closeMenu(false); hideTip(); });

/* ---------- message actions (F5) and the chat / message menus (F3) ---------- */
function turnText(i) {
  const el = $(`.turn[data-i="${i}"]`); if (!el) return "";
  const c = el.cloneNode(true); $$(".mact,.tfoot,.sr,.reason,button", c).forEach(x => x.remove());
  return c.innerText.replace(/\n{3,}/g, "\n\n").trim();
}
function copyText(s) {
  const ok = () => toast(t("copied")), fallback = () => { const ta = document.createElement("textarea"); ta.value = s; ta.className = "sr"; document.body.appendChild(ta); ta.select(); try { document.execCommand("copy"); ok(); } catch (e) { toast(t("copyFail")); } ta.remove(); };
  try { navigator.clipboard.writeText(s).then(ok, fallback); } catch (e) { fallback(); }
}
function userTextBefore(th, i) { let j = i; while (j >= 0 && !(th.turns[j].u || th.turns[j].text != null)) j--; return j < 0 ? "" : th.turns[j].text != null ? th.turns[j].text : t(th.turns[j].u); }
function msgAction(a, i) {
  const th = thread(S.cur); if (!th) return;
  if (a === "copy") copyText(turnText(i));
  if (a === "edit") { S.draft = userTextBefore(th, i); refreshComposer(); const ta = $("#input"); if (ta) { ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length); } toast(t("editHint")); }
  if (a === "retry") { const q = userTextBefore(th, i); if (q && !S.live) send(q); else toast(t("retryBusy")); }
  if (a === "fork") {
    const c = JSON.parse(JSON.stringify(th)); c.id = "f" + Date.now(); c.title = t("forkOf", {n: title(th)}); c.turns = c.turns.slice(0, i + 1); c.pinned = false; c.when = now(); c.st = "input";
    S.threads.unshift(c); S.cur = c.id; renderAll(); toast(t("forkOk"));
  }
}
MENUS.msg = trig => {
  const i = +trig.dataset.i, th = thread(S.cur), turn = th && th.turns[i], user = turn && (turn.u || turn.text != null);
  return {label: t("msgActions"), groups: [{items: [
    {label: t("copy"), icon: "copy", run: () => msgAction("copy", i)},
    user ? {label: t("editResend"), icon: "edit", run: () => msgAction("edit", i), keepFocus: true} : {label: t("retryTurn"), icon: "refresh", run: () => msgAction("retry", i)},
    {label: t("forkHere"), icon: "branch", sub: t("forkSub"), run: () => msgAction("fork", i)}]},
    turn && turn.reason ? {head: t("reasonH"), items: ["hidden", "collapsed", "expanded"].map(v => ({label: t("rsn_" + v), checked: P.reasoning === v, run: () => setPref("reasoning", v)}))} : {items: []}]};
};
MENUS.chat = trig => {
  const id = trig.dataset.id, th = thread(id); if (!th) return {groups: []};
  const g = [{items: [
    {label: t("rename"), icon: "edit", kbd: "F2", run: () => chatAction(id, "rename"), keepFocus: true},
    {label: t(th.pinned ? "unpin" : "pin"), icon: "pin", run: () => chatAction(id, "pin")},
    {label: t("duplicate"), icon: "copy", run: () => chatAction(id, "dup")},
    {label: t(th.archived ? "unarchive" : "archive"), icon: "archive", run: () => chatAction(id, "archive")}]},
    {items: [{label: t("delete"), icon: "trash", danger: true, run: () => chatAction(id, "delete")}]}];
  if (trig.dataset.from === "head") g.push({head: t("reasonH"), note: t("reasonNote"), items: ["hidden", "collapsed", "expanded"].map(v => ({label: t("rsn_" + v), checked: P.reasoning === v, run: () => setPref("reasoning", v)}))});
  return {label: t("chatActions", {n: title(th)}), groups: g};
};
function toastUndo(msg, undo) {
  let el = $(".toast.undo");
  if (!el) { el = document.createElement("div"); el.className = "toast undo"; el.setAttribute("role", "status"); document.body.appendChild(el); }
  el.innerHTML = `<span>${esc(msg)}</span><button class="btn sm">${t("undo")}</button>`; el.hidden = false;
  const tm_ = setTimeout(() => (el.hidden = true), 6000);
  el.querySelector("button").addEventListener("click", () => { clearTimeout(tm_); el.hidden = true; undo(); });
}

/* ---------- command palette (F10): Cmd/Ctrl+K; sources come from areas.js (paletteItems) ---------- */
let PAL = null;
function openPalette() {
  if (PAL) return;
  closeMenu(false); hideTip();
  const back = document.createElement("div"); back.className = "pal-back";
  back.innerHTML = `<div class="pal" role="dialog" aria-modal="true" aria-label="${esc(t("palette"))}"><div class="pal-in">${icon("search")}<input id="palq" role="combobox" aria-expanded="true" aria-controls="palList" aria-autocomplete="list" autocomplete="off" spellcheck="false" placeholder="${esc(t("palPh"))}"><kbd class="kbd">Esc</kbd></div>
    <div class="pal-list" id="palList" role="listbox" aria-label="${esc(t("palette"))}"></div><p class="pal-foot"><span><kbd class="kbd">↑</kbd><kbd class="kbd">↓</kbd> ${t("palMove")}</span><span><kbd class="kbd">Enter</kbd> ${t("palRun")}</span><span><kbd class="kbd">Esc</kbd> ${t("palClose")}</span></p></div>`;
  document.body.appendChild(back);
  PAL = {back, ret: document.activeElement, items: [], i: 0};
  const q = $("#palq");
  q.addEventListener("input", () => palRender(q.value));
  q.addEventListener("keydown", e => {
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); palMove(e.key === "ArrowDown" ? 1 : -1); }
    else if (e.key === "Enter") { e.preventDefault(); palRun(PAL.i); }
    else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); closePalette(); }
    else if (e.key === "Tab") e.preventDefault();
  });
  back.addEventListener("pointerdown", e => { if (e.target === back) closePalette(); });
  back.addEventListener("click", e => { const o = e.target.closest("[data-po]"); if (o) palRun(+o.dataset.po); });
  back.addEventListener("pointermove", e => { const o = e.target.closest("[data-po]"); if (o && +o.dataset.po !== PAL.i) { PAL.i = +o.dataset.po; palMark(); } });
  palRender("");
  q.focus();
}
function palRender(qs) {
  const all = paletteItems(), q = qs.trim();
  const hit = q ? all.filter(x => findIn(x.label + " " + (x.sub || ""), q) >= 0) : all.filter(x => x.top);
  const groups = [...new Set(hit.map(x => x.group))];
  PAL.items = []; let html = "";
  groups.forEach(g => {
    const rows = hit.filter(x => x.group === g).slice(0, q ? 8 : 6);
    html += `<div role="group" aria-labelledby="pg-${g}"><div class="pal-g" id="pg-${g}">${t("pg_" + g)}</div>` + rows.map(x => { const i = PAL.items.push(x) - 1; return `<div class="pal-o" role="option" id="po-${i}" data-po="${i}" aria-selected="false">${icon(x.icon || "info", "s")}<span class="pt">${q ? markText(x.label, q) : esc(x.label)}</span>${x.sub ? `<small>${q ? markText(x.sub, q) : esc(x.sub)}</small>` : ""}${x.kbd ? `<kbd class="kbd">${esc(x.kbd)}</kbd>` : ""}</div>`; }).join("") + "</div>";
  });
  $("#palList").innerHTML = html || `<div class="pal-empty">${icon("search")}<b>${md(t("palNone", {q}))}</b><span>${t("palNoneHelp")}</span></div>`;
  PAL.i = 0; palMark();
}
function palMark() {
  $$(".pal-o", PAL.back).forEach(o => o.setAttribute("aria-selected", String(+o.dataset.po === PAL.i)));
  const o = $("#po-" + PAL.i), q = $("#palq");
  if (o) { q.setAttribute("aria-activedescendant", o.id); o.scrollIntoView({block: "nearest"}); } else q.removeAttribute("aria-activedescendant");
}
function palMove(d) { if (!PAL.items.length) return; PAL.i = (PAL.i + d + PAL.items.length) % PAL.items.length; palMark(); }
function palRun(i) { const x = PAL && PAL.items[i]; if (!x) return; closePalette(true); x.run(); }
function closePalette(noReturn) {
  if (!PAL) return;
  const {back, ret} = PAL; PAL = null; back.remove();
  if (noReturn) return;
  // back to the element that had focus; opened with nothing focused (Cmd/Ctrl+K on the page) or with that element gone,
  // focus lands on the title-bar palette button, the palette's own trigger, never on <body>
  const to = [ret, $(".top .cmdk")].find(e => e && e !== document.body && document.contains(e) && e.getClientRects().length);
  if (to) to.focus();
}

/* ---------- global listeners (capture: they run before views.js onClick / onKey) ---------- */
document.addEventListener("click", e => {
  const mi = e.target.closest(".menu [data-mi]");
  if (mi) { e.preventDefault(); e.stopPropagation(); pickMenu(+mi.dataset.mi); return; }
  if (e.target.closest("#menu")) { e.stopPropagation(); return; }
  const trig = e.target.closest("[data-menu]");
  if (trig) {
    e.preventDefault(); e.stopPropagation();
    if (MENU && MENU.trig === trig) { if (performance.now() - MENU.at > 300) closeMenu(true); }
    else openMenu(trig, "checked");
    return;
  }
  if (MENU) closeMenu(false);
  const ma = e.target.closest("[data-mact]");
  if (ma) { e.stopPropagation(); msgAction(ma.dataset.mact, +ma.dataset.i); return; }
  const u = e.target.closest("[data-ui]");
  if (u) { e.stopPropagation(); uiAction(u.dataset.ui, u); }
}, true);
document.addEventListener("keydown", e => {
  if (e.key === "Escape" && TIP && !TIP.hidden) hideTip();
  if (PAL) return;
  if (MENU) {
    const items = menuItems(), i = items.indexOf(document.activeElement);
    const go = n => { e.preventDefault(); e.stopPropagation(); if (items.length) items[(n + items.length) % items.length].focus(); };
    if (e.key === "ArrowDown") return go(i + 1);
    if (e.key === "ArrowUp") return go(i < 0 ? items.length - 1 : i - 1);
    if (e.key === "Home") return go(0);
    if (e.key === "End") return go(items.length - 1);
    if (e.key === "Escape" || e.key === "Tab") { e.preventDefault(); e.stopPropagation(); return closeMenu(true); }
    if ((e.key === "Enter" || e.key === " ") && i >= 0) { e.preventDefault(); e.stopPropagation(); return pickMenu(i); }
    if (e.key.length === 1 && !e.metaKey && !e.ctrlKey && !e.altKey) {
      const c = fold(e.key), start = i + 1, n = items.length;
      for (let s = 0; s < n; s++) { const x = items[(start + s) % n]; if (fold(x.textContent.trim()).startsWith(c)) { e.preventDefault(); e.stopPropagation(); x.focus(); break; } }
    }
    return;
  }
  const trig = e.target.closest && e.target.closest("[data-menu]");
  if (trig && ["Enter", " ", "ArrowDown", "ArrowUp"].includes(e.key)) { e.preventDefault(); e.stopPropagation(); openMenu(trig, e.key === "ArrowUp" ? "last" : "checked"); return; }
  const typing = e.target.closest && e.target.closest("input,textarea,select,[contenteditable]");
  if ((e.metaKey || e.ctrlKey) && !e.altKey && e.key.toLowerCase() === "k") { e.preventDefault(); e.stopPropagation(); openPalette(); return; }
  if (e.key === "/" && !typing && !e.metaKey && !e.ctrlKey) { const q = $("#q"); if (q) { e.preventDefault(); e.stopPropagation(); q.focus(); q.select(); } return; }
  if (e.key === "F2" && !typing) { const b = e.target.closest && e.target.closest('[data-act="thread"]'); if (b) { e.preventDefault(); chatAction(b.dataset.id, "rename"); } }
  if (e.key === "Escape" && e.target.id === "q" && S.q) { e.preventDefault(); e.stopPropagation(); S.q = ""; e.target.value = ""; renderChatList(); }
}, true);
document.addEventListener("input", e => { if (e.target.id === "q") { S.q = e.target.value; renderChatList(); } if (e.target.id === "ffilter") { S.filter = e.target.value; renderFilesList(); } });
function uiAction(a, el) {
  if (a === "clearq") { S.q = ""; renderSide(); const q = $("#q"); if (q) q.focus(); }
  if (a === "palette") openPalette();
  if (a === "side") togglePanel("side");
  if (a === "right") togglePanel("right");
  if (UI_ACT[a]) UI_ACT[a](el);
}
const UI_ACT = {};
