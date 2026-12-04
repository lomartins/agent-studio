#!/usr/bin/env python3
"""Static inventory for the mockup sources: CSS classes used in JS but not styled, and i18n keys used in JS but
missing from a locale. Dynamic keys (t("p_" + x)) are listed as prefixes with the keys that exist for them.
Run: python3 inventory.py [css|i18n|all]"""
import json, re, sys, pathlib
M = pathlib.Path.home() / "research/agent-studio/apps/macos/mockup/src"
JS = {p.stem: p.read_text() for p in sorted((M / "js").glob("*.js"))}

def css_defined():
    css = (M / "styles.css").read_text() + (M / "themes.css").read_text()
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return set(re.findall(r"\.(-?[A-Za-z_][\w-]*)", re.sub(r"url\([^)]*\)|\d+\.\d+", "", css)))

def css_used(src):
    used = set()
    for m in re.finditer(r'class(?:Name)?\s*[=:]\s*\\?"([^"]*)"', src):
        s = re.sub(r"\$\{(?:[^{}]|\{[^{}]*\})*\}", " ", m.group(1))
        used |= {c for c in s.split() if re.fullmatch(r"-?[A-Za-z_][\w-]*", c)}
    for m in re.finditer(r'class(?:Name)?=\\?"[^"]*\$\{[^}]*?\?\s*"([\w -]*)"\s*:\s*"([\w -]*)"', src):
        used |= set((m.group(1) + " " + m.group(2)).split())
    for m in re.finditer(r'classList\.(?:add|remove|toggle|contains)\(\s*"([\w-]+)"', src):
        used.add(m.group(1))
    for m in re.finditer(r'(?:\$\$?|closest|querySelector(?:All)?|matches)\(\s*[`"\']([^`"\']+)[`"\']', src):
        used |= set(re.findall(r"\.(-?[A-Za-z_][\w-]*)", m.group(1)))
    return used

def i18n():
    loc = {p.stem: json.loads(p.read_text()) for p in (M / "i18n").glob("*.json")}
    base = loc["pt-BR"]
    used, pref = {}, {}
    for f, src in JS.items():
        for k in re.findall(r'\bt\(\s*"([\w.-]+)"\s*[,)]', src):
            used.setdefault(k, set()).add(f)
        for k in re.findall(r'\bt\(\s*"([\w.-]+)"\s*\+', src) + re.findall(r'\bt\(\s*`([\w.-]+)\$\{', src):
            pref.setdefault(k, set()).add(f)
        # keys passed through helpers: t(cond ? "a" : "b")
        for a, b in re.findall(r'\bt\(\s*[^()"]*\?\s*"([\w.-]+)"\s*:\s*"([\w.-]+)"', src):
            used.setdefault(a, set()).add(f); used.setdefault(b, set()).add(f)
    miss = {k: sorted(v) for k, v in used.items() if k not in base}
    print(f"i18n: {len(used)} literal keys used, {len(miss)} missing from pt-BR")
    byf = {}
    for k, fs in sorted(miss.items()):
        for f in fs: byf.setdefault(f, []).append(k)
    for f, ks in sorted(byf.items()): print(f"  {f} ({len(ks)}): {' '.join(ks)}")
    print("dynamic prefixes (existing keys):")
    for p, fs in sorted(pref.items()):
        have = sorted(k for k in base if k.startswith(p))
        print(f"  {p}* [{','.join(sorted(fs))}] -> {len(have)}: {' '.join(have)[:300]}")
    for name, d in sorted(loc.items()):
        if name == "pt-BR": continue
        gap = sorted(set(base) - set(d)); extra = sorted(set(d) - set(base))
        print(f"  {name}: {len(d)} keys; missing vs pt-BR {len(gap)}; extra {len(extra)}")

def css():
    have = css_defined()
    tot = 0
    for f, src in JS.items():
        miss = sorted(css_used(src) - have)
        tot += len(miss)
        if miss: print(f"css {f} ({len(miss)}): {' '.join(miss)}")
    print(f"css: {tot} class names used in JS without a rule")

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("css", "all"): css()
    if what in ("i18n", "all"): i18n()
