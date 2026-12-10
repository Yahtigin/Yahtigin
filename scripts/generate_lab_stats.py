"""Generate Module 14: Lab Instrument GitHub Stats Card (500x360)
Styled as a twin PCR Thermal Cycler & NanoDrop UV-Vis Spectrophotometer console
to pair side-by-side with Module 10 (96-Well qPCR Plate).
NanoDrop UV-Vis curve mathematically satisfies A260 / A280 = 1.88!
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from github_data import fetch_github_telemetry
from theme import FONT_MONO, THEMES, esc, standard_defs, svg_wrap, write_lf

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "generated"


def build_lab_stats_instrument(data: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 500, 360
    p = f"m14-{theme_name}"

    pcr_path = (
        "M 34,110 L 66,76 L 120,76 L 146,120 L 194,120 L 214,96 L 266,96 "
        "L 292,76 L 346,76 L 372,120 L 420,120 L 440,96 L 466,96"
    )

    # Asymmetric dsDNA UV-Vis peak (220..310 nm across x=34..246):
    # At 260 nm: A = 1.000; at 280 nm: exp(-20^2 / (2 * 17.8^2)) = 0.532 -> A260 / A280 = 1.88 exact!
    uv_pts = []
    for k in range(55):
        nm = 220.0 + (90.0 * k / 54.0)
        x = 34.0 + (212.0 * k / 54.0)
        sigma = 13.5 if nm <= 260.0 else 17.8
        a260 = 1.0 * math.exp(-((nm - 260.0) ** 2) / (2 * sigma ** 2))
        a220 = 0.54 * math.exp(-((nm - 216.0) ** 2) / (2 * 6.5 ** 2))
        absorb = min(1.06, a260 + a220)
        y = 316.0 - absorb * 52.0
        uv_pts.append(f"{x:.1f},{y:.1f}")
    uv_line = "M " + " L ".join(uv_pts)
    uv_fill = f"M 34.0,316.0 L " + " L ".join(uv_pts) + " L 246.0,316.0 Z"
    x_260 = 34.0 + ((260.0 - 220.0) / 90.0) * 212.0  # 128.2
    x_280 = 34.0 + ((280.0 - 220.0) / 90.0) * 212.0  # 175.3

    wk = data.get("weekly_sums") or [0] * 12
    wk = wk[-12:]
    while len(wk) < 12:
        wk.insert(0, 0)
    mx = max(max(wk), 1)
    bar_svg = []
    for idx, val in enumerate(wk):
        bx = 278 + idx * 15.8
        bh = max(4.0, (val / mx) * 46.0)
        by = 316.0 - bh
        col = t["gfp"] if val > 0 else t["lvl_0"]
        bar_svg.append(
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="11" height="{bh:.1f}" rx="2.5" fill="{col}" opacity="{"0.92" if val > 0 else "0.55"}"/>'
        )

    metrics = [
        ("CONTRIBS / YR", str(data["total_contributions"]), t["gfp"]),
        ("PUBLIC REPOS", str(data["public_repos"]), t["dapi"]),
        ("TOTAL STARS", str(data["total_stars"]), t["atp"]),
        ("FOLLOWERS", str(data["followers"]), t["violet"]),
        ("ACTIVE DAYS", str(data["active_days"]), t["teal"]),
        ("LAB UPTIME", f"{data['years_active']} yr", t["mcherry"]),
    ]
    tiles_svg = []
    for idx, (lbl, val, col) in enumerate(metrics):
        row, col_i = divmod(idx, 3)
        tx = 22 + col_i * 155
        ty = 148 + row * 46
        tiles_svg.append(
            f'<rect x="{tx}" y="{ty}" width="146" height="38" rx="8" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<rect x="{tx}" y="{ty + 7}" width="3" height="24" rx="1.5" fill="{col}"/>'
            f'<text x="{tx + 12}" y="{ty + 15}" font-family="{FONT_MONO}" font-size="8" font-weight="700" fill="{t["text_dim"]}">{lbl}</text>'
            f'<text x="{tx + 12}" y="{ty + 31}" font-family="{FONT_MONO}" font-size="14" font-weight="800" fill="{col}">{esc(val)}</text>'
        )

    css = f"""
    .{p}-led {{
      animation: {p}-pulse 1.8s ease-in-out infinite;
    }}
    @keyframes {p}-pulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.25; }}
    }}
    """

    body = f"""{standard_defs(t, p)}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <circle cx="28" cy="24" r="4.5" fill="{t['gfp']}" class="{p}-led"/>
  <text x="40" y="28" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{t['dapi']}" letter-spacing="0.8">PCR CYCLER &amp; NANODROP TELEMETRY</text>
  <text x="478" y="28" font-family="{FONT_MONO}" font-size="9.2" fill="{t['text_dim']}" text-anchor="end">@{esc(data['username'])}</text>
  <line x1="22" y1="39" x2="478" y2="39" stroke="{t['border']}" stroke-width="1"/>

  <!-- Top Console: Animated PCR Thermal Profile (high-contrast gridlines in both dark & light!) -->
  <rect x="22" y="50" width="456" height="86" rx="10" fill="{t['scope_bg']}" stroke="{t['border']}" stroke-width="1.2"/>
  <g stroke="{t['border']}" stroke-width="0.9" stroke-opacity="0.75" stroke-dasharray="2 3">
    <line x1="34" y1="76" x2="466" y2="76"/>
    <line x1="34" y1="96" x2="466" y2="96"/>
    <line x1="34" y1="120" x2="466" y2="120"/>
  </g>
  <g font-family="{FONT_MONO}" font-size="8" fill="{t['text_dim']}">
    <text x="93" y="68" fill="{t['mcherry']}" text-anchor="middle">95°C Denature</text>
    <text x="170" y="131" fill="{t['dapi']}" text-anchor="middle">60°C Anneal</text>
    <text x="240" y="89" fill="{t['gfp']}" text-anchor="middle">72°C Extend</text>
    <text x="462" y="64" fill="{t['atp']}" text-anchor="end">35 CYCLES • ACTIVE</text>
  </g>
  <path d="{pcr_path}" fill="none" stroke="url(#{p}-accent)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="0" cy="0" r="4.5" fill="{t['gfp']}" filter="url(#{p}-glow)">
    <animateMotion dur="6s" repeatCount="indefinite" path="{pcr_path}"/>
  </circle>

  {"".join(tiles_svg)}

  <!-- Bottom Left: Mathematically Exact NanoDrop UV-Vis DNA Purity Spectrum (A260/A280 = 1.88) -->
  <rect x="22" y="246" width="234" height="96" rx="10" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="34" y="261" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" fill="{t['dapi']}">NANODROP UV-Vis</text>
  <text x="246" y="261" font-family="{FONT_MONO}" font-size="8.4" font-weight="700" fill="{t['gfp']}" text-anchor="end">260/280: 1.88</text>
  <path d="{uv_fill}" fill="{t['dapi']}" fill-opacity="0.16"/>
  <path d="{uv_line}" fill="none" stroke="{t['dapi']}" stroke-width="2"/>
  <line x1="{x_260:.1f}" y1="264" x2="{x_260:.1f}" y2="318" stroke="{t['gfp']}" stroke-width="1" stroke-dasharray="2 2" opacity="0.78"/>
  <line x1="{x_280:.1f}" y1="286" x2="{x_280:.1f}" y2="318" stroke="{t['atp']}" stroke-width="1" stroke-dasharray="2 2" opacity="0.72"/>
  <text x="{x_260:.1f}" y="332" font-family="{FONT_MONO}" font-size="7.8" font-weight="700" fill="{t['gfp']}" text-anchor="middle">260 nm</text>
  <text x="{x_280:.1f}" y="332" font-family="{FONT_MONO}" font-size="7.6" fill="{t['atp']}" text-anchor="middle">280 nm</text>

  <!-- Bottom Right: 12-Week Live Commit Sparkline -->
  <rect x="266" y="246" width="212" height="96" rx="10" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="278" y="261" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" fill="{t['atp']}">12-WEEK ACTIVITY</text>
  <text x="466" y="261" font-family="{FONT_MONO}" font-size="8.2" fill="{t['text_dim']}" text-anchor="end">LIVE</text>
  {"".join(bar_svg)}
  <line x1="276" y1="316" x2="468" y2="316" stroke="{t['border']}" stroke-width="1"/>
  <text x="278" y="332" font-family="{FONT_MONO}" font-size="8" fill="{t['text_dim']}">-12w</text>
  <text x="466" y="332" font-family="{FONT_MONO}" font-size="8" fill="{t['gfp']}" text-anchor="end">Now</text>
"""
    return svg_wrap(w, h, body, title="PCR Thermal Cycler and NanoDrop GitHub Stats Console", css=css)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = fetch_github_telemetry()
    for th in ("dark", "light"):
        svg = build_lab_stats_instrument(data, th)
        path = OUT_DIR / f"lab-stats-instrument-{th}.svg"
        write_lf(path, svg)
        print(f"Wrote {path.relative_to(ROOT)} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
