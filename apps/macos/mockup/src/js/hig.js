"use strict";
/* HIG round: system appearance, the emulated macOS menu bar, keyboard shortcuts, context menus, the undo manager, the
   inactive window and the Keyboard Shortcuts window. Loaded after areas.js and before views.js (which calls init).
   Items a browser cannot perform say so in a toast; DESIGN-HIG.md "Native notes" names the AppKit or SwiftUI API. */

/* ---------- appearance: System follows prefers-color-scheme live; Light and Dark override it for this app ---------- */
const DARK_MQ = window.matchMedia ? matchMedia("(prefers-color-scheme: dark)") : null;
const sysDark = () => P.appearance === "dark" || (P.appearance !== "light" && !!(DARK_MQ && DARK_MQ.matches));
const themeNow = () => P.theme === "auto" ? (sysDark() ? "studio-dark" : "studio-light") : P.theme;
if (DARK_MQ && DARK_MQ.addEventListener) DARK_MQ.addEventListener("change", () => { if (P.appearance === "system") renderAll(); });
const sideOpen = () => innerWidth < 720 ? S.mpane === "side" : !P.sideOff;

/* ---------- undo manager: chat and file actions push a named step; Edit > Undo, Cmd+Z and the toast's Undo pop it ---------- */
const UNDO = [], REDO = [];
const undoSnap = () => ({order: S.threads.slice(), flags: S.threads.map(th => [th, th.title, th.pinned, th.archived]), cur: S.cur, chg: JSON.stringify(S.chg)});
function undoRestore(s) {
  S.threads.splice(0, S.threads.length, ...s.order);
  s.flags.forEach(([th, ti, pin, arch]) => { th.title = ti; th.pinned = pin; th.archived = arch; });
  S.cur = s.cur; S.chg = JSON.parse(s.chg);
}
function undoable(label, fn) {
  const before = undoSnap(); fn();
  const step = {label, before, after: undoSnap()};
  UNDO.push(step); if (UNDO.length > 50) UNDO.shift(); REDO.length = 0;
  return step;
}
function undoStep(only) {
  const u = UNDO[UNDO.length - 1];
  if (!u || (only && only !== u)) { toast(t("nothingUndo")); return; }
  UNDO.pop(); undoRestore(u.before); REDO.push(u); renderAll(); toast(t("undone", {n: u.label}));
}
function redoStep() { const u = REDO.pop(); if (!u) return; undoRestore(u.after); UNDO.push(u); renderAll(); }

