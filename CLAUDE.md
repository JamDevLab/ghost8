# Ghost8

Seven-segment LCD watch face for Wear OS 4+ (Galaxy Watch and others), written by hand in Watch Face Format v1: no code runs on the watch. Profile: android-app (JamDevLab playbook, `~/workspace/01-opensource-playbook`), adapted to a resource-only APK.

## Commands

```bash
./build.sh validate                                    # WFF schema validator: run before reporting anything as done
.venv/bin/python -m unittest discover -s tools/font     # font generator tests
./build.sh                                             # build/ghost8-<version>.apk + Google memory footprint check
tools/preview.sh all                                   # picker preview + docs/screenshots from the XML
tools/icons.sh                                         # option icons res/drawable-nodpi/icon_*.png
.venv/bin/python tools/font/make_font.py               # regenerate res/font/ghost8_*.ttf
node tools/make-social.mjs                             # regenerate docs/social-preview.png
```

## Structure

- `res/raw/watchface.xml`: the whole face (layout, data sources, user settings). The header comment holds the layout grid and font metrics.
- `tools/font/make_font.py`: generates both fonts (mono `ghost8_bold` for the time, proportional `ghost8_prop` with icons in U+E000..E013); tested in `test_make_font.py`.
- `tools/preview.html`: small renderer for the WFF subset we use; the only way to see changes without a watch. Unsupported elements throw.
- Theme colors live only in the `ColorConfiguration` of the XML (`.0` lit, `.1` ghost, `.2` dim grey).

## Must not break

- Package ID `de.jamdevlab.ghost8`: a new ID is a new app, users lose their settings.
- Configuration ids (`theme`, `ghostlevel`, `slot1`, `slot2`, `dateformat`, …) and their option ids: stored on the watch; renaming resets the user's choice.
- Release asset name `Ghost8-X.Y.Z.apk`: linked from the README quick start.

## Domain rules

- Validator checks the schema only, not data source names: check names against the WFF source-type docs before use.
- On the watch, `Condition` with `[BATTERY_PERCENT]` comparisons picked the wrong branch; battery levels use `clamp()` alpha steps instead. `[BATTERY_CHARGING_STATUS]` in a `Condition` works (true while charging).
- A `BooleanOption` takes one child; wrap several parts in a `Group`.
- Fonts are cached on the watch per versionCode, hence a new versionCode per build.

## Exceptions to the playbook

- versionCode is minutes since 1970, set by `build.sh` (`--replace-version`), not +1 per release: the watch keeps cached fonts otherwise.
- No Gradle, Kotlin, `core/`, About screen, Material 3, Roborazzi or fastlane: a WFF watch face has no code and no app UI. Tests are the WFF validator and the font tests.
- Screenshots are not split into `en/` and `de/`: they show no translated text (two-letter weekday "FR" is the same in both).
- Distribution only via GitHub Releases and adb sideloading (no F-Droid/Play).
- Folder `jamdevlab-watchface` differs from the repo name `ghost8` (E5: old folders stay for now).
