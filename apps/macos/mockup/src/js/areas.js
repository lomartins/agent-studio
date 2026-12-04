"use strict";
/* areas: inspector tabs (F7: Changes, Files, Tasks, Browser; Device stays in views.js), the Agent area (F8:
   Instructions, Skills, Plugins, MCP), Bots (F9), the status-bar context meter (F7) and the palette sources (F10).
   Strings that reach markup pass through esc() or md() (md escapes first). */

Object.assign(S.open, {"app": true, "app/shared": true, "app/shared/src": true});
const dirOf = p => p.split("/").slice(0, -1).join("/");
function openThread(id) { S.cur = id; S.view = "chat"; S.page = null; S.mpane = "main"; renderAll(); scrollEnd(); }
function goView(v) { S.view = v; S.page = null; S.mpane = "main"; renderAll(); }
function showInspector(tab) {
  if (tab) S.rtab = tab;
  S.code.cur = null;
  if (innerWidth < 720) S.mpane = "right";
  else if ($("#app").classList.contains("drawer")) S.insp = true;
  else if (P.rightOff) { P.rightOff = false; savePrefs(); layout(); }
  renderAll();
}
function flash(id) { const r = $("#" + id); if (r) { r.scrollIntoView({block: "center"}); r.classList.add("flash"); } }

/* ---------- inspector tabs (F7) ---------- */
const RTABS = [["changes", "swap"], ["files", "files"], ["tasks", "list"], ["browser", "globe"], ["device", "phone"]];
function changeSets() {
  const out = [];
  S.threads.forEach(th => th.turns.forEach(x => { if (x.chg && !out.some(o => o.tid === x.chg)) out.push({tid: x.chg, th}); }));
  return out.sort((a, b) => (b.th.id === S.cur) - (a.th.id === S.cur));
}
const mineCount = () => changeSets().filter(c => c.th.id === S.cur).reduce((a, c) => a + changeSet(c.tid).length, 0);
function inspTabs() {
  return `<div class="tabs rtabs" role="tablist" aria-label="${esc(t("inspector"))}">${RTABS.map(([id, ic]) => {
    const n = id === "changes" ? mineCount() : 0, on = S.rtab === id;
    return `<button role="tab" id="rt-${id}" aria-controls="rpane" aria-selected="${on}" tabindex="${on ? 0 : -1}" data-act="rtab" data-v="${id}" data-tip="${esc(t("rt_" + id))}">${icon(ic, "s")}<span class="rl">${t("rt_" + id)}</span>${n ? `<span class="cnt">${n}</span>` : ""}</button>`;
  }).join("")}</div>`;
}
/* stage V (F22): the collapsed inspector, a rail of vertical labels like a tab strip turned on its side */
function inspRail() {
  return `<div class="rrail" role="toolbar" aria-orientation="vertical" aria-label="${esc(t("inspector"))}">${RTABS.map(([id, ic]) => {
    const n = id === "changes" ? mineCount() : 0;
    return `<button data-act="rtab" data-v="${id}" aria-label="${esc(t("rt_" + id) + (n ? " (" + n + ")" : ""))}" data-tip="${esc(t("rt_" + id))}">${icon(ic, "s")}<span class="rl">${t("rt_" + id)}</span>${n ? `<span class="cnt">${n}</span>` : ""}</button>`;
  }).join("")}</div>`;
}
function inspPane() {
  if (S.rtab === "files") return filesPane();
  if (S.rtab === "tasks") return tasksPane();
  if (S.rtab === "browser") return browserPane();
  if (S.rtab === "device") return devicePane();
  return changesPane();
}

