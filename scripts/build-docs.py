#!/usr/bin/env python3
"""Build the GitHub Pages site into docs/ from the research sources.

Usage: python3 scripts/build-docs.py   (needs: pip install markdown)
Reads:  synth/FINAL-REPORT.md, track-*/REPORT.md, apps/macos/mockup/index.html
Writes: docs/index.html, docs/report.html, docs/mockup.html, docs/tracks/*.html, docs/.nojekyll
Images in docs/assets/ are committed by hand and are not touched.

Visual world: a lecture-hall blackboard. Slate boards in aluminium frames, chalk-white text,
one chalk colour per track (W1-W7), beryl aqua for the verdict and the primary action.
System font stacks only and every drawing is authored inline (no third-party assets).
"""
import html
import pathlib
import re

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
REPO = "https://github.com/lomartins/agent-studio"

# id, number, short name, topic, chalk colour, model, question, main outcome (from README.md)
TRACKS = [
    ("track-chat-a", "W1", "chat-a", "Paperclip and OpenBot", "#F3D36B", "sonnet-5-5",
     "How do Paperclip and OpenBot build agent chat?",
     "OpenBot is PolyForm-Noncommercial: ideas only, no code. Paperclip is MIT and reusable with "
     "attribution. Neither bounds rounds by default."),
    ("track-chat-b", "W2", "chat-b", "Claude Desktop, Codex, Coucou", "#F5A86E", "sonnet-5-5",
     "How do Claude Desktop, Codex and Coucou do it?",
     "Claude Desktop is Electron and already ships iOS and Android drivers. Codex has no max-turns "
     "flag. Coucou proves SwiftUI covers this class of app."),
    ("track-business", "W3", "business", "Plans, BYOK, provider terms", "#F4A0C0", "haiku-5-5",
     "What plans can we sell on top of Claude, OpenAI and Copilot?",
     "BYOK on every plan: Starter $19, Team $39, Enterprise from $79 per seat. Reselling provider "
     "capacity needs a written agreement."),
    ("track-ide", "W4", "ide", "VS Code, Kotlin LSP, Android Studio, Xcode", "#C3B0F5", "sonnet-5-5",
     "VS Code, Kotlin LSP, Android Studio, Xcode: what to copy?",
     "kotlin-lsp is alpha and gated by an EULA. The MVP ships no embedded editor and opens Android "
     "Studio or Xcode for debugging."),
    ("track-devices", "W5", "devices", "Android and iOS device embedding", "#8EC8F5", "deepseek-v4-pro",
     "How do we embed Android and iOS devices in a native Mac app?",
     "Android: headless AVD plus adb polling first. iOS: simctl polling plus idb for input. No "
     "public Apple API embeds the Simulator view."),
    ("track-cost", "W6", "cost", "Routing, cache, quotas, metering", "#9EDC8E", "deepseek-v4-pro",
     "How do we keep cost and latency under control?",
     "Cache writes are billed (1.25x and 2x), cache reads cost 0.05x to 0.1x. Money is int64 "
     "micro-USD. Haiku 5.5 is the default."),
    ("track-design", "W7", "design", "Tokens, layout, mockup, mascot, i18n", "#FF8E7F", "sonnet-5-5",
     "Design system, layout, mockup, mascot, UI i18n.",
     "Stone and jewel tokens with 58 measured contrast pairs and 0 WCAG AA failures. Original "
     "mascot Berilo / Beryl, retired in v3.1. 226 i18n keys in each of 3 locales."),
]

# The ten findings of the executive summary (synth/FINAL-REPORT.md section 1), condensed.
VERDICT = [  # v2/FINAL-REPORT.md; the last field is the report section each finding opens
    ("The user is a KMP developer on a Mac", "who changes shared Kotlin and has to see it on Android and on iOS. "
     "Today that takes Android Studio, Xcode 27 and often a terminal agent; each verifies one platform or none.",
     "section 1", 1),
    ("Chat, change cards, approvals and agent hosting are table stakes.", "JetBrains, Zed and Xcode 27 already "
     "host third-party agents over ACP, and the 51 official screenshots repeat the same patterns.", "section 4", 4),
    ("No product we checked verifies on both platforms.", "The Android Studio agent checks Android; Xcode 27 and the Claude "
     "Code simulator pane check iOS. None of the 51 screenshots shows the two together.", "sections 3 and 4", 3),
    ("Stale APIs are the top pain.", "Agents write outdated Kotlin, Compose and Gradle code: 9 sources in the "
     "sample, 5 of them KMP. v2 grounds the agent in a version index of the project.", "section 5, ADR 0015", 5),
    ("Money is invisible before the run.", "0 of 51 screenshots show currency per turn; the closest is Kiro's estimated credits, "
     "and Cline adds up a task's cost only as it runs. "
     "v2 shows a dollar range before a run, and a budget is the primary guard.", "ADR 0003, 0009", 7),
    ("One Run plan for both platforms:", "build, install, launch and capture on an Android emulator and an iOS "
     "simulator, returned to the agent as a typed result and shown as a card.", "ADR 0014", 7),
    ("Measured on kotlinconf-app, on a Linux host:", "about 12 s from edit to running Android app (10.7 s build, 0.5 s install, "
     "about 1 s start); emulator frames at about 45 fps over gRPC, against 1.3 fps for <code>adb screencap</code> PNGs. "
     "iOS waits for a Mac.", "section 9", 9),
    ("Host the developer's agents, never their credentials.", "A BYOK harness in the app plus an ACP client for "
     "Claude Agent, Codex, Copilot CLI, Gemini CLI and OpenCode. Subscription logins stay with the agent that owns "
     "them.", "ADR 0013", 7),
    ("The business model is reversed.", "Seats at $19 to $79 on top of the user's own tokens cost more than JetBrains "
     "AI Pro at $10 a month, which already hosts Claude Agent and Codex, and provider terms bar reselling usage. Free beta first; Pro "
     "and Team prices go to a pilot.", "ADR 0007", 8),
    ("Prove it before building the shell.", "Two weeks of spikes (iOS frames, grounding, ACP), then 10 KMP tasks "
     "against a terminal agent and an IDE agent. 125 to 168 person-days to a closed beta, not 40 to 47.",
     "sections 11 and 12", 11),
]

LEDGER = [  # measured, README.md "Cost and rounds"
    ("business", "haiku-5-5", "10", "10", "14.7k", "0.02"),
    ("chat-a", "sonnet-5-5", "16", "20", "18.6k", "0.49"),
    ("chat-b", "sonnet-5-5", "13", "16", "11.5k", "0.32"),
    ("ide", "sonnet-5-5", "109", "105", "80.4k", "3.09"),
    ("devices", "deepseek-v4-pro", "28", "42", "31.1k", "n/a"),
    ("cost", "deepseek-v4-pro", "5", "16", "4.4k", "n/a"),
    ("design", "sonnet-5-5", "91", "94", "180.8k", "3.76"),
    ("synthesis", "opus-5-5 + sonnet-5-5", "187", "108", "385.5k", "14.79"),
    ("earlier attempts and setup", "mixed", "206", "290", "187.0k", "4.24"),
]

