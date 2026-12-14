#!/usr/bin/env bash
# Project check before «готово» (AR-56). Runs on macOS bash 3.2.
# Usage: scripts/check.sh [fast|full]
#   fast — docs, design-system lint, format, build
#   full — the same plus every test target: unit, UI, accessibility audit (default)
# Logs: build/logs/

set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
# shellcheck source=/dev/null
. scripts/config.env

MODE="${1:-full}"
FAILED=""
mkdir -p build/logs

step() { printf '\n== %s\n' "$1"; }
pass() { printf '   OK\n'; }
fail() { printf '   FAIL: %s\n' "$1"; FAILED="$FAILED $1"; }

step "docs: links, registers, rules, task anchor"
if python3 scripts/check_docs.py; then pass; else fail docs; fi

step "design system: raw values outside ${DS_DIR:-<DS_DIR not set>}"
if python3 scripts/ds_lint.py; then pass; else fail ds-lint; fi

step "format: swift-format lint"
if [ -z "${SOURCE_DIRS:-}" ]; then
    echo "   skipped: SOURCE_DIRS is empty in scripts/config.env"
elif xcrun --find swift-format >/dev/null 2>&1; then
    # shellcheck disable=SC2086
    if xcrun swift-format lint --strict --recursive --parallel $SOURCE_DIRS; then pass; else
        echo "   fix: xcrun swift-format format --in-place --recursive $SOURCE_DIRS"
        fail format
    fi
else
    echo "   skipped: swift-format is not in this Xcode toolchain"
fi

if command -v swiftlint >/dev/null 2>&1 && [ -f .swiftlint.yml ]; then
    step "swiftlint"
    if swiftlint lint --quiet --strict; then pass; else fail swiftlint; fi
fi

if [ -z "${SCHEME:-}" ] || [ -z "${PROJECT:-}" ]; then
    step "build"
    echo "   skipped: SCHEME or PROJECT is empty in scripts/config.env"
    FAILED="$FAILED config"
else
    case "$PROJECT" in
        *.xcworkspace) CONTAINER_FLAG="-workspace" ;;
        *) CONTAINER_FLAG="-project" ;;
    esac
    DEST="platform=iOS Simulator,name=$SIM_SMALL,OS=latest"
    if [ "$MODE" = "fast" ]; then
        step "build: $SCHEME on $SIM_SMALL"
        LOG=build/logs/build.log
        ACTION=build
    else
        step "build and test: $SCHEME on $SIM_SMALL"
        LOG=build/logs/test.log
        ACTION=test
    fi
    # One simulator, no clones: parallel testing would boot copies of the device (AR-22).
    rm -rf build/logs/last.xcresult
    if xcodebuild "$CONTAINER_FLAG" "$PROJECT" -scheme "$SCHEME" -destination "$DEST" \
        -derivedDataPath build/DerivedData -parallel-testing-enabled NO \
        -resultBundlePath build/logs/last.xcresult "$ACTION" >"$LOG" 2>&1; then
        grep -E "Executed [0-9]+ tests?|Test run with [0-9]+ tests?|Test Suite 'All tests' passed" "$LOG" | sort -u | tail -3 | sed 's/^/   /'
        WARNINGS=$(grep -cE "\.swift:[0-9]+:[0-9]+: warning:" "$LOG" || true)
        echo "   Swift warnings: $WARNINGS (AR-56: no new ones)"
        pass
    else
        grep -E "\.swift:[0-9]+:[0-9]+: error:|\*\* (BUILD|TEST) FAILED" "$LOG" | sort -u | head -30 | sed 's/^/   /'
        if [ -d build/logs/last.xcresult ]; then
            xcrun xcresulttool get test-results tests --path build/logs/last.xcresult 2>/dev/null | python3 -c '
import json, sys
try:
    data = json.load(sys.stdin)
except ValueError:
    sys.exit(0)
def walk(node, test=""):
    kind = node.get("nodeType", "")
    name = node.get("name", "")
    if kind == "Test Case":
        test = name
    if kind == "Failure Message":
        print("   ✘ {}: {}".format(test, name[:300]))
    for child in node.get("children", []):
        walk(child, test)
for node in data.get("testNodes", []):
    walk(node)' | sort -u | head -30
            echo "   details and screenshots: open build/logs/last.xcresult (Xcode) or"
            echo "   xcrun xcresulttool export attachments --path build/logs/last.xcresult --output-path build/logs/attachments"
        fi
        echo "   full log: $LOG"
        fail "$ACTION"
    fi
fi

echo
if [ -z "$FAILED" ]; then
    echo "check.sh $MODE: ALL GREEN"
    exit 0
fi
echo "check.sh $MODE: FAILED —$FAILED"
exit 1
