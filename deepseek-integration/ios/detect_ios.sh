#!/usr/bin/env bash
# Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274 / © 2026 The Architect / Cryptic News LLC. All Rights Reserved.
# Detection + simulation fallback ONLY. No jailbreak, no wipe, no device modification.
set -u
os="$(uname -s 2>/dev/null || echo unknown)"
case "$os" in
  Darwin)
    if command -v xcrun >/dev/null 2>&1; then
      echo "platform=darwin"
      echo "simulators:"
      xcrun simctl list devices available 2>/dev/null | head -n 20 || echo "  (simctl unavailable)"
    else
      echo "platform=darwin xcrun=missing simulation=fallback"
    fi
    ;;
  Linux)
    echo "platform=linux ios=unavailable simulation=fallback"
    echo "note: use a Mac host or CI simulator for iOS targets; nothing was modified."
    ;;
  *)
    echo "platform=$os ios=unknown simulation=fallback"
    ;;
esac
exit 0
