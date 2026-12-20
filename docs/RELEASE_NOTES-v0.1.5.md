# Field Scoreboard v0.1.5 — Shot Clock Improvements

Three amber buttons give you quick access to the shot durations you use most. The combined clock controls now show which actions are available. Optional OCR protection keeps false shot clock readings off the overlay near the end of a period.

### Known issue — Basketball shot clock preset

The default shot clock presets in v0.1.5 are 14, 25 and 28 seconds.

For standard FIBA basketball, change the second preset from 25 to 24 seconds using Shot clock → Duration presets → Edit.

The customized value is saved automatically after pressing Save and persists across application restarts.

Restore defaults currently restores 14, 25 and 28 seconds.

The default preset correction to 14, 24 and 28 seconds is planned for the next maintenance release.

## Editable shot clock durations

Choose **Live control → Shot clock → Duration presets → Edit**. The touch-friendly dialog lets you set each of the three buttons independently using large − and + buttons or direct entry from 1 to 3600 whole seconds. **Save** updates the labels and keeps the values across restarts without changing either clock. **Cancel** or Escape leaves the saved values alone. **Restore defaults** fills the dialog and waits for Save.

Press an amber button to apply its duration immediately. Reset uses the last applied duration. Both actions resume the shot clock only while the match clock is running internally. Match duration presets still wait for Set. Existing configurations, saved preset values, profiles and HTTP commands remain compatible. Bitfocus Companion requests still use the seconds in their JSON body.

## Combined clock feedback

When both clocks run, only **Pause both** is available. When neither runs, only **Start both** is available. When one runs, both actions are available. The controls follow the current server state, including individual and Bitfocus Companion actions. OCR ownership of either clock disables both actions.

## Optional shot clock OCR protection

Some scoreboards replace the shot digits with **SHOT** or symbols near the end of a period. ScoreSight can read these as numbers and make a hidden shot clock reappear.

**Keep shot clock hidden after Auto-hide** is off by default. It requires **Auto-hide shot clock** and OCR control of both clocks. Find the switch under **Live control → ScoreSight OCR → Match clock → Shot clock OCR protection**. Period OCR is optional.

Once accepted readings trigger Auto-hide, the shot clock stays hidden in Live preview, floating preview, the Layout editor and OBS. The controls still show the accepted time. **Legitimate late-period shot clock resets also stay hidden.** A confirmed Match clock reset or new period restores normal visibility under the Auto-hide rule.

To position an otherwise hidden shot clock in the Layout editor, temporarily disable Auto-hide before going live. This changes live output immediately. Turn Auto-hide back on after positioning.

A manual period increase, two matching higher Period OCR readings against a confirmed reference, or a confirmed match reset restores normal Auto-hide. The reset test requires two consecutive accepted readings at least 30 seconds above the reference, with at most two seconds of countdown between them. The rise threshold is half the configured duration for periods under a minute. See the [complete reference, confirmation and override rules](USER_GUIDE.md#shot-clock-ocr-protection). Automatic recovery preserves protection. Taking either clock manual, explicit Disconnect, retry after failure, or disabling either switch clears it.

## Installation and upgrades

Download the Windows or Linux x64 ZIP and extract the complete archive. No new runtime dependencies are required. Before upgrading, stop the old application and back up `config.json`, `profiles/` and `backgrounds/` together. Keep the same launch mode and configuration path. See the [installation and OBS instructions](../README.md), [user guide](USER_GUIDE.md) and [Bitfocus Companion setup](COMPANION_SETUP.md).

**ScoreSight users must update the Time recognition regex for hundredths** if they have not already done so. Copy the pattern from **Output & API → Optional ScoreSight connection** and apply it in ScoreSight. See the [Time filter instructions](RELEASE_NOTES-v0.1.4.md#scoresight-setup-for-hundredths).

The [verification record](VERIFICATION-v0.1.5-release.md) distinguishes automated checks from venue testing. A live water polo production remains unverified.

## Isolated rehearsal

Check the downloaded ZIP against `SHA256SUMS.txt`.

Extract into a separate writable folder. Keep the stable installation and its data intact. If testing existing artwork, copy a backup of `config.json`, `profiles/` and `backgrounds/` together into the separate `rehearsal/` directory. Use a free loopback port and the explicit test configuration below.

On Windows, run from the extracted Windows folder.

```powershell
.\fieldscoreboard-console.exe --config .\rehearsal\config.json --listen 127.0.0.1:18790 --open=false
```

On Linux, run from the extracted Linux folder.

```bash
chmod +x fieldscoreboard
./fieldscoreboard --config ./rehearsal/config.json --listen 127.0.0.1:18790 --open=false
```

1. Open `http://127.0.0.1:18790` and `http://localhost:18790/overlay`. Verify the three amber buttons. If using a copy of existing settings, check that saved presets remain intact. Try **Edit → Restore defaults** and confirm 14, 25 and 28. Cancel, then start both clocks, pause one and check that both combined actions become available. Start both again. Save 12, 18 and 30 while the clocks run. Check continuity, pause both, apply 18 and verify Reset. Restart with the same command and confirm the buttons persist and the clocks are Ready.
2. From the extracted **Source** folder, run `python scripts/simulate_ocr_clock.py --shot --port 18199`. Connect the test scoreboard to `http://127.0.0.1:18199`. Choose countdown, enable Auto-hide, then follow **Time** and **Shot Clock**. This loopback simulator has no Period field. Each pair lasts four seconds.
3. Compare a cycle with protection off and a cycle with it on. At 30.01 / 30 the field should be visible. At 30.00 / 30 it hides. With protection on it stays hidden at 29.99 / 5, 25 / 14, 23.45 / SHOT, 9.75 / 1 and zero. SHOT is rejected and the previously accepted 14 remains in the controls. At 8:00 / 30, visibility returns after confirmation.
4. While hidden after a false digit, stop the simulator with Ctrl+C. The lost connection should retain the hidden state. Restart it and let polling recover. Try manual takeover separately. Explicit Disconnect releases both clocks and requires Follow again.

For real hundredths, keep the [v0.1.4 ScoreSight Time filter](RELEASE_NOTES-v0.1.4.md#scoresight-setup-for-hundredths) updated. Field Scoreboard never changes ScoreSight settings. A repeated cached result can resemble a stable scoreboard reading. Rehearse on the actual scoreboard, camera and OBS installation before production.