CSS = """
:root{color-scheme:dark;
--wall:#121A17;--wall-2:#0E1512;--slate:#1D2B26;--slate-2:#24342E;--slate-3:#16221E;
--frame:#59645F;--frame-hi:#8D9893;--ledge:#2A3732;
--chalk:#ECEAE2;--chalk-2:#C6CBC3;--chalk-3:#9AA69F;--hair:rgba(236,234,226,.14);--hair-2:rgba(236,234,226,.26);
--beryl:#7FE3D3;--beryl-2:#A8EEE3;--on-beryl:#0E211C;--focus:#F3D36B;
--sans:-apple-system,BlinkMacSystemFont,"Segoe UI","Adwaita Sans","Noto Sans","Helvetica Neue",Arial,sans-serif;
--mono:ui-monospace,"SF Mono","JetBrains Mono","Cascadia Code",Menlo,Consolas,"DejaVu Sans Mono",monospace}
*{box-sizing:border-box}
html{scroll-padding-top:84px;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--wall);color:var(--chalk);font:400 17px/1.65 var(--sans);
-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
::selection{background:rgba(127,227,211,.32);color:#fff}
html{scrollbar-color:var(--frame) var(--wall-2)}
::-webkit-scrollbar{width:12px;height:12px}::-webkit-scrollbar-track{background:var(--wall-2)}
::-webkit-scrollbar-thumb{background:var(--frame);border:3px solid var(--wall-2);border-radius:8px}
a{color:var(--beryl);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.2em;text-decoration-color:rgba(127,227,211,.5)}
a:not(.btn):hover{color:var(--beryl-2);text-decoration-color:currentColor}
:focus-visible{outline:2px solid var(--focus);outline-offset:3px;border-radius:2px}
code,pre,kbd{font-family:var(--mono);font-size:.86em}
.ic{width:1em;height:1em;flex:none;vertical-align:-.12em}
.skip{position:absolute;left:-999px;top:8px;background:var(--beryl);color:var(--on-beryl);padding:8px 12px;z-index:20}
.skip:focus{left:8px}
a.skip:hover{color:var(--on-beryl)}

/* header rail */
.rail-top{position:sticky;top:0;z-index:10;background:var(--wall-2);border-bottom:1px solid var(--frame)}
.rail-top .in{max-width:1400px;margin:0 auto;padding:0 clamp(14px,3vw,40px);height:60px;display:flex;align-items:center;gap:28px}
.mark{display:flex;align-items:center;gap:10px;color:var(--chalk);text-decoration:none;font-weight:800;letter-spacing:-.01em;font-size:1.05rem;white-space:nowrap}
.mark svg{width:22px;height:22px;--logo-tile:transparent}
.lockup{display:block;height:44px;width:auto;margin:4px 0 16px}
.rail-top nav{display:flex;gap:4px;margin-left:auto;overflow-x:auto;scrollbar-width:none}
.rail-top nav a{color:var(--chalk-2);text-decoration:none;padding:8px 12px;font-size:.95rem;border-radius:3px;white-space:nowrap;display:flex;align-items:center;gap:6px}
.rail-top nav a:hover{color:var(--chalk);background:var(--slate)}
.rail-top nav a[aria-current]{color:var(--chalk);text-decoration:underline;text-decoration-color:var(--beryl);text-decoration-thickness:2px;text-underline-offset:.45em}

/* the board: slate in an aluminium frame, chalk ledge at its foot */
.wall{max-width:1400px;margin:0 auto;padding:28px clamp(10px,3vw,40px) 24px;display:grid;grid-template-columns:minmax(0,1fr);gap:44px}
.board{position:relative;background:
radial-gradient(48% 36% at 18% 26%,rgba(236,234,226,.035),transparent 72%),
radial-gradient(42% 30% at 82% 74%,rgba(236,234,226,.03),transparent 72%),var(--slate);
border:1px solid var(--frame-hi);box-shadow:0 0 0 6px var(--frame),0 22px 40px -18px rgba(0,0,0,.7);border-radius:2px;margin:6px}
.board>.bd{padding:clamp(22px,4vw,56px)}
.ledge{display:flex;flex-wrap:wrap;align-items:center;gap:12px 14px;padding:16px clamp(22px,4vw,56px);background:var(--ledge);border-top:1px solid var(--frame-hi)}
.ledge .note{margin-left:auto;color:var(--chalk-3);font-size:.9rem;font-variant-numeric:tabular-nums}
.btn{display:inline-flex;align-items:center;gap:10px;padding:12px 20px;border-radius:3px;font-weight:700;font-size:1rem;text-decoration:none;line-height:1.2;border:1.5px solid transparent;font-family:inherit;cursor:pointer;background:none;transition:background-color .2s cubic-bezier(.16,1,.3,1),color .2s}
.btn.primary{background:var(--beryl);color:var(--on-beryl)}
.btn.primary:hover{background:var(--beryl-2);color:var(--on-beryl)}
.btn.chalk{border-color:var(--chalk-2);color:var(--chalk)}
.btn.chalk:hover{background:rgba(236,234,226,.08);color:#fff}
h1,h2,h3,h4{line-height:1.15;letter-spacing:-.02em;text-wrap:balance}
.board h2.chalked{font-size:clamp(1.7rem,2.6vw,2.4rem);font-weight:800;margin:0 0 .35em}
.board h2.chalked u{text-decoration:underline double;text-decoration-color:var(--beryl);text-decoration-thickness:2px;text-underline-offset:.22em}
.board h3{font-size:1.15rem;margin:0 0 .6em}
.lede{color:var(--chalk-2);font-size:1.08rem;max-width:62ch;margin:0 0 1.8em}

/* hero */
.hero .bd{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:20px 56px;align-items:end}
.hero h1{font-size:clamp(2.3rem,4vw,3.7rem);font-weight:800;letter-spacing:-.03em;line-height:1.06;margin:0}
.hero h1 em{font-style:normal;color:var(--beryl)}
.hero .offer{margin:0;color:var(--chalk-2);font-size:1.12rem;max-width:48ch}
.hero figure{grid-column:1/-1;margin:10px 0 0}
.hero>.bd{padding-top:clamp(22px,3.4vw,48px);padding-bottom:clamp(18px,2.6vw,36px)}
.dia{display:block;width:100%;height:auto;overflow:visible}
.dia-tall{display:none}
.dia text{fill:var(--chalk);font-family:var(--sans)}
.dia .t-m{font-family:var(--mono);font-size:13.5px;fill:var(--chalk)}
.dia .t-s{font-size:14px;fill:var(--chalk-2)}
.dia .t-k{font-size:15px;fill:var(--chalk-2)}
.dia .t-l{font-size:16px;font-weight:700}
.dia .t-v{font-size:16px;fill:var(--chalk)}
.dia .t-vh{font-size:19px;font-weight:800;fill:var(--beryl)}
.dia .ink{fill:none;stroke-linecap:round;stroke-linejoin:round}
@media (prefers-reduced-motion:no-preference){
.dia .ink{stroke-dasharray:1;stroke-dashoffset:0;animation:chalk .7s cubic-bezier(.16,1,.3,1) both}
.dia .d1{animation-delay:.05s}.dia .d2{animation-delay:.3s}.dia .d3{animation-delay:.5s}.dia .d4{animation-delay:.7s}
.dia .d5{animation-delay:.95s}.dia .d6{animation-delay:1.15s}.dia .d7{animation-delay:1.35s}
.dia .fade{animation:dust .6s ease-out both;animation-delay:.9s}
@keyframes chalk{from{stroke-dashoffset:1}}@keyframes dust{from{opacity:0}}}

/* verdict: equation-numbered findings */
.eqs{list-style:none;margin:0;padding:0;columns:2 30rem;column-gap:64px}
.eqs li{break-inside:avoid;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:20px;align-items:baseline;padding:14px 0;border-bottom:1px solid var(--hair)}
.eqs p{margin:0;color:var(--chalk-2)}
.eqs b{color:var(--chalk)}
.ref{display:block;margin-top:4px;font-family:var(--mono);font-size:.78rem;color:var(--chalk-3);font-weight:400}
.eqs .eqn{font-variant-numeric:tabular-nums;color:var(--chalk-2);text-decoration:none;font-size:1.05rem;padding:2px 4px}
.eqs .eqn:hover{color:var(--beryl)}
.eqs code,.prose code,.lede code,.steps code,.foot code{background:rgba(236,234,226,.08);padding:.08em .35em;border-radius:3px;color:#E9E4CC}

/* what to build: chalk architecture */
.arch{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0 18px}
.arch .shell{grid-column:1/-1;border:2px solid var(--chalk);padding:16px 20px;border-radius:2px}
.arch .shell b{font-size:1.15rem}
.arch .shell .ref{display:inline;margin-left:8px}
.arch .shell p{margin:4px 0 0;color:var(--chalk-2);font-size:.95rem}
.arch .pkg{position:relative;margin-top:30px;border:1.5px solid var(--chalk-2);padding:14px 16px;border-radius:2px}
.arch .pkg::before,.arch .ext::before{content:"";position:absolute;left:50%;top:-31px;height:30px;border-left:1.5px dashed var(--chalk-3)}
.arch .pkg b{font-family:var(--mono);font-size:1rem;color:var(--beryl)}
.arch ul{margin:6px 0 0;padding:0;list-style:none;color:var(--chalk-2);font-size:.92rem;line-height:1.5}
.arch .ext{position:relative;margin-top:30px;padding:10px 14px;border:1.5px dashed var(--chalk-3);color:var(--chalk-2);font-size:.92rem;border-radius:2px}
.arch .ext b{color:var(--chalk)}
.arch .gap{margin-top:30px}

/* split boards */
.split{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:32px 56px;align-items:start}
.split.rev{grid-template-columns:minmax(0,7fr) minmax(0,5fr)}
.steps{margin:0 0 2.4em;padding:0;list-style:none;counter-reset:s;columns:2 26rem;column-gap:64px}
.steps li{break-inside:avoid}
.crew{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:0 64px;align-items:start}
.crew .tbl{margin:0}
.steps li{counter-increment:s;display:grid;grid-template-columns:2.2rem minmax(0,1fr);padding:10px 0;border-bottom:1px solid var(--hair);color:var(--chalk-2)}
.steps li::before{content:counter(s);font-weight:800;color:var(--chalk-3);font-variant-numeric:tabular-nums}
.steps b{color:var(--chalk)}
.print{margin:0;background:#F4F3EE;padding:10px 10px 0;box-shadow:0 18px 30px -16px rgba(0,0,0,.8);position:relative;transform:rotate(-.6deg)}
.print::before,.print::after{content:"";position:absolute;top:-9px;width:18px;height:18px;border-radius:50%;background:#3E4A45;box-shadow:inset 0 -3px 0 rgba(0,0,0,.35),0 3px 5px rgba(0,0,0,.5)}
.print::before{left:22px}.print::after{right:22px}
.print img{display:block;width:100%;height:auto}
.print figcaption{color:#33403A;font-size:.88rem;padding:12px 4px 14px}

/* tables, ruled in chalk */
.tbl{overflow-x:auto;margin:1.2em 0 1.6em}
table{border-collapse:collapse;width:100%;font-size:.92rem;font-variant-numeric:tabular-nums}
th{font-weight:700;text-align:left;color:var(--chalk);border-bottom:2px solid var(--chalk-2);padding:8px 12px;vertical-align:bottom}
td{border-bottom:1px solid var(--hair);padding:8px 12px;vertical-align:top;color:var(--chalk-2)}
th:first-child,td:first-child{padding-left:0}
td.n,th.n{text-align:right;white-space:nowrap}
tr.total td{color:var(--chalk);font-weight:700;border-top:2px solid var(--chalk-2);border-bottom:none}
.notes{margin:0;padding-left:1.2em;color:var(--chalk-2);font-size:.95rem}
.notes li{margin:.3em 0}

/* tracks roster */
.roster{list-style:none;margin:0;padding:0;border-top:1px solid var(--hair-2)}
.roster li{border-bottom:1px solid var(--hair)}
.roster a{display:grid;grid-template-columns:4.2rem minmax(0,15rem) minmax(0,1fr) minmax(0,1.3fr) 1.2rem;gap:8px 28px;align-items:baseline;padding:18px 8px;color:var(--chalk-2);text-decoration:none;transition:background-color .2s}
.roster a:hover{background:rgba(236,234,226,.05)}
.roster a:hover .go{color:var(--beryl);transform:translateX(3px)}
.roster .wn{font-weight:800;font-size:1.5rem;color:var(--c);letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.roster .tn{color:var(--chalk);font-weight:700}
.roster .tn small{display:block;font-weight:400;color:var(--chalk-3);font-size:.88rem}
.roster .tq{color:var(--chalk)}
.roster .to{font-size:.95rem}
.roster .go{color:var(--chalk-3);transition:transform .2s cubic-bezier(.16,1,.3,1),color .2s;align-self:center}

/* foot */
.foot{max-width:1400px;margin:0 auto;padding:28px clamp(14px,3vw,40px) 56px;color:var(--chalk-3);font-size:.92rem;display:flex;flex-wrap:wrap;gap:10px 28px;align-items:baseline}
.foot .sig{color:var(--chalk-2);margin-right:auto}
.foot a{color:var(--chalk-2)}

/* document pages: the rail is hall signage, the column is one calm board */
.doc{max-width:1400px;margin:0 auto;padding:36px clamp(10px,3vw,40px) 24px;display:grid;grid-template-columns:250px minmax(0,880px);justify-content:center;gap:48px;align-items:start}
.toc{position:sticky;top:84px;max-height:calc(100vh - 100px);overflow:auto;font-size:.9rem;padding-right:6px;scrollbar-width:thin}
.toc h2{font-size:.95rem;letter-spacing:0;color:var(--chalk);margin:0 0 8px}
.toc ol{list-style:none;margin:0 0 26px;padding:0}
.toc a{display:block;padding:5px 8px 5px 14px;margin:1px 0;color:var(--chalk-3);text-decoration:none;border-radius:2px;position:relative;line-height:1.35}
.toc a:hover{color:var(--chalk);background:var(--slate)}
.toc a.on,.toc a[aria-current]{color:var(--chalk)}
.toc a.on::before,.toc a[aria-current]::before{content:"";position:absolute;left:0;top:.95em;width:8px;height:2px;background:var(--beryl)}
.toc .tk a{display:flex;gap:10px;align-items:baseline}
.toc .tk i{font-style:normal;font-weight:800;color:var(--c);min-width:1.8em}
.doc .board>.bd{padding:clamp(20px,4.5vw,64px)}
.dhead{border-bottom:1px solid var(--hair-2);padding-bottom:24px;margin-bottom:8px}
.dhead .tag{display:inline-flex;align-items:baseline;gap:10px;color:var(--chalk-2);font-size:.95rem;margin:0 0 12px}
.dhead .tag i{font-style:normal;font-weight:800;font-size:1.3rem;color:var(--c,var(--chalk))}
.dhead h1{font-size:clamp(1.9rem,3.6vw,3rem);font-weight:800;margin:0;letter-spacing:-.025em;max-width:24ch}
.dhead p.meta{margin:14px 0 0;color:var(--chalk-3);font-size:.95rem;max-width:70ch}
.dhead code{background:rgba(236,234,226,.08);padding:.08em .35em;border-radius:3px}
details.mtoc{display:none}
.prose{color:#DEDCD3;overflow-wrap:break-word}
.prose :not(pre)>code,.eqs code,.steps code,.lede code{overflow-wrap:anywhere}
.prose h2{font-size:1.65rem;font-weight:800;margin:2.6em 0 .6em;padding-top:.2em}
.prose h3{font-size:1.25rem;font-weight:700;margin:2em 0 .5em;color:var(--chalk)}
.prose h4{font-size:1.05rem;margin:1.6em 0 .4em;color:var(--chalk)}
.prose h2+h3{margin-top:1em}
.prose p,.prose li,.prose h2,.prose h3,.prose h4,.prose blockquote,.prose ul,.prose ol{max-width:38em}
.prose td code,.prose th code{overflow-wrap:normal;white-space:normal}
.tbl:has(th:nth-child(5)) table{font-size:.82rem}.tbl:has(th:nth-child(5)) :is(td,th){padding:7px 9px}
.prose td .nw,.nw{white-space:nowrap}
.prose strong{color:var(--chalk)}
.prose ul,.prose ol{padding-left:1.4em}
.prose li{margin:.25em 0}
.prose li::marker{color:var(--chalk-3)}
.prose hr{border:0;border-top:1px solid var(--hair-2);margin:2.4em 0}
.prose blockquote{margin:1.2em 0;padding:10px 18px;background:rgba(236,234,226,.05);border:1px solid var(--hair);border-radius:3px;color:var(--chalk-2)}
.prose pre{background:var(--slate-3);border:1px solid var(--hair);border-radius:3px;padding:14px 16px;overflow:auto;line-height:1.5;max-width:none}
.prose pre code{background:none;padding:0;color:#D9E3DC;font-size:.82rem}
.prose table{font-size:.86rem}
.prose td code,.prose th code{font-size:.92em}
.prose img{display:block;max-width:100%;height:auto;margin:14px 0 6px;border:1px solid var(--hair-2);border-radius:2px}
.prose a.fig{display:block;width:fit-content;max-width:100%}
.prose a.url{overflow-wrap:anywhere}
.prose a.fig{cursor:zoom-in}
.prose a.fig:hover img{border-color:var(--beryl)}
.prose .figcap{display:block;margin:0 0 16px;color:var(--chalk-2);font-size:.9rem}
.dhead p.meta+p.meta{margin-top:8px}
.pager{justify-content:space-between}
.pager a{display:flex;flex-direction:column;gap:2px;text-decoration:none;color:var(--chalk);font-weight:700;padding:6px 2px}
.pager a small{color:var(--chalk-3);font-weight:400;font-size:.85rem}
.pager a.next{text-align:right;margin-left:auto}
.pager a:hover{color:var(--beryl)}

/* exhibit: the prototype in a frame */
.exhibit .bd{display:flex;flex-wrap:wrap;gap:14px 40px;align-items:end;justify-content:space-between}
.exhibit h1{font-size:clamp(1.9rem,3.6vw,3rem);font-weight:800;margin:0;letter-spacing:-.025em}
.exhibit p{margin:8px 0 0;color:var(--chalk-2);max-width:72ch}
.stage{background:var(--slate-3);padding:clamp(8px,1.4vw,18px);border-top:1px solid var(--frame-hi)}
.stage .win{position:relative;overflow:hidden;height:calc(900px * var(--s,1));box-shadow:0 18px 34px -18px rgba(0,0,0,.9)}
.stage iframe{position:absolute;left:0;top:0;width:1440px;height:900px;border:0;background:#F2F5F9;transform:scale(var(--s,1));transform-origin:0 0}
body.full{overflow:hidden}
body.full .stage{position:fixed;inset:0;z-index:30;padding:0;background:var(--wall-2);overflow:auto;border:0}
body.full .stage .win{height:100dvh;min-height:760px;width:max(100vw,1180px);box-shadow:none}
body.full .stage iframe{width:100%;height:100%;transform:none}
.exit{display:none}
body.full .exit{display:inline-flex;position:fixed;right:16px;bottom:16px;z-index:31}

@media (max-width:1100px){
.hero .bd,.split,.split.rev,.crew{grid-template-columns:minmax(0,1fr)}
.roster a{grid-template-columns:3.6rem minmax(0,1fr) 1.2rem}
.roster .tq,.roster .to{grid-column:2}
.roster .go{grid-column:3;grid-row:1}
.arch{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media (max-width:900px){
.doc{grid-template-columns:minmax(0,1fr)}
.doc .toc{display:none}
details.mtoc{display:block;margin:0 0 8px;border:1px solid var(--hair-2);border-radius:3px;background:var(--slate-3)}
details.mtoc summary{cursor:pointer;padding:10px 14px;font-weight:700}
details.mtoc ol{margin:0;padding:0 14px 12px 34px;font-size:.92rem}
details.mtoc li{margin:.3em 0}
}
@media (max-width:860px){.dia-wide{display:none}.dia-tall{display:block;max-width:440px;margin:0 auto}}
@media (max-width:640px){
body{font-size:16px}
.rail-top .in{gap:10px}.mark span{display:none}
.rail-top nav a{padding:8px 9px;font-size:.92rem}
}
@media (max-width:480px){
.rail-top nav{gap:0}
.rail-top nav a{padding:8px 6px;font-size:.875rem;gap:4px}
}
@media (max-width:640px){
.wall{gap:32px;padding-top:24px}
.board{box-shadow:0 0 0 4px var(--frame),0 16px 30px -18px rgba(0,0,0,.7);margin:4px}
.arch{grid-template-columns:minmax(0,1fr)}
.arch .gap{display:none}
.ledge .note{margin-left:0}
.btn{width:100%;justify-content:center}
.pager a{width:auto}
.roster a{gap:4px 14px;padding:16px 4px}
.prose pre code{font-size:.78rem}
}
"""

