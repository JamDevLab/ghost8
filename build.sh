#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
#
# Builds the Ghost8 watch face APK without Gradle:
#   validate XML -> check memory footprint -> aapt2 compile/link -> zipalign -> apksigner
#
# Usage: ./build.sh            -> build/ghost8-<version>.apk
#        ./build.sh validate   -> only run the checks (used as the test suite)
#
# Signing: set KEYSTORE (path), SIGNING_STORE_PASSWORD, SIGNING_KEY_ALIAS and
# SIGNING_KEY_PASSWORD for your own key. Without them a local debug key is created
# in .tools/debug.jks.
set -euo pipefail
cd "$(dirname "$0")"

SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$HOME/Android/Sdk}}"
BT="$(ls -d "$SDK"/build-tools/* 2>/dev/null | sort -V | tail -1 || true)"  # a missing SDK is reported in package()
# Fixed stable platform: "newest" picks a preview SDK (codename DEV) on the CI runner.
PLATFORM="$SDK/platforms/android-36"
TOOLS=.tools/bin
WFF_VERSION=1
VERSION="$(sed -n 's/.*android:versionName="\([^"]*\)".*/\1/p' AndroidManifest.xml)"

# Google's validators (Apache-2.0) from github.com/google/watchface, pinned by hash.
# shortcut: the "release" tag is moved by Google; when a hash stops matching, check the new jar and update it here.
fetch_tool() { # name sha256
  local f="$TOOLS/$1"
  if [[ ! -f "$f" ]]; then
    mkdir -p "$TOOLS"
    curl -fsSL -o "$f.part" "https://github.com/google/watchface/releases/download/release/$1"
    mv "$f.part" "$f"
  fi
  echo "$2  $f" | sha256sum -c --quiet - || { echo "Checksum mismatch for $f" >&2; exit 1; }
}

validate() {
  fetch_tool wff-validator.jar 6ef308dbc306a9187b5b1f4997a662eb57e26ac3650cebbf2ab583cd38bb609e
  fetch_tool memory-footprint.jar 1ec683365aee86627f0eb502b52fc71f71eff1872776edc5bc6ef7c7b37d28bc
  java -jar "$TOOLS/wff-validator.jar" "$WFF_VERSION" res/raw/watchface.xml
  # The footprint tool reads a built APK, so this runs after packaging (see below).
}

package() {
  [[ -d "$BT" && -d "$PLATFORM" ]] || { echo "Android SDK not found in $SDK (need build-tools and platforms/android-36)" >&2; exit 1; }
  local out=.tools/build
  rm -rf "$out" && mkdir -p "$out" build
  "$BT/aapt2" compile --dir res -o "$out/res.zip"
  # A new versionCode per build (minutes since 1970), otherwise the watch keeps its cached fonts.
  "$BT/aapt2" link -o "$out/unsigned.apk" -I "$PLATFORM/android.jar" \
    --version-code "$(( $(date +%s) / 60 ))" --replace-version --manifest AndroidManifest.xml "$out/res.zip"
  "$BT/zipalign" -f -p 4 "$out/unsigned.apk" "$out/aligned.apk"

  local ks="${KEYSTORE:-.tools/debug.jks}"
  if [[ -z "${KEYSTORE:-}" ]]; then
    export SIGNING_STORE_PASSWORD=android SIGNING_KEY_PASSWORD=android SIGNING_KEY_ALIAS=androiddebugkey
  fi
  # Release: two secrets suffice (PKCS12 key password = store password, alias = repo name).
  export SIGNING_KEY_PASSWORD="${SIGNING_KEY_PASSWORD:-$SIGNING_STORE_PASSWORD}" SIGNING_KEY_ALIAS="${SIGNING_KEY_ALIAS:-ghost8}"
  if [[ -z "${KEYSTORE:-}" && ! -f "$ks" ]]; then
    # Standard Android debug-key credentials; not a secret.
    keytool -genkeypair -keystore "$ks" -storepass android -keypass android -alias androiddebugkey \
      -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Android Debug,O=Android,C=US" >/dev/null
  fi
  local apk="build/ghost8-$VERSION.apk"
  "$BT/apksigner" sign --ks "$ks" \
    --ks-pass env:SIGNING_STORE_PASSWORD --key-pass env:SIGNING_KEY_PASSWORD \
    --ks-key-alias "$SIGNING_KEY_ALIAS" --out "$apk" "$out/aligned.apk"
  rm -f "$apk.idsig"

  java -jar "$TOOLS/memory-footprint.jar" --watch-face "$apk" --schema-version "$WFF_VERSION" \
    --ambient-limit-mb 10 --active-limit-mb 100
  echo "Built $apk"
}

validate
[[ "${1:-}" == "validate" ]] || package