/* Changes: every change set, the current chat first; a row opens the diff in the code view */
function changesPane() {
  const sets = changeSets(), mine = sets.filter(c => c.th.id === S.cur), other = sets.filter(c => c.th.id !== S.cur);
  const block = (c, own) => {
    const fs = changeSet(c.tid), A = fs.reduce((a, f) => a + f.add, 0), D = fs.reduce((a, f) => a + f.del, 0);
    return `<div class="cset"><div class="cset-h"><h3 class="cset-t">${esc(title(c.th))}</h3>${A ? `<span class="plus">+${A}</span>` : ""}${D ? `<span class="minus">−${D}</span>` : ""}</div>
      <ul class="flist">${fs.map(f => { const st = fileState(c.tid, f.p) || "pending"; return `<li><button class="frow2" data-act="open" data-path="${esc(f.p)}" data-t="${c.tid}" data-tip="${esc(t("openDiff", {f: f.p}) + " · " + t(st))}">${icon("file", "s")}<span class="fnm">${esc(short(f.p))}<small>${esc(f.set)}</small></span>${f.add ? `<span class="plus">+${f.add}</span>` : ""}${f.del ? `<span class="minus">−${f.del}</span>` : ""}${st === "pending" ? `<span class="fst pending" data-tip="${esc(t(st))}"><span class="sr">${esc(t(st))}</span></span>` : `<span class="fst ${st}">${t(st)}</span>`}</button></li>`; }).join("")}</ul>
      <div class="actions">${own ? "" : `<button class="btn sm" data-act="thread" data-id="${c.th.id}">${t("openChat")}</button>`}${own ? `<button class="btn sm danger" data-act="undoall" data-t="${c.tid}">${icon("undo", "s")}${t("undoAll")}</button><button class="btn sm" data-act="keepall" data-t="${c.tid}">${t("keepAll")}</button>` : ""}<button class="btn sm" data-act="review" data-t="${c.tid}">${icon("eye", "s")}${t("review")}</button></div></div>`;
  };
  const legend = cs => cs.some(c => changeSet(c.tid).some(f => (fileState(c.tid, f.p) || "pending") === "pending"))
    ? `<span class="end legend"><span class="fst pending"></span>${t("pending")}</span>` : "";
  return `<section class="sec"><h3>${t("chgThis")}${legend(mine)}</h3>${mine.length ? mine.map(c => block(c, true)).join("") : `<div class="empty-s">${icon("swap")}<b>${t("chgNone")}</b><p>${t("chgNoneHelp")}</p></div>`}</section>
    ${other.length ? `<section class="sec"><h3>${t("chgOther")}${legend(other)}</h3>${other.map(c => block(c, false)).join("")}</section>` : ""}
    <p class="fn">${md(t("chgFrom", {sha: KC.sha}))}</p>`;
}

/* Files: the project tree of the clone at KC.sha, with a filter (title and path, highlighted) */
function filesPane() {
  const n = allFiles().length;
  return `<div class="ffind" role="search"><label class="sr" for="ffilter">${t("ffilterLabel")}</label>${icon("search", "s")}<input id="ffilter" type="search" placeholder="${esc(t("ffilterPh"))}" value="${esc(S.filter)}" autocomplete="off" spellcheck="false"></div>
    <p class="note fmeta">${t("filesFrom", {n, sha: KC.sha})}</p><div id="flist" class="flwrap"></div>`;
}
function renderFilesList() {
  const box = $("#flist"); if (!box) return;
  const q = S.filter.trim(), changed = {};
  changeSets().filter(c => c.th.id === S.cur).forEach(c => changeSet(c.tid).forEach(f => (changed[f.p] = f.isNew ? "A" : "M")));
  const mark = p => changed[p] ? `<span class="fmk ${changed[p] === "A" ? "a" : "m"}" data-tip="${esc(t(changed[p] === "A" ? "fAdded" : "fModified"))}">${changed[p]}</span>` : "";
  if (q) {
    const hits = allFiles().filter(p => findIn(p, q) >= 0);
    box.innerHTML = hits.length
      ? `<p class="hits" role="status">${t(hits.length === 1 ? "hitsN1" : "hitsN", {n: hits.length})}</p><ul class="fhits">${hits.slice(0, 200).map(p => `<li><button data-act="open" data-path="${esc(p)}">${icon("file", "s")}<span class="fnm">${markText(short(p), q)}<small>${markText(dirOf(p), q)}</small></span>${mark(p)}</button></li>`).join("")}</ul>`
      : `<div class="empty-s">${icon("search")}<b>${md(t("fNone", {q}))}</b><button class="btn sm" data-ui="clearf">${t("clearSearch")}</button></div>`;
    return;
  }
  const tree = ns => `<ul class="tree">${ns.map(n => n.k
    ? `<li><button class="tdir" data-act="dir" data-path="${esc(n.p)}" aria-expanded="${!!S.open[n.p]}">${icon(S.open[n.p] ? "chevd" : "chev", "s")}${icon("folder", "s")}<span>${esc(n.n)}</span></button>${S.open[n.p] ? tree(n.k) : ""}</li>`
    : `<li><button data-act="open" data-path="${esc(n.p)}">${icon("file", "s")}<span>${esc(n.n)}</span>${mark(n.p)}</button></li>`).join("")}</ul>`;
  box.innerHTML = tree(KC.tree);
}