# Logo: the one logo file the app also reads (apps/macos/mockup/src/brand/logo.svg); the brand kit swaps that file.
# Also written to docs/assets/favicon.svg. On dark grounds the tile is cleared, as in the app's dark themes (Luisa,
# 2026-12-03): the site header sets --logo-tile:transparent and the demo takes the app's own logo-tile rule.
_LOGO_SVG = re.sub(r"<!--.*?-->", "", (ROOT / "apps/macos/mockup/src/brand/logo.svg").read_text(encoding="utf-8"), flags=re.S).strip()
LOGO_BODY = re.match(r"<svg[^>]*>(.*)</svg>$", _LOGO_SVG, re.S).group(1).strip()
GEM = f'<svg viewBox="0 0 64 64" aria-hidden="true">{LOGO_BODY}</svg>'
FAVICON = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">{LOGO_BODY}</svg>\n'
# Lockup (mark + wordmark "tombolo", for dark grounds), next to the logo file; the landing's prototype board shows it.
_LOCKUP_SVG = re.sub(r"<!--.*?-->", "", (ROOT / "apps/macos/mockup/src/brand/lockup-dark.svg").read_text(encoding="utf-8"), flags=re.S).strip()
LOCKUP = _LOCKUP_SVG.replace("<svg ", '<svg class="lockup" role="img" aria-label="Tombolo" ', 1)
ARROW = ('<svg class="ic" viewBox="0 0 16 16" aria-hidden="true"><path d="M2.5 8h10M8.5 3.8 12.7 8l-4.2 4.2" '
         'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')
