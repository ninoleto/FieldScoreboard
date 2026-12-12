# Field Scoreboard v0.1.4 release verification

The owner manually tested and accepted the final v0.1.4-output-polish candidate on December 12, 2026 and explicitly authorized stable GitHub Latest publication. The release incorporates the accepted clock hotfix, seconds-padding clarification, localhost URLs and Output & API polish. No additional feature or application change is included in publication.

## Accepted source and executable identity

Before finalizing documentation, all 134 public source files exactly matched the accepted Source ZIP in `dist/v0.1.4-output-polish/`. Its three ZIPs passed CRC and SHA-256 verification against the retained manifest and previous delivery receipt. All three native executables match the candidate hashes below. Publication preserves these executable bytes without rebuilding. Embedded VCS metadata consequently retains the v0.1.3 baseline revision with modified=true from the verified build; the application version is v0.1.4. The release tag identifies the finalized source and documentation, not a new binary build.

| Tested executable | SHA-256 |
| --- | --- |
| Windows GUI | `0978e15337ec3292ac0797edf9cfd89c6703c8fadc70fe2da3e2078b6256a642` |
| Windows console | `dbc6334ff1be791435d6f9e5955cb841629fe164d1f1377f1ab3a48cfe66f956` |
| Linux x64 | `f817e807a2117a505081819123f3e335bc2d751595e3909675c2bc1b2f06cd62` |

The complete working diff, including previously uncommitted code, tests and docs, is reviewed against v0.1.3 before committing. The public source inventory is explicit; personal configuration, artwork, API tokens, tool environments, caches, screenshots, test logs and generated binaries are excluded from Git and Source ZIP. Historical public documentation remains included. `.gitattributes` preserves exact tested file bytes across checkouts.

## Reused verification

No application, launcher or regression-test bytes change in publication. Existing checks therefore remain applicable:

- [Clock and seconds-padding verification](VERIFICATION-v0.1.4.md): strict integer hundredths, 72 settings × 22 readings, 162 same-reading padding comparisons, all precision/style/anchor combinations, held/rejected data, takeover/reconnect, compatibility/persistence and shared rendering. The exhaustive OCR matrices are simulated, and are not repeated for documentation-only publication.
- [Local address verification](VERIFICATION-v0.1.4-localhost.md): existing loopback/LAN listener, localhost/127.0.0.1, active port and unchanged authentication/sanitized overlay boundaries.
- [Final Output & API verification](VERIFICATION-v0.1.4-output-polish.md): fresh Windows Go tests/vet, seven JavaScript syntax checks, offline UI regression, exact real-browser regex clipboard readback and fallback, 375/500/1000/1440/1920 px, 200%/400% zoom, keyboard/mouse/emulated touch, drafts/focus and inspected screenshots.
- Extracted final-candidate Windows GUI/console and Linux x64 URL/HTTP tests and 1,500 transport requests on each tested transport platform passed. Native Linux ran in disposable Alpine/QEMU. The Linux backend test/vet/race run used Go 1.24.13 and GCC 14.2.0/musl; all 29 Go/module files were compared byte for byte before reusing that result.

Evidence remains under `.test/release-v0.1.4-seconds/`, its `clarity/` subdirectory, `.test/release-v0.1.4-localhost/` and `.test/release-v0.1.4-output-polish/`. Owner manual acceptance is separate from automation.

## Publication checks and retention

Publication-only evidence is stored separately in `.test/publication-v0.1.4/`. Its `before/` snapshot preserves 138 source/executable files, hashes for all 85 existing archives/manifests, and 626 existing final-candidate evidence files. Remote metadata records the two existing releases and eight attached assets, plus every existing branch/tag identity. All are retained; no release, tag, package or backup is removed.

Final documentation packages are generated with `scripts/package.py` into a separate `dist/v0.1.4-published/` set. `scripts/verify_packages.py`, `scripts/check_docs.py`, ZIP CRC/SHA-256, exact source/member/executable comparisons and secret/personal-path/runtime-data scans validate the publication artifacts. Only documentation differs from the accepted candidate. The original `dist/v0.1.4-output-polish/` remains unchanged.

The release is designated stable Latest at [Field Scoreboard v0.1.4](https://github.com/ninoleto/FieldScoreboard/releases/tag/v0.1.4), with `FieldScoreboard-Windows-v0.1.4.zip`, `FieldScoreboard-Linux-v0.1.4.zip`, `FieldScoreboard-Source-v0.1.4.zip` and `SHA256SUMS.txt`. Integrate normally into main without force-pushing and create a new, unused v0.1.4 tag. The publication gate requires unauthenticated downloads of all four assets to match local SHA-256, the downloaded checksum file to validate all three ZIPs, remote main and peeled tag to match the release commit, and every Source ZIP member to match that commit exactly.

Post-upload results and the final commit/tag/asset identities belong in `.test/publication-v0.1.4/publication-receipt.json`. That receipt distinguishes completed public verification from this pre-upload release record, without changing the committed source or assets after verification. Stop development once the publication gate passes.

## Remaining limitations

ScoreSight users must update their Time recognition regex to accept hundredths; [release instructions](RELEASE_NOTES-v0.1.4.md#scoresight-setup-for-hundredths) and the built-in offline reference provide the exact pattern. Copying never modifies ScoreSight settings automatically. Existing configurations/layouts remain compatible.

The upcoming live water polo production has not passed verification and remains a future operator check. Manual acceptance does not establish additional physical touchscreen, tray, camera/video freshness, production OBS or separate-machine LAN/Bitfocus Companion coverage. HTTP polling can return cached values and does not guarantee delivery of every physical hundredth. The Windows 10 offline address incident remains undiagnosed; automated native verification used Windows 11 and Linux. Linux has no tray. These boundaries are unchanged by publication.