/* Tasks: a Gradle-like runner grouped by module; only measured durations are shown, the rest are "-" */
function tasksPane() {
  const L = S.taskLog;
  const row = (m, k) => {
    const id = m + ":" + k, st = S.tasks[id], tm_ = TASK_TIME[id];
    return `<li class="task${st ? " " + st : ""}"><code>${esc(k)}</code><span class="tt">${tm_ ? src(secs(tm_[0]), tm_[1]) : `<span data-tip="${esc(t("taskNoTime"))}">-</span>`}</span>
      <button class="ib" data-ui="task" data-k="${esc(id)}" aria-label="${esc(t("taskRun", {k: id}))}" data-tip="${esc(t("taskRun", {k: id}))}" ${L && L.st === "running" ? "disabled" : ""}>${icon(st === "running" ? "clock" : "play", "s")}</button></li>`;
  };
  return `<p class="note">${md(t("tasksLede", {sha: KC.sha}))}</p>
    <div class="tgroups">${TASKS.map(g => `<section class="tgroup"><h3><code>${esc(g.m)}</code><span class="meta">${t("tasksN", {n: g.k.length})}</span></h3><ul>${g.k.map(k => row(g.m, k)).join("")}</ul></section>`).join("")}</div>
    <section class="sec tout"><h3>${t("taskOut")}${L ? `<span class="fst ${L.st === "running" ? "pending" : "kept"}">${t(L.st === "running" ? "taskRunning" : "taskDone")}</span><button class="btn sm ghost end" data-ui="taskclear">${t("clear")}</button>` : ""}</h3>
      ${L ? `<pre class="tlog" aria-live="polite">${esc(L.lines.join("\n"))}</pre>` : `<p class="note">${t("taskNone")}</p>`}
      <p class="fn">${t("taskDemo")}</p></section>`;
}
function runTask(id) {
  if (S.taskLog && S.taskLog.st === "running") { toast(t("taskBusy")); return; }
  S.taskLog = {k: id, st: "running", lines: ["$ ./gradlew " + id, "> Configure project :app:shared", "> Task " + id]};
  S.tasks[id] = "running";
  if (S.rtab === "tasks") renderRight();
  setTimeout(() => {
    if (!S.taskLog || S.taskLog.k !== id) return;
    S.taskLog.lines.push("", "BUILD SUCCESSFUL", t("taskLogNote"));
    S.taskLog.st = "ok"; S.tasks[id] = "ok";
    if (S.rtab === "tasks") renderRight();
    toast(t("taskOk", {k: id}));
  }, reduced() ? 0 : 900);
}

