"use strict";
/* chat: session state, sidebar (search, pinned and archived chats, row menus), transcript (turns without avatars,
   reasoning disclosure, tool rows, message actions), composer (model, permission and branch menus; envelope),
   replies, runs. Files moved to the inspector (F7). */
const P = loadPrefs();
const S = {cur: "t16", view: "chat", rtab: "changes", page: null, code: {tabs: [], cur: null, tid: null, line: 0},
  dev: {ios: "ip15p", android: "px8"}, devPlat: "android", rules: RULES.map(r => Object.assign({}, r)),
  skills: SKILLS.map(s => Object.assign({}, s)), mcps: MCPS.map(s => Object.assign({}, s)), plugins: PLUGINS.map(s => Object.assign({}, s)),
  aps: JSON.parse(JSON.stringify(APS)), chg: {}, ckpt: {}, restored: {}, threads: JSON.parse(JSON.stringify(TH)), live: null, queue: [],
  mood: "idle", perm: "ask", mpane: "main", insp: false, open: {}, emptyList: false, job: null, fav: false, day: 0, screen: "app",
  q: "", atab: "instructions", bot: BOTS[0].id, btab: "chats", botChat: false, soulEdit: false, jobForm: false, lastChat: "t16", branch: "main", target: "both", filter: "", tasks: {}, taskLog: null, web: {h: ["/"], i: 0}, renaming: null};
S.aps.ap17.deadline = Date.now() + model("Codex").hook * 1000;
const thread = id => S.threads.find(x => x.id === id);
const title = th => th.title != null ? th.title : t(th.id + "_title");
const BADGE = {running: "clock", input: "chat", approval: "shield", done: "check", answered: "check", stopped: "stop", new: "plus"};
/* stage V (F20): a chat row names its status only when the chat needs you; model, cost and time sit in its tooltip */
const ATTN = ["running", "input", "approval"];
const rowTip = (th, sp) => [t("b_" + th.st), th.model, sp != null ? usd(sp) : model(th.model).g === "acp" ? t("notMetered") : "", th.when].filter(Boolean).join(" · ");
const badge = st => `<span class="badge ${st}">${icon(BADGE[st] || "info", "s")}${t("b_" + st)}</span>`;
function threadSpend(th) {
  let c = 0, metered = model(th.model).g === "api" && model(th.model).p;
  th.turns.forEach(x => { if (x.foot && metered) c += costOf(th.model, x.foot.tok); });
  return metered ? c : null;
}

