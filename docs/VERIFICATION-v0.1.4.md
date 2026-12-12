# Field Scoreboard v0.1.4 verification

December 12, 2026 local seconds-padding hotfix and final UI clarification, based on stable v0.1.3 (`e9ee6cfdf3ea5b95534f48d9a139ea04d862b2b8`) on `hotfix/v0.1.4-clock`. No commit, push, tag, publication or deletion was performed. [Release notes and isolated rehearsal](RELEASE_NOTES-v0.1.4.md).

## Scope and preservation

All pre-existing work and backups are preserved. The initial seconds correction remains recorded under `.test/release-v0.1.4-seconds/`; its `before/` snapshot and the earlier `dist/v0.1.4/` delivery remain untouched. This resumed clarification uses `.test/release-v0.1.4-seconds/clarity/`, including a new hash-verified `before/` snapshot of all 133 source/executable files and a manifest of 73 prior archives/checksum files. Tests use isolated configurations and ports. Production data, the separate stable futsal installation and Field Timer were not changed.

The owner tested the corrected Windows executable and requested only the final UI clarification. `reproduction-and-visual.log` reproduces the previous label/order and coupled appearance examples with the preserved executable, then verifies the correction. Final-minute appearance now precedes Leading zero below 10 seconds. Appearance examples always use 00:29 / :29 / 29; leading-zero examples separately use 09 / 9, both with selected precision. Short help explains the below-10 boundary.

Only `web/index.html` and `web/ocr.js` changed in application runtime source during this resumption. The working engine, OCR parser, renderer, ScoreSight regex and shot auto-hide remain byte-identical to the owner-tested seconds candidate. Regression checks and user/developer documentation were updated. The two preferences remain independent; existing Match Output format continues to control actual minute padding.

## New checks on the rebuilt candidate

Fresh logs below are relative to `.test/release-v0.1.4-seconds/clarity/`.

| Check | Result and evidence |
| --- | --- |
| Build, Windows Go/tests/vet, JavaScript | PASS, `build.log`: `scripts/build.ps1` ran `go test ./...`, `go vet ./...`, and `node --check` on all seven embedded JavaScript files, then rebuilt CGO-free Windows GUI/console and Linux amd64. Nonfatal Go telemetry access messages are retained in the log. |
| UI and clock panels | PASS, `test_ui_offline.log` and `test_clock_ui.log`: 375/500/1000/1440/1920 px, mouse/emulated touch/keyboard, 200%/400% browser zoom, duplicate IDs, overflow, drafts, focus, dynamic choices, exact-entry controls and clock setup/transport/ownership separation. |
| OCR preferences and boundary independence | PASS, `test_ocr.log`: corrected wording/order, 29-second appearance examples, 9-second leading-zero examples, all precisions, live option refresh, focus restoration, persisted choices, drafts, reload and actual 200%/400% Chromium zoom. 162 same-reading show/hide comparisons cover both MM:SS/M:SS, all precisions/styles, 10.00/10.01/29/29.85/30.65/59/59.9/59.99 and below-10 behavior at 9.85. Values from 10 through 59.99 produce identical clock snapshots for either padding choice; below 10 only padding changes. |
| Full countdown and compatibility | PASS, `test_ocr.log`: 72 settings × 22 readings, including 8:00 → 08:00 → 01:01 → 1:00 → 59.99 → 59.98 → 59.9 → 30.65, the 10.01 → 10.00 → 9.99 → 9.85 → 9.8 → 9 boundary, 09.05 → 9.04 → 00.01 → 00.00 and recovery to 8:00. Exact hundredths, holds/rejections/loss, takeover/reconnect, other targets, manual formats, persistence and restart pass. All source readings are simulated. |
| Shared rendering | PASS, `test_ocr.log`: 152,064 snapshot/stage/font/anchor/transform checks each on operator and OBS pages, plus 1,944 existing geometry cases each. Live/floating/editor/OBS views, left/center/right anchors, reserved columns and clean fractional natural width agree. Narrow, 1920×1080 desktop, appearance dialogs and 400% zoom screenshots were inspected. |
| Extracted Windows packages | PASS, `windows-console-http.log`, `windows-gui-http.log`, `windows-transport.log`: rebuilt GUI/console HTTP smoke and 1,500 connection-close transport requests without retries. |
| Extracted Linux package | PASS, `linux-share/run.sh`, `console.log` ending in `CLARITY_RESULT_0`, and `linux-runner.log`: rebuilt ELF SHA-256 verified inside disposable Alpine Linux x64/QEMU; native HTTP smoke and 1,500 transport requests pass. Linux has no tray. |
| Documentation, archives and scans | Final `package`, `verify_packages`, `check_docs`, Gitleaks reports and delivery receipt verify exact source/executable inventories, PE/ELF architecture, embedded assets/permissions, ZIP CRC, SHA-256, secret/personal-path/runtime-data exclusions and preservation of all 73 previous archive/manifest hashes. |

