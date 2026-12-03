#!/usr/bin/env python3
"""Embed the real JetBrains/kotlinconf-app tree, a set of real source files, and the two seeded agent change sets
(real files at the pinned sha, edited by the transforms below) into src/kc-data.json. tools/build-mockup.py then
inlines that JSON into apps/macos/mockup/index.html as <script id="kc-data">.

Usage: python3 embed-kotlinconf.py [/path/to/kotlinconf-app]
Default source: .tmp/kotlinconf-app (git clone https://github.com/JetBrains/kotlinconf-app; git checkout 146e891).
"""
import difflib, json, os, re, subprocess, sys
from pathlib import Path

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent / ".tmp" / "kotlinconf-app"))
HTML = Path(__file__).resolve().parent.parent / "index.html"
OUT = HTML.parent / "src" / "kc-data.json"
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
    "gradle/libs.versions.toml": 140,
    "gradle.properties": 60,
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
    # files of the "room name on the session card" turn (review grouped by source set)
    f"app/shared/src/commonMain/kotlin/{PKG}/SessionCardView.kt": 120,
    f"app/shared/src/commonMain/kotlin/{PKG}/MapHandler.kt": 60,
    f"app/shared/src/androidMain/kotlin/{PKG}/MapHandler.android.kt": 60,
    f"app/shared/src/iosMain/kotlin/{PKG}/MapHandler.ios.kt": 60,
    f"app/shared/src/jvmMain/kotlin/{PKG}/MapHandler.jvm.kt": 60,
    f"app/shared/src/webMain/kotlin/{PKG}/MapHandler.web.kt": 60,
    f"app/ui-components/src/commonMain/kotlin/{PKG}/ui/components/TalkCard.kt": 200,
}

DECL = re.compile(r"^\s*(?:@\w+\s+)*(?:(?:public|internal|private)\s+)?(expect|actual)\s+(?:\w+\s+)*?"
                  r"(fun|class|val|var|object|interface|typealias)\s+(?:<[^>]*>\s*)?(?:[\w.]+\.)?(\w+)", re.M)


