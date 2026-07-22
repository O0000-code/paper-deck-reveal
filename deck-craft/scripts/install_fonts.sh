#!/usr/bin/env bash
# install_fonts.sh — ensure premium CJK fonts (Noto Sans SC + Noto Serif SC) are
# available for the deck build, downloading them from google/fonts if absent.
#
# WHY: a plain system serif looks cheap on a projected deck. Noto Serif SC (titles,
# "history weight") + Noto Sans SC (body, "projection clarity") + Inter (latin/
# numbers) is the premium pairing. These are OFL — free for commercial use.
#
# AFTER running this, ALWAYS render a test page with both Regular AND Bold before a
# full build: variable fonts occasionally don't distinguish weights in LibreOffice.
# Render the example deck (render_qa.py) and look at the headings vs body — if Bold
# isn't visibly heavier, the font isn't being picked up correctly.
#
# Usage:  bash install_fonts.sh
#
# Notes:
#   - On macOS, fonts go to ~/Library/Fonts. On Linux, ~/.local/share/fonts.
#   - Uses explicit filenames; no bare globs (zsh empty-glob safe).
#   - Inter is optional (used only for latin words/numbers); install separately if
#     you want it — the deck falls back gracefully without it.

set -u

echo "== 1. Probe for existing premium CJK fonts =="
ls /System/Library/Fonts/ 2>/dev/null | grep -iE "PingFang" || true
fc-list 2>/dev/null | grep -iE "PingFang|Noto.*SC|Source Han" | head -5 || true

# Decide install dir by OS.
if [ "$(uname)" = "Darwin" ]; then
  FONTDIR="$HOME/Library/Fonts"
else
  FONTDIR="$HOME/.local/share/fonts"
fi
mkdir -p "$FONTDIR"
echo "Font install dir: $FONTDIR"

echo "== 2. Decide whether a download is even needed =="
# If usable CJK fonts are already installed (the Notos we want, OR a system serif/
# sans like PingFang SC / Source Han that the deck can fall back to), there's no
# reason to hit the network at all.
HAVE_NOTO_SANS=0; HAVE_NOTO_SERIF=0; HAVE_FALLBACK=0
fc-list 2>/dev/null | grep -qi "Noto Sans SC"  && HAVE_NOTO_SANS=1
fc-list 2>/dev/null | grep -qi "Noto Serif SC" && HAVE_NOTO_SERIF=1
if fc-list 2>/dev/null | grep -qiE "PingFang|Source Han|Songti|Heiti|STSong|STHeiti"; then
  HAVE_FALLBACK=1
fi
if ls /System/Library/Fonts/ 2>/dev/null | grep -qi "PingFang"; then
  HAVE_FALLBACK=1
fi

if [ "$HAVE_NOTO_SANS" = "1" ] && [ "$HAVE_NOTO_SERIF" = "1" ]; then
  echo "Both Noto Sans SC and Noto Serif SC are already installed — nothing to download."
  echo "(Skipping network + curl entirely.)"
  SKIP_DOWNLOAD=1
else
  SKIP_DOWNLOAD=0
fi

SANS_URL="https://raw.githubusercontent.com/google/fonts/main/ofl/notosanssc/NotoSansSC%5Bwght%5D.ttf"
SERIF_URL="https://raw.githubusercontent.com/google/fonts/main/ofl/notoserifsc/NotoSerifSC%5Bwght%5D.ttf"

if [ "$SKIP_DOWNLOAD" = "0" ]; then
  echo "== 3. Probe network BEFORE any download =="
  # Probe first; only curl the fonts if the probe actually succeeds. Downloading
  # anyway on a failed probe just produces a 0-byte / HTML error file masquerading
  # as a .ttf — worse than not downloading.
  if curl -sI --max-time 8 https://raw.githubusercontent.com >/dev/null 2>&1; then
    NET_OK=1
    echo "Network reachable — proceeding to download the missing fonts."
  else
    NET_OK=0
    echo "WARN: network unreachable (GitHub raw not responding)."
    if [ "$HAVE_FALLBACK" = "1" ]; then
      echo "Falling back to an installed system CJK font (e.g. macOS PingFang SC, or"
      echo "an already-installed Source Han / 思源). Skipping download — set SANS/SERIF"
      echo "in deck_kit.py to a font you actually have, and render-verify it."
    else
      echo "No premium Noto fonts AND no system CJK fallback detected, and the network"
      echo "is down. Re-run this script when online, OR install PingFang SC / Source Han"
      echo "manually and point deck_kit.py's SANS/SERIF at it. Skipping download."
    fi
  fi

  if [ "$NET_OK" = "1" ]; then
    if [ "$HAVE_NOTO_SANS" = "1" ]; then
      echo "Noto Sans SC already present — skipping."
    else
      curl -sL --max-time 120 -o "$FONTDIR/NotoSansSC.ttf" "$SANS_URL" \
        && echo "Downloaded NotoSansSC.ttf" || echo "ERROR: NotoSansSC download failed."
    fi
    if [ "$HAVE_NOTO_SERIF" = "1" ]; then
      echo "Noto Serif SC already present — skipping."
    else
      curl -sL --max-time 120 -o "$FONTDIR/NotoSerifSC.ttf" "$SERIF_URL" \
        && echo "Downloaded NotoSerifSC.ttf" || echo "ERROR: NotoSerifSC download failed."
    fi
  fi
fi

echo "== 4. Refresh font cache =="
fc-cache -f "$FONTDIR" >/dev/null 2>&1 || true

echo "== 5. Verify family names are registered (LibreOffice/fontconfig read these) =="
fc-list 2>/dev/null | grep -iE "Noto Sans SC|Noto Serif SC" | head || \
  echo "WARN: families not listed by fc-list — check the download and re-run fc-cache."

echo
echo "DONE. Next: render the example deck and confirm Regular vs Bold are visibly"
echo "distinct BEFORE a full build:  python3 example_build.py && python3 render_qa.py example_deck.pptx"
