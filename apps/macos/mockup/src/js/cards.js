"use strict";
/* a path on one line: the folders give way first (ellipsis), the file name last; the full path is the tooltip */
const pathHtml = p => { const i = p.lastIndexOf("/"); return `<code class="pth">${i < 0 ? "" : `<span class="pd">${esc(p.slice(0, i + 1))}</span>`}<span class="pf">${esc(p.slice(i + 1))}</span></code>`; };
/* cards: the closed catalog (RunResult, TestResult, ChangeSet, CostEnvelope, ApprovalRequest, Gradle failure) plus
   message parts. No card can be created from model output; the catalog is this file. */

/* ---------- KDoc index: parsed from the embedded files and change sets ---------- */
const DOCS = {};
function indexDocs(path, lines) {
  for (let i = 0; i < lines.length; i++) {
    if (!/^\s*\/\*\*/.test(lines[i])) continue;
    let j = i, body = [];
    while (j < lines.length && !/\*\//.test(lines[j])) body.push(lines[j++]);
    body.push(lines[j] || "");
    let k = j + 1; while (k < lines.length && /^\s*(@|$)/.test(lines[k])) k++;
    const decl = [lines[k] || ""]; let m = 0;
    while (k + m + 1 < lines.length && !/[=:{)]\s*$|\)\s*$/.test(decl.join(" ")) && m < 4) decl.push(lines[k + ++m]);
    const sig = decl.join("\n").replace(/\s*\{\s*$/, "").trim();
    const name = (sig.match(/fun\s+(?:<[^>]+>\s*)?(?:[\w.]+\.)?(\w+)\s*\(/) || sig.match(/(?:class|interface|object|val|var)\s+(\w+)/) || [])[1];
    if (!name || DOCS[name]) continue;
    const text = body.map(l => l.replace(/^\s*\/?\*+\/?\s?/, "").replace(/\*\/\s*$/, "")).join("\n");
    const params = [...text.matchAll(/@param\s+(\w+)\s+([^@]*)/g)].map(x => [x[1], x[2].replace(/\s+/g, " ").trim()]);
    const ret = (text.match(/@return\s+([^@]*)/) || [])[1];
    const desc = text.split(/\n\s*@/)[0].replace(/\s+/g, " ").trim();
    DOCS[name] = {name, sig, desc, params, ret: ret && ret.replace(/\s+/g, " ").trim(), path, line: k + 1};
  }
}
function buildDocs() {
  for (const tid in KC.changes) for (const p in KC.changes[tid]) indexDocs(p, KC.changes[tid][p].filter(r => r[0] !== "d").map(r => r[1]));
  for (const p in KC.files) if (typeof KC.files[p] === "string") indexDocs(p, KC.files[p].split("\n"));
}
/* public members of an embedded file, for "not in the index" suggestions */
function membersOf(path) {
  const s = fileText(path) || ""; return [...new Set([...s.matchAll(/^\s{4}(?:val|fun)\s+(\w+)/gm)].map(m => m[1]))];
}

/* ---------- message parts ---------- */
/* stage V (F27, F25): a plan is a plain to-do list, not a box. The mark carries the state; a word shows only when an item runs, failed or stopped */
const STEP = {ok: ["stDone", 0], go: ["stRunning", 1], fail: ["stFailed", 1], stop: ["stStopped", 1], q: ["stNotRun", 0]};
function stepMark(st) {
  if (st === "ok") return icon("check", "s");
  if (st === "fail") return icon("x", "s");
  if (st === "stop") return icon("stop", "s");
  if (st === "go") return `<svg class="i s spin" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="7.5" opacity=".25"/><path d="M12 4.5a7.5 7.5 0 0 1 0 15" stroke-width="2.4"/></svg>`;
  return `<svg class="i s" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="7.5"/></svg>`;
}
function steps(keys, states, o = {}) {
  const ss = keys.map((k, i) => (states && states[i]) || "ok"), d = ss.filter(s => s === "ok").length;
  return `<div class="plan"${o.live ? ' data-plan="live"' : ""}><p class="plan-h"><span>${t("planN", {d, n: keys.length})}</span><span class="pm" aria-hidden="true"><i style="--p:${Math.round(d / (keys.length || 1) * 100)}%"></i></span></p><ol class="steps">${keys.map((k, i) => {
    const st = ss[i], w = STEP[st] || STEP.q;
    return `<li class="${st}"><span class="sm">${stepMark(st)}</span><span class="sx">${tm(k)}${w[1] ? `<span class="r">${t(w[0])}</span>` : `<span class="sr">${t(w[0])}</span>`}</span></li>`;
  }).join("")}</ol>${o.note ? `<p class="fn">${t(o.note)}</p>` : ""}</div>`;
}
/* stage V (F28): how far a live run is, over every platform */
function pctOf(live, plats) {
  const v = plats.map(p => { const L = live && live[p]; return L ? (L.done ? 1 : (L.i + Math.min(1, L.p || 0)) / PHASES.length) : 0; });
  return Math.round(v.reduce((a, b) => a + b, 0) / (v.length || 1) * 100);
}
function grounded() {
  const v = KC.index.versions;
  return `<span class="grounded">${icon("layers")}${t("groundedIn", {k: v.kotlin, c: v["compose-multiplatform"], sha: KC.sha})}</span>`;
}
/* the "applied" line (F8): instructions (always on) and skills (loaded on demand) this turn used */
function applied(turn) {
  const rs = turn.applied || [], sk = turn.skills || [];
  if (!rs.length && !sk.length) return "";
  const names = [rs.length ? t("instrApplied", {list: rs.map(r => "#" + r).join(", ")}) : "", sk.length ? t("skillsApplied", {list: sk.join(", ")}) : ""].filter(Boolean).join(" · ");
  return `<details class="applied"><summary>${icon("chev", "s chev")}${icon("book", "s")}<span>${esc(names)}</span></summary><div class="al">
    ${rs.length ? `<h5>${t("instrH")}</h5>` + rs.map(id => { const r = S.rules.find(x => x.id === id); return `<button data-act="rule" data-id="${id}"><b>#${id}</b><span>${tm("rule_" + id)}</span><code>${esc(r ? r.scope : "")}</code></button>`; }).join("") : ""}
    ${sk.length ? `<h5>${t("skillsH")}</h5>` + sk.map(id => `<button data-act="skill" data-id="${esc(id)}"><b>${esc(id)}</b><span>${tm("sk_" + id)}</span><code>${t("skLoaded")}</code></button>`).join("") : ""}
  </div></details>`;
}

/* tool calls (F5): one compact row each (verb, target, status, duration) that expands to what the call saw */
const TOOL_IC = {read: "file", search: "search", edit: "edit", run: "term"};
const allFiles = (ns = KC.tree, out = []) => { ns.forEach(n => (n.k ? allFiles(n.k, out) : out.push(n.p))); return out; };
/* stage V (F23): activity reads as one muted line per group ("Edited 3 files", "Ran 4 commands") that opens to its calls */
const ACT_KEY = {read: "actRead", search: "actSearch", edit: "actEdit", run: "actRun"};
function toolRows(rows) {
  const groups = [];
  rows.forEach(r => { const g = groups[groups.length - 1]; if (g && g.v === r[0]) g.rows.push(r); else groups.push({v: r[0], rows: [r]}); });
  return `<div class="acts">${groups.map(g => {
    const n = g.v === "edit" ? g.rows.reduce((a, r) => a + (r[1][0] === "@" ? changeSet(r[1].slice(1)).length : 1), 0) : g.rows.length;
    const bad = g.rows.find(r => r[2] === "fail") || g.rows.find(r => r[2] === "wait");
    const st = bad ? `<span class="ts ${bad[2]}">${icon(bad[2] === "fail" ? "x" : "clock", "s")}${t("ts_" + bad[2])}</span>` : "";
    return `<details class="act"><summary>${icon(TOOL_IC[g.v] || "term", "s")}<span>${t(ACT_KEY[g.v] + (n === 1 ? "1" : "N"), {n})}</span>${st}${icon("chev", "s chev")}</summary><div class="tools">${g.rows.map(toolRow).join("")}</div></details>`;
  }).join("")}</div>`;
}
function toolRow([v, target, st, s, out]) {
    const set = target[0] === "@" ? changeSet(target.slice(1)) : null, tid = set ? target.slice(1) : null;
    const isPath = !set && v !== "run" && v !== "search";
    let label = set ? t(set.length === 1 ? "filesN1" : "filesN", {n: set.length}) : isPath ? short(target) : target, body;
    if (set) body = `<ul class="tfiles">${set.map(f => `<li><button class="lnk" data-act="open" data-path="${esc(f.p)}" data-t="${tid}" data-tip="${esc(f.p)}">${pathHtml(short(f.p))}</button>${f.add ? `<span class="dadd">+${f.add}</span>` : ""}${f.del ? `<span class="ddel">−${f.del}</span>` : ""}<small>${esc(f.set)}</small></li>`).join("")}</ul>`;
    else if (isPath) body = `<p><code>${esc(target)}</code> · ${esc(setOf(target))}</p><button class="btn sm" data-act="open" data-path="${esc(target)}">${icon("file", "s")}${t("openFile")}</button>`;
    else if (v === "search") {
      const d = DOCS[target], hits = d ? [] : allFiles().filter(p => short(p).startsWith(target));
      body = d ? `<p><code>${esc(short(d.path))}:${d.line}</code></p><pre>${esc(d.sig)}</pre>` : hits.length ? `<ul class="tfiles">${hits.map(p => `<li><button class="lnk" data-act="open" data-path="${esc(p)}" data-tip="${esc(p)}">${pathHtml(p)}</button></li>`).join("")}</ul>` : `<p>${md(t("toolNoMatch", {q: target}))}</p>`;
    } else body = `<pre>$ ${esc(target)}${out ? "\n" + esc(out.join("\n")) : ""}</pre>${st === "wait" ? `<p>${t("toolWaitHelp")}</p>` : ""}`;
    return `<details class="tool"><summary>${icon(TOOL_IC[v] || "term", "s")}<span class="tv">${t("tv_" + v)}</span><code class="tt">${esc(label)}</code><span class="ts ${st}">${icon(st === "ok" ? "check" : st === "fail" ? "x" : st === "wait" ? "clock" : "info", "s")}${t("ts_" + st)}</span><span class="td">${s != null ? src(secs(s), "srcDemoTime") : src("-", "srcNoTime")}</span>${icon("chevd", "s cd")}</summary><div class="tool-o">${body}</div></details>`;
}
function dur(s) { return s < 60 ? t("durS", {s}) : t("durMS", {m: Math.floor(s / 60), s: s % 60}); }
function foot(th, f, lead = "") {
  const m = model(th.model);
  let money;
  if (m.g === "acp") money = `<span>${icon("coin", "s")}${src(esc(t("estSub")), "srcAcp")}</span>`;
  else if (m.g === "local") money = `<span>${icon("coin", "s")}${src(esc(t("estLocal")), "srcLocal")}</span>`;
  else {
    const c = costOf(th.model, f.tok);
    money = c == null ? `<span>${icon("coin", "s")}${t("mNoPrice")}</span>` : `<span>${icon("coin", "s")}${src("<b>" + usd(c) + "</b>", "srcCost", {m: m.id, i: num(f.tok[0] / 1000, 1), c: num(f.tok[1] / 1000, 1), o: num(f.tok[2] / 1000, 1)})}</span>`;
  }
  return `<div class="foot" aria-label="${esc(t("turnFoot"))}">${lead}<span>${icon("clock", "s")}${src(dur(f.s), "srcDemoTime")}</span><span>${icon("file", "s")}${f.files ? t(f.files === 1 ? "filesN1" : "filesN", {n: f.files}) : t("filesN0")}</span>${money}</div>`;
}

/* ---------- ApprovalRequest ---------- */
function approvalCard(id) {
  const a = S.aps[id], m = model(a.agent || "Sonnet 5.5");
  const touches = `<ul>${a.touches.map(k => `<li>${tm(k)}</li>`).join("")}</ul>`;
  const dl = `<dl><dt>${t("apCmd")}</dt><dd><code class="cmd">${esc(a.cmd)}</code></dd><dt>${t("apCwd")}</dt><dd><code>${esc(a.cwd)}</code> ${t("apRepoRoot")}</dd><dt>${t("apTouches")}</dt><dd>${touches}</dd></dl>`;
  if (a.state === "pending") {
    const left = a.agent ? Math.max(0, Math.ceil((a.deadline - Date.now()) / 1000)) : null;
    return `<section class="card ap" id="ap-${id}" data-ap="${id}" tabindex="-1" aria-label="${esc(t("apTitle"))}">
      <div class="card-h">${icon("shield")}<b>${t("apTitle")}</b><span class="end">${a.agent ? `<span class="count" data-count="${id}">${t("apLeft", {s: left})}</span>` : ""}</span></div>
      <div class="card-b">${dl}
        <p class="scope">${md(t("apScope", {p: a.pattern, repo: a.cwd}))}</p>
        ${a.agent ? `<p class="scope">${md(t("apTimeout", {agent: a.agent, s: m.hook}))}</p>` : `<p class="scope">${t("apNoTimeout")}</p>`}
        <div class="actions"><button class="btn" data-act="ap" data-id="${id}" data-v="deny">${t("deny")} <kbd>N</kbd></button><button class="btn primary" data-act="ap" data-id="${id}" data-v="once">${t("allowOnce")} <kbd>Y</kbd></button><button class="btn" data-act="ap" data-id="${id}" data-v="always">${t("allowAlways")}</button></div>
      </div></section>`;
  }
  const V = {rule: ["allow", "check", t("apByRule", {p: a.rule})], once: ["allow", "check", t("apAllowedOnce")], always: ["allow", "check", t("apAllowedAlways", {p: a.pattern})],
    deny: ["deny", "x", t("apDenied")], timeout: ["deny", "x", t("apTimedOut")]}[a.state];
  return `<section class="card ap resolved" id="ap-${id}"><div class="card-h"><span class="verdict ${V[0]}">${icon(V[1])}${md(V[2])}</span>
    ${a.state === "rule" || a.state === "always" ? `<span class="end"><button class="btn ghost sm" data-act="settings" data-sec="approvals">${t("manageAllow")}</button></span>` : ""}</div>
    <div class="card-b">${dl}${a.state === "timeout" ? `<p class="scope">${md(t("apTimedOutNote", {agent: a.agent, s: m.hook}))}</p>` : ""}</div></section>`;
}

/* ---------- TestResult ---------- */
function testsCard(names) {
  return `<section class="card"><div class="card-h">${icon("flask")}<b>${t("testsTitle", {n: names.length})}</b><span class="end"><span class="st ok">${icon("check", "s")}${t("passed")}</span></span></div>
    <div class="card-b"><code>./gradlew :app:shared:jvmTest</code><ul class="checks">${names.map(n => `<li>${icon("check", "s")}<code>${esc(n)}</code></li>`).join("")}</ul></div></section>`;
}

/* ---------- device screen (the KotlinConf app, drawn) ---------- */
function devScreen(plat, o = {}) {
  const day = SCHED[o.day || 0];
  const fav = !!o.fav;
  const slots = day.slots.map(([time, talks]) => {
    const list = fav ? talks.filter(x => x[2]) : talks;
    if (!list.length) return "";
    return `<div class="slot">${time}</div>` + list.map(([title, room, f], i) => `<div class="tc"><div class="t1"><span>${esc(title)}</span>${star(f)}</div><div class="t3"><span class="room${o.room ? " link" : ""}${o.room && o.hl && i === 0 && time === "10:15" ? " hl" : ""}" style="${o.room ? "" : "color:#3a3a3a;text-decoration:none;font-weight:600"}">${esc(room)}</span><span>${time}</span></div></div>`).join("");
  }).join("");
  const body = slots || `<div class="empty">No favorites on this day</div>`;
  return `<div class="dev ${plat}"><div class="sb"><span>9:41</span><span>100%</span></div>
    <div class="hdr"><b>Schedule</b><span class="sub">${fav ? "Favorites" : "All"}</span></div>
    <div class="days">${SCHED.map((d, i) => `<span class="${i === (o.day || 0) ? "on" : ""}">${d.chip}</span>`).join("")}</div>
    <div class="list">${body}</div>
    <div class="nav"><span>${"<i></i>"}Info</span><span class="on"><i></i>Schedule</span><span><i></i>Speakers</span><span><i></i>Map</span></div></div>`;
}
const star = f => `<svg viewBox="0 0 24 24" width="16" height="16" aria-label="${f ? "favorite" : "not favorite"}"><path d="M12 3.5l2.6 5.5 6 .7-4.4 4.1 1.2 5.9L12 16.8 6.6 19.7l1.2-5.9L3.4 9.7l6-.7z" fill="${f ? "#7F52FF" : "none"}" stroke="#7F52FF" stroke-width="1.6" stroke-linejoin="round"/></svg>`;
/* a scaled screen inside a fixed box: design size w x h, drawn at width W */
function scaled(plat, devId, W, o) {
  const d = devOf(plat, devId), s = W / d.w;
  return `<div style="width:${d.w}px;height:${d.h}px;transform:scale(${s});transform-origin:0 0">${devScreen(plat, o)}</div>`;
}

