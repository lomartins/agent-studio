#!/usr/bin/env python3
"""Crawl Apple's HIG (DocC JSON) plus a few developer docs into markdown and a rule index.

Usage: hig_crawl.py OUTDIR
Writes OUTDIR/raw/<slug>.json, OUTDIR/md/<slug>.md, OUTDIR/INDEX.md and OUTDIR/rules.jsonl.
A rule is a paragraph that opens with a bold sentence (the HIG's guideline style), with its page,
section anchor and platform (from "Platform considerations" subsections).
"""
import json, re, sys, time, pathlib, urllib.request, concurrent.futures as cf

DATA, WEB = "https://developer.apple.com/tutorials/data", "https://developer.apple.com"
HIG = "/design/human-interface-guidelines"
DEV = ["/documentation/TechnologyOverviews/adopting-liquid-glass", "/documentation/TechnologyOverviews/liquid-glass",
       "/documentation/swiftui/applying-liquid-glass-to-custom-views",
       "/documentation/swiftui/landmarks-building-an-app-with-liquid-glass",
       "/documentation/appkit/nsglasseffectview", "/documentation/swiftui/scrolledgeeffectstyle"]
out = pathlib.Path(sys.argv[1]); (out / "raw").mkdir(parents=True, exist_ok=True); (out / "md").mkdir(exist_ok=True)


def fetch(path):
    for p in dict.fromkeys([path.lower(), path]):
        for _ in range(3):
            try:
                req = urllib.request.Request(DATA + p + ".json", headers={"User-Agent": "Mozilla/5.0"})
                return json.load(urllib.request.urlopen(req, timeout=30))
            except urllib.error.HTTPError as e:
                if e.code == 404: break
                time.sleep(2)
            except Exception:
                time.sleep(2)
    return None


def img(r):
    v = sorted(r.get("variants", []), key=lambda x: ("2x" not in x.get("traits", []), "dark" in x.get("traits", [])))
    u = v[0]["url"] if v else ""
    return WEB + u if u.startswith("/") else u


def inl(items, refs):
    s = ""
    for x in items or []:
        t = x.get("type")
        if t == "text": s += x.get("text", "")
        elif t in ("strong", "inlineHead"): s += "**" + inl(x.get("inlineContent"), refs).strip() + "**"
        elif t in ("emphasis", "newTerm"): s += "_" + inl(x.get("inlineContent"), refs) + "_"
        elif t == "codeVoice": s += "`" + x.get("code", "") + "`"
        elif t == "reference":
            r = refs.get(x.get("identifier"), {}); u = r.get("url", "")
            title = x.get("overridingTitle") or r.get("title") or x.get("identifier", "").split("/")[-1]
            s += f"[{title}]({WEB + u if u.startswith('/') else u})" if u else title
        elif t == "link": s += f"[{x.get('title') or x.get('destination')}]({x.get('destination')})"
        elif t == "image": r = refs.get(x.get("identifier"), {}); s += f"![{r.get('alt', '')}]({img(r)})"
        elif "inlineContent" in x: s += inl(x["inlineContent"], refs)
    return s


