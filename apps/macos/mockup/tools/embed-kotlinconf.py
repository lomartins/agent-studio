#!/usr/bin/env python3
"""Embed the real JetBrains/kotlinconf-app tree and a set of real source files into
apps/macos/mockup/index.html, between the <script id="kc-data"> markers.

Usage: python3 embed-kotlinconf.py [/path/to/kotlinconf-app]
Default source: .tmp/kotlinconf-app (git clone --depth 1 https://github.com/JetBrains/kotlinconf-app).
"""
import difflib, json, os, re, subprocess, sys
from pathlib import Path

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent / ".tmp" / "kotlinconf-app"))
HTML = Path(__file__).resolve().parent.parent / "index.html"
PKG = "org/jetbrains/kotlinconf"

KEEP_EXT = {".kt", ".kts", ".toml", ".properties", ".swift", ".md", ".json", ".xml"}
SKIP_DIRS = {".git", "build", ".gradle", ".idea", "kotlin-js-store", "docs", "composeResources",
             "resources", "res", "Assets.xcassets", "Preview Content", "AppIcon.icon",
             "KotlinMultiplatformLinkedPackage", "KotlinConf.xcworkspace", "KotlinConf.xcodeproj",
             "xcshareddata"}
ROOT_ONLY = {"app", "backend", "core", "gradle", "build.gradle.kts", "settings.gradle.kts",
             "gradle.properties", "README.md", "app.json"}

# Files whose real content ships inside the mockup (capped).
EMBED = {
    "build.gradle.kts": 200,
    "settings.gradle.kts": 200,
    "gradle/libs.versions.toml": 70,
    "core/build.gradle.kts": 200,
    "app/shared/build.gradle.kts": 200,
    f"core/src/commonMain/kotlin/{PKG}/SharedModel.kt": 400,
    f"app/shared/src/commonMain/kotlin/{PKG}/ConferenceService.kt": 700,
    f"app/shared/src/commonMain/kotlin/{PKG}/screens/ScheduleViewModel.kt": 400,
    f"app/shared/src/commonMain/kotlin/{PKG}/network/ApplicationApi.kt": 200,
    f"app/shared/src/commonMain/kotlin/{PKG}/utils/Search.kt": 200,
    f"app/shared/src/commonMain/kotlin/{PKG}/storage/ApplicationStorage.kt": 200,
    f"backend/src/main/kotlin/{PKG}/backend/RoutesModule.kt": 200,
    f"backend/src/main/kotlin/{PKG}/backend/routes/VotingRoutes.kt": 300,
}

AGENT_FILE = f"app/shared/src/commonMain/kotlin/{PKG}/screens/ScheduleViewModel.kt"


def build_tree(base: Path, rel=""):
    nodes = []
    for p in sorted(base.iterdir(), key=lambda x: (x.is_file(), x.name.lower())):
        r = f"{rel}/{p.name}" if rel else p.name
        if not rel and p.name not in ROOT_ONLY:
            continue
        if p.is_dir():
            if p.name in SKIP_DIRS or p.name.startswith("."):
                continue
            kids = build_tree(p, r)
            if kids:
                nodes.append({"n": p.name, "p": r, "k": kids})
        elif p.suffix in KEEP_EXT or p.name.endswith(".gradle.kts"):
            lines = sum(1 for _ in p.open(errors="ignore"))
            nodes.append({"n": p.name, "p": r, "l": lines})
    return nodes


def compact(nodes):
    """Android Studio 'compact middle packages': collapse single-child dir chains."""
    out = []
    for n in nodes:
        if "k" in n:
            while len(n["k"]) == 1 and "k" in n["k"][0] and n["n"] not in ("src",):
                c = n["k"][0]
                sep = "." if n["n"] in ("org", "org.jetbrains") or n["n"].startswith("org.") else "/"
                n = {"n": n["n"] + sep + c["n"], "p": c["p"], "k": c["k"]}
            n["k"] = compact(n["k"])
        out.append(n)
    return out


