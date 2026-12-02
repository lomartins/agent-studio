#!/usr/bin/env python3
"""i18n consistency test: identical keys, identical ICU placeholders, no empty values, plural `other` form."""
import json, re, sys
from pathlib import Path

DIR = Path(__file__).resolve().parents[4] / "locales"  # repo-root locales/ (apps/macos/mockup/src -> root)
LOCALES = sorted(p.stem for p in DIR.glob("*.json"))  # every file in locales/ is tested
PLURAL_MARK = re.compile(r"(?:zero|one|two|few|many|other|=\d+)\s*\{")


def placeholders(s):
    # Drop plural branch openers so only argument names remain.
    return set(re.findall(r"\{\s*(\w+)", PLURAL_MARK.sub("[", s)))


def main():
    data = {l: json.loads((DIR / f"{l}.json").read_text(encoding="utf-8")) for l in LOCALES}
    errors = []
    base = set(data["en"])
    for l in LOCALES:
        keys = set(data[l])
        for k in sorted(base - keys):
            errors.append(f"{l}: missing key {k}")
        for k in sorted(keys - base):
            errors.append(f"{l}: extra key {k}")
        for k, v in data[l].items():
            if not isinstance(v, str) or not v.strip():
                errors.append(f"{l}: empty value for {k}")
            elif ", plural," in v and not re.search(r"\bother\s*\{", v):
                errors.append(f"{l}: plural key {k} has no 'other' form")
    for k in sorted(base):
        ref = placeholders(data["en"][k])
        for l in LOCALES:
            if k in data[l] and isinstance(data[l][k], str) and placeholders(data[l][k]) != ref:
                errors.append(f"{l}: placeholders of {k} differ: {sorted(placeholders(data[l][k]))} vs en {sorted(ref)}")
    plural = [k for k, v in data["en"].items() if ", plural," in v]
    print(f"locales: {', '.join(LOCALES)}; keys per locale: {[len(data[l]) for l in LOCALES]}; plural keys: {len(plural)}")
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print("OK: i18n files consistent")


if __name__ == "__main__":
    main()
