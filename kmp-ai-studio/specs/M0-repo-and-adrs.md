# M0: Repo and ADRs

**Depends on:** nothing

**Files touched:**
- `README.md`, `.gitignore`, `docs/**`, `specs/**`
- `scripts/test-all.sh`
- `.github/workflows/ci.yml` (new)

**Estimated effort:** 1 junior-day

## Goal
A clean git repository where every package test, the mockup i18n test and the contrast check run with one command locally and in CI, and every architectural decision is an ADR.

## Prerequisites
- macOS 14+ with Xcode 16+ (provides `swift`), or Linux with Docker (`docker run hello-world` works).
- `python3` 3.10+.
- Git configured with your name and email.

## Steps
1. Initialize git (this repo was generated without git on purpose):
   ```
   cd kmp-ai-studio
   git init -b main
   git add -A
   git commit -m "M0: generated skeleton, ADRs 0001-0012, specs M0-M9"
   ```
2. Run every check once:
   ```
   ./scripts/test-all.sh
   ```
   On Linux the script uses Docker image `swift:latest`; first run pulls it (about 1 GB). On macOS it uses the local `swift`.
3. Read `docs/adr/README.md` and every ADR. If you disagree with a decision, write a new ADR with Status "Proposed" that supersedes it; never edit an accepted ADR except to set its Status to "Superseded by ADR NNNN".
4. Create `.github/workflows/ci.yml`:
   ```yaml
   name: ci
   on: [push, pull_request]
   jobs:
     test:
       runs-on: macos-14
       steps:
         - uses: actions/checkout@v4
         - run: swift --version
         - run: ./scripts/test-all.sh
   ```
   [UNVERIFIED until the first CI run: runner label `macos-14` and its Swift version; check the run log for `swift --version` and `Executed N tests, with 0 failures` per package.]
5. Protect `main`: require the `ci / test` check before merge (GitHub repo Settings > Branches).
6. Add the ADR template for new decisions: copy the section list (Status, Context, Decision, Considered alternatives, Consequences, Links to code and sources) from any ADR.

## Expected result
`./scripts/test-all.sh` prints a summary like:
```
agent    PASS  Executed 30 tests, with 0 failures
genui    PASS  Executed 22 tests, with 0 failures
devices  PASS  Executed 9 tests, with 0 failures
i18n     PASS  Executed 17 tests, with 0 failures
mockup-i18n PASS
contrast    PASS
```
and exits 0. CI shows the same.

## Troubleshooting
- `docker: permission denied`: add your user to the `docker` group (`sudo usermod -aG docker $USER`, then log out and in) or run with `sudo`.
- `error: no such module 'XCTest'` on macOS: install full Xcode (not only Command Line Tools) and run `sudo xcode-select -s /Applications/Xcode.app`.
- Root-owned `.build` folders after a Docker run: the script passes `--user $(id -u):$(id -g)`; if a folder is still root-owned, `sudo rm -rf packages/*/.build`.
- Contrast check fails: a token changed; see `specs/M8-design-mockup-mascot.md` troubleshooting.

## Definition of Done
- [ ] Repo has one commit on `main` with all generated files.
- [ ] `./scripts/test-all.sh` exits 0 locally (paste the summary into the PR).
- [ ] CI runs the same script on every push and is green.
- [ ] `docs/adr/README.md` lists ADR 0001-0012 and each file exists.
