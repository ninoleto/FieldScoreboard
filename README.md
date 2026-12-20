# Field Scoreboard

**A sports scoreboard and graphics editor for OBS Studio, for Windows and Linux.** Control scores, fouls, periods and two independent clocks from a large, touch-friendly web panel. Use manual controls or optionally follow recognised values from ScoreSight. Arrange artwork and scoreboard fields in one transparent 1920×1080 Browser Source.

**Field Scoreboard v0.1.5 — stable release for Windows and Linux.** Free and open source under the [MIT licence](LICENSE). No cloud account or additional application runtime is required. ScoreSight is optional. [Release notes](docs/RELEASE_NOTES-v0.1.5.md) · [Verification and limitations](docs/VERIFICATION-v0.1.5-release.md)

- Set three independent shot clock durations in a touch-friendly editor. The amber buttons remember your choices across restarts.
- **Start both** and **Pause both** reflect both clocks, including changes made through HTTP or Bitfocus Companion. Existing configurations and commands remain compatible.
- Optional OCR protection keeps false shot clock readings off Live preview, floating preview, the Layout editor and OBS near the end of a period.

**Standard FIBA basketball** — the v0.1.5 defaults are 14, 25 and 28 seconds. Choose **Shot clock → Duration presets → Edit**, change the second value to **24** and press **Save**. Restore defaults returns it to 25.

## Download and start

