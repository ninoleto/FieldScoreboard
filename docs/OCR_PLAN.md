# ScoreSight connection: current scope and future work

## Shot clock protection in v0.1.5

The full-width Match clock card has an optional **Keep shot clock hidden after Auto-hide** switch beneath final-minute formatting. It defaults off. Both clocks must follow OCR and Auto-hide must be on. A qualifying accepted clock pair holds the shot display hidden despite later false digits or a real late reset. Clock observations continue normally. Automatic connection recovery preserves the hidden state. A confirmed period advance or match reset restores normal Auto-hide. Period OCR is optional. [Exact conditions and operator override](USER_GUIDE.md#shot-clock-ocr-protection) · [Local water polo simulation](RELEASE_NOTES-v0.1.5.md#isolated-rehearsal).

## Match clock formatting since v0.1.4

**Automatically change clock format in the final minute** remains optional and default-off inside ScoreSight → Match clock. **Time precision** maps Whole seconds / Tenths / Hundredths to `SS` / `SS.t` / `SS.tt`. **Final-minute appearance** retains `visible` / `invisible` / `clean` (default clean), followed by **Leading zero below 10 seconds**, which maps Show / Hide to `show` / `hide` (default Show). The shared large choice dialog updates all affected examples and preserves keyboard focus.

Recognition accepts one/two second digits with an optional one/two-digit dot fraction, from 0 to 59.99, regardless of output settings. Colon readings retain one to five minute digits, exactly two second digits and the 10080:00 upper limit. The owner confirmed hundredths recognition with the updated regex and correct shot auto-hide. This seconds-padding correction changes neither the parser nor the regex. Shot and other parsers are unchanged. ScoreSight must accept hundredths upstream: use the [custom regex and setup](RELEASE_NOTES-v0.1.4.md#scoresight-setup-for-hundredths).

While Match OCR follows and the override is enabled, values at or above 60 seconds display as MM:SS or M:SS according to the existing Match clock Output format (M:SS uses one minute digit; the other formats use two during automatic output). Below 60, selected precision truncates rather than rounds: 59.99 becomes 59, 59.9 or 59.99; 30.6 becomes 30.60 at higher precision. Show zeros includes 00: or 0:, Hide zeros includes only the visible colon with reserved minute width, and Seconds only omits the visible prefix. Whole seconds reserve prefix space; visible/invisible fractions retain columns. Clean fractional output uses natural width and saved anchors. Below 10 seconds, Show/Hide leading zero yields 09/9, 09.8/9.8 or 09.85/9.85, including 00/0 and their fractional zero forms. Show zeros retains the minute prefix from Output format; Hide zeros and whole seconds keep the reserved minute and right-aligned seconds columns. Clean fractional output has natural width. Appearance examples always use 00:29 / :29 / 29; leading-zero examples use 09 / 9. Both append the selected fractional precision, independently of the other preference. Short help explains the below-10 boundary; toggling leading zero leaves 10–59.99 output unchanged. Colon-plus-fraction strings are output forms only. There are no independent ticks. Invalid/rejected/missing observations and connection loss retain the exact last accepted value.

The override never writes `layout.main_clock_format`. Takeover/Disconnect/explicit reconnect restores the saved manual format with the same paused duration; manual rounding rules still apply. The preference persists outside Layout/presets and survives source address/mapping changes and restart. Following and connection remain runtime-only and must be explicitly activated again. Toggling the setting does not alter ownership or the held value. Disabling uses the configured Match Clock Output format and its existing rounding while accepting subsequent decimals at full precision. Presentation changes do not invalidate cached or in-flight observations. Valid readings may become available to follow while manual, but only explicit Follow OCR takes control.

Field Scoreboard supports seven independent targets: **match clock, shot clock, home/away scores, home/away fouls and numeric period**, with older saved mappings preserved.  The entire ScoreSight section is at the **bottom of Live control**, after scores, fouls, period, Both clocks and both individual clock panels and Foul indicators, before the footer. Polling does not scroll or move focus there.

1. Enter the ScoreSight address, default `http://127.0.0.1:18099`. The connection is made by the Field Scoreboard server, not the browser/tablet. A private LAN IP is also supported.
2. Choose **Connect**. A separate **Disconnect** button stops monitoring. The top-right badge uses text and color: **Not connected** (red), **Connecting…** (amber), **Connected** (green), and **Connection failed** or **Connection lost** (red). Connect is disabled while connecting/connected; Disconnect is enabled while monitoring, including failed/lost states. Buttons guard pending requests against duplicates. The address stays locked until Disconnect. Backend connection status does not depend on which fields follow OCR, and a successful connection never verifies camera freshness. One connection monitors all discovered fields, without taking control. Suggested mappings are selected only when the corresponding names actually exist:

   | Target | Suggested source | Accepted values |
   |---|---|---|
   | Match clock | Time | M:SS / MM:SS (one to five minute digits, exactly two second digits, at most 10080:00), or final-minute SS / SS.t / SS.tt (0–59.99) |
   | Shot clock | Shot Clock | Whole seconds or M:SS / MM:SS, 0–3600 seconds |
   | Home score | Home Score | Whole numbers, 0–999 (one to three digits) |
   | Away score | Away Score | Whole numbers, 0–999 (one to three digits) |
   | Home fouls | Home Fouls | Whole numbers, 0–30 (one or two digits) |
   | Away fouls | Away Fouls | Whole numbers, 0–30 (one or two digits) |
   | Period | Period | Numbers (3), correct ordinals (3rd), or Q-prefixed values (Q3), representing 1–20 |

3. Each card has its own large source selector, recognised value, last accepted value, reading status and warnings. Choose another discovered field if needed. **Unconfigured — manual** explicitly removes a mapping and prevents automatic re-suggestion. Missing suggested fields remain unconfigured/manual. A saved mapping whose source disappears shows a missing-field warning.
4. Choose **Follow OCR** separately for each target. Mixed operation is supported: for example OCR match time and scores with a manual shot clock. Merely connecting or selecting a source never changes displayed values.
5. **Take manual control** immediately releases that target, retains its displayed value and leaves a clock paused. Press Start / Resume to time manually. Other targets keep following. Monitoring can continue, but following again always requires an explicit action.

6. **Disconnect** stops backend polling and cancels in-flight source requests. It returns all followed fields to manual with their displayed values retained; followed clocks stay paused. Address and source mappings remain, including explicit unconfigured mappings. **Connect** after Disconnect, or an explicit Connect retry after failure/loss, never restores ownership or starts a clock. Select Follow OCR again for each desired target. Independent manual clocks are unaffected.

Clocks follow accepted source values without an independent internal countdown. Source pauses and resets appear in subsequent readings; a valid zero is accepted. Missing, rejected or malformed readings never clear a field or turn it into zero. Failure of one field does not block the others. Connection loss holds displayed OCR values while monitoring continues; automatic source recovery updates only targets still following. Disconnect or an explicit Connect retry releases that ownership, so subsequent readings cannot change the displayed values until Follow OCR is chosen again.

Manual controls and API/Companion actions cannot change an OCR-owned field. **Both clocks actions reject the entire operation when either clock follows**, leaving both unchanged. Reset scores & fouls rejects the entire operation while any score, foul count or period follows; no other value is reset. Other manual controls remain available. Because OCR cannot prove running status, a manual shot Reset/Set/preset stays Ready while the match clock follows OCR; start the shot clock explicitly. Normal conditional shot-reset behavior returns in manual mode. Auto-hide compares the effective match and shot values (configured duration minus elapsed for count-up match time).

Foul observations update the underlying count for either numeric or dot displays. Numeric period observations never toggle OT; they update the saved number shown when the operator turns OT off. OT remains an explicit manual display switch, including during period OCR. Team names are not mapped. Layout edits/presets preserve game values and OCR ownership.

## Validation and freshness

ScoreSight v0.4.3's observed full JSON format is an array:

```json
[{"name":"Time","text":"12:34","state":"SameNoChange","rect":{"x":1,"y":2,"width":100,"height":50}}]
```

Only `Success` and `SameNoChange` are accepted. `FailedFilter`, `Empty`, unknown statuses and malformed values are rejected independently. Seconds in colon-formatted times must be 00–59. Final-minute decimal input is accepted for Match clock independently of its display override. Signs, guessed digits and silent clamping remain forbidden. Period alone accepts case variations and surrounding whitespace; other targets retain their strict whitespace rules. Period parsing matches the entire value: 3, 3rd and Q3 normalize to 3; 13rd, Q3rd, Period 3, Q 3 and out-of-range values are rejected. Numeric digits may retain a leading zero (03); suffixes must match the number, including 11th/12th/13th. Duplicate names or invalid value/status types reject that source field without blocking valid other fields. An invalid whole response, timeout or HTTP error holds all values.

The match-clock parser intentionally accepts the reported dot-separated final-minute format and the [documented ScoreSight Time mm:ss, Time ss.d and Time 0–59 forms](https://royshil.github.io/scoresight/box-settings.html#format). It rejects `60.0` (use `01:00`), `55:4`, `00:55.4`, comma decimals, more than two fractional digits and surrounding whitespace. These alternatives are not guessed or normalized. Documentation/schema verification is separate from live camera validation; this development task used only a simulated source.

The observed `/json` endpoint supplies **no detection timestamp, frame sequence or video heartbeat**. HTTP Date, no-cache headers and repeated responses do not prove live video. Shared freshness guidance appears once above the seven cards. After three seconds without a numeric change, a card warns that its source may be paused or stale. This cannot distinguish an intentional pause from frozen/cached video; inspect ScoreSight. Last-change age measures observed numeric changes, not detection freshness.

The schema/status contract was checked against the [official HTTP API guide](https://royshil.github.io/scoresight/http_server.html) and a live endpoint in test.9; test.10 directly observed Time and Home Score. Test.11 live availability/results are recorded separately in its verification record. An optional overlay change counter is not a video heartbeat.

## Backend, persistence and API

One Go worker polls approximately five times per second with an 800 ms request timeout, bounded response size and no overlapping requests. It uses fixed `/json` GET requests, disables redirects/proxies and sends no Field Scoreboard credentials upstream. HTTP(S) addresses accept localhost or literal loopback/private IPs; credentials, query strings and arbitrary paths/public hosts are rejected. A pasted `/json` suffix is normalized.

Recognition is independent of **Period format** (Number/Ordinal/Quarter) beside the manual controls. The period remains numeric; raw source text stays in Recognised value, and the period card's last accepted value is the normalized number. OT overrides the displayed label without changing the chosen format, and OCR never toggles OT.

Address and mappings persist in optional config `ocr`. Test.9 `field` settings migrate to the main mapping. Suggestions are saved; an explicit empty mapping stays empty. Connection, observations, ownership and clock progress are runtime-only. Accepted score, foul and period changes use normal game persistence, without writing identical reads repeatedly. **Restart is manual/Ready and disconnected** with saved scores and mappings retained. Disconnect before changing the address. An individual manual target can be remapped while others follow.

All routes below require JSON content type and the existing bearer header for remote callers:

| POST route | Body |
|---|---|
| `/api/ocr/connect` | `{"address":"http://127.0.0.1:18099"}` |
| `/api/ocr/disconnect` | `{}`; cancel monitoring and release all followed targets |
| `/api/ocr/field` | `{"target":"main","field":"Time"}` (empty field unconfigures) |
| `/api/ocr/follow` | `{"target":"main"}` |
| `/api/ocr/manual` | `{"target":"main"}` |
| `/api/ocr/time-format` | `{"enabled":true,"final_minute_format":"SS.tt","final_minute_style":"clean","second_leading_zero":"show"}`; match clock only; format is SS, SS.t or SS.tt |

Targets are `main`, `shot`, `home_score`, `away_score`, `home_fouls`, `away_fouls`, `period`; omitted target means `main` for test.9 API compatibility. `/api/state` exposes per-target status under `ocr.targets` and retains legacy main aliases. The read-only OBS feed exposes effective clock/score values, without OCR address, source list or warnings.

Optional config `ocr.main_time_format` stores `enabled` (missing = false), `final_minute_format` (missing/empty = SS), optional `final_minute_style` (missing/empty = clean), and optional `second_leading_zero` (missing/empty = show). `/api/state` exposes their effective defaults under the same OCR key; sanitized OBS contains only the resulting clock display/value. POST requires enabled and final_minute_format; omitted style/leading-zero fields retain the existing preference. The removed `minute_leading_zero` config key is ignored; the endpoint accepts and ignores that obsolete string from earlier candidate clients. It rejects other unknown keys/invalid types, and uses the existing JSON/authentication boundary. State formats the display in Go once for both preview and OBS. Internally each observation contains either an integer game value or an exact `time.Duration`; integer arithmetic preserves hundredths through observation, following, invalid-value holds, and takeover. Presentation changes leave per-target revisions intact. Existing takeover/mapping/connection revisions still reject stale responses; output settings never acquire ownership.

Disconnect invalidates the entire connection generation, so late successes/failures cannot change any state even after reconnect. Per-target revisions separately discard late responses for individual takeovers/mapping changes. The state includes `ocr.monitoring` independently of `ocr.connection` and field ownership. Repeated Connect calls for the same healthy/pending connection are idempotent; changing an active address is rejected until Disconnect. Takeover does not wait for network I/O. Browser poll responses begun before a control action are also discarded. OCR never repeatedly invokes Set/Start or alters configured durations/direction.

## Evidence and future work

See [v0.1.4 release verification](VERIFICATION-v0.1.4-release.md), [clock hotfix verification](VERIFICATION-v0.1.4.md), [v0.1.3 release verification](VERIFICATION-v0.1.3.md), historical [v0.1.2 release verification](VERIFICATION-v0.1.2.md), [v0.1.1 review verification](VERIFICATION-v0.1.1.md), [v0.1.0 release verification](VERIFICATION-v0.1.0.md) and the historical [test.17 shot/name verification](VERIFICATION-v0.1.0-test.17.md), [test.16 preset/font verification](VERIFICATION-v0.1.0-test.16.md), [test.15 clock verification](VERIFICATION-v0.1.0-test.15.md), [test.14 interface verification](VERIFICATION-v0.1.0-test.14.md), [test.13 period verification](VERIFICATION-v0.1.0-test.13.md), historical [test.12 regression checks](VERIFICATION-v0.1.0-test.12.md), [test.11 verification](VERIFICATION-v0.1.0-test.11.md) and historical [test.9 verification](VERIFICATION-v0.1.0-test.9.md). On 2026-11-06 the operator reported match-clock OCR working in the home setup with test.9. **This is not venue validation.** Automated source pauses/resets/failures are simulations; Field Timer and the live source were not controlled by those tests.

Future work: verified detection freshness if supplied upstream, confidence/stability policy, multiple sources and venue evaluation. Automatic sport rules and guaranteed OCR accuracy are not included.
