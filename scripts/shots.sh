#!/usr/bin/env bash
# Screenshots for your own look and for the quality councils (AR-09, AR-28, AR-50). Runs on macOS bash 3.2.
#
# Usage: scripts/shots.sh <out-dir> [screen ...]
#   No screens: every line of scripts/shots.list. With screens: those screens with all their scenarios.
#
# Matrix (override with environment variables):
#   DEVICES="small large"                  small = $SIM_SMALL, large = $SIM_LARGE, or exact simulator names
#   APPEARANCES="light dark"
#   SIZES="large accessibility-large"      content size categories of `xcrun simctl ui <device> content_size`
#   DELAY=2                                seconds between launch and screenshot
#   NO_BUILD=1                             reuse the last build in build/DerivedData
#
# The app reads `-screen <name> -scenario <name> -shots YES` in Debug builds (SETUP.md, step 7).
# Simulators this script boots, it shuts down again; ones already running stay running and get their theme and
# text size back (AR-22).

set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
# shellcheck source=/dev/null
. scripts/config.env

OUT="${1:-}"
if [ -z "$OUT" ]; then
    echo "usage: scripts/shots.sh <out-dir> [screen ...]" >&2
    exit 2
fi
shift
WANTED="$*"
DEVICES="${DEVICES:-small large}"
APPEARANCES="${APPEARANCES:-light dark}"
SIZES="${SIZES:-large accessibility-large}"
DELAY="${DELAY:-2}"
mkdir -p "$OUT" build/logs

if [ -z "${SCHEME:-}" ] || [ -z "${PROJECT:-}" ]; then
    echo "SCHEME or PROJECT is empty in scripts/config.env" >&2
    exit 2
fi

# --- entries "screen:scenario" from scripts/shots.list -------------------------------------------
ENTRIES=$(awk -v wanted=" $WANTED " '
    /^[[:space:]]*(#|$)/ { next }
    { if (wanted == "  " || index(wanted, " " $1 " ") > 0) print $1 ":" ($2 == "" ? "default" : $2) }
' scripts/shots.list)
if [ -z "$ENTRIES" ]; then
    echo "no matching lines in scripts/shots.list for: ${WANTED:-<all>}" >&2
    exit 2
fi

# --- build once ------------------------------------------------------------------------------------
case "$PROJECT" in
    *.xcworkspace) CONTAINER_FLAG="-workspace" ;;
    *) CONTAINER_FLAG="-project" ;;
esac
if [ -z "${NO_BUILD:-}" ]; then
    echo "building $SCHEME for the simulator…"
    if ! xcodebuild "$CONTAINER_FLAG" "$PROJECT" -scheme "$SCHEME" -configuration Debug \
        -destination "generic/platform=iOS Simulator" -derivedDataPath build/DerivedData build \
        >build/logs/shots-build.log 2>&1; then
        grep " error: " build/logs/shots-build.log | head -20
        echo "build failed: build/logs/shots-build.log" >&2
        exit 1
    fi
fi
APP=$(find build/DerivedData/Build/Products/Debug-iphonesimulator -maxdepth 1 -name "*.app" ! -name "*-Runner.app" | head -1)
if [ -z "$APP" ]; then
    echo "no .app in build/DerivedData/Build/Products/Debug-iphonesimulator" >&2
    exit 1
fi
BUNDLE=$(/usr/libexec/PlistBuddy -c "Print CFBundleIdentifier" "$APP/Info.plist")

udid_for() {
    xcrun simctl list devices available -j | python3 -c '
import json, sys
name = sys.argv[1]
devices = json.load(sys.stdin)["devices"]
for runtime in sorted(devices, reverse=True):
    if ".iOS-" not in runtime:
        continue
    for d in devices[runtime]:
        if d["name"] == name:
            print(d["udid"])
            sys.exit(0)
sys.exit(1)' "$1"
}

COUNT=0
for DEV in $DEVICES; do
    case "$DEV" in
        small) NAME="$SIM_SMALL" ;;
        large) NAME="$SIM_LARGE" ;;
        *) NAME="$DEV" ;;
    esac
    if ! UDID=$(udid_for "$NAME"); then
        echo "no available simulator named \"$NAME\" (xcrun simctl list devices available)" >&2
        exit 1
    fi
    BOOTED_BY_US=""
    if ! xcrun simctl list devices | grep "$UDID" | grep -q "(Booted)"; then
        xcrun simctl boot "$UDID" </dev/null
        BOOTED_BY_US=1
    fi
    xcrun simctl bootstatus "$UDID" -b </dev/null >/dev/null
    # Remember how the device looked, to put it back afterwards (Mykola may be watching this simulator).
    ORIG_APPEARANCE=$(xcrun simctl ui "$UDID" appearance </dev/null 2>/dev/null)
    ORIG_SIZE=$(xcrun simctl ui "$UDID" content_size </dev/null 2>/dev/null)
    xcrun simctl status_bar "$UDID" override --time "9:41" --batteryState charged --batteryLevel 100 \
        --cellularBars 4 --wifiBars 3 </dev/null 2>/dev/null
    xcrun simctl install "$UDID" "$APP" </dev/null
    SLUG=$(printf '%s' "$NAME" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '-' | sed 's/-$//')
    echo "$NAME ($UDID)"
    for APPEARANCE in $APPEARANCES; do
        xcrun simctl ui "$UDID" appearance "$APPEARANCE" </dev/null
        for SIZE in $SIZES; do
            xcrun simctl ui "$UDID" content_size "$SIZE" </dev/null
            for ENTRY in $ENTRIES; do
                SCREEN="${ENTRY%%:*}"
                SCENARIO="${ENTRY#*:}"
                xcrun simctl launch --terminate-running-process "$UDID" "$BUNDLE" \
                    -screen "$SCREEN" -scenario "$SCENARIO" -shots YES </dev/null >/dev/null
                sleep "$DELAY"
                FILE="$OUT/${SLUG}_${APPEARANCE}_${SIZE}_${SCREEN}_${SCENARIO}.png"
                if xcrun simctl io "$UDID" screenshot --type=png "$FILE" </dev/null >/dev/null 2>&1; then
                    echo "  $FILE"
                    COUNT=$((COUNT + 1))
                else
                    echo "  screenshot failed: $FILE" >&2
                fi
            done
        done
    done
    xcrun simctl terminate "$UDID" "$BUNDLE" </dev/null 2>/dev/null
    case "$ORIG_APPEARANCE" in light | dark) xcrun simctl ui "$UDID" appearance "$ORIG_APPEARANCE" </dev/null ;; esac
    case "$ORIG_SIZE" in unknown | unsupported | "") ;; *) xcrun simctl ui "$UDID" content_size "$ORIG_SIZE" </dev/null ;; esac
    xcrun simctl status_bar "$UDID" clear </dev/null 2>/dev/null
    if [ -n "$BOOTED_BY_US" ]; then
        xcrun simctl shutdown "$UDID" </dev/null
    fi
done
echo "$COUNT screenshots in $OUT"
