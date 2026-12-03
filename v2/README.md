# v2: the audited study

A second pass over the seven-track study in this repo, run on 2026-12-02. v1 (`synth/FINAL-REPORT.md`, `track-*/`,
`kmp-ai-studio/`) is kept unchanged as the record; where the two disagree, v2 wins.

- [`FINAL-REPORT.md`](FINAL-REPORT.md): the v2 report in English, 13 sections and appendices A to C.
- [`RESUMO.md`](RESUMO.md): summary in Brazilian Portuguese.
- Site: <https://lomartins.github.io/agent-studio/report-v2.html> and
  <https://lomartins.github.io/agent-studio/resumo.html>.

## What v2 added

| Step | Files |
|---|---|
| Four critical audits of v1 (chat products; business, cost and agent loop; IDE and devices; design, GenUI and synthesis integrity) | `audit/` |
| Live re-checks of v1 claims, prices and provider terms, each with URL and access date | `verify/` |
| Market profiles, KMP adoption figures, developer pains with quotes | `market/` |
| 51 official screenshots of 21 products, a vision pass per image, 10 annotated figures | `shots/`, `teardown/` |
| Measurements on a real KMP app (`JetBrains/kotlinconf-app` @146e891) in an Android emulator; a validation script for the iOS side | `runtime/` |
| The report sections and the effort model | `sections/`, `estimate.json` |

## Rebuild and re-run

```sh
python3 v2/assemble.py              # sections/ -> FINAL-REPORT.md
python3 scripts/build-docs.py       # FINAL-REPORT.md and RESUMO.md -> docs/report-v2.html, docs/resumo.html
```

Android measurements (Linux or macOS, Android SDK with an x86_64 or arm64 system image, Python 3 with `grpcio`):

```sh
python3 -m venv .venv && . .venv/bin/activate && pip install grpcio grpcio-tools
mkdir -p v2/runtime/grpcgen && python3 -m grpc_tools.protoc -I "$ANDROID_HOME/emulator/lib" \
  --python_out=v2/runtime/grpcgen --grpc_python_out=v2/runtime/grpcgen "$ANDROID_HOME/emulator/lib/emulator_controller.proto"
# the scripts expect serial emulator-5580, gRPC on 8554 and adb under ~/Android/Sdk (edit the constants at the top if not)
emulator -avd <avd> -no-window -no-audio -port 5580 -grpc 8554 &
python3 v2/runtime/measure_android.py && python3 v2/runtime/measure_android_2.py
git clone https://github.com/JetBrains/kotlinconf-app v2/runtime/kotlinconf-app && git -C v2/runtime/kotlinconf-app checkout 146e891
JAVA_HOME=<jdk 21> bash v2/runtime/run_loop.sh            # writes v2/runtime/run-loop.txt
```

`grpcgen/`, `kotlinconf-app/` and `kmp-ai-studio-copy/` under `v2/runtime/` are git-ignored.

iOS and macOS (not run yet; needs a Mac with Xcode 27): `zsh v2/runtime/mac-validate.sh --with-idb --kotlinconf <clone>`.
It writes `~/kmp-mac-validate/summary.json` and collects no personal data.

Mutation tests: copy `kmp-ai-studio` to `v2/runtime/kmp-ai-studio-copy` (git-ignored), then
`bash v2/runtime/mutate.sh <package> <file> '<sed expression>' <label>`; it needs Docker and the `swift:latest` image.

## Rules this pass followed

Evidence is a repo path with line, a `v2/` file, or a URL with access date. [INFERENCE] marks reasoning without a
source, [UNVERIFIED] marks claims not confirmed on a live primary page, [ASSUMPTION] marks planning inputs.
Screenshots are (c) their owners, reproduced at reduced size for review and commentary, each with its source page in
`shots/raw/index-b1.json` and `index-b2.json`; full-size downloads are not in the repo.
