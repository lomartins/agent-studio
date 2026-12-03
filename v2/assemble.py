#!/usr/bin/env python3
"""Join v2/sections/*.md into v2/FINAL-REPORT.md, in report order. Deterministic: same inputs, same bytes."""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ORDER = [
    "01-summary", "02-method", "03-market", "04-teardown", "05-pains", "06-thesis", "07-architecture",
    "08-business", "09-measurements", "10-adrs", "11-plan", "12-risks", "13-errata",
    "appendix-a-validation", "appendix-b-screenshots", "appendix-c-evidence",
]


def main() -> None:
    parts = [(HERE / "sections" / f"{name}.md").read_text(encoding="utf-8").strip() for name in ORDER]
    (HERE / "FINAL-REPORT.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print("FINAL-REPORT.md:", sum(len(p) for p in parts), "chars from", len(parts), "sections")


if __name__ == "__main__":
    main()
