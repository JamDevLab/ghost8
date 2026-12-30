#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Renders res/raw/watchface.xml to PNG with headless Chrome (see tools/preview.html).
#
# Usage: tools/preview.sh <out.png> [options]   options like "theme=1&ghostlevel=high&ambient=0"
#        tools/preview.sh all                   regenerates the picker preview and docs/screenshots
set -euo pipefail
cd "$(dirname "$0")/.."
CHROME="${CHROME:-$(command -v google-chrome || command -v chromium || command -v chromium-browser || true)}"
[[ -n "$CHROME" ]] || { echo "Chrome not found, set CHROME" >&2; exit 1; }

render() { # out.png options
  local url="file://$PWD/tools/preview.html#$2"
  # --dump-dom waits for the page; the title tells whether rendering failed.
  local title
  title="$("$CHROME" --headless=new --disable-gpu --no-sandbox --allow-file-access-from-files \
    --virtual-time-budget=3000 --dump-dom "$url" 2>/dev/null | sed -n 's:.*<title>\(.*\)</title>.*:\1:p')"
  [[ "$title" == ready ]] || { echo "Render failed for '$2': ${title:-no output}" >&2; exit 1; }
  "$CHROME" --headless=new --disable-gpu --no-sandbox --allow-file-access-from-files --hide-scrollbars \
    --virtual-time-budget=3000 --default-background-color=00000000 --window-size=450,450 \
    --screenshot="$PWD/$1" "$url" >/dev/null 2>&1
  echo "$1"
}

if [[ "${1:-}" == all ]]; then
  mkdir -p docs/screenshots
  render res/drawable-nodpi/preview.png "theme=0"
  render docs/screenshots/white.png "theme=0"
  render docs/screenshots/green.png "theme=1"
  render docs/screenshots/amber.png "theme=2"
  render docs/screenshots/cyan-plain.png "theme=4&ghostlevel=off&seconds=0&slot1=battery&slot2=none&weekday=0"
  render docs/screenshots/ambient.png "theme=0&ambient=1"
  render docs/screenshots/ambient-date.png "theme=0&ambient=1&aoddate=1&aoddim=high"
else
  render "$1" "${2:-}"
fi