/* Browser: a drawn preview of :app:webApp (same Compose UI as the phones); self-contained, no network */
const WEB_ROUTES = ["/", "/speakers", "/map", "/info"];
const WEB_HOST = "localhost:8080";
function browserPane() {
  const w = S.web, path = w.h[w.i];
  const b = (a, ic, lbl, dis) => `<button class="ib" data-ui="${a}" aria-label="${esc(t(lbl))}" data-tip="${esc(t(lbl))}" ${dis ? "disabled" : ""}>${icon(ic, "s")}</button>`;
  return `<div class="bbar" role="toolbar" aria-label="${esc(t("rt_browser"))}">${b("wback", "back", "brBack", !w.i)}${b("wfwd", "fwd", "brFwd", w.i >= w.h.length - 1)}${b("wreload", "refresh", "brReload")}
      <form class="burl" id="wform"><label class="sr" for="wurl">${t("brUrl")}</label><input id="wurl" class="inp mono" value="${esc(WEB_HOST + path)}" spellcheck="false" autocomplete="off"></form></div>
    <nav class="broutes" aria-label="${esc(t("brRoutes"))}">${WEB_ROUTES.map(r => `<button class="chip" data-ui="wgo" data-v="${r}" aria-current="${r === path ? "page" : "false"}">${esc(r)}</button>`).join("")}</nav>
    <div class="bview" id="bview" aria-label="${esc(t("brView", {u: WEB_HOST + path}))}" role="img">${S.webLoading ? `<div class="bload" role="status">${t("brLoading")}</div>` : webPage(path)}</div>
    <p class="fn">${md(t("brNote"))}</p>`;
}
function webPage(path) {
  if (path === "/") return devScreen("web", {day: S.day, fav: S.fav});
  const known = WEB_ROUTES.includes(path), name = known ? path.slice(1) : "404";
  return `<div class="dev web"><div class="hdr"><b>${esc(known ? name[0].toUpperCase() + name.slice(1) : "Not found")}</b></div><div class="wnote">${esc(known ? t("brNotDrawn") : t("brNotFound", {p: path}))}</div></div>`;
}
function webGo(path, push = true) {
  const w = S.web;
  if (push) { w.h = w.h.slice(0, w.i + 1); if (w.h[w.i] !== path) { w.h.push(path); w.i = w.h.length - 1; } }
  renderRight();
}

