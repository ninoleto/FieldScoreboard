# Field Scoreboard v0.1.4 — Output & API polish verification

**Owner acceptance and publication:** the owner subsequently manually tested and accepted this final candidate and explicitly authorized stable v0.1.4 publication. [Release verification](VERIFICATION-v0.1.4-release.md) records the documentation-only publication scope and byte-preservation requirements. The local-only statements below describe the completed candidate stage and are superseded by that authorization.

December 12, 2026 limited frontend polish on `hotfix/v0.1.4-clock`, baseline v0.1.3 (`e9ee6cfdf3ea5b95534f48d9a139ea04d862b2b8`). Previous [localhost verification](VERIFICATION-v0.1.4-localhost.md), verified packages, evidence and backups are preserved. No commits, pushes, tags or publication occurred.

## Scope and preservation

Only `web/index.html`, `web/app.css` and `web/app.js` change runtime source. Clock logic, OCR parsing/worker, rendering, server binding, authentication, LAN behavior and configuration schema remain unchanged. Internal IDs and API endpoints are retained; new controls have new IDs. The owner-requested regex is a static read-only reference, copied without any backend/source call or automatic ScoreSight settings change. Actual OCR controls remain in Live control.

The existing page order is preserved: equal-width desktop OBS Studio and Output & network cards, full-width Bitfocus Companion HTTP Builder below, then Optional ScoreSight connection before the footer. Card edges/headings/padding align with natural grid stretching. URL fields and adjacent Copy controls share 64 px minimum height and equal Copy widths within each panel, with natural narrow stacking. OBS instructions are a compact four-item ordered list; original text/security explanations remain. Both local control URLs use the active server port without `/overlay`; the three OBS URLs remain unchanged. User-facing product labels use Bitfocus Companion.

Evidence is under `.test/release-v0.1.4-output-polish/`. The `before/` snapshot preserves 136 source/executable files. Manifests record 81 prior archives/checksum files and 50 existing localhost verification logs/receipts/screenshots. `baseline.log` reproduces the original unequal column widths (793.77/690.22 px at 1920), single control URL following a pending port and missing regex reference. Original-page screenshots are retained. The Go-managed executable backup is restored from the snapshot after rebuilding and verified exactly. The verified localhost/seconds packages, separate stable futsal installation and all existing work/configurations remain intact.

## Fresh targeted checks

| Check | Result and evidence |
| --- | --- |
| Build, Go and JavaScript | PASS, `build.log`: `scripts/build.ps1` runs `go test ./...`, `go vet ./...`, and `node --check` on all seven embedded JavaScript files, then rebuilds CGO-free Windows GUI/console and Linux amd64. Nonfatal Go telemetry access messages are retained. The Go suite includes network/authentication/overlay privacy and existing clock/OCR tests. |
| Output layout and URLs | PASS, `test_output_urls-verified.log` / `output_polish_checks.py`: equal desktop column widths/top/bottom edges/headings/padding; full-width builder/reference; final card order; original four OBS instructions; consistent URL/Copy sizes and widths; 375/500/1000/1440/1920 px, keyboard/emulated touch, actual 200%/400% Chromium zoom, overflow and duplicate IDs. Separate localhost/127.0.0.1 control URLs copy without `/overlay` and retain the actual active port through unsaved/saved restart-required port changes. Three OBS URLs and Open overlay are retained. |
| Bitfocus Companion | PASS in focused/offline checks: full product labels, action picker accessibility, generated method/URL/body, existing token loading/rotation controls, HTTP Builder and beginner guide. Internal identifiers and request construction are unchanged apart from user-facing text. |
| ScoreSight reference and clipboard | PASS: exact textarea value/read-only state, supported readings, four setup instructions, and real headless-browser `navigator.clipboard.readText()` equality. Clipboard API capture and existing fallback also match exactly, with no added whitespace or doubled backslashes. Simulated disconnected/connected/error states keep Copy regex enabled. No non-GET server request occurs when copying, no ScoreSight settings/source I/O occurs, and no ownership is acquired. |
| Offline UI regression | PASS, `test_ui_offline-initial.log`: all pages, large choice dialogs/dynamic options, drafts, keyboard/mouse/emulated touch, focus, numeric controls, 375/500/1000/1440/1920 px and actual 200%/400% zoom. This supplements focused checks on the changed shared assets. |
| Extracted Windows packages | PASS, `windows-console-urls.log`, `windows-gui-urls.log`, `windows-console-http.log`, `windows-gui-http.log`, `windows-transport.log`: both localhost/127.0.0.1 under existing loopback/LAN listeners, identical overlay assets/sanitized state/events, native GUI/console HTTP smoke and 1,500 connection-close transport requests without retries. Test host: Windows 11 build 26300. |
| Extracted Linux package | PASS, `linux-share/run.sh`, `console.log` ending in `POLISH_RESULT_0`, and `linux-runner.log`: SHA-256 verified inside disposable Alpine Linux x64/QEMU; both addresses pass under existing loopback/LAN listeners, native HTTP smoke and 1,500 transport requests pass. Linux has no tray. |
| Documentation/packages/scans | Final `package`, `verify_packages`, `check_docs`, Gitleaks reports and delivery receipt check exact source/native byte inventories, architecture/embedded assets/permissions, ZIP CRC and SHA-256, secret/personal-path/runtime-data exclusions and preservation of old archives/backups/evidence. |