def project_index():
    """Grounding facts read from the repo itself: catalog versions, library count, expect/actual pairs."""
    toml = (SRC / "gradle/libs.versions.toml").read_text(errors="ignore")
    section, versions, libs = None, {}, 0
    for line in toml.splitlines():
        s = line.strip()
        if s.startswith("["):
            section = s.strip("[]")
        elif "=" in s and not s.startswith("#"):
            k, v = (x.strip() for x in s.split("=", 1))
            if section == "versions":
                versions[k] = v.strip('"')
            elif section == "libraries":
                libs += 1
    expects, actuals, sets = {}, {}, set()
    for p in SRC.rglob("*.kt"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        rel = p.relative_to(SRC).as_posix()
        m = re.search(r"/src/([A-Za-z]+)/", "/" + rel)
        if m:
            sets.add(m.group(1))
        for kind, _, name in DECL.findall(p.read_text(errors="ignore")):
            (expects if kind == "expect" else actuals).setdefault(name, []).append(rel)
    pairs = {n: {"expect": f[0], "actual": sorted(set(actuals[n]))} for n, f in expects.items() if n in actuals}
    keep = ("kotlin", "compose-multiplatform", "agp", "kotlinx-coroutines", "ktor", "metro")
    return {"versions": {k: versions[k] for k in keep if k in versions}, "libraries": libs,
            "expectActual": len(pairs), "actuals": sum(len(v["actual"]) for v in pairs.values()),
            "pairs": pairs, "sourceSets": sorted(sets)}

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


MAP = f"app/shared/src/{{}}/kotlin/{PKG}/MapHandler{{}}.kt"
TALK = f"app/ui-components/src/commonMain/kotlin/{PKG}/ui/components/TalkCard.kt"
SCHED = f"app/shared/src/commonMain/kotlin/{PKG}/screens/ScheduleScreen.kt"
TEST = f"app/shared/src/commonTest/kotlin/{PKG}/VenueQueryTest.kt"
BUILD = "app/shared/build.gradle.kts"


def sub(text: str, old: str, new: str, path: str) -> str:
    assert old in text, f"{path} changed upstream; update room_change()"
    return text.replace(old, new, 1)


def room_change():
    """Run #16's change set: tapping the room on a session card opens the venue map, on every platform.

    Edits real files at the pinned sha (one expect/actual family, a Compose card, a test and a build file),
    so the review card's counts come from real diffs. Returns {path: (before, after)}; before is "" for a new file.
    """
    out = {}
    p = MAP.format("commonMain", "")
    b = (SRC / p).read_text()
    a = sub(b, "    fun openNavigation(address: String)\n}\n",
            "    fun openNavigation(address: String)\n\n"
            "    /** Opens the venue map at [room]; each platform uses its own maps app. */\n"
            "    fun openRoom(room: String)\n}\n\n"
            "/**\n * Builds the maps query for a room inside the conference venue.\n *\n"
            " * @param room the room name as shown on the session card, for example \"Auditorium 14\".\n"
            " * @return the query text, venue first, so maps apps resolve the building before the room.\n */\n"
            "fun venueQuery(room: String): String = \"KotlinConf venue, ${room.trim()}\"\n", p)
    out[p] = (b, a)
    for s, suffix, enc in (("androidMain", ".android", "Uri.encode(venueQuery(room))"),
                           ("iosMain", ".ios", None), ("jvmMain", ".jvm", None), ("webMain", ".web", None)):
        p = MAP.format(s, suffix)
        b = (SRC / p).read_text()
        last = b.rstrip("\n").rsplit("\n}", 1)
        body = "\n\n    override fun openRoom(room: String) = openNavigation(venueQuery(room))\n}"
        if s == "androidMain":
            body = ("\n\n    override fun openRoom(room: String) {\n        val query = " + str(enc) + "\n"
                    "        context.startActivity(Intent(Intent.ACTION_VIEW, \"geo:0,0?q=$query\".toUri()).apply {\n"
                    "            flags = Intent.FLAG_ACTIVITY_NEW_TASK\n        })\n    }\n}")
        if s == "webMain":  # the trailing helper sits after the object; insert before the object's closing brace
            a = sub(b, "        window.open(url, WindowTarget._blank)\n    }\n}\n",
                    "        window.open(url, WindowTarget._blank)\n    }" + body + "\n", p)
        else:
            a = last[0] + body + "\n"
        out[p] = (b, a)
    b = (SRC / TALK).read_text()
    a = sub(b, "    status: TalkStatus,\n    onClick: () -> Unit,\n    feedbackContent: (@Composable () -> Unit)?,\n"
               "    modifier: Modifier = Modifier,\n) {",
            "    status: TalkStatus,\n    onClick: () -> Unit,\n    feedbackContent: (@Composable () -> Unit)?,\n"
            "    modifier: Modifier = Modifier,\n    onLocationClick: (() -> Unit)? = null,\n) {", TALK)
    a = sub(a, "            lightning = lightning,\n            time = time,\n        )\n        AnimatedVisibility(",
            "            lightning = lightning,\n            time = time,\n            onLocationClick = onLocationClick,\n"
            "        )\n        AnimatedVisibility(", TALK)
    a = sub(a, "    lightning: Boolean,\n    time: String,\n) {\n    Row(",
            "    lightning: Boolean,\n    time: String,\n    onLocationClick: (() -> Unit)? = null,\n) {\n    Row(", TALK)
    a = sub(a, "        Text(\n            text = location,\n            style = KotlinConfTheme.typography.text2,\n"
               "            color = textColor,\n        )",
            "        Text(\n            text = location,\n            style = KotlinConfTheme.typography.text2,\n"
            "            color = textColor,\n            modifier = if (onLocationClick != null) {\n"
            "                Modifier.clickable(role = Role.Button, onClick = onLocationClick)\n"
            "            } else Modifier,\n        )", TALK)
    if "import androidx.compose.ui.semantics.Role\n" not in a:
        a = sub(a, "import androidx.compose.ui.semantics.heading\n",
                "import androidx.compose.ui.semantics.Role\nimport androidx.compose.ui.semantics.heading\n", TALK)
    out[TALK] = (b, a)
    b = (SRC / SCHED).read_text()
    a = sub(b, "import org.jetbrains.kotlinconf.HideKeyboardOnDragHandler\n",
            "import org.jetbrains.kotlinconf.HideKeyboardOnDragHandler\nimport org.jetbrains.kotlinconf.LocalMapHandler\n", SCHED)
    a = sub(a, "        location = session.locationLine,\n",
            "        location = session.locationLine,\n"
            "        onLocationClick = { mapHandler.openRoom(session.locationLine) },\n", SCHED)
    a = sub(a, "    val status = when (session.state) {\n        SessionState.Live -> TalkStatus.Live\n",
            "    val mapHandler = LocalMapHandler.current\n"
            "    val status = when (session.state) {\n        SessionState.Live -> TalkStatus.Live\n", SCHED)
    out[SCHED] = (b, a)
    out[TEST] = ("", "package org.jetbrains.kotlinconf\n\nimport kotlin.test.Test\nimport kotlin.test.assertContains\n"
                     "import kotlin.test.assertEquals\n\nclass VenueQueryTest {\n    @Test\n"
                     "    fun roomComesAfterTheVenue() {\n        val q = venueQuery(\"Auditorium 14\")\n"
                     "        assertEquals(\"KotlinConf venue, Auditorium 14\", q)\n    }\n\n    @Test\n"
                     "    fun roomIsTrimmed() {\n        assertContains(venueQuery(\"  Room 1 \"), \", Room 1\")\n    }\n}\n")
    b = (SRC / BUILD).read_text()
    a = sub(b, "        \"kotlin.test.assertNotNull\",\n",
            "        \"kotlin.test.assertNotNull\",\n        \"kotlin.test.assertContains\",\n", BUILD)
    out[BUILD] = (b, a)
    return out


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
    sha = subprocess.run(["git", "-C", str(SRC), "rev-parse", "--short=7", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    tree = compact(build_tree(SRC))
    files = {rel: read(rel, cap) for rel, cap in EMBED.items() if (SRC / rel).exists()}
    before = (SRC / AGENT_FILE).read_text()
    changes = {"t14": {AGENT_FILE: diff_rows(before, agent_change(before))},
               "t16": {p: diff_rows(b, a) for p, (b, a) in room_change().items()}}
    data = {"sha": sha, "tree": tree, "files": files, "changes": changes, "index": project_index()}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(blob + "\n", encoding="utf-8")
    count = sum(1 for _ in re.finditer(r'"l":', json.dumps(tree)))
    print(f"embedded sha={sha} tree_files={count} embedded={len(files)} changed={len(changes['t16'])} bytes={len(blob)}"
          f" -> {OUT.relative_to(HTML.parent)}; now run tools/build-mockup.py")


if __name__ == "__main__":
    main()