/* ---------- sidebar: search field and chat list ---------- */
function threadText(th) {
  const parts = [title(th)];
  th.turns.forEach(x => {
    if (x.text != null) parts.push(x.text); else if (x.u) parts.push(t(x.u));
    if (x.a) parts.push(t(x.a));
    if (x.html) parts.push(x.html.replace(/<[^>]+>/g, " "));
    if (x.tools) x.tools.forEach(r => parts.push(r[1]));
  });
  return parts.join(" \n ").replace(/[`*]/g, "");
}
/* stage V (F32): the mode switch changes the sidebar, the center and the inspector, not only the center */
const MODES = [["chat", "chats", 1], ["agent", "v_agent", 2], ["bots", "v_bots", 3]];
function renderSide() {
  const el = $("#side");
  const nav = `<nav class="areas" aria-label="${esc(t("areas"))}"><div class="modes">${MODES.map(([v, k, n]) => `<button data-act="view" data-v="${v}" aria-current="${!S.page && S.view === v ? "page" : "false"}" aria-keyshortcuts="Meta+${n}" data-tip="${esc(t(k))} (⌘${n})">${esc(t(k))}</button>`).join("")}</div></nav>`;
  if (S.view === "agent") { el.innerHTML = nav + agentSide(); return; }
  if (S.view === "bots") { el.innerHTML = nav + botSide(); return; }
  el.innerHTML = nav + `<div class="side-h"><h2 class="sr">${t("chats")}</h2>${menuTrig("project", `${icon("folder", "s")}<b>kotlinconf-app</b>`, {cls: "proj", label: t("projMenu") + ": kotlinconf-app", tip: t("projHelp")})}<button class="ib newchat" data-act="newchat" aria-label="${esc(t("newChat"))}" aria-keyshortcuts="Meta+N" data-tip="${esc(t("newChat"))} (⌘N)">${icon("plus", "s")}</button></div>
    <div class="search" role="search"><label class="sr" for="q">${t("searchChats")}</label>${icon("search", "s")}<input id="q" type="search" placeholder="${esc(t("searchPh"))}" value="${esc(S.q)}" autocomplete="off" spellcheck="false"></div>
    <div id="chatlist" class="chatlist"></div>`;
  renderChatList();
}
function renderChatList() {
  const box = $("#chatlist"); if (!box) return;
  const q = S.q.trim();
  const live = S.emptyList ? [] : S.threads.filter(th => !th.archived && !th.bot);
  const hits = q ? live.filter(th => findIn(threadText(th), q) >= 0) : live;
  const arch = S.emptyList ? [] : S.threads.filter(th => th.archived && !th.bot && (!q || findIn(threadText(th), q) >= 0));
  const row = th => {
    const sp = threadSpend(th), ti = title(th);
    const snip = q && findIn(ti, q) < 0 ? snippet(threadText(th), q) : "";
    const cur = th.id === S.cur;
    const body = S.renaming === th.id
      ? `<input class="ren" id="ren" value="${esc(ti)}" aria-label="${esc(t("renameChat"))}">`
      : `<button class="chat" data-act="thread" data-id="${th.id}" ${cur ? 'aria-current="true"' : ""} data-tip="${esc(rowTip(th, sp))}"><span class="tt">${th.pinned ? icon("pin", "s pin") : ""}${q ? markText(ti, q) : esc(ti)}</span>${ATTN.includes(th.st) ? `<span class="sub">${badge(th.st)}</span>` : `<span class="sr">${esc(t("b_" + th.st))}</span>`}${snip ? `<span class="snip">${snip}</span>` : ""}</button>`;
    return `<li class="crow${cur ? " cur" : ""}">${body}<button class="more" data-menu="chat" data-id="${th.id}" aria-haspopup="menu" aria-expanded="false" aria-label="${esc(t("chatActions", {n: ti}))}" data-tip="${esc(t("moreActions"))}">${icon("more", "s")}</button></li>`;
  };
  const pinned = hits.filter(th => th.pinned), rest = hits.filter(th => !th.pinned);
  let html = "";
  if (!live.length && !arch.length) html = `<div class="empty">${mascotSlot("md", "idle")}<b>${t("emptyTitle")}</b><p>${t("emptyBody")}</p><button class="btn primary sm" data-act="newchat">${icon("plus", "s")}${t("newChat")}</button></div>`;
  else if (q && !hits.length && !arch.length) html = `<div class="empty">${icon("search")}<b>${md(t("noHits", {q}))}</b><p>${t("noHitsHelp")}</p><button class="btn sm" data-ui="clearq">${t("clearSearch")}</button></div>`;
  else {
    if (q) html += `<p class="hits" role="status">${t(hits.length === 1 ? "hitsN1" : "hitsN", {n: hits.length})}</p>`;
    if (pinned.length) html += `<h3 class="grp">${t("pinnedChats")}</h3><ul class="chats" aria-label="${esc(t("pinnedChats"))}">${pinned.map(row).join("")}</ul>`;
    if (rest.length) html += `${pinned.length ? `<h3 class="grp">${t("recentChats")}</h3>` : ""}<ul class="chats" id="chats" aria-label="${esc(t("chats"))}">${rest.map(row).join("")}</ul>`;
    if (arch.length) html += `<details class="arch"${q ? " open" : ""}><summary>${icon("chev", "s chev")}${t("archivedN", {n: arch.length})}</summary><ul class="chats">${arch.map(row).join("")}</ul></details>`;
  }
  box.innerHTML = html;
  // a title cut by the row width gets the whole title as its tooltip
  $$(".chat .tt", box).forEach(e => { if (e.scrollWidth > e.clientWidth + 1) e.parentElement.dataset.tip = e.textContent + "\n" + e.parentElement.dataset.tip; });
  const ren = $("#ren");
  if (ren) {
    ren.focus(); ren.select();
    const done = ok => { if (S.renaming == null) return; const th = thread(S.renaming), v = ren.value.trim(); S.renaming = null; if (ok && th && v) th.title = v; renderChatList(); if (th && S.cur === th.id) renderMain(); const b = $(`[data-act="thread"][data-id="${th ? th.id : ""}"]`); if (b) b.focus(); };
    ren.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); done(true); } else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); done(false); } });
    ren.addEventListener("blur", () => done(true));
  }
}
function chatAction(id, act) {
  const th = thread(id); if (!th) return;
  const i = S.threads.indexOf(th);
  if (act === "rename") { S.renaming = id; renderChatList(); return; }
  if (act === "pin") { undoable(t(th.pinned ? "mi_unpin" : "u_pin"), () => { th.pinned = !th.pinned; }); toast(t(th.pinned ? "pinnedOk" : "unpinnedOk")); }
  if (act === "dup") {
    const c = JSON.parse(JSON.stringify(th)); c.id = "d" + Date.now(); c.title = t("copyOf", {n: title(th)}); c.pinned = false; c.archived = false; c.when = now();
    S.threads.splice(i, 0, c); S.cur = c.id; toast(t("dupOk"));
  }
  if (act === "archive") {
    undoable(t(th.archived ? "mi_unarchive" : "u_archive"), () => {
      th.archived = !th.archived;
      if (th.archived && S.cur === id) { const nx = S.threads.find(x => !x.archived && !x.bot); S.cur = nx ? nx.id : null; }
    });
    toast(t(th.archived ? "archivedOk" : "unarchivedOk"));
  }
  if (act === "delete") {
    const step = undoable(t("u_delete"), () => {
      S.threads.splice(i, 1);
      if (S.cur === id) { const nx = S.threads.find(x => !x.archived && !x.bot); S.cur = nx ? nx.id : null; }
    });
    toastUndo(t("deletedOk", {n: title(th)}), () => undoStep(step));
  }
  renderAll();
}

/* ---------- transcript (F5: no avatars, no names per message) ---------- */
function agentName(th) { const m = model(th.model); return m.g === "acp" ? m.id : t("agentName"); }
function paras(s) { return s.split(/\n\n/).map(p => `<p>${md(p)}</p>`).join(""); }
function mact(i, kind) {
  const b = (a, ic, lbl) => `<button data-mact="${a}" data-i="${i}" aria-label="${esc(lbl)}" data-tip="${esc(lbl)}">${icon(ic, "s")}</button>`;
  return `<div class="mact" role="toolbar" aria-label="${esc(t("msgActions"))}">${b("copy", "copy", t("copy"))}${kind === "u" ? b("edit", "edit", t("editResend")) : b("retry", "refresh", t("retryTurn"))}<button data-menu="msg" data-i="${i}" aria-haspopup="menu" aria-expanded="false" aria-label="${esc(t("moreActions"))}" data-tip="${esc(t("moreActions"))}">${icon("more", "s")}</button></div>`;
}
function reasonBlock(turn) {
  if (!turn.reason || P.reasoning === "hidden") return "";
  const r = turn.reason;
  return `<details class="reason"${P.reasoning === "expanded" ? " open" : ""}><summary>${icon("chev", "s chev")}${icon("bulb", "s")}<span>${t("reasonSum", {s: r.s, tok: kTok(r.tok / 1000)})}</span></summary>
    <div class="reason-b"><p class="reason-l">${t("reasonLabel")}</p>${paras(t(r.k))}</div></details>`;
}
function renderTurn(th, turn, i) {
  if (turn.u || turn.text != null) {
    const text = turn.text != null ? turn.text : t(turn.u);
    const r = S.restored[th.id];
    let ck = "";
    if (turn.ckpt) {
      if (S.ckpt[th.id] === i) {
        const later = th.turns.slice(i).filter(x => x.chg).map(x => changeSet(x.chg).length).reduce((a, b) => a + b, 0);
        ck = `<div class="ckpt"><div class="lost" role="group" aria-label="${esc(t("restoreTitle"))}"><b>${t("restoreTitle")}</b><ul><li>${t("lostMsgs", {n: th.turns.length - i})}</li>${later ? `<li>${t("lostFiles", {n: later})}</li>` : ""}<li>${t("lostKeep")}</li></ul>
          <div class="actions"><button class="btn primary sm" data-act="restore" data-i="${i}">${t("restoreNow")}</button><button class="btn sm" data-act="ckcancel">${t("cancel")}</button></div></div></div>`;
      } else if (r === i) ck = `<div class="ckpt">${icon("undo", "s")}<span>${t("restoredHere")}</span><button class="btn sm" data-act="unrestore">${t("undoRestore")}</button></div>`;
      else ck = `<div class="ckpt">${icon("flag", "s")}<span>${t("checkpoint")}</span><button class="btn ghost sm" data-act="ckpt" data-i="${i}">${t("restoreHere")}</button></div>`;
    }
    return `<div class="turn u" data-i="${i}"><span class="sr">${esc(t("speaker", {who: t("you")}))}</span><div class="ub">${(turn.quotes || []).map(quoteBlock).join("")}${text ? `<div class="ut">${paras(text)}</div>` : ""}</div>
      <div class="tfoot"><span>${turn.time || th.when}</span>${mact(i, "u")}</div>${ck}</div>`;
  }
  const parts = [reasonBlock(turn)];
  if (turn.a) parts.push(paras(t(turn.a)));
  if (turn.html) parts.push(turn.html);
  if (turn.tools) parts.push(toolRows(turn.tools));
  if (turn.plan) parts.push(steps(turn.plan, turn.planSt, {live: turn.planLive, note: turn.planLive ? null : turn.note}));
  if (turn.ap) parts.push(approvalCard(turn.ap));
  if (turn.tests) parts.push(testsCard(turn.tests));
  if (turn.chg) parts.push(changeCard(turn.chg));
  if (turn.kdoc) parts.push(kdocCard(turn.kdoc));
  if (turn.notidx) parts.push(notIdxCard(turn.notidx));
  if (turn.findings) parts.push(`<section class="card">${turn.findings.map(([sv, k, sk]) => `<div class="finding"><span class="sev ${sv}">${t(sv === "mid" ? "sevMid" : "sevOk")}</span><span>${md(t(k))}</span><small>${md(t(sk))}</small></div>`).join("")}</section>`);
  if (turn.help) parts.push(`<div class="chips">${THEMES.slice(0, 6).map(x => `<button class="chip" data-act="theme" data-v="${x}"><span class="swatch" style="background:${themeSwatch(x)}"></span>${esc(t("th_" + x))}</button>`).join("")}</div>
    <div class="chips">${LANGS.map(l => `<button class="chip" data-act="lang" data-v="${l[0]}">${esc(l[1])}</button>`).join("")}<button class="chip" data-act="mascot">${t(P.mascot ? "mascotHide" : "mascotShow")}</button></div>`);
  if (turn.steps10) parts.push(steps(["t10_s1", "t10_s2", "t10_s3", "t10_s4", "t10_s5"], ["ok", "ok", "ok", "stop", "q"]));
  if (turn.stop) parts.push(`<section class="card fail-c"><div class="card-h">${icon("stop")}<b>${t("stopBudget")}</b></div><div class="card-b"><p>${md(t("stopBudgetBody", {spent: usd(costOf(th.model, turn.foot.tok)), cap: usd(P.budget, 2)}))}</p>
    <p class="fix"><b>${t("doneSoFar")}</b></p><ul class="checks"><li>${icon("check", "s")}${tm("t10_d1")}</li><li>${icon("check", "s")}${tm("t10_d2")}</li><li>${icon("check", "s")}${tm("t10_d3")}</li></ul>
    <div class="actions"><button class="btn" data-act="settings" data-sec="budget">${t("changeBudget")}</button></div></div></section>`);
  if (turn.run) parts.push(runCard(turn.run, {run: turn.runData, live: turn.liveState, reveal: turn.reveal}));
  if (turn.fail) parts.push(failCard());
  if (turn.checks) parts.push(`<ul class="checks">${turn.checks.map(k => k[0] === "-" ? `<li class="na">${icon("skip", "s")}<span>${md(t(k.slice(1)))}</span></li>` : `<li>${icon("check", "s")}<span>${md(t(k))}</span></li>`).join("")}</ul>`);
  if (turn.review) parts.push(`<div class="actions"><button class="btn" data-act="review" data-t="${th.id}">${icon("eye", "s")}${t("reviewChanges")}</button></div>`);
  if (turn.ask) parts.push(`<p class="ask">${tm(turn.ask)}</p><div class="chips"><button class="chip" data-act="ask" data-q="${esc(t("t15_r1"))}">${t("t15_r1")}</button><button class="chip" data-act="ask" data-q="${esc(t("t15_r2"))}">${t("t15_r2")}</button></div>`);
  if (turn.typing) parts.push(typingHtml());
  const meta = applied(turn);
  if (meta) parts.push(`<div class="tmeta">${meta}</div>`);
  /* stage V (F20): the model, time, grounding and cost of a turn show on hover or focus */
  const who = `<span class="mdl">${icon("cpu", "s")}${esc(th.model)}</span><span>${turn.time || th.when}</span>${turn.grounded ? grounded() : ""}`;
  const f = turn.foot ? foot(th, turn.foot, who) : `<div class="foot">${who}</div>`;
  return `<div class="turn a" data-i="${i}"><span class="sr">${esc(t("speaker", {who: agentName(th)}))}</span>${parts.join("")}${turn.typing ? "" : `<div class="tfoot">${f}${mact(i, "a")}</div>`}</div>`;
}
function renderChat() {
  const th = thread(S.cur), main = $("#main");
  if (!th) { main.innerHTML = emptyChat(); return; }
  const r = S.restored[th.id];
  const turns = th.turns.map((x, i) => (r != null && i > r) ? "" : renderTurn(th, x, i)).join("");
  main.innerHTML = `<div class="tx" id="tx" aria-live="polite"><div class="tx-in">${th.turns.length ? turns : emptyThread()}</div></div>${composer()}`;
  bindComposer(); markNewTurns();
}
function emptyThread() {
  return `<div class="empty-c">${mascotSlot("lg", "idle")}<h2>${t("newTitle")}</h2><p>${t("newBody")}</p><div class="chips">${["sug1", "sug2", "sug3"].map(k => `<button class="chip" data-act="ask" data-q="${esc(t(k))}">${esc(t(k))}</button>`).join("")}</div></div>`;
}
function emptyChat() { return `<div class="page"><div class="empty-c">${mascotSlot("lg", "idle")}<h2>${t("emptyTitle")}</h2><p>${t("emptyBody")}</p><button class="btn primary" data-act="newchat">${icon("plus", "s")}${t("newChat")}</button></div></div>`; }
function themeSwatch(id) { const m = THEME_CSS.match(new RegExp("\\[data-theme=" + id + "\\]\\{[^}]*--accent:(#[0-9A-Fa-f]{6})")); return m ? m[1] : "var(--ink-3)"; }

/* ---------- composer + envelope (CostEnvelope) ---------- */
/* context estimate: base prompt 12k, 0.1k per active instruction, 0.2k per enabled skill description (bodies load on demand) */
function ctxK() { return 12 + S.rules.filter(r => r.on).length * 0.1 + S.skills.filter(s => s.on).length * 0.2; }
function chatModel() { const th = thread(S.cur); return th && th.model ? th.model : P.model; }
function envelope() {
  const m = model(chatModel()), k = ctxK();
  if (m.g === "acp") return {cls: "acp", block: false, html: `${icon("info", "s")}<span class="lbl">${t("estSub")}</span><span>${t("acpNote")}</span>${m.flags ? `<span class="basis">${md(t("acpFlags", {a: m.id, f: m.flags}))}</span>` : ""}`};
  if (m.g === "local") return {cls: "acp", block: false, html: `${icon("monitor", "s")}<span class="lbl">${t("estLocal")}</span><span>${t("localNote", {a: m.vendor})}</span>`};
  if (!m.p) return {cls: "block", block: true, html: `${icon("alert", "s")}<span class="lbl">${t("estNoPrice", {m: m.id})}</span><span class="basis">${t("estNoPriceHelp")}</span>`};
  const per = (k * 1000 * (0.09 * m.p[0] + 0.91 * m.p[2]) + 700 * m.p[1]) / 1e6, cap = 80;
  const lo = per * 3, li = per * 8, hiRaw = per * cap, hi = P.budgetOn ? Math.min(hiRaw, P.budget) : hiRaw;
  const v = {m: m.id, k: kTok(k), n: cap};
  return {cls: "", block: false, est: {lo, li, hi}, html: `${icon("coin", "s")}<span class="lbl">${t("estLabel")}</span>
    <span>${t("estMin")} ${src("<b>" + usd(lo) + "</b>", "srcEnv", v)}</span><span>${t("likely")} ${src("<b>" + usd(li) + "</b>", "srcEnv", v)}</span><span>${t("estMax")} ${src("<b>" + usd(hi) + "</b>", "srcEnv", v)}</span>
    <span>${P.budgetOn ? md(t("budgetStop", {b: usd(P.budget, 2)})) : `<b class="warn-t">${t("budgetOffWarn")}</b>`}</span>
    <span class="basis">${md(t("estBasis", v))} ${t("estAssume")}</span>`};
}
const PERMS = ["ask", "listed", "plan"];
function composer() {
  const e = envelope(), running = !!S.live, m = model(chatModel());
  const send = running
    ? `<button class="btn" data-act="stop">${icon("stop", "s")}<span class="slbl">${t("stop")}</span></button><button class="btn primary" data-act="send" id="sendBtn" ${e.block || (!(S.draft || "").trim() && !S.quotes.length) ? "disabled" : ""}>${icon("send", "s")}<span class="slbl">${t("send")}</span></button>`
    : `<button class="btn primary" data-act="send" id="sendBtn" ${e.block || (!(S.draft || "").trim() && !S.quotes.length) ? "disabled" : ""} data-tip="${esc(e.block ? t("sendBlocked") : t("sendHint"))}">${icon("send", "s")}<span class="slbl">${t("send")}</span></button>`;
  return `<div class="composer"><div class="composer-in">
    ${e.block ? `<div class="env ${e.cls}" id="envelope" aria-live="polite">${e.html}</div>` : ""}
    <div class="cbox">${quotesHtml()}<label class="sr" for="input">${t("inputLabel")}</label><textarea id="input" rows="2" placeholder="${esc(t(running ? "phQueue" : "phAsk"))}">${esc(S.draft || "")}</textarea>
      <div class="strip" role="toolbar" aria-label="${esc(t("composerStrip"))}">
        ${menuTrig("model", `${icon("cpu", "s")}<b>${esc(m.id)}</b>`, {id: "modelBtn", tip: t("modelPicker"), label: t("modelLbl") + ": " + m.id})}
        ${menuTrig("perm", `${icon("shield", "s")}<b>${t("perm_" + S.perm)}</b>`, {tip: t("permHelp"), label: t("permLbl") + ": " + t("perm_" + S.perm)})}
        ${menuTrig("branch", `${icon("branch", "s")}<b>${esc(S.branch)}</b>`, {tip: t("branchHelp"), data: 'data-from="composer"', label: t("branchLbl") + ": " + S.branch})}
        <span class="grow"></span>${send}
      </div></div>
    ${e.block ? `<p class="hint"><span class="err-t">${t("sendBlocked")}</span></p>` : ""}
  </div></div>`;
}
function bindComposer() {
  const ta = $("#input"); if (!ta) return;
  ta.addEventListener("input", () => { S.draft = ta.value; const b = $("#sendBtn"); if (b) b.disabled = envelope().block || (!ta.value.trim() && !S.quotes.length); });
  ta.addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); send(); } });
}
function refreshComposer() { const c = $(".composer"); if (c) { const f = document.activeElement && document.activeElement.id === "input"; c.outerHTML = composer(); bindComposer(); if (f) $("#input").focus(); } renderStatus(); }

/* ---------- composer menus (F3): model, permission, branch ---------- */
function setChatModel(id, forDefault) {
  if (forDefault) { P.model = id; savePrefs(); renderAll(); return; }
  const th = thread(S.cur);
  if (th) { th.model = id; } else { P.model = id; savePrefs(); }
  renderAll();
}
MENUS.model = trig => {
  const def = trig.dataset.for === "default", cur = def ? P.model : chatModel();
  const grp = (g, head, note) => ({head: t(head), note: t(note), items: MODELS.filter(m => m.g === g).map(m => ({
    label: m.id, checked: m.id === cur, tag: m.g === "local" ? t("localOnly") : "", sub: priceLine(m) + " · " + (m.g === "api" ? t("runsCloud", {v: m.vendor}) : m.g === "local" ? t("runsLocal", {a: m.vendor}) : t("runsAcp", {v: m.vendor}) + (m.id === "Claude Agent" ? " · " + t("claudeSignin") : "")),
    run: () => setChatModel(m.id, def)}))});
  return {label: t("modelPicker"), wide: true, groups: [grp("api", "gApi", "gApiNote"), grp("local", "gLocal", "gLocalNote"), grp("acp", "gAcp", "acpNote")], foot: t("pricesFrom")};
};
MENUS.perm = () => ({label: t("permLbl"), groups: [{items: PERMS.map(p => ({label: t("perm_" + p), sub: t("permD_" + p), checked: S.perm === p, run: () => { S.perm = p; refreshComposer(); toast(t("permSet", {v: t("perm_" + p)})); }}))}]});
MENUS.branch = () => ({label: t("branchLbl"), groups: [
  {head: t("branchLocal"), items: BRANCHES.map(b => ({label: b.n, mono: true, tag: b.demo ? t("demoTag") : "", sub: b.demo ? t(b.k) : t("branchMainSub", {sha: KC.sha}), checked: S.branch === b.n, run: () => { S.branch = b.n; renderAll(); toast(t("branchSet", {v: b.n})); }}))},
  {items: [{label: t("branchNew"), icon: "plus", sub: t("branchNewSub"), run: () => { const th = thread(S.cur), n = "agent/" + (th ? th.id : "new"); if (!BRANCHES.some(b => b.n === n)) BRANCHES.push({n, demo: true, k: "branchNewDemo"}); S.branch = n; renderAll(); toast(t("branchSet", {v: n})); }}]}]});
function closePops() { closeMenu(false); $$(".pop,.qd").forEach(p => p.remove()); $$('.gchip[aria-expanded="true"],#costBtn[aria-expanded="true"]').forEach(b => b.setAttribute("aria-expanded", "false")); }

/* ---------- replies ---------- */
function kindOf(q) {
  const s = q.toLowerCase();
  if (/(tema|theme|idioma|language|lengua|mascot|mascote|chin[eê]s|chinese|中文|语言|主题|吉祥物|portugu|english|ingl[eê]s|espa[nñ]ol|spanish)/.test(s)) return "settings";
  if (/(\brod(a|ar|e)\b|\brun\b|ejecut|corre\b|运行|在设备)/.test(s)) return "run";
  if (/(kdoc|o que|what does|what is|qué (hace|devuelve|es)|devolve|返回|做什么|是什么|`)/.test(s)) return "kdoc";
  if (/(revis|review|审查|检查)/.test(s)) return "review";
  return "change";
}
function now() { const d = new Date(); return String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0"); }
function send(text) {
  const q = (text != null ? text : S.draft || "").trim();
  if (text == null && /^\/btw\b/i.test(q)) { S.draft = ""; refreshComposer(); return openBtw(q.replace(/^\/btw\b\s*/i, "")); }  /* stage V (F29) */
  if (!q && (text != null || !S.quotes.length)) return;
  if (envelope().block) { toast(t("sendBlocked")); return; }
  let th = thread(S.cur);
  if (!th) { newChat(); th = thread(S.cur); }
  const qs = text != null ? [] : S.quotes.splice(0), head = q || (qs[0] ? short(qs[0].p) + ", " + qs[0].l : "");  /* F31: quoted lines ride with the message */
  if (th.title === "") th.title = head.length > 48 ? head.slice(0, 46) + "…" : head;
  if (!th.model) th.model = P.model;
  th.turns.push(Object.assign({text: q, time: now()}, qs.length ? {quotes: qs} : {}));
  S.draft = "";
  const kind = qs.length ? "quote" : kindOf(q);
  if (kind === "run" && !S.live) { renderChat(); renderSide(); return startRun(); }  /* stage V (F28): during a run, messages are answered at once */
  const turn = {typing: true, time: now()};
  th.turns.push(turn); th.st = "running"; setMood("thinking");
  renderChat(); renderSide(); scrollEnd();
  setTimeout(() => {
    delete turn.typing; answer(th, turn, q, kind);
    const fin = () => { th.st = S.live && S.live.th === th.id ? "running" : kind === "change" ? "input" : "answered"; setMood(S.live ? "working" : "done"); renderAll(); };
    if (turn.planLive) { setMood("working"); renderAll(); scrollEnd(); return runPlan(turn, fin); }
    fin(); scrollEnd();
  }, reduced() ? 50 : 900);
}
/* stage V (F27): the plan moves live, item by item, while the composer stays free. The last item waits for the user: it needs a command off the allowed list */
function runPlan(turn, done) {
  const stop = turn.plan.length - 1;
  if (reduced()) { turn.planSt = turn.plan.map((_, j) => j < stop ? "ok" : "q"); delete turn.planLive; return done(); }
  let i = 0;
  const step = () => {
    turn.planSt[i] = "ok"; i++;
    if (i < stop) turn.planSt[i] = "go"; else delete turn.planLive;
    const el = $('[data-plan="live"]');
    if (el) el.outerHTML = steps(turn.plan, turn.planSt, {live: turn.planLive, note: turn.planLive ? null : turn.note});
    if (turn.planLive) S.planT = setTimeout(step, 1500); else done();
  };
  S.planT = setTimeout(step, 1500);
}
/* ---------- /btw side chat (stage V, F29): a side question on the right with the main chat's context; the main chat does not change ---------- */
/* stage V (F38): the working indicator is the mascot, blinking slowly; three dots when the mascot is off */
const typingHtml = () => `<div class="typing" role="status" aria-label="${esc(t("thinking"))}">${P.mascot ? mascotSlot("xs") : "<i></i><i></i><i></i>"}<span>${t("thinking")}</span></div>`;
/* Markup safety: every dynamic string here (the user's question, the chat title, the canned answers) passes through esc() or md(), and md() escapes before it adds <code> and <b>, so innerHTML only ever receives escaped text. */
function openBtw(q) {
  const th = thread(S.cur), id = th ? th.id : null;
  if (!S.btw || S.btw.th !== id) S.btw = {th: id, turns: [], draft: "", prev: P.rightOff, prevM: S.mpane, prevI: S.insp};
  showInspector();
  if (q && q.trim()) btwAsk(q); else { const i = $("#btwIn"); if (i) i.focus(); }
}
function closeBtw() {
  const b = S.btw; if (!b) return;
  S.btw = null;
  if (b.prev && !P.rightOff) { P.rightOff = true; savePrefs(); layout(); }
  S.mpane = b.prevM; S.insp = b.prevI;
  renderAll();
  const i = $("#input"); if (i) i.focus();
}
function btwAsk(q) {
  const b = S.btw; if (!b || !(q || "").trim()) return;
  const a = {typing: true};
  b.turns.push({u: q.trim()}, a); b.draft = "";
  renderRight();
  setTimeout(() => { delete a.typing; a.html = btwAnswer(q, b); if (S.btw === b) renderRight(); }, reduced() ? 50 : 900);
}
function btwAnswer(q, b) {
  const s = q.toLowerCase(), th = thread(b.th);
  const k = /(geo|url|scheme|esquema|link|enlace|链接)/.test(s) ? "btwA_geo" : /(expect|actual)/.test(s) ? "btwA_ea" : "btwA_gen";
  return `<p>${md(t(k, {c: th ? title(th) : t("newChat")}))}</p>`;
}
function btwPane() {
  const b = S.btw, th = thread(b.th), who = th ? agentName(th) : t("agentName"), c = th ? title(th) : t("newChat");
  const turn = x => x.u != null
    ? `<div class="turn u"><span class="sr">${esc(t("speaker", {who: t("you")}))}</span><div class="ub"><div class="ut">${esc(x.u)}</div></div></div>`
    : `<div class="turn a"><span class="sr">${esc(t("speaker", {who}))}</span>${x.typing ? typingHtml() : x.html}</div>`;
  return `<div class="rhead btw-h"><h2 class="btw-t">${icon("chat", "s")}<span>${t("btwTitle")}</span></h2><button class="ib" data-act="btwclose" aria-label="${esc(t("btwClose"))}" data-tip="${esc(t("btwClose"))} (Esc)">${icon("x", "s")}</button></div>
    <div class="pane btw" id="btwpane"><p class="btw-ctx">${md(t("btwCtx", {c: "**" + c.replace(/\*/g, "") + "**"}))}</p>${b.turns.length ? "" : `<p class="btw-ctx">${md(t("btwEmpty"))}</p>`}
    <div class="btw-tx" id="btwTx">${b.turns.map(turn).join("")}</div>
    <div class="btw-cb cbox"><label class="sr" for="btwIn">${t("btwLabel")}</label><textarea id="btwIn" rows="2" placeholder="${esc(t("btwPh"))}">${esc(b.draft || "")}</textarea><button class="btn primary sm" data-act="btwsend" id="btwSend" ${(b.draft || "").trim() ? "" : "disabled"} aria-label="${esc(t("send"))}" data-tip="${esc(t("send"))} (↩)">${icon("send", "s")}</button></div></div>`;
}
function bindBtw() {
  const ta = $("#btwIn"), x = $("#btwTx"); if (x) x.scrollTop = x.scrollHeight;
  if (!ta) return;
  ta.addEventListener("input", () => { if (S.btw) S.btw.draft = ta.value; const s = $("#btwSend"); if (s) s.disabled = !ta.value.trim(); });
  ta.addEventListener("keydown", e => {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); e.stopPropagation(); btwAsk(ta.value); const n = $("#btwIn"); if (n) n.focus(); }
    else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); closeBtw(); }
  });
}
/* stage V (F28): the statusline progress takes you to the run card */
function goLive() {
  if (!S.live) return;
  if (S.cur !== S.live.th) openThread(S.live.th);
  const c = $('[data-run="live"]');
  if (c) c.scrollIntoView({block: "nearest", behavior: reduced() ? "auto" : "smooth"});
}
function answer(th, turn, q, kind) {
  const tok = [5200, 24000, 900];
  turn.foot = {s: 3, files: 0, tok};
  if (kind === "run") { turn.html = `<p>${md(t("runAlready"))}</p>`; return; }
  if (kind === "quote") { const z = th.turns.filter(x => x.quotes).pop().quotes[0]; turn.html = `<p>${md(t("quoteReply", {f: "`" + short(z.p) + "`", l: z.l}))}</p>`; turn.grounded = true; return; }
  if (kind === "settings") {
    const s = q.toLowerCase(), done = [];
    const th_ = THEMES.find(x => s.includes(x) || s.includes(x.replace("-", " ")) || s.includes(t("th_" + x).toLowerCase()));
    if (th_) { P.theme = th_; done.push(t("setTheme", {v: t("th_" + th_)})); }
    const L = /chin|中文|简体/.test(s) ? "zh-CN" : /espa|spanish/.test(s) ? "es" : /ingl|english/.test(s) ? "en" : /portugu/.test(s) ? "pt-BR" : null;
    if (L) { P.lang = L; done.push(t("setLang", {v: LANGS.find(l => l[0] === L)[1]})); }
    if (/(mascot|mascote|吉祥物)/.test(s)) { P.mascot = !/(off|deslig|ocult|hide|esconde|quita|apaga|关|隐藏)/.test(s); done.push(t(P.mascot ? "setMascotOn" : "setMascotOff")); }
    savePrefs(); applyPrefs();
    turn.html = `<p>${md(done.length ? t("setDone", {list: done.join("; ")}) : t("setHow"))}</p>`; turn.help = true; return;
  }
  if (kind === "kdoc") {
    const sym = (q.match(/`([\w.]+)`/) || q.match(/([A-Za-z_]\w*)\s*(\(\))?\s*\??\s*$/) || [])[1] || "";
    const name = sym.split(".").pop().replace(/\(\)$/, "");
    turn.grounded = true; turn.skills = ["kdoc-lookup"];
    if (DOCS[name]) { turn.html = `<p>${md(t("kdocReply", {n: name}))}</p>`; turn.kdoc = name; } else { turn.html = `<p>${md(t("notIdxReply"))}</p>`; turn.notidx = name || "?"; }
    return;
  }
  if (kind === "review") { turn.html = `<p>${md(t("reviewReply"))}</p>`; turn.review = !!KC.changes.t16; turn.grounded = true; return; }
  turn.html = `<p>${md(t("changeReply"))}</p>`;
  turn.plan = ["gen_p1", "gen_p2", "gen_p3"]; turn.planSt = ["go", "q", "q"]; turn.planLive = true; turn.note = "changeDemoNote";
  turn.grounded = true; turn.applied = S.rules.filter(r => r.on && [38, 40, 42].includes(r.id)).map(r => r.id);
  turn.skills = S.skills.filter(s => s.on && s.id === "kmp-expect-actual").map(s => s.id);
}
/* the transcript fades out under the header only once it has scrolled, so the first line is never faded */
document.addEventListener("scroll", e => { const tx = e.target; if (tx && tx.id === "tx") tx.classList.toggle("scrolled", tx.scrollTop > 4 && Math.abs(tx.scrollTop - (tx.dataset.pin == null ? -99 : +tx.dataset.pin)) > 2); }, true);
/* REVIEW-1 D7: a chat opens with its last turn at the top, on a turn boundary, never on a sliver of a card */
function scrollLast() {
  const tx = $("#tx"), inn = tx && tx.querySelector(".tx-in"), last = inn && [...inn.children].filter(x => x.classList.contains("turn")).pop();
  if (!last || tx.scrollHeight <= tx.clientHeight) return scrollEnd();
  const y = Math.round(last.getBoundingClientRect().top - tx.getBoundingClientRect().top + tx.scrollTop - 24), max = tx.scrollHeight - tx.clientHeight;
  if (y > max) inn.style.paddingBottom = (y - max) + "px";
  tx.dataset.pin = y; tx.scrollTo({top: y, behavior: "instant"}); tx.classList.remove("scrolled");
}
function scrollEnd() { const tx = $("#tx"); if (tx) tx.scrollTo({top: tx.scrollHeight, behavior: "instant"}); }

