"use strict";
/* views: shell (toolbar, status bar, pane bar; the menu bar and windows are in hig.js), inspector frame, device pane, code view, settings, setup,
   events and init. Inspector tabs, the Agent and Bots areas, the top-bar menus and the palette sources live in
   areas.js. Every string interpolated into markup passes through esc() or md() (which escapes first), so user text
   cannot inject HTML. */
const THEME_CSS = document.getElementById("themes").textContent;

/* ---------- shell ---------- */
const tgtKey = () => S.target !== "both" ? S.target : P.onePlatform ? (P.platform === "ios" ? "ios" : "android") : "both";
const inspOpen = () => !insMode() ? false : innerWidth < 720 ? S.mpane === "right" : $("#app").classList.contains("drawer") ? S.insp : !P.rightOff;
function toggleInsp() {
  if (innerWidth < 720) { S.mpane = S.mpane === "right" ? "main" : "right"; renderAll(); return; }
  togglePanel("right");
}
function renderTop() {
  const tk = tgtKey(), th = thread(S.cur);
  const ib = (attrs, ic, lbl, cls = "", icls = "") => `<button class="ib${cls}" ${attrs} aria-label="${esc(lbl)}" data-tip="${esc(lbl)}">${icon(ic, icls)}</button>`;
  /* stage V (F21): one row. The chat title sits beside the traffic lights and opens the chat menu; Run, search and the inspector at the right */
  const area = t(S.view === "agent" ? "v_agent" : S.view === "bots" ? "v_bots" : "chats"), inChat = !S.page && (S.view === "chat" || (S.view === "bots" && S.botChat)) && th;
  const ttl = inChat ? `<button class="ttl-a" data-menu="chat" data-id="${th.id}" data-from="head" aria-haspopup="menu" aria-expanded="false" aria-label="${esc(t("chatActions", {n: title(th)}))}" data-tip="${esc(t("chatMenuTip"))}"><span class="tt">${esc(title(th))}</span>${icon("chevd", "s")}</button>` : `<span class="ttl-a"><span class="tt">${esc(area)}</span></span>`;
  $("#top").innerHTML = `<div class="lead"><div class="lights" aria-hidden="true"><i></i><i></i><i></i></div>
    ${ib(`id="sideToggle" data-act="sidetoggle" aria-pressed="${sideOpen()}"`, "insp", t(sideOpen() ? "mi_hideSide" : "mi_showSide") + " (⌃⌘S)", " hide-m", "fx")}</div>
    <div class="ttl">${ttl}</div>
    <div class="end"><span class="demo only-m" data-tip="${esc(t("demoHelp"))}">${t("demoShort")}</span>
      <div class="runsplit"><button class="runb" id="runBtn" data-act="run" aria-keyshortcuts="Meta+R" ${S.live ? "disabled" : ""} data-tip="${esc(t("runHelp"))} (⌘R)">${icon("play", "s")}<span>${t("run")}</span></button>${menuTrig("target", `<span>${esc(t("tgt_" + tk))}</span>`, {cls: "runt", label: t("tgtH") + ": " + t("tgt_" + tk)})}</div>
      ${ib(`data-ui="palette" aria-keyshortcuts="Meta+K Control+K"`, "search", t("cmdkPh") + " (⌘K)", " cmdk")}
      ${!insMode() || (simpleUI() && !inspOpen()) ? "" : ib(`id="inspToggle" data-act="insp" aria-pressed="${inspOpen()}"`, "insp", t(inspOpen() ? "mi_hideInsp" : "mi_showInsp") + " (⌥⌘I)")}
      ${ib(`data-act="settings"`, "gear", t("settings") + " (⌘,)", " only-m")}</div>`;
}
/* status bar: context meter, rounds, spend, the run lanes while a run is live, the agent's state and the bots */
function renderStatus() {
  const v = KC.index.versions, th = thread(S.cur), today = S.threads.reduce((a, x) => a + (threadSpend(x) || 0), 0), mine = th ? threadSpend(th) : null;
  const active = BOTS.filter(b => !b.paused && !["idle", "done"].includes(b.state)).length, mood = S.mood || "idle";
  const pc = Math.round(today / P.dayLimit * 100), warn = pc >= 80;
  const lane = p => {
    const L = S.live.turn.liveState && S.live.turn.liveState[p], i = L ? L.i : 0;
    return `<span class="slane"><b>${p === "ios" ? "iOS" : "Android"}</b><span class="segs" aria-hidden="true">${PHASES.map((x, j) => `<i class="${j < i ? "ok" : j === i ? "go" : ""}"></i>`).join("")}</span><span>${L && L.done ? t("bs_done") : t("ph_" + PHASES[Math.min(i, PHASES.length - 1)])}</span></span>`;
  };
  /* stage V (F26, F19): a statusline in the Claude Code manner. Left: context used over the real window. Right: what this chat and today spent, against the limit */
  keepFocus(document.activeElement, () => {
    $("#status").innerHTML = `${ctxMeter()}
      ${S.live ? `<button class="slanes" data-act="golive" aria-label="${esc(t("sbRun") + ", " + pctOf(S.live.turn.liveState, S.live.plats) + "%. " + t("goLive"))}" data-tip="${esc(t("goLive"))}"><span class="spct">${t("sbRunPct", {p: pctOf(S.live.turn.liveState, S.live.plats)})}</span>${S.live.plats.map(lane).join("")}</button>` : ""}<span class="sp"></span>
      <button class="sbot" data-act="view" data-v="bots" data-tip="${esc(t("sbAgent") + " " + t("bs_" + mood) + ". " + t("sbBotsTip"))}">${P.mascot ? mascotSlot("xs", mood) : icon(BOT_ICON[mood], "s")}<span>${t(active === 1 ? "sbBots1" : "sbBotsN", {n: active})}</span></button>
      <span class="demo" id="demoLabel" tabindex="0" data-tip="${esc(t("demoHelp"))}">${t("demoShort")}</span><button class="gchip" id="gchip" data-act="gpop" aria-haspopup="dialog" aria-expanded="false" aria-label="${esc("Kotlin " + v.kotlin + " · CMP " + v["compose-multiplatform"] + " · " + t("idxFrom", {sha: KC.sha}))}" data-tip="${esc("Kotlin " + v.kotlin + " · CMP " + v["compose-multiplatform"] + " · " + t("idxFrom", {sha: KC.sha}))}">${icon("layers", "s")}</button>
      <button class="cost${warn ? " warn" : ""}" id="costBtn" data-act="costpop" aria-haspopup="dialog" aria-expanded="false" data-tip="${esc(t("costTip"))}">${warn ? icon("alert", "s") : ""}<span>${md(t("sbChat", {s: mine == null ? "-" : usd(mine)}))}</span><span>${md(t("sbToday", {s: usd(today), l: usd(P.dayLimit, 0)}))}</span>${warn ? `<span class="warn-t">${t("costWarn", {p: pc})}</span>` : ""}</button>`;
  });
}
/* the 390 layout: one pane at a time, switched from the bottom bar */
function renderMbar() {
  const m = S.mpane, main = v => m === "main" && !S.page && S.view === v;
  const b = (v, ic, lbl, on) => `<button data-act="mpane" data-v="${v}" aria-pressed="${on}">${icon(ic)}<span>${esc(lbl)}</span></button>`;
  $("#mbar").innerHTML = b("side", "list", t("m_list"), m === "side") + b("main", "chat", t("v_chat"), main("chat")) + (insMode() ? b("right", "insp", t("inspTab"), m === "right") : "")
    + b("agent", "book", t("v_agent"), main("agent")) + b("bots", "bot", t("v_bots"), main("bots"));
}

