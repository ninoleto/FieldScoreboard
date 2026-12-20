# Field Scoreboard v0.1.5 — stable release verification

December 20, 2026 · [GitHub release](https://github.com/ninoleto/FieldScoreboard/releases/tag/v0.1.5) · [Release notes](RELEASE_NOTES-v0.1.5.md)

## Accepted application

The owner approved the corrected v0.1.5 candidate for stable publication. Before documentation edits, all 141 source files matched the accepted Source ZIP byte for byte. All four candidate file hashes, ZIP CRCs and member hashes matched the retained delivery records. The Windows GUI, console and Linux x64 executables came directly from those ZIPs. No executable was rebuilt. The defaults remain 14, 25 and 28 seconds. See the [basketball workaround](USER_GUIDE.md#shot-clock-presets).

The [accepted candidate checks](VERIFICATION-v0.1.5-final.md) give the executable SHA-256 values and cover saved and missing presets, touch editing, visual states, combined controls, expiry, external HTTP commands, simulated OCR protection, shared visibility and extracted Windows and Linux smoke tests. The [earlier checks](VERIFICATION-v0.1.5.md) cover unchanged concurrency, OCR matrices and rendering. These tests are reused for publication.

## Publication checks

The publication set is separate from both candidate sets. Only Markdown files may differ from the accepted source. The release checks compare package contents with the source inventory, staged Git blobs and release commit. They verify ZIP integrity and SHA-256, executable identity and permissions, local links and anchors, and scan for secrets, personal paths and local data. The release includes Windows, Linux and Source ZIPs and `SHA256SUMS.txt`. Use the release manifest for downloads because documentation changes alter ZIP hashes.

The annotated v0.1.5 tag identifies the source commit. The post-upload checks compare remote main, the peeled tag, the public source tree and all four anonymous downloads with the local release. The completion record is stored separately in `.test/publication-v0.1.5/publication-receipt.json` so post-upload evidence does not require changing the release commit.

## Limits

The earlier read-only ScoreSight check had no live source response. Automated OCR used simulated input. Browser tests covered the OBS overlay page. Live camera freshness, physical touch, Windows tray interaction, production OBS, separate-machine LAN and Bitfocus Companion operation and a live water polo broadcast remain unverified.