Playwright's initial sandbox subprocess denial was resolved by approved local execution with isolated workspace data. It was an environment restriction, not an application test failure. No runtime fix was needed after the UI correction.

## Reused evidence for unchanged components

The interrupted seconds-correction logs were read through their final results: all ten browser/overlay suites, native OCR, Linux Go/vet/race and extracted package checks had actually completed. Their earlier in-progress summary was stale. Reused evidence is explicitly scoped to unchanged components:

- `clarity/reuse-audit.json` compares all 29 Go/module files with the actual prior Linux input tar, byte for byte. The completed parent `linux-share/console.log` records Go 1.24.13, GCC 14.2.0/musl, `go test ./...`, `go vet ./...`, `CGO_ENABLED=1 go test -race ./...` and native simulated OCR ending in `LINUX_RESULT_0`. This is reused backend evidence; the rebuilt Linux executable receives fresh extracted-package checks above.
- Parent `test_display_ui.log`, `test_floating_ui.log`, `test_background_ui.log`, `test_elements_ui.log`, `test_font_ui.log`, `test_team_names_ui.log` and `test_legacy_overlay.log` retain successful coverage of unchanged display/editor/background/font/team/floating and legacy-renderer components. The new offline, clock and complete OCR suites supplement them on the changed UI. No new physical hardware coverage is inferred.
- Final documentation-only repackaging retains the exact rebuilt executable bytes from the freshly tested extracted preflight packages. HTTP/transport evidence is reused only after byte comparisons confirm identity. Old executable results are not presented as tests of new executables.

## Executable identity and delivery

| Executable | SHA-256 |
| --- | --- |
| Windows GUI | `799beddca9c9f04e302186ed906dbb2fdaf11a962da13fe6246f06411f95d0a7` |
| Windows console | `e528b70943604c23400e1fd65f7d7ef235bb9ac52b2da4827731227a8fba5976` |
| Linux x64 | `102f9a49effd4a733ccedefad4c7adad167979ace3c71ef6d102ed994776b6f2` |

Application/API/UI version remains v0.1.4. VCS metadata identifies the unchanged baseline with modified=true; there is deliberately no v0.1.4 commit or tag. Final source and binaries are compared exactly against their archives. `final-receipt.json` records member identities, and `delivery-receipt.json` records the completed delivery gate and preservation checks.

Verified local Windows, Linux and Source v0.1.4 ZIPs plus `SHA256SUMS.txt` are in `dist/v0.1.4-seconds/`. All old packages and backups are retained. Stop at these local packages; publication requires a new owner authorization.

The owner-reported Windows test, hundredths recognition and shot auto-hide are separate from automation. Physical touchscreen, Windows tray interaction, production OBS, real camera/video freshness, separate-machine LAN/Companion and venue rehearsal remain operator checks. Browser emulation and QEMU do not establish hardware passes. Polling is unchanged and does not guarantee delivery of every physical hundredth.
