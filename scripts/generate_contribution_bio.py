"""Generate live GitHub-driven molecular biology SVGs (Modules 9, 10, 11):
  - Module 9:  Phagocytosis Paramecium Contribution Graph (bucket-smoothed Bézier spline,
               exact forward-pass cubic-Bézier timing, animated mini-cilia & chamber clipPath)
  - Module 10: 96-Well qPCR Fluorescence Plate (monochromatic SYBR Green standard curve + 88 live days)
  - Module 11: Commit History -> 5'-DNA (Coding) -> mRNA -> Protein (Henderson-Hasselbalch pH 7.4 charge)
"""

from __future__ import annotations

import datetime as dt
import hashlib
import math
from pathlib import Path
from typing import Any

from github_data import fetch_github_telemetry
from theme import (
    CODON_TABLE,
    FONT_MONO,
    THEMES,
    aa_color,
    esc,
    net_charge_at_ph,
    standard_defs,
    svg_wrap,
    write_lf,
)

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "generated"


# ---------------------------------------------------------------------------
# MODULE 9: Phagocytosis / Feeding Paramecium Contribution Graph
# ---------------------------------------------------------------------------

def _catmull_rom_segments(pts: list[tuple[float, float]], closed: bool = True) -> list[tuple[tuple[float, float], tuple[float, float], tuple[float, float], tuple[float, float]]]:
    """Return cubic Bézier control tuples (p1, c1, c2, p2) with vertical overshoot clamping."""
    if len(pts) < 2:
        return []
    n = len(pts)
    count = n if closed else n - 1
    segs = []
    for i in range(count):
        p0 = pts[(i - 1) % n]
        p1 = pts[i % n]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = max(68.0, min(192.0, p1[1] + (p2[1] - p0[1]) / 6.0))
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = max(68.0, min(192.0, p2[1] - (p3[1] - p1[1]) / 6.0))
        segs.append((p1, (c1x, c1y), (c2x, c2y), p2))
    return segs


