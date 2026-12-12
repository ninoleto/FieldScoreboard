# Field Scoreboard v0.1.4 — local OBS URL verification

December 12, 2026 minimal usability correction on `hotfix/v0.1.4-clock`, baseline v0.1.3 (`e9ee6cfdf3ea5b95534f48d9a139ea04d862b2b8`). The verified [seconds-padding candidate](VERIFICATION-v0.1.4.md), `dist/v0.1.4-seconds/` packages, all prior archives and all existing work are preserved. No commit, push, tag or publication occurred.

## Scope and reported incident

The operator reported localhost working while 127.0.0.1 failed during Windows 10 offline field production. The cause remains unconfirmed. `baseline-listeners-verified.log` verifies that both addresses work with the preserved executable's existing loopback (`127.0.0.1`) and LAN (`0.0.0.0`) listeners on the Windows 11 test host. No binding defect was reproduced, and no server binding change was made. This is not a reproduction or diagnosis of the Windows 10 production incident.

Only `web/index.html` and `web/app.js` change application behavior: primary localhost OBS URL, separately copyable 127.0.0.1 alternative, actual active port and same-computer/offline help. Open overlay uses the primary URL. The server, listener, LAN/authentication/security, token handling, OCR, clocks and renderer remain byte-identical to the verified seconds candidate. Pending network edits and a saved port waiting for restart do not change either local OBS URL.

## Preservation and evidence

Evidence is under `.test/release-v0.1.4-localhost/`. Its hash-verified `before/` snapshot preserves 134 source/executable files and records 77 prior archive/manifest hashes. Tests use isolated ports and configurations. The Go build-managed executable backup was restored from that snapshot after rebuilding and verified byte for byte. No old package, configuration, source work or earlier evidence was removed. The separate stable futsal installation and Field Timer were not modified.

New evidence is distinguished from reused checks below. Test harness logs retain an initial sandbox temporary-folder denial, an overly strict Copy-button height assertion (corrected to the existing 48 px standard) and a blank zoom screenshot capture. The successful run uses direct viewport capture with a nonblank assertion. Application source needed no further changes after the initial UI correction.

| Check | Result and evidence |
| --- | --- |
| Build, Go and JavaScript | PASS, `build.log`: `scripts/build.ps1` runs `go test ./...`, `go vet ./...`, `node --check` on all seven embedded JavaScript files, then rebuilds Windows GUI/console and Linux amd64. Nonfatal Go telemetry access messages are retained. The complete Go suite includes network restart, private-LAN read-only overlay restrictions, authentication, host-only token operations/full-state SSE, public-IP rejection and sanitized output tests. |
| Both local addresses | PASS on preserved and rebuilt Windows executables: `baseline-listeners-verified.log`, `test_output_urls-final.log`, `windows-console-urls.log`, `windows-gui-urls.log`. For loopback and LAN listening, localhost and 127.0.0.1 return identical overlay assets/state and sanitized SSE. Direct HTTP checks bypass proxies. The Windows host is Windows 11 build 26300; no Windows 10 hardware pass is claimed. |
| Focused UI | PASS, `test_output_urls-final.log`: primary/alternative order, distinct Copy actions, keyboard/emulated touch, focus through polling, active nondefault port, unsaved/saved restart-required network settings, Open overlay, duplicate IDs and overflow at 375/500/1000/1440/1920 px and actual Chromium 200%/400% zoom. Requests to outside hosts are blocked. Narrow, desktop 1920×1080 and zoom screenshots in `screenshots-verified/` were inspected. |
| Offline UI regression | PASS, `test_ui_offline.log`: all pages, selectors, dynamic options, drafts, keyboard navigation, mouse/emulated touch, duplicate IDs, responsive widths and real browser zoom. Existing LAN URL/adapter selection, restart gating, token controls and HTTP Builder checks pass. Screenshots remain in `test-source/.test/`, separate from previous evidence. |
| Extracted Windows packages | PASS, `windows-console-http.log`, `windows-gui-http.log`, `windows-transport.log`: native GUI/console HTTP smoke and 1,500 connection-close transport requests without retries. Both-address checks also run against extracted GUI and console executables. |
| Extracted Linux package | PASS, `linux-share/run.sh`, `console.log` ending in `LOCALHOST_RESULT_0`, and `linux-runner.log`: SHA-256 verified inside disposable Alpine Linux x64/QEMU; both addresses pass under existing loopback/LAN listeners, followed by HTTP smoke and 1,500 transport requests. Linux has no tray. |
| Packages and scans | Final `package`, `verify_packages`, `check_docs`, Gitleaks reports and delivery receipt check exact source/executable contents, archive CRC and SHA-256, native architecture, embedded assets/permissions, secret/personal-path/runtime-data exclusions and all 77 previous archive/manifest hashes. |

## Reused unchanged-component evidence

`reuse-audit.json` compares all 29 Go/module files byte for byte with the completed `.test/release-v0.1.4-seconds/linux-share/source.tar.gz`. That prior Linux console records `go test ./...`, `go vet ./...` and `CGO_ENABLED=1 go test -race ./...` with Go 1.24.13 and GCC 14.2.0/musl. Those backend results are reused; the new embedded assets and rebuilt Linux executable receive fresh native URL/HTTP/transport checks above.

The completed seconds/clarity OCR countdown, preference/precision, renderer, clock/editor/background/font/team/floating and legacy-overlay results remain evidence for unchanged components. The new offline UI regression checks the shared page initialization and unrelated controls with the changed assets. No new OCR/clock/editor functionality was added.

Final documentation and screenshot-harness-only packaging preserves the same tested executable bytes as the extracted preflight packages. The Linux native URL test function is unchanged by the later browser screenshot correction. Reused native smoke/transport results apply only after executable byte comparison. All source files, including the final regression harness, are verified against the final source ZIP.

## Executable identity and local delivery

| Executable | SHA-256 |
| --- | --- |
| Windows GUI | `318d3375e7d26b713ce89d60bccf13d278501e50cad4ee4d6ac89b3c7417f452` |
| Windows console | `84e89f8bec724fad1971b69264d214cd339919051cb9d237089368cc42994d94` |
| Linux x64 | `cb7bc5c4472b63ea9f46e14827e8053f9d070c183e42588309220680ba2beb88` |

The new verified set is `dist/v0.1.4-localhost/`: Windows, Linux and Source v0.1.4 ZIPs plus `SHA256SUMS.txt`. `final-receipt.json` records exact archive/member identities and `delivery-receipt.json` records the completed gate. Version remains v0.1.4; there is no new commit/tag. All previously verified packages and backups remain intact. Stop at local packages; publication is not authorized.

Loopback resources work without internet or an active network connection, while Field Scoreboard is running on the same computer. Automated tests did not disable host adapters or reproduce the venue network/Windows 10 environment. Physical touchscreen/tray, production OBS, real camera/video freshness, separate-machine LAN/Companion and venue rehearsal remain separate operator checks. Browser emulation and QEMU do not establish hardware passes.
