# Field Scoreboard v0.1.4 — clock compatibility and Output & API improvements

Stable Windows x64, Linux x64 and source release, December 12, 2026, based on v0.1.3. The owner manually tested and accepted the final v0.1.4-output-polish candidate and explicitly authorized stable Latest publication. The release preserves its tested executable bytes, with finalized documentation only. Existing releases, tags, candidate packages and backups are retained. [User guide](USER_GUIDE.md) · [Release verification](VERIFICATION-v0.1.4-release.md).

## Release highlights

- Match clock OCR accepts hundredths of a second.
- Choose whole-second, tenth or hundredth precision.
- Optional leading zero below 10 seconds, with independent final-minute appearance controls and clearer examples.
- Primary localhost and alternative 127.0.0.1 addresses use the active port.
- Aligned, touch-friendly Output & API panels and clear Bitfocus Companion terminology.
- Built-in offline ScoreSight regex reference with Copy regex.
- Existing configurations and layouts remain compatible.

**ScoreSight users must update their Time recognition regex to accept hundredths.** The application cannot receive readings that ScoreSight rejects. Use the pattern and instructions below; copying the reference does not change ScoreSight settings automatically.

## Output & API polish

The existing page order is preserved: equal-width OBS Studio and Output & network cards on desktop, full-width Bitfocus Companion HTTP Builder, then the existing Optional ScoreSight connection card before the footer. URL/Copy rows use matching 64 px targets and equal Copy widths within each panel. OBS instructions are a compact numbered block; security explanations remain. Panels stack on narrow screens.

Output & network now provides separately labelled localhost and 127.0.0.1 control interface URLs without `/overlay`, each with Copy and the actual active server port. The three OBS URLs remain. User-facing labels and explanations consistently use Bitfocus Companion. Builder commands, tokens and beginner guide remain functional.

The final ScoreSight card now includes Recommended ScoreSight recognition filters and the exact read-only Match clock Universal regex below, with Copy regex, supported readings and four setup steps. It works offline and independently of connection status; it never changes ScoreSight settings. Live OCR controls stay in Live control. Clock/OCR logic, rendering, binding, authentication, LAN behavior and configuration schema are unchanged.

The accepted candidate remains in `dist/v0.1.4-output-polish/`. Publication packages with finalized documentation are in `dist/v0.1.4-published/`; executable bytes are identical. All prior packages, verification evidence and backups are preserved.

## Local OBS address usability correction

Output & integrations now shows `http://localhost:PORT/overlay` as the primary same-computer OBS URL, with `http://127.0.0.1:PORT/overlay` as an alternative and a separate Copy button. Both use the actual active application port. Short help explains that neither address needs internet or an active network connection; Field Scoreboard must remain running. Open overlay follows the primary URL.

The operator reported a Windows 10 offline production where localhost worked and 127.0.0.1 did not. The cause remains unconfirmed: the preserved executable accepts both addresses with its existing loopback and LAN listeners in this test environment. Binding, LAN access, authentication, token handling, sanitized overlay endpoints, clocks and OCR are unchanged.

The preceding verified URL set uses `dist/v0.1.4-localhost/`; the previously verified `dist/v0.1.4-seconds/` and all backups remain intact. The address changes are a usability correction; the field incident remains undiagnosed.

## Production fix

A water polo scoreboard switches to hundredths in the final minute. v0.1.3 rejected readings such as `59.99` and retained the previous clock value. Match OCR now accepts `08:24`, `8:24`, `59`, `9`, `59.9`, `9.7`, `59.99` and `9.75` independently of automatic output settings. Exact hundredths use integer `time.Duration` arithmetic. Invalid, missing or rejected readings retain the last accepted value; there are no independent OCR ticks or extrapolation.

Automatic formatting remains off by default. When enabled while following Match OCR:

- **Time precision** offers Whole seconds, Tenths of a second and Hundredths of a second. `30.65` displays as `30`, `30.6` or `30.65`; `30.6` displays as `30.60` in hundredths mode.
- **Match clock → Output format** controls minute padding: `MM:SS` gives `08:24`, `M:SS` gives `8:24`. The redundant minute selector is removed.
- **Final-minute appearance** retains Show zeros, Hide zeros and Seconds only, and appears before the leading-zero selector. Examples always use `00:29`, `:29`, `29`, adding `.8` for tenths or `.85` for hundredths. Actual minute padding still follows Match clock Output format. Whole-second and visible/invisible styles retain aligned columns; clean fractional text uses natural width and the saved anchor.
- **Leading zero below 10 seconds** offers **Show leading zero — 09** (default) and **Hide leading zero — 9**. Its examples update to `09.8` / `9.8` or `09.85` / `9.85` with precision. Short help explains that suppression applies only below 10 seconds, including zero; 10–59.99 output is unchanged. The two preferences remain independent.

