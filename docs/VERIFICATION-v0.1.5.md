# Field Scoreboard v0.1.5 — local candidate verification

Automated candidate checks passed on December 20, 2026. The live ScoreSight check was unavailable.

`feature/v0.1.5-shot-clock` · [Candidate notes and owner rehearsal](RELEASE_NOTES-v0.1.5.md) · [Protection rules](USER_GUIDE.md#shot-clock-ocr-protection)

## Baseline and reproduction

The branch began at published v0.1.4 commit `ae826e6d46c0a35af0067e9b6961b7f683b7d7d7`. All 135 baseline source files matched the preserved published Source ZIP. The published Windows console reproduced the problem with simulated ScoreSight data. With Auto-hide on, match / shot readings of 25 / 24 showed the field, 24 / 24 hid it and 23 / 5 brought it back. The three duration buttons were fixed.

Tests used isolated configuration files, temporary ports and separate build and extraction directories. No changes were made to the stable installation. Local evidence is under `.test/release-v0.1.5/`. The final Windows and packaging logs are under `review/`. Linux results are in `linux2/console.log`, runs 4–7.

## Newly executed checks

| Check | Result and coverage |
| --- | --- |
| Windows x64 | Passed Go 1.27.4 tests for all packages, focused clock/shot/OCR tests, vet and Node 24.18.0 syntax checks for all seven embedded scripts. The sandbox denied a Go telemetry file write. Builds and tests exited successfully. |
| Linux x64 | Passed `go test ./...`, `go vet ./...` and `CGO_ENABLED=1 go test -race ./...` in an Alpine 3.22 QEMU guest with Go 1.24.13 and GCC 14.2.0. |
| Build and HTTP | Built CGO-free Windows GUI, Windows console and Linux x64 with `scripts/build.ps1`. Extracted binaries passed `test_http.py` and `test_output_urls.py` on their respective operating systems, including authentication, restart, SSE, sanitized output and both loopback URL forms. Windows console and Linux each passed 1,500 connection-close cases in `test_http_transport.py` without retries. |
| Migration | An isolated published v0.1.4 configuration loaded unchanged. The new defaults were 14 / 24 / 30 and protection off. Every existing setting survived edits and restart. The saved profile remained byte-identical. |
| Presets | Go and `test_clock_ui.py` with `ui_shot_checks.py` passed. Covered exactly three integers, limits 1 and 3600, invalid input, Cancel, Escape, Restore defaults, focus, pending drafts, stopped and running clocks, persistence, immediate application, Reset, manual adjustments and OCR guards. Verified the Bitfocus Companion Builder still emitted a literal 24-second request after editing the buttons. |
| Visibility | Go and browser tests passed for normal countdown, count-up remaining time, precise equality, held rejection, false digits, zero, disable, source loss and recovery, explicit retry, manual takeover and renewed following. Verified Live, floating, Layout and the OBS overlay page show or hide together. Operator-only settings and latch state stay out of public data. |
| Replays | Both extracted Windows console and Linux passed the ten-pair `simulate_ocr_clock.py --shot` loop with protection on and off, without Period OCR. A separate 17-poll replay with Period OCR verified isolated wrong period and match readings, two matching higher period readings, renewed hiding and a confirmed 8:00 → 7:59 reset. |
| Frontend | Passed `test_ui_offline.py`, `test_clock_ui.py`, `test_display_ui.py`, `test_team_names_ui.py`, `test_background_ui.py`, `test_elements_ui.py`, `test_font_ui.py` and `test_floating_ui.py`. Coverage included 375, 500, 1000, 1440 and 1920 px, 200% and 400% browser zoom, emulated touch, mouse, keyboard, scrolling, focus, polling, dynamic choices, drafts, duplicate IDs and overflow. Inspected narrow and desktop screenshots including 1920×1080. |
| Rendering | `test_legacy_overlay.py` matched v0.1.4 pixels for default presentation, fonts/alignment/dots and a legacy background. |
| Simulated OCR | Windows `test_ocr.py <console> --ui` passed. Coverage included all seven fields, strict recognition, five manual formats, the 72 combinations of automatic output settings across the 22-reading sequence, 162 same-reading padding cases, takeover, disconnect and restart. Per operator and OBS renderer, 1,944 geometry cases and 152,064 hundredths snapshots covered fonts, sizes, anchors and transforms. |

A targeted regression initially exposed a one-poll low period reading just before hiding. Its correction could look like a new period. The candidate now uses a confirmed reference on both sides of the boundary. The failing case was retained locally and the corrected Go regression and controlled replays passed.

## Package identity and evidence reuse

The local candidate appears in `dist/v0.1.5/`. The ZIP checksums are in the adjacent `SHA256SUMS.txt`. The table identifies the tested binaries independently of archive metadata.

| Executable | SHA-256 |
| --- | --- |
| Windows GUI | `1d329d57cdd7f05062a55ef0726e1588bf2f816e92bb8ba3c2968e0705bc0f98` |
| Windows console | `14237378efacbbd71a2132c61152b02e8d5ef3ecb17b72e3a674559c418631d4` |
| Linux | `a6e2420d65d166e90cbac5167c95582096e7ff5a611334e57f06d91ba06f40d5` |

The final packages reuse the exact binaries exercised in the candidate test archives. Only documentation and the optional rehearsal script were finalized separately. The updated simulator was exercised on both systems. The full simulated browser suite ran on Windows. The earlier Linux simulation before the period correction is excluded from the final results. Published v0.1.4 supplied reference bytes and comparison behavior only. See its [historical verification](VERIFICATION-v0.1.4-release.md).

Final checks use `scripts/check_docs.py`, `scripts/package.py` and `scripts/verify_packages.py` in an isolated copy of the public inventory. They cover 190 local links and anchors, ZIP CRCs, SHA-256, portable formats, Linux execute bits, exact source and executable bytes, and package contents. Additional checks compare every member, scan for personal paths and local data, run Gitleaks on the exact source, expanded archives and delivery folder, and compare the preserved hashes of 542 prior distribution files, four existing build files and 2,155 earlier evidence files. Local receipts are kept outside the ZIPs.

## Limits for owner testing

The read-only live check at `http://127.0.0.1:18099` timed out without a ScoreSight response. All successful OCR checks used simulated input. A cached result can repeat across polls. Confirm the recognition filter and real camera behavior at the venue. A genuine late shot reset remains hidden while protection is latched. Review the [reset thresholds and override](USER_GUIDE.md#shot-clock-ocr-protection) before play.

The OBS page was tested in Chromium. Production OBS, physical touch, Windows tray interaction, a separate LAN computer with Bitfocus Companion and a live water polo broadcast remain unverified. No publication or remote download checks apply to this local candidate.