OUT = ('<svg class="ic" viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3H3v10h10v-3M9 3h4v4M13 3 7.5 8.5" '
       'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
EXPAND = ('<svg class="ic" viewBox="0 0 16 16" aria-hidden="true"><path d="M2.5 6V2.5H6M10 2.5h3.5V6M13.5 10v3.5H10M6 13.5H2.5V10" '
          'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

TOC_JS = """<script>
(()=>{const links=[...document.querySelectorAll('.toc a[href^="#"]')];if(!links.length||!('IntersectionObserver' in window))return;
const map=new Map(links.map(a=>[decodeURIComponent(a.hash.slice(1)),a]));let cur=null;
const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){const a=map.get(e.target.id);if(a&&a!==cur){cur&&cur.classList.remove('on');a.classList.add('on');cur=a}}})},{rootMargin:'-80px 0px -70% 0px'});
map.forEach((a,id)=>{const h=document.getElementById(id);h&&io.observe(h)})})();
</script>"""

STAGE_JS = """<script>
(()=>{const win=document.querySelector('.stage .win');const fit=()=>{win.style.setProperty('--s',Math.min(1,win.clientWidth/1440))};
new ResizeObserver(fit).observe(win);fit();
const b=document.body,btns=document.querySelectorAll('[data-full]');
const set=on=>{b.classList.toggle('full',on);btns.forEach(x=>x.setAttribute('aria-pressed',on));if(!on)fit()};
btns.forEach(x=>x.addEventListener('click',()=>set(!b.classList.contains('full'))));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&b.classList.contains('full'))set(false)})})();
</script>"""


def header(p: str, current: str) -> str:
    def link(href, label, key, extra=""):
        cur = ' aria-current="page"' if key == current else ""
        return f'<a href="{href}"{cur}>{label}{extra}</a>'
    return (
        '<a class="skip" href="#main">Skip to content</a>'
        f'<header class="rail-top"><div class="in"><a class="mark" href="{p}index.html">{GEM}<span>agent-studio</span></a>'
        '<nav aria-label="Site">'
        + link(f"{p}report-v2.html", "Report", "report")
        + link(f"{p}resumo.html", '<span lang="pt-BR">Resumo</span>', "resumo")
        + link(f"{p}mockup.html", "Prototype", "mockup")
        + link(f"{p}index.html#tracks", "Tracks", "tracks")
        + link(REPO, "GitHub", "gh", OUT)
        + "</nav></div></header>"
    )


def page(title: str, body: str, prefix: str = "", current: str = "", desc: str = "", tail: str = "",
         lang: str = "en") -> str:
    d = html.escape(desc or "Seven AI researchers, one shared blackboard, one verdict: a resumable multi-agent "
                    "research harness and the study it produced.")
    top = header(prefix, current)
    if lang != "en":  # the site chrome stays English; the skip link follows the page language
        top = (top.replace("Skip to content", "Pular para o conteúdo")
               .replace('<header class="rail-top">', '<header class="rail-top" lang="en">'))
        tail = tail.replace('<footer class="foot">', '<footer class="foot" lang="en">')
    return (
        f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg">'
        f'<meta name="description" content="{d}"><meta name="theme-color" content="#0E1512">'
        f"<title>{html.escape(title)}</title><style>{CSS}</style></head><body>"
        f"{top}{body}{tail}</body></html>\n"
    )


def footer(p: str) -> str:
    return (
        '<footer class="foot"><span class="sig">Worked out on 2026-12-02 and audited the same day. Swap '
        "<code>research-brief.md</code> and the same harness studies another topic.</span>"
        f'<a href="{p}report-v2.html">Report</a><a href="{p}resumo.html" hreflang="pt-BR"><span lang="pt-BR">Resumo</span></a>'
        f'<a href="{p}mockup.html">Prototype</a><a href="{REPO}">Repository</a></footer>'
    )


# ---------- hero diagram: brief -> waves -> seven lanes -> shared board -> W8 -> verdict ----------

VERDICT_BOX = ["native SwiftUI app", "runs Android + iOS", "version-grounded", "cost shown first",
               "BYOK + ACP"]  # v2 verdict; must fit 140 units (wide caps count double)


def _ink(d: str, color: str, w: float, cls: str) -> str:
    return f'<path class="ink {cls}" pathLength="1" d="{d}" stroke="{color}" stroke-width="{w}"/>'


def diagram_wide() -> str:
    ys = [30, 72, 114, 176, 218, 260, 322]
    waves = [(0, 3, "wave 1", "d2"), (3, 6, "wave 2", "d3"), (6, 7, "wave 3", "d4")]
    out = ['<svg class="dia dia-wide" viewBox="0 0 1200 360" role="img" aria-labelledby="dwt dwd"><g transform="translate(0 16)">',
           '<title id="dwt">How the run worked</title>',
           '<desc id="dwd">One research brief is split into three waves of workers: W1 to W3, W4 to W6, then W7. '
           'Each worker writes its own track and posts notes to a shared blackboard. The W8 synthesis reads '
           'everything and produces the verdict: a native SwiftUI app with its own agent loop, 25 and 80 round '
           'limits, BYOK plans from 19 to 79 dollars per seat, 12 ADRs and milestones M0 to M9.</desc>']
    out.append(_ink("M4 134 H162 V202 H4 Z", "#ECEAE2", 2, "d1"))
    out.append('<text class="t-m" x="14" y="162">research-brief.md</text>'
               '<text class="t-s" x="14" y="186">7 questions</text>')
    for a, b, label, dl in waves:
        mid = (ys[a] + ys[b - 1]) / 2
        out.append(_ink(f"M162 168 C188 168 188 {mid} 212 {mid}", "#9AA69F", 1.6, "d1"))
        out.append(f'<circle cx="216" cy="{mid}" r="4" fill="#ECEAE2"/>')
        out.append(f'<text class="t-s" x="278" y="{ys[a] - 24}">{label}</text>')
        for i in range(a, b):
            out.append(_ink(f"M220 {mid} C244 {mid} 244 {ys[i]} 268 {ys[i]}", TRACKS[i][4], 1.6, dl))
    for i, t in enumerate(TRACKS):
        y = ys[i]
        dl = "d2" if i < 3 else "d3" if i < 6 else "d4"
        out.append(f'<text class="t-l" x="278" y="{y - 2}" style="fill:{t[4]}">{t[1]}</text>'
                   f'<text x="312" y="{y - 2}" font-size="15">{t[2]}</text>'
                   f'<text class="t-s" x="278" y="{y + 15}">{t[5]}</text>')
        out.append(_ink(f"M404 {y} H752", t[4], 2.6, dl))
        out.append(_ink(f"M742 {y - 6} L753 {y} L742 {y + 6}", t[4], 2.2, dl))
    # the shared blackboard: every lane writes onto it, W8 reads from it
    out.append('<g class="fade"><rect x="762" y="8" width="92" height="330" fill="none" stroke="#ECEAE2" '
               'stroke-width="1.6" stroke-dasharray="6 7" rx="2"/>'
               '<text class="t-m" transform="translate(797 168) rotate(-90)" text-anchor="middle">shared/</text>'
               '<text class="t-s" transform="translate(819 168) rotate(-90)" text-anchor="middle">one owner per file</text></g>')
    out.append(_ink("M854 168 H896", "#ECEAE2", 3, "d5"))
    out.append(_ink("M930 168 m-34 0 a34 34 0 1 0 68 0 a34 34 0 1 0 -68 0", "#ECEAE2", 2.4, "d5"))
    out.append('<text class="t-l" x="930" y="174" text-anchor="middle">W8</text>'
               '<text class="t-k" x="930" y="226" text-anchor="middle">synthesis</text>')
    out.append(_ink("M964 168 H1004", "#7FE3D3", 3, "d6"))
    out.append(_ink("M994 161 L1005 168 L994 175", "#7FE3D3", 2.4, "d6"))
    out.append(_ink("M1012 48 H1196 V288 H1012 Z", "#7FE3D3", 2.2, "d7"))
    out.append(_ink("M1018 54 H1190 V282 H1018 Z", "#7FE3D3", 1.2, "d7"))
    out.append('<text class="t-vh" x="1034" y="86">Verdict</text>')
    for k, s in enumerate(VERDICT_BOX):
        out.append(f'<text class="t-v" x="1034" y="{122 + k * 34}">{s}</text>')
    out.append("</g></svg>")
    return "".join(out)


def diagram_tall() -> str:
    rows, waves = [], [(0, 3, "wave 1"), (3, 6, "wave 2"), (6, 7, "wave 3")]
    y = 118
    for a, b, label in waves:
        rows.append(("w", y, label))
        y += 26
        for i in range(a, b):
            rows.append(("t", y, i))
            y += 40
        y += 6
    bottom = y
    out = [f'<svg class="dia dia-tall" viewBox="0 0 360 {bottom + 300}" role="img" aria-labelledby="dtt dtd">',
           '<title id="dtt">How the run worked</title>',
           '<desc id="dtd">One research brief, three waves of workers W1 to W7, a shared blackboard, the W8 '
           'synthesis and the verdict.</desc>']
    out.append(_ink("M100 4 H260 V74 H100 Z", "#ECEAE2", 2, "d1"))
    out.append('<text class="t-m" x="180" y="34" text-anchor="middle">research-brief.md</text>'
               '<text class="t-s" x="180" y="56" text-anchor="middle">7 questions</text>')
    out.append(_ink(f"M180 74 V92 H22 V{bottom - 30}", "#9AA69F", 1.6, "d1"))
    for kind, yy, v in rows:
        if kind == "w":
            out.append(f'<text class="t-s" x="36" y="{yy}">{v}</text>')
        else:
            t = TRACKS[v]
            out.append(_ink(f"M22 {yy - 5} H34", "#9AA69F", 1.6, "d2"))
            out.append(f'<text class="t-l" x="40" y="{yy}" style="fill:{t[4]}">{t[1]}</text>'
                       f'<text x="74" y="{yy}" font-size="15">{t[2]}</text>'
                       f'<text class="t-s" x="40" y="{yy + 16}">{t[5]}</text>')
            out.append(_ink(f"M176 {yy - 5} H284", t[4], 2.4, "d3"))
            out.append(_ink(f"M276 {yy - 10} L285 {yy - 5} L276 {yy}", t[4], 2, "d3"))
    mid = (104 + bottom - 8) / 2
    out.append(f'<g class="fade"><rect x="292" y="104" width="54" height="{bottom - 112}" fill="none" stroke="#ECEAE2" '
               'stroke-width="1.6" stroke-dasharray="6 7" rx="2"/>'
               f'<text class="t-m" transform="translate(323 {mid}) rotate(-90)" text-anchor="middle">shared/</text></g>')
    cy = bottom + 40
    out.append(_ink(f"M319 {bottom - 8} V{cy} H214", "#ECEAE2", 3, "d5"))
    out.append(_ink(f"M180 {cy} m-32 0 a32 32 0 1 0 64 0 a32 32 0 1 0 -64 0", "#ECEAE2", 2.4, "d5"))
    out.append(f'<text class="t-l" x="180" y="{cy + 6}" text-anchor="middle">W8</text>'
               f'<text class="t-k" x="222" y="{cy + 26}">synthesis</text>')
    vy = cy + 70
    out.append(_ink(f"M180 {cy + 32} V{vy - 4}", "#7FE3D3", 3, "d6"))
    out.append(_ink(f"M173 {vy - 14} L180 {vy - 3} L187 {vy - 14}", "#7FE3D3", 2.4, "d6"))
    out.append(_ink(f"M40 {vy} H320 V{vy + 186} H40 Z", "#7FE3D3", 2.2, "d7"))
    out.append(_ink(f"M46 {vy + 6} H314 V{vy + 180} H46 Z", "#7FE3D3", 1.2, "d7"))
    out.append(f'<text class="t-vh" x="62" y="{vy + 36}">Verdict</text>')
    for k, s in enumerate(VERDICT_BOX):
        out.append(f'<text class="t-v" x="62" y="{vy + 66 + k * 24}">{s}</text>')
    out.append("</svg>")
    return "".join(out)


# ---------- markdown documents ----------

def jpeg_size(path: pathlib.Path):
    """(width, height) from the first SOF marker of a JPEG, or None."""
    b, i = path.read_bytes(), 2
    while i + 9 < len(b):
        if b[i] != 0xFF:
            i += 1
            continue
        m = b[i + 1]
        if m in (0xD8, 0x01, 0xFF) or 0xD0 <= m <= 0xD7:
            i += 2 if m != 0xFF else 1
            continue
        if m in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(b[i + 7:i + 9], "big"), int.from_bytes(b[i + 5:i + 7], "big")
        i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
    return None


LIST_START = re.compile(r"^ {0,3}(?:[-*+]|1\.)\s")
LIST_ITEM = re.compile(r"^ {0,3}(?:[-*+]|\d+\.)\s")
BARE_URL = re.compile(r"https?://[^\s<>\"')\]]+[^\s<>\"')\].,;:]")


def list_breaks(text: str) -> str:
    """GitHub lets a list interrupt a paragraph; Python-Markdown needs a blank line first, so add it."""
    out, fence, in_list, prev = [], False, False, ""
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
        elif not fence:
            if not line.strip():
                in_list = False
            elif LIST_ITEM.match(line):
                if (not in_list and LIST_START.match(line) and prev.strip()
                        and not prev.lstrip().startswith(("|", "#"))):
                    out.append("")
                in_list = True
        out.append(line)
        prev = line
    return "\n".join(out)


def autolink(body: str) -> str:
    """Link bare URLs in text, outside <a>, <code> and <pre>."""
    parts, depth = re.split(r"(<[^>]+>)", body), 0
    for k, part in enumerate(parts):
        if part.startswith("<"):
            tag = re.match(r"</?(\w+)", part)
            if tag and tag.group(1) in ("a", "code", "pre"):
                depth += -1 if part.startswith("</") else 1
        elif depth == 0 and "http" in part:
            parts[k] = BARE_URL.sub(lambda m: f'<a class="url" href="{m.group(0)}">{m.group(0)}</a>', part)
    return "".join(parts)


def md_doc(path: pathlib.Path):
    md = markdown.Markdown(extensions=["toc", "tables", "fenced_code"])
    body = autolink(md.convert(list_breaks(path.read_text(encoding="utf-8"))))
    h2 = []

    def walk(tokens):
        for t in tokens:
            if t["level"] == 2:
                h2.append((t["id"], t["name"]))
            walk(t["children"])
    walk(md.toc_tokens)
    title = ""
    m = re.match(r'\s*<h1 id="[^"]*">(.*?)</h1>', body, re.S)
    if m:
        title, body = m.group(1), body[m.end():]
    body = wrap_paths_in_tables(body)
    body = body.replace("<table>", '<div class="tbl"><table>').replace("</table>", "</table></div>")
    return title, body, h2


def wrap_paths_in_tables(html: str) -> str:
    """Wide tables wrap instead of overflowing: paths, URLs and long a/b/c runs in cells get a
    break point after each '/'; ISO dates never split at their hyphens."""
    def token(m):
        s = m.group(2)
        scheme = re.match(r"https?://", s)
        if scheme:  # URL text: break after '/' and '.', never inside the scheme
            s = scheme.group(0) + re.sub(r"([./])", r"\1<wbr>", s[scheme.end():])
        elif m.group(1) == "<code>" and "/" not in s and len(s) <= 21:
            return '<code class="nw">' + s + "</code>"  # short file names stay whole
        else:
            s = s.replace("/", "/<wbr>")
        return m.group(1) + s + m.group(3)

    def text(s: str) -> str:
        s = re.sub(r"\S{15,}", lambda t: t.group(0).replace("/", "/<wbr>") if "/" in t.group(0) else t.group(0), s)
        return re.sub(r"\b\d{4}-\d{2}(?:-\d{2})?\b", lambda d: f'<span class="nw">{d.group(0)}</span>', s)

    def table(m):
        t = re.sub(r"(<code>|<a [^>]*>)([^<]*)(</code>|</a>)", token, m.group(0))
        return "".join(p if p.startswith("<") else text(p) for p in re.split(r"(<[^>]+>)", t))

    return re.sub(r"<table>.*?</table>", table, html, flags=re.S)


def toc_list(h2) -> str:
    return "<ol>" + "".join(f'<li><a href="#{i}">{n}</a></li>' for i, n in h2) + "</ol>"


def doc_page(head: str, body: str, h2, rail_extra: str = "", pager: str = "",
             labels: tuple = ("On this page", "Contents")) -> str:
    rail = f'<aside class="toc" aria-label="{labels[1]}">{rail_extra}<h2>{labels[0]}</h2>{toc_list(h2)}</aside>'
    mobile = f'<details class="mtoc"><summary>{labels[1]}</summary>{toc_list(h2)}</details>'
    ledge = f'<nav class="ledge pager" aria-label="Tracks">{pager}</nav>' if pager else ""
    return (f'<div class="doc">{rail}<main id="main" class="board"><div class="bd">'
            f'<div class="dhead">{head}</div>{mobile}<article class="prose">{body}</article></div>{ledge}</main></div>')


def track_rail(prefix: str, current: str) -> str:
    def cur(key: str) -> str:
        return ' aria-current="page"' if key == current else ""
    items = "".join(
        f'<li><a href="{prefix}{t[0]}.html"{cur(t[0])}><i style="--c:{t[4]}">{t[1]}</i>{t[2]}</a></li>' for t in TRACKS)
    up = "../" if prefix == "" else ""
    return (f'<h2>Tracks</h2><ol class="tk">{items}'
            f'<li><a href="{up}report.html"{cur("report")}><i style="--c:#ECEAE2">W8</i>synthesis</a></li>'
            f'<li><a href="{up}report-v2.html"{cur("report-v2")}><i style="--c:#7FE3D3">v2</i>audit</a></li></ol>')


DEMO_THEMES = ("studio-dark", "studio-light", "dracula", "nord", "tokyo-night", "github-dark", "github-light",
               "one-dark", "solarized-dark", "catppuccin-mocha")


def demo_block(mock: str) -> str:
    """Landing demo (scripts/templates/demo.html) with the mockup's own theme tokens, so both stay in step."""
    rules = []
    tile = re.search(r"([^{}\n]*)\{--logo-tile:([^;}]+)\}", mock)  # the app's dark themes clear the logo tile
    for name in DEMO_THEMES:
        m = re.search(r"(?:^|\n)[^\n{]*\[data-theme=" + name + r"\]\{([^}]*)\}", mock)
        decls = ";".join(d.strip() for d in m.group(1).split(";") if d.strip().startswith("--"))
        if tile:  # dark themes take the app's value; the others reset it, since .dm (the first theme) applies to all
            on = f"[data-theme={name}]" in tile.group(1)
            decls += f";--logo-tile:{tile.group(2).strip() if on else 'initial'}"
        sel = ".dm" if name == DEMO_THEMES[0] else f".dm[data-theme={name}]"
        rules.append(f"{sel}{{{decls}}}")
    demo = (ROOT / "scripts/templates/demo.html").read_text(encoding="utf-8")
    # the brand spot reads the same logo file as the app and the site header (F11: one logo source)
    return demo.replace(".dm{/*THEMES*/}", "\n".join(rules)).replace("<!--LOGO-->", LOGO_BODY)


def build_index(mock: str, anchors: dict) -> str:
    eqs = "".join(
        f'<li><p><b>{lead}</b> {rest}<span class="ref">{ref}</span></p>'
        f'<a class="eqn" href="report-v2.html#{anchors.get(sec, "")}" aria-label="Finding {n}: {ref} of the v2 report">'
        f'({n})</a></li>' for n, (lead, rest, ref, sec) in enumerate(VERDICT, 1))
    ledger = "".join(
        f'<tr><td>{a}</td><td>{b}</td><td class="n">{c}</td><td class="n">{d}</td><td class="n">{e}</td>'
        f'<td class="n">{f}</td></tr>' for a, b, c, d, e, f in LEDGER)
    roster = "".join(
        f'<li style="--c:{t[4]}"><a href="tracks/{t[0]}.html"><span class="wn">{t[1]}</span>'
        f'<span class="tn">{t[2]}<small>{html.escape(t[3])}</small></span><span class="tq">{html.escape(t[6])}</span>'
        f'<span class="to">{html.escape(t[7])}</span><span class="go">{ARROW}</span></a></li>' for t in TRACKS)
    roster += ('<li style="--c:#ECEAE2"><a href="report.html"><span class="wn">W8</span>'
               '<span class="tn">synthesis<small>Reconcile everything</small></span>'
               '<span class="tq">What should be built, and in what order?</span>'
               '<span class="to">A conflict register, 12 ADRs, 10 milestone specs and a generated repo skeleton.</span>'
               f'<span class="go">{ARROW}</span></a></li>'
               '<li style="--c:#7FE3D3"><a href="report-v2.html"><span class="wn">v2</span>'
               '<span class="tn">audit<small>Check everything again</small></span>'
               '<span class="tq">Would a KMP developer switch, and from what?</span>'
               '<span class="to">Four audits, 27 products read live, 51 screenshots, kotlinconf-app built and run, '
               '26 errata, 17 ADR verdicts.</span>'
               f'<span class="go">{ARROW}</span></a></li>')
    return f"""<main id="main" class="wall">
<section class="board hero" aria-labelledby="h1"><div class="bd">
<h1 id="h1">Seven researchers, one blackboard, <em>one verdict.</em></h1>
<p class="offer">A resumable multi-agent research harness, the study it produced, and a same-day audit that
revised it: a macOS studio where one Kotlin Multiplatform change runs on Android and iOS, with its cost shown first.</p>
<figure>{diagram_wide()}{diagram_tall()}</figure></div>
<div class="ledge"><a class="btn primary" href="report-v2.html">Read the final report{ARROW}</a>
<a class="btn chalk" href="mockup.html">Try the interactive prototype</a>
<a class="btn chalk" href="resumo.html" hreflang="pt-BR" lang="pt-BR">Resumo em português</a>
<span class="note">Run: 665 API calls, about $26.7 <span class="nw">API-equivalent</span>. Audit: 51 screenshots, one KMP app built and run.</span></div></section>

<section class="board" aria-labelledby="d-h"><div class="bd">
<h2 class="chalked" id="d-h">The studio it describes, running</h2>
<p class="lede">A recording-free demo of the prototype UI, drawn in HTML and CSS: a request in pt-BR, the agent's
plan grounded in the project's versions, a command allowed by a scoped rule, one Run on Android and iOS,
the change grouped by source set, and the cost, estimated before sending and reported after.</p>
{demo_block(mock)}</div>
<div class="ledge"><a class="btn primary" href="mockup.html">Try the interactive prototype{ARROW}</a>
<span class="note">The demo is a loop; the prototype takes your input.</span></div></section>

<section class="board" aria-labelledby="v-h"><div class="bd">
<h2 class="chalked" id="v-h"><u>The verdict</u></h2>
<p class="lede">Ten findings from the v2 report, which audited and revised the synthesis. Each number opens the
section that holds the evidence.</p>
<ol class="eqs">{eqs}</ol></div></section>

<section class="board" aria-labelledby="a-h"><div class="bd">
<h2 class="chalked" id="a-h">What to build</h2>
<p class="lede">The v1 shell and its four Swift packages stay underneath, and their 78 tests pass. v2 changes what
the studio does with them: host the developer's agents, run one change on both platforms, ground the agent in the
project's versions, and review by source set.</p>
<div class="arch">
<div class="shell"><b>SwiftUI macOS app</b><span class="ref">macOS 14+, ADR 0001 after a streaming spike</span>
<p>Chat, agent and rules; a files pane; Run cards with Android and iOS side by side; review by source set; spend
per turn; pt-BR, en and es.</p></div>
<div class="pkg"><b>AgentHost</b><ul><li>BYOK harness, ACP host (ADR 0013)</li><li>dollar budget per run (ADR 0003)</li><li>approvals fail closed (ADR 0017)</li></ul></div>
<div class="pkg"><b>GroundingIndex</b><ul><li>version catalog, resolved versions</li><li>library KDoc, expect/actual map</li><li>Swift-visible API (ADR 0015)</li></ul></div>
<div class="pkg"><b>RunPlan</b><ul><li>build, install, launch, capture</li><li>Android frames over gRPC</li><li>iOS path set by a Mac spike</li></ul></div>
<div class="pkg"><b>ChangeSet</b><ul><li>grouped by source set (ADR 0016)</li><li>expect/actual side by side</li><li>a checkpoint per turn</li></ul></div>
<div class="ext"><b>Model providers</b><br>BYOK keys in Keychain; ACP agents keep their own login</div><div class="gap"></div>
<div class="ext"><b>Devices</b><br>adb and emulator gRPC for Android; xcodebuild and simctl for iOS</div><div class="gap"></div>
</div></div></section>

<section class="board" aria-labelledby="p-h"><div class="bd split">
<div><h2 class="chalked" id="p-h">The prototype</h2>
{LOCKUP}
<p class="lede">Tombolo for Kotlin Multiplatform, prototyped as one self-contained HTML file: a macOS window with chat, an Agent area and Bots. Menus work with mouse
and keyboard, the model's reasoning stays hidden until you turn it on, tool calls show as compact rows and
Cmd/Ctrl+K searches chats, files, tasks and commands. The inspector has Changes, Files, Tasks, Browser and Device
tabs, and both side columns resize; the device tab previews the app on iPhone and Android frames through build,
install and launch. The Agent area holds instructions, skills, plugins and MCP servers; Bots run on a schedule, on
repository events or from a channel. Settings cover model, ten themes, four languages and the mascot, saved in the
browser. Code opens only in an on-demand, read-only review with Kotlin highlighting and KDoc on hover.</p>
<p class="lede">Project files are the real JetBrains/kotlinconf-app at <code>146e891</code>; conversations, runs,
costs, skills, plugins and bots are demonstration data.</p>
<a class="btn primary" href="mockup.html">Try the interactive prototype{ARROW}</a></div>
<figure class="print"><img src="assets/prototype-pt.png" width="1440" height="900" loading="lazy"
alt="The prototype in pt-BR: a searchable conversation list on the left, a chat where the agent reports a run on both platforms, and an inspector with the changed files of the KotlinConf app.">
<figcaption>pt-BR, 1440 by 900. Open it to switch theme, language or device.</figcaption></figure>
</div></section>

<section class="board" aria-labelledby="m-h"><div class="bd">
<h2 class="chalked" id="m-h">How the run was worked</h2>
<p class="lede">The rules every worker ran under, set in <code>run.sh</code> and the worker prompts.</p>
<ol class="steps">
<li><span><b>Seven workers, then one synthesis.</b> Waves of three: W1 to W3, W4 to W6, then W7. W8 starts only when all seven tracks are ready.</span></li>
<li><span><b>A budget per worker.</b> 500 turns and four hours of wall clock; synthesis gets 500 turns and six hours. Ceilings, not targets.</span></li>
<li><span><b>Isolation.</b> A worker writes only inside its own <code>track-*/</code> folder: report, sources, findings, progress.</span></li>
<li><span><b>A shared blackboard.</b> <code>shared/from-track-*.md</code>, one owner per file. Design asked cost for the meter contract; cost answered in its own file.</span></li>
<li><span><b>Evidence rules.</b> Every claim carries <code>path:line</code> at a pinned commit, or a source id. Inference is tagged, unchecked items are collected.</span></li>
<li><span><b>A conflict register.</b> Nine factual conflicts between tracks. Cited source code wins; the loser is marked superseded.</span></li>
<li><span><b>Resume from disk.</b> Rerun <code>./run.sh</code>: finished tracks are skipped, the rest continue from their own files. The disk is the memory.</span></li>
<li><span><b>An audit, the same day.</b> Four audits re-read every track against live pages and code, 27 products were read live, 51 official screenshots were read and 10 annotated, and kotlinconf-app was built and run on an emulator. Where v2 and v1 conflict, v2 wins; v1 stays as the record.</span></li>
</ol>
<div class="crew"><div><h3>Who worked which track</h3>
<p class="lede">Models and reasoning levels were per-run flags; the global model configuration was never touched.</p></div>
<div class="tbl"><table><thead><tr><th>Worker</th><th>Model</th><th>Reasoning</th></tr></thead><tbody>
<tr><td>W1, W2, W4, W7</td><td>claude-sonnet-5-5</td><td>high</td></tr>
<tr><td>W3</td><td>claude-haiku-5-5</td><td>medium</td></tr>
<tr><td>W5, W6</td><td>deepseek-v4-pro</td><td>medium</td></tr>
<tr><td>W8 synthesis</td><td>claude-opus-5-5</td><td>xhigh</td></tr>
<tr><td>v2 audit</td><td>claude-opus-5-5, with claude-sonnet-5-5 subagents</td><td>high</td></tr>
</tbody></table></div>
</div>
</div></section>

<section class="board" aria-labelledby="c-h"><div class="bd">
<h2 class="chalked" id="c-h">What it cost, measured</h2>
<p class="lede">From the Hermes session store. USD is an API-equivalent estimate: usage ran on a Max subscription,
so it is not an invoice, and the DeepSeek share has no USD figure.</p>
<div class="tbl"><table><thead><tr><th>Track</th><th>Model</th><th class="n">API calls</th><th class="n">Tool calls</th>
<th class="n">Output tokens</th><th class="n">Est. USD</th></tr></thead><tbody>{ledger}
<tr class="total"><td>Total</td><td></td><td class="n">665</td><td class="n">701</td><td class="n">914k</td><td class="n">26.72 + n/a</td></tr>
</tbody></table></div>
<ul class="notes"><li>About 70.3M input tokens, 94% of them cache reads.</li>
<li>The 500-round cap never came close to binding: the busiest worker, the synthesis, made 187 API calls.</li>
<li>The v2 audit ran later in an interactive session and is not in this ledger.</li></ul>
</div></section>

<section class="board" id="tracks" aria-labelledby="t-h"><div class="bd">
<h2 class="chalked" id="t-h">Seven tracks, one question each</h2>
<p class="lede">Every track keeps its own report, sources and findings. Read one, or go straight to the synthesis.</p>
<ul class="roster">{roster}</ul></div></section>
</main>"""


def main() -> None:
    (DOCS / "tracks").mkdir(parents=True, exist_ok=True)
    (DOCS / ".nojekyll").write_text("")

    # report
    rsrc = ROOT / "synth/FINAL-REPORT.md"
    title, body, h2 = md_doc(rsrc)
    kb = round(rsrc.stat().st_size / 1024)
    head = (f'<p class="tag"><i>W8</i> Synthesis of seven tracks</p><h1>{title}</h1>'
            f'<p class="meta">{len(h2)} sections, {kb} KB of markdown. Every claim carries a '
            '<code>path:line</code> at a pinned commit or a source id; inference is tagged [INFERENCE], '
            'unchecked items [UNVERIFIED].</p>'
            '<p class="meta">Superseded where it conflicts with the <a href="report-v2.html">v2 report</a>, an audit of '
            'this synthesis written the same day. This page stays as the record of the seven-track run.</p>')
    (DOCS / "report.html").write_text(
        page(f"{re.sub('<[^>]+>', '', title)} | agent-studio",
             doc_page(head, body, h2, rail_extra=track_rail("tracks/", "report")),
             current="tracks", desc=f"The final synthesis of the agent-studio research run: {len(h2)} sections, 12 ADRs.",
             tail=footer("") + TOC_JS),
        encoding="utf-8",
    )

    # v2 report and its pt-BR summary; annotated figures are copied next to the pages
    v2 = ROOT / "v2"
    figs = DOCS / "assets" / "v2"
    figs.mkdir(parents=True, exist_ok=True)

    def fig(m: re.Match) -> str:
        alt, name = m.group(1), m.group(2)
        src = v2 / "shots" / "annotated" / name
        (figs / name).write_bytes(src.read_bytes())
        wh = jpeg_size(src)
        dims = f' width="{wh[0]}" height="{wh[1]}"' if wh else ""
        return (f'<a class="fig" href="assets/v2/{name}"><img alt="{alt}" src="assets/v2/{name}"{dims} '
                f'loading="lazy" decoding="async"></a><span class="figcap" aria-hidden="true">{alt}</span>')

    vsrc = v2 / "FINAL-REPORT.md"
    title, body, h2 = md_doc(vsrc)
    body = re.sub(r'<img alt="([^"]*)" src="shots/annotated/([^"/]+)"\s*/?>', fig, body)
    anchors = {int(m.group(1)): i for i, n in h2 if (m := re.match(r"(\d+)\.", n))}
    kb = round(vsrc.stat().st_size / 1024)
    head = (f'<p class="tag" style="--c:#7FE3D3"><i>v2</i> Audit of the seven-track study</p><h1>{title}</h1>'
            f'<p class="meta">{len(h2)} sections, {kb} KB of markdown, written 2026-12-02. It supersedes the '
            '<a href="report.html">v1 report</a> where they conflict. File paths in the text are relative to '
            f'<a href="{REPO}/tree/main/v2"><code>v2/</code></a> in the repository; each claim carries a file and line, '
            'a URL with its access date, or an [INFERENCE] or [UNVERIFIED] tag.</p>'
            '<p class="meta"><a href="resumo.html" hreflang="pt-BR" lang="pt-BR">Resumo em português</a></p>')
    (DOCS / "report-v2.html").write_text(
        page(f"{re.sub('<[^>]+>', '', title)} | agent-studio",
             doc_page(head, body, h2, rail_extra=track_rail("tracks/", "report-v2")),
             current="report", desc="The v2 report of the agent-studio study: market map, a 51-screenshot teardown, "
             "developer pains, product thesis, measurements on a real KMP app, 17 ADR verdicts and 26 errata.",
             tail=footer("") + TOC_JS),
        encoding="utf-8",
    )
    title, body, h2r = md_doc(v2 / "RESUMO.md")
    head = (f'<p class="tag" style="--c:#7FE3D3"><i>v2</i> Resumo em português</p><h1>{title}</h1>'
            '<p class="meta">O relatório completo, em inglês, está em <a href="report-v2.html" hreflang="en">'
            'report-v2</a>. Os caminhos de arquivo citados ficam em '
            f'<a href="{REPO}/tree/main/v2"><code>v2/</code></a> no repositório.</p>')
    (DOCS / "resumo.html").write_text(
        page(f"{re.sub('<[^>]+>', '', title)} | agent-studio",
             doc_page(head, body, h2r, labels=("Nesta página", "Sumário")),
             current="resumo", desc="Resumo em português do estudo v2 do agent-studio: tese, medições, decisões, "
             "modelo de negócio, esforço e riscos.", tail=footer("") + TOC_JS, lang="pt-BR"),
        encoding="utf-8",
    )

    # tracks
    for k, t in enumerate(TRACKS):
        tid, num, name, topic, color, model, question, _ = t
        title, body, h2 = md_doc(ROOT / tid / "REPORT.md")
        head = (f'<p class="tag" style="--c:{color}"><i>{num}</i> Track {name}: {html.escape(topic)}</p>'
                f'<h1>{title}</h1><p class="meta">Question: {html.escape(question)} Worker model: {model}.</p>')
        prev = TRACKS[k - 1] if k > 0 else None
        nxt = TRACKS[k + 1] if k + 1 < len(TRACKS) else None
        pager = f'<a href="{prev[0]}.html"><small>Previous track</small>{prev[1]} {prev[2]}</a>' if prev else ""
        pager += (f'<a class="next" href="{nxt[0]}.html"><small>Next track</small>{nxt[1]} {nxt[2]}</a>' if nxt else
                  '<a class="next" href="../report.html"><small>Next</small>W8 final report</a>')
        (DOCS / "tracks" / f"{tid}.html").write_text(
            page(f"{num} {name}: {topic} | agent-studio",
                 doc_page(head, body, h2, rail_extra=track_rail("", tid), pager=pager),
                 prefix="../", current="tracks", desc=f"Track report {num} {name}: {question}",
                 tail=footer("../") + TOC_JS),
            encoding="utf-8",
        )

    # prototype exhibit: the mockup is embedded whole through srcdoc, so /mockup.html stays one file
    mock = (ROOT / "apps/macos/mockup/index.html").read_text(encoding="utf-8")
    exhibit = f"""<main id="main" class="wall">
<section class="board exhibit" aria-labelledby="ex-h"><div class="bd"><div>
<h1 id="ex-h">The prototype</h1>
<p>Tombolo as a macOS window: chat, an Agent area (instructions, skills, plugins, MCP), Bots, an inspector with
changes, files, Gradle tasks, a browser and a device panel, and settings. Try a message in any conversation, press
Cmd/Ctrl+K, run the app on an iPhone or Android frame, or switch theme and language (pt-BR, en, es, zh-CN). Project
files are the real JetBrains/kotlinconf-app; conversations, runs, costs, skills, plugins and bots are demonstration data.</p></div>
<button class="btn chalk" type="button" data-full aria-pressed="false">{EXPAND}Full window</button></div>
<div class="stage"><div class="win"><iframe title="Tombolo prototype" srcdoc="{html.escape(mock, quote=True)}"></iframe></div>
<button class="btn primary exit" type="button" data-full aria-pressed="false">Exit full window</button></div></section>
</main>"""
    (DOCS / "mockup.html").write_text(
        page("Prototype: Tombolo | agent-studio", exhibit, current="mockup",
             desc="Interactive macOS prototype of Tombolo, embedded whole.", tail=footer("") + STAGE_JS),
        encoding="utf-8",
    )

    (DOCS / "assets" / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    (DOCS / "index.html").write_text(
        page("agent-studio: seven AI researchers, one blackboard, one verdict", build_index(mock, anchors),
             tail=footer("")),
        encoding="utf-8",
    )
    print("docs built:", sorted(p.name for p in DOCS.iterdir()))


if __name__ == "__main__":
    main()
