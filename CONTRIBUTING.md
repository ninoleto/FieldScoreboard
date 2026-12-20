# Contributing to Field Scoreboard

Read [AGENTS.md](AGENTS.md), the current [handoff](handoff.md) and [architecture](docs/ARCHITECTURE.md) before changing behavior. Field Scoreboard is independent of Field Timer. Contributions are under the [MIT licence](LICENSE).

## Prerequisites

- Git and Go **1.23 or newer**. The application uses only Go's standard library and embedded browser assets; there is no npm install/build step.
- Node.js for JavaScript syntax checks; Python **3.10+** for tests and packaging.
- For browser tests: Python packages `playwright` and `Pillow`, plus Chromium/Chrome. These are development dependencies only.
- Linux race tests need CGO enabled and a working C compiler (for example GCC and the distribution's libc development package). Released application binaries use `CGO_ENABLED=0`.
- PowerShell for Windows builds; Bash for Linux builds.

Clone `https://github.com/ninoleto/FieldScoreboard.git` and run commands below from the checkout root. An optional virtual environment keeps Python dependencies local:

```text
python -m venv .venv
```

Activate with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in Bash, then:

```text
python -m pip install playwright Pillow
python -m playwright install chromium
```

Alternatively set `CHROMIUM_PATH` to an existing Chrome/Chromium executable. Zoom tests may use a headed browser; on headless Linux use a virtual display, such as `xvfb-run -a python scripts/test_ui_offline.py`. Install Playwright's Linux browser dependencies as needed (see `python -m playwright install --help`).

## Run and build

Use a separate development configuration so testing does not affect a production game:

```text
go run ./cmd/fieldscoreboard --config .test/dev/config.json --open=false
```

Open `http://127.0.0.1:8790`. Add `--listen 127.0.0.1:8791` if another instance uses the default port. This overrides the listener for the run, without saving a network setting. HTML/CSS/JS is embedded at compile time, so restart/rebuild after editing assets. Windows runs a tray; Linux stays in the terminal.

**Windows PowerShell:**

```powershell
.\scripts\build.ps1
python scripts/test_ui_offline.py
python scripts/test_background_ui.py bin/fieldscoreboard-windows-console.exe
python scripts/test_elements_ui.py bin/fieldscoreboard-windows-console.exe
python scripts/test_display_ui.py bin/fieldscoreboard-windows-console.exe
python scripts/test_clock_ui.py bin/fieldscoreboard-windows-console.exe
python scripts/test_team_names_ui.py bin/fieldscoreboard-windows-console.exe
python scripts/test_font_ui.py bin/fieldscoreboard-windows-console.exe
python scripts/test_floating_ui.py bin/fieldscoreboard-windows-console.exe
python scripts/test_http_transport.py bin/fieldscoreboard-windows-console.exe
python scripts/test_http.py bin/fieldscoreboard-windows-console.exe
python scripts/test_ocr.py bin/fieldscoreboard-windows-console.exe --ui
```

**Linux Bash:**

```bash
bash scripts/build.sh
python scripts/test_ui_offline.py
python scripts/test_background_ui.py bin/fieldscoreboard-linux
python scripts/test_elements_ui.py bin/fieldscoreboard-linux
python scripts/test_display_ui.py bin/fieldscoreboard-linux
python scripts/test_clock_ui.py bin/fieldscoreboard-linux
python scripts/test_team_names_ui.py bin/fieldscoreboard-linux
python scripts/test_font_ui.py bin/fieldscoreboard-linux
python scripts/test_floating_ui.py bin/fieldscoreboard-linux
python scripts/test_http_transport.py bin/fieldscoreboard-linux
python scripts/test_http.py bin/fieldscoreboard-linux
python scripts/test_ocr.py bin/fieldscoreboard-linux --ui
```

The build scripts run Go tests/vet and cross-compile Windows GUI, Windows console and Linux amd64 into `bin/`. The Linux script also runs the race detector. Windows requires Node; the Bash script checks JavaScript when Node is present, so ensure Node is installed for release verification. Windows alone does not satisfy Linux race/native smoke requirements.

Individual checks:

```text
go test ./...
go vet ./...
```

On Linux, run `CGO_ENABLED=1 go test -race ./...`. Check each `internal/scoreboard/web/*.js` with `node --check` (PowerShell: `Get-ChildItem internal/scoreboard/web/*.js | ForEach-Object { node --check $_.FullName }`; Bash: `for js in internal/scoreboard/web/*.js; do node --check "$js"; done`).

The background suite exercises all four visible sizing presets with generated portrait/landscape PNG/JPG/WebP images, selected/Custom status, aspect locking, draft isolation, Save/Discard, preset restoration, legacy metadata, keyboard/touch, responsive grid stacking and saved preview/OBS geometry.

The offline UI suite serves mocked API state, not OBS. The background and HTTP suites start isolated native processes with temporary configurations and generated artwork. Screenshots go under `.test/`. Inspect responsive screenshots, including 375 px and a maximized 1920×1080 viewport. Touch emulation is not physical touchscreen validation.

The element suite checks all nine move/resize workflows, default normal-mode selection/dragging, explicit Free transform and exit transitions, draft preservation and shared editor/preview/overlay geometry. For a direct legacy compatibility comparison, run `python scripts/test_legacy_overlay.py <previous-native-binary> <current-native-binary>`; it compares generated legacy OBS screenshots using isolated processes. The HTTP transport suite sends 1,500 action requests without retries and fails on truncated/reset responses.

The clock suite checks card order, matching quick targets, all four immediate adjustments, transport preservation, one-unit setup drafts, immediate formats, Set actions, presets, auto-hide, OCR guards, footer and restart at all five widths. Its `ui_duration_presets.py` helper verifies all five pending match presets without live writes while paused/running, custom highlights, direction/format preservation and Set. Its `ui_shot_presets.py` helper verifies exact preset/Clock setup order, 64 px targets, immediate 14/25/28 actions while main is paused/running and unchanged unrelated state. The OCR fixture confirms setup and shot presets cannot bypass ownership. Go `clock_quick_test.go` covers both clocks, count-up/down, exact upper/zero boundaries and unchanged unrelated state.

The team-name suite checks both inputs at all five widths, mouse/emulated touch/keyboard, 32-character entry and validation, caret/selection protection during actual background updates, names remaining editable while scores/fouls follow OCR, and unchanged overlay typography/positions.

The font suite checks the pinned Bold switch, family/weight independence, font-list scrolling, touch/keyboard/focus, hidden-row tab stops in other dialogs, element switching, Save/Discard, profiles, restart and transformed editor/preview/overlay rendering at all five widths.

The display suite checks all five responsive widths, editor toolbar modes and inspector keyboard order, immediate preview/overlay appearance, unfinished inputs, queued/delayed writes, stale layout saves, Discard, position reset, presets and restart. Go display tests cover authentication, strict validation, running clocks and seven-field ownership isolation. OCR browser checks include simulated connection transitions and duplicate-request prevention. The display suite also verifies matching desktop card edges, profiles below both columns, top action order, coordinate-help placement and preserved touch sizes. `ocr_connection_checks.py` and Go connection tests cover stopped polling, immediate cancellation, seven retained values, paused owned clocks, late responses across reconnect, explicit following and idempotent Connect.

The OCR suite also runs `period_checks.py` and, with `--ui`, `ui_period_checks.py`: strict number/ordinal/Q recognition, independent formats, OT, API compatibility, presets, restart, touch radio choices and transformed editor/preview/overlay geometry. The OCR suite simulates seven fields, simultaneous/mixed ownership, API guards, atomic combined rejection, delayed takeover, pauses/resets, per-field rejection, loss/recovery and restart. Browser checks cover bottom ordering, all seven selectors, drafts and polling focus/scroll; omit `--ui` for a native HTTP-only run. For a running real ScoreSight with a configured Time field, use `python scripts/test_ocr.py <native-binary> --live-address http://127.0.0.1:18099`. It starts an isolated scoreboard, reads the source without modifying it and records live observations separately. Do not combine `--ui` with the live option: browser field fixtures belong to the simulator.

## Contribution workflow

v0.1.3 includes `ocr_usability_checks.py` for dynamic examples, accessible captions, 64 px whole-row options and focus at five widths and actual zoom; it also runs `ocr_correction_checks.py` for recognition/output independence across all manual formats and ScoreSight DOM/grid/keyboard order, plus `ocr_style_checks.py` (all three styles, two precisions and stable font/alignment/transform geometry) and `ocr_time_format_checks.py` to `test_ocr.py` (native cases and, with `--ui`, touch/keyboard, preview/OBS, drafts and actual 200%/400% Chromium zoom). Run Go `TestOCRRecognitionIndependentOfOutput` and `TestOCRTimeFormat*` for strict precision/boundary/persistence/API coverage. Newer Playwright headless shells ignore stored browser zoom preferences; the zoom helpers explicitly use full Chromium. Test setup waits for dialog-close handling and separates consecutive actions so a previous pending UI request cannot consume the next test action. For a manual rehearsal, `python scripts/simulate_ocr_clock.py` serves only a simulated Time field on loopback port 18199; pair it with a separate scoreboard config/listener as described in the [release rehearsal notes](docs/RELEASE_NOTES-v0.1.3.md#isolated-rehearsal). It never connects to the real source.

`test_floating_ui.py` verifies defaults, independent browser preferences, read-only saved/draft rendering, pointer/keyboard movement and resizing, close/reload, Save/Discard, five widths and actual 200%/400% zoom. `TestOCRTimeFormatStyles` and `TestOCRTimeFormatStyleValidation` cover style defaults, validation, exact values and persistence. Geometry tests wait for the visible canvas to acquire its animation-frame scale. Browser emulation does not establish a physical touchscreen pass.

1. Inspect `git status` and preserve existing edits. Use a focused branch and describe the concrete issue or intended behavior.
2. Keep timing/state in Go and rendering in the shared frontend renderer. Preserve public APIs, optional configuration fields and the behavior listed in AGENTS.md.
3. Add meaningful regression coverage for changed behavior, run relevant checks, and update existing guides rather than creating contradictory copies.
4. Submit a pull request with the problem, resulting behavior, validation and remaining limitations. For UI changes, include narrow/desktop screenshots using generated or shareable artwork only.

Never commit real tokens, runtime configuration, private artwork, local absolute paths, logs or screenshots of credentials. Report security-sensitive issues privately to the maintainer through GitHub's private reporting facilities when available; do not post credentials in public issues.

## Packaging and release

For a new application version, update `internal/scoreboard/model.go`, the UI version label, package/test version references and matching release/verification documents together. Use the owner-requested unused version for a focused update. The owner authorized stable v0.1.4 publication after accepting the final output-polish candidate. Preserve its tested executable bytes; this publication finalizes documentation without application changes. The historical v0.1.2 publication retained tested executable bytes and finalized documentation and ZIP permission metadata. The v0.1.1 and v0.1.2 review checkpoints and local packages are preserved. Build fresh binaries for a new application release; do not rename an earlier version's archives. Future publication requires owner authorization. A documentation-only publication of an already-tested version can retain its version and exact executable bytes; record reused evidence explicitly.

After building, from the source root:

```text
python scripts/check_docs.py
python scripts/package.py
python scripts/verify_packages.py
```

`dist/` contains Windows, Linux and source ZIPs plus `SHA256SUMS.txt`. Native packages include launchers, licence and the complete documentation set. Source packaging uses an explicit project-file allowlist; inspect it when adding a new top-level source directory. Runtime configuration, uploaded graphics, caches, temporary environments and generated executables must stay out of the source archive and Git.

Extract platform ZIPs and run `scripts/test_http.py` with the extracted Windows console binary and Linux binary on their respective OSes. Verify archive executables match those tested. Run Gitleaks (for example `gitleaks dir <staged-source> --redact --max-archive-depth 2`) on the exact staged source and release directory, plus a review for personal paths/data. `verify_packages.py` checks CRCs, hashes, embedded assets, platform formats, source contents and basic hygiene; it does not replace the secret scan.

Publication requires the owner's authorization. Inspect repository/history, commit actual source and scripts, tag the verified commit, and attach all three ZIPs and the checksum file. Preserve remote changes and history; integrate tested source into main without force-pushing. Never overwrite an existing tag. For v0.1.2 the owner accepted the interface, reported Linux PASS and explicitly authorized Latest publication. After all four public assets and main/tag/source agree, archive metadata and assets for every older release in ninoleto/FieldScoreboard, then remove those release entries/assets, including test/prerelease entries. Preserve all tags, history and local archives. This scoped authorization does not apply to other repositories or future releases. Use prereleases only for explicitly approved future preview versions. After publishing, check unauthenticated repository/release access, download every asset and compare SHA-256 with local files. Record results without claiming pending physical tests passed.

For the owner-authorized v0.1.3 release, retain earlier releases, tags, source checkpoints and local archives. Integrate the verified feature branch into main without rewriting history, then tag and publish the stable release. The earlier v0.1.2 cleanup instructions are historical and must not be applied to this release. Preserve MIT licensing and attribution. Once published, development is frozen pending a new owner request.

## v0.1.5 shot clock regression

Use an isolated copy of the source inventory with its own `bin/`, `.test/` and `dist/`. Some older screenshot tests use fixed filenames. Preserve prior evidence and archives. Build with the standard script, run the Go checks above and use `go test ./internal/scoreboard -run 'TestShot|TestOCR|TestClock'` for focused coverage. The clock suite covers combined control feedback, expiry, external HTTP actions, saved presets, amber button states and protection copy. It calls `ui_shot_checks.py` to verify draft validation, custom buttons, focus, 200%/400% zoom, OCR-only protection and actual Live/floating/editor/overlay visibility. The HTTP smoke test verifies both saved preferences. Run the full OCR matrix after changes to acceptance or visibility. For the [water polo rehearsal](docs/RELEASE_NOTES-v0.1.5.md#isolated-rehearsal), pass `--shot` to the loopback simulator. Omitting it retains the original Time-only sequence.

The v0.1.5 release repackages documentation in `dist/v0.1.5-published/` with the accepted executables from `dist/v0.1.5-final/`. Preserve both sets. See [release verification](docs/VERIFICATION-v0.1.5-release.md).

## v0.1.4 clock compatibility regression

`ocr_hundredths_test.go` covers strict integer hundredths, all 72 Output-format/automatic/precision/seconds-leading-zero/appearance combinations with the 22-reading production countdown/reset and 60/10/zero boundary transitions, malformed/failed/missing/lost-source retention, independent fields, takeover/late responses/reconnect, manual formats, fractional auto-hide boundaries, API validation and legacy persistence. `ocr_hundredths_checks.py` is part of `test_ocr.py`: native simulated countdown for every setting and shared renderer geometry for all anchors in live/editor/floating/OBS stage classes. The usability suite includes the third precision and leading-zero choice at five widths and real 200%/400% zoom. The simulator repeats the production sequence; see [ScoreSight setup and isolated rehearsal](docs/RELEASE_NOTES-v0.1.4.md). Preserve earlier evidence; current screenshots/logs use `.test/release-v0.1.4-seconds/`; the earlier candidate packages and evidence remain preserved.

For the local OBS URL controls, run `python scripts/test_output_urls.py <native-binary> --ui`. It uses isolated loopback/LAN listeners, compares localhost and 127.0.0.1 assets/state/sanitized SSE, and checks primary/alternative Copy actions, actual active ports, pending restart settings, five widths, keyboard/emulated touch and real 200%/400% browser zoom. Omit `--ui` for native HTTP-only checks on each platform. It never disables a host network adapter or reproduces the reported Windows 10 field environment.

The Output polish checks in `output_polish_checks.py` run through `test_output_urls.py --ui`. They verify equal desktop columns/edges, stacked panels, consistent 64 px URL/Copy rows, active-port control URLs, unchanged OBS URLs, Bitfocus Companion labels/actions, final ScoreSight card order and read-only regex. Clipboard tests compare the exact requested pattern through the Clipboard API, fallback capture and real headless-browser clipboard readback, including simulated disconnected/connected/error states without ScoreSight I/O. The full offline UI regression remains required. Reuse unchanged backend/OCR/renderer evidence instead of rerunning exhaustive OCR matrices for this presentation-only change.

For v0.1.4, preserve every existing GitHub release/tag and all local packages/backups. The historical v0.1.2 removal authorization does not apply. Commit the verified source, integrate normally into main, create a new v0.1.4 tag and publish stable Latest with the three ZIPs and SHA256SUMS.txt. Verify all four public unauthenticated downloads and main/tag/source identity. Stop development after publication; further application changes require a new owner request. See [release verification](docs/VERIFICATION-v0.1.4-release.md).