def read(rel, cap):
    t = (SRC / rel).read_text(errors="ignore").splitlines()
    return "\n".join(t[:cap]) + ("\n// … (mockup shows the first %d of %d lines)" % (cap, len(t)) if len(t) > cap else "")


def agent_change(before: str) -> str:
    """The run's proposed change: one empty-state per day instead of one per time slot."""
    after = before
    old_loop = """                    val validTalks = if (isBookmarkedOnly) allTalks.filter { it.isFavorite } else allTalks
                    validTalks.forEach { session ->
                        add(SessionItem(session))
                    }

                    if (last() is TimeSlotTitleItem && isBookmarkedOnly) {
                        add(NoBookmarksItem(id = "empty-${timeSlot.startsAt}"))
                    }
"""
    new_loop = """                    val validTalks = visibleTalks(allTalks, isBookmarkedOnly)
                    if (validTalks.isEmpty() && serviceEvents.isEmpty() && isBookmarkedOnly) {
                        removeAt(lastIndex) // Drop the empty slot title; the day gets one notice
                    } else {
                        validTalks.forEach { session -> add(SessionItem(session)) }
                    }
"""
    assert old_loop in after, "ScheduleViewModel changed upstream; update agent_change()"
    after = after.replace(old_loop, new_loop)
    old_day_end = """                    if (!seenPastSlot) { // No slots were in the past yet
                        if (timeSlot.endsAt < now) { // This slot is in the past!
                            seenPastSlot = true
                        }
                    }
                }
"""
    new_day_end = old_day_end + """
                if (isBookmarkedOnly && last() is DayHeaderItem) {
                    add(NoBookmarksItem(id = "empty-${day.date}"))
                }
"""
    assert old_day_end in after
    after = after.replace(old_day_end, new_day_end, 1)
    helper_anchor = "    private class MatchResult("
    helper = '''    /**
     * Returns the talks of a time slot that the schedule should list.
     *
     * Service events are never filtered here; callers render them separately.
     *
     * @param talks the non-service sessions of one time slot, in schedule order.
     * @param isBookmarkedOnly when true, keeps only sessions the user marked as favorite.
     * @return the talks to render, possibly empty.
     */
    private fun visibleTalks(
        talks: List<SessionCardView>,
        isBookmarkedOnly: Boolean,
    ): List<SessionCardView> =
        if (isBookmarkedOnly) talks.filter { it.isFavorite } else talks

'''
    assert helper_anchor in after
    after = after.replace(helper_anchor, helper + helper_anchor, 1)
    return after


def diff_rows(before: str, after: str):
    rows = []
    a, b = before.splitlines(), after.splitlines()
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            rows += [["c", s] for s in a[i1:i2]]
        else:
            rows += [["d", s] for s in a[i1:i2]]
            rows += [["a", s] for s in b[j1:j2]]
    return rows


def main():
    if not SRC.exists():
        sys.exit(f"missing {SRC}; clone https://github.com/JetBrains/kotlinconf-app there first")
    sha = subprocess.run(["git", "-C", str(SRC), "rev-parse", "--short", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    tree = compact(build_tree(SRC))
    files = {rel: read(rel, cap) for rel, cap in EMBED.items() if (SRC / rel).exists()}
    before = (SRC / AGENT_FILE).read_text()
    data = {"sha": sha, "tree": tree, "files": files,
            "diff": {AGENT_FILE: diff_rows(before, agent_change(before))}}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = HTML.read_text()
    pat = re.compile(r'(<script id="kc-data" type="application/json">)(.*?)(</script>)', re.S)
    if not pat.search(html):
        sys.exit("kc-data marker not found in index.html")
    HTML.write_text(pat.sub(lambda m: m.group(1) + blob + m.group(3), html, count=1))
    count = sum(1 for _ in re.finditer(r'"l":', json.dumps(tree)))
    print(f"embedded sha={sha} tree_files={count} embedded={len(files)} bytes={len(blob)}")


if __name__ == "__main__":
    main()
