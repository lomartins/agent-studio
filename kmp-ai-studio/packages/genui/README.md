# GenUIKit

GenUI message schema, catalog, validator, host context, event bridge and streaming assembler. Foundation-only; SwiftUI renderer and WKWebView factory sit behind `#if canImport`. See ADR 0004 and FINAL-REPORT section 7.

- `schema/genui-message.schema.json` + `schema/components/*.schema.json`: JSON Schema 2020-12 (for the model-side tool definition and docs). The Swift `Catalog.mvp` table is the runtime source; keep both in sync (test `testSchemaFilesMatchCatalog`).
- Catalog (11): confirm, quick_replies, choice, form, metric_row, table, progress, build_result, device_action, logs_excerpt, diff_summary.
- Validator limits: 64 KiB payload, depth 6, per-prop string/array caps, https-only links, deep-link scheme denylist, no raw HTML, forbidden keys (`on*`, href, src, style, html, srcdoc).

Test:
```
docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD/../..":/w -w /w/packages/genui swift:latest swift test 2>&1 | tail -40
```