/* ---------- inspector frame (tabs and panes come from areas.js) ---------- */
function renderRight() {
  const el = $("#right");
  if (!insMode()) { $("#app").classList.remove("code", "rev"); el.innerHTML = ""; return; }
  if (S.btw) { $("#app").classList.remove("code", "rev"); keepFocus(document.activeElement, () => { el.innerHTML = btwPane(); bindBtw(); }); return; }  /* F29 */
  if (S.rtab !== "changes" || railMode()) S.rev.wide = false;
  const rv = revWide(); $("#app").classList.toggle("code", !!S.code.cur || rv); $("#app").classList.toggle("rev", rv);  /* F31: the review opens wide beside the chat */
  if (S.code.cur) { el.innerHTML = codeView(); bindCode(); return; }
  if (railMode()) { el.innerHTML = inspRail(); return; }
  el.innerHTML = `<div class="rhead">${inspTabs()}<button class="ib hide-m" data-act="insp" aria-label="${esc(t("inspHide"))}" data-tip="${esc(t("inspHide"))} (⌥⌘I)">${icon("insp", "s")}</button></div>
    <div class="pane" id="rpane" role="tabpanel" aria-labelledby="rt-${S.rtab}">${inspPane()}</div>`;
  if (S.rtab === "files") renderFilesList();
  if (S.rtab === "changes") bindRev();
}
/* the in-app agent's state for the current run; shown in the status bar beside the bots */
function setMood(m) { S.mood = m; renderStatus(); }

/* ---------- device pane (inspector tab), run job ---------- */
function devicePane() {
  const pl = S.devPlat, d = devOf(pl, S.dev[pl]);
  const W = 236, H = Math.round(W * d.h / d.w), bez = 10;
  const modes = ["live", "window", "shots"];
  const cap = pl === "ios" ? `<div class="cap" role="group" aria-label="${esc(t("iosModeH"))}"><b>${t("iosModeH")}</b><div class="seg">${modes.map(m => `<button role="radio" aria-checked="${P.iosMode === m}" data-act="iosmode" data-v="${m}">${t("ios_" + m)}</button>`).join("")}</div>
      <p>${md(t("ios_" + P.iosMode + "_help"))}</p>${P.iosMode === "window" ? `<div class="actions"><button class="btn sm" data-act="setup">${t("grantScreen")}</button></div>` : ""}</div>`
    : `<div class="cap"><b>${t("andStream")}</b><p>${mdv("andStreamHelp", {fps: src("45 fps", "srcFps"), tt: src("31 ms", "srcTouch"), sc: src("756 ms", "srcScreencap")})}</p></div>`;
  const job = S.job && S.job.plat === pl ? S.job : null;
  const jobSteps = ["j_build", "j_install", "j_launch", "j_done"];
  const screen = S.screen === "home" ? `<div class="dev home"><div class="appi">KC</div><span style="font-size:13px">KotlinConf</span></div>` : devScreen(pl, {room: true, fav: S.fav, day: S.day});
  const memA = src("~10 GB", "srcMem");
  return `<div class="devbar"><div class="seg" role="radiogroup" aria-label="${esc(t("platform"))}">${["android", "ios"].map(p => `<button role="radio" aria-checked="${pl === p}" data-act="plat" data-v="${p}">${p === "ios" ? "iOS" : "Android"}</button>`).join("")}</div>
      <label class="sr" for="devSel">${t("deviceSel")}</label><select class="sel" id="devSel" data-act="devsel">${DEVICES[pl].map(x => `<option value="${x.id}" ${x.id === d.id ? "selected" : ""}>${esc(x.name)}${x.serial ? " · " + x.serial : ""}</option>`).join("")}</select></div>
    <div class="stage"><div class="frame" style="width:${W + bez * 2}px;height:${H + bez * 2}px;border-radius:${d.home ? 30 : 38}px">
      ${pl === "ios" && !d.home ? `<div class="island" style="top:${bez + 8}px;width:74px;height:22px"></div>` : pl === "android" ? `<div class="punch" style="top:${bez + 9}px;width:11px;height:11px"></div>` : ""}
      ${pl === "ios" && P.iosMode !== "live" ? `<span class="badge-cap st q">${t(P.iosMode === "window" ? "capWindow" : "capShots")}</span>` : ""}
      <div class="scr" style="left:${bez}px;top:${bez}px;width:${W}px;height:${H}px;border-radius:${d.home ? 4 : 28}px"><div style="width:${d.w}px;height:${d.h}px;transform:scale(${W / d.w});transform-origin:0 0">${screen}</div></div></div></div>
    <p class="devcap">${esc(d.name)}${d.avd ? " · AVD " + esc(d.avd) : ""} · ${d.w}×${d.h} ${pl === "ios" ? "pt" : "dp"} · ${t("demoScreen")}</p>
    <div class="row2" style="justify-content:center;margin-top:8px"><button class="btn sm" data-act="fav" aria-pressed="${S.fav}">${t(S.fav ? "favOn" : "favOff")}</button><button class="btn sm" data-act="day">${t("nextDay")}</button></div>
    ${cap}
    <div class="job"><ol>${jobSteps.map((k, i) => { const st = !job ? "q" : i < job.i ? "ok" : i === job.i ? "go" : "q"; return `<li class="${st}">${icon(st === "ok" ? "check" : st === "go" ? "clock" : "dots", "s")}${t(k)}${st === "ok" && i < 3 ? `<span class="t">${pl === "ios" ? src(secs(RUNSPEC.ios.d[i + 1]) + "*", "srcIos") : phaseTime("android", i + 1)}</span>` : ""}</li>`; }).join("")}</ol>
      <div class="actions">${job && job.i < 3 ? `<button class="btn sm" data-act="jobcancel">${t("cancel")}</button>` : `<button class="btn primary sm" data-act="job">${icon("play", "s")}${t(job ? "runAgain" : "installRun")}</button>`}</div></div>
    ${pl === "ios" ? `<p class="fn">* ${t("iosEst")}</p>` : ""}
    <div class="mem"><b>${t("memH")}</b><div class="bar" aria-hidden="true"><i style="width:46%"></i><i style="width:24%"></i><i style="width:20%"></i></div>
      <p class="note">${mdv("memBody", {a: memA, b: src("6,10 GB".replace(",", commaLang() ? "," : "."), "srcBuildMem"), e: src("3,1-3,8 GB".replace(/,/g, commaLang() ? "," : "."), "srcEmuMem")})}</p>
      <div class="toggle" role="switch" tabindex="0" aria-checked="${P.onePlatform}" data-act="oneplat"><span>${t("onePlat")}<small>${t("onePlatHelp")}</small></span><i class="sw"></i></div></div>`;
}
function runJob() {
  const pl = S.devPlat; S.job = {plat: pl, i: 0}; S.screen = "home"; renderRight();
  const step = () => { if (!S.job || S.job.plat !== pl) return; S.job.i++; if (S.job.i >= 3) S.screen = "app"; renderRight(); if (S.job.i < 3) S.jt = setTimeout(step, reduced() ? 0 : 700); };
  S.jt = setTimeout(step, reduced() ? 0 : 700);
}