Desktop 1920×1080, narrow ScoreSight/reference and 400% zoom screenshots in `screenshots-verified/` were inspected. The first focused run's test-only clipboard mock restoration returned a native function to Playwright and failed; the corrected harness uses a void callback, with unchanged application bytes. Its initial log remains available. No further application change was needed during verification.

## Reused unchanged-component evidence

`reuse-audit.json` compares all 29 Go/module files byte for byte with the completed `.test/release-v0.1.4-seconds/linux-share/source.tar.gz`. The prior Linux console records `go test ./...`, `go vet ./...` and `CGO_ENABLED=1 go test -race ./...` with Go 1.24.13 and GCC 14.2.0/musl. Those unchanged backend results are reused; the rebuilt Linux executable receives fresh extracted-package checks above.

The completed seconds/clarity OCR countdown, preferences/precision, renderer, clock/editor/background/font/team/floating and legacy-overlay results remain evidence for unchanged components. The exhaustive OCR matrices were not rerun for this frontend-only polish. New static regex-reference checks are independent of OCR parsing and source behavior. The previous Windows 10 offline access incident remains unconfirmed; current tests do not diagnose that field environment.

Final documentation-only repackaging retains the same tested executable bytes as the freshly tested extracted preflight packages. Final source and regression harness files are compared exactly with the Source ZIP. Native smoke/transport evidence is reused only after executable byte comparison.

## Executable identity and local delivery

| Executable | SHA-256 |
| --- | --- |
| Windows GUI | `0978e15337ec3292ac0797edf9cfd89c6703c8fadc70fe2da3e2078b6256a642` |
| Windows console | `dbc6334ff1be791435d6f9e5955cb841629fe164d1f1377f1ab3a48cfe66f956` |
| Linux x64 | `f817e807a2117a505081819123f3e335bc2d751595e3909675c2bc1b2f06cd62` |

The verified set is `dist/v0.1.4-output-polish/`: `FieldScoreboard-Windows-v0.1.4.zip`, `FieldScoreboard-Linux-v0.1.4.zip`, `FieldScoreboard-Source-v0.1.4.zip` and `SHA256SUMS.txt`. `final-receipt.json` records exact archive/member identities and `delivery-receipt.json` records the completed gate. Version remains v0.1.4, with no new commit/tag. All earlier packages, verification evidence and backups remain intact. Stop at local packages; publication is not authorized.

Tests use isolated configurations and ports. No host adapter or production application was reconfigured. Physical touchscreen/tray, production OBS, real camera/video freshness, separate-machine LAN/Bitfocus Companion and venue rehearsal remain separate operator checks. Browser emulation and QEMU do not establish hardware passes.
