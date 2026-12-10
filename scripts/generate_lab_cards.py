"""Generate scientific lab & bioinformatics SVG cards (Modules 5, 6, 7, 8)
in both Confocal Dark and Phase-Contrast Light themes:
  - Module 5: Agarose Gel Electrophoresis — Skill & Tooling Gel
  - Module 6: Circular Plasmid Vector Map (pYAHTIGIN-26, bp-accurate & synced to GenBank)
  - Module 7: NCBI GenBank (.gb) Flat-File Bio Card (INSDC-compliant, frame-valid CDS)
  - Module 8: 4-Channel Sanger Sequencing Chromatogram (ABI BigDye accurate)
"""

from __future__ import annotations

import math
from pathlib import Path

from theme import FONT_MONO, FONT_SANS, SIGNATURE_DNA, THEMES, esc, standard_defs, svg_wrap, write_lf

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "cards"

PLASMID_BP = 5420


# ---------------------------------------------------------------------------
# MODULE 5: Agarose Gel Electrophoresis — Skill & Tooling Gel
# ---------------------------------------------------------------------------

def build_agarose_gel(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 350
    p = f"m5-{theme_name}"

    gel_x, gel_y, gel_w, gel_h = 28, 62, 944, 256
    ladder = [
        ("10 kb", 112, 5.5, 0.95),
        ("6 kb", 136, 4.2, 0.85),
        ("3 kb", 166, 6.0, 1.00),
        ("1.5 kb", 198, 4.5, 0.88),
        ("1 kb", 224, 5.2, 0.96),
        ("500 bp", 256, 4.0, 0.82),
        ("200 bp", 286, 3.6, 0.72),
    ]

    # Sample lanes: (header, accent_key, bands: list[(y, label, thickness, brightness)])
    lanes = [
        (
            "LANE 1: WET LAB",
            "gfp",
            [
                (122, "PCR & qPCR", 5.2, 0.98),
                (156, "Electrophoresis", 4.6, 0.92),
                (192, "Molecular Cloning", 4.4, 0.88),
                (232, "Cell Culture", 4.0, 0.84),
                (268, "Spectrophotometry", 3.8, 0.80),
            ],
        ),
        (
            "LANE 2: GENOMICS",
            "dapi",
            [
                (118, "Alignment / BLAST", 5.2, 0.96),
                (154, "FASTA & GenBank", 4.8, 0.92),
                (196, "Motif & HMMs", 4.5, 0.88),
                (238, "Primer Design", 4.0, 0.84),
                (274, "Variant Pipelines", 3.8, 0.80),
            ],
        ),
        (
            "LANE 3: STRUCT. BIO",
            "violet",
            [
                (128, "PDB / mmCIF", 5.0, 0.95),
                (168, "Protein Folding", 4.8, 0.92),
                (206, "Molecular Docking", 4.4, 0.86),
                (248, "Binding Pockets", 4.0, 0.82),
                (282, "PyMOL / Mol*", 3.6, 0.78),
            ],
        ),
        (
            "LANE 4: CODE / BIOINFO",
            "atp",
            [
                (116, "Python", 5.8, 1.00),
                (152, "Biopython", 5.0, 0.94),
                (188, "R / Bioconductor", 4.4, 0.88),
                (226, "NumPy / Pandas", 4.5, 0.88),
                (266, "Bio-Algorithms", 4.2, 0.86),
            ],
        ),
        (
            "LANE 5: WORKFLOWS",
            "mcherry",
            [
                (132, "Git & Actions", 5.2, 0.96),
                (172, "Linux / Bash", 4.6, 0.90),
                (214, "Data Viz / SVG", 4.5, 0.88),
                (258, "Notebooks & Docs", 4.0, 0.82),
            ],
        ),
    ]

    uv_cols = {
        "gfp": "#22FF88",
        "dapi": "#38BDF8",
        "violet": "#C084FC",
        "atp": "#FBBF24",
        "mcherry": "#FB7185",
    }

    ladder_svg = [
        f'<rect x="92" y="78" width="44" height="10" rx="2" fill="#02050B" stroke="#334155" stroke-width="1"/>'
        f'<text x="114" y="73" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="#94A3B8" text-anchor="middle">M (1kb)</text>'
    ]
    for label, by, bh, op in ladder:
        ladder_svg.append(
            f'<text x="80" y="{by + 3.5}" font-family="{FONT_MONO}" font-size="8.5" fill="#94A3B8" text-anchor="end">{label}</text>'
            f'<line x1="84" y1="{by}" x2="90" y2="{by}" stroke="#475569" stroke-width="1"/>'
            f'<rect x="94" y="{by - bh/2:.1f}" width="40" height="{bh:.1f}" rx="2" fill="#38BDF8" opacity="{op:.2f}" filter="url(#{p}-uvglow)"/>'
        )

    # Spaced cleanly from x=156..904 so Lane 5 leaves 40+ px clearance before the polarity bar (x=945..963)!
    lanes_svg = []
    lane_x0 = 156
    lane_step = 152
    lane_w = 138
    for idx, (title, key, bands) in enumerate(lanes):
        lx = lane_x0 + idx * lane_step
        cx = lx + lane_w / 2.0
        col = uv_cols[key]
        lanes_svg.append(
            f'<rect x="{lx}" y="76" width="{lane_w}" height="232" rx="4" fill="#0F172A" fill-opacity="0.45" stroke="#1E293B" stroke-width="0.8"/>'
            f'<rect x="{lx + 34}" y="78" width="70" height="10" rx="2" fill="#02050B" stroke="#334155" stroke-width="1"/>'
            f'<text x="{cx:.1f}" y="55" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{t[key]}" text-anchor="middle">{esc(title)}</text>'
        )
        for bi, (by, blabel, bh, op) in enumerate(bands):
            delay = (idx * 0.35 + bi * 0.18) % 3.0
            lanes_svg.append(
                f'<g class="{p}-band" style="animation-delay:{delay:.2f}s">'
                f'<rect x="{lx + 22}" y="{by - bh/2:.1f}" width="94" height="{bh:.1f}" rx="2.5" '
                f'fill="{col}" opacity="{op:.2f}" filter="url(#{p}-uvglow)"/>'
                f'<rect x="{lx + 28}" y="{by - bh/4:.1f}" width="82" height="{bh/2:.1f}" rx="1.2" '
                f'fill="#FFFFFF" opacity="0.42"/>'
                f'</g>'
                f'<text x="{cx:.1f}" y="{by + 14.5}" font-family="{FONT_MONO}" font-size="8.4" font-weight="600" '
                f'fill="#E2E8F0" text-anchor="middle" opacity="0.92">{esc(blabel)}</text>'
            )

    css = f"""
    .{p}-band {{
      animation: {p}-uvpulse 3.6s ease-in-out infinite;
    }}
    @keyframes {p}-uvpulse {{
      0%, 100% {{ opacity: 0.86; }}
      50% {{ opacity: 1.0; }}
    }}
    .{p}-migrate {{
      animation: {p}-arrow 2.4s ease-in-out infinite;
    }}
    @keyframes {p}-arrow {{
      0%, 100% {{ transform: translateY(0px); opacity: 0.55; }}
      50% {{ transform: translateY(8px); opacity: 1; }}
    }}
    """

    extra_defs = f"""    <filter id="{p}-uvglow" x="-30%" y="-80%" width="160%" height="260%">
      <feGaussianBlur stdDeviation="2.8" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <linearGradient id="{p}-uvtank" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#070E1C"/>
      <stop offset="50%" stop-color="#0C1730"/>
      <stop offset="100%" stop-color="#091326"/>
    </linearGradient>"""

    body = f"""{standard_defs(t, p, extra_defs)}

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Header -->
  <text x="28" y="30" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['violet']}" letter-spacing="1">04 // AGAROSE GEL ELECTROPHORESIS — SKILL &amp; TOOLING PROFILE</text>
  <text x="972" y="30" font-family="{FONT_MONO}" font-size="10.2" fill="{t['text_dim']}" text-anchor="end">1.2% AGAROSE • 1× TAE • 120V / 45 MIN • UV 302 nm</text>
  <line x1="28" y1="40" x2="972" y2="40" stroke="{t['border']}" stroke-width="1"/>

  <!-- UV Transilluminator Chamber -->
  <rect x="{gel_x}" y="{gel_y}" width="{gel_w}" height="{gel_h}" rx="10" fill="url(#{p}-uvtank)" stroke="#1E3A5F" stroke-width="1.6"/>
  <rect x="{gel_x + 2}" y="{gel_y + 2}" width="{gel_w - 4}" height="{gel_h - 4}" rx="9" fill="#6366F1" fill-opacity="0.06"/>

  <!-- Cathode (-) and Anode (+) Polarity Bar cleanly right of Lane 5 -->
  <g transform="translate(948, 82)" font-family="{FONT_MONO}" font-size="11" font-weight="800" text-anchor="middle">
    <circle cx="0" cy="0" r="9" fill="#1E293B" stroke="#94A3B8" stroke-width="1.3"/>
    <text x="0" y="4" fill="#E2E8F0">−</text>
    <g class="{p}-migrate">
      <line x1="0" y1="18" x2="0" y2="188" stroke="#38BDF8" stroke-width="1.5" stroke-dasharray="4 4"/>
      <polygon points="0,196 -5,186 5,186" fill="#38BDF8"/>
    </g>
    <circle cx="0" cy="214" r="9" fill="#4C0519" stroke="#FB7185" stroke-width="1.3"/>
    <text x="0" y="218" fill="#FB7185">+</text>
  </g>

  {"".join(ladder_svg)}
  {"".join(lanes_svg)}

  <text x="28" y="336" font-family="{FONT_MONO}" font-size="9.5" fill="{t['text_dim']}">SYBR Safe UV Transillumination — Band intensity correlates with active wet-lab &amp; computational proficiency</text>
  <text x="972" y="336" font-family="{FONT_MONO}" font-size="9.5" fill="{t['gfp']}" text-anchor="end">Migration: (−) Cathode → (+) Anode</text>
"""
    return svg_wrap(w, h, body, title="Agarose Gel Electrophoresis — Yahtigin Skill Profile", css=css)


# ---------------------------------------------------------------------------
# MODULE 6: Circular Plasmid Vector Map (pYAHTIGIN-26)
# All cassettes & restriction cut sites mathematically positioned from bp!
# ---------------------------------------------------------------------------

def _bp_to_deg(bp: float) -> float:
    return (bp / PLASMID_BP) * 360.0


def _arc_path(cx: float, cy: float, r: float, a1_deg: float, a2_deg: float) -> str:
    a1 = math.radians(a1_deg - 90)
    a2 = math.radians(a2_deg - 90)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
    large = 1 if (a2_deg - a1_deg) % 360 > 180 else 0
    return f"M {x1:.2f},{y1:.2f} A {r:.2f},{r:.2f} 0 {large} 1 {x2:.2f},{y2:.2f}"


def _arc_arrow_polygon(cx: float, cy: float, r: float, angle_deg: float, color: str) -> str:
    a = math.radians(angle_deg - 90)
    tip_x = cx + r * math.cos(a + 0.10)
    tip_y = cy + r * math.sin(a + 0.10)
    left_x = cx + (r + 8.5) * math.cos(a - 0.03)
    left_y = cy + (r + 8.5) * math.sin(a - 0.03)
    right_x = cx + (r - 8.5) * math.cos(a - 0.03)
    right_y = cy + (r - 8.5) * math.sin(a - 0.03)
    return f'<polygon points="{tip_x:.1f},{tip_y:.1f} {left_x:.1f},{left_y:.1f} {right_x:.1f},{right_y:.1f}" fill="{color}"/>'


def build_plasmid_map(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 500, 420
    p = f"m6-{theme_name}"
    cx, cy = 248.0, 220.0
    r_main = 102.0  # Generous clearance on top, bottom (footer y=404), left & right!

    # Exact bp tick ruler
    ticks = []
    for bp in range(0, PLASMID_BP, 500):
        ang = _bp_to_deg(bp)
        rad = math.radians(ang - 90)
        x1, y1 = cx + (r_main - 20) * math.cos(rad), cy + (r_main - 20) * math.sin(rad)
        x2, y2 = cx + (r_main - 12) * math.cos(rad), cy + (r_main - 12) * math.sin(rad)
        lx, ly = cx + (r_main - 33) * math.cos(rad), cy + (r_main - 33) * math.sin(rad)
        ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{t["text_dim"]}" stroke-width="1"/>'
        )
        if bp % 1000 == 0:
            lbl = "0" if bp == 0 else f"{bp//1000}k"
            ticks.append(
                f'<text x="{lx:.1f}" y="{ly + 3:.1f}" font-family="{FONT_MONO}" font-size="8" '
                f'fill="{t["text_dim"]}" text-anchor="middle">{lbl}</text>'
            )

    # Cassettes defined strictly in base pairs — synchronized 1:1 with Module 7 GenBank FEATURES!
    # (bp_start, bp_end, color_key, label, sublabel, label_offset, elbow_dx)
    cassettes = [
        (5180, 5395, "teal",   "T7/lacP",   "Promoter",     34, -18),
        (813,  1895, "gfp",    "MolBio",    "1083 bp CDS",  36,  14),
        (2060, 3088, "dapi",   "BioInfo",   "1029 bp CDS",  34,   0),
        (3260, 4159, "violet", "StructBio", "900 bp CDS",   36, -14),
        (4340, 5060, "atp",    "ColE1 ori", "Rep Origin",   36, -14),
    ]

    cass_svg = []
    for bp1, bp2, key, lbl, sub, roff, edx in cassettes:
        a1, a2 = _bp_to_deg(bp1), _bp_to_deg(bp2)
        col = t[key]
        cass_svg.append(
            f'<path d="{_arc_path(cx, cy, r_main, a1, a2)}" fill="none" stroke="{col}" stroke-width="10" stroke-linecap="butt" opacity="0.9"/>'
            + _arc_arrow_polygon(cx, cy, r_main, a2, col)
        )
        mid = (a1 + a2) / 2.0
        rad = math.radians(mid - 90)
        cos_r, sin_r = math.cos(rad), math.sin(rad)
        tx1, ty1 = cx + (r_main + 8) * cos_r, cy + (r_main + 8) * sin_r
        tx2, ty2 = cx + (r_main + roff - 8) * cos_r, cy + (r_main + roff - 8) * sin_r
        ex = tx2 + edx
        ey = ty2
        # Clean elbow leader terminating away from text (never slashes through sublabel!)
        if edx != 0:
            leader = f'<polyline points="{tx1:.1f},{ty1:.1f} {tx2:.1f},{ty2:.1f} {ex:.1f},{ey:.1f}" fill="none" stroke="{col}" stroke-width="1" opacity="0.72"/>'
        else:
            leader = f'<line x1="{tx1:.1f}" y1="{ty1:.1f}" x2="{tx2:.1f}" y2="{ty2:.1f}" stroke="{col}" stroke-width="1" opacity="0.72"/>'

        if edx > 0:
            anchor, lx = "start", ex + 4
        elif edx < 0:
            anchor, lx = "end", ex - 4
        else:
            anchor, lx = "middle", ex

        # Vertical placement: top hemisphere lifts both lines ABOVE elbow; bottom hemisphere puts them cleanly BELOW
        if sin_r < -0.55:
            y_title, y_sub = ey - 10, ey + 1
        elif sin_r > 0.55:
            y_title, y_sub = ey + 13, ey + 24
        else:
            y_title, y_sub = ey - 1, ey + 10.5

        cass_svg.append(
            leader
            + f'<text x="{lx:.1f}" y="{y_title:.1f}" font-family="{FONT_MONO}" font-size="9.8" font-weight="700" fill="{col}" text-anchor="{anchor}">{esc(lbl)}</text>'
            + f'<text x="{lx:.1f}" y="{y_sub:.1f}" font-family="{FONT_MONO}" font-size="8" fill="{t["text_muted"]}" text-anchor="{anchor}">{esc(sub)}</text>'
        )

    # Multiple Cloning Site (MCS: 80..680 bp) with bp-EXACT restriction enzyme cut sites & stepped elbow leaders!
    mcs_a1, mcs_a2 = _bp_to_deg(80), _bp_to_deg(680)
    enz_svg = [
        f'<path d="{_arc_path(cx, cy, r_main, mcs_a1, mcs_a2)}" fill="none" stroke="{t["mcherry"]}" stroke-width="8.5" stroke-dasharray="4 2" opacity="0.92"/>'
    ]
    # Exact bp positions -> angles (9.3°, 20.6°, 31.9° [before 500bp tick 33.2°!], 41.2°), stepped y targets >= 15px apart!
    enzymes = [
        (140, "EcoRI (140)",   76),
        (310, "BamHI (310)",   92),
        (480, "HindIII (480)", 108),
        (620, "XhoI (620)",    124),
    ]
    for bp, name, target_y in enzymes:
        ang = _bp_to_deg(bp)
        rad = math.radians(ang - 90)
        x1, y1 = cx + (r_main + 6) * math.cos(rad), cy + (r_main + 6) * math.sin(rad)
        elbow_x = 342.0
        enz_svg.append(
            f'<polyline points="{x1:.1f},{y1:.1f} {elbow_x - 16:.1f},{target_y:.1f} {elbow_x:.1f},{target_y:.1f}" '
            f'fill="none" stroke="{t["mcherry"]}" stroke-width="1.1" opacity="0.85"/>'
            f'<text x="{elbow_x + 5:.1f}" y="{target_y + 3:.1f}" font-family="{FONT_MONO}" font-size="8.4" font-weight="700" fill="{t["mcherry"]}" text-anchor="start">{esc(name)}</text>'
        )

    css = f"""
    .{p}-scanner {{
      transform-box: view-box;
      transform-origin: {cx}px {cy}px;
      animation: {p}-rot 18s linear infinite;
    }}
    @keyframes {p}-rot {{
      from {{ transform: rotate(0deg); }}
      to   {{ transform: rotate(360deg); }}
    }}
    """

    body = f"""{standard_defs(t, p)}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Header -->
  <text x="22" y="29" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t['gfp']}" letter-spacing="0.8">IDENTITY VECTOR // PLASMID MAP</text>
  <text x="478" y="29" font-family="{FONT_MONO}" font-size="9.5" fill="{t['text_dim']}" text-anchor="end">CIRCULAR dsDNA</text>
  <line x1="22" y1="40" x2="478" y2="40" stroke="{t['border']}" stroke-width="1"/>

  <!-- Double-Stranded Backbone Rings -->
  <circle cx="{cx}" cy="{cy}" r="{r_main + 3}" fill="none" stroke="{t['border_glow']}" stroke-width="1.4"/>
  <circle cx="{cx}" cy="{cy}" r="{r_main - 3}" fill="none" stroke="{t['border_glow']}" stroke-width="1.2"/>
  <circle cx="{cx}" cy="{cy}" r="{r_main - 17}" fill="none" stroke="{t['grid']}" stroke-width="1" stroke-dasharray="3 3"/>

  <!-- Rotating Replication Spark -->
  <g class="{p}-scanner">
    <circle cx="{cx}" cy="{cy - r_main}" r="4.2" fill="{t['gfp']}" filter="url(#{p}-glow)"/>
  </g>

  {"".join(ticks)}
  {"".join(cass_svg)}
  {"".join(enz_svg)}

  <!-- Center Plasmid Title -->
  <text x="{cx}" y="{cy - 10}" font-family="{FONT_SANS}" font-size="15.5" font-weight="800" fill="{t['text']}" text-anchor="middle">pYAHTIGIN-26</text>
  <text x="{cx}" y="{cy + 8}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t['dapi']}" text-anchor="middle">5,420 bp</text>
  <text x="{cx}" y="{cy + 23}" font-family="{FONT_MONO}" font-size="8.2" fill="{t['text_muted']}" text-anchor="middle">GC Content: 54.2%</text>
  <text x="{cx}" y="{cy + 36}" font-family="{FONT_MONO}" font-size="8" fill="{t['gfp']}" text-anchor="middle">High-Copy Expression Vector</text>

  <!-- Footer (well clear of BioInfo bottom label!) -->
  <text x="22" y="405" font-family="{FONT_MONO}" font-size="8.6" fill="{t['text_dim']}">MCS (80–680 bp): Multiple Cloning Site • Synced to YAHTIGIN.gb</text>
"""
    return svg_wrap(w, h, body, title="Circular Plasmid Map pYAHTIGIN-26", css=css)


# ---------------------------------------------------------------------------
# MODULE 7: NCBI GenBank (.gb) Bio Card — INSDC Compliant & Frame-Valid
# ---------------------------------------------------------------------------

def build_genbank_bio(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 500, 420
    p = f"m7-{theme_name}"

    css = f"""
    .{p}-cursor {{
      animation: {p}-blink 1.1s step-end infinite;
    }}
    @keyframes {p}-blink {{
      0%, 50% {{ opacity: 1; }}
      51%, 100% {{ opacity: 0; }}
    }}
    """

    def _kv(y: int, key: str, val: str, val_col: str | None = None, preserve: bool = False) -> str:
        vc = val_col or t["text"]
        sp = ' xml:space="preserve"' if preserve else ""
        kx = 36 if key.startswith(" ") else 24
        return (
            f'<text x="{kx}" y="{y}" font-family="{FONT_MONO}" font-size="9.8" font-weight="700" fill="{t["dapi"]}">{esc(key.strip())}</text>'
            f'<text x="110" y="{y}" font-family="{FONT_MONO}" font-size="9.6" fill="{vc}"{sp}>{esc(val)}</text>'
        )

    def _feat(y: int, feat: str, loc: str, col: str) -> str:
        return (
            f'<text x="36" y="{y}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{col}">{esc(feat)}</text>'
            f'<text x="134" y="{y}" font-family="{FONT_MONO}" font-size="9.5" fill="{t["text_muted"]}">{esc(loc)}</text>'
        )

    def _qual(y: int, qual: str, val: str) -> str:
        return (
            f'<text x="134" y="{y}" font-family="{FONT_MONO}" font-size="9.2" fill="{t["text_dim"]}">/{esc(qual)}=<tspan fill="{t["text"]}">&quot;{esc(val)}&quot;</tspan></text>'
        )

    # Authentic 60 bp/line GenBank ORIGIN block using unified SIGNATURE_DNA (6 groups of 10 bp)
    seq_low = SIGNATURE_DNA.lower()
    grouped_60 = " ".join(seq_low[i : i + 10] for i in range(0, 60, 10))
    bcol = {"a": t["base_A"], "t": t["base_T"], "g": t["base_G"], "c": t["base_C"]}
    tspans = "".join(f'<tspan fill="{bcol[ch]}">{ch}</tspan>' if ch in bcol else " " for ch in grouped_60)

    body = f"""{standard_defs(t, p)}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Terminal Header -->
  <circle cx="24" cy="24" r="5" fill="{t['mcherry']}" opacity="0.85"/>
  <circle cx="40" cy="24" r="5" fill="{t['atp']}" opacity="0.85"/>
  <circle cx="56" cy="24" r="5" fill="{t['gfp']}" opacity="0.85"/>
  <text x="74" y="28" font-family="{FONT_MONO}" font-size="10.6" font-weight="700" fill="{t['text']}">NCBI GenBank // YAHTIGIN.gb</text>
  <rect x="410" y="14" width="68" height="18" rx="5" fill="{t['gfp_bg']}" stroke="{t['gfp']}" stroke-opacity="0.5"/>
  <text x="444" y="26.5" font-family="{FONT_MONO}" font-size="8.4" font-weight="700" fill="{t['gfp']}" text-anchor="middle">INSDC OK</text>
  <line x1="22" y1="40" x2="478" y2="40" stroke="{t['border']}" stroke-width="1"/>

  <!-- Standard INSDC GenBank Flat File Header -->
  {_kv(60,  "LOCUS",      "pYAHTIGIN26  5420 bp  DNA  circular  SYN", t["gfp"], preserve=True)}
  {_kv(76,  "DEFINITION", "Molecular Biology & Bio-Computational Vector.")}
  {_kv(92,  "ACCESSION",  "GH_YAHTIGIN", t["atp"])}
  {_kv(108, "VERSION",    "GH_YAHTIGIN.2026", t["atp"])}
  {_kv(124, "SOURCE",     "synthetic construct (Yahtigin MolBio Lab)", t["violet"])}
  {_kv(140, "  ORGANISM", "Wet-Lab Precision x Computational Genomics", t["text_muted"])}

  <line x1="24" y1="152" x2="476" y2="152" stroke="{t['grid']}" stroke-width="1"/>
  <text x="24" y="168" font-family="{FONT_MONO}" font-size="9.8" font-weight="700" fill="{t['dapi']}">FEATURES</text>
  <text x="134" y="168" font-family="{FONT_MONO}" font-size="9.2" fill="{t['text_dim']}">Location/Qualifiers (bp synced to Map)</text>

  {_feat(186, "rep_origin",   "4340..5060", t["atp"])}
  {_qual(201, "note",         "ColE1 high-copy origin; T7/lacP 5180..5395")}

  {_feat(221, "CDS",          "813..1895", t["gfp"])}
  {_qual(236, "gene",         "MolBio (1083 bp = 361 aa, frame-valid)")}
  {_qual(250, "wet_lab",      "PCR, Electrophoresis, Cloning, Microscopy")}

  {_feat(270, "CDS",          "2060..3088", t["dapi"])}
  {_qual(285, "gene",         "BioInfo (1029 bp = 343 aa, frame-valid)")}
  {_qual(299, "tools",        "Python, Biopython, R, PDB, Docking")}

  {_feat(319, "misc_feature", "80..680", t["mcherry"])}
  {_qual(334, "note",         "MCS: EcoRI/BamHI/HindIII/XhoI projects")}

  <line x1="24" y1="346" x2="476" y2="346" stroke="{t['grid']}" stroke-width="1"/>
  <text x="24" y="362" font-family="{FONT_MONO}" font-size="9.8" font-weight="700" fill="{t['dapi']}">ORIGIN</text>
  <text x="110" y="362" font-family="{FONT_MONO}" font-size="8.6" fill="{t['text_dim']}">(60 bp/line standard format • CDS start)</text>

  <text x="42" y="381" font-family="{FONT_MONO}" font-size="8.6" fill="{t['text_dim']}" text-anchor="end">1</text>
  <text x="48" y="381" font-family="{FONT_MONO}" font-size="8.6" font-weight="600" xml:space="preserve">{tspans}</text>

  <text x="24" y="403" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['gfp']}">//</text>
  <rect x="44" y="393" width="7" height="12" rx="1" fill="{t['gfp']}" class="{p}-cursor"/>
  <text x="476" y="403" font-family="{FONT_MONO}" font-size="8.6" fill="{t['text_dim']}" text-anchor="end">GenBank Flat File (.gb)</text>
"""
    return svg_wrap(w, h, body, title="NCBI GenBank Bio Record for Yahtigin", css=css)


# ---------------------------------------------------------------------------
# MODULE 8: 4-Channel Sanger Sequencing Chromatogram (ABI BigDye Accurate)
# ---------------------------------------------------------------------------

def build_sanger_chromatogram(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 180
    p = f"m8-{theme_name}"

    seq = SIGNATURE_DNA[:48]  # Unified 48-bp read matching Modules 2 & 7!
    n = len(seq)
    x_start, x_end = 36.0, 964.0
    step = (x_end - x_start) / (n - 1)
    baseline_y = 146.0
    max_peak = 60.0
    sigma = step * 0.27

    channels = {
        "A": t["base_A"],
        "T": t["base_T"],
        "C": t["base_C"],
        "G": t["base_G"],
    }

    heights = [
        max_peak * (0.76 + 0.24 * math.sin(i * 1.37 + 0.4) ** 2)
        for i in range(n)
    ]

    n_samples = 300
    xs = [x_start + (x_end - x_start) * (k / (n_samples - 1)) for k in range(n_samples)]
    channel_paths = []
    for base, col in channels.items():
        pts = []
        for x in xs:
            val = 0.0
            for i, b in enumerate(seq):
                mu = x_start + i * step
                if abs(x - mu) > sigma * 4.2:
                    continue
                if b == base:
                    val += heights[i] * math.exp(-((x - mu) ** 2) / (2 * sigma * sigma))
                else:
                    val += heights[i] * 0.03 * math.exp(-((x - mu) ** 2) / (2 * (sigma * 1.1) ** 2))
            y = baseline_y - min(val, max_peak + 4)
            pts.append(f"{x:.1f},{y:.1f}")
        d_line = "M " + " L ".join(pts)
        d_fill = f"M {x_start:.1f},{baseline_y:.1f} L " + " L ".join(pts) + f" L {x_end:.1f},{baseline_y:.1f} Z"
        channel_paths.append(
            f'<path d="{d_fill}" fill="{col}" fill-opacity="0.09"/>'
            f'<path d="{d_line}" fill="none" stroke="{col}" stroke-width="1.8" stroke-linejoin="round" opacity="0.92"/>'
        )

    # Clean vertical separation: Phred Q-bars sit at y=44..56, Base-call letters sit cleanly below at y=69!
    base_labels = []
    for i, b in enumerate(seq):
        bx = x_start + i * step
        col = channels[b]
        q_h = 6 + 6 * abs(math.cos(i * 0.9))
        base_labels.append(
            f'<rect x="{bx - 4.5:.1f}" y="{56 - q_h:.1f}" width="9" height="{q_h:.1f}" rx="1.5" fill="{t["dapi"]}" fill-opacity="0.32"/>'
            f'<text x="{bx:.1f}" y="70" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" fill="{col}" text-anchor="middle">{b}</text>'
        )
        if (i + 1) % 10 == 0:
            base_labels.append(
                f'<text x="{bx:.1f}" y="43" font-family="{FONT_MONO}" font-size="7.6" fill="{t["text_dim"]}" text-anchor="middle">{i+1}</text>'
            )

    css = f"""
    .{p}-laser {{
      animation: {p}-scan 8s linear infinite;
    }}
    @keyframes {p}-scan {{
      0%   {{ transform: translateX(0px); opacity: 0; }}
      8%   {{ opacity: 0.9; }}
      92%  {{ opacity: 0.9; }}
      100% {{ transform: translateX(928px); opacity: 0; }}
    }}
    """

    extra_defs = f"""    <linearGradient id="{p}-laser-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['gfp']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['gfp']}" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="{t['gfp']}" stop-opacity="0"/>
    </linearGradient>"""

    body = f"""{standard_defs(t, p, extra_defs)}

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Header -->
  <text x="28" y="25" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{t['dapi']}" letter-spacing="0.9">SANGER CAPILLARY ELECTROPHORESIS // .AB1 CHROMATOGRAM</text>
  <text x="972" y="25" font-family="{FONT_MONO}" font-size="9.6" fill="{t['text_dim']}" text-anchor="end">PHRED Q40 • ABI BIGDYE TERMINATOR • YAHTIGIN LAB</text>
  <line x1="28" y1="33" x2="972" y2="33" stroke="{t['border']}" stroke-width="1"/>

  <!-- Baseline & Grid -->
  <line x1="28" y1="{baseline_y}" x2="972" y2="{baseline_y}" stroke="{t['border_glow']}" stroke-width="1"/>
  <line x1="28" y1="114" x2="972" y2="114" stroke="{t['grid']}" stroke-width="0.8" stroke-dasharray="3 4"/>
  <line x1="28" y1="84" x2="972" y2="84" stroke="{t['grid']}" stroke-width="0.8" stroke-dasharray="3 4"/>

  {"".join(base_labels)}

  <g filter="url(#{p}-softglow)">
    {"".join(channel_paths)}
  </g>

  <g class="{p}-laser">
    <rect x="26" y="42" width="22" height="106" fill="url(#{p}-laser-grad)"/>
    <line x1="37" y1="42" x2="37" y2="148" stroke="{t['gfp']}" stroke-width="1.4" opacity="0.85"/>
  </g>

  <!-- Accurate ABI BigDye Terminator Dye Assignments -->
  <g transform="translate(28, 166)" font-family="{FONT_MONO}" font-size="9">
    <circle cx="6" cy="-3" r="3.5" fill="{t['base_A']}"/><text x="15" y="0" fill="{t['text_muted']}">A (ddATP / dR6G)</text>
    <circle cx="132" cy="-3" r="3.5" fill="{t['base_T']}"/><text x="141" y="0" fill="{t['text_muted']}">T (ddTTP / dTAMRA)</text>
    <circle cx="272" cy="-3" r="3.5" fill="{t['base_C']}"/><text x="281" y="0" fill="{t['text_muted']}">C (ddCTP / dROX)</text>
    <circle cx="400" cy="-3" r="3.5" fill="{t['base_G']}"/><text x="409" y="0" fill="{t['text_muted']}">G (ddGTP / dR110)</text>
    <text x="944" y="0" fill="{t['gfp']}" text-anchor="end">5&apos; → 3&apos; Read Complete • Mean Q41.8</text>
  </g>
"""
    return svg_wrap(w, h, body, title="4-Channel Sanger Sequencing Chromatogram", css=css)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "agarose-gel-skills": build_agarose_gel,
        "plasmid-map": build_plasmid_map,
        "genbank-bio": build_genbank_bio,
        "sanger-chromatogram": build_sanger_chromatogram,
    }
    for name, fn in builders.items():
        for theme_name in ("dark", "light"):
            svg_text = fn(theme_name)
            out_path = OUT_DIR / f"{name}-{theme_name}.svg"
            write_lf(out_path, svg_text)
            print(f"Wrote {out_path.relative_to(ROOT)} ({len(svg_text):,} bytes)")


if __name__ == "__main__":
    main()