/* ---------- small actions shared by the menu bar, the shortcuts and the context menus ---------- */
/* English menu items use Title Case (HIG round, C41); other languages keep their own capitalisation */
const SMALLW = new Set("a an and as at but by for in of on or the to with from into via vs".split(" "));
const titleCase = s => P.lang !== "en" ? s : s.replace(/[A-Za-z][a-z']*/g, (w, i) => i && SMALLW.has(w) ? w : w[0].toUpperCase() + w.slice(1));
const nativeOnly = lbl => () => toast(t("nativeOnly", {n: lbl}));
const mitem = (k, kbd, run, o = {}) => Object.assign({label: t(k), kbd: kbd || "", run: run || nativeOnly(t(k))}, o);
function newChatNow() { newChat(); S.view = "chat"; S.page = null; S.mpane = "main"; renderAll(); const i = $("#input"); if (i) i.focus(); }
function focusSearch() { if (innerWidth < 720) { S.mpane = "side"; renderAll(); } else if (P.sideOff) togglePanel("side"); const q = $("#q"); if (q) { q.focus(); q.select(); } }
function pendingAp() { const th = thread(S.cur), x = th && th.turns.find(tu => tu.ap && S.aps[tu.ap] && S.aps[tu.ap].state === "pending"); return x ? x.ap : null; }
function toggleFull() {
  const d = document;
  if (d.fullscreenElement) { if (d.exitFullscreen) d.exitFullscreen(); return; }
  const r = d.documentElement.requestFullscreen && d.documentElement.requestFullscreen();
  if (r && r.catch) r.catch(() => toast(t("nativeOnly", {n: t("mi_fullScreen")})));
}
function selectAllTx() {
  const tx = $("#tx .tx-in") || $("#main"); if (!tx) return;
  const r = document.createRange(); r.selectNodeContents(tx);
  const s = getSelection(); s.removeAllRanges(); s.addRange(r);
}
function copySel() { const s = String(getSelection() || ""); if (s.trim()) copyText(s); }

/* ---------- the inactive window: grey lights, unemphasized selection, opaque material (also a Demo menu toggle) ---------- */
function applyInactive() {  /* the main window is inactive while Settings is key; the whole app while blurred */
  const de = document.documentElement; de.classList.toggle("inactive", !!(S.inactive || S.blurred || S.win)); de.classList.toggle("appoff", !!(S.inactive || S.blurred));
}
addEventListener("blur", () => setTimeout(() => { if (document.activeElement && document.activeElement.tagName === "IFRAME") return; S.blurred = true; applyInactive(); }, 0));
addEventListener("focus", () => { S.blurred = false; applyInactive(); });

/* ---------- menu bar: App, File, Edit, View, Chat, Run, Demo, Window, Help ---------- */
const MB = ["app", "file", "edit", "view", "chat", "run", "demo", "window", "help"];
function renderMenubar() {
  const el = $("#menubar"); if (!el || el.dataset.lang === P.lang) return;
  el.dataset.lang = P.lang;
  el.innerHTML = `<div class="mbr" role="menubar" aria-label="${esc(t("menubar"))}">${MB.map((m, i) => `<button class="mbt${i ? "" : " app"}" role="menuitem" id="mb-${m}" data-menu="mb_${m}" aria-haspopup="menu" aria-expanded="false" tabindex="${i ? -1 : 0}">${i ? esc(t("mb_" + m)) : "Tombolo"}</button>`).join("")}</div>`;
}
function mbStep(from, dir, open) {
  const ts = $$("#menubar [data-menu]"), i = ts.indexOf(from), n = dir === "home" ? ts[0] : dir === "end" ? ts[ts.length - 1] : ts[(i + dir + ts.length) % ts.length];
  ts.forEach(x => (x.tabIndex = x === n ? 0 : -1));
  if (open) openMenu(n, "first"); else n.focus();
}
function focusMenubar() { const b = $("#menubar [tabindex='0']") || $("#menubar .mbt"); if (b && b.offsetParent !== null) b.focus(); }
MENUS.mb_app = () => ({label: "Tombolo", cls: "mbm", groups: [
  {items: [mitem("mi_about", "", () => openSettings("about"))]},
  {items: [mitem("mi_settings", "⌘,", () => openSettings())]},
  {items: [mitem("mi_hide", "⌘H"), mitem("mi_hideOthers", "⌥⌘H"), mitem("mi_showAll")]},
  {items: [mitem("mi_quit", "⌘Q")]}]});
MENUS.mb_file = () => {
  const pj = MENUS.project(), recent = (pj.groups[0] || {items: []}).items.filter(x => x.checked != null);
  return {label: t("mb_file"), cls: "mbm", groups: [
    {items: [mitem("mi_newChat", "⌘N", newChatNow), mitem("mi_openProject", "⌘O")]},
    {head: t("mi_openRecent"), items: recent},
    {items: [mitem("mi_newWindow", ""), mitem("mi_close", "⌘W", S.win ? closeWin : null), mitem("mi_export", "⇧⌘E")]}]};
};
MENUS.mb_edit = () => {
  const u = UNDO[UNDO.length - 1], r = REDO[REDO.length - 1], th = thread(S.cur);
  return {label: t("mb_edit"), cls: "mbm", groups: [
    {items: [{label: u ? t("mi_undoX", {n: u.label}) : t("mi_undo"), kbd: "⌘Z", disabled: !u, run: () => undoStep()},
             {label: r ? t("mi_redoX", {n: r.label}) : t("mi_redo"), kbd: "⇧⌘Z", disabled: !r, run: redoStep}]},
    {items: [mitem("mi_cut", "⌘X"), mitem("mi_copy", "⌘C", copySel), mitem("mi_paste", "⌘V", () => toast(t("pasteHint"))), mitem("mi_selectAll", "⌘A", selectAllTx)]},
    {items: [mitem("mi_find", "⌘F"), mitem("mi_searchChats", "⌥⌘F", focusSearch, {keepFocus: true})]},
    {items: [mitem("mi_rename", "F2", () => { if (P.sideOff && innerWidth >= 720) togglePanel("side"); chatAction(th.id, "rename"); }, {disabled: !th, keepFocus: true})]}]};
};
MENUS.mb_view = () => ({label: t("mb_view"), cls: "mbm", groups: [
  {items: [mitem(sideOpen() ? "mi_hideSide" : "mi_showSide", "⌃⌘S", () => togglePanel("side")), mitem(inspOpen() ? "mi_hideInsp" : "mi_showInsp", "⌥⌘I", toggleInsp)]},
  {head: t("areas"), items: [["chat", "chats", "⌘1"], ["agent", "v_agent", "⌘2"], ["bots", "v_bots", "⌘3"]].map(([v, k, kb]) => ({label: t(k), kbd: kb, checked: !S.page && S.view === v, run: () => goView(v)}))},
  {head: t("lay_title"), items: [...LAYOUTS.map(l => ({label: t("lay_" + l.id), checked: layMatch(l.c), run: () => applyLayout(l.c, t("lay_" + l.id))})),
    {label: t("mi_simple"), checked: simpleUI(), run: () => setLmode(simpleUI() ? "advanced" : "simple")}, mitem("mi_layouts", "⌃⌘L", () => openWin("layouts"), {keepFocus: true})]},
  {head: t("mi_editorTheme"), items: ["auto", ...THEMES].map(x => ({label: t("th_" + x), checked: P.theme === x, run: () => setPref("theme", x)}))},
  {items: [mitem(document.fullscreenElement ? "mi_exitFullScreen" : "mi_fullScreen", "⌃⌘F", toggleFull)]}]});
MENUS.mb_chat = () => {
  const th = thread(S.cur), ap = pendingAp();
  return {label: t("mb_chat"), cls: "mbm", groups: [
    {items: [mitem("mi_send", "↩", () => send(), {disabled: !th || !(S.draft || "").trim()}), mitem("mi_stop", "⌘.", stopRun, {disabled: !S.live}), mitem("mi_btw", "", () => openBtw(""))]},
    {items: [mitem("mi_allow", "Y", () => decide(ap, "once"), {disabled: !ap}), mitem("mi_deny", "N", () => decide(ap, "deny"), {disabled: !ap})]},
    {items: th ? [mitem(th.pinned ? "mi_unpin" : "mi_pin", "", () => chatAction(th.id, "pin")), mitem(th.archived ? "mi_unarchive" : "mi_archive", "", () => chatAction(th.id, "archive")),
      mitem("mi_delete", "", () => chatAction(th.id, "delete"), {danger: true})] : []},
    {items: [mitem("mi_palette", "⌘K", openPalette, {keepFocus: true})]}]};
};
MENUS.mb_run = () => ({label: t("mb_run"), cls: "mbm", groups: [
  {items: [mitem("mi_run", "⌘R", () => startRun(), {disabled: !!S.live}), mitem("mi_runStop", "⌘.", stopRun, {disabled: !S.live})]},
  ...MENUS.target().groups]});
MENUS.mb_demo = () => ({label: t("mb_demo"), cls: "mbm", groups: [
  ...MENUS.lang().groups,  /* F3 quick language menu: the globe left the toolbar (C05) */
  {head: t("language"), items: LANGS.map(l => ({label: l[1], sub: l[2], checked: P.lang === l[0], run: () => setPref("lang", l[0])}))},
  ...MENUS.demo().groups.map(g => ({...g, items: g.items.map(i => ({...i, label: titleCase(i.label)}))})),
  {items: [{label: t("mi_inactive"), checked: !!S.inactive, run: () => { S.inactive = !S.inactive; applyInactive(); }}]}]});
MENUS.mb_window = () => {
  const th = thread(S.cur);
  return {label: t("mb_window"), cls: "mbm", groups: [
    {items: [mitem("mi_minimize", "⌘M"), mitem("mi_zoom", ""), mitem("mi_front", "")]},
    {items: [{label: "Tombolo · " + (th ? title(th) : t("chats")), checked: !S.win, run: () => { if (S.win) closeWin(); }},
      ...(S.win ? [{label: S.win === "keys" ? t("mi_shortcuts") : S.win === "layouts" ? t("lay_title") : t("settings"), checked: true, run: focusWin, keepFocus: true}] : [])]}]};
};
MENUS.mb_help = () => ({label: t("mb_help"), cls: "mbm", groups: [{items: [
  mitem("mi_help", "⌘?", () => openWin("keys"), {keepFocus: true}), mitem("mi_shortcuts", "", () => openWin("keys"), {keepFocus: true}), mitem("mi_notes", "")]}]});

/* ---------- context menus: right-click, Shift+F10 or the Menu key; Esc closes and returns focus to the item ---------- */
MENUS.file = trig => {
  const p = trig.dataset.path, tid = trig.dataset.t || null, st = tid ? fileState(tid, p) : null;
  return {label: t("fileActions", {n: short(p)}), groups: [
    {items: [{label: t("fm_open"), icon: "file", run: () => openFile(p, null)}, {label: t("fm_diff"), icon: "eye", disabled: !tid, run: () => openFile(p, tid)},
      {label: t("fm_copyPath"), icon: "copy", run: () => copyText(p)}]},
    {items: tid ? [{label: t("keep"), icon: "check", disabled: st === "kept", run: () => mark(tid, [p], "kept")},
      {label: t("revert"), icon: "undo", danger: true, disabled: st === "reverted", run: () => mark(tid, [p], "reverted")}] : []}]};
};
MENUS.ap = trig => ({label: t("apActions"), groups: [{items: [
  {label: t("allowOnce"), icon: "check", kbd: "Y", run: () => decide(trig.dataset.id, "once")}, {label: t("deny"), icon: "x", kbd: "N", run: () => decide(trig.dataset.id, "deny")}]}]});
MENUS.sideblank = () => ({label: t("chats"), groups: [{items: [{label: t("mi_newChat"), icon: "plus", kbd: "⌘N", run: newChatNow}]}]});
function ctxFor(el) {
  if (!el || !el.closest) return null;
  let x = el.closest("#chatlist .crow");
  if (x) { const m = x.querySelector('[data-menu="chat"]'); return m && {name: "chat", trig: m, ret: x.querySelector(".chat") || m}; }
  x = el.closest("[data-act=open][data-path]");
  if (x) return {name: "file", trig: x, ret: x};
  x = el.closest(".turn");
  if (x) { const m = x.querySelector('[data-menu="msg"]'); if (m) return {name: "msg", trig: m, ret: m}; }
  x = el.closest(".ap");
  if (x) { const b = x.querySelector('[data-act="ap"][data-id]'); if (b) return {name: "ap", trig: b, ret: el.closest("button") || b}; }
  if (el.closest("#side")) { const b = $("#side [data-act=newchat]"); if (b) return {name: "sideblank", trig: b, ret: b}; }
  return null;
}
function ctxOpen(el, at) {
  const c = ctxFor(el); if (!c) return false;
  const r = c.ret.getBoundingClientRect();
  openMenu(c.trig, "first", {name: c.name, at: at || {x: r.left + 16, y: r.bottom}, ret: c.ret});
  return true;
}
document.addEventListener("contextmenu", e => {
  if (e.target.closest && e.target.closest("input,textarea,select,[contenteditable],a[href]")) return;  /* the text and link menus stay native */
  if (String(getSelection() || "").trim()) return;
  if (ctxOpen(e.target, e.button === 2 || e.clientX ? {x: e.clientX, y: e.clientY} : null)) e.preventDefault();
});

/* ---------- keyboard: menu bar navigation and the shortcut table (DESIGN-HIG.md section 5) ---------- */
const kHit = (e, fn) => { e.preventDefault(); e.stopPropagation(); fn(); };
document.addEventListener("keydown", e => {
  if (PAL) return;
  if (MENU) {
    if ((e.key === "ArrowRight" || e.key === "ArrowLeft") && MENU.trig.closest && MENU.trig.closest("#menubar")) kHit(e, () => mbStep(MENU.trig, e.key === "ArrowRight" ? 1 : -1, true));
    return;
  }
  const mt = e.target.closest && e.target.closest("#menubar [data-menu]");
  if (mt && ["ArrowRight", "ArrowLeft", "Home", "End"].includes(e.key)) return kHit(e, () => mbStep(mt, e.key === "Home" ? "home" : e.key === "End" ? "end" : e.key === "ArrowRight" ? 1 : -1, false));
  if (mt && e.key === "Escape") return kHit(e, () => { const m = $("#main"); mt.blur(); if (m) { m.tabIndex = -1; m.focus({preventScroll: true}); } });
  const tb = e.target.closest && e.target.closest('.swin-bar [role="tab"]');
  if (tb && ["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) return kHit(e, () => {
    const all = $$('.swin-bar [role="tab"]'), i = all.indexOf(tb), n = e.key === "Home" ? 0 : e.key === "End" ? all.length - 1 : (i + (e.key === "ArrowRight" ? 1 : all.length - 1)) % all.length;
    S.spane = all[n].dataset.v; renderWin(); const f = $(`.swin-bar [data-v="${S.spane}"]`); if (f) f.focus();
  });
  const typing = e.target.closest && e.target.closest("input,textarea,select,[contenteditable]");
  const cmd = e.metaKey || e.ctrlKey, c = e.code, plain = cmd && !e.altKey && !e.shiftKey;
  if (e.ctrlKey && e.metaKey && !e.altKey && c === "KeyS") return kHit(e, () => togglePanel("side"));
  if (e.ctrlKey && e.metaKey && !e.altKey && c === "KeyF") return kHit(e, toggleFull);
  if (e.ctrlKey && e.metaKey && !e.altKey && c === "KeyL") return kHit(e, () => (S.win === "layouts" ? closeWin() : openWin("layouts")));
  if (cmd && e.altKey && !e.shiftKey && c === "KeyI") return kHit(e, toggleInsp);
  if (cmd && e.altKey && !e.shiftKey && c === "KeyF") return kHit(e, focusSearch);
  if (e.ctrlKey && !e.metaKey && e.key === "F2") return kHit(e, focusMenubar);
  if (plain && /^Digit[123]$/.test(c)) return kHit(e, () => goView(["chat", "agent", "bots"][+c.slice(5) - 1]));
  if (plain && c === "KeyN") return kHit(e, newChatNow);
  if (plain && c === "KeyR") return kHit(e, () => { if (!S.live) startRun(); });
  if (cmd && !e.altKey && e.key === ".") return kHit(e, () => { if (S.live) stopRun(); });
  if (cmd && !e.altKey && c === "KeyZ" && !typing) return kHit(e, e.shiftKey ? redoStep : () => undoStep());
  if (cmd && !e.altKey && e.shiftKey && (e.key === "?" || c === "Slash")) return kHit(e, () => openWin("keys"));
  if (e.metaKey && !e.ctrlKey && !e.altKey && c === "KeyW" && S.win) return kHit(e, closeWin);
  if (((e.shiftKey && e.key === "F10") || e.key === "ContextMenu") && !typing) { if (ctxOpen(document.activeElement, null)) { e.preventDefault(); e.stopPropagation(); } }
}, true);
document.addEventListener("pointerover", e => {
  const mt = e.target.closest && e.target.closest("#menubar [data-menu]");
  if (mt && MENU && MENU.trig !== mt && MENU.trig.closest && MENU.trig.closest("#menubar")) openMenu(mt, "first");
});

/* ---------- windows: Settings (views.js) and Keyboard Shortcuts share one frame; Esc, Cmd+W or the red light close ---------- */
function openWin(w, sec) {
  if (!S.win) S.winRet = document.activeElement;
  S.win = w; if (sec) S.spane = sec;
  renderWin(); focusWin();
}
function closeWin() {
  if (!S.win) return;
  S.win = null; renderWin();
  const r = S.winRet; S.winRet = null;
  if (r && document.contains(r) && r.offsetParent !== null) r.focus(); else focusMenubar();
}
function focusWin() { const b = $('#swin [role="tab"][aria-selected="true"]') || $("#swin .wl-x"); if (b) b.focus(); }
function winFrame(ttl, bar, body) {
  return `<div class="swin-h"><div class="lights wl"><button class="wl-x" data-act="closewin" aria-label="${esc(t("swClose"))}" data-tip="${esc(t("swClose"))} (Esc)"></button><i aria-hidden="true"></i><i aria-hidden="true"></i></div><h2 class="swin-t" id="swin-t">${esc(ttl)}</h2><button class="btn sm swin-done" data-act="closewin">${esc(t("done"))}</button></div>${bar}${body}`;
}
function keysWin() {
  const rows = [["⌘,", t("mi_settings")], ["⌘N", t("mi_newChat")], ["⌘K", t("mi_palette")], ["⌥⌘F  /", t("mi_searchChats")],
    ["⌃⌘S", t("mi_showSide") + " · " + t("mi_hideSide")], ["⌥⌘I", t("mi_showInsp") + " · " + t("mi_hideInsp")], ["⌃⌘L", t("lay_title")], ["⌘1  ⌘2  ⌘3", t("sc_areas")],
    ["⌘R", t("mi_run")], ["⌘.", t("mi_stop")], ["⌘Z  ⇧⌘Z", t("mi_undo") + " · " + t("mi_redo")], ["↩", t("mi_send")], ["Y  N", t("sc_ap")],
    ["F2", t("mi_rename")], ["⇧F10", t("sc_ctx")], ["⌃F2", t("sc_menubar")], ["⌃⌘F", t("mi_fullScreen")], ["⌘?", t("mi_help")]];
  return winFrame(t("mi_shortcuts"), "", `<div class="swin-b"><table class="t keys"><thead><tr><th>${t("scH")}</th><th>${t("scDo")}</th></tr></thead><tbody>${rows.map(([k, d]) => `<tr><td><kbd class="kbd">${esc(k)}</kbd></td><td>${esc(d)}</td></tr>`).join("")}</tbody></table><p class="note mt8">${t("scNote")}</p></div>`);
}
