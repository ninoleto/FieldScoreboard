# Field Scoreboard v0.1.5 — corrected local candidate

December 20, 2026 · `feature/v0.1.5-shot-clock` · [Owner rehearsal](RELEASE_NOTES-v0.1.5.md#isolated-rehearsal)

The owner accepted `dist/v0.1.5-final/` for stable publication. This record covers that candidate. See the [initial candidate checks](VERIFICATION-v0.1.5.md) and [stable release verification](VERIFICATION-v0.1.5-release.md) for the other stages.

## Fresh checks

Verified the starting tree against the preserved Source ZIP and checked all four original delivery hashes. With the earlier Windows console and a fresh isolated configuration, Start both and Pause both were both enabled when Ready, running and paused. The earlier presets were 14, 24 and 30.

| Test | Result |
| --- | --- |
| Windows build | Passed `scripts/build.ps1`, uncached `go test -count=1 ./...`, focused preset and clock tests, `go vet ./...` and `node --check` for all seven scripts. The sandbox denied a Go telemetry file write. All checks exited successfully. |
| Configuration | Passed fresh defaults and isolated upgrade from published v0.1.4. Missing presets load 14, 25 and 28. Saved 14, 24 and 30 and custom sets survived reload. The legacy profile stayed byte-identical. Restore defaults waits for Save. Editing left active clocks unchanged. |
| Responsive controls | Passed `test_clock_ui.py` and `test_ui_offline.py` with Chromium at 375, 500, 1000, 1440 and 1920 px, keyboard, mouse, emulated touch and 200% / 400% zoom. Inspected narrow and desktop screenshots including 1920×1080. The clock grid matched the prior dimensions at each width. |
| Amber presets | Verified white text and computed colors. Contrast ratios were 6.59∶1 at rest, 5.24∶1 on hover, 9.42∶1 when pressed and 8.93∶1 when disabled. Checked keyboard focus, 64 px minimum height, the separate Edit control and custom labels. |
| Combined buttons | Passed Ready, both running, both paused, either clock running alone, individual actions, combined actions, external HTTP commands, completion and restart. Either OCR owner disabled both actions. Verified the Bitfocus Companion Builder still sends literal durations. |
| Protection copy | Verified the exact heading, single switch, label and three spaced paragraphs below the automatic controls. The focused simulated clock suite passed loss, takeover and visibility across Live, floating preview, editor and the OBS overlay page. |
| Extracted applications | Windows GUI and console passed `test_http.py` and `test_output_urls.py`. Linux x64 passed `test_http.py` in an Alpine 3.22 QEMU guest. Windows console and Linux each passed 1,500 connection-close cases in `test_http_transport.py`. |

## Delivery and evidence

The final ZIPs retain the tested executables from isolated smoke-test packages. The only subsequent changes were to tests and documentation. Verify the three archive hashes with the adjacent `SHA256SUMS.txt`. Local checks cover ZIP integrity, exact inventory, executable identity and permissions, local documentation links, secret and personal path scans, and preservation of earlier files. Logs and receipts live under `.test/release-v0.1.5-final/`, outside the packages.

| Tested executable | SHA-256 |
| --- | --- |
| Windows GUI | `596ea4dfe68cfda6c13ebf91ec5e3680c07f001f5e02355f0a7cf74bc936ba64` |
| Windows console | `dde554d47d3295109a931898aa790a0dc935b69f1ef0e76d7dae758c1901e993` |
| Linux x64 | `14f8a1a68b92fe66f23dfec13fce4c9d219d695698955857537dcfbbdac15f11` |

## Reused coverage and limits

The only Go runtime difference from the accepted candidate is the default array in `shot.go`. Frontend changes are scoped to preset markup and styles, explanatory text and combined button availability. The [original checks](VERIFICATION-v0.1.5.md) supply Linux race coverage for unchanged concurrency, the full OCR format and hundredths matrices, and unrelated browser suites. Those suites were not repeated.

The owner accepted the earlier protection behavior. The revised checks used simulated input and direct HTTP commands. The earlier live ScoreSight endpoint was unavailable. No new live camera, physical touchscreen, Windows tray, external Bitfocus Companion, production OBS or venue test is claimed.
