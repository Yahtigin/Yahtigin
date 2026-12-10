"""Generate custom animated molecular & cellular SVG scenes (Modules 1, 2, 3, 4A, 4B, 4C)
in both Confocal Dark and Phase-Contrast Light themes.

All SVGs use pure vector geometry + CSS @keyframes + SMIL (<animate>, <animateMotion>,
<animateTransform>) with zero JavaScript, zero <foreignObject>, and transform-box: view-box
for 100% compatibility across GitHub README, Chrome, Firefox, Edge, and Safari/iOS.
"""

from __future__ import annotations

import math
from pathlib import Path

from theme import FONT_MONO, FONT_SANS, SIGNATURE_DNA, THEMES, esc, standard_defs, svg_wrap, write_lf

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "scenes"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _paramecium_inline(t: dict[str, str], uid: str, detail_cilia: int = 36) -> str:
    """Build an inline anatomically detailed Paramecium caudatum group centered at (0,0),
    oriented facing +X (anterior = right, posterior = left), ~136x52 units.
    Inlined directly (no <use> shadow-tree) so Safari animates cilia & vacuoles reliably.
    """
    cilia_lines: list[str] = []
    for i in range(detail_cilia):
        theta = (2 * math.pi * i) / detail_cilia
        rx = 66.0
        ry = 24.5 * (1.0 + 0.14 * math.cos(theta) - 0.08 * math.sin(2 * theta))
        if 0.25 < theta < 1.35:
            ry -= 3.8 * math.sin((theta - 0.25) / 1.10 * math.pi)
        x = rx * math.cos(theta)
        y = ry * math.sin(theta)
        nx = math.cos(theta) / rx
        ny = math.sin(theta) / max(ry, 12.0)
        norm = math.hypot(nx, ny)
        ux, uy = nx / norm, ny / norm
        tx = x + ux * 8.5 - 2.2
        ty = y + uy * 8.5
        delay = -(i / detail_cilia) * 1.1
        cilia_lines.append(
            f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" '
            f'stroke="{t["paramecium_stroke"]}" stroke-width="1.25" stroke-linecap="round" '
            f'opacity="0.80" class="{uid}-cilium" '
            f'style="transform-origin:{x:.1f}px {y:.1f}px;animation-delay:{delay:.2f}s"/>'
        )

    def _contractile_vacuole(cx: float, cy: float, delay: float) -> str:
        rays = []
        for k in range(6):
            ang = k * (math.pi / 3)
            x2 = cx + math.cos(ang) * 9.5
            y2 = cy + math.sin(ang) * 9.5
            rays.append(
                f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{t["paramecium_vac"]}" stroke-width="1.5" stroke-linecap="round" opacity="0.85"/>'
            )
        return (
            f'<g class="{uid}-cv" style="transform-origin:{cx:.1f}px {cy:.1f}px;animation-delay:{delay:.1f}s">'
            + "".join(rays)
            + f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.6" fill="{t["scope_bg"]}" '
              f'stroke="{t["paramecium_vac"]}" stroke-width="1.5"/>'
            + f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.1" fill="{t["paramecium_vac"]}" opacity="0.65"/>'
            + "</g>"
        )

    body_path = (
        "M -66,0 "
        "C -64,-18 -34,-26 8,-26 "
        "C 44,-26 68,-15 68,0 "
        "C 68,14 48,22 24,20 "
        "C 12,19 6,15 -2,19 "
        "C -18,26 -58,21 -66,0 Z"
    )
    inner_cyto = (
        "M -59,0 "
        "C -57,-14 -30,-20 8,-20 "
        "C 39,-20 60,-11 60,0 "
        "C 60,10 42,16 22,15 "
        "C 11,14 6,11 -2,14 "
        "C -16,20 -51,16 -59,0 Z"
    )

    return (
        f'<g>'
        f'{"".join(cilia_lines)}'
        f'<path d="{body_path}" fill="{t["paramecium_body"]}" fill-opacity="0.74" '
        f'stroke="{t["paramecium_stroke"]}" stroke-width="1.8"/>'
        f'<path d="{inner_cyto}" fill="{t["paramecium_stroke"]}" fill-opacity="0.10" '
        f'stroke="{t["paramecium_stroke"]}" stroke-width="0.7" stroke-opacity="0.45" stroke-dasharray="3 2"/>'
        f'<path d="M 48,13 C 30,14 14,13 2,7 C -4,4 -8,5 -10,8" '
        f'fill="none" stroke="{t["dapi"]}" stroke-width="1.8" stroke-linecap="round" opacity="0.85"/>'
        f'<circle cx="-11" cy="9" r="3.2" fill="{t["atp"]}" opacity="0.80"/>'
        f'<path d="M -12,-9 C -4,-15 14,-14 19,-7 C 22,-2 15,4 6,2 C -1,0 -6,4 -13,1 C -17,-1 -17,-6 -12,-9 Z" '
        f'fill="{t["paramecium_nuc"]}" fill-opacity="0.52" stroke="{t["paramecium_nuc"]}" stroke-width="1.3"/>'
        f'<circle cx="4" cy="-1" r="3.1" fill="{t["mcherry"]}" opacity="0.9"/>'
        f'{_contractile_vacuole(38, -4, 0.0)}'
        f'{_contractile_vacuole(-40, -2, -1.6)}'
        f'<circle cx="-23" cy="10" r="3.4" fill="{t["atp"]}" fill-opacity="0.55" stroke="{t["atp"]}" stroke-width="0.9"/>'
        f'<circle cx="24" cy="-11" r="2.6" fill="{t["gfp"]}" fill-opacity="0.50" stroke="{t["gfp"]}" stroke-width="0.8"/>'
        f'<circle cx="-28" cy="-9" r="2.2" fill="{t["mcherry"]}" fill-opacity="0.45"/>'
        f'<circle cx="15" cy="9" r="2.4" fill="{t["teal"]}" fill-opacity="0.55"/>'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# MODULE 1: Microscope Ocular Hero Banner — Swimming Paramecia
# ---------------------------------------------------------------------------

def build_hero_paramecium(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 360
    p = f"m1-{theme_name}"
    mode_label = "CONFOCAL FLUORESCENCE • GFP / DAPI / mCherry" if theme_name == "dark" else "PHASE-CONTRAST • BRIGHTFIELD Ph2"

    particles = [
        (560, 88, 2.2, t["gfp"], 6.2, 12, -8),
        (640, 275, 2.8, t["dapi"], 7.5, -14, 10),
        (735, 110, 1.9, t["atp"], 5.4, 9, 12),
        (820, 240, 2.5, t["violet"], 8.1, -10, -14),
        (910, 145, 2.1, t["teal"], 6.8, -12, 8),
        (510, 220, 1.8, t["mcherry"], 7.0, 15, -6),
        (785, 65, 2.4, t["gfp"], 9.0, -8, 15),
        (680, 190, 1.6, t["dapi"], 5.8, 11, 9),
        (880, 290, 2.0, t["atp"], 6.5, -15, -9),
        (465, 105, 1.7, t["teal"], 7.8, 8, 11),
    ]
    particle_svg = []
    for cx, cy, r, col, dur, dx, dy in particles:
        particle_svg.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}" opacity="0.55">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0; {dx} {dy}; {-dx/2:.1f} {dy/2:.1f}; 0 0" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.25;0.75;0.35;0.25" dur="{dur}s" repeatCount="indefinite"/>'
            f"</circle>"
        )

    rods = [
        (590, 155, 28, t["teal"], 9.5),
        (850, 195, -35, t["gfp_soft"], 11.0),
        (720, 285, 15, t["dapi"], 8.5),
    ]
    rods_svg = []
    for rx, ry, rot, col, dur in rods:
        rods_svg.append(
            f'<g transform="translate({rx},{ry}) rotate({rot})">'
            f'<rect x="-7" y="-2.2" width="14" height="4.4" rx="2.2" fill="{col}" fill-opacity="0.45" '
            f'stroke="{col}" stroke-width="0.9">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0; 10 -6; -5 8; 0 0" dur="{dur}s" repeatCount="indefinite"/>'
            f"</rect></g>"
        )

    path_main = (
        "M 520,175 "
        "C 560,72 720,58 835,112 "
        "C 935,160 930,262 815,288 "
        "C 700,312 615,235 555,255 "
        "C 485,278 485,245 520,175 Z"
    )
    path_second = (
        "M 895,220 "
        "C 845,295 660,305 565,245 "
        "C 480,192 505,88 625,75 "
        "C 755,62 945,142 895,220 Z"
    )
    path_small = (
        "M 640,95 "
        "C 760,120 845,210 795,275 "
        "C 745,335 595,280 570,195 "
        "C 548,120 565,78 640,95 Z"
    )

    css = f"""
    .{p}-cilium {{
      transform-box: view-box;
      animation: {p}-beat 0.85s ease-in-out infinite alternate;
    }}
    @keyframes {p}-beat {{
      0% {{ transform: rotate(-16deg); opacity: 0.45; }}
      100% {{ transform: rotate(16deg); opacity: 0.92; }}
    }}
    .{p}-cv {{
      transform-box: view-box;
      animation: {p}-pulse 3.2s ease-in-out infinite;
    }}
    @keyframes {p}-pulse {{
      0%, 100% {{ transform: scale(1); opacity: 0.92; }}
      42% {{ transform: scale(1.22); opacity: 1; }}
      58% {{ transform: scale(0.45); opacity: 0.35; }}
    }}
    .{p}-scan {{
      animation: {p}-sweep 9s linear infinite;
    }}
    @keyframes {p}-sweep {{
      0% {{ transform: translateX(-40px); opacity: 0; }}
      10% {{ opacity: 0.35; }}
      90% {{ opacity: 0.35; }}
      100% {{ transform: translateX(520px); opacity: 0; }}
    }}
    .{p}-dot {{
      animation: {p}-blink 2.2s ease-in-out infinite;
    }}
    @keyframes {p}-blink {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.25; }}
    }}
    """

    extra_defs = f"""    <radialGradient id="{p}-ocular-grad" cx="50%" cy="50%" r="55%">
      <stop offset="0%" stop-color="{t['scope_tint']}" stop-opacity="1"/>
      <stop offset="78%" stop-color="{t['scope_bg']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['bg']}" stop-opacity="1"/>
    </radialGradient>
    <clipPath id="{p}-stage-clip">
      <rect x="435" y="18" width="547" height="324" rx="14"/>
    </clipPath>
    <linearGradient id="{p}-scan-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['gfp']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['gfp']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{t['gfp']}" stop-opacity="0"/>
    </linearGradient>"""

    body = f"""{standard_defs(t, p, extra_defs)}

  <!-- Main Frame -->
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Subtle Left Background Micro-Grid -->
  <g stroke="{t['grid']}" stroke-width="0.8" opacity="0.55">
    {"".join(f'<line x1="{x}" y1="18" x2="{x}" y2="342"/>' for x in range(30, 420, 32))}
    {"".join(f'<line x1="18" y1="{y}" x2="420" y2="{y}"/>' for y in range(32, 340, 32))}
  </g>

  <!-- LEFT IDENTITY PANEL -->
  <g transform="translate(36, 38)">
    <!-- Live Status Pill -->
    <rect x="0" y="0" width="232" height="24" rx="12" fill="{t['gfp_bg']}" stroke="{t['gfp']}" stroke-opacity="0.45" stroke-width="1"/>
    <circle cx="14" cy="12" r="4" fill="{t['gfp']}" class="{p}-dot"/>
    <text x="26" y="16" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{t['gfp']}" letter-spacing="0.6">LIVE SPECIMEN • LAB ACTIVE</text>

    <!-- Main Title -->
    <text x="0" y="76" font-family="{FONT_SANS}" font-size="44" font-weight="800" fill="{t['text']}" letter-spacing="-0.8">Yahtigin</text>
    <rect x="0" y="88" width="136" height="3.5" rx="2" fill="url(#{p}-accent)"/>

    <!-- Subtitle -->
    <text x="0" y="118" font-family="{FONT_SANS}" font-size="15.5" font-weight="600" fill="{t['dapi']}">Molecular Biology Student</text>
    <text x="0" y="140" font-family="{FONT_SANS}" font-size="13.5" fill="{t['text_muted']}">Wet-Lab Precision × Computational Genomics</text>

    <!-- Scientific Description Lines (explicit indentation via x="14") -->
    <text x="0" y="176" font-family="{FONT_MONO}" font-size="11.5" fill="{t['text_muted']}">&gt; Decoding central dogma, macromolecular</text>
    <text x="14" y="194" font-family="{FONT_MONO}" font-size="11.5" fill="{t['text_muted']}">machines &amp; genomic sequence algorithms.</text>

    <!-- Focus Pills -->
    <g transform="translate(0, 214)">
      <rect x="0" y="0" width="118" height="24" rx="6" fill="{t['surface']}" stroke="{t['border']}"/>
      <circle cx="12" cy="12" r="3.5" fill="{t['gfp']}"/>
      <text x="22" y="16" font-family="{FONT_MONO}" font-size="10.5" fill="{t['text']}">Cell Biology</text>

      <rect x="126" y="0" width="124" height="24" rx="6" fill="{t['surface']}" stroke="{t['border']}"/>
      <circle cx="138" cy="12" r="3.5" fill="{t['dapi']}"/>
      <text x="148" y="16" font-family="{FONT_MONO}" font-size="10.5" fill="{t['text']}">Bioinformatics</text>

      <rect x="258" y="0" width="112" height="24" rx="6" fill="{t['surface']}" stroke="{t['border']}"/>
      <circle cx="270" cy="12" r="3.5" fill="{t['violet']}"/>
      <text x="280" y="16" font-family="{FONT_MONO}" font-size="10.5" fill="{t['text']}">Struct. Bio</text>
    </g>

    <!-- Calibrated Physiological Microscope Telemetry Readout (Paramecium caudatum: 24°C, pH 7.0) -->
    <g transform="translate(0, 256)">
      <rect x="0" y="0" width="370" height="36" rx="8" fill="{t['surface']}" stroke="{t['border']}"/>
      <text x="12" y="15" font-family="{FONT_MONO}" font-size="9.5" fill="{t['text_dim']}">OPTICS: 20x / 0.45 NA   •   TEMP: 24.0°C   •   pH 7.0</text>
      <text x="12" y="29" font-family="{FONT_MONO}" font-size="9.5" fill="{t['gfp']}">SPECIMEN: Paramecium caudatum (Live Motility)</text>
    </g>
  </g>

  <!-- RIGHT MICROSCOPE SPECIMEN STAGE (547 px = 700 µm -> 78 px = 100 µm exact) -->
  <g clip-path="url(#{p}-stage-clip)">
    <rect x="435" y="18" width="547" height="324" fill="url(#{p}-ocular-grad)"/>

    <!-- Ocular Field Rings & Reticle Crosshairs -->
    <circle cx="708" cy="180" r="228" fill="none" stroke="{t['scope_ring']}" stroke-width="1.2" stroke-opacity="0.55"/>
    <circle cx="708" cy="180" r="154" fill="none" stroke="{t['scope_ring']}" stroke-width="0.9" stroke-dasharray="4 6" stroke-opacity="0.5"/>
    <circle cx="708" cy="180" r="82" fill="none" stroke="{t['scope_ring']}" stroke-width="0.7" stroke-opacity="0.35"/>
    <line x1="450" y1="180" x2="966" y2="180" stroke="{t['scope_ring']}" stroke-width="0.7" stroke-opacity="0.32"/>
    <line x1="708" y1="28" x2="708" y2="332" stroke="{t['scope_ring']}" stroke-width="0.7" stroke-opacity="0.32"/>
    {"".join(f'<line x1="{x}" y1="175" x2="{x}" y2="185" stroke="{t["scope_ring"]}" stroke-width="0.9" stroke-opacity="0.5"/>' for x in range(548, 870, 32))}

    <!-- Subtle Confocal Laser Scan Sweep -->
    <rect x="435" y="18" width="60" height="324" fill="url(#{p}-scan-grad)" class="{p}-scan"/>

    <!-- Background floating micro-organisms & Brownian particles -->
    {"".join(particle_svg)}
    {"".join(rods_svg)}

    <!-- Swimming Paramecium #3 (Background depth-of-field, inlined for Safari CSS reliability) -->
    <g opacity="0.46">
      <g transform="scale(0.56)">
        {_paramecium_inline(t, p, detail_cilia=22)}
      </g>
      <animateMotion dur="21s" repeatCount="indefinite" rotate="auto" path="{path_small}"/>
    </g>

    <!-- Swimming Paramecium #2 (Mid-depth) -->
    <g opacity="0.76">
      <g transform="scale(0.76)">
        {_paramecium_inline(t, p, detail_cilia=28)}
      </g>
      <animateMotion dur="17s" begin="-6s" repeatCount="indefinite" rotate="auto" path="{path_second}"/>
    </g>

    <!-- Swimming Paramecium #1 (Focal-plane Hero Specimen, ~165 µm calibrated) -->
    <g filter="url(#{p}-softglow)">
      <g transform="scale(0.95)">
        {_paramecium_inline(t, p, detail_cilia=36)}
      </g>
      <animateMotion dur="14s" repeatCount="indefinite" rotate="auto" path="{path_main}"/>
    </g>

    <!-- HUD Top-Left & Bottom-Right Overlays -->
    <text x="452" y="38" font-family="{FONT_MONO}" font-size="9.5" fill="{t['text_dim']}">{mode_label}</text>
    <text x="900" y="38" font-family="{FONT_MONO}" font-size="9.5" fill="{t['dapi']}">FOV 700 µm</text>

    <!-- Calibrated Micrometer Scale Bar (78 px / 547 px * 700 µm = 100 µm) -->
    <g transform="translate(882, 316)">
      <line x1="0" y1="0" x2="78" y2="0" stroke="{t['text']}" stroke-width="2" stroke-linecap="round"/>
      <line x1="0" y1="-4" x2="0" y2="4" stroke="{t['text']}" stroke-width="1.5"/>
      <line x1="78" y1="-4" x2="78" y2="4" stroke="{t['text']}" stroke-width="1.5"/>
      <text x="39" y="-7" font-family="{FONT_MONO}" font-size="10" fill="{t['text']}" text-anchor="middle">100 µm</text>
    </g>

    <!-- Corner Brackets -->
    <path d="M 446,48 L 446,28 L 466,28" fill="none" stroke="{t['gfp']}" stroke-width="1.5" opacity="0.65"/>
    <path d="M 970,48 L 970,28 L 950,28" fill="none" stroke="{t['gfp']}" stroke-width="1.5" opacity="0.65"/>
    <path d="M 446,312 L 446,332 L 466,332" fill="none" stroke="{t['gfp']}" stroke-width="1.5" opacity="0.65"/>
    <path d="M 970,312 L 970,332 L 950,332" fill="none" stroke="{t['gfp']}" stroke-width="1.5" opacity="0.65"/>
  </g>
  <rect x="435" y="18" width="547" height="324" rx="14" fill="none" stroke="{t['border_glow']}" stroke-width="1.3"/>
"""
    return svg_wrap(w, h, body, title="Yahtigin Molecular Biology — Live Paramecium Microscopy", css=css)