def blk(bs, refs):
    o = []
    for b in bs or []:
        t = b.get("type")
        if t == "heading": o.append("#" * min(b.get("level", 2), 6) + " " + b.get("text", ""))
        elif t in ("paragraph", "small"): o.append(inl(b.get("inlineContent"), refs))
        elif t in ("unorderedList", "orderedList"):
            o.append("\n".join(("- " if t == "unorderedList" else f"{i + 1}. ") + blk(it.get("content"), refs).strip().replace("\n", "\n  ")
                               for i, it in enumerate(b.get("items", []))))
        elif t == "table":
            rows = [[blk(c, refs).replace("\n", " ").strip() for c in row] for row in b.get("rows", [])]
            if rows: o.append("\n".join(["| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0])] + ["| " + " | ".join(r) + " |" for r in rows[1:]]))
        elif t == "aside": o.append("> **" + str(b.get("name") or b.get("style", "note")).title() + ":** " + blk(b.get("content"), refs).replace("\n", "\n> "))
        elif t == "codeListing": o.append("```" + (b.get("syntax") or "") + "\n" + "\n".join(b.get("code", [])) + "\n```")
        elif t == "row": o += [blk(c.get("content"), refs) for c in b.get("columns", [])]
        elif t == "tabNavigator": o += [f"**[{tb.get('title')}]**\n\n" + blk(tb.get("content"), refs) for tb in b.get("tabs", [])]
        elif t == "termList": o += [f"- **{inl(it['term']['inlineContent'], refs)}**: " + blk(it['definition']['content'], refs) for it in b.get("items", [])]
        elif t == "links": o += [f"- [{refs.get(i, {}).get('title')}]({WEB}{refs.get(i, {}).get('url', '')})" for i in b.get("items", [])]
        elif t == "image": r = refs.get(b.get("identifier"), {}); o.append(f"![{r.get('alt', '')}]({img(r)})")
        elif t == "video": o.append(f"[video: {refs.get(b.get('identifier'), {}).get('alt', '')}]")
        elif t == "thematicBreak": o.append("---")
        elif "content" in b: o.append(blk(b["content"], refs))
        elif "inlineContent" in b: o.append(inl(b["inlineContent"], refs))
    return "\n\n".join(x for x in o if x and x.strip())


def walk_rules(bs, refs, page, ctx, acc):
    for b in bs or []:
        t = b.get("type")
        if t == "heading":
            lv, txt = b.get("level", 2), b.get("text", "")
            if lv <= 2: ctx.update(h2=txt, h3="", anchor=b.get("anchor", ""), platform="all" if txt != "Platform considerations" else "")
            else: ctx.update(h3=txt, anchor=b.get("anchor", ""), platform=txt if ctx["h2"] == "Platform considerations" else ctx["platform"])
        elif t == "paragraph":
            ic = b.get("inlineContent") or []
            if ic and ic[0].get("type") == "strong":
                acc.append({"id": f"{page['slug']}:{len(acc) + 1}", "page": page["slug"], "title": page["title"],
                            "section": " > ".join(x for x in (ctx["h2"], ctx["h3"]) if x), "platform": ctx["platform"] or "all",
                            "rule": inl(ic[0].get("inlineContent"), refs).strip(), "text": re.sub(r"\s+", " ", inl(ic, refs)).strip(),
                            "url": f"{WEB}{page['path']}#{ctx['anchor']}" if ctx["anchor"] else WEB + page["path"]})
        elif t in ("unorderedList", "orderedList"):
            for it in b.get("items", []): walk_rules(it.get("content"), refs, page, ctx, acc)
        elif t == "aside" or "content" in b: walk_rules(b.get("content"), refs, page, ctx, acc)


def changed(d):
    for sec in d.get("primaryContentSections", []):
        cs = sec.get("content") or []
        for i, b in enumerate(cs):
            if b.get("type") == "heading" and b.get("text") == "Change log":
                for nb in cs[i + 1:]:
                    if nb.get("type") == "table" and len(nb.get("rows", [])) > 1:
                        return blk(nb["rows"][1][0], {}).strip()
    return ""


pages, rules, seen, queue = {}, [], set(), [HIG] + DEV
with cf.ThreadPoolExecutor(6) as ex:
    while queue:
        batch = [p for p in dict.fromkeys(queue) if p.lower() not in seen]; queue = []
        for p in batch: seen.add(p.lower())
        for p, d in zip(batch, ex.map(fetch, batch)):
            if not d: print("MISS", p); continue
            refs, slug = d.get("references", {}), p.rstrip("/").split("/")[-1].lower() or "index"
            if p.startswith("/documentation"): slug = "dev-" + slug
            title = d.get("metadata", {}).get("title", slug)
            (out / "raw" / f"{slug}.json").write_text(json.dumps(d))
            body = blk([c for s in d.get("primaryContentSections", []) if s.get("kind") == "content" for c in s.get("content", [])], refs)
            topics = "\n".join(f"- [{refs.get(i, {}).get('title')}]({WEB}{refs.get(i, {}).get('url', '')})"
                               for ts in d.get("topicSections", []) for i in ts.get("identifiers", []))
            md = f"# {title}\n\nSource: {WEB}{p} (fetched {time.strftime('%Y-%m-%d')})\n\n{inl(d.get('abstract'), refs)}\n\n{body}\n" + (f"\n## Topics\n\n{topics}\n" if topics else "")
            (out / "md" / f"{slug}.md").write_text(md)
            page = {"slug": slug, "title": title, "path": p}
            acc = []
            for s in d.get("primaryContentSections", []):
                walk_rules(s.get("content"), refs, page, {"h2": "", "h3": "", "anchor": "", "platform": "all"}, acc)
            rules += acc
            pages[slug] = {**page, "changed": changed(d), "chars": len(md), "rules": len(acc), "macos": "### macOS" in md or "macOS" in title}
            if p.startswith(HIG):
                for r in refs.values():
                    u = r.get("url", "")
                    if r.get("type") == "topic" and u.startswith(HIG + "/") and "#" not in u: queue.append(u)
json.dump(pages, open(out / "pages.json", "w"), indent=1)
with open(out / "rules.jsonl", "w") as f:
    for r in rules: f.write(json.dumps(r, ensure_ascii=False) + "\n")
rows = sorted(pages.values(), key=lambda x: x["slug"])
(out / "INDEX.md").write_text("# HIG corpus index\n\n| slug | title | last change | rules | chars |\n|---|---|---|---|---|\n" +
                              "\n".join(f"| {r['slug']} | {r['title']} | {r['changed']} | {r['rules']} | {r['chars']} |" for r in rows) + "\n")
print(f"pages {len(pages)} rules {len(rules)}")
