"""Shared dual-theme design system (Confocal Fluorescence Dark / Phase-Contrast Light),
genetic code & biophysical helpers for Yahtigin's GitHub Profile.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape as _xml_escape

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

# Unified 60-bp signature coding sequence used consistently across Modules 2, 7, and 8
# Encodes: Met-Gly-Tyr-Lys-Leu-Glu-Phe-Pro-Val-Cys-Ala-Gln-Ala-Ile-Asp-Lys-Leu-Ile-Glu-Gly
SIGNATURE_DNA = "ATGGGCTACAAACTGGAGTTTCCGGTATGCGCGCAGGCCATCGACAAACTGATCGAAGGT"

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "name": "dark",
        "bg": "#060B14",
        "bg_alt": "#0B1324",
        "surface": "#0F1A2E",
        "surface_2": "#14223B",
        "border": "#1E3354",
        "border_glow": "#254470",
        "grid": "#13223A",
        "text": "#F1F5F9",
        "text_muted": "#94A3B8",
        "text_dim": "#64748B",
        # Fluorophores (Confocal Microscopy)
        "gfp": "#22FF88",
        "gfp_soft": "#10B981",
        "gfp_bg": "#063621",
        "dapi": "#38BDF8",
        "dapi_soft": "#0EA5E9",
        "dapi_bg": "#082F49",
        "mcherry": "#FB7185",
        "mcherry_soft": "#F43F5E",
        "mcherry_bg": "#4C0519",
        "atp": "#FBBF24",
        "atp_soft": "#F59E0B",
        "atp_bg": "#451A03",
        "violet": "#A78BFA",
        "violet_soft": "#8B5CF6",
        "violet_bg": "#2E1065",
        "teal": "#2DD4BF",
        # Nucleotides
        "base_A": "#22FF88",
        "base_T": "#FB7185",
        "base_U": "#FB7185",
        "base_G": "#FBBF24",
        "base_C": "#38BDF8",
        # Microscope & Lab specific
        "scope_bg": "#040810",
        "scope_ring": "#1E3A5F",
        "scope_tint": "#071829",
        "paramecium_body": "#143D38",
        "paramecium_stroke": "#22FF88",
        "paramecium_nuc": "#A78BFA",
        "paramecium_vac": "#38BDF8",
        "membrane": "#1E3A5F",
        "lipid_head": "#38BDF8",
        "lipid_tail": "#1E40AF",
        "gel_bg": "#070D19",
        "gel_well": "#02050B",
        "agar_bg": "#0A1726",
        "agar_rim": "#1F3B5C",
        "shadow_opacity": "0.55",
        "glow_std": "3.0",
        # Contrib levels (0-4)
        "lvl_0": "#0E1A2B",
        "lvl_1": "#0D4429",
        "lvl_2": "#007A3D",
        "lvl_3": "#16C667",
        "lvl_4": "#22FF88",
    },
    "light": {
        "name": "light",
        "bg": "#F8FAFC",
        "bg_alt": "#EFF6FF",
        "surface": "#FFFFFF",
        "surface_2": "#F1F5F9",
        "border": "#CBD5E1",
        "border_glow": "#94A3B8",
        "grid": "#E2E8F0",
        "text": "#0F172A",
        "text_muted": "#475569",
        "text_dim": "#64748B",
        # Phase-Contrast / Scientific Journal Stains (WCAG AA hardened >= 4.5:1)
        "gfp": "#047857",
        "gfp_soft": "#059669",
        "gfp_bg": "#D1FAE5",
        "dapi": "#0369A1",
        "dapi_soft": "#0284C7",
        "dapi_bg": "#E0F2FE",
        "mcherry": "#BE123C",
        "mcherry_soft": "#E11D48",
        "mcherry_bg": "#FFE4E6",
        "atp": "#B45309",
        "atp_soft": "#D97706",
        "atp_bg": "#FEF3C7",
        "violet": "#6D28D9",
        "violet_soft": "#7C3AED",
        "violet_bg": "#EDE9FE",
        "teal": "#0F766E",
        # Nucleotides
        "base_A": "#047857",
        "base_T": "#BE123C",
        "base_U": "#BE123C",
        "base_G": "#B45309",
        "base_C": "#0369A1",
        # Microscope & Lab specific
        "scope_bg": "#E8F1F8",
        "scope_ring": "#94A3B8",
        "scope_tint": "#F4F9FD",
        "paramecium_body": "#D1FAE5",
        "paramecium_stroke": "#047857",
        "paramecium_nuc": "#6D28D9",
        "paramecium_vac": "#0369A1",
        "membrane": "#CBD5E1",
        "lipid_head": "#0369A1",
        "lipid_tail": "#94A3B8",
        "gel_bg": "#111827",
        "gel_well": "#030712",
        "agar_bg": "#F0FDF4",
        "agar_rim": "#94A3B8",
        "shadow_opacity": "0.14",
        "glow_std": "1.5",
        # Contrib levels (0-4)
        "lvl_0": "#E2E8F0",
        "lvl_1": "#A7F3D0",
        "lvl_2": "#34D399",
        "lvl_3": "#10B981",
        "lvl_4": "#047857",
    },
}

# Standard Genetic Code (RNA codon -> (1-letter, 3-letter, full name, property, MW in Da))
CODON_TABLE: dict[str, tuple[str, str, str, str, float]] = {
    "UUU": ("F", "Phe", "Phenylalanine", "hydrophobic", 165.19),
    "UUC": ("F", "Phe", "Phenylalanine", "hydrophobic", 165.19),
    "UUA": ("L", "Leu", "Leucine", "hydrophobic", 131.17),
    "UUG": ("L", "Leu", "Leucine", "hydrophobic", 131.17),
    "CUU": ("L", "Leu", "Leucine", "hydrophobic", 131.17),
    "CUC": ("L", "Leu", "Leucine", "hydrophobic", 131.17),
    "CUA": ("L", "Leu", "Leucine", "hydrophobic", 131.17),
    "CUG": ("L", "Leu", "Leucine", "hydrophobic", 131.17),
    "AUU": ("I", "Ile", "Isoleucine", "hydrophobic", 131.17),
    "AUC": ("I", "Ile", "Isoleucine", "hydrophobic", 131.17),
    "AUA": ("I", "Ile", "Isoleucine", "hydrophobic", 131.17),
    "AUG": ("M", "Met", "Methionine", "start", 149.21),
    "GUU": ("V", "Val", "Valine", "hydrophobic", 117.15),
    "GUC": ("V", "Val", "Valine", "hydrophobic", 117.15),
    "GUA": ("V", "Val", "Valine", "hydrophobic", 117.15),
    "GUG": ("V", "Val", "Valine", "hydrophobic", 117.15),
    "UCU": ("S", "Ser", "Serine", "polar", 105.09),
    "UCC": ("S", "Ser", "Serine", "polar", 105.09),
    "UCA": ("S", "Ser", "Serine", "polar", 105.09),
    "UCG": ("S", "Ser", "Serine", "polar", 105.09),
    "AGU": ("S", "Ser", "Serine", "polar", 105.09),
    "AGC": ("S", "Ser", "Serine", "polar", 105.09),
    "CCU": ("P", "Pro", "Proline", "special", 115.13),
    "CCC": ("P", "Pro", "Proline", "special", 115.13),
    "CCA": ("P", "Pro", "Proline", "special", 115.13),
    "CCG": ("P", "Pro", "Proline", "special", 115.13),
    "ACU": ("T", "Thr", "Threonine", "polar", 119.12),
    "ACC": ("T", "Thr", "Threonine", "polar", 119.12),
    "ACA": ("T", "Thr", "Threonine", "polar", 119.12),
    "ACG": ("T", "Thr", "Threonine", "polar", 119.12),
    "GCU": ("A", "Ala", "Alanine", "hydrophobic", 89.09),
    "GCC": ("A", "Ala", "Alanine", "hydrophobic", 89.09),
    "GCA": ("A", "Ala", "Alanine", "hydrophobic", 89.09),
    "GCG": ("A", "Ala", "Alanine", "hydrophobic", 89.09),
    "UAU": ("Y", "Tyr", "Tyrosine", "polar", 181.19),
    "UAC": ("Y", "Tyr", "Tyrosine", "polar", 181.19),
    "CAU": ("H", "His", "Histidine", "basic", 155.16),
    "CAC": ("H", "His", "Histidine", "basic", 155.16),
    "CAA": ("Q", "Gln", "Glutamine", "polar", 146.15),
    "CAG": ("Q", "Gln", "Glutamine", "polar", 146.15),
    "AAU": ("N", "Asn", "Asparagine", "polar", 132.12),
    "AAC": ("N", "Asn", "Asparagine", "polar", 132.12),
    "AAA": ("K", "Lys", "Lysine", "basic", 146.19),
    "AAG": ("K", "Lys", "Lysine", "basic", 146.19),
    "GAU": ("D", "Asp", "Aspartate", "acidic", 133.10),
    "GAC": ("D", "Asp", "Aspartate", "acidic", 133.10),
    "GAA": ("E", "Glu", "Glutamate", "acidic", 147.13),
    "GAG": ("E", "Glu", "Glutamate", "acidic", 147.13),
    "UGU": ("C", "Cys", "Cysteine", "special", 121.16),
    "UGC": ("C", "Cys", "Cysteine", "special", 121.16),
    "UGG": ("W", "Trp", "Tryptophan", "hydrophobic", 204.23),
    "CGU": ("R", "Arg", "Arginine", "basic", 174.20),
    "CGC": ("R", "Arg", "Arginine", "basic", 174.20),
    "CGA": ("R", "Arg", "Arginine", "basic", 174.20),
    "CGG": ("R", "Arg", "Arginine", "basic", 174.20),
    "AGA": ("R", "Arg", "Arginine", "basic", 174.20),
    "AGG": ("R", "Arg", "Arginine", "basic", 174.20),
    "GGU": ("G", "Gly", "Glycine", "special", 75.07),
    "GGC": ("G", "Gly", "Glycine", "special", 75.07),
    "GGA": ("G", "Gly", "Glycine", "special", 75.07),
    "GGG": ("G", "Gly", "Glycine", "special", 75.07),
    "UAA": ("*", "Stop", "Ochre Stop", "stop", 0.0),
    "UAG": ("*", "Stop", "Amber Stop", "stop", 0.0),
    "UGA": ("*", "Stop", "Opal Stop", "stop", 0.0),
}

AA_PROPERTY_COLORS: dict[str, str] = {
    "start": "gfp",
    "hydrophobic": "atp",
    "polar": "teal",
    "basic": "dapi",
    "acidic": "mcherry",
    "special": "violet",
    "stop": "mcherry",
}


def esc(text: str) -> str:
    """XML-escape arbitrary text safely for SVG nodes."""
    return _xml_escape(str(text), {'"': "&quot;", "'": "&apos;"})


def aa_color(prop: str, t: dict[str, str]) -> str:
    return t[AA_PROPERTY_COLORS.get(prop, "dapi")]


def net_charge_at_ph(seq_1letter: str, ph: float = 7.4) -> float:
    """Compute exact polypeptide net charge at a given pH using Henderson-Hasselbalch
    (standard textbook pKa values: N-term 8.6, C-term 3.6, K 10.5, R 12.5, H 6.0,
    D 3.9, E 4.1, C 8.3, Y 10.1).
    """
    if not seq_1letter:
        return 0.0
    pos_pka = {"K": 10.5, "R": 12.5, "H": 6.0}
    neg_pka = {"D": 3.9, "E": 4.1, "C": 8.3, "Y": 10.1}
    # N-terminus (+) and C-terminus (-)
    charge = 1.0 / (1.0 + 10.0 ** (ph - 8.6)) - 1.0 / (1.0 + 10.0 ** (3.6 - ph))
    for aa in seq_1letter:
        if aa in pos_pka:
            charge += 1.0 / (1.0 + 10.0 ** (ph - pos_pka[aa]))
        elif aa in neg_pka:
            charge -= 1.0 / (1.0 + 10.0 ** (neg_pka[aa] - ph))
    return charge


def write_lf(path: Path, text: str) -> None:
    """Write UTF-8 file with consistent LF line endings across Windows & Linux."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def svg_wrap(width: int, height: int, body: str, title: str = "", css: str = "") -> str:
    """Wrap SVG content with explicit width, height, viewBox, namespace, and optional embedded CSS."""
    style_block = f"\n  <style>\n{css}\n  </style>" if css.strip() else ""
    title_block = f"\n  <title>{esc(title)}</title>" if title else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="{esc(title)}">{title_block}{style_block}\n'
        f"{body}\n"
        f"</svg>\n"
    )


def standard_defs(t: dict[str, str], prefix: str, extra: str = "") -> str:
    """Single clean <defs> block with reusable gradients, glow filters, and optional extra defs."""
    std = t["glow_std"]
    extra_block = f"\n{extra}" if extra.strip() else ""
    return f"""  <defs>
    <linearGradient id="{prefix}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg']}"/>
      <stop offset="100%" stop-color="{t['bg_alt']}"/>
    </linearGradient>
    <linearGradient id="{prefix}-accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['gfp']}"/>
      <stop offset="50%" stop-color="{t['dapi']}"/>
      <stop offset="100%" stop-color="{t['violet']}"/>
    </linearGradient>
    <filter id="{prefix}-glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="{std}" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <filter id="{prefix}-softglow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="1.4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>{extra_block}
  </defs>"""