/* ---------- the Agent area (F8): Instructions, Skills, Plugins, MCP ---------- */
const ATABS = ["instructions", "skills", "plugins", "mcp"];
function agentCount(id) {
  const on = a => a.filter(x => x.on).length;
  return id === "instructions" ? `${on(S.rules)}/${S.rules.length}` : id === "skills" ? `${on(S.skills)}/${S.skills.length}` : id === "plugins" ? `${on(S.plugins)}/${S.plugins.length}` : `${on(S.mcps)}/${S.mcps.length}`;
}
function renderAgent() {
  const tab = id => `<button role="tab" id="at-${id}" aria-controls="apane" aria-selected="${S.atab === id}" tabindex="${S.atab === id ? 0 : -1}" data-act="atab" data-v="${id}">${t("at_" + id)}<span class="cnt">${agentCount(id)}</span></button>`;
  $("#main").innerHTML = `<div class="page"><div class="page-in"><header class="page-h"><h1>${t("v_agent")}</h1><p class="lede">${t("agentLede")}</p></header>
    <div class="tabs atabs" role="tablist" aria-label="${esc(t("v_agent"))}">${ATABS.map(tab).join("")}</div>
    <div class="apane" id="apane" role="tabpanel" aria-labelledby="at-${S.atab}"><p class="when">${icon("clock", "s")}<span>${md(t("atWhen_" + S.atab))}</span></p>${agentPane()}</div></div></div>`;
  if (S.atab === "instructions") bindRuleForm();
}
function agentPane() {
  const sw = (on, act, id, lbl) => `<span class="sw" role="switch" tabindex="0" aria-checked="${on}" aria-label="${esc(lbl)}" data-ui="${act}" data-id="${esc(id)}"></span>`;
  const chips = (a, mono) => a.length ? a.map(x => `<span class="chip${mono ? " mono" : ""}">${esc(x)}</span>`).join("") : `<span class="note">-</span>`;
  if (S.atab === "skills") return `<div class="panel plist">${S.skills.map(s => `<div class="item${s.on ? "" : " off"}" id="skill-${s.id}">${icon("book", "s ic")}<div class="body"><b class="mono">${esc(s.id)}</b><p>${tm("sk_" + s.id)}</p><small>${esc(s.src === "plugin" ? t("skSrc_plugin", {p: s.pl}) : t("skSrc_" + s.src))}</small></div>${sw(s.on, "skilltog", s.id, t("skillOn", {n: s.id}))}</div>`).join("")}</div>
    <p class="fn">${t("skillsFoot")}</p>`;
  if (S.atab === "plugins") return `<div class="panel plist">${S.plugins.map(p => `<div class="item${p.on ? "" : " off"}" id="plugin-${p.id}">${icon("plug", "s ic")}<div class="body"><b class="mono">${esc(p.id)}</b><p>${tm("pl_" + p.id)}</p>
      <dl class="kv sm"><dt>${t("plSkills")}</dt><dd>${chips(p.skills, true)}</dd><dt>${t("plCmds")}</dt><dd>${chips(p.cmds, true)}</dd><dt>${t("plMcp")}</dt><dd>${chips(p.mcp, true)}</dd><dt>${t("plHooks")}</dt><dd>${chips(p.hooks.map(h => t("hook_" + h)))}</dd></dl></div>${sw(p.on, "plugtog", p.id, t("pluginOn", {n: p.id}))}</div>`).join("")}</div>
    <p class="fn">${t("pluginsFoot")}</p>`;
  if (S.atab === "mcp") return `<div class="panel plist">${S.mcps.map(m => { const st = m.auth && !m.signed ? "auth" : m.on ? "on" : "off"; return `<div class="item${m.on ? "" : " off"}" id="mcp-${m.id}">${icon("server", "s ic")}<div class="body"><b class="mono">${esc(m.id)}<i class="tag">${esc(m.tr)}</i></b><p>${tm("mcp_" + m.id)}</p>
      <div class="chips">${chips(m.tools, true)}</div><span class="mst2 ${st}">${icon(st === "on" ? "check" : st === "auth" ? "key" : "x", "s")}${t("mcpSt_" + st)}</span>${st === "auth" ? `<button class="btn sm" data-ui="mcpauth" data-id="${m.id}">${t("mcpSignIn")}</button>` : ""}</div>${sw(m.on, "mcptog", m.id, t("mcpOn", {n: m.id}))}</div>`; }).join("")}</div>
    <p class="fn">${t("mcpFoot")}</p>`;
  return `<form class="panel form" id="ruleForm" novalidate><label>${t("ruleText")}<input class="inp" id="ruleText" placeholder="${esc(t("ruleTextPh"))}" aria-describedby="ruleErr"></label><label>${t("ruleScope")}<input class="inp mono" id="ruleScope" placeholder="app/**/*.kt"></label><button class="btn primary" type="submit">${icon("plus", "s")}${t("add")}</button><p class="err" id="ruleErr" role="alert" hidden></p></form>
    <div class="panel flush">${S.rules.map(r => `<div class="rule ${r.on ? "" : "off"}" id="rule-${r.id}"><span class="rn">#${r.id}</span><p>${r.text ? esc(r.text) : tm("rule_" + r.id)}</p><span class="sw" role="switch" tabindex="0" aria-checked="${r.on}" aria-label="${esc(t("ruleOn", {n: r.id}))}" data-act="ruletog" data-id="${r.id}"></span><small><code>${esc(r.scope)}</code></small></div>`).join("")}</div>
    <p class="fn">${md(t("rulesSource", {sha: KC.sha}))}</p>`;
}
function bindRuleForm() {
  const f = $("#ruleForm"); if (!f) return;
  f.addEventListener("submit", e => {
    e.preventDefault();
    const tx = $("#ruleText").value.trim(), sc = $("#ruleScope").value.trim(), er = $("#ruleErr");
    if (tx.length < 8) { er.textContent = t("ruleErr"); er.hidden = false; $("#ruleText").setAttribute("aria-invalid", "true"); $("#ruleText").focus(); return; }
    S.rules.push({id: 44 + (S.rules.length - 7) * 2, text: tx, scope: sc || "**", on: true}); renderAgent(); renderStatus();
  });
}

/* ---------- Bots (F9): persistent agents with routines, triggers and channels (demo data) ---------- */
function botLast(b) {
  if (!b.last) return t("botNoRun");
  const when = b.last.d ? t("day_" + b.last.d) + " " + b.last.at : b.last.at;
  return `${t("lr_" + b.last.r)} · ${esc(when)}${b.last.chat ? ` · <button class="lnk" data-act="thread" data-id="${b.last.chat}">${esc(title(thread(b.last.chat)))}</button>` : ""}`;
}
function renderBots() {
  const b = BOTS.find(x => x.id === S.bot) || BOTS[0];
  const chips = (a, f) => a.length ? a.map(x => `<span class="chip">${f(x)}</span>`).join("") : `<span class="note">-</span>`;
  const roster = BOTS.map(x => `<li><button class="bot${x.id === b.id ? " cur" : ""}" data-ui="bot" data-id="${x.id}" aria-current="${x.id === b.id}">${mascotSlot("sm", x.state)}<span class="bn"><b class="mono">${esc(x.id)}</b><small>${t("botRole_" + x.id)}</small></span>${stateChip(x.state)}</button></li>`).join("");
  $("#main").innerHTML = `<div class="page"><div class="page-in"><header class="page-h row2"><div class="grow"><h1>${t("v_bots")}</h1><p class="lede">${t("botsLede")}</p></div><button class="btn primary" data-ui="botnew">${icon("plus", "s")}${t("botNew")}</button></header>
    <p class="demo-note">${icon("info", "s")}<span>${t("botsDemo")}</span></p>
    <div class="bots"><ul class="roster" aria-label="${esc(t("v_bots"))}">${roster}</ul>
    <section class="panel botd" aria-labelledby="bot-h"><div class="bot-top">${mascotSlot("md", b.state)}<div class="grow"><h2 id="bot-h" class="mono">${esc(b.id)}</h2><p>${t("botRole_" + b.id)}</p></div>${stateChip(b.state)}</div>
      <dl class="kv"><dt>${t("bf_model")}</dt><dd>${icon("cpu", "s")}${esc(b.model)}</dd>
        <dt>${t("bf_budget")}</dt><dd>${t(b.per === "week" ? "perWeek" : "perRun", {b: usd(b.budget, 2)})}</dd>
        <dt>${t("bf_skills")}</dt><dd>${chips(b.skills, x => `<span class="mono">${esc(x)}</span>`)}</dd>
        <dt>${t("bf_routines")}</dt><dd>${chips(b.routines, x => esc(t("rtn_" + x)))}</dd>
        <dt>${t("bf_triggers")}</dt><dd>${chips(b.triggers, x => esc(t("trg_" + x)))}</dd>
        <dt>${t("bf_channels")}</dt><dd>${chips(b.channels, x => esc(t("chn_" + x)))}</dd>
        <dt>${t("bf_last")}</dt><dd>${botLast(b)}</dd></dl>
      <div class="actions"><button class="btn" data-ui="botrun" data-id="${b.id}" ${b.state === "working" || b.state === "thinking" ? "disabled" : ""}>${icon("play", "s")}${t("botRunNow")}</button><button class="btn ghost" data-ui="botpause" data-id="${b.id}">${icon(b.paused ? "play" : "stop", "s")}${t(b.paused ? "botResume" : "botPause")}</button></div></section></div></div></div>`;
}

/* ---------- status-bar context meter (F7): the estimate's parts; base prompt dominates ---------- */
/* stage V (F19): tokens in the window now: the base prompt plus what one call of the chat carries (its last turn's input over its rounds) */
function ctxUsed(th) {
  let k = ctxK(); const last = th && [...th.turns].reverse().find(x => x.foot);
  if (last) k += (last.foot.tok[0] + last.foot.tok[1]) / 1000 / Math.max(1, (th.rounds || [1])[0]);
  return k;
}
function ctxMeter() {
  const ni = S.rules.filter(r => r.on).length, ns = S.skills.filter(s => s.on).length, th = thread(S.cur);
  const used = kTok(ctxUsed(th)), max = kMax(ctxMax(th ? th.model : P.model));
  const tip = t("ctxTip", {b: kTok(12), ni, i: kTok(ni * 0.1), ns, s: kTok(ns * 0.2)});
  return `<button class="ctxm" data-act="view" data-v="agent" aria-label="${esc(t("sbCtx") + " " + used + " / " + max + ". " + tip)}" data-tip="${esc(tip)}"><span>${t("sbCtx")}</span><b>${used}</b><span class="dim">/ ${max}</span></button>`;
}

/* ---------- palette sources (F10) ---------- */
function paletteItems() {
  const out = [];
  const cmd = (id, ic, run, kbd) => out.push({group: "commands", label: t("cmd_" + id), icon: ic, kbd, top: true, run});
  cmd("newchat", "plus", () => { newChat(); S.view = "chat"; S.page = null; S.mpane = "main"; renderAll(); const i = $("#input"); if (i) i.focus(); });
  cmd("run", "play", () => startRun());
  cmd("side", "side", () => togglePanel("side"), "⌃⌘S");
  cmd("insp", "insp", () => togglePanel("right"), "⌥⌘I");
  cmd("search", "search", () => { S.view = "chat"; S.page = null; renderAll(); const q = $("#q"); if (q) q.focus(); }, "/");
  cmd("reason", "sparkle", () => { setPref("reasoning", P.reasoning === "hidden" ? "collapsed" : "hidden"); toast(t("reasonSet", {v: t("rsn_" + P.reasoning)})); });
  cmd("agent", "book", () => goView("agent"));
  cmd("bots", "bot", () => goView("bots"));
  cmd("settings", "gear", () => openSettings(), "⌘,");
  S.threads.filter(th => !th.archived && th.turns.length).forEach((th, i) => out.push({group: "chats", label: title(th), sub: th.model + " · " + th.when, icon: "chat", top: i < 4, run: () => openThread(th.id)}));
  allFiles().forEach(p => out.push({group: "files", label: short(p), sub: dirOf(p), icon: "file", run: () => openFile(p)}));
  TASKS.forEach(g => g.k.forEach(k => out.push({group: "tasks", label: g.m + ":" + k, sub: t("taskRunSub"), icon: "play", run: () => { showInspector("tasks"); runTask(g.m + ":" + k); }})));
  ["budget", "models", "approvals", "chat", "appearance", "about"].forEach(s => out.push({group: "settings", label: t("sec_" + s), sub: t("settings"), icon: "gear", run: () => openSettings(s)}));
  THEMES.forEach(x => out.push({group: "settings", label: t("palTheme", {n: t("th_" + x)}), icon: "moon", run: () => setPref("theme", x)}));
  LANGS.forEach(l => out.push({group: "settings", label: t("palLang", {n: l[1]}), icon: "globe", run: () => setPref("lang", l[0])}));
  return out;
}

/* ---------- top-bar menus (F3): project, run target, theme, language, demo states ---------- */
MENUS.project = () => ({label: t("projMenu"), groups: [
  {head: t("projCur"), items: [{label: "kotlinconf-app", mono: true, checked: true, sub: t("projSub", {sha: KC.sha}), run: () => showInspector("files")}]},
  {items: [{label: t("projOpen"), icon: "folder", run: () => toast(t("demoOnly"))}, {label: t("projClone"), icon: "branch", run: () => toast(t("demoOnly"))}, {label: t("projShow"), icon: "files", run: () => showInspector("files")}]}]});
MENUS.target = () => {
  const a = devOf("android", S.dev.android), i = devOf("ios", S.dev.ios);
  const it = (v, label, sub) => ({label, sub, checked: S.target === v, run: () => { S.target = v; renderTop(); toast(t("tgtSet", {v: label})); }});
  return {label: t("tgtH"), groups: [{head: t("tgtH"), items: [it("android", t("tgt_android"), a.name + (a.serial ? " · " + a.serial : "")), it("ios", t("tgt_ios"), i.name + " · " + t("simulator")), it("both", t("tgt_both"), t("tgtBothSub"))]},
    {items: [{label: t("tgtDevices"), icon: "phone", run: () => showInspector("device")}]}]};
};
MENUS.theme = () => ({label: t("theme"), groups: [{head: t("theme"), items: THEMES.map(x => ({label: t("th_" + x), checked: P.theme === x, run: () => setPref("theme", x)}))},
  {items: [{label: t("allSettings"), icon: "gear", kbd: "⌘,", run: () => openSettings("appearance")}]}]});
MENUS.lang = () => ({label: t("language"), groups: [{head: t("language"), items: LANGS.map(l => ({label: l[1], sub: l[2], checked: P.lang === l[0], run: () => setPref("lang", l[0])}))}]});
MENUS.demo = () => ({label: t("demoStates"), groups: [{head: t("demoStates"), note: t("demoStatesNote"), items: ["timeout", "noprice", "empty", "oom", "reset"].map(k => ({label: t("dm_" + k), icon: "chev", run: () => demoState(k)}))}]});

/* ---------- actions (run from ui.js's capture listener) ---------- */
Object.assign(UI_ACT, {
  clearf: () => { S.filter = ""; renderRight(); const f = $("#ffilter"); if (f) f.focus(); },
  task: el => runTask(el.dataset.k),
  taskclear: () => { S.taskLog = null; renderRight(); },
  wback: () => { if (S.web.i) { S.web.i--; webGo(S.web.h[S.web.i], false); } },
  wfwd: () => { if (S.web.i < S.web.h.length - 1) { S.web.i++; webGo(S.web.h[S.web.i], false); } },
  wreload: () => { S.webLoading = true; renderRight(); setTimeout(() => { S.webLoading = false; if (S.rtab === "browser") renderRight(); }, reduced() ? 0 : 400); },
  wgo: el => webGo(el.dataset.v),
  skilltog: el => { const s = S.skills.find(x => x.id === el.dataset.id); s.on = !s.on; renderAgent(); renderStatus(); },
  plugtog: el => { const p = S.plugins.find(x => x.id === el.dataset.id); p.on = !p.on; S.skills.filter(s => s.pl === p.id).forEach(s => (s.on = p.on)); S.mcps.filter(m => p.mcp.includes(m.id)).forEach(m => (m.on = p.on)); renderAgent(); renderStatus(); toast(t(p.on ? "pluginOnToast" : "pluginOffToast", {n: p.id})); },
  mcptog: el => { const m = S.mcps.find(x => x.id === el.dataset.id); m.on = !m.on; renderAgent(); },
  mcpauth: el => { const m = S.mcps.find(x => x.id === el.dataset.id); m.signed = true; m.on = true; renderAgent(); toast(t("mcpSigned", {n: m.id})); },
  bot: el => { S.bot = el.dataset.id; renderBots(); const b = $(`[data-ui="bot"][data-id="${el.dataset.id}"]`); if (b) b.focus(); },
  botrun: el => { const b = BOTS.find(x => x.id === el.dataset.id); b.state = "working"; b.paused = false; renderBots(); renderStatus(); setTimeout(() => { b.state = "done"; b.last = {at: now(), r: "ok"}; if (S.view === "bots" && !S.page) renderBots(); }, reduced() ? 0 : 1200); },
  botpause: el => { const b = BOTS.find(x => x.id === el.dataset.id); b.paused = !b.paused; b.state = b.paused ? "idle" : b.state; renderBots(); toast(t(b.paused ? "botPaused" : "botResumed", {n: b.id})); },
  botnew: () => toast(t("demoOnly"))
});
document.addEventListener("submit", e => {
  if (e.target.id !== "wform") return;
  e.preventDefault();
  let v = $("#wurl").value.trim().replace(/^https?:\/\//, "");
  if (v.startsWith(WEB_HOST)) v = v.slice(WEB_HOST.length);
  webGo(v.startsWith("/") ? v : "/" + v);
  const u = $("#wurl"); if (u) u.focus();
});
/* tabs (inspector, Agent area, settings): arrow keys move between tabs and select them */
document.addEventListener("keydown", e => {
  const tab = e.target.closest && e.target.closest('[role="tab"]');
  if (!tab || !["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) return;
  const all = $$('[role="tab"]', tab.closest('[role="tablist"]')), i = all.indexOf(tab);
  const n = e.key === "Home" ? 0 : e.key === "End" ? all.length - 1 : (i + (e.key === "ArrowRight" ? 1 : all.length - 1)) % all.length;
  e.preventDefault(); all[n].click();
  const again = $(`#${all[n].id}`); if (again) again.focus();
});