/* ---------- code view (read-only; opens beside the transcript, never over it) ---------- */
const KW = new Set("package import class interface object fun val var if else when return private public internal override expect actual suspend data sealed enum companion is in as null true false this super by get set init try catch finally throw for while do".split(" "));
function hl(line, lang) {
  if (lang === "toml" || lang === "properties") return esc(line).replace(/^(\s*#.*)$/, '<span class="cm">$1</span>').replace(/(&quot;[^&]*&quot;)/g, '<span class="s">$1</span>').replace(/^(\s*\[[^\]]+\])/, '<span class="k">$1</span>');
  let out = "", i = 0;
  const s = line;
  while (i < s.length) {
    const rest = s.slice(i);
    let m;
    if ((m = rest.match(/^\/\/.*/)) || (m = rest.match(/^\/\*\*?.*?(\*\/|$)/)) || (/^\s*\*/.test(s) && i === 0 && (m = rest.match(/^.*/)))) { out += `<span class="cm">${esc(m[0])}</span>`; i += m[0].length; continue; }
    if ((m = rest.match(/^"(?:[^"\\]|\\.)*"?/))) { out += `<span class="s">${esc(m[0])}</span>`; i += m[0].length; continue; }
    if ((m = rest.match(/^@\w+/))) { out += `<span class="an">${esc(m[0])}</span>`; i += m[0].length; continue; }
    if ((m = rest.match(/^\d[\d_.]*[fFL]?/))) { out += `<span class="nu">${esc(m[0])}</span>`; i += m[0].length; continue; }
    if ((m = rest.match(/^[A-Za-z_]\w*/))) {
      const w = m[0], next = s.slice(i + w.length);
      if (KW.has(w)) out += `<span class="k">${w}</span>`;
      else if (DOCS[w]) out += `<span class="doc-id fu" tabindex="0" role="button" data-doc="${w}">${w}</span>`;
      else if (/^[A-Z]/.test(w)) out += `<span class="ty">${w}</span>`;
      else if (/^\s*\(/.test(next)) out += `<span class="fu">${w}</span>`;
      else out += w;
      i += w.length; continue;
    }
    out += esc(s[i]); i++;
  }
  return out;
}
function codeRows(p, tid) {
  const ch = tid && KC.changes[tid] && KC.changes[tid][p];
  if (ch) { let n = 0; return {diff: true, rows: ch.map(r => ({k: r[0], n: r[0] === "d" ? "" : ++n, c: r[1]}))}; }
  const txt = fileText(p);
  if (txt == null) return null;
  return {diff: false, rows: txt.split("\n").map((c, i) => ({k: "c", n: i + 1, c}))};
}
function findNode(p, ns = KC.tree) { for (const n of ns) { if (n.p === p) return n; if (n.k) { const r = findNode(p, n.k); if (r) return r; } } return null; }
function codeView() {
  const p = S.code.cur, tid = S.code.tid, data = codeRows(p, tid), lang = /\.toml$/.test(p) ? "toml" : /\.properties$/.test(p) ? "properties" : "kotlin";
  const files = tid ? changeSet(tid) : [], idx = files.findIndex(f => f.p === p), st = tid ? fileState(tid, p) : null;
  const tabs = S.code.tabs.map(x => `<span class="ctab" role="tab" aria-selected="${x.p === p}"><button data-act="ctab" data-path="${esc(x.p)}" data-t="${x.tid || ""}">${esc(short(x.p))}</button><button class="x" data-act="cclose" data-path="${esc(x.p)}" aria-label="${esc(t("closeTab", {f: short(x.p)}))}">${icon("x", "s")}</button></span>`).join("");
  const crumbs = p.split("/").map((c, i, a) => i === a.length - 1 ? `<b>${esc(c)}</b>` : esc(c)).join(`<span aria-hidden="true">/</span>`);
  const node = findNode(p);
  const body = data ? data.rows.map(r => `<div class="ln ${r.k === "c" ? "" : r.k}${r.n && r.n === S.code.line ? " hl" : ""}" ${r.n ? `data-n="${r.n}"` : ""}><span class="n">${r.n}</span><span class="m">${r.k === "a" ? "+" : r.k === "d" ? "−" : ""}</span><span class="c">${hl(r.c, lang)}</span></div>`).join("")
    : `<div class="code-empty">${icon("file")}<b>${t("notEmbedded")}</b><p>${t("notEmbeddedBody", {n: node && node.l ? node.l : "?"})}</p></div>`;
  return `<div class="code-col"><div class="code-top"><button class="ib" data-act="cback" aria-label="${esc(t("closeCode"))}" title="${esc(t("closeCode"))} (Esc)">${icon("back")}</button><div class="ctabs" role="tablist">${tabs}</div></div>
    <div class="crumbs">${crumbs}<span class="loc" style="margin-left:6px">${esc(setOf(p))}</span></div>
    <div class="ctools"><button class="btn sm" aria-disabled="true" title="${esc(t("ideDisabled"))}">${icon("ext", "s")}${t("openAS")}</button><button class="btn sm" aria-disabled="true" title="${esc(t("ideDisabled"))}">${icon("ext", "s")}${t("openXcode")}</button><span class="sp"></span>
      ${tid && idx >= 0 ? `<span class="meta">${t("fileOf", {i: idx + 1, n: files.length})}</span><button class="btn sm" data-act="keep" data-t="${tid}" data-path="${esc(p)}" ${st === "kept" ? "disabled" : ""}>${t("keepFile")}</button><button class="btn sm ghost" data-act="revert" data-t="${tid}" data-path="${esc(p)}" ${st === "reverted" ? "disabled" : ""}>${t("revertFile")}</button><button class="btn sm primary" data-act="nextfile">${t("reviewNext")}${icon("chev", "s")}</button>` : ""}</div>
    ${tid && files[idx] && files[idx].build ? `<p class="bwarn" style="margin:8px 12px 0">${icon("alert", "s")}<span>${md(t("buildWarn"))}</span></p>` : ""}
    <div class="codev" id="codev" tabindex="0" aria-label="${esc(t("codeOf", {f: short(p)}))}">${body}</div>
    <div class="cfoot"><span>${data ? t("linesN", {n: data.rows.filter(r => r.k !== "d").length}) : ""}</span><span>${lang === "kotlin" ? (/\.kts$/.test(p) ? "Kotlin (Gradle)" : "Kotlin") : lang.toUpperCase()}</span><span>UTF-8</span><span class="sp"></span><span>${icon("lock", "s")}${t("readOnly")}</span><span>${KC.sha}</span></div></div>`;
}
function bindCode() {
  if (S.code.line) { const l = $(`#codev [data-n="${S.code.line}"]`); if (l) l.scrollIntoView({block: "center"}); }
}
function openFile(p, tid, line) {
  if (!tid) { const th = thread(S.cur); tid = th && th.turns.some(x => x.chg && KC.changes[x.chg] && KC.changes[x.chg][p]) ? th.turns.find(x => x.chg && KC.changes[x.chg][p]).chg : null; }
  if (!S.code.tabs.some(x => x.p === p)) S.code.tabs.push({p, tid});
  S.code.cur = p; S.code.tid = tid || null; S.code.line = +line || 0;
  if (innerWidth < 720) S.mpane = "right";
  renderRight(); renderSide(); renderMbar();
  const c = $("#codev"); if (c) c.focus({preventScroll: true});
}
function closeCode() { S.code = {tabs: [], cur: null, tid: null, line: 0}; if (innerWidth < 720) S.mpane = "main"; renderRight(); renderSide(); renderMbar(); }
function quickDoc(el) {
  closePops();
  const d = DOCS[el.dataset.doc]; if (!d) return;
  const q = document.createElement("div"); q.className = "qd"; q.setAttribute("role", "dialog"); q.setAttribute("aria-label", "KDoc " + d.name);
  q.innerHTML = `<div class="kdoc"><div class="sig">${esc(d.sig)}</div><p>${esc(d.desc || t("noDesc"))}</p>${d.params.length || d.ret ? `<dl>${d.params.map(([n, x]) => `<dt>${t("params")} <code>${esc(n)}</code></dt><dd>${esc(x)}</dd>`).join("")}${d.ret ? `<dt>${t("returns")}</dt><dd>${esc(d.ret)}</dd>` : ""}</dl>` : ""}<p class="where">${t("kdocFrom", {f: short(d.path) + ":" + d.line, set: setOf(d.path), sha: KC.sha})}</p></div>`;
  document.body.appendChild(q);
  const r = el.getBoundingClientRect();
  q.style.left = Math.max(8, Math.min(r.left, innerWidth - q.offsetWidth - 8)) + "px";
  q.style.top = (r.bottom + 6 + q.offsetHeight > innerHeight ? Math.max(8, r.top - q.offsetHeight - 6) : r.bottom + 6) + "px";
}
function gPop(btn) {
  if (btn.getAttribute("aria-expanded") === "true") { closePops(); return; }
  closePops();
  const v = KC.index.versions, q = document.createElement("div");
  q.className = "pop"; q.id = "gpop"; q.setAttribute("role", "dialog"); q.setAttribute("aria-label", t("idxTitle"));
  q.innerHTML = `<h3>${t("idxTitle")}</h3><dl>${Object.entries(v).map(([k, x]) => `<dt>${esc(k)}</dt><dd>${esc(x)}</dd>`).join("")}
    <dt>${t("libraries")}</dt><dd>${KC.index.libraries}</dd><dt>expect</dt><dd>${KC.index.expectActual}</dd><dt>actual</dt><dd>${KC.index.actuals}</dd><dt>commit</dt><dd>${KC.sha}</dd>
    <dt>${t("idxSets")}</dt><dd style="font-size:12px">${KC.index.sourceSets.map(esc).join(", ")}</dd></dl><p class="grp-note">${md(t("idxFrom", {sha: KC.sha}))}</p>`;
  document.body.appendChild(q);
  const r = btn.getBoundingClientRect();
  q.style.left = Math.max(8, Math.min(r.left, innerWidth - q.offsetWidth - 8)) + "px"; q.style.top = r.bottom + 6 + "px";
  btn.setAttribute("aria-expanded", "true");
}

/* stage V (F26): the cost details live in a popover off the status line */
function costPop(btn) {
  if (btn.getAttribute("aria-expanded") === "true") { closePops(); return; }
  closePops();
  const th = thread(S.cur), by = {};
  S.threads.forEach(x => { const c = threadSpend(x); if (c) by[x.model] = (by[x.model] || 0) + c; });
  const today = Object.values(by).reduce((a, c) => a + c, 0), mine = th ? threadSpend(th) : null, q = document.createElement("div"), e = envelope();
  q.className = "pop cpop"; q.id = "costpop"; q.setAttribute("role", "dialog"); q.setAttribute("aria-label", t("costTitle"));
  q.innerHTML = `<h3>${t("costTitle")}</h3><dl>
    <dt>${t("costChat")}</dt><dd>${mine == null ? t("costNa") : usd(mine)}${th && th.rounds ? " · " + esc(t("roundsOf", {u: th.rounds[0], n: th.rounds[1]})) : ""}</dd>
    ${e.est ? `<dt>${t("costNext")}</dt><dd>${t("costNextV", {li: usd(e.est.li), lo: usd(e.est.lo), hi: usd(e.est.hi)})}</dd>` : ""}
    <dt>${t("costToday")}</dt><dd>${usd(today)} ${t("costOfLimit", {l: usd(P.dayLimit, 0), p: Math.round(today / P.dayLimit * 100)})}</dd>
    ${Object.entries(by).sort((a, c) => c[1] - a[1]).map(([m, c]) => `<dt class="sub">${esc(m)}</dt><dd class="sub">${usd(c)}</dd>`).join("")}
    <dt>${t("costStop")}</dt><dd>${P.budgetOn ? usd(P.budget, 2) : t("off")}</dd></dl>
    <div class="pacts"><button class="btn sm" data-act="settings" data-sec="budget">${t("costEdit")}</button></div>`;
  document.body.appendChild(q);
  const r = btn.getBoundingClientRect();
  q.style.left = Math.max(8, Math.min(r.right - q.offsetWidth, innerWidth - q.offsetWidth - 8)) + "px"; q.style.top = Math.max(8, r.top - q.offsetHeight - 8) + "px";
  btn.setAttribute("aria-expanded", "true");
}

/* ---------- Settings: its own window, a toolbar of panes, the title names the pane (HIG round, R08) ---------- */
const SETS = ["budget", "models", "approvals", "chat", "appearance", "about"];
const SET_IC = {budget: "coin", models: "layers", approvals: "lock", chat: "chat", appearance: "moon", about: "info"};
function settingsPane(s) {
  const grp = g => MODELS.filter(m => m.g === g).map(m => `<button class="mrow" role="radio" aria-checked="${P.model === m.id}" data-act="model" data-v="${esc(m.id)}"><span class="rd"></span><b>${esc(m.id)}${m.g === "local" ? ` <span class="loc">${t("localOnly")}</span>` : ""}</b><span class="pr">${esc(priceLine(m))}</span><small>${esc(m.g === "api" ? t("runsCloud", {v: m.vendor}) : m.g === "local" ? t("runsLocal", {a: m.vendor}) : t("runsAcp", {v: m.vendor}) + (m.id === "Claude Agent" ? " · " + t("claudeSignin") : ""))}</small></button>`).join("");
  const allow = P.allow.length ? P.allow.map((a, i) => `<div class="allow"><span><code>${esc(a)}</code><small>${t("allowScope", {repo: "kotlinconf-app"})}</small></span><button class="btn sm danger" data-act="revoke" data-i="${i}">${t("revoke")}</button></div>`).join("") : `<p class="note">${t("noAllow")}</p>`;
  const spend = S.threads.filter(th => th.turns.length).map(th => { const sp = threadSpend(th); return `<tr><td><button class="lnk" data-act="thread" data-id="${th.id}">${esc(title(th))}</button></td><td class="nw">${esc(th.model)}</td><td class="n">${th.rounds ? th.rounds[0] + "/" + th.rounds[1] : "-"}</td><td class="n">${sp != null ? usd(sp) : esc(t("notMetered"))}</td><td>${badge(th.st)}</td></tr>`; }).join("");
  const radios = (k, opts, lbl, pre) => `<div class="seg" role="radiogroup" aria-labelledby="${lbl}">${opts.map(o => `<button role="radio" aria-checked="${P[k] === o}" tabindex="${P[k] === o ? 0 : -1}" data-act="pref" data-k="${k}" data-v="${o}">${t(pre + o)}</button>`).join("")}</div>`;
  const sw = (on, act, lbl, help) => `<div class="toggle" role="switch" tabindex="0" aria-checked="${on}" data-act="${act}"><span>${lbl}<small>${help}</small></span><i class="sw"></i></div>`;
  const roles = ["fast", "balanced", "hard"].map(r => `<label>${t("role_" + r)}<select class="sel" data-act="role" data-v="${r}">${MODELS.filter(m => m.g !== "acp").map(m => `<option ${P.roles[r] === m.id ? "selected" : ""}>${esc(m.id)}</option>`).join("")}</select><small>${t("role_" + r + "_use")}</small></label>`).join("");
  const look = `<div class="panel">${[["appearance", ["system", "light", "dark"], "ap"], ["frame", ["system", "theme"], "fr"], ["material", ["translucent", "opaque"], "mat"]].map(([k, o, p], j) => `<div class="setrow${j ? " mt8" : ""}"><span id="lbl-${p}"><b>${t(p + "H")}</b><small>${t(p + "Help")}</small></span>${radios(k, o, "lbl-" + p, p + "_")}</div>`).join("")}</div>`;
  const panes = {
    budget: `<section aria-labelledby="sec-budget"><h2 id="sec-budget" tabindex="-1">${t("sec_budget")}</h2>
      <div class="panel">${sw(P.budgetOn, "budgeton", t("budgetOn"), t("budgetHelp"))}
        <div class="row2 mt8"><span>${t("budgetPerRun")}</span><div class="stepper"><button data-act="bstep" data-v="-0.5" aria-label="${esc(t("less"))}" ${P.budgetOn ? "" : "disabled"}>−</button><output aria-live="polite">${usd(P.budget, 2)}</output><button data-act="bstep" data-v="0.5" aria-label="${esc(t("more"))}" ${P.budgetOn ? "" : "disabled"}>+</button></div></div>
        <div class="row2 mt8"><span>${t("dayLimit")}</span><div class="stepper"><button data-act="dstep" data-v="-5" aria-label="${esc(t("less"))}">−</button><output aria-live="polite">${usd(P.dayLimit, 0)}</output><button data-act="dstep" data-v="5" aria-label="${esc(t("more"))}">+</button></div></div><p class="note mt4">${t("dayLimitHelp")}</p></div>
      <div class="panel"><b>${t("roundsH")}</b><p class="note mt4">${t("roundsNote")}</p></div>
      <h3 class="subh">${t("spendH")}</h3><div class="tblw"><table class="t"><thead><tr><th>${t("chat")}</th><th>${t("modelLbl")}</th><th class="n">${t("rounds")}</th><th class="n">${t("spent")}</th><th>${t("state")}</th></tr></thead><tbody>${spend}</tbody></table></div></section>`,
    models: `<section aria-labelledby="sec-models"><h2 id="sec-models" tabindex="-1">${t("sec_models")}</h2>
      <div class="mgroup"><h3>${icon("globe", "s")}${t("gApi")}</h3><p>${t("gApiNote")}</p>${grp("api")}
        <div class="panel"><b>${t("keysH")}</b><p class="note">${t("keysNote")}</p>${["Anthropic", "OpenAI", "Google"].map(v => `<div class="keyrow"><label for="k-${v}">${v}</label><input class="inp mono" id="k-${v}" type="password" autocomplete="off" placeholder="${esc(t("keyPh"))}"><button class="btn sm" data-act="testmodel" data-v="${v}">${t("testModel")}</button></div>`).join("")}<p class="note mt8" id="testOut" aria-live="polite"></p></div></div>
      <div class="mgroup"><h3>${icon("monitor", "s")}${t("gLocal")}</h3><p>${t("gLocalNote")}</p>${grp("local")}</div>
      <div class="mgroup"><h3>${icon("term", "s")}${t("gAcp")}</h3><p>${t("acpNote")}</p>${grp("acp")}</div>
      <div class="panel"><b>${t("rolesH")}</b><div class="roles mt8">${roles}</div></div>
      <p class="fn">${t("pricesFrom")}</p></section>`,
    approvals: `<section aria-labelledby="sec-approvals"><h2 id="sec-approvals" tabindex="-1">${t("sec_approvals")}</h2><div class="panel"><p class="note mb8">${t("approvalsNote")}</p>${allow}</div></section>`,
    chat: `<section aria-labelledby="sec-chat"><h2 id="sec-chat" tabindex="-1">${t("sec_chat")}</h2>
      <div class="panel"><div class="setrow"><span id="lbl-reasoning"><b>${t("reasonPref")}</b><small>${t("reasonPrefHelp")}</small></span>${radios("reasoning", ["hidden", "collapsed", "expanded"], "lbl-reasoning", "rsn_")}</div>
        ${sw(P.codeInChat, "codeinchat", t("codeInChat"), t("codeInChatHelp"))}</div></section>`,
    appearance: `<section aria-labelledby="sec-appearance"><h2 id="sec-appearance" tabindex="-1">${t("sec_appearance")}</h2>
      ${look}<div class="panel"><b id="lbl-theme">${t("edThemeH")}</b><p class="note mt4">${t("edThemeHelp")}</p><div class="themes mt8" role="radiogroup" aria-labelledby="lbl-theme">${["auto", ...THEMES].map(x => `<button class="th" role="radio" aria-checked="${P.theme === x}" tabindex="${P.theme === x ? 0 : -1}" data-act="theme" data-v="${x}"><span class="pv" data-theme="${x === "auto" ? themeNow() : x}"><i></i><span></span></span><b>${esc(t("th_" + x))}</b></button>`).join("")}</div></div>
      <div class="panel"><b id="lbl-lang">${t("language")}</b><div class="langs mt8" role="radiogroup" aria-labelledby="lbl-lang">${LANGS.map(l => `<button class="lang" role="radio" lang="${l[0]}" aria-checked="${P.lang === l[0]}" tabindex="${P.lang === l[0] ? 0 : -1}" data-act="lang" data-v="${l[0]}">${esc(l[1])}<small>${esc(l[2])}</small></button>`).join("")}</div><p class="note mt8">${t("langNote")}</p></div>
      <div class="panel">${sw(P.mascot, "mascot", t("mascotToggle"), t("mascotHelp"))}</div></section>`,
    about: `<section aria-labelledby="sec-about"><h2 id="sec-about" tabindex="-1">${t("sec_about")}</h2><div class="panel about">${MARK("")}<div><b>Tombolo</b><p class="note">${t("aboutVer")}</p><p class="note">${t("aboutData")}</p><div class="actions"><button class="btn sm" data-act="setup">${t("runSetup")}</button><button class="btn sm danger" data-act="reset">${t("resetPrefs")}</button></div></div></div></section>`};
  return panes[s] || panes.budget;
}
function settingsWin() {
  const s = SETS.includes(S.spane) ? S.spane : (S.spane = "budget");
  const bar = `<div class="swin-bar" role="tablist" aria-label="${esc(t("settingsNav"))}">${SETS.map(x => `<button role="tab" id="sp-${x}" aria-selected="${s === x}" tabindex="${s === x ? 0 : -1}" aria-controls="swin-p" data-act="spane" data-v="${x}">${icon(SET_IC[x])}<span>${t("sec_" + x)}</span></button>`).join("")}</div>`;
  return winFrame(t("sec_" + s), bar, `<div class="swin-b page" id="swin-p" role="tabpanel" aria-labelledby="sp-${s}"><div class="page-in">${settingsPane(s)}</div></div>`);
}
function renderWin() {
  const w = $("#swin"); if (!w) return;
  w.hidden = !S.win; w.classList.toggle("keys", S.win === "keys"); w.classList.toggle("lay", S.win === "layouts");
  keepFocus(document.activeElement, () => { w.innerHTML = S.win === "settings" ? settingsWin() : S.win === "keys" ? keysWin() : S.win === "layouts" ? layoutsWin() : ""; });
  applyInactive();
}
/* ---------- setup (install flow) ---------- */
function renderSetup() {
  const need = (ic, cls, k, st) => `<div class="need">${icon(ic, cls)}<b>${t(k)}</b>${st}<p>${md(t(k + "_why"))}</p></div>`;
  const ok = `<span class="st ok">${icon("check", "s")}${t("found")}</span>`, opt = `<span class="st q">${t("optional")}</span>`;
  $("#main").innerHTML = `<div class="page"><div class="page-in"><header class="setup-h">${P.mascot ? mascotSlot("lg") : MARK("")}<div><h1>${t("setupTitle")}</h1><p class="lede">${t("setupLede")}</p></div></header>
    <h2>${t("setupTools")}</h2><div class="panel">${need("check", "ok", "su_xcode", ok)}${need("check", "ok", "su_sdk", ok)}${need("check", "ok", "su_jdk", ok)}</div>
    <h2>${t("setupPerms")}</h2><div class="panel">${need("monitor", "wa", "su_screen", `<button class="btn sm" data-act="grant">${t("grant")}</button>`)}${need("info", "no", "su_ax", opt)}</div>
    <h2>${t("setupNever")}</h2><div class="panel">${need("lock", "ok", "su_nocreds", ok)}${need("key", "ok", "su_keys", ok)}${need("term", "ok", "su_acp", ok)}</div>
    <div class="actions"><button class="btn primary" data-act="closepage">${t("setupDone")}</button></div></div></div>`;
}

/* ---------- prefs, render ---------- */
function applyPrefs() {
  const de = document.documentElement;  /* content theme; chrome follows the system appearance (hig.js) */
  de.dataset.theme = themeNow(); de.dataset.appearance = sysDark() ? "dark" : "light"; de.dataset.frame = P.frame; de.dataset.material = P.material;
  document.documentElement.lang = P.lang;
  document.title = "Tombolo · " + t("demo");
}
function renderMain() {
  if (S.page === "setup") return renderSetup();
  if (S.view === "agent") return renderAgent();
  if (S.view === "bots" && !S.botChat) return renderBots();
  renderChat();
}
/* F30: a turn that is new since the last render of the same chat, or an answer that replaces the working line, rises 4 px and fades in;
   opening another chat does not animate */
let txSeen = {id: null, n: 0, typing: false};
function markNewTurns() {
  const inn = $("#tx .tx-in"); if (!inn) { txSeen = {id: null, n: 0, typing: false}; return; }
  const id = S.view + ":" + (S.botChat || S.cur), ts = [...inn.children].filter(x => x.classList.contains("turn")), last = ts[ts.length - 1];
  const typing = !!(last && last.querySelector(".typing"));
  if (id === txSeen.id) { ts.slice(txSeen.n).forEach(x => x.classList.add("in")); if (txSeen.typing && !typing && last) last.classList.add("in"); }
  txSeen = {id, n: ts.length, typing};
}
function renderAll() {
  const sc = $("#tx") ? $("#tx").scrollTop : null;
  applyPrefs(); layout(); renderMenubar(); renderTop(); renderSide(); renderMain(); renderRight(); renderStatus(); renderMbar(); renderWin(); applyInactive();
  const app = $("#app"); app.dataset.mpane = S.mpane; app.classList.toggle("insp", S.insp);
  if (sc != null && $("#tx")) $("#tx").scrollTop = sc;
}
function setPref(k, v) { P[k] = v; savePrefs(); renderAll(); }

/* ---------- focus: a re-render replaces the control that had focus; put focus on its successor ---------- */
const FOCUS_ATTRS = ["act", "ui", "menu", "id", "v", "k", "path", "t", "i"];
const focusKey = el => el && el.dataset ? FOCUS_ATTRS.filter(a => el.dataset[a] != null).map(a => `[data-${a}="${CSS.escape(el.dataset[a])}"]`).join("") || (el.id ? "#" + CSS.escape(el.id) : "") : "";
function keepFocus(el, fn) {
  const key = el && el !== document.body && document.activeElement === el ? focusKey(el) : "";
  fn();
  if (key && !document.contains(el) && (!document.activeElement || document.activeElement === document.body)) { const n = $(key); if (n) n.focus({preventScroll: true}); }
}

/* ---------- events ---------- */
function onClick(e) {
  const b = e.target.closest("[data-act]");
  if (!e.target.closest(".pop,.qd,[data-act=gpop],[data-doc]")) closePops();
  const doc = e.target.closest("[data-doc]"); if (doc) { quickDoc(doc); return; }
  if (!b || b.disabled || b.getAttribute("aria-disabled") === "true") return;
  const a = b.dataset.act, v = b.dataset.v;
  const go = {
    thread: () => openThread(b.dataset.id),
    newchat: () => { newChat(); S.view = "chat"; S.page = null; S.mpane = "main"; renderAll(); const i = $("#input"); if (i) i.focus(); },
    dir: () => { S.open[b.dataset.path] = !S.open[b.dataset.path]; renderFilesList(); const n = $(`[data-act=dir][data-path="${CSS.escape(b.dataset.path)}"]`); if (n) n.focus(); },
    open: () => openFile(b.dataset.path, b.dataset.t, b.dataset.line), review: () => { S.rev.wide = innerWidth >= 720; showInspector("changes"); }, golive: () => goLive(), btwclose: () => closeBtw(), btwsend: () => { const ta = $("#btwIn"); if (ta) { btwAsk(ta.value); const n = $("#btwIn"); if (n) n.focus(); } },
    ctab: () => openFile(b.dataset.path, b.dataset.t || null), cclose: () => { S.code.tabs = S.code.tabs.filter(x => x.p !== b.dataset.path); if (!S.code.tabs.length) return closeCode(); const n = S.code.tabs[S.code.tabs.length - 1]; openFile(n.p, n.tid); },
    cback: closeCode, nextfile: () => { const f = changeSet(S.code.tid), i = f.findIndex(x => x.p === S.code.cur); openFile(f[(i + 1) % f.length].p, S.code.tid); },
    keep: () => mark(b.dataset.t, [b.dataset.path], "kept"), revert: () => mark(b.dataset.t, [b.dataset.path], "reverted"),
    keepset: () => mark(b.dataset.t, changeSet(b.dataset.t).filter(f => f.set === b.dataset.set && (!f.build || b.dataset.set === "build")).map(f => f.p), "kept"),
    revertset: () => mark(b.dataset.t, changeSet(b.dataset.t).filter(f => f.set === b.dataset.set).map(f => f.p), "reverted"),
    keepall: () => { const fs = changeSet(b.dataset.t); mark(b.dataset.t, fs.filter(f => !f.build).map(f => f.p), "kept"); if (fs.some(f => f.build)) toast(t("keepAllSkipped")); },
    undoall: () => mark(b.dataset.t, changeSet(b.dataset.t).map(f => f.p), "reverted"),
    ckpt: () => { S.ckpt[S.cur] = +b.dataset.i; renderChat(); }, ckcancel: () => { delete S.ckpt[S.cur]; renderChat(); },
    restore: () => { S.restored[S.cur] = +b.dataset.i; delete S.ckpt[S.cur]; toast(t("restoredToast")); renderAll(); },
    unrestore: () => { delete S.restored[S.cur]; renderAll(); },
    ap: () => decide(b.dataset.id, v),
    rule: () => { S.atab = "instructions"; goView("agent"); flash("rule-" + b.dataset.id); },
    skill: () => { S.atab = "skills"; goView("agent"); flash("skill-" + b.dataset.id); },
    run: () => startRun(), stop: stopRun, retry: retryRun, send: () => send(),
    ask: () => { S.draft = b.dataset.q; refreshComposer(); const i = $("#input"); if (i) i.focus(); },
    model: () => setPref("model", v), pref: () => setPref(b.dataset.k, v),
    gpop: () => gPop(b), costpop: () => costPop(b),
    shotopen: () => { S.rtab = "device"; if (!inspOpen()) { setCol("right", null, false); savePrefs(); renderTop(); } renderRight(); const tb = $("#rt-device"); if (tb) tb.focus(); },
    view: () => goView(v), spane: () => { S.spane = v; renderWin(); }, closewin: closeWin, sidetoggle: () => { togglePanel("side"); renderTop(); },
    settings: () => openSettings(b.dataset.sec), setup: () => { S.page = "setup"; S.mpane = "main"; renderAll(); }, closepage: () => { S.page = null; renderAll(); },
    goto: () => { const s = $("#sec-" + v); if (s) { s.scrollIntoView({block: "start"}); s.focus({preventScroll: true}); } },
    theme: () => setPref("theme", v), lang: () => setPref("lang", v), mascot: () => setPref("mascot", !P.mascot),
    budgeton: () => setPref("budgetOn", !P.budgetOn), bstep: () => setPref("budget", Math.min(50, Math.max(0.5, P.budget + +v))), dstep: () => setPref("dayLimit", Math.min(500, Math.max(5, P.dayLimit + +v))),
    revoke: () => { P.allow.splice(+b.dataset.i, 1); savePrefs(); renderAll(); toast(t("revoked")); },
    reset: () => { try { localStorage.removeItem(PREF_KEY); } catch (er) { /* storage may be blocked; prefs reset in memory */ } Object.assign(P, JSON.parse(JSON.stringify(DEF))); savePrefs(); renderAll(); toast(t("resetDone")); },
    testmodel: () => { const i = $("#k-" + v), o = $("#testOut"); if (!i.value.trim()) { i.setAttribute("aria-invalid", "true"); o.innerHTML = `<span class="err">${esc(t("keyMissing", {v}))}</span>`; i.focus(); return; } i.removeAttribute("aria-invalid"); o.innerHTML = `<span class="okmsg">${esc(t("testOk", {v}))}</span>`; },
    rtab: () => { S.rtab = v; if (railMode()) { setCol("right", null, false); savePrefs(); renderTop(); } else layout(); renderRight(); const tb = $("#rt-" + v); if (tb && b.closest(".rrail")) tb.focus(); }, atab: () => { S.atab = v; if (innerWidth < 720) S.mpane = "main"; renderAll(); const x = $(`#side [data-act=atab][data-v="${v}"]`); if (x && innerWidth >= 720) x.focus(); }, insp: toggleInsp,
    plat: () => { S.devPlat = v; renderRight(); }, iosmode: () => setPref("iosMode", v), job: runJob, jobcancel: () => { clearTimeout(S.jt); S.job = null; S.screen = "app"; renderRight(); },
    fav: () => { S.fav = !S.fav; renderRight(); }, day: () => { S.day = (S.day + 1) % SCHED.length; renderRight(); },
    oneplat: () => { P.onePlatform = !P.onePlatform; P.platform = S.devPlat; savePrefs(); renderAll(); }, codeinchat: () => setPref("codeInChat", !P.codeInChat),
    ruletog: () => { const r = S.rules.find(x => x.id === +b.dataset.id); r.on = !r.on; renderAll(); },
    mpane: () => { if (v === "side" || v === "right") S.mpane = v; else { S.view = v === "main" ? "chat" : v; S.page = null; S.mpane = "main"; } renderAll(); }};
  if (go[a]) { e.preventDefault(); keepFocus(b, go[a]); }
}
function mark(tid, paths, st) {
  const go = () => { S.chg[tid] = S.chg[tid] || {}; paths.forEach(p => (S.chg[tid][p] = st)); };
  if (st !== "reverted") { go(); renderAll(); return; }
  /* a revert is undoable from Edit > Undo, Cmd+Z and the toast, so it needs no alert (HIG round, R12) */
  const step = undoable(t(paths.length === 1 ? "u_revertFile" : "u_revertAll"), go);
  renderAll();
  toastUndo(paths.length === 1 ? t("reverted1", {n: short(paths[0])}) : t("revertedN", {n: paths.length}), () => undoStep(step));
}
function decide(id, v) {
  const a = S.aps[id]; if (a.state !== "pending") return;
  a.state = v === "deny" ? "deny" : v === "once" ? "once" : "always";
  if (v === "always" && !P.allow.includes(a.pattern)) { P.allow.push(a.pattern); savePrefs(); }
  const th = S.threads.find(x => x.turns.some(tu => tu.ap === id));
  if (th) { th.st = v === "deny" ? "stopped" : "done"; th.turns.push({a: v === "deny" ? "apToldDeny" : "apToldAllow", time: now(), foot: {s: 1, files: 0, tok: [0, 0, 0]}}); }
  renderAll();
}
function openSettings(sec) { openWin("settings", sec); }
function demoState(k) {
  closePops();
  if (k === "timeout") { S.aps.ap17.deadline = Date.now(); S.cur = "t17"; S.view = "chat"; S.page = null; tickApprovals(); renderAll(); }
  if (k === "noprice") { const th = thread(S.cur); if (th) th.model = "GPT 6.1 Sol"; else { P.model = "GPT 6.1 Sol"; savePrefs(); } S.page = null; S.view = "chat"; renderAll(); }
  if (k === "empty") { S.emptyList = true; S.cur = null; S.page = null; S.view = "chat"; S.mpane = innerWidth < 720 ? "side" : "main"; renderAll(); }
  if (k === "oom") { S.cur = "t12"; S.view = "chat"; S.page = null; renderAll(); const f = $(".fail-c"); if (f) f.scrollIntoView({block: "center"}); }
  if (k === "reset") location.reload();
}
/* hosted-agent approvals fail closed: no answer before the hook deadline = Denied (no response) */
function tickApprovals() {
  for (const id in S.aps) {
    const a = S.aps[id]; if (a.state !== "pending" || !a.agent) continue;
    const left = Math.ceil((a.deadline - Date.now()) / 1000);
    if (left <= 0) {
      a.state = "timeout";
      const th = S.threads.find(x => x.turns.some(tu => tu.ap === id));
      if (th) { th.st = "stopped"; th.turns.push({a: "apToldTimeout", time: now(), foot: {s: model(a.agent).hook, files: 0, tok: [0, 0, 0]}}); }
      if (document.body.dataset.ready) renderAll();
    } else { const c = $(`[data-count="${id}"]`); if (c) c.textContent = t("apLeft", {s: left}); }
  }
}
const ARROWS = ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Home", "End"];
function onKey(e) {
  if (!(e.target instanceof Element)) return;
  const inField = /INPUT|TEXTAREA|SELECT/.test(e.target.tagName);
  if ((e.metaKey || e.ctrlKey) && e.key === ",") { e.preventDefault(); openSettings(); return; }
  if (e.key === "Escape") {
    if ($(".pop,.qd")) { const g = $("#gpop") && $$(".gchip").find(e => e.offsetParent); closePops(); if (g) g.focus(); return; }
    if (S.win) { closeWin(); return; }
    if (S.code.cur) { closeCode(); return; }
    if (!inField && $("#app").classList.contains("rev")) { S.rev.wide = false; renderAll(); const w = $("[data-rv=wide]"); if (w) w.focus(); return; }
    if (S.page) { S.page = null; renderAll(); return; }
    if (S.insp && $("#app").classList.contains("drawer")) { S.insp = false; renderAll(); const tg = $("#inspToggle"); if (tg) tg.focus(); return; }
  }
  if ((e.key === "Enter" || e.key === " ") && e.target.matches("[role=switch][data-act],[role=switch][data-ui],[data-doc]")) { e.preventDefault(); e.target.click(); return; }
  /* radio groups (settings, device pane): arrows move and select, focus follows the checked item */
  const rg = e.target.matches('[role="radio"]') && e.target.closest('[role="radiogroup"]');
  if (rg && ARROWS.includes(e.key)) {
    const all = $$('[role="radio"]', rg), i = all.indexOf(e.target), fwd = e.key === "ArrowRight" || e.key === "ArrowDown";
    const n = e.key === "Home" ? 0 : e.key === "End" ? all.length - 1 : (i + (fwd ? 1 : all.length - 1)) % all.length, key = focusKey(all[n]);
    e.preventDefault(); all[n].click();
    const again = key && $(key); if (again) again.focus();
    return;
  }
  if (!inField && !e.metaKey && !e.ctrlKey && !e.altKey && (e.key === "y" || e.key === "n")) {
    const th = thread(S.cur), id = th && (th.turns.find(x => x.ap && S.aps[x.ap].state === "pending") || {}).ap;
    if (id) { e.preventDefault(); decide(id, e.key === "y" ? "once" : "deny"); }
  }
}
function init() {
  buildDocs();
  document.addEventListener("click", onClick);
  document.addEventListener("keydown", onKey);
  document.addEventListener("change", e => {
    const el = e.target;
    if (el.dataset.act === "devsel") { S.dev[S.devPlat] = el.value; renderRight(); }
    if (el.dataset.act === "role") { P.roles[el.dataset.v] = el.value; savePrefs(); }
  });
  addEventListener("resize", () => { closePops(); });
  initSplitters();
  S.mood = S.threads.some(th => th.st === "approval" || th.st === "input") ? "waiting" : "idle";
  renderAll();
  scrollLast();
  document.body.dataset.ready = "1";
  requestAnimationFrame(() => requestAnimationFrame(() => $("#app").classList.add("ready")));  /* F30: panels slide only after the first paint */
  setInterval(tickApprovals, 1000);
}
init();
