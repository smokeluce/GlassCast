#!/bin/bash
LAT="44.8113"
LON="-91.4985"
CACHE="/tmp/geektool_openmeteo_eau_claire.json"
THEME_DIR="$HOME/Pictures/GeekTool/Themes/current"
OUT_DIR="$HOME/Pictures/GeekTool/LiquidGlassWeather"
OUT_PNG="$OUT_DIR/widget.png"
OUT_ICON="$OUT_DIR/icon.png"
RENDERER="$OUT_DIR/render_widget.py"

if [ ! -s "$CACHE" ] || [ $(( $(date +%s) - $(stat -f %m "$CACHE") )) -gt 1800 ]; then
  curl -fsSL --max-time 10 \
    "https://api.open-meteo.com/v1/forecast?latitude=${LAT}&longitude=${LON}&current=temperature_2m,weather_code&daily=weather_code,temperature_2m_max,temperature_2m_min&temperature_unit=fahrenheit&timezone=America%2FChicago&forecast_days=7" \
    > "${CACHE}.tmp" && mv "${CACHE}.tmp" "$CACHE"
fi

[ -s "$CACHE" ] || exit 0
[ -d "$THEME_DIR/icons" ] || exit 0

"$RENDERER" "$CACHE" "$THEME_DIR" "$OUT_PNG" "$OUT_ICON" && cp -f "$OUT_PNG" /tmp/geektool_widget_live.png
