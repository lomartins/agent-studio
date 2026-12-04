/* stage V (F31): Changes as a pull request review. The Changes tab opens wide beside the chat with this chat's
   changed files, then a diff per file (unified, or split) with old and new line numbers; each file folds and has
   a Viewed box. A click on a line number takes that line, Shift-click takes a range, and the comment goes into the
   composer as a quoted reference; text marked in a diff can be quoted the same way, so the agent answers about it. */
S.rev = {fold: {}, viewed: {}, exp: {}, sel: null, wide: false};
S.quotes = [];
const REV_CTX = 3;
const revLang = p => /\.toml$/.test(p) ? "toml" : /\.properties$/.test(p) ? "properties" : "kotlin";
const revWide = () => S.rev.wide && S.rtab === "changes" && !S.code.cur && insMode() && innerWidth >= 720 && !railMode() && !$("#app").classList.contains("drawer");
const revKey = f => f.tid + ":" + f.p;
const revMark = k => k === "a" ? "+" : k === "d" ? "−" : "";
function revFiles() {
  const out = [], seen = {};
  changeSets().filter(c => c.th.id === S.cur).forEach(c => changeSet(c.tid).forEach(f => { if (!seen[f.p]) { seen[f.p] = 1; out.push(Object.assign({tid: c.tid}, f)); } }));
  return out;
}
function revRows(f) { let o = 0, n = 0; return f.rows.map(([k, c], i) => ({i, k, c, o: k === "a" ? "" : ++o, n: k === "d" ? "" : ++n})); }
/* three lines of context around each change; a longer unchanged run folds into one row that expands */
function revHunks(f, rows) {
  const near = rows.map((r, i) => rows.slice(Math.max(0, i - REV_CTX), i + REV_CTX + 1).some(x => x.k !== "c")), out = [];
  for (let i = 0; i < rows.length;) {
    if (near[i]) { out.push(rows[i++]); continue; }
    let j = i; while (j < rows.length && !near[j]) j++;
    const key = revKey(f) + "@" + i;
    if (S.rev.exp[key] || j - i < 2) out.push(...rows.slice(i, j)); else out.push({gap: j - i, key});
    i = j;
  }
  return out;
}
function revPairs(list) {
  const out = [];
  for (let k = 0; k < list.length;) {
    const r = list[k];
    if (r.gap || r.k === "c") { out.push([r, r]); k++; continue; }
    const d = [], a = [];
    while (k < list.length && list[k].k === "d") d.push(list[k++]);
    while (k < list.length && list[k].k === "a") a.push(list[k++]);
    for (let m = 0; m < Math.max(d.length, a.length); m++) out.push([d[m] || null, a[m] || null]);
  }
  return out;
}
const revOn = (f, i) => { const s = S.rev.sel; return !!s && s.k === revKey(f) && i >= Math.min(s.a, s.b) && i <= Math.max(s.a, s.b); };
function revLines(f, a, b) {
  const rows = revRows(f).slice(Math.min(a, b), Math.max(a, b) + 1), x = rows[0].n || rows[0].o, y = rows[rows.length - 1].n || rows[rows.length - 1].o;
  return x === y ? t("revL1", {a: x}) : t("revLN", {a: x, b: y});
}
const revSr = k => k === "c" ? "" : `<span class="sr">${t(k === "a" ? "revAdded" : "revRemoved")}</span>`;
const revGapRow = g => `<button class="rgap" data-rv="exp" data-k="${esc(g.key)}">${icon("dots", "s")}<span>${t("revGap", {n: g.gap})}</span></button>`;
function revUni(f, r, lang, first) {
  return `<div class="rl${r.k === "c" ? "" : " " + r.k}${revOn(f, r.i) ? " on" : ""}" data-i="${r.i}"><button class="rg" data-rv="sel" data-i="${r.i}" tabindex="${first ? 0 : -1}" aria-label="${esc(t("revLine", {n: r.n || r.o}))}"><span>${r.o}</span><span>${r.n}</span></button><span class="rm" aria-hidden="true">${revMark(r.k)}</span><span class="rc">${revSr(r.k)}${hl(r.c, lang) || " "}</span></div>`;
}
function revHalf(f, r, side, lang, first) {
  if (!r) return `<div class="h x"></div>`;
  const n = side === "o" ? r.o : r.n;
  return `<div class="h${r.k === "c" ? "" : " " + r.k}${revOn(f, r.i) ? " on" : ""}" data-i="${r.i}"><button class="rg" data-rv="sel" data-i="${r.i}" tabindex="${first ? 0 : -1}" aria-label="${esc(t("revLine", {n}))}"><span>${n}</span></button><span class="rm" aria-hidden="true">${revMark(r.k)}</span><span class="rc">${revSr(r.k)}${hl(r.c, lang) || " "}</span></div>`;
}
function revBox(f) {
  const s = S.rev.sel;
  return `<div class="rcom"><label for="revTa">${esc(t("revCommentOn", {f: short(f.p), l: revLines(f, s.a, s.b)}))}</label><textarea id="revTa" rows="3" placeholder="${esc(t("revCommentPh"))}">${esc(s.note || "")}</textarea>
    <div class="rcom-a"><button class="btn sm" data-rv="cancel">${t("cancel")}</button><button class="btn sm primary" data-rv="add">${icon("chat", "s")}${t("revAddChat")}</button></div></div>`;
}
const revPath = p => { const i = p.lastIndexOf("/"); return `<span class="rpath" data-tip="${esc(p)}">${i > 0 ? `<span class="rdir">${esc(p.slice(0, i + 1))}</span>` : ""}<b>${esc(short(p))}</b></span>`; };
function revFile(f, idx, split) {
  const key = revKey(f), viewed = !!S.rev.viewed[key], folded = key in S.rev.fold ? S.rev.fold[key] : viewed, st = fileState(f.tid, f.p), lang = revLang(f.p);
  let body = "";
  if (!folded) {
    const list = revHunks(f, revRows(f)), end = S.rev.sel && S.rev.sel.k === key ? Math.max(S.rev.sel.a, S.rev.sel.b) : -1;
    let first = true;
    body = split
      ? revPairs(list).map(([l, r]) => { if (l && l.gap) return revGapRow(l); const h = `<div class="rl2">${revHalf(f, l, "o", lang, first && !!l)}${revHalf(f, r, "n", lang, first && !l)}</div>`; first = false; return h + ((l && l.i === end) || (r && r.i === end) ? revBox(f) : ""); }).join("")
      : list.map(r => { if (r.gap) return revGapRow(r); const h = revUni(f, r, lang, first); first = false; return h + (r.i === end ? revBox(f) : ""); }).join("");
  }
  return `<section class="rfile${viewed ? " viewed" : ""}" id="rf-${idx}" data-k="${esc(key)}">
    <div class="rfile-h"><button class="rfold" data-rv="fold" data-k="${esc(key)}" aria-expanded="${!folded}" aria-label="${esc(t(folded ? "revShow" : "revHide", {f: short(f.p)}))}">${icon(folded ? "chev" : "chevd", "s")}</button>${revPath(f.p)}
      <span class="rnum">${f.add ? `<span class="plus">+${f.add}</span>` : ""}${f.del ? `<span class="minus">−${f.del}</span>` : ""}</span>${st && st !== "pending" ? `<span class="rst">${t(st)}</span>` : ""}
      <button class="ib" data-act="open" data-path="${esc(f.p)}" data-t="${f.tid}" aria-label="${esc(t("openDiff", {f: f.p}))}" data-tip="${esc(t("revOpenFile"))}">${icon("file", "s")}</button>
      <label class="rview"><input type="checkbox" data-rv="viewed" data-k="${esc(key)}"${viewed ? " checked" : ""}><span>${t("revViewed")}</span></label></div>
    ${f.build && !folded ? `<p class="rwarn">${icon("alert", "s")}<span>${md(t("buildWarn"))}</span></p>` : ""}
    ${folded ? "" : `<div class="rdiff ${split ? "rd-split" : "rd-uni"}" data-k="${esc(key)}">${body}</div>`}</section>`;
}
function reviewPane() {
  const fs = revFiles();
  if (!fs.length) return `<div class="empty-s">${icon("swap")}<b>${t("chgNone")}</b><p>${t("chgNoneHelp")}</p></div>`;
  const A = fs.reduce((a, f) => a + f.add, 0), D = fs.reduce((a, f) => a + f.del, 0), nv = fs.filter(f => S.rev.viewed[revKey(f)]).length;
  const wide = revWide(), split = !!P.diffSplit && wide, tid = fs[0].tid;
  return `<div class="rev" id="rev">
    <div class="rev-top"><div class="rev-sum"><b>${t("revFiles", {n: fs.length})}</b>${A ? `<span class="plus">+${A}</span>` : ""}${D ? `<span class="minus">−${D}</span>` : ""}</div><span class="meta" id="revCount" aria-live="polite">${t("revViewedN", {v: nv, n: fs.length})}</span><span class="grow"></span>
      ${wide ? `<div class="seg" role="radiogroup" aria-label="${esc(t("revLayout"))}"><button role="radio" aria-checked="${!split}" data-rv="mode" data-v="uni">${t("revUnified")}</button><button role="radio" aria-checked="${split}" data-rv="mode" data-v="split">${t("revSplit")}</button></div>` : ""}
      ${innerWidth >= 720 && !railMode() ? `<button class="ib" data-rv="wide" aria-pressed="${wide}" aria-label="${esc(t(wide ? "revNarrow" : "revWiden"))}" data-tip="${esc(t(wide ? "revNarrow" : "revWiden"))}">${icon(wide ? "narrow" : "widen", "s")}</button>` : ""}
      <button class="btn sm ghost" data-act="undoall" data-t="${tid}">${t("undoAll")}</button><button class="btn sm" data-act="keepall" data-t="${tid}">${t("keepAll")}</button></div>
    <ul class="rev-list" aria-label="${esc(t("revFilesLbl"))}">${fs.map((f, i) => { const v = !!S.rev.viewed[revKey(f)]; return `<li><button data-rv="go" data-i="${i}"${v ? ' class="seen"' : ""}>${icon(v ? "check" : "file", "s")}${revPath(f.p)}<span class="plus">${f.add ? "+" + f.add : ""}</span><span class="minus">${f.del ? "−" + f.del : ""}</span></button></li>`; }).join("")}</ul>
    <p class="rev-help">${t("revHelp")}</p>
    ${fs.map((f, i) => revFile(f, i, split)).join("")}</div>`;
}
function revRender(focus) {
  const p = $("#rpane");
  if (!p || S.rtab !== "changes") return renderRight();
  // Safe: every diff line goes through hl() (identifiers only, the rest esc()), paths and labels through esc(); numbers and ids are internal.
  const top = p.scrollTop; p.innerHTML = reviewPane(); p.scrollTop = top; bindRev();
  if (focus) { const f = p.querySelector(focus); if (f) f.focus({preventScroll: true}); }
}
function bindRev() {
  const ta = $("#revTa"); if (!ta) return;
  ta.addEventListener("input", () => { if (S.rev.sel) S.rev.sel.note = ta.value; });
  ta.addEventListener("keydown", e => {
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); S.rev.sel = null; revRender(); }
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) { e.preventDefault(); revAdd(); }
  });
}
function revSelect(b, shift) {
  const k = b.closest(".rdiff").dataset.k, i = +b.dataset.i, s = S.rev.sel;
  S.rev.sel = shift && s && s.k === k ? {k, a: s.a, b: i, note: s.note} : {k, a: i, b: i, note: ""};
  revRender(); const ta = $("#revTa"); if (ta) ta.focus();
}
function revQuote(q) { S.quotes.push(q); refreshComposer(); const i = $("#input"); if (i) i.focus(); }
function revAdd() {
  const s = S.rev.sel, f = s && revFiles().find(x => revKey(x) === s.k); if (!f) return;
  const rows = revRows(f).slice(Math.min(s.a, s.b), Math.max(s.a, s.b) + 1), ta = $("#revTa");
  const q = {p: f.p, l: revLines(f, s.a, s.b), code: rows.map(r => (r.k === "a" ? "+ " : r.k === "d" ? "− " : "  ") + r.c), note: ta ? ta.value.trim() : ""};
  S.rev.sel = null; revRender(); revQuote(q);
}
/* marked text: a small button under the selection quotes it */
function revSelPop() {
  $$("#revq").forEach(x => x.remove());
  const s = getSelection(); if (!s || s.isCollapsed || !s.rangeCount || !s.toString().trim()) return;
  const n = s.anchorNode, a = n && (n.nodeType === 1 ? n : n.parentElement);
  if (!a || !a.closest(".rdiff")) return;
  const r = s.getRangeAt(0).getBoundingClientRect(), b = document.createElement("button");
  b.id = "revq"; b.className = "btn sm qpop"; b.dataset.rv = "quote"; b.innerHTML = `${icon("chat", "s")}<span>${esc(t("revQuote"))}</span>`;
  b.style.left = Math.max(8, Math.min(innerWidth - 200, r.left)) + "px"; b.style.top = Math.min(innerHeight - 48, r.bottom + 8) + "px";
  b.addEventListener("mousedown", e => e.preventDefault());
  document.body.append(b);
}
function revQuoteSel() {
  const s = getSelection(), el = n => n && (n.nodeType === 1 ? n : n.parentElement), a = el(s.anchorNode), z = el(s.focusNode), d = a && a.closest(".rdiff");
  $$("#revq").forEach(x => x.remove());
  if (!d) return;
  const f = revFiles().find(x => revKey(x) === d.dataset.k), ri = x => { const r = x && x.closest("[data-i]"); return r ? +r.dataset.i : null; };
  let i1 = ri(a), i2 = ri(z); if (i1 == null) i1 = i2; if (i2 == null) i2 = i1;
  if (!f || i1 == null) return;
  const text = s.toString().replace(/\n+$/, ""); s.removeAllRanges();
  revQuote({p: f.p, l: revLines(f, i1, i2), code: text.split("\n"), note: ""});
}
function quotesHtml() {
  if (!S.quotes.length) return "";
  return `<ul class="quotes" aria-label="${esc(t("quotesLbl"))}">${S.quotes.map((q, i) => `<li class="quote">${icon("file", "s")}<span class="qf"><b>${esc(short(q.p))}</b> ${esc(q.l)}</span><span class="qt">${esc(q.note || (q.code.find(x => x.trim()) || "").trim())}</span><button class="ib" data-rv="unquote" data-i="${i}" aria-label="${esc(t("quoteRemove"))}" data-tip="${esc(t("quoteRemove"))}">${icon("x", "s")}</button></li>`).join("")}</ul>`;
}
const quoteBlock = q => `<figure class="uq"><figcaption>${icon("file", "s")}<b>${esc(short(q.p))}</b><span>${esc(q.l)}</span></figcaption><pre>${esc(q.code.slice(0, 6).join("\n"))}${q.code.length > 6 ? "\n…" : ""}</pre>${q.note ? `<p>${esc(q.note)}</p>` : ""}</figure>`;
document.addEventListener("click", e => {
  const b = e.target.closest && e.target.closest("[data-rv]"); if (!b || b.matches("input")) return;
  const a = b.dataset.rv;
  if (a === "sel") return revSelect(b, e.shiftKey);
  if (a === "wide") { S.rev.wide = !S.rev.wide; renderAll(); const w = $("[data-rv=wide]"); if (w) w.focus(); return; }
  if (a === "go") { const s = $("#rf-" + b.dataset.i); if (s) { s.scrollIntoView({block: "start"}); const f = s.querySelector(".rfold"); if (f) f.focus({preventScroll: true}); } return; }
  if (a === "fold") { const k = b.dataset.k; S.rev.fold[k] = b.getAttribute("aria-expanded") === "true"; return revRender(`.rfold[data-k="${CSS.escape(k)}"]`); }
  if (a === "exp") { S.rev.exp[b.dataset.k] = true; return revRender(); }
  if (a === "mode") { P.diffSplit = b.dataset.v === "split"; savePrefs(); return revRender(`[data-rv=mode][data-v=${b.dataset.v}]`); }
  if (a === "cancel") { S.rev.sel = null; return revRender(); }
  if (a === "add") return revAdd();
  if (a === "quote") return revQuoteSel();
  if (a === "unquote") { S.quotes.splice(+b.dataset.i, 1); refreshComposer(); const i = $("#input"); if (i) i.focus(); }
});
document.addEventListener("change", e => {
  const c = e.target; if (!c.matches || !c.matches("input[data-rv=viewed]")) return;
  const k = c.dataset.k; S.rev.viewed[k] = c.checked; delete S.rev.fold[k];
  revRender(`input[data-rv=viewed][data-k="${CSS.escape(k)}"]`);
});
document.addEventListener("keydown", e => {
  const g = e.target.closest && e.target.closest(".rdiff .rg"); if (!g) return;
  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    e.preventDefault();
    const side = x => { const h = x.closest(".h"); return h ? (h.previousElementSibling ? 1 : 0) : 0; };
    const all = [...g.closest(".rdiff").querySelectorAll(".rg")].filter(x => side(x) === side(g)), n = all[all.indexOf(g) + (e.key === "ArrowDown" ? 1 : -1)];
    if (n) { all.forEach(x => { x.tabIndex = -1; }); n.tabIndex = 0; n.focus(); }
  }
  if (e.key === "Enter" || e.key === " ") { e.preventDefault(); revSelect(g, e.shiftKey); }
});
document.addEventListener("mouseup", e => { if (!(e.target.closest && e.target.closest("#revq"))) setTimeout(revSelPop, 0); });
document.addEventListener("keyup", e => { if (e.shiftKey && /Arrow|Home|End/.test(e.key)) revSelPop(); });
document.addEventListener("scroll", e => { if (e.target && e.target.id === "rpane") $$("#revq").forEach(x => x.remove()); }, true);