**[Download for Windows](https://github.com/ninoleto/FieldScoreboard/releases/download/v0.1.5/FieldScoreboard-Windows-v0.1.5.zip)** · **[Download for Linux](https://github.com/ninoleto/FieldScoreboard/releases/download/v0.1.5/FieldScoreboard-Linux-v0.1.5.zip)**

[Source ZIP](https://github.com/ninoleto/FieldScoreboard/releases/download/v0.1.5/FieldScoreboard-Source-v0.1.5.zip) · [SHA-256 checksums](https://github.com/ninoleto/FieldScoreboard/releases/download/v0.1.5/SHA256SUMS.txt) · [GitHub release](https://github.com/ninoleto/FieldScoreboard/releases/tag/v0.1.5)

Extract the whole ZIP into a writable folder before running it.

**Windows:** double-click `fieldscoreboard.exe`. It opens the browser and a notification-area icon with **Open Field Scoreboard**, **Open data folder** and **Exit Field Scoreboard**. Closing the browser leaves the app running; use the tray menu to exit. For portable storage beside the executable, use `start-portable.cmd`. `fieldscoreboard-console.exe` is included for diagnostics.

**Linux:** open a terminal in the extracted folder:

```bash
chmod +x start-portable.sh fieldscoreboard
./start-portable.sh
```

**No sudo is needed.** The terminal stays open while the application runs; stop it with **Ctrl+C**. The launcher uses portable storage in the extracted folder. Linux has no tray. Running `./fieldscoreboard` directly uses the user configuration folder; add `--open=false` for headless use.

Open the control panel at **http://localhost:8790** on the host computer; **http://127.0.0.1:8790** is an alternative. Both work offline. Existing settings remain compatible. Before upgrading, stop the app and back up `config.json`, `profiles/` and `backgrounds/` together. Extract the new version into a separate writable folder. For portable use, copy that data into the new folder before starting; for direct executable use, keep the same user configuration location. Keep the same launch mode so the intended settings are used. See [configuration locations and backups](docs/USER_GUIDE.md#configuration-and-backups).

## Put it in OBS

1. Create a **Scoreboard** scene and add a **Browser Source**. Turn **Local file** off. Copy the primary local URL from **Output & integrations** (`http://localhost:8790/overlay` at the default port), width **1920**, height **1080**.
2. Import your graphic in **Layout editor**, arrange the fields and choose **Save layout**. PNG alpha and uncovered areas remain transparent in OBS; the checkerboard is editor-only.
3. Add the Scoreboard scene as a **Scene Source** over your camera scene. Scale/position the nested scene while keeping the Browser Source at 1920×1080. Leave **Shutdown source when not visible** and **Refresh browser when scene becomes active** off.

The same-computer alternative is `http://127.0.0.1:8790/overlay`, with its own Copy button. Both addresses work without internet or an active network connection. Keep Field Scoreboard running. The OBS card uses the actual active port, including when a different saved port is waiting for restart.

**Browser Source missing on Linux?** Check which OBS installation you launched. If the official Flatpak is installed, launch it explicitly with `flatpak run com.obsproject.Studio`. See [OBS setup and troubleshooting](docs/USER_GUIDE.md#obs-setup), [OBS Browser Source documentation](https://obsproject.com/kb/browser-source) and [official Linux installation guidance](https://obsproject.com/kb/linux-installation).

## Operate the scoreboard

- Large team-name fields, scores, fouls and periods; exact numeric entry and consistent ± controls. **Period format** selects Number, Ordinal or Quarter. **OT** overrides the label while retaining the numeric period and chosen format.
- Independent match and shot clocks, **Start both / Pause both**, and immediate **−5s / −1s / +1s / +5s** corrections. Match **5/8/10/12/20-minute presets** fill pending setup; press **Set match clock** to apply. The three shot presets apply immediately. In v0.1.5 use **Duration presets → Edit** to change the default 14, 25 and 28 seconds. Saving changes only the buttons. Shot Reset/Set/presets resume only if the match clock is internally running, without changing it. Output formats apply immediately, independently of Set.
- Optional **shot auto-hide** hides output when shot time is at least remaining match time or the match has expired. Timing is unaffected. [Shot clock OCR protection](docs/USER_GUIDE.md#shot-clock-ocr-protection) defaults off and requires Auto-hide and OCR control of both clocks. Once hidden, even a legitimate late shot reset stays hidden until a new period or confirmed Match clock reset restores ordinary visibility. Temporarily disable Auto-hide before positioning a hidden shot clock in the Layout editor. **Foul indicators** applies numeric/dot styles and dot maximum immediately. Restart retains saved game/configuration but returns clocks to Ready.
- Optional floating previews in Live control and Layout editor keep the saved output or unsaved layout draft visible while scrolling.
- Touch-friendly dialogs at every screen size, large buttons, polling-safe drafts and narrow-screen **Menu** navigation.
- Nine editable scoreboard elements: position, font, **Bold inside Font**, color, alignment and visibility. Normal mode supports selection/dragging; optional **Free transform** reveals resize handles. Background sizing uses four always-visible buttons: Fit entire image, Fill canvas, Original size and Stretch to canvas. The selected mode is highlighted; manual changes show Custom sizing. Aspect lock and precise controls remain below. Use **Edit background — move & resize** to manipulate the image. The top actions are **Restore Defaults / Discard / Save Layout**; Restore Defaults keeps its element-position/size reset scope. A separate full-width **Layout profiles** card sits below the aligned editor columns; presets preserve live game values.
- Fine-position arrows use **5/10/20 px**, default **5 px**. X/Y ± remains **1 px**. Saved geometry uses logical 1920×1080 coordinates.

[The user guide](docs/USER_GUIDE.md) covers operation, editing, recovery and limits.

The Output & API page keeps equal-width OBS and network panels on desktop, with the full-width Bitfocus Companion HTTP Builder and Optional ScoreSight connection reference below. The network panel offers separate **Primary — localhost** and **Alternative — 127.0.0.1** control interface URLs, both using the active port and neither ending in `/overlay`. The bottom ScoreSight reference includes the copyable Match clock Universal regex and setup steps; it remains available offline without connecting to ScoreSight.

## ScoreSight, LAN and Bitfocus Companion

**ScoreSight OCR** is at the bottom of Live control. Connect to discover fields, then follow match time, shot time, home/away scores, home/away fouls and period independently. Missing fields remain manual. Period OCR accepts 3, 3rd or Q3 independently of display format. Rejected/missing readings hold the last value; **Take manual control** retains that value and pauses a clock. Separate **Connect** and **Disconnect** buttons use a shared status badge. Disconnect stops polling, returns all followed fields to manual with values retained, and leaves followed clocks paused. Reconnect requires explicit Follow OCR again. Restart starts manual and disconnected. **Successful HTTP readings do not prove fresh camera video.** See [OCR setup, validation and freshness limitations](docs/OCR_PLAN.md).

For match time, optionally enable **Automatically change clock format in the final minute**. Choose whole seconds, tenths or hundredths, then Final-minute appearance and Leading zero below 10 seconds. Appearance examples use 29 seconds; leading-zero examples use 9 seconds, both with the selected precision. The preferences are independent: hiding the leading zero leaves 10–59.99 seconds unchanged. Existing Match clock Output format controls minute padding. Match OCR accepts hundredths independently of these display preferences. **ScoreSight users must update the Time recognition regex to accept hundredths.** Copy the built-in pattern from Output & API → Optional ScoreSight connection and apply it in ScoreSight Box settings, below Format; see [setup instructions](docs/RELEASE_NOTES-v0.1.4.md#scoresight-setup-for-hundredths). The examples update with your choice. This changes appearance only: following OCR still works when the switch is off, using your normal Match Clock output format. Taking manual control restores that normal format.

In **Output & API**, enable LAN access, save and restart. Use the selected real adapter address on other machines. Remote control needs an **Authorization: Bearer** header; copy or rotate the token locally. The read-only LAN OBS URL needs no token on permitted private clients. HTTP is unencrypted; use a trusted network. The **Bitfocus Companion HTTP Builder** generates requests for Generic HTTP Requests, without a dedicated Bitfocus Companion module or live feedback. See [LAN/authentication](docs/USER_GUIDE.md#lan-and-authentication) and [Bitfocus Companion setup](docs/COMPANION_SETUP.md).

## Verification and development

[v0.1.5 verification](docs/VERIFICATION-v0.1.5-release.md) covers the stable release. [v0.1.4 verification](docs/VERIFICATION-v0.1.4-release.md) records the previous stable release and owner acceptance. A live water polo production still requires a venue rehearsal. Automated touch emulation is separate from physical touchscreen, tray, real camera, venue OBS and separate-machine LAN/Bitfocus Companion checks. Earlier acceptance and test records remain in the repository.

Automatic sport rules, NDI, direct OBS control and verified video freshness are **not implemented**. Contributions start with [CONTRIBUTING.md](CONTRIBUTING.md), [architecture](docs/ARCHITECTURE.md), [AGENTS.md](AGENTS.md) and [handoff](handoff.md). Field Scoreboard is separate from Field Timer and is not affiliated with OBS Studio, ScoreSight or Bitfocus Companion.