/* ---------- Run on both platforms (one control) ---------- */
function startRun(only) {
  if (S.live) return;
  let th = thread(S.cur);
  if (!th) { newChat(); th = thread(S.cur); th.title = t("runChatTitle"); }
  const tgt = only || (S.target !== "both" ? S.target : null);
  const plats = tgt ? [tgt] : P.onePlatform ? [P.platform === "ios" ? "ios" : "android"] : ["android", "ios"];
  const kept = !Object.values(S.chg.t16 || {}).length || Object.values(S.chg.t16).some(v => v !== "reverted");
  const run = {android: plats.includes("android") ? "ok" : "none", ios: plats.includes("ios") ? "ok" : "none", room: kept, at: now()};
  const live = {}; plats.forEach(p => (live[p] = {i: 0, p: 0, done: false}));
  const turn = {a: plats.length === 2 ? "runStarted" : "runStartedOne", run: "live", runData: run, liveState: live, time: now()};
  th.turns.push(turn); th.st = "running"; S.live = {th: th.id, turn, plats, t0: performance.now()}; setMood("working");
  renderAll(); scrollEnd();
  const speed = 4; /* replay at 4x; the card says so */
  const tick = () => {
    if (!S.live || S.live.turn !== turn) return;
    const el = (performance.now() - S.live.t0) / 1000 * speed;
    let all = true;
    plats.forEach(p => {
      const d = RUNSPEC[p].d.map(x => x == null ? 0.5 : x); let acc = 0, i = 0;
      while (i < d.length && el >= acc + d[i]) acc += d[i++];
      const L = live[p]; L.i = Math.min(i, 5); L.p = i < 5 ? (el - acc) / d[i] : 1; L.done = i >= 5; all = all && L.done;
    });
    const card = $(`[data-run="live"]`);
    if (card && !all) { card.outerHTML = runCard("live", {run, live}); }
    renderStatus();
    if (all || reduced()) { finishRun(th, turn, run); return; }
    S.timer = setTimeout(tick, 250);
  };
  if (reduced()) finishRun(th, turn, run); else S.timer = setTimeout(tick, 250);
}
function finishRun(th, turn, run) {
  delete turn.liveState; turn.reveal = true; turn.a = "runDone"; turn.checks = ["runC1", "runC2"]; turn.grounded = false;
  turn.foot = {s: 46, files: 0, tok: [4100, 36000, 800]};
  S.live = null; th.st = "done"; setMood("done");
  renderAll(); scrollEnd();
  if (S.cur !== th.id || th.turns[th.turns.length - 1] !== turn) toast(t("runDoneToast"));  /* stage V (F28): the chat moved on; say the run ended */
}
function stopRun() {
  if (!S.live) return;
  clearTimeout(S.timer);
  const th = thread(S.live.th), turn = S.live.turn;
  Object.keys(turn.liveState).forEach(p => { const L = turn.liveState[p]; if (!L.done) { turn.runData[p] = "skip"; } });
  delete turn.liveState; turn.a = "runStoppedByYou"; S.live = null; th.st = "stopped"; setMood("idle");
  renderAll();
}
function retryRun() { const th = thread(S.cur); if (th) { th.turns.push({text: t("retryMsg"), time: now()}); } startRun("android"); }
function newChat() {
  const id = "n" + Date.now();
  S.threads.unshift({id, title: "", st: "new", model: P.model, when: now(), rounds: [0, 80], turns: []});
  S.cur = id; S.view = "chat"; S.page = null; S.emptyList = false; S.q = "";
}
