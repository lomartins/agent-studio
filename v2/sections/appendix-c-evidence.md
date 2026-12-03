## Appendix C. Evidence files

All paths are relative to `v2/`. Nothing here was edited after the report was assembled.

| Folder | Files | What they hold |
|---|---|---|
| `audit/` | `chat.md`, `business-cost.md`, `ide-devices.md`, `design-genui-synthesis.md` | The four critical audits of v1, with ADR verdicts, recomputed arithmetic, test and mutation runs |
| `verify/` | `claims.md`, `pricing-landscape.md`, `terms.md` | Live re-checks of v1 claims, every price used in section 8, and the provider terms behind ADR 0013 |
| `market/` | one file per product, `kmp-market.md`, `pains.md`, `index-b1.md`, `index-b2.md` | Product profiles, KMP adoption figures, the developer pains sample with quotes |
| `teardown/` | `notes-b1.md`, `notes-b2.md` | Per-image vision notes: what is visible, what to copy, what to avoid |
| `shots/` | `web/` (51 reduced screenshots), `annotated/` (10 figures), `raw/index-b1.json`, `raw/index-b2.json` (page and image URLs), `runtime/` | Screenshots (c) their owners, reproduced at reduced size for commentary |
| `runtime/` | `measure_android.py`, `measure_android_2.py`, `run_loop.sh`, `mac-validate.sh`, `mutate.sh`, `android-measurements.md`, `*.json`, `run-loop.txt` | Scripts and raw results of section 9; the Mac script for Appendix A M1-M4 |
| `sections/` | `01-summary.md` to `13-errata.md`, appendices | The sources of this report; `assemble.py` joins them |
| `estimate.json` | | Inputs and outputs of the four-layer estimate in section 11.3 |
