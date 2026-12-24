#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Renders the option icons for the watch face editor (res/drawable-nodpi/icon_*.png) from tools/icon.html.
set -euo pipefail
cd "$(dirname "$0")/.."
CHROME="${CHROME:-$(command -v google-chrome || command -v chromium || command -v chromium-browser || true)}"
[[ -n "$CHROME" ]] || { echo "Chrome not found, set CHROME" >&2; exit 1; }

icon() { # name hash
  "$CHROME" --headless=new --disable-gpu --no-sandbox --allow-file-access-from-files --hide-scrollbars \
    --disk-cache-size=1 --virtual-time-budget=3000 --default-background-color=00000000 --window-size=128,128 \
    --screenshot="$PWD/res/drawable-nodpi/icon_$1.png" "file://$PWD/tools/icon.html?$RANDOM#$2" >/dev/null 2>&1
  echo "icon_$1.png"
}

# Ghost brightness: lit "10" in front of ghost "88" (alpha like the Group alpha in the XML).
icon ghost_off    "f=bold&t=10"
icon ghost_low    "f=bold&t=10&g=88&ga=90"
icon ghost_medium "f=bold&t=10&g=88&ga=150"
icon ghost_high   "f=bold&t=10&g=88&ga=255"
# Date formats with a sample date.
icon date_dmy      "t=31/12/26"
icon date_dmy_dot  "t=31.12.26"
icon date_dmy_dash "t=31-12-26"
icon date_mdy      "t=12/31/26"
icon date_ymd      "t=26-12-31"
# Always-on brightness: the time behind the black overlay (alpha 255 - overlay).
icon aod_low    "f=bold&t=10:08&a=105"
icon aod_medium "f=bold&t=10:08&a=170"
icon aod_high   "f=bold&t=10:08"
# Top slot values (icons from the private use area of ghost8_prop).
icon slot_heart         "t=%EE%80%90&s=64"
icon slot_battery       "t=%EE%80%83&s=64"
icon slot_notifications "t=%EE%80%93&s=64"
icon slot_none          "t=-&s=120"