Live, floating and Layout editor previews and OBS use the same renderer. Preferences persist outside Layout profiles. Disabling automatic output or taking manual control restores the existing manual format and rounding, retaining the exact duration. Existing configurations load without manual migration. Earlier candidate `minute_leading_zero` values are ignored; saved Output format controls minutes and the new seconds setting defaults to Show. Shot clocks, ownership, game controls, auto-hide, authentication and Bitfocus Companion HTTP behavior remain intact. No runtime dependencies were added.

The owner tested the corrected Windows executable and requested this final UI wording/example correction. The owner also confirmed hundredths recognition using the updated ScoreSight regex and correct shot auto-hide. Both working paths remain unchanged; the later Output polish adds the owner-requested static regex reference below.

## ScoreSight setup for hundredths

**Update ScoreSight before using hundredths.** In Field Scoreboard, open Output & API → Optional ScoreSight connection → Recommended ScoreSight recognition filters and click **Copy regex**. In ScoreSight:

1. Select the Time detection box.
2. Open Box settings.
3. Replace the regex field below Format with the copied pattern.
4. Verify that readings are accepted.

Exact pattern:

```regex
^(?:\d{1,3}:[0-5]\d|[0-5]?\d(?:\.\d{1,2})?)$
```

The reference supports `08:00`, `8:00`, `59`, `59.9`, `59.99`, `09.10` and `9.10`, with one to three minute digits in colon readings. It is an offline reference, not an automatic ScoreSight settings update. Field Scoreboard's existing parser range and strict validation remain unchanged. The owner previously confirmed hundredths recognition and shot auto-hide; the new reference pattern and exact clipboard content are tested separately from live-camera freshness.

## Packages and isolated rehearsal

The [v0.1.4 GitHub release](https://github.com/ninoleto/FieldScoreboard/releases/tag/v0.1.4) provides `FieldScoreboard-Windows-v0.1.4.zip`, `FieldScoreboard-Linux-v0.1.4.zip`, `FieldScoreboard-Source-v0.1.4.zip` and `SHA256SUMS.txt`. Windows includes GUI and console executables; Linux has no tray. Verify SHA-256 before use. Final local publication copies are in `dist/v0.1.4-published/`. The accepted `dist/v0.1.4-output-polish/` set and all previous packages/backups remain untouched.

Keep the separate futsal installation on its existing stable version. Extract v0.1.4 to a separate writable folder for the water polo rehearsal. Back up `config.json`, `profiles/` and `backgrounds/` together. For a rehearsal with existing layouts, copy that data into a separate test directory; do not point both applications at the same live configuration. From the extracted Windows package:

```powershell
.\fieldscoreboard-console.exe --config .\release-test\config.json --listen 127.0.0.1:18790 --open=false
```

On Linux:

```bash
chmod +x fieldscoreboard
./fieldscoreboard --config ./release-test/config.json --listen 127.0.0.1:18790 --open=false
```

From the source package/check-out, run `python scripts/simulate_ocr_clock.py --port 18199`. Open `http://127.0.0.1:18790`, connect only this test scoreboard to `http://127.0.0.1:18199`, and explicitly Follow OCR for Time. The simulator holds each reading for four seconds:

```text
8:00 → 08:00 → 01:01 → 1:00 → 59.99 → 59.98 → 59.9 → 30.65 → 10.01 → 10.00 → 9.99 → 9.85 → 9.8 → 9 → 09.05 → 9.04 → 00.01 → 00.00 → 0 → 10 → 1:00 → 8:00
```

It also sends malformed/rejected readings to demonstrate retention. Check automatic ON/OFF, both MM:SS/M:SS Output formats and all precision/seconds-leading-zero/appearance choices, preview and `/overlay`, takeover, reconnect and restart. Reconnect does not restore ownership. Restart is Ready/manual/disconnected. For the actual broadcast, rehearse the ScoreSight filter and the transition with the real scoreboard under operator control, using a separate configuration; automated tests never manipulate that source.

## Verification limits

The polling rate is unchanged: accepting hundredths does not promise every physical hundredth reaches the browser. Physical touch, tray interaction, production OBS, real camera/video freshness, separate-machine LAN/Bitfocus Companion and venue rehearsal are separate operator checks. HTTP success can be cached and does not prove live video. The owner accepted the final candidate after manual testing. This does not establish a pass for the upcoming live water polo production, which remains a future operator check. Actual automated results and reused evidence are recorded in [release verification](VERIFICATION-v0.1.4-release.md).
