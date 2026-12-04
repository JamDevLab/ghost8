<div align="center">

<img src="res/drawable-nodpi/preview.png" width="96" alt="">

# SegLab

### Seven-segment LCD watch face for Wear OS

**English** · [Deutsch](README.de.md)

[![Release](https://img.shields.io/github/v/release/JamDevLab/seglab)](https://github.com/JamDevLab/seglab/releases/latest)
[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-blue)](LICENSE)
[![CI](https://github.com/JamDevLab/seglab/actions/workflows/ci.yml/badge.svg)](https://github.com/JamDevLab/seglab/actions/workflows/ci.yml)

</div>

SegLab is a digital watch face for Wear OS 4+ that looks like a classic LCD: big seven-segment digits with the unlit "ghost" segments shining through. It is written by hand in Google's [Watch Face Format](https://developer.android.com/training/wearables/wff), so there is no code running on your watch, and the whole APK is about 60 KB.

<p>
<img src="docs/screenshots/white.png" width="200" alt="White theme">
<img src="docs/screenshots/green.png" width="200" alt="LCD green theme">
<img src="docs/screenshots/amber-ring.png" width="200" alt="Amber theme with step goal ring">
<img src="docs/screenshots/ambient.png" width="200" alt="Always-on display">
</p>

## Features

- **Seven-segment time**: hours and minutes, 12 or 24 hours following your watch settings, plus seconds.
- **Ghost segments**: unlit segments shine through dimly, like a real LCD (can be turned off).
- **Date as DD/MM/YY** and the weekday in a 14-segment font.
- **Battery, steps and heart rate** at a glance.
- **Five color themes**: white, LCD green, amber, red, cyan.
- **Step goal ring** around the edge (optional).
- **Power-saving always-on mode**: thin, dimmed digits only.
- **English and German** settings.

Change the theme and options on the watch: long-press the watch face, then tap **Customize**.

## Privacy

- No ads, no tracking, no internet permission. The watch face only shows data that Wear OS hands to it.

## Quick start

1. Download `SegLab-X.Y.Z.apk` from the [latest release](https://github.com/JamDevLab/seglab/releases/latest).
2. On the watch, turn on **Developer options** and **Wireless debugging**.
3. Install it with [adb](https://developer.android.com/tools/adb) from your computer:

   ```sh
   adb pair <watch-ip>:<pairing-port>
   adb connect <watch-ip>:<port>
   adb install SegLab-X.Y.Z.apk
   ```

4. Long-press the current watch face, swipe to the end, tap **Add** and choose **SegLab**.

Check the download first with `sha256sum -c SHA256SUMS.txt`.

## Development

Requirements: Java 17+, Android SDK (build-tools and one platform), Google Chrome for the previews.

```sh
./build.sh validate      # tests: WFF schema validator
./build.sh               # build/seglab-<version>.apk, also runs Google's memory footprint check
tools/preview.sh all     # re-render the picker preview and docs/screenshots from the XML
tools/icons.sh           # re-rasterize icons/*.svg (needs rsvg-convert)
```

`build.sh` downloads Google's validator jars into `.tools/` on first use and checks their hashes. No Gradle is needed: the APK only contains resources (`android:hasCode="false"`).

### Project structure

| Path | Content |
|---|---|
| `res/raw/watchface.xml` | The whole watch face (layout, data, settings) |
| `res/font/` | DSEG fonts (OFL-1.1) |
| `icons/` | SVG sources of the step and heart icons |
| `tools/preview.html` | Small renderer for the WFF subset used here, for previews without an emulator |

### Known limitations

- The previews come from a browser renderer. Positions on a real watch can differ by a few pixels.
- Weekday names outside A–Z (e.g. accents) fall back to the system font, because DSEG only has Latin letters.
- Heart rate shows 0 until the watch has measured it.

## Contributing

Issues and pull requests are welcome, see [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Please report security issues privately as described in [SECURITY.md](SECURITY.md).

## AI assistance

This project was developed with the help of AI tools (Claude by Anthropic). The maintainer set the requirements, made the design decisions and reviewed and tested the results.

## License

SegLab is licensed under the [GNU Affero General Public License v3.0](LICENSE) or later (AGPL-3.0-or-later). Copyright (C) 2026 JamDevLab. Third-party components: [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

### Disclaimer

Provided without warranty (AGPL-3.0 sections 15 and 16). The heart rate and step values come from the watch and are not suitable for medical purposes.

### Trademarks

Wear OS is a trademark of Google LLC. This project is not affiliated with or endorsed by Google.
