#!/opt/local/bin/python3
import datetime, html, json, os, shutil, subprocess, sys

cache_path, theme_dir, out_png, out_icon = sys.argv[1:5]

conf = {
    "GLASS_BG": "0",
    "TITLE_COLOR": "245,245,248,255",
    "SUB_COLOR": "220,224,230,235",
    "HIGH_COLOR": "232,58,52,255",
    "LOW_COLOR": "46,155,224,255",
    "FONT_FAMILY": "Helvetica Neue",
    "TITLE_SIZE": "26",
    "TEMP_SIZE": "56",
    "DAY_SIZE": "18",
}

conf_path = os.path.join(theme_dir, "theme.conf")
if os.path.exists(conf_path):
    with open(conf_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            conf[k.strip()] = v.strip().strip('"').strip("'")

def rgba_to_css(s):
    parts = [p.strip() for p in s.split(",")]
    if len(parts) == 3:
        r, g, b = [int(x) for x in parts]
        return f"rgb({r},{g},{b})"
    r, g, b, a = [int(x) for x in parts]
    return f"rgba({r},{g},{b},{a/255.0:.3f})"

with open(cache_path, "r", encoding="utf-8") as f:
    data = json.load(f)

WMO = {
    0: ("clear sky", "sun"),
    1: ("mainly clear", "partly_cloudy"),
    2: ("partly cloudy", "partly_cloudy"),
    3: ("overcast clouds", "cloud"),
    45: ("fog", "fog"), 48: ("rime fog", "fog"),
    51: ("light drizzle", "rain"), 53: ("drizzle", "rain"), 55: ("heavy drizzle", "rain"),
    61: ("light rain", "rain"), 63: ("rain", "rain"), 65: ("heavy rain", "rain"),
    66: ("freezing rain", "rain"), 67: ("freezing rain", "rain"),
    71: ("light snow", "snow"), 73: ("snow", "snow"), 75: ("heavy snow", "snow"),
    77: ("snow grains", "snow"),
    80: ("rain showers", "rain"), 81: ("rain showers", "rain"), 82: ("heavy showers", "rain"),
    85: ("snow showers", "snow"), 86: ("snow showers", "snow"),
    95: ("thunderstorm", "storm"), 96: ("storm hail", "storm"), 99: ("storm hail", "storm"),
}

cur = data.get("current", {})
cur_code = int(cur.get("weather_code", 3))
cur_desc, cur_icon = WMO.get(cur_code, ("overcast clouds", "cloud"))
cur_temp = f"{round(float(cur.get('temperature_2m', 0)))}°F"


def img_data_uri(path):
    import base64
    with open(path, "rb") as _f:
        return "data:image/png;base64," + base64.b64encode(_f.read()).decode("ascii")

def icon_path(name):
    for sub in ("128", "64", ""):
        p = os.path.join(theme_dir, "icons", sub, f"{name}.png") if sub else os.path.join(theme_dir, "icons", f"{name}.png")
        if os.path.exists(p):
            return os.path.abspath(p)
    return ""

cur_icon_path = icon_path(cur_icon)
if cur_icon_path and out_icon:
    shutil.copyfile(cur_icon_path, out_icon)

card_path = os.path.join(theme_dir, "card.png")
has_card = os.path.exists(card_path) and conf.get("GLASS_BG", "0") == "1"

W, H = 640, 310
font_family = html.escape(conf["FONT_FAMILY"])
title_color = rgba_to_css(conf["TITLE_COLOR"])
sub_color = rgba_to_css(conf["SUB_COLOR"])
high_color = rgba_to_css(conf["HIGH_COLOR"])
low_color = rgba_to_css(conf["LOW_COLOR"])
title_size = conf["TITLE_SIZE"]
temp_size = conf["TEMP_SIZE"]
day_size = conf["DAY_SIZE"]

daily = data.get("daily", {})
times = daily.get("time", [])[:7]
codes = daily.get("weather_code", [])[:7]
highs = daily.get("temperature_2m_max", [])[:7]
lows = daily.get("temperature_2m_min", [])[:7]

cols_svg = []
col_w = W / 7.0
for i, (d_str, code, hi, lo) in enumerate(zip(times, codes, highs, lows)):
    cx = col_w * (i + 0.5)
    day_lbl = datetime.date.fromisoformat(d_str).strftime("%a")
    _, kind = WMO.get(int(code), ("cloud", "cloud"))
    ipath = icon_path(kind)
    hi_txt = f"{round(float(hi))}°F"
    lo_txt = f"{round(float(lo))}°F"

    cols_svg.append(
        f'<text x="{cx:.1f}" y="164" text-anchor="middle" fill="{title_color}" '
        f'font-size="{day_size}" font-weight="500">{html.escape(day_lbl)}</text>'
    )
    if ipath:
        cols_svg.append(
            f'<image href="{img_data_uri(ipath)}" x="{cx - 24:.1f}" y="176" width="48" height="48"/>'
        )
    cols_svg.append(
        f'<text x="{cx:.1f}" y="252" text-anchor="middle" fill="{high_color}" '
        f'font-size="{day_size}" font-weight="600">{html.escape(hi_txt)}</text>'
    )
    cols_svg.append(
        f'<text x="{cx:.1f}" y="278" text-anchor="middle" fill="{low_color}" '
        f'font-size="{day_size}" font-weight="600">{html.escape(lo_txt)}</text>'
    )

card_layer = ""
if has_card:
    card_layer = f'<image href="{img_data_uri(card_path)}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="none"/>'

header_icon = ""
if cur_icon_path:
    header_icon = f'<image href="{img_data_uri(cur_icon_path)}" x="276" y="24" width="88" height="88"/>'

svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <style>
    text {{ font-family: "{font_family}", "Helvetica Neue", Arial, sans-serif; }}
  </style>
  {card_layer}
  <text x="132" y="64" text-anchor="middle" fill="{title_color}" font-size="{title_size}" font-weight="700" letter-spacing="1.5">EAU CLAIRE</text>
  <text x="132" y="96" text-anchor="middle" fill="{sub_color}" font-size="{int(title_size)-4}" font-weight="500" letter-spacing="2">WEATHER</text>
  {header_icon}
  <text x="505" y="78" text-anchor="middle" fill="{title_color}" font-size="{temp_size}" font-weight="300">{html.escape(cur_temp)}</text>
  <text x="505" y="108" text-anchor="middle" fill="{sub_color}" font-size="16" font-weight="400">{html.escape(cur_desc)}</text>
  {"".join(cols_svg)}
</svg>
'''

svg_path = "/tmp/geektool_weather_widget.svg"
with open(svg_path, "w", encoding="utf-8") as f:
    f.write(svg)

tmp_png = out_png + ".tmp.png"
if shutil.which("rsvg-convert"):
    subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), "--background-color=none", svg_path, "-o", tmp_png], check=True)
else:
    subprocess.run(["convert", "-background", "none", svg_path, "-resize", f"{W}x{H}!", tmp_png], check=True)

os.replace(tmp_png, out_png)
print("Rendered", out_png)