/* ---------- RunResult ---------- */
function phaseTime(plat, i) {
  const v = RUNSPEC[plat].d[i];
  if (v == null) return src("&lt; " + esc(t("unitS", {n: num(1, 0)})), "srcUnmeasured");
  if (plat === "ios") return src(secs(v) + "*", "srcIos");
  return src(secs(v), RUNSPEC.android.src[i]);
}
function platRow(plat, state, o = {}) {
  const spec = RUNSPEC[plat], d = devOf(plat, S.dev[plat]);
  const name = plat === "ios" ? "iOS" : "Android";
  const live = o.live;
  const ph = PHASES.map((p, i) => {
    let st = "ok";
    if (state === "fail") st = i < OOM.after ? "ok" : i === OOM.after ? "fail" : "q";
    if (state === "skip") st = "q";
    if (live) st = i < live.i ? "ok" : i === live.i ? (live.fail ? "fail" : "go") : "q";
    const tm_ = st === "q" ? "-" : st === "fail" ? src(secs(OOM.at), "srcOom") : st === "go" ? t("stRunning") : phaseTime(plat, i);
    return `<li class="${st}"><span title="${esc(t("ph_" + p))}">${t("ph_" + p)}</span><b>${tm_}</b></li>`;
  }).join("");
  const bar = PHASES.map((p, i) => {
    let st = "ok";
    if (state === "fail") st = i < OOM.after ? "ok" : i === OOM.after ? "fail" : "q";
    if (state === "skip") st = "q";
    if (live) st = i < live.i ? "ok" : i === live.i ? (live.fail ? "fail" : "go") : "q";
    const w = Math.max(0.4, spec.d[i] == null ? 0.4 : spec.d[i]);
    return `<i class="${st}" style="flex:${w} 1 0${st === "go" ? `;--p:${Math.round((live.p || 0) * 100)}%` : ""}"></i>`;
  }).join("");
  const stChip = live && !live.done ? `<span class="st go">${icon("clock", "s")}${t("rGo")}</span>` : state === "ok" ? `<span class="st ok">${icon("check", "s")}${t("rOk")}</span>` : state === "fail" ? `<span class="st fail">${icon("x", "s")}${t("rFail")}</span>` : `<span class="st skip">${t("rSkip")}</span>`;
  const done = !live || live.done;
  /* stage V (F28): a running card stays compact; the screenshot slot appears when the platform is done */
  const shot = !done ? "" : state === "ok"
    ? `<div class="shot${o.reveal ? " reveal" : ""}"><div class="scr" role="img" aria-label="${esc(t("shotOf", {d: d.name}))}">${scaled(plat, d.id, 124, {room: o.room, hl: o.room})}</div></div>`
    : `<div class="shot"><div class="wait">${state === "fail" && done ? t("noShot") : state === "skip" ? t("rSkip") : t("waitShot")}</div></div>`;
  const total = plat === "android"
    ? `<p class="tot">${t("total")} <b>${src(t("about1213"), "fnAndroid")}</b></p><p class="fn">${t("fnAndroid")}</p>`
    : `<p class="tot">${t("total")} <b>${src(t("aboutS", {s: num(spec.d.reduce((a, b) => a + b, 0), 0)}) + "*", "srcIos")}</b></p><p class="fn">* ${t("iosEst")}</p>`;
  const err = state === "fail" && done ? `<details class="firsterr"><summary>${t("firstError")}: <code>${esc(OOM.file)}:${OOM.line}</code></summary><pre>${OOM.log.map(esc).join("\n")}</pre></details>` : "";
  return `<div class="plat${shot ? "" : " noshot"}" data-plat="${plat}">${shot}<div><div class="plat-h"><b>${name}</b><span class="meta">${esc(d.name)}${plat === "android" ? " · " + esc(d.serial) : ""}</span>${stChip}</div>
    <div class="pbar" aria-hidden="true">${bar}</div><ol class="phases" aria-label="${esc(t("phasesOf", {p: name}))}">${ph}</ol>${done && state !== "skip" ? total : ""}${err}</div></div>`;
}
function runCard(id, o = {}) {
  const r = o.run || RUNS[id];
  const plats = ["android", "ios"].filter(p => r[p] !== "none");
  const title = plats.length === 2 ? t("runBothTitle") : t("runOneTitle", {p: plats[0] === "ios" ? "iOS" : "Android"});
  const going = o.live && plats.some(p => o.live[p] && !o.live[p].done);
  if (!going) {
    /* stage V (F25): a finished run is one quiet line that opens to its phases; only its screenshots stay as cards, since you can open them */
    const fail = plats.some(p => r[p] === "fail"), ran = plats.length === 2 ? t("ranBoth") : t("ranOne", {p: plats[0] === "ios" ? "iOS" : "Android"});
    const st = fail ? `<span class="ts fail">${icon("x", "s")}${t("rFail")}</span>` : `<span class="ts ok">${icon("check", "s")}${t("rOk")}</span>`;
    const shots = plats.filter(p => r[p] === "ok").map(p => { const d = devOf(p, S.dev[p]);
      return `<button class="shotc${o.reveal ? " reveal" : ""}" data-act="shotopen" aria-label="${esc(t("shotOf", {d: d.name}) + ". " + t("openDevice"))}" data-tip="${esc(t("openDevice"))}"><span class="shot"><span class="scr" role="img" aria-label="${esc(t("shotOf", {d: d.name}))}">${scaled(p, d.id, 72, {room: r.room, hl: r.room})}</span></span><span class="shotn">${esc(d.name)}</span></button>`; }).join("");
    return `<div class="runl" data-run="${id}"><details class="act"><summary>${icon("phone", "s")}<span>${ran}${r.at ? " · " + t("atTime", {t: r.at}) : ""}</span>${st}${icon("chev", "s chev")}</summary><div class="runcard runcard-b">${plats.map(p => platRow(p, r[p], {room: r.room})).join("")}</div></details>${shots ? `<div class="shots">${shots}</div>` : ""}</div>`;
  }
  return `<section class="card runcard" data-run="${id}"><div class="card-h">${icon("phone")}<b>${title}</b><span class="pct">${pctOf(o.live, plats)}%</span><span class="meta">${r.at ? t("atTime", {t: r.at}) : ""}</span><span class="end"><span class="meta">${t("demoReplay")}</span></span></div>
    ${plats.map(p => platRow(p, r[p], {room: r.room, live: o.live && o.live[p], reveal: o.reveal})).join("")}</section>`;
}
/* Gradle failure card: named cause, evidence lines, file:line, Retry */
function failCard() {
  return `<section class="card fail-c"><div class="card-h">${icon("alert")}<b>${t("causeOOM")}</b><span class="end"><span class="meta">Android · ${t("ph_build")}</span></span></div>
    <div class="card-b"><p>${tm("causeOOMHelp")}</p><pre>${OOM.log.map(esc).join("\n")}</pre>
    <p class="fix">${md(t("causeFix", {f: OOM.file + ":" + OOM.line}))}</p>
    <div class="actions"><button class="btn primary" data-act="retry">${icon("refresh", "s")}${t("retry")}</button><button class="btn" data-act="open" data-path="${OOM.file}" data-line="${OOM.line}">${icon("code", "s")}${t("openAt", {f: OOM.file + ":" + OOM.line})}</button></div></div></section>`;
}