def _segments_to_svg_path(segs: list[tuple[tuple[float, float], tuple[float, float], tuple[float, float], tuple[float, float]]], closed: bool = True) -> str:
    if not segs:
        return ""
    cmds = [f"M {segs[0][0][0]:.1f},{segs[0][0][1]:.1f}"]
    for _, c1, c2, p2 in segs:
        cmds.append(f"C {c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    if closed:
        cmds.append("Z")
    return " ".join(cmds)


def _eval_cubic(p1: tuple[float, float], c1: tuple[float, float], c2: tuple[float, float], p2: tuple[float, float], u: float) -> tuple[float, float]:
    omt = 1.0 - u
    x = omt**3 * p1[0] + 3 * omt**2 * u * c1[0] + 3 * omt * u**2 * c2[0] + u**3 * p2[0]
    y = omt**3 * p1[1] + 3 * omt**2 * u * c1[1] + 3 * omt * u**2 * c2[1] + u**3 * p2[1]
    return x, y


def build_phagocytosis_graph(data: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 255
    p = f"m9-{theme_name}"

    days = data["days"][-371:]
    grid: list[list[dict[str, Any] | None]] = []
    if days:
        first_dt = dt.date.fromisoformat(days[0]["date"])
        pad = (first_dt.weekday() + 1) % 7
        padded: list[dict[str, Any] | None] = [None] * pad + list(days)
    else:
        padded = [None] * 364

    while len(padded) % 7 != 0:
        padded.append(None)
    for col_start in range(0, len(padded), 7):
        grid.append(padded[col_start : col_start + 7])
    grid = grid[-53:]
    n_cols = len(grid)

    # Vertically centered inside culture chamber (y=54..208 -> center 131; 6*16.8 = 100.8 -> y0 = 80.5)
    x0, y0 = 58.0, 80.5
    step = 16.8
    dur = 18.0

    # Bucketed smooth forward waypoints (1 waypoint per ~5-week bucket -> NEVER zig-zags even at 365 active days!)
    bucket_size = 5
    forward_pts: list[tuple[float, float]] = []
    for b_start in range(0, n_cols, bucket_size):
        b_end = min(n_cols, b_start + bucket_size)
        bucket_active = []
        for ci in range(b_start, b_end):
            for ri, cell in enumerate(grid[ci]):
                if cell and cell["level"] > 0:
                    bucket_active.append((cell["level"], x0 + ci * step, y0 + ri * step))
        if bucket_active:
            # Target highest-intensity cell in this horizontal bucket
            bucket_active.sort(key=lambda item: (-item[0], item[1]))
            _, bx, by = bucket_active[0]
            forward_pts.append((bx, max(76.0, min(184.0, by))))
        else:
            mid_c = (b_start + b_end - 1) / 2.0
            wave_r = 1.6 if (b_start // bucket_size) % 2 == 0 else 4.8
            forward_pts.append((x0 + mid_c * step, y0 + wave_r * step))

    # Ensure smooth return sweep along bottom/mid back to left
    n_fwd_segs = max(1, len(forward_pts) - 1)
    return_pts = [
        (x0 + (n_cols - 3) * step, y0 + 5.2 * step),
        (x0 + (n_cols * 0.62) * step, y0 + 2.8 * step),
        (x0 + (n_cols * 0.28) * step, y0 + 5.1 * step),
    ]
    waypoints = forward_pts + return_pts
    segs = _catmull_rom_segments(waypoints, closed=True)
    swim_path = _segments_to_svg_path(segs, closed=True)

    # Sample actual cubic Bézier arc lengths (20 samples/segment) for exact SMIL phagocytosis sync
    samples: list[tuple[float, float, float, bool]] = []  # (x, y, cum_len, is_forward)
    cum = 0.0
    prev_pt = segs[0][0]
    for si, (p1, c1, c2, p2) in enumerate(segs):
        is_fwd = si < n_fwd_segs
        for k in range(1, 21):
            pt = _eval_cubic(p1, c1, c2, p2, k / 20.0)
            cum += math.hypot(pt[0] - prev_pt[0], pt[1] - prev_pt[1])
            samples.append((pt[0], pt[1], cum, is_fwd))
            prev_pt = pt
    total_len = max(cum, 1.0)

    def _forward_hit_frac(tx: float, ty: float) -> float:
        fwd_samples = [s for s in samples if s[3]]
        best = min(fwd_samples, key=lambda s: math.hypot(s[0] - tx, s[1] - ty))
        return best[2] / total_len

    # Render contribution grid cells
    lvl_cols = [t["lvl_0"], t["lvl_1"], t["lvl_2"], t["lvl_3"], t["lvl_4"]]
    cells_svg = []
    for ci, col in enumerate(grid):
        for ri, cell in enumerate(col):
            if cell is None:
                continue
            cx = x0 + ci * step
            cy = y0 + ri * step
            lvl = min(4, max(0, int(cell["level"])))
            fill = lvl_cols[lvl]
            if lvl == 0:
                cells_svg.append(
                    f'<rect x="{cx - 5.4:.1f}" y="{cy - 5.4:.1f}" width="10.8" height="10.8" rx="3" '
                    f'fill="{fill}" stroke="{t["grid"]}" stroke-width="0.6"/>'
                )
            else:
                frac = _forward_hit_frac(cx, cy)
                t1 = max(0.03, min(0.86, frac))
                t2 = min(0.93, t1 + 0.04)
                r = 4.6 + lvl * 0.45
                cells_svg.append(
                    f'<g>'
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 2.2:.1f}" fill="{fill}" opacity="0.22"/>'
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" filter="url(#{p}-softglow)"/>'
                    f'<animate attributeName="opacity" values="1;1;0.14;0.14;1" '
                    f'keyTimes="0;{t1:.3f};{t2:.3f};0.965;1" dur="{dur}s" repeatCount="indefinite"/>'
                    f"</g>"
                )

    day_labels = [(1, "Mon"), (3, "Wed"), (5, "Fri")]
    day_svg = [
        f'<text x="44" y="{y0 + ri * step + 3:.1f}" font-family="{FONT_MONO}" font-size="8.5" fill="{t["text_dim"]}" text-anchor="end">{lbl}</text>'
        for ri, lbl in day_labels
    ]

    # Miniature Paramecium with animated beating cilia!
    mini_cilia = []
    for i in range(18):
        th = (2 * math.pi * i) / 18
        rx, ry = 22.0, 8.6
        cx_c, cy_c = rx * math.cos(th), ry * math.sin(th)
        tx_c = cx_c + math.cos(th) * 3.8 - 0.8
        ty_c = cy_c + math.sin(th) * 3.8
        dly = -(i / 18.0) * 0.75
        mini_cilia.append(
            f'<line x1="{cx_c:.1f}" y1="{cy_c:.1f}" x2="{tx_c:.1f}" y2="{ty_c:.1f}" '
            f'stroke="{t["gfp"]}" stroke-width="1" stroke-linecap="round" opacity="0.85" '
            f'class="{p}-mc" style="transform-origin:{cx_c:.1f}px {cy_c:.1f}px;animation-delay:{dly:.2f}s"/>'
        )

    css = f"""
    .{p}-mc {{
      transform-box: view-box;
      animation: {p}-mbeat 0.75s ease-in-out infinite alternate;
    }}
    @keyframes {p}-mbeat {{
      0%   {{ transform: rotate(-16deg); opacity: 0.48; }}
      100% {{ transform: rotate(16deg); opacity: 0.94; }}
    }}
    """

    extra_defs = f"""    <clipPath id="{p}-chamber">
      <rect x="24" y="54" width="952" height="154" rx="12"/>
    </clipPath>"""

    body = f"""{standard_defs(t, p, extra_defs)}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Header -->
  <text x="28" y="30" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['gfp']}" letter-spacing="1">05 // CONTRIBUTION PHAGOCYTOSIS — PARAMECIUM GRAZING FIELD</text>
  <text x="972" y="30" font-family="{FONT_MONO}" font-size="10.2" fill="{t['text_dim']}" text-anchor="end">@{esc(data['username'])} • {data['total_contributions']} CONTRIBUTIONS / YR • LIVE SYNC</text>
  <line x1="28" y1="42" x2="972" y2="42" stroke="{t['border']}" stroke-width="1"/>

  <!-- Clipped Microscopy Culture Chamber -->
  <g clip-path="url(#{p}-chamber)">
    <rect x="24" y="54" width="952" height="154" rx="12" fill="{t['scope_bg']}"/>
    <path d="{swim_path}" fill="none" stroke="{t['dapi']}" stroke-width="1" stroke-dasharray="2 6" opacity="0.22"/>
    {"".join(day_svg)}
    {"".join(cells_svg)}

    <!-- Grazing Paramecium with Animated Cilia -->
    <g filter="url(#{p}-softglow)">
      {"".join(mini_cilia)}
      <path d="M -22,0 C -21,-7 -10,-9 4,-9 C 16,-9 23,-5 23,0 C 23,5 15,8 6,7 C 1,6 -2,5 -5,7 C -12,9 -20,7 -22,0 Z"
            fill="{t['paramecium_body']}" fill-opacity="0.88" stroke="{t['gfp']}" stroke-width="1.4"/>
      <ellipse cx="-2" cy="-2" rx="6" ry="3.2" fill="{t['violet']}" opacity="0.78"/>
      <circle cx="12" cy="-1.5" r="2.6" fill="none" stroke="{t['dapi']}" stroke-width="1.2"/>
      <circle cx="-13" cy="0" r="2.2" fill="none" stroke="{t['dapi']}" stroke-width="1.1"/>
      <circle cx="5" cy="3" r="1.8" fill="{t['atp']}" opacity="0.9"/>
      <animateMotion dur="{dur}s" repeatCount="indefinite" rotate="auto" path="{swim_path}"/>
    </g>
  </g>
  <rect x="24" y="54" width="952" height="154" rx="12" fill="none" stroke="{t['border']}" stroke-width="1.2"/>

  <!-- Footer Legend -->
  <g transform="translate(28, 228)" font-family="{FONT_MONO}" font-size="9.5" fill="{t['text_muted']}">
    <text x="0" y="6">Active Days: <tspan fill="{t['gfp']}" font-weight="700">{data['active_days']}</tspan>   •   Longest Streak: <tspan fill="{t['dapi']}" font-weight="700">{data['longest_streak']}d</tspan>   •   Updated: {esc(data['fetched_at'])}</text>
    <g transform="translate(765, -4)">
      <text x="-8" y="9" text-anchor="end" fill="{t['text_dim']}">Colony Density:</text>
      <rect x="0" y="0" width="11" height="11" rx="2.5" fill="{t['lvl_0']}"/>
      <circle cx="22" cy="5.5" r="4.8" fill="{t['lvl_1']}"/>
      <circle cx="38" cy="5.5" r="5.1" fill="{t['lvl_2']}"/>
      <circle cx="54" cy="5.5" r="5.4" fill="{t['lvl_3']}"/>
      <circle cx="70" cy="5.5" r="5.7" fill="{t['lvl_4']}"/>
      <text x="84" y="9" fill="{t['gfp']}">High</text>
    </g>
  </g>
"""
    return svg_wrap(w, h, body, title="Paramecium Phagocytosis GitHub Contribution Graph", css=css)


# ---------------------------------------------------------------------------
# MODULE 10: 96-Well qPCR Fluorescence Plate (Monochromatic SYBR Green Curve)
# ---------------------------------------------------------------------------

def build_qpcr_plate(data: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 500, 360
    p = f"m10-{theme_name}"

    recent_88 = data["days"][-88:]
    while len(recent_88) < 88:
        recent_88.insert(0, {"date": "", "level": 0, "count": 0})

    row_labels = "ABCDEFGH"
    x0, y0 = 62.0, 96.0
    dx, dy = 34.5, 27.0

    # Authentic monochromatic SYBR Green I serial dilution curve (A1=10^7 -> G1=10^1 copies; H1=NTC blank)
    std_op = [1.00, 0.86, 0.72, 0.58, 0.44, 0.30, 0.18, 0.0]

    lvl_fill = [t["lvl_0"], t["lvl_1"], t["lvl_2"], t["lvl_3"], t["lvl_4"]]
    wells_svg = []
    active_wells = 0

    for c in range(12):
        cx = x0 + c * dx
        lbl = "STD" if c == 0 else str(c + 1)
        col_c = t["gfp"] if c == 0 else t["text_dim"]
        wells_svg.append(
            f'<text x="{cx:.1f}" y="76" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" fill="{col_c}" text-anchor="middle">{lbl}</text>'
        )

    for r in range(8):
        cy = y0 + r * dy
        wells_svg.append(
            f'<text x="36" y="{cy + 3.5:.1f}" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{t["text_dim"]}" text-anchor="middle">{row_labels[r]}</text>'
        )

    for c in range(12):
        for r in range(8):
            cx = x0 + c * dx
            cy = y0 + r * dy
            if c == 0:
                op = std_op[r]
                if r < 7:
                    wells_svg.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="10.5" fill="{t["surface"]}" stroke="{t["gfp"]}" stroke-width="1" stroke-opacity="{max(0.28, op * 0.7):.2f}"/>'
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7.4" fill="{t["gfp"]}" fill-opacity="{op:.2f}"/>'
                    )
                else:
                    # H1: No-Template Control (NTC) blank well
                    wells_svg.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="10.2" fill="{t["surface"]}" stroke="{t["border_glow"]}" stroke-width="1" stroke-dasharray="2 2"/>'
                        f'<text x="{cx:.1f}" y="{cy + 2.6:.1f}" font-family="{FONT_MONO}" font-size="6.4" font-weight="700" fill="{t["text_dim"]}" text-anchor="middle">NTC</text>'
                    )
            else:
                idx = (c - 1) * 8 + r
                cell = recent_88[idx]
                lvl = min(4, max(0, int(cell["level"])))
                if lvl > 0:
                    active_wells += 1
                    col = lvl_fill[lvl]
                    delay = -((idx * 0.17) % 2.6)
                    wells_svg.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="10.5" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-width="1.3"/>'
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7.2" fill="{col}" filter="url(#{p}-softglow)">'
                        f'<animate attributeName="opacity" values="0.72;1;0.72" dur="2.6s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
                        f"</circle>"
                    )
                else:
                    wells_svg.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="10.2" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="0.9"/>'
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5.5" fill="{t["lvl_0"]}" opacity="0.65"/>'
                    )

    sep_x = x0 + 0.5 * dx

    body = f"""{standard_defs(t, p)}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <text x="22" y="28" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{t['gfp']}" letter-spacing="0.8">96-WELL qPCR FLUORESCENCE PLATE</text>
  <text x="478" y="28" font-family="{FONT_MONO}" font-size="9.2" fill="{t['text_dim']}" text-anchor="end">LAST 88 DAYS LIVE</text>
  <line x1="22" y1="39" x2="478" y2="39" stroke="{t['border']}" stroke-width="1"/>

  <path d="M 30,54 L 474,54 L 474,306 L 22,306 L 22,64 Z"
        fill="{t['surface_2']}" fill-opacity="0.52" stroke="{t['border_glow']}" stroke-width="1.3"/>
  <line x1="{sep_x:.1f}" y1="62" x2="{sep_x:.1f}" y2="298" stroke="{t['gfp']}" stroke-width="1" stroke-dasharray="3 3" opacity="0.55"/>

  {"".join(wells_svg)}

  <g transform="translate(22, 326)" font-family="{FONT_MONO}" font-size="9">
    <text x="0" y="0" fill="{t['text_muted']}">Col 1: <tspan fill="{t['gfp']}">SYBR Std (10^7→10^1 + NTC)</tspan> • Cols 2–12: <tspan fill="{t['dapi']}">{active_wells}/88 Positive</tspan></text>
    <text x="0" y="16" fill="{t['text_dim']}">Assay: SYBR Green I (Ex 497nm / Em 520nm) • Plate ID: YHT-96</text>
  </g>
"""
    return svg_wrap(w, h, body, title="96-Well qPCR Fluorescence Plate Contribution Activity", css="")


# ---------------------------------------------------------------------------
# MODULE 11: Live Commit History -> DNA (Coding) -> mRNA -> Protein Translator
# ---------------------------------------------------------------------------

def _encode_activity_to_orf(data: dict[str, Any], n_coding: int = 14) -> tuple[str, str, list[tuple[str, str, str, str, float]]]:
    recent = data["days"][-90:]
    sig_str = (
        f"{data['username']}|{data['total_contributions']}|{data['active_days']}|"
        + "".join(str(d["level"]) for d in recent)
    )
    digest = hashlib.sha256(sig_str.encode("utf-8")).digest()

    sense_codons = sorted(c for c, info in CODON_TABLE.items() if info[3] != "stop" and c != "AUG")
    rna_codons = ["AUG"]
    for i in range(n_coding - 1):
        lvl = recent[-(i + 1)]["level"] if i < len(recent) else 0
        idx = (digest[i % len(digest)] + lvl * 13 + i * 7) % len(sense_codons)
        rna_codons.append(sense_codons[idx])
    rna_codons.append("UAA")

    mrna = "".join(rna_codons)
    dna = mrna.replace("U", "T")
    residues = [CODON_TABLE[c] for c in rna_codons]
    return dna, mrna, residues


def build_commit_central_dogma(data: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 260
    p = f"m11-{theme_name}"

    dna, mrna, residues = _encode_activity_to_orf(data, n_coding=14)
    n_codons = len(residues)

    gc_count = sum(1 for b in dna if b in ("G", "C"))
    gc_pct = (gc_count / len(dna)) * 100.0
    tm_c = 64.9 + 41.0 * (gc_count - 16.4) / len(dna)
    aa_only = [r for r in residues if r[3] != "stop"]
    mw_da = sum(r[4] for r in aa_only) - 18.015 * max(0, len(aa_only) - 1)
    mw_kda = mw_da / 1000.0
    peptide_1letter = "".join(r[0] for r in aa_only)

    # Exact Henderson-Hasselbalch net charge at physiological pH 7.4 (properly treats His pKa=6.0!)
    net_q = net_charge_at_ph(peptide_1letter, ph=7.4)
    charge_str = f"{net_q:+.1f}"

    bcol = {"A": t["base_A"], "T": t["base_T"], "U": t["base_U"], "G": t["base_G"], "C": t["base_C"]}

    col_x0 = 122.0
    col_step = 57.5
    tracks_svg = []
    for i in range(n_codons):
        cx = col_x0 + i * col_step
        dc = dna[i * 3 : i * 3 + 3]
        rc = mrna[i * 3 : i * 3 + 3]
        one, three, _, prop, _ = residues[i]
        aac = aa_color(prop, t)
        delay = i * 0.14

        dna_tspans = "".join(f'<tspan fill="{bcol[b]}">{b}</tspan>' for b in dc)
        rna_tspans = "".join(f'<tspan fill="{bcol[b]}">{b}</tspan>' for b in rc)

        tracks_svg.append(
            f'<rect x="{cx - 24:.1f}" y="62" width="48" height="24" rx="5" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="0.9"/>'
            f'<text x="{cx:.1f}" y="78" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" text-anchor="middle">{dna_tspans}</text>'
            f'<line x1="{cx:.1f}" y1="88" x2="{cx:.1f}" y2="104" stroke="{t["border_glow"]}" stroke-width="1.2"/>'
            f'<polygon points="{cx:.1f},107 {cx-3:.1f},102 {cx+3:.1f},102" fill="{t["dapi"]}" opacity="0.75"/>'
            f'<rect x="{cx - 24:.1f}" y="110" width="48" height="24" rx="5" fill="{t["surface"]}" stroke="{t["dapi"]}" stroke-opacity="0.45" stroke-width="0.9"/>'
            f'<text x="{cx:.1f}" y="126" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" text-anchor="middle">{rna_tspans}</text>'
            f'<line x1="{cx:.1f}" y1="136" x2="{cx:.1f}" y2="152" stroke="{t["border_glow"]}" stroke-width="1.2"/>'
            f'<polygon points="{cx:.1f},155 {cx-3:.1f},150 {cx+3:.1f},150" fill="{aac}" opacity="0.85"/>'
            f'<g class="{p}-aa" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{cx - 24:.1f}" y="158" width="48" height="32" rx="8" fill="{aac}" fill-opacity="0.20" stroke="{aac}" stroke-width="1.6"/>'
            f'<text x="{cx:.1f}" y="173" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" fill="{t["text"]}" text-anchor="middle">{three}</text>'
            f'<text x="{cx:.1f}" y="185" font-family="{FONT_MONO}" font-size="8" fill="{aac}" text-anchor="middle">({one})</text>'
            f"</g>"
        )
        if i < n_codons - 2:
            tracks_svg.append(
                f'<line x1="{cx + 24:.1f}" y1="174" x2="{cx + col_step - 24:.1f}" y2="174" stroke="{t["text_muted"]}" stroke-width="2" opacity="0.65"/>'
            )

    css = f"""
    .{p}-aa {{
      animation: {p}-glow 3.5s ease-in-out infinite;
    }}
    @keyframes {p}-glow {{
      0%, 100% {{ opacity: 0.88; }}
      50% {{ opacity: 1.0; }}
    }}
    """

    body = f"""{standard_defs(t, p)}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <text x="28" y="30" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['dapi']}" letter-spacing="1">06 // LIVE COMMIT → DNA → mRNA → PROTEIN TRANSLATOR</text>
  <text x="972" y="30" font-family="{FONT_MONO}" font-size="10" fill="{t['text_dim']}" text-anchor="end">ENCODED FROM @{esc(data['username'])} ACTIVITY • {len(dna)} bp ORF</text>
  <line x1="28" y1="42" x2="972" y2="42" stroke="{t['border']}" stroke-width="1"/>

  <!-- Left Track Labels (explicitly notes Coding/Sense DNA strand!) -->
  <g font-family="{FONT_MONO}" font-weight="700">
    <text x="28" y="72" font-size="9.5" fill="{t['gfp']}">5&apos;-DNA</text>
    <text x="28" y="83" font-size="7.8" fill="{t['text_dim']}">(Coding)</text>
    <text x="28" y="125" font-size="9.5" fill="{t['dapi']}">5&apos;-mRNA</text>
    <text x="28" y="177" font-size="9.5" fill="{t['violet']}">PEPTIDE</text>
  </g>

  {"".join(tracks_svg)}

  <g transform="translate(28, 210)">
    <rect x="0" y="0" width="944" height="34" rx="8" fill="{t['surface']}" stroke="{t['border']}"/>
    <text x="16" y="21" font-family="{FONT_MONO}" font-size="10" fill="{t['text_muted']}">
      Peptide: <tspan fill="{t['gfp']}" font-weight="700">N-{peptide_1letter}-C</tspan>
      &#160;&#160;•&#160;&#160;GC: <tspan fill="{t['dapi']}" font-weight="700">{gc_pct:.1f}%</tspan>
      &#160;&#160;•&#160;&#160;Tm: <tspan fill="{t['atp']}" font-weight="700">{tm_c:.1f}°C</tspan>
      &#160;&#160;•&#160;&#160;MW: <tspan fill="{t['violet']}" font-weight="700">{mw_kda:.2f} kDa</tspan>
      &#160;&#160;•&#160;&#160;Net Charge (pH 7.4): <tspan fill="{t['mcherry']}" font-weight="700">{charge_str}</tspan>
    </text>
  </g>
"""
    return svg_wrap(w, h, body, title="Live GitHub Commit to Protein Central Dogma Translator", css=css)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = fetch_github_telemetry()
    print(f"Fetched telemetry for {data['username']} via {data['source']} ({data['total_contributions']} contribs)")

    outputs = {
        "phagocytosis-contrib": lambda th: build_phagocytosis_graph(data, th),
        "qpcr-plate-contrib": lambda th: build_qpcr_plate(data, th),
        "commit-central-dogma": lambda th: build_commit_central_dogma(data, th),
    }
    for name, fn in outputs.items():
        for th in ("dark", "light"):
            svg = fn(th)
            path = OUT_DIR / f"{name}-{th}.svg"
            write_lf(path, svg)
            print(f"Wrote {path.relative_to(ROOT)} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