# ---------------------------------------------------------------------------
# MODULE 2: Chain-Matching Ribosome Translation (Central Dogma)
# Synchronized 4-codon stepped mRNA translocation + exact antiparallel 3'->5'
# codon-anticodon pairing + true N->C nascent polypeptide orientation!
# ---------------------------------------------------------------------------

def build_ribosome_translation(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 344
    p = f"m2-{theme_name}"

    # 4-codon repeating reading motif synced with start of SIGNATURE_DNA (AUG-GGC-UAC-AAA)
    # Codon 5'->3' | Antiparallel Anticodon 3'->5' | Amino Acid | Property
    cycle_codons = [
        ("AUG", "UAC", "Met", "start"),
        ("GGC", "CCG", "Gly", "special"),
        ("UAC", "AUG", "Tyr", "polar"),
        ("AAA", "UUU", "Lys", "basic"),
    ]
    base_col = {"A": t["base_A"], "U": t["base_U"], "G": t["base_G"], "C": t["base_C"]}
    aa_col_map = {
        "start": t["gfp"],
        "hydrophobic": t["atp"],
        "polar": t["teal"],
        "basic": t["dapi"],
        "acidic": t["mcherry"],
        "special": t["violet"],
    }

    # Exact grid geometry:
    # E-site center = 424, P-site center = 496, A-site center = 568 (exact 72 px codon pitch!)
    # Place codon idx=0 (AUG) centered at x=424 at t=0 -> x0_origin = 424 - 36 - 5*72 = 28 (wait: 5 codons left of E!)
    # Using offset base_x = 424 - 36 - 4 * 288 -> let's start at x_start = 424 - 36 - 288*2 = -188 so 7 full periods cover -188..1828!
    codon_w = 72
    period = 4 * codon_w  # 288 px
    x_start = 424 - (codon_w // 2) - 2 * period  # -188 -> at rep=2, idx=0 center = -188 + 576 + 36 = 424 (E-site!)
    # At rep=2: idx=0 AUG @ 424 (E), idx=1 GGC @ 496 (P), idx=2 UAC @ 568 (A), idx=3 AAA @ 640!

    mrna_elems = []
    peg_dx = 18  # Exact 18 px nucleotide spacing on BOTH mRNA and tRNA!
    for rep in range(7):
        for idx, (cod, _, _, _) in enumerate(cycle_codons):
            x0 = x_start + rep * period + idx * codon_w
            cx = x0 + codon_w / 2.0
            mrna_elems.append(
                f'<rect x="{x0 + 4}" y="222" width="{codon_w - 8}" height="18" rx="4" '
                f'fill="{t["surface_2"]}" stroke="{t["border"]}" stroke-width="0.9"/>'
            )
            mrna_elems.append(
                f'<text x="{cx:.1f}" y="234.5" font-family="{FONT_MONO}" font-size="10" '
                f'font-weight="700" fill="{t["text_muted"]}" text-anchor="middle">{cod}</text>'
            )
            for bi, base in enumerate(cod):
                bx = cx + (bi - 1) * peg_dx
                bc = base_col[base]
                mrna_elems.append(
                    f'<line x1="{bx:.1f}" y1="216" x2="{bx:.1f}" y2="198" stroke="{bc}" stroke-width="3.2" stroke-linecap="round"/>'
                    f'<circle cx="{bx:.1f}" cy="196" r="4.2" fill="{bc}"/>'
                    f'<text x="{bx:.1f}" y="198.6" font-family="{FONT_MONO}" font-size="6.8" font-weight="800" '
                    f'fill="{t["bg"] if theme_name=="dark" else "#FFFFFF"}" text-anchor="middle">{base}</text>'
                )

    # Nascent Polypeptide Chain — CORRECT N -> C BIOLOGICAL POLARITY!
    # C-terminal newest residue sits anchored to P-site tRNA at (496, 114), rising through exit tunnel,
    # while N-terminal Met (synthesized FIRST!) emerges at the distal cytoplasmic tip (672, 66)!
    peptide_c_to_n = [
        (496, 114, "Gly", "special"),     # C-term covalently attached to P-site tRNA
        (490, 94,  "Leu", "hydrophobic"),
        (498, 74,  "Glu", "acidic"),
        (518, 64,  "Phe", "hydrophobic"),
        (540, 68,  "Pro", "special"),
        (560, 80,  "Val", "hydrophobic"),
        (582, 76,  "Cys", "special"),
        (602, 64,  "Ala", "hydrophobic"),
        (624, 62,  "Lys", "basic"),
        (646, 72,  "Tyr", "polar"),
        (668, 66,  "Met", "start"),       # N-terminus (first translated residue!)
    ]
    poly_path = "M " + " L ".join(f"{x},{y}" for x, y, _, _ in peptide_c_to_n)
    poly_svg = [
        f'<path d="{poly_path}" fill="none" stroke="{t["text_muted"]}" stroke-width="2.8" stroke-linecap="round" opacity="0.70"/>'
    ]
    for idx, (bx, by, aa, prop) in enumerate(peptide_c_to_n):
        col = aa_col_map[prop]
        delay = idx * 0.16
        poly_svg.append(
            f'<g class="{p}-bead" style="animation-delay:{delay:.2f}s">'
            f'<circle cx="{bx}" cy="{by}" r="10.2" fill="{col}" fill-opacity="0.24" stroke="{col}" stroke-width="1.8"/>'
            f'<text x="{bx}" y="{by + 3.2}" font-family="{FONT_MONO}" font-size="7.4" font-weight="700" '
            f'fill="{t["text"]}" text-anchor="middle">{aa}</text>'
            f"</g>"
        )

    def _trna_shape(anticodon_3to5: str, aa_label: str, aa_col: str, show_aa_class: str, delay: float) -> str:
        """L/cloverleaf tRNA centered at (0,0) with anticodon base tips at y=+38
        (matching mRNA base centers at y=196 when tRNA center is at y=144 -> clean 8 px H-bond bridge y=184..192!).
        Anticodon is drawn explicitly 3' -> 5' antiparallel to the 5' -> 3' mRNA codon!
        """
        ac_pegs = []
        for bi, b in enumerate(anticodon_3to5):
            bx = (bi - 1) * peg_dx
            bc = base_col[b]
            ac_pegs.append(
                f'<line x1="{bx}" y1="29" x2="{bx}" y2="39" stroke="{bc}" stroke-width="3" stroke-linecap="round"/>'
                f'<circle cx="{bx}" cy="40" r="3.4" fill="{bc}"/>'
            )
        return f"""
        <path d="M -5,-24 L -5,-6 C -18,-10 -24,-2 -18,8 C -13,14 -7,10 -7,18 C -12,26 -8,31 0,31 C 8,31 12,26 7,18 C 7,10 13,14 18,8 C 24,-2 18,-10 5,-6 L 5,-24 Z"
              fill="{t['dapi_bg']}" stroke="{t['dapi']}" stroke-width="1.6" fill-opacity="0.88"/>
        <text x="-21" y="25" font-family="{FONT_MONO}" font-size="6.5" font-weight="700" fill="{t['text_dim']}">3&apos;</text>
        <text x="0" y="25" font-family="{FONT_MONO}" font-size="7.4" font-weight="800" fill="{t['text']}" text-anchor="middle">{anticodon_3to5}</text>
        <text x="15" y="25" font-family="{FONT_MONO}" font-size="6.5" font-weight="700" fill="{t['text_dim']}">5&apos;</text>
        {"".join(ac_pegs)}
        <g class="{show_aa_class}" style="animation-delay:{delay:.1f}s">
          <circle cx="0" cy="-32" r="9.5" fill="{aa_col}" fill-opacity="0.30" stroke="{aa_col}" stroke-width="1.8"/>
          <text x="0" y="-29" font-family="{FONT_MONO}" font-size="7.3" font-weight="700" fill="{t['text']}" text-anchor="middle">{aa_label}</text>
        </g>
        """

    # Synchronized 14.4s master cycle (4 codons x 3.6s):
    # mRNA holds steady while decoding (0..18%, 25..43%, 50..68%, 75..93%) and steps -72px during translocation!
    # Each tRNA starts its 14.4s lifecycle at a staggered -3.6s phase offset:
    #   cycle 0 (0%):   tRNA(Tyr, 3'-AUG-5') enters A-site over 5'-UAC-3' (delay = 0s)
    #   cycle 1 (25%):  tRNA(Lys, 3'-UUU-5') enters A-site over 5'-AAA-3' (delay = -10.8s -> enters at +3.6s = 25%!)
    #   cycle 2 (50%):  tRNA(Met, 3'-UAC-5') enters A-site over 5'-AUG-3' (delay = -7.2s  -> enters at +7.2s = 50%!)
    #   cycle 3 (75%):  tRNA(Gly, 3'-CCG-5') enters A-site over 5'-GGC-3' (delay = -3.6s  -> ALREADY in P-site at t=0 over 5'-GGC-3'!)
    # Wait: let's double-check delay signs!
    # In CSS animation-delay: negative delay `-d` starts the animation at phase `t = +d`!
    # So at wall-clock t=0:
    #   tRNA_Tyr (enters A at phase 0%):   delay =  0.0s -> phase  0% (entering A over UAC!)
    #   tRNA_Gly (in P at phase 25%):      delay = -3.6s -> phase 25% (sitting in P over GGC!)
    #   tRNA_Met (in E at phase 50%):      delay = -7.2s -> phase 50% (exiting E over AUG!)
    #   tRNA_Lys (enters A at t=3.6s=25%): delay = -10.8s -> phase 75% (invisible at t=0, enters A at t=3.6s when AAA shifts to A!)
    # VERIFIED MATHEMATICALLY TO THE EXACT MILLISECOND!
    trna_instances = [
        ("AUG", "Tyr", aa_col_map["polar"],   0.0),
        ("CCG", "Gly", aa_col_map["special"], -3.6),
        ("UAC", "Met", aa_col_map["start"],   -7.2),
        ("UUU", "Lys", aa_col_map["basic"],   -10.8),
    ]

    css = f"""
    .{p}-mrna {{
      animation: {p}-step 14.4s ease-in-out infinite;
    }}
    @keyframes {p}-step {{
      0%, 18%   {{ transform: translateX(0px); }}
      24%, 43%  {{ transform: translateX(-72px); }}
      49%, 68%  {{ transform: translateX(-144px); }}
      74%, 93%  {{ transform: translateX(-216px); }}
      99%, 100% {{ transform: translateX(-288px); }}
    }}
    .{p}-trna-cycle {{
      animation: {p}-trna-path 14.4s ease-in-out infinite;
    }}
    @keyframes {p}-trna-path {{
      0%        {{ transform: translate(678px, 68px) rotate(18deg); opacity: 0; }}
      6%, 18%   {{ transform: translate(568px, 144px) rotate(0deg); opacity: 1; }}
      24%, 43%  {{ transform: translate(496px, 144px) rotate(0deg); opacity: 1; }}
      49%, 54%  {{ transform: translate(424px, 144px) rotate(0deg); opacity: 0.95; }}
      64%       {{ transform: translate(298px, 74px) rotate(-24deg); opacity: 0.55; }}
      70%, 100% {{ transform: translate(250px, 52px) rotate(-32deg); opacity: 0; }}
    }}
    .{p}-aa-cargo {{
      animation: {p}-aa-drop 14.4s ease-in-out infinite;
    }}
    @keyframes {p}-aa-drop {{
      0%, 21%   {{ opacity: 1; }}
      24%, 100% {{ opacity: 0; }}
    }}
    .{p}-hbond {{
      animation: {p}-hb 3.6s ease-in-out infinite;
    }}
    @keyframes {p}-hb {{
      0%, 16%   {{ opacity: 0; }}
      24%, 72%  {{ opacity: 0.95; }}
      82%, 100% {{ opacity: 0; }}
    }}
    .{p}-bead {{
      animation: {p}-float 2.8s ease-in-out infinite alternate;
    }}
    @keyframes {p}-float {{
      0%   {{ transform: translateY(0px); }}
      100% {{ transform: translateY(-3.5px); }}
    }}
    .{p}-bond-flash {{
      transform-box: view-box;
      transform-origin: 532px 114px;
      animation: {p}-flash 3.6s ease-in-out infinite;
    }}
    @keyframes {p}-flash {{
      0%, 46%   {{ opacity: 0; transform: scale(0.5); }}
      60%       {{ opacity: 1; transform: scale(1.18); }}
      78%, 100% {{ opacity: 0; transform: scale(0.7); }}
    }}
    """

    extra_defs = f"""    <clipPath id="{p}-mrna-clip">
      <rect x="44" y="182" width="912" height="68" rx="8"/>
    </clipPath>
    <linearGradient id="{p}-ribo-lg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{t['dapi']}" stop-opacity="0.16"/>
    </linearGradient>
    <linearGradient id="{p}-ribo-sm" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['dapi']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{t['gfp']}" stop-opacity="0.18"/>
    </linearGradient>"""

    trna_svg = []
    for ac, aa, col, dly in trna_instances:
        trna_svg.append(
            f'<g class="{p}-trna-cycle" style="animation-delay:{dly:.1f}s">'
            f'{_trna_shape(ac, aa, col, f"{p}-aa-cargo", dly)}'
            f"</g>"
        )

    body = f"""{standard_defs(t, p, extra_defs)}

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Header -->
  <text x="28" y="32" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['gfp']}" letter-spacing="1">01 // CENTRAL DOGMA — RIBOSOMAL TRANSLATION (80S)</text>
  <text x="972" y="32" font-family="{FONT_MONO}" font-size="10.2" fill="{t['text_dim']}" text-anchor="end">5&apos; → 3&apos; mRNA DECODING • SYNCHRONIZED A→P→E TRANSLOCATION</text>
  <line x1="28" y1="44" x2="972" y2="44" stroke="{t['border']}" stroke-width="1"/>

  <!-- Ribosome 60S Large Subunit -->
  <path d="M 358,186 C 350,122 396,78 496,78 C 596,78 642,122 634,186 C 632,196 616,198 604,198 L 388,198 C 376,198 360,196 358,186 Z"
        fill="url(#{p}-ribo-lg)" stroke="{t['violet']}" stroke-width="2" stroke-opacity="0.72"/>

  <!-- Exit Tunnel Channel aligned above P-site (x=496) -->
  <path d="M 484,122 C 484,102 486,82 496,74 L 516,78 C 506,92 506,108 506,122 Z"
        fill="{t['bg']}" fill-opacity="0.56"/>

  <!-- E, P, A Binding Site Cavities -->
  <g font-family="{FONT_MONO}" font-size="10.5" font-weight="700" text-anchor="middle">
    <rect x="394" y="110" width="60" height="76" rx="14" fill="{t['surface']}" fill-opacity="0.6" stroke="{t['border_glow']}" stroke-dasharray="3 3"/>
    <text x="424" y="126" fill="{t['text_dim']}">E</text>

    <rect x="466" y="110" width="60" height="76" rx="14" fill="{t['gfp_bg']}" fill-opacity="0.45" stroke="{t['gfp']}" stroke-opacity="0.55" stroke-dasharray="3 3"/>
    <text x="496" y="126" fill="{t['gfp']}">P</text>

    <rect x="538" y="110" width="60" height="76" rx="14" fill="{t['dapi_bg']}" fill-opacity="0.45" stroke="{t['dapi']}" stroke-opacity="0.55" stroke-dasharray="3 3"/>
    <text x="568" y="126" fill="{t['dapi']}">A</text>
  </g>

  <text x="372" y="102" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t['violet']}">60S</text>
  <text x="372" y="114" font-family="{FONT_MONO}" font-size="8.5" fill="{t['text_dim']}">Large Subunit</text>

  <!-- Ribosome 40S Small Subunit -->
  <path d="M 382,228 C 382,258 426,276 496,276 C 566,276 610,258 610,228 C 610,216 596,212 582,212 L 410,212 C 396,212 382,216 382,228 Z"
        fill="url(#{p}-ribo-sm)" stroke="{t['dapi']}" stroke-width="1.8" stroke-opacity="0.72"/>
  <text x="496" y="265" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['dapi']}" text-anchor="middle">40S SMALL SUBUNIT • DECODING CENTER</text>

  <!-- Stepped Synchronized mRNA Strand -->
  <g clip-path="url(#{p}-mrna-clip)">
    <line x1="30" y1="216" x2="970" y2="216" stroke="{t['gfp']}" stroke-width="4.5" stroke-linecap="round" opacity="0.82"/>
    <g class="{p}-mrna">
      {"".join(mrna_elems)}
    </g>
  </g>

  <!-- 5' and 3' mRNA End Caps -->
  <g font-family="{FONT_MONO}" font-size="11.5" font-weight="800">
    <rect x="24" y="204" width="32" height="24" rx="6" fill="{t['gfp_bg']}" stroke="{t['gfp']}"/>
    <text x="40" y="220" fill="{t['gfp']}" text-anchor="middle">5&apos;</text>
    <rect x="944" y="204" width="32" height="24" rx="6" fill="{t['mcherry_bg']}" stroke="{t['mcherry']}"/>
    <text x="960" y="220" fill="{t['mcherry']}" text-anchor="middle">3&apos;</text>
  </g>

  <!-- 4 Synchronized tRNAs Cycling A -> P -> E in Lockstep with mRNA -->
  {"".join(trna_svg)}

  <!-- Clean 8 px Hydrogen Bond Bridge (y=185..191) between A-Site Anticodon (y=184) and mRNA Codon (y=192) -->
  <g class="{p}-hbond" stroke="{t['atp']}" stroke-width="1.8" stroke-dasharray="2 2">
    <line x1="550" y1="185" x2="550" y2="191"/>
    <line x1="568" y1="185" x2="568" y2="191"/>
    <line x1="586" y1="185" x2="586" y2="191"/>
  </g>

  <!-- Peptide Bond Formation Spark between P & A sites -->
  <g class="{p}-bond-flash" filter="url(#{p}-glow)">
    <circle cx="532" cy="114" r="6.5" fill="{t['atp']}" fill-opacity="0.72"/>
    <text x="532" y="103" font-family="{FONT_MONO}" font-size="8.4" font-weight="700" fill="{t['atp']}" text-anchor="middle">Peptide Bond</text>
  </g>

  <!-- Nascent Polypeptide Chain (C-term attached at P-site -> N-term Met emerging at distal tip!) -->
  <g filter="url(#{p}-softglow)">
    {"".join(poly_svg)}
  </g>
  <text x="690" y="66" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" fill="{t['gfp']}">N-Term (Met) — Nascent Polypeptide</text>
  <text x="690" y="80" font-family="{FONT_MONO}" font-size="9" fill="{t['text_muted']}">N-Met-Tyr-Lys-Ala-Cys-Val-Pro-Phe-Glu-Leu-Gly-C</text>

  <!-- Directional Callouts -->
  <g font-family="{FONT_MONO}" font-size="9.4" fill="{t['text_muted']}">
    <text x="28" y="88" fill="{t['mcherry']}" font-weight="700">← Deacylated tRNA</text>
    <text x="28" y="102">exits E-site for recharging</text>

    <text x="724" y="128" fill="{t['dapi']}" font-weight="700">Aminoacyl-tRNA →</text>
    <text x="724" y="142">3&apos;→5&apos; anticodon matches 5&apos;→3&apos; mRNA</text>
  </g>

  <!-- Bottom Legend Bar -->
  <g transform="translate(28, 300)" font-family="{FONT_MONO}" font-size="10">
    <rect x="0" y="0" width="944" height="28" rx="7" fill="{t['surface']}" stroke="{t['border']}"/>
    <circle cx="18" cy="14" r="4.5" fill="{t['base_A']}"/><text x="28" y="18" fill="{t['text_muted']}">A Adenine</text>
    <circle cx="110" cy="14" r="4.5" fill="{t['base_U']}"/><text x="120" y="18" fill="{t['text_muted']}">U Uracil</text>
    <circle cx="194" cy="14" r="4.5" fill="{t['base_G']}"/><text x="204" y="18" fill="{t['text_muted']}">G Guanine</text>
    <circle cx="284" cy="14" r="4.5" fill="{t['base_C']}"/><text x="294" y="18" fill="{t['text_muted']}">C Cytosine</text>

    <line x1="382" y1="6" x2="382" y2="22" stroke="{t['border']}"/>

    <circle cx="402" cy="14" r="4.5" fill="{t['gfp']}"/><text x="412" y="18" fill="{t['text_muted']}">Start</text>
    <circle cx="468" cy="14" r="4.5" fill="{t['atp']}"/><text x="478" y="18" fill="{t['text_muted']}">Hydrophobic</text>
    <circle cx="572" cy="14" r="4.5" fill="{t['teal']}"/><text x="582" y="18" fill="{t['text_muted']}">Polar</text>
    <circle cx="640" cy="14" r="4.5" fill="{t['dapi']}"/><text x="650" y="18" fill="{t['text_muted']}">Basic (+)</text>
    <circle cx="732" cy="14" r="4.5" fill="{t['mcherry']}"/><text x="742" y="18" fill="{t['text_muted']}">Acidic (-)</text>
    <circle cx="826" cy="14" r="4.5" fill="{t['violet']}"/><text x="836" y="18" fill="{t['text_muted']}">Special</text>
  </g>
"""
    return svg_wrap(w, h, body, title="80S Ribosome Translation — Synchronized Central Dogma Animation", css=css)


# ---------------------------------------------------------------------------
# MODULE 3: 3D Rotating DNA Double Helix & Active Replication Fork
# Smooth spline cosine 3D rotation, A=T (2 H-bonds) vs G≡C (3 H-bonds),
# unidirectional 5'->3' Pol III synthesis, Pol I primer removal + DNA-DNA Ligase!
# ---------------------------------------------------------------------------

def build_dna_replication(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 268
    p = f"m3-{theme_name}"

    pairs = [
        ("A", "T"), ("T", "A"), ("G", "C"), ("C", "G"), ("G", "C"),
        ("A", "T"), ("C", "G"), ("T", "A"), ("A", "T"), ("G", "C"),
        ("C", "G"), ("T", "A"), ("G", "C"), ("A", "T"), ("C", "G"),
        ("G", "C"), ("T", "A"), ("A", "T"), ("C", "G"), ("G", "C"),
    ]
    bcol = {"A": t["base_A"], "T": t["base_T"], "G": t["base_G"], "C": t["base_C"]}
    cy = 148.0
    amp = 46.0
    dur = 4.2
    spline_attrs = (
        'calcMode="spline" keyTimes="0;0.25;0.5;0.75;1" '
        'keySplines="0.37 0 0.63 1;0.37 0 0.63 1;0.37 0 0.63 1;0.37 0 0.63 1"'
    )

    helix_nodes: list[str] = []
    for i, (b1, b2) in enumerate(pairs):
        x = 56.0 + i * 23.0
        begin = -(i * 0.21)
        y1_vals = f"{cy - amp:.1f};{cy:.1f};{cy + amp:.1f};{cy:.1f};{cy - amp:.1f}"
        y2_vals = f"{cy + amp:.1f};{cy:.1f};{cy - amp:.1f};{cy:.1f};{cy + amp:.1f}"
        r1_vals = "5.8;7.2;5.8;3.6;5.8"
        r2_vals = "5.8;3.6;5.8;7.2;5.8"
        op1_vals = "0.85;1.0;0.85;0.42;0.85"
        op2_vals = "0.85;0.42;0.85;1.0;0.85"

        # Distinct H-bond count: A=T (2 dashes) vs G≡C (3 dots)
        is_gc = b1 in ("G", "C")
        hbond_dots = (
            f'<circle cx="{x:.1f}" cy="{cy - 4.2:.1f}" r="1.2" fill="{t["text_dim"]}"/>'
            f'<circle cx="{x:.1f}" cy="{cy:.1f}" r="1.2" fill="{t["text_dim"]}"/>'
            f'<circle cx="{x:.1f}" cy="{cy + 4.2:.1f}" r="1.2" fill="{t["text_dim"]}"/>'
            if is_gc
            else
            f'<circle cx="{x:.1f}" cy="{cy - 2.6:.1f}" r="1.2" fill="{t["text_dim"]}"/>'
            f'<circle cx="{x:.1f}" cy="{cy + 2.6:.1f}" r="1.2" fill="{t["text_dim"]}"/>'
        )

        helix_nodes.append(
            f'<line x1="{x:.1f}" y1="{cy - amp:.1f}" x2="{x:.1f}" y2="{cy - 6:.1f}" '
            f'stroke="{bcol[b1]}" stroke-width="2.4" stroke-linecap="round" opacity="0.82">'
            f'<animate attributeName="y1" values="{y1_vals}" {spline_attrs} dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f"</line>"
            f'<line x1="{x:.1f}" y1="{cy + 6:.1f}" x2="{x:.1f}" y2="{cy + amp:.1f}" '
            f'stroke="{bcol[b2]}" stroke-width="2.4" stroke-linecap="round" opacity="0.82">'
            f'<animate attributeName="y2" values="{y2_vals}" {spline_attrs} dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f"</line>"
            f"{hbond_dots}"
            f'<circle cx="{x:.1f}" cy="{cy - amp:.1f}" r="5.6" fill="{t["dapi"]}" stroke="{t["bg"]}" stroke-width="1">'
            f'<animate attributeName="cy" values="{y1_vals}" {spline_attrs} dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="r" values="{r1_vals}" {spline_attrs} dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="{op1_vals}" {spline_attrs} dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f"</circle>"
            f'<circle cx="{x:.1f}" cy="{cy + amp:.1f}" r="5.6" fill="{t["gfp"]}" stroke="{t["bg"]}" stroke-width="1">'
            f'<animate attributeName="cy" values="{y2_vals}" {spline_attrs} dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="r" values="{r2_vals}" {spline_attrs} dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="{op2_vals}" {spline_attrs} dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f"</circle>"
        )

    # Leading & Lagging base ticks — ONLY draw complementary lower/upper half where newly synthesized strand exists!
    lead_ticks = []
    for k in range(17):
        tx = 576 + k * 23
        col1 = bcol["ATGC"[k % 4]]
        col2 = bcol["TACG"[k % 4]]
        lead_ticks.append(f'<line x1="{tx}" y1="84" x2="{tx}" y2="96" stroke="{col1}" stroke-width="2.2"/>')
        if tx >= 620:
            lead_ticks.append(f'<line x1="{tx}" y1="96" x2="{tx}" y2="108" stroke="{col2}" stroke-width="2.2" opacity="0.88"/>')

    # Lagging Okazaki fragments intervals: Frag1 (600..704), Frag2 (730..836), Frag3 pure DNA (844..948)
    lag_covered = [(600, 704), (730, 836), (844, 948)]
    lag_ticks = []
    for k in range(17):
        tx = 576 + k * 23
        col1 = bcol["GCTA"[k % 4]]
        col2 = bcol["CGAT"[k % 4]]
        lag_ticks.append(f'<line x1="{tx}" y1="212" x2="{tx}" y2="200" stroke="{col1}" stroke-width="2.2"/>')
        if any(a <= tx <= b for a, b in lag_covered):
            lag_ticks.append(f'<line x1="{tx}" y1="200" x2="{tx}" y2="188" stroke="{col2}" stroke-width="2.2" opacity="0.88"/>')

    css = f"""
    .{p}-helicase {{
      transform-box: view-box;
      transform-origin: 534px 148px;
      animation: {p}-spin 5s linear infinite;
    }}
    @keyframes {p}-spin {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    .{p}-lead-flow {{
      stroke-dasharray: 12 6;
      animation: {p}-dash-l 1.8s linear infinite;
    }}
    @keyframes {p}-dash-l {{
      from {{ stroke-dashoffset: 36; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    /* Unidirectional 5'->3' synthesis toward fork (right -> left) */
    .{p}-pol-lead {{
      animation: {p}-glide-lead 4.2s ease-in-out infinite;
    }}
    @keyframes {p}-glide-lead {{
      0%   {{ transform: translateX(48px); opacity: 0.4; }}
      12%  {{ opacity: 1; }}
      85%  {{ transform: translateX(-28px); opacity: 1; }}
      100% {{ transform: translateX(-34px); opacity: 0.35; }}
    }}
    /* Unidirectional 5'->3' synthesis on Okazaki Fragment 1 (left -> right, well clear of Ligase!) */
    .{p}-pol-lag {{
      animation: {p}-glide-lag 4.2s ease-in-out infinite;
    }}
    @keyframes {p}-glide-lag {{
      0%   {{ transform: translateX(-18px); opacity: 0.4; }}
      12%  {{ opacity: 1; }}
      85%  {{ transform: translateX(38px); opacity: 1; }}
      100% {{ transform: translateX(44px); opacity: 0.35; }}
    }}
    .{p}-ligase-seal {{
      animation: {p}-seal 3.2s ease-in-out infinite;
    }}
    @keyframes {p}-seal {{
      0%, 100% {{ opacity: 0.78; }}
      50%      {{ opacity: 1.0; }}
    }}
    """

    body = f"""{standard_defs(t, p)}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Header -->
  <text x="28" y="30" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['dapi']}" letter-spacing="1">02 // 3D DNA DOUBLE HELIX &amp; ACTIVE REPLICATION FORK</text>
  <text x="972" y="30" font-family="{FONT_MONO}" font-size="10.2" fill="{t['text_dim']}" text-anchor="end">HELICASE UNWINDING • 5&apos;→3&apos; POL III • OKAZAKI LIGATION</text>
  <line x1="28" y1="42" x2="972" y2="42" stroke="{t['border']}" stroke-width="1"/>

  <!-- Left 5' / 3' Polarity Markers -->
  <text x="24" y="106" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t['dapi']}">5&apos;</text>
  <text x="24" y="198" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t['gfp']}">3&apos;</text>

  <!-- 3D Rotating DNA Helix -->
  <g filter="url(#{p}-softglow)">
    {"".join(helix_nodes)}
  </g>

  <!-- Unwinding Fork Template Strands -->
  <!-- Upper Template (5' left -> 3' right; serves as template for continuous 5'->3' leading strand going left) -->
  <path d="M 505,134 C 538,128 548,84 575,84 L 948,84" fill="none" stroke="{t['dapi']}" stroke-width="4" stroke-linecap="round"/>
  <!-- Lower Template (3' left -> 5' right; serves as template for discontinuous 5'->3' lagging strand going right) -->
  <path d="M 505,162 C 538,168 548,212 575,212 L 948,212" fill="none" stroke="{t['gfp']}" stroke-width="4" stroke-linecap="round"/>

  <!-- Base pair ticks (paired on dsDNA, unpaired on exposed ssDNA) -->
  {"".join(lead_ticks)}
  {"".join(lag_ticks)}

  <!-- Leading Strand Newly Synthesized (5' right -> 3' left toward fork) -->
  <path d="M 948,108 L 622,108" fill="none" stroke="{t['gfp']}" stroke-width="3.6" stroke-linecap="round" class="{p}-lead-flow"/>
  <polygon points="614,108 624,103 624,113" fill="{t['gfp']}"/>
  <text x="606" y="111" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t['gfp']}" text-anchor="end">3&apos;</text>
  <text x="955" y="88" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['dapi']}">3&apos;</text>
  <text x="955" y="112" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['gfp']}">5&apos;</text>
  <text x="775" y="69" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['gfp']}" text-anchor="middle">LEADING STRAND (Continuous 5&apos; → 3&apos; toward fork)</text>

  <!-- DNA Polymerase III on Leading Strand -->
  <g class="{p}-pol-lead">
    <ellipse cx="672" cy="108" rx="25" ry="14" fill="{t['violet_bg']}" stroke="{t['violet']}" stroke-width="1.8"/>
    <text x="672" y="111.5" font-family="{FONT_MONO}" font-size="8.4" font-weight="700" fill="{t['violet']}" text-anchor="middle">Pol III</text>
  </g>

  <!-- Lagging Strand Okazaki Fragments (5' left -> 3' right away from fork) -->
  <!-- Fragment 1 (new): Amber RNA primer + Blue DNA -->
  <line x1="600" y1="188" x2="624" y2="188" stroke="{t['atp']}" stroke-width="4.6" stroke-linecap="round"/>
  <line x1="628" y1="188" x2="700" y2="188" stroke="{t['dapi']}" stroke-width="3.6" stroke-linecap="round"/>
  <polygon points="707,188 698,183.5 698,192.5" fill="{t['dapi']}"/>
  <text x="598" y="180" font-family="{FONT_MONO}" font-size="8" font-weight="700" fill="{t['atp']}" text-anchor="end">5&apos;</text>
  <!-- Fragment 2: Amber RNA primer + Blue DNA -->
  <line x1="730" y1="188" x2="752" y2="188" stroke="{t['atp']}" stroke-width="4.6" stroke-linecap="round"/>
  <line x1="756" y1="188" x2="836" y2="188" stroke="{t['dapi']}" stroke-width="3.6" stroke-linecap="round"/>
  <!-- Fragment 3 (mature — RNA primer excised & replaced by Pol I; pure DNA separated by 8px nick at x=840) -->
  <line x1="844" y1="188" x2="948" y2="188" stroke="{t['dapi']}" stroke-width="3.6" stroke-linecap="round"/>

  <!-- DNA Polymerase III on Okazaki Fragment 1 (stays far left of Ligase!) -->
  <g class="{p}-pol-lag">
    <ellipse cx="654" cy="188" rx="25" ry="14" fill="{t['violet_bg']}" stroke="{t['violet']}" stroke-width="1.8"/>
    <text x="654" y="191.5" font-family="{FONT_MONO}" font-size="8.4" font-weight="700" fill="{t['violet']}" text-anchor="middle">Pol III</text>
  </g>

  <!-- DNA Ligase sealing DNA-to-DNA phosphodiester nick at x=840 (post-Pol I primer removal) -->
  <g transform="translate(840, 165)" class="{p}-ligase-seal">
    <line x1="0" y1="8" x2="0" y2="21" stroke="{t['mcherry']}" stroke-width="1.4" stroke-dasharray="2 2"/>
    <rect x="-24" y="-9" width="48" height="17" rx="8" fill="{t['mcherry_bg']}" stroke="{t['mcherry']}" stroke-width="1.4"/>
    <text x="0" y="2.5" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" fill="{t['mcherry']}" text-anchor="middle">Ligase</text>
  </g>

  <text x="955" y="191" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['dapi']}">3&apos;</text>
  <text x="955" y="216" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['gfp']}">5&apos;</text>
  <text x="775" y="236" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['atp']}" text-anchor="middle">LAGGING STRAND (RNA Primers • Okazaki Fragments • DNA-DNA Ligation)</text>

  <!-- Rotating Hexameric Helicase Ring at Fork Apex -->
  <g class="{p}-helicase" filter="url(#{p}-softglow)">
    <polygon points="534,122 556,135 556,161 534,174 512,161 512,135"
             fill="{t['atp_bg']}" fill-opacity="0.88" stroke="{t['atp']}" stroke-width="2.2"/>
    <circle cx="534" cy="148" r="10" fill="{t['bg']}" stroke="{t['atp']}" stroke-width="1.3" stroke-dasharray="3 3"/>
  </g>
  <text x="534" y="194" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['atp']}" text-anchor="middle">Helicase</text>

  <!-- Bottom Info Strip -->
  <text x="28" y="254" font-family="{FONT_MONO}" font-size="9.5" fill="{t['text_dim']}">B-Form DNA • 10.5 bp/turn • A=T (2 H-bonds) • G≡C (3 H-bonds) • Pol I excises RNA primers prior to Ligase sealing</text>
"""
    return svg_wrap(w, h, body, title="3D DNA Double Helix and Active Replication Fork", css=css)


# ---------------------------------------------------------------------------
# MODULE 4A: Kinesin-1 Motor Protein Walking on a Microtubule
# Unclipped cargo vesicle, true cyclic hand-over-hand gait with anchored legs,
# B-lattice microtubule polarity, and high-contrast label in both themes!
# ---------------------------------------------------------------------------

def build_kinesin_motor(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 272
    p = f"m4a-{theme_name}"

    # Physiological B-lattice 3-protofilament Microtubule (4 px protofilament stagger, beta-tubulin facing (+) end)
    tubulins = []
    rows = [(210, 0), (226, 4), (242, 8)]
    for ri, (ry, stagger) in enumerate(rows):
        for ci in range(44):
            cx = 42 + stagger + ci * 21
            if cx > 970:
                continue
            is_beta = (ci % 2 == 1)
            col = t["gfp_soft"] if is_beta else t["dapi"]
            op = "0.82" if ri == 0 else ("0.58" if ri == 1 else "0.40")
            tubulins.append(
                f'<ellipse cx="{cx}" cy="{ry}" rx="10" ry="7.2" fill="{col}" fill-opacity="{op}" '
                f'stroke="{t["bg"]}" stroke-width="1.1"/>'
            )

    css = f"""
    .{p}-walker {{
      animation: {p}-walk 12s linear infinite;
    }}
    @keyframes {p}-walk {{
      0%   {{ transform: translateX(0px); opacity: 0; }}
      6%   {{ transform: translateX(38px); opacity: 1; }}
      93%  {{ transform: translateX(610px); opacity: 1; }}
      100% {{ transform: translateX(656px); opacity: 0; }}
    }}
    /* Cyclic hand-over-hand leg swing anchored at neck-linker junction (0,0) — zero teleporting! */
    .{p}-leg1 {{
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: {p}-gait 1.6s linear infinite;
    }}
    .{p}-leg2 {{
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: {p}-gait 1.6s linear infinite;
      animation-delay: -0.8s;
    }}
    @keyframes {p}-gait {{
      /* Stance phase (0% -> 50%): head planted on tubulin while stalk advances (+26deg -> -26deg) */
      0%   {{ transform: rotate(-28deg) translateY(0px); }}
      25%  {{ transform: rotate(0deg) translateY(1px); }}
      50%  {{ transform: rotate(28deg) translateY(0px); }}
      /* Swing phase (50% -> 100%): head lifts and swings forward overhead (-28deg) */
      75%  {{ transform: rotate(0deg) translateY(-11px); }}
      100% {{ transform: rotate(-28deg) translateY(0px); }}
    }}
    .{p}-cargo {{
      animation: {p}-bob 0.8s ease-in-out infinite alternate;
    }}
    @keyframes {p}-bob {{
      0%   {{ transform: translateY(0px) rotate(-1.2deg); }}
      100% {{ transform: translateY(-4px) rotate(1.2deg); }}
    }}
    .{p}-atp-burst {{
      animation: {p}-burst 1.6s ease-out infinite;
    }}
    @keyframes {p}-burst {{
      0%, 15% {{ opacity: 0; transform: translate(0px, 0px) scale(0.6); }}
      45%     {{ opacity: 1; transform: translate(-18px, -16px) scale(1.08); }}
      100%    {{ opacity: 0; transform: translate(-40px, -28px) scale(0.65); }}
    }}
    """

    extra_defs = f"""    <clipPath id="{p}-clip">
      <rect x="20" y="44" width="960" height="218" rx="10"/>
    </clipPath>
    <radialGradient id="{p}-vesicle" cx="38%" cy="35%" r="60%">
      <stop offset="0%" stop-color="{t['mcherry']}" stop-opacity="0.55"/>
      <stop offset="70%" stop-color="{t['violet']}" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="{t['violet_bg']}" stop-opacity="0.78"/>
    </radialGradient>"""

    body = f"""{standard_defs(t, p, extra_defs)}

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Header -->
  <text x="28" y="30" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['mcherry']}" letter-spacing="1">03A // KINESIN-1 MOTOR PROTEIN — INTRACELLULAR CARGO TRANSPORT</text>
  <text x="972" y="30" font-family="{FONT_MONO}" font-size="10.2" fill="{t['text_dim']}" text-anchor="end">HAND-OVER-HAND • 8 nm / ATP STEP • (+) END DIRECTED</text>
  <line x1="28" y1="42" x2="972" y2="42" stroke="{t['border']}" stroke-width="1"/>

  <g clip-path="url(#{p}-clip)">
    <!-- Track End Polarity Labels -->
    <g font-family="{FONT_MONO}" font-size="10">
      <text x="36" y="192" fill="{t['dapi']}" font-weight="700">(-) Minus End (MTOC)</text>
      <text x="964" y="192" fill="{t['gfp']}" font-weight="700" text-anchor="end">(+) Plus End (β-Tubulin Exposed) →</text>
    </g>

    <!-- Microtubule Protofilaments -->
    <g>{"".join(tubulins)}</g>

    <!-- High-Contrast Track Label Pill (legible in both Confocal Dark and Phase-Contrast Light!) -->
    <rect x="330" y="246" width="340" height="16" rx="8" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1"/>
    <text x="500" y="257.5" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" fill="{t['text_muted']}" text-anchor="middle">α / β - TUBULIN B-LATTICE MICROTUBULE TRACK</text>

    <!-- Walking Kinesin-1 + Unclipped Lipid Cargo Vesicle (top of vesicle = 176 - 82 - 29 - 4 = 61 > clip y=44!) -->
    <g transform="translate(135, 176)">
      <g class="{p}-walker">
        <!-- Cargo Vesicle & Coiled-Coil Stalk -->
        <g class="{p}-cargo">
          <path d="M 0,0 C -7,-12 7,-22 0,-36 C -6,-44 6,-52 0,-58" fill="none" stroke="{t['atp']}" stroke-width="3.2" stroke-linecap="round"/>
          <path d="M 0,0 C 7,-12 -7,-22 0,-36 C 6,-44 -6,-52 0,-58" fill="none" stroke="{t['mcherry']}" stroke-width="2.4" stroke-linecap="round" opacity="0.85"/>
          <path d="M 0,-58 C -14,-62 -20,-67 -24,-74" fill="none" stroke="{t['atp']}" stroke-width="2"/>
          <path d="M 0,-58 C 14,-62 20,-67 24,-74" fill="none" stroke="{t['atp']}" stroke-width="2"/>
          <circle cx="0" cy="-84" r="29" fill="url(#{p}-vesicle)" stroke="{t['mcherry']}" stroke-width="2.2" filter="url(#{p}-softglow)"/>
          <circle cx="0" cy="-84" r="23" fill="none" stroke="{t['violet']}" stroke-width="1" stroke-dasharray="3 3" opacity="0.7"/>
          <circle cx="-10" cy="-90" r="3.6" fill="{t['gfp']}" opacity="0.85"/>
          <circle cx="9" cy="-92" r="3.2" fill="{t['dapi']}" opacity="0.85"/>
          <circle cx="4" cy="-75" r="4" fill="{t['atp']}" opacity="0.85"/>
          <circle cx="-8" cy="-76" r="2.8" fill="{t['teal']}" opacity="0.85"/>
          <text x="0" y="-81" font-family="{FONT_MONO}" font-size="8" font-weight="800" fill="{t['text']}" text-anchor="middle">CARGO</text>
          <text x="38" y="-86" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['mcherry']}">Lipid Vesicle</text>
          <text x="38" y="-73" font-family="{FONT_MONO}" font-size="8.4" fill="{t['text_muted']}">Kinesin-1 Dimer</text>
        </g>

        <!-- Motor Head 1 & Anchored Neck Linker -->
        <g class="{p}-leg1">
          <line x1="0" y1="0" x2="0" y2="24" stroke="{t['atp']}" stroke-width="2.6" stroke-linecap="round"/>
          <ellipse cx="0" cy="27" rx="13" ry="8.5" fill="{t['atp_bg']}" stroke="{t['atp']}" stroke-width="2"/>
          <text x="0" y="30" font-family="{FONT_MONO}" font-size="6.8" font-weight="800" fill="{t['atp']}" text-anchor="middle">ATP</text>
        </g>

        <!-- Motor Head 2 & Anchored Neck Linker (180° out of phase) -->
        <g class="{p}-leg2">
          <line x1="0" y1="0" x2="0" y2="24" stroke="{t['mcherry']}" stroke-width="2.6" stroke-linecap="round"/>
          <ellipse cx="0" cy="27" rx="13" ry="8.5" fill="{t['mcherry_bg']}" stroke="{t['mcherry']}" stroke-width="2"/>
          <text x="0" y="30" font-family="{FONT_MONO}" font-size="6.8" font-weight="800" fill="{t['mcherry']}" text-anchor="middle">ADP</text>
        </g>

        <!-- Neck Linker Hinge Hub -->
        <circle cx="0" cy="0" r="4.2" fill="{t['atp']}" stroke="{t['bg']}" stroke-width="1"/>

        <!-- ATP Hydrolysis Burst -->
        <g class="{p}-atp-burst">
          <circle cx="-10" cy="14" r="4.5" fill="{t['atp']}" opacity="0.85"/>
          <text x="-18" y="11" font-family="{FONT_MONO}" font-size="8.4" font-weight="700" fill="{t['atp']}" text-anchor="end">ADP + Pi</text>
        </g>
      </g>
    </g>
  </g>
"""
    return svg_wrap(w, h, body, title="Kinesin-1 Motor Protein Walking on Microtubule", css=css)


# ---------------------------------------------------------------------------
# MODULE 4B: CRISPR-Cas9 Programmable Endonuclease
# Exact 20-nt spacer right up to 5'-NGG-3' PAM, inward-pointing RuvC & HNH
# cleavage arrows (-3 bp upstream of PAM), true base colors, sgRNA 5'/3' labels!
# ---------------------------------------------------------------------------

def build_crispr_cas9(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 272
    p = f"m4b-{theme_name}"

    bcol = {"A": t["base_A"], "T": t["base_T"], "G": t["base_G"], "C": t["base_C"]}
    comp = {"A": "T", "T": "A", "G": "C", "C": "G"}

    ds_rungs = []
    left_seq = "GCTAGCATGCATG"
    right_seq = "TGGATTCGAGTCA"  # 5'-TGG-3' (classic NGG PAM immediately right of 20-nt protospacer!)

    for i, b in enumerate(left_seq):
        x = 54 + i * 19
        ds_rungs.append(
            f'<line x1="{x}" y1="128" x2="{x}" y2="146" stroke="{bcol[b]}" stroke-width="2.3"/>'
            f'<line x1="{x}" y1="146" x2="{x}" y2="164" stroke="{bcol[comp[b]]}" stroke-width="2.3"/>'
        )
    for i, b in enumerate(right_seq):
        x = 720 + i * 19
        is_pam = i < 3
        ds_rungs.append(
            f'<line x1="{x}" y1="128" x2="{x}" y2="146" stroke="{bcol[b]}" stroke-width="{"3.0" if is_pam else "2.3"}"/>'
            f'<line x1="{x}" y1="146" x2="{x}" y2="164" stroke="{bcol[comp[b]]}" stroke-width="2.3"/>'
        )
        if is_pam:
            ds_rungs.append(
                f'<text x="{x}" y="119" font-family="{FONT_MONO}" font-size="9" font-weight="800" fill="{bcol[b]}" text-anchor="middle">{b}</text>'
            )

    # Exact 20-nt sgRNA spacer (5'->3') hybridized antiparallel to 20-nt target DNA (3'->5') directly up to PAM!
    spacer_20 = "GCUAGCUUGCAUGACUGAGC"  # 20 nt
    target_20 = "CGATCGAACGTACTGACTCG"  # exact Watson-Crick complement!
    rloop_pairs = []
    for i in range(20):
        x = 358 + i * 18  # 358..700 (directly adjacent to PAM at x=720!)
        rb = spacer_20[i]
        db = target_20[i]
        r_col = bcol["T" if rb == "U" else rb]
        d_col = bcol[db]
        rloop_pairs.append(
            f'<line x1="{x}" y1="166" x2="{x}" y2="179" stroke="{r_col}" stroke-width="2.3"/>'
            f'<line x1="{x}" y1="179" x2="{x}" y2="192" stroke="{d_col}" stroke-width="2.3"/>'
            f'<circle cx="{x}" cy="179" r="1.1" fill="{t["text_dim"]}"/>'
        )

    # Cleavage site exactly 3 bp upstream of PAM (between nt 17 and nt 18 -> x = 358 + 16.5*18 = 655!)
    cut_x = 655

    css = f"""
    .{p}-cleave {{
      animation: {p}-cut 3.2s ease-in-out infinite;
    }}
    @keyframes {p}-cut {{
      0%, 28%  {{ opacity: 0.30; }}
      50%, 70% {{ opacity: 1.0; }}
      100%     {{ opacity: 0.30; }}
    }}
    .{p}-cas-breathe {{
      transform-box: view-box;
      transform-origin: 515px 146px;
      animation: {p}-breathe 3.2s ease-in-out infinite;
    }}
    @keyframes {p}-breathe {{
      0%, 100% {{ transform: scale(1); }}
      52%      {{ transform: scale(1.015); }}
    }}
    .{p}-dsb-line {{
      animation: {p}-flash 3.2s ease-in-out infinite;
    }}
    @keyframes {p}-flash {{
      0%, 36%   {{ opacity: 0; }}
      52%, 68%  {{ opacity: 1; }}
      88%, 100% {{ opacity: 0; }}
    }}
    """

    extra_defs = f"""    <linearGradient id="{p}-cas9-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['dapi']}" stop-opacity="0.22"/>
      <stop offset="50%" stop-color="{t['violet']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{t['gfp']}" stop-opacity="0.18"/>
    </linearGradient>"""

    body = f"""{standard_defs(t, p, extra_defs)}

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Header -->
  <text x="28" y="30" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['gfp']}" letter-spacing="1">03B // CRISPR-Cas9 — PROGRAMMABLE GENOME EDITING</text>
  <text x="972" y="30" font-family="{FONT_MONO}" font-size="10.2" fill="{t['text_dim']}" text-anchor="end">20-nt sgRNA R-LOOP • 5&apos;-NGG-3&apos; PAM • DSB CLEAVAGE (-3 bp)</text>
  <line x1="28" y1="42" x2="972" y2="42" stroke="{t['border']}" stroke-width="1"/>

  <!-- Bilobed SpCas9 Protein Envelope -->
  <g class="{p}-cas-breathe">
    <path d="M 294,146
             C 294,82 356,56 464,58
             C 526,59 556,74 596,68
             C 684,56 778,78 784,146
             C 790,210 708,240 612,236
             C 556,234 526,220 470,230
             C 378,244 294,214 294,146 Z"
          fill="url(#{p}-cas9-grad)" stroke="{t['dapi']}" stroke-width="2" stroke-opacity="0.68"/>
    <text x="334" y="80" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" fill="{t['dapi']}">SpCas9 (REC Lobe)</text>
    <text x="720" y="80" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" fill="{t['violet']}" text-anchor="middle">NUC Lobe</text>
  </g>

  <!-- dsDNA Left & Right + R-loop Strands -->
  {"".join(ds_rungs)}
  <!-- Non-target (upper) DNA strand (5'->3') arching cleanly at y=98 -->
  <path d="M 42,128 L 298,128 C 324,128 334,98 366,98 L 678,98 C 702,98 708,128 720,128 L 958,128"
        fill="none" stroke="{t['dapi']}" stroke-width="3.6" stroke-linecap="round"/>
  <!-- Target (lower) DNA strand (3'->5') dipping down at y=192 to hybridize with 20-nt sgRNA -->
  <path d="M 42,164 L 298,164 C 324,164 334,192 352,192 L 704,192 C 712,192 714,164 720,164 L 958,164"
        fill="none" stroke="{t['gfp']}" stroke-width="3.6" stroke-linecap="round"/>

  <!-- Exact 20-bp R-loop RNA:DNA Hybrid -->
  {"".join(rloop_pairs)}

  <!-- 20-nt sgRNA Spacer (5' left -> 3' scaffold hairpin tucked cleanly at y=116..152 clear of y=98 strand!) -->
  <path d="M 352,166 L 704,166 C 714,166 716,154 706,144 C 694,134 670,144 670,130 C 670,116 694,114 702,126 C 706,134 686,148 660,148 L 620,148"
        fill="none" stroke="{t['mcherry']}" stroke-width="3.2" stroke-linecap="round" filter="url(#{p}-softglow)"/>
  <text x="345" y="169" font-family="{FONT_MONO}" font-size="8.6" font-weight="800" fill="{t['mcherry']}" text-anchor="end">5&apos;</text>
  <text x="615" y="151" font-family="{FONT_MONO}" font-size="8.6" font-weight="800" fill="{t['mcherry']}" text-anchor="end">3&apos;</text>
  <text x="488" y="156" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" fill="{t['mcherry']}" text-anchor="middle">20-nt sgRNA Spacer (RNA:DNA Hybrid)</text>
  <text x="652" y="133" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" fill="{t['mcherry']}" text-anchor="end">sgRNA Scaffold</text>

  <!-- PAM Recognition Highlight Box (5'-TGG-3' = NGG) -->
  <rect x="711" y="106" width="56" height="68" rx="6" fill="{t['atp']}" fill-opacity="0.14" stroke="{t['atp']}" stroke-width="1.6" stroke-dasharray="3 2"/>
  <text x="739" y="188" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" fill="{t['atp']}" text-anchor="middle">5&apos;-NGG-3&apos;</text>
  <text x="739" y="200" font-family="{FONT_MONO}" font-size="8.2" fill="{t['atp']}" text-anchor="middle">PAM Site</text>

  <!-- RuvC (points DOWN onto non-target strand) & HNH (points UP onto target strand) at -3 bp upstream of PAM -->
  <g transform="translate({cut_x}, 98)" class="{p}-cleave" filter="url(#{p}-glow)">
    <polygon points="0,-3 7,-14 -7,-14" fill="{t['mcherry']}"/>
    <rect x="-24" y="-31" width="48" height="15" rx="4" fill="{t['mcherry_bg']}" stroke="{t['mcherry']}"/>
    <text x="0" y="-20.5" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t['mcherry']}" text-anchor="middle">RuvC</text>
  </g>
  <g transform="translate({cut_x}, 192)" class="{p}-cleave" filter="url(#{p}-glow)">
    <polygon points="0,3 7,14 -7,14" fill="{t['atp']}"/>
    <rect x="-22" y="16" width="44" height="15" rx="4" fill="{t['atp_bg']}" stroke="{t['atp']}"/>
    <text x="0" y="26.5" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t['atp']}" text-anchor="middle">HNH</text>
  </g>

  <!-- Vertical DSB Cleavage Flash Line -->
  <line x1="{cut_x}" y1="90" x2="{cut_x}" y2="202" stroke="{t['mcherry']}" stroke-width="2.2" stroke-dasharray="4 3" class="{p}-dsb-line" filter="url(#{p}-glow)"/>
  <text x="{cut_x}" y="256" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['mcherry']}" text-anchor="middle" class="{p}-dsb-line">⚡ DOUBLE-STRAND BREAK (-3 bp upstream of PAM)</text>

  <!-- DNA Polarity Labels -->
  <g font-family="{FONT_MONO}" font-size="10" font-weight="700">
    <text x="26" y="132" fill="{t['dapi']}">5&apos;</text>
    <text x="26" y="168" fill="{t['gfp']}">3&apos;</text>
    <text x="966" y="132" fill="{t['dapi']}">3&apos;</text>
    <text x="966" y="168" fill="{t['gfp']}">5&apos;</text>
  </g>
"""
    return svg_wrap(w, h, body, title="CRISPR-Cas9 R-Loop and Double-Strand Break Animation", css=css)


# ---------------------------------------------------------------------------
# MODULE 4C: ATP Synthase (FoF1) + Bacteriophage T4 Dual Nanomachine Showcase
# Negative proton phase begins (zero (0,0) parking!), clipped unidirectional
# Fo c-ring rotation, flush contracting Phage T4 sheath + plunging core tube!
# ---------------------------------------------------------------------------

def build_atp_phage(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 300
    p = f"m4c-{theme_name}"

    mito_lipids = []
    for x in range(36, 468, 12):
        if 194 <= x <= 294:
            continue
        mito_lipids.append(
            f'<circle cx="{x}" cy="115" r="4.2" fill="{t["lipid_head"]}" opacity="0.72"/>'
            f'<line x1="{x-1.6}" y1="119" x2="{x-1.6}" y2="128" stroke="{t["lipid_tail"]}" stroke-width="1.2" opacity="0.6"/>'
            f'<line x1="{x+1.6}" y1="119" x2="{x+1.6}" y2="128" stroke="{t["lipid_tail"]}" stroke-width="1.2" opacity="0.6"/>'
            f'<circle cx="{x}" cy="143" r="4.2" fill="{t["lipid_head"]}" opacity="0.72"/>'
            f'<line x1="{x-1.6}" y1="139" x2="{x-1.6}" y2="130" stroke="{t["lipid_tail"]}" stroke-width="1.2" opacity="0.6"/>'
            f'<line x1="{x+1.6}" y1="139" x2="{x+1.6}" y2="130" stroke="{t["lipid_tail"]}" stroke-width="1.2" opacity="0.6"/>'
        )

    bact_lipids = []
    for x in range(532, 968, 12):
        if 742 <= x <= 758:
            continue
        bact_lipids.append(
            f'<circle cx="{x}" cy="236" r="3.8" fill="{t["gfp_soft"]}" opacity="0.65"/>'
            f'<line x1="{x}" y1="240" x2="{x}" y2="252" stroke="{t["gfp_soft"]}" stroke-width="1.3" opacity="0.4"/>'
            f'<circle cx="{x}" cy="254" r="3.8" fill="{t["gfp_soft"]}" opacity="0.65"/>'
        )

    # Negative SMIL begin offsets ensure all 4 H+ protons are already flowing along the channel at t=0!
    protons = []
    for idx in range(4):
        begin_s = -(idx * 0.75)
        protons.append(
            f'<g>'
            f'<circle cx="0" cy="0" r="5.5" fill="{t["dapi"]}" filter="url(#{p}-softglow)"/>'
            f'<text x="0" y="2.6" font-family="{FONT_MONO}" font-size="7" font-weight="800" fill="{t["bg"] if theme_name=="dark" else "#FFFFFF"}" text-anchor="middle">H+</text>'
            f'<animateMotion dur="3s" begin="{begin_s:.2f}s" repeatCount="indefinite" '
            f'path="M 192,78 C 198,105 212,115 212,130 C 212,150 198,166 176,184"/>'
            f"</g>"
        )

    # Unidirectional c-ring conveyor bars (7 bars of pitch 12px moving +12px seamlessly inside clip!)
    cring_bars = []
    for i in range(7):
        bx = 213 + i * 12
        col = t["gfp"] if i % 2 == 1 else t["teal"]
        cring_bars.append(
            f'<rect x="{bx}" y="107" width="11" height="44" rx="4.5" fill="{col}" fill-opacity="0.78" stroke="{t["bg"]}" stroke-width="1"/>'
        )

    # Exact phage sheath contraction math:
    # Sheath y=150..218 (height=68); scaleY(0.68) around y=218 drops top edge by 68*(1-0.68) = 21.76 px!
    # Capsid + collar (bottom at y=150) + inner core tube drop together by exact +21.8 px!
    css = f"""
    .{p}-cring {{
      animation: {p}-rotc 0.9s linear infinite;
    }}
    @keyframes {p}-rotc {{
      from {{ transform: translateX(0px); }}
      to   {{ transform: translateX(12px); }}
    }}
    .{p}-f1-pulse {{
      transform-box: view-box;
      transform-origin: 249px 220px;
      animation: {p}-f1 1.8s ease-in-out infinite;
    }}
    @keyframes {p}-f1 {{
      0%, 100% {{ transform: scaleX(1); }}
      50%      {{ transform: scaleX(1.06); }}
    }}
    .{p}-atp-out {{
      animation: {p}-atp-fly 2.4s ease-out infinite;
    }}
    @keyframes {p}-atp-fly {{
      0%   {{ transform: translate(0px, 0px) scale(0.7); opacity: 0; }}
      25%  {{ opacity: 1; }}
      85%  {{ transform: translate(86px, 16px) scale(1.06); opacity: 1; }}
      100% {{ transform: translate(106px, 22px) scale(0.8); opacity: 0; }}
    }}
    .{p}-sheath {{
      transform-box: view-box;
      transform-origin: 750px 218px;
      animation: {p}-contract 4.4s ease-in-out infinite;
    }}
    @keyframes {p}-contract {{
      0%, 20%  {{ transform: scaleY(1); }}
      42%, 78% {{ transform: scaleY(0.68); }}
      100%     {{ transform: scaleY(1); }}
    }}
    .{p}-phage-drop {{
      animation: {p}-head-drop 4.4s ease-in-out infinite;
    }}
    @keyframes {p}-head-drop {{
      0%, 20%  {{ transform: translateY(0px); }}
      42%, 78% {{ transform: translateY(21.8px); }}
      100%     {{ transform: translateY(0px); }}
    }}
    .{p}-phage-dna {{
      stroke-dasharray: 165;
      animation: {p}-inject 4.4s ease-in-out infinite;
    }}
    @keyframes {p}-inject {{
      0%, 30%   {{ stroke-dashoffset: 165; opacity: 0; }}
      42%       {{ opacity: 1; }}
      76%       {{ stroke-dashoffset: 0; opacity: 1; }}
      94%, 100% {{ stroke-dashoffset: 0; opacity: 0; }}
    }}
    """

    extra_defs = f"""    <clipPath id="{p}-cring-clip">
      <rect x="224" y="106" width="61" height="46" rx="6"/>
    </clipPath>"""

    body = f"""{standard_defs(t, p, extra_defs)}

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Top Section Bar -->
  <text x="28" y="30" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['atp']}" letter-spacing="1">03C // BIO-NANOMACHINES — FoF1 ATP SYNTHASE &amp; BACTERIOPHAGE T4</text>
  <text x="972" y="30" font-family="{FONT_MONO}" font-size="10.2" fill="{t['text_dim']}" text-anchor="end">ROTARY CATALYSIS × CONTRACTILE DNA INJECTION</text>
  <line x1="28" y1="42" x2="972" y2="42" stroke="{t['border']}" stroke-width="1"/>

  <line x1="500" y1="54" x2="500" y2="284" stroke="{t['border']}" stroke-width="1.2" stroke-dasharray="4 4"/>

  <!-- ==================== LEFT CHAMBER: ATP SYNTHASE ==================== -->
  <text x="28" y="66" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t['atp']}">FoF1 ATP SYNTHASE</text>
  <text x="478" y="66" font-family="{FONT_MONO}" font-size="9.2" fill="{t['dapi']}" text-anchor="end">Intermembrane Space (High H+)</text>

  <!-- Phospholipid Bilayer -->
  {"".join(mito_lipids)}

  <!-- Fo a-subunit stator channel -->
  <rect x="198" y="106" width="24" height="46" rx="7" fill="{t['dapi_bg']}" stroke="{t['dapi']}" stroke-width="1.6"/>
  <text x="210" y="132" font-family="{FONT_MONO}" font-size="8" font-weight="700" fill="{t['dapi']}" text-anchor="middle">a</text>

  <!-- Peripheral b2/OSCP Stator -->
  <path d="M 206,152 C 182,180 182,218 208,236" fill="none" stroke="{t['dapi']}" stroke-width="4" stroke-linecap="round"/>
  <text x="174" y="210" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" fill="{t['dapi']}" text-anchor="end">b2/OSCP</text>
  <text x="174" y="221" font-family="{FONT_MONO}" font-size="7.8" fill="{t['text_dim']}" text-anchor="end">Stator</text>

  <!-- Clipped Unidirectional Fo c-Ring Rotor -->
  <g clip-path="url(#{p}-cring-clip)">
    <g class="{p}-cring">
      {"".join(cring_bars)}
    </g>
  </g>
  <rect x="224" y="106" width="61" height="46" rx="6" fill="none" stroke="{t['gfp']}" stroke-width="1.1" stroke-opacity="0.55"/>
  <text x="255" y="100" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t['gfp']}" text-anchor="middle">Fo c-ring</text>

  <!-- Central Rotating Gamma Stalk -->
  <rect x="243" y="152" width="12" height="42" rx="4" fill="{t['atp']}" opacity="0.88"/>
  <text x="263" y="177" font-family="{FONT_MONO}" font-size="8.5" fill="{t['atp']}">γ-shaft</text>

  <!-- F1 Catalytic Head (alpha3 beta3 crown) -->
  <g class="{p}-f1-pulse">
    <ellipse cx="222" cy="220" rx="18" ry="28" fill="{t['violet_bg']}" stroke="{t['violet']}" stroke-width="1.8"/>
    <ellipse cx="276" cy="220" rx="18" ry="28" fill="{t['violet_bg']}" stroke="{t['violet']}" stroke-width="1.8"/>
    <ellipse cx="249" cy="222" rx="20" ry="30" fill="{t['atp_bg']}" stroke="{t['atp']}" stroke-width="2"/>
    <text x="220" y="224" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{t['violet']}" text-anchor="middle">α</text>
    <text x="249" y="225" font-family="{FONT_MONO}" font-size="10" font-weight="800" fill="{t['atp']}" text-anchor="middle">β</text>
    <text x="278" y="224" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{t['violet']}" text-anchor="middle">α</text>
  </g>
  <text x="249" y="266" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{t['text_muted']}" text-anchor="middle">F1 α3β3 Catalytic Head</text>

  <!-- H+ Protons flowing (negative phase begin — never parked at 0,0!) -->
  {"".join(protons)}

  <!-- ADP + Pi input & Widened ATP Glowing Output -->
  <text x="310" y="200" font-family="{FONT_MONO}" font-size="9.5" fill="{t['text_muted']}">ADP + Pi →</text>
  <g transform="translate(302, 226)">
    <g class="{p}-atp-out" filter="url(#{p}-glow)">
      <rect x="0" y="-12" width="56" height="22" rx="11" fill="{t['atp']}" fill-opacity="0.92"/>
      <text x="28" y="2.5" font-family="{FONT_MONO}" font-size="10" font-weight="800" fill="{t['bg'] if theme_name=='dark' else '#FFFFFF'}" text-anchor="middle">ATP ⚡</text>
    </g>
  </g>
  <text x="28" y="284" font-family="{FONT_MONO}" font-size="9.2" fill="{t['text_dim']}">Mitochondrial Matrix (Low H+)</text>

  <!-- ==================== RIGHT CHAMBER: BACTERIOPHAGE T4 ==================== -->
  <text x="524" y="66" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t['gfp']}">BACTERIOPHAGE T4</text>
  <text x="972" y="66" font-family="{FONT_MONO}" font-size="9.2" fill="{t['text_dim']}" text-anchor="end">dsDNA Injection • E. coli Host</text>

  <!-- Host Bacterial Membrane -->
  {"".join(bact_lipids)}
  <text x="968" y="282" font-family="{FONT_MONO}" font-size="9.2" fill="{t['text_dim']}" text-anchor="end">Host Cytoplasm (E. coli)</text>

  <!-- Rigid Inner Tail Core Tube + Prolate Capsid + Collar (drop seamlessly 21.8px together!) -->
  <g class="{p}-phage-drop">
    <!-- Inner Tail Core Tube: rests above membrane (y=148..230), plunges into cytoplasm (y=170..252) on contraction! -->
    <rect x="746" y="148" width="8" height="84" rx="2" fill="{t['surface_2']}" stroke="{t['dapi']}" stroke-width="1.3"/>
    <!-- Neck Collar flush with sheath top (y=142..150) -->
    <rect x="739" y="142" width="22" height="8" rx="3" fill="{t['atp']}" opacity="0.9"/>
    <!-- Elongated Prolate Icosahedral Capsid (70 x 54 px) -->
    <g filter="url(#{p}-softglow)">
      <polygon points="750,72 777,89 777,125 750,142 723,125 723,89"
               fill="{t['gfp_bg']}" fill-opacity="0.86" stroke="{t['gfp']}" stroke-width="2.2"/>
      <polyline points="723,89 750,107 777,89" fill="none" stroke="{t['gfp']}" stroke-width="1" opacity="0.55"/>
      <line x1="750" y1="72" x2="750" y2="107" stroke="{t['gfp']}" stroke-width="1" opacity="0.55"/>
      <polyline points="723,125 750,107 777,125" fill="none" stroke="{t['gfp']}" stroke-width="1" opacity="0.45"/>
      <!-- Coiled dsDNA inside Capsid -->
      <path d="M 736,96 C 744,86 762,88 763,100 C 764,112 737,112 739,122 C 741,130 757,130 750,138"
            fill="none" stroke="{t['mcherry']}" stroke-width="2.2" stroke-linecap="round"/>
    </g>
  </g>

  <!-- Contractile Helical Tail Sheath (y=150..218 -> contracts smoothly to y=171.8..218 flush with collar!) -->
  <g class="{p}-sheath">
    <rect x="738" y="150" width="24" height="68" rx="4" fill="{t['violet_bg']}" stroke="{t['violet']}" stroke-width="1.6"/>
    {"".join(f'<line x1="739" y1="{y}" x2="761" y2="{y}" stroke="{t["violet"]}" stroke-width="1.3" opacity="0.82"/>' for y in range(158, 214, 8))}
  </g>

  <!-- Hexagonal Baseplate + Tail Pins -->
  <polygon points="732,218 768,218 762,228 738,228" fill="{t['dapi_bg']}" stroke="{t['dapi']}" stroke-width="1.6"/>
  <line x1="739" y1="228" x2="739" y2="236" stroke="{t['dapi']}" stroke-width="1.8"/>
  <line x1="761" y1="228" x2="761" y2="236" stroke="{t['dapi']}" stroke-width="1.8"/>

  <!-- 6 Jointed Tail Fibers Anchored on Membrane Receptors -->
  <g fill="none" stroke="{t['teal']}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <polyline points="735,222 700,192 672,234"/>
    <polyline points="736,225 710,206 694,234"/>
    <polyline points="738,227 720,218 712,234"/>
    <polyline points="765,222 800,192 828,234"/>
    <polyline points="764,225 790,206 806,234"/>
    <polyline points="762,227 780,218 788,234"/>
  </g>
  <g fill="{t['atp']}">
    <circle cx="672" cy="235" r="3"/><circle cx="694" cy="235" r="3"/><circle cx="712" cy="235" r="3"/>
    <circle cx="828" cy="235" r="3"/><circle cx="806" cy="235" r="3"/><circle cx="788" cy="235" r="3"/>
  </g>

  <!-- Injected Phage dsDNA Streaming through Plunged Core into Host Cytoplasm -->
  <path d="M 750,160 L 750,256 C 750,270 730,266 726,276 C 722,285 768,287 784,276"
        fill="none" stroke="{t['mcherry']}" stroke-width="2.8" stroke-linecap="round"
        class="{p}-phage-dna" filter="url(#{p}-glow)"/>

  <!-- Anatomical Labels -->
  <g font-family="{FONT_MONO}" font-size="9" fill="{t['text_muted']}">
    <text x="796" y="102" fill="{t['gfp']}" font-weight="700">Prolate Capsid</text>
    <text x="796" y="114">(169 kb dsDNA)</text>
    <text x="794" y="176" fill="{t['violet']}" font-weight="700">Contractile Sheath</text>
    <text x="836" y="218" fill="{t['teal']}">Tail Fibers</text>
    <text x="530" y="282" fill="{t['mcherry']}" font-weight="700">Injected Phage DNA →</text>
  </g>
"""
    return svg_wrap(w, h, body, title="ATP Synthase FoF1 and Bacteriophage T4 Bio-Nanomachines", css=css)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "hero-paramecium": build_hero_paramecium,
        "ribosome-translation": build_ribosome_translation,
        "dna-replication": build_dna_replication,
        "kinesin-motor": build_kinesin_motor,
        "crispr-cas9": build_crispr_cas9,
        "atp-phage-machinery": build_atp_phage,
    }
    for name, fn in builders.items():
        for theme_name in ("dark", "light"):
            svg_text = fn(theme_name)
            out_path = OUT_DIR / f"{name}-{theme_name}.svg"
            write_lf(out_path, svg_text)
            print(f"Wrote {out_path.relative_to(ROOT)} ({len(svg_text):,} bytes)")


if __name__ == "__main__":
    main()