/* ---------- ChangeSet ---------- */
function fileState(tid, p) { return (S.chg[tid] || {})[p] || null; }
function eaBlock(tid) {
  const pair = Object.entries(KC.index.pairs).find(([, v]) => KC.changes[tid] && KC.changes[tid][v.expect]);
  if (!pair) return "";
  const [name, v] = pair;
  const lineOf = (p, re) => { const rows = (KC.changes[tid][p] || []).filter(r => r[0] !== "d"); const i = rows.findIndex(r => re.test(r[1])); return i < 0 ? "" : ":" + (i + 1); };
  const rows = [`<span>expect</span><code>${esc(short(v.expect))}${lineOf(v.expect, new RegExp("expect fun " + name))} · ${esc(setOf(v.expect))}</code>`]
    .concat(v.actual.map(a => `<span>actual</span><code>${esc(short(a))}${lineOf(a, new RegExp("actual fun " + name))} · ${esc(setOf(a))}</code>`));
  return `<div class="ea"><b>${md(t("eaTitle", {name}))}</b><div class="pair">${rows.join("")}</div><span>${md(t("eaMember", {m: "openRoom", n: v.actual.length}))}</span></div>`;
}
function changeCard(tid) {
  const files = changeSet(tid), A = files.reduce((a, f) => a + f.add, 0), D = files.reduce((a, f) => a + f.del, 0);
  const sets = SET_ORDER.filter(s => files.some(f => f.set === s));
  const stLabel = s => s === "kept" ? t("kept") : s === "reverted" ? t("reverted") : t("pending");
  const group = s => {
    const fs = files.filter(f => f.set === s);
    return `<div class="set" data-set="${s}"><div class="set-h"><b>${s === "build" ? t("buildFiles") : s}</b><span class="meta">${t(fs.length === 1 ? "filesN1" : "filesN", {n: fs.length})}</span><span class="plus">+${fs.reduce((a, f) => a + f.add, 0)}</span>${fs.some(f => f.del) ? `<span class="minus">−${fs.reduce((a, f) => a + f.del, 0)}</span>` : ""}
      <span class="end"><button class="btn sm" data-act="keepset" data-t="${tid}" data-set="${s}">${t("keepSet")}</button><button class="btn sm ghost" data-act="revertset" data-t="${tid}" data-set="${s}">${t("revertSet")}</button></span></div>
      ${fs.map(f => { const st = fileState(tid, f.p); return `<div class="frow ${st || ""}"><button class="fp" data-act="open" data-path="${esc(f.p)}" data-t="${tid}" title="${esc(f.p)}">${icon("file", "s")}<span>${esc(short(f.p))}</span>${f.isNew ? `<i class="tag">${t("newFile")}</i>` : ""}</button>
        <span class="end">${f.add ? `<span class="plus">+${f.add}</span>` : ""}${f.del ? `<span class="minus">−${f.del}</span>` : ""}<span class="state">${stLabel(st)}</span><button class="btn sm" data-act="keep" data-t="${tid}" data-path="${esc(f.p)}" ${st === "kept" ? "disabled" : ""}>${t("keep")}</button><button class="btn sm ghost" data-act="revert" data-t="${tid}" data-path="${esc(f.p)}" ${st === "reverted" ? "disabled" : ""}>${t("revert")}</button></span>
        ${f.build ? `<p class="bwarn">${icon("alert", "s")}<span>${md(t("buildWarn"))}</span></p>` : ""}
        ${P.codeInChat ? inlineDiff(f) : ""}</div>`; }).join("")}
      ${s === "commonMain" ? eaBlock(tid) : ""}</div>`;
  };
  const swift = tid === "t16" ? `<div class="swift"><h4>${icon("phone", "s")}${t("swiftApi")}</h4><pre>${SWIFT16.map(l => l.startsWith("+") ? `<span class="a">${esc(l)}</span>` : esc(l)).join("\n")}</pre><p class="fn">${t("swiftNote")}</p></div>` : "";
  return `<section class="card chg" data-chg="${tid}"><div class="card-h chg-h">${icon("layers")}<b>${t(files.length === 1 ? "changedN1" : "changedN", {n: files.length})}</b><span class="plus">+${A}</span>${D ? `<span class="minus">−${D}</span>` : ""}
      <span class="meta">${src(t("idxEA", {e: KC.index.expectActual, a: KC.index.actuals}), "srcIdx", {sha: KC.sha})}</span>
      <span class="end"><button class="btn sm danger" data-act="undoall" data-t="${tid}">${icon("undo", "s")}${t("undoAll")}</button><button class="btn sm" data-act="keepall" data-t="${tid}">${t("keepAll")}</button><button class="btn sm primary" data-act="review" data-t="${tid}">${icon("eye", "s")}${t("review")}</button></span></div>
    ${sets.map(group).join("")}${swift}</section>`;
}
function inlineDiff(f) {
  const rows = f.rows.map((r, i) => [r, i]).filter(([r]) => r[0] !== "c").slice(0, 10);
  return `<div class="inline-diff" style="grid-column:1/-1;margin:6px 0 0">${rows.map(([r]) => `<div class="${r[0]}">${r[0] === "a" ? "+" : "−"} ${esc(r[1])}</div>`).join("")}</div>`;
}

