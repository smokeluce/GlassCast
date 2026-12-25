#!/bin/bash
# GlassCast - Author: mawst
set -e
THEME="${1:-}"
BASE="$HOME/Pictures/GeekTool/Themes"
RUNNER="$HOME/Pictures/GeekTool/LiquidGlassWeather/liquid_glass_weather.sh"
if [ -z "$THEME" ]; then echo "Usage: $(basename "$0") <theme_name>"; ls -1 "$BASE" | grep -v '^current$'; exit 1; fi
[ -d "$BASE/$THEME" ] || { echo "Theme not found: $THEME"; exit 1; }
ln -sfn "$BASE/$THEME" "$BASE/current"
echo "=============================="
echo " GlassCast theme -> $THEME"
echo "=============================="
[ -x "$RUNNER" ] && "$RUNNER"
killall "GeekTool Helper" 2>/dev/null || true
sleep 1
open -a "GeekTool Helper" 2>/dev/null || true
echo "Reloaded GeekTool Helper"