/* ---------- KDoc answer and "not in the index" ---------- */
function kdocCard(name) {
  const d = DOCS[name];
  if (!d) return notIdxCard(name);
  return `<section class="card"><div class="card-h">${icon("book")}<b><code>${esc(d.name)}</code></b><span class="end"><button class="btn sm" data-act="open" data-path="${esc(d.path)}" data-line="${d.line}">${icon("code", "s")}${t("openAt", {f: short(d.path) + ":" + d.line})}</button></span></div>
    <div class="kdoc"><div class="sig">${esc(d.sig)}</div><p>${esc(d.desc)}</p>
    ${d.params.length || d.ret ? `<dl>${d.params.map(([n, x]) => `<dt>${t("params")} <code>${esc(n)}</code></dt><dd>${esc(x)}</dd>`).join("")}${d.ret ? `<dt>${t("returns")}</dt><dd>${esc(d.ret)}</dd>` : ""}</dl>` : ""}
    <p class="where">${t("kdocFrom", {f: short(d.path), set: setOf(d.path), sha: KC.sha})}</p></div></section>`;
}
function notIdxCard(name) {
  const sugg = membersOf(PATHS.svm).slice(0, 6);
  return `<section class="card notidx"><div class="card-h">${icon("info")}<b>${md(t("notIdxTitle", {n: name}))}</b></div>
    <div class="card-b"><p>${md(t("notIdxBody", {sha: KC.sha}))}</p><div class="chips">${sugg.map(s => `<button class="chip" data-act="ask" data-q="${esc(t("askWhat", {n: s}))}"><code>${esc(s)}</code></button>`).join("")}</div></div></section>`;
}
