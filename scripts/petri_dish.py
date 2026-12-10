"""Module 15: Interactive Petri Dish Colony (Conway's Game of Life on LB + Amp + Ara Agar).

All 4 fluorescent bacterial strains are AmpR / arabinose-inducible engineered E. coli reporters
(pGLO-GFP, pBAD-mCerulean, pBAD-mCherry, pBAD-mVenus) — microbiologically consistent on
LB + Ampicillin + Arabinose at 37.0°C!

Supports:
  - --init        Initialize starter culture (if state missing) and render dark/light SVGs
  - --step        Advance colony growth by 1 generation (daily cron) and render SVGs
  - --inoculate   Parse visitor GitHub Issue env vars (ISSUE_TITLE, ISSUE_AUTHOR) to inoculate
                  a fluorescent reporter strain onto the Petri dish, advance 1 generation,
                  and render SVGs.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
import math
import os
import re
import secrets
from pathlib import Path
from typing import Any

from theme import FONT_MONO, THEMES, esc, standard_defs, svg_wrap, write_lf

ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / "data" / "petri_state.json"
OUT_DIR = ROOT / "assets" / "generated"

GRID_N = 21  # 21x21 circular agar dish
STRAINS: dict[str, dict[str, str]] = {
    "GFP":     {"species": "E. coli pGLO",       "color_key": "gfp"},
    "CYAN":    {"species": "E. coli mCerulean",  "color_key": "dapi"},
    "MCHERRY": {"species": "E. coli mCherry",    "color_key": "mcherry"},
    "GOLD":    {"species": "E. coli mVenus",     "color_key": "atp"},
}

# Active dynamic Conway patterns (zero static still-lifes!)
INOCULUM_PATTERNS: list[list[tuple[int, int]]] = [
    [(0, 0), (1, 0), (-1, 1), (0, 1), (0, -1)],             # R-pentomino (explosive growth)
    [(0, -1), (1, 0), (-1, 1), (0, 1), (1, 1)],             # Glider
    [(-1, -1), (0, -1), (-1, 0), (1, 1), (2, 1), (2, 0)],   # Beacon oscillator
    [(-1, 0), (0, 0), (1, 0), (0, 1), (1, 1), (2, 1)],      # Toad oscillator
]


def _in_dish(r: int, c: int) -> bool:
    center = (GRID_N - 1) / 2.0
    return math.hypot(r - center, c - center) <= (GRID_N / 2.0) - 0.5


def _empty_grid() -> list[list[str]]:
    return [["" for _ in range(GRID_N)] for _ in range(GRID_N)]


def _plant_cluster(grid: list[list[str]], cr: int, cc: int, strain: str, pattern_idx: int = 0) -> int:
    placed = 0
    pat = INOCULUM_PATTERNS[pattern_idx % len(INOCULUM_PATTERNS)]
    for dr, dc in pat:
        r, c = cr + dr, cc + dc
        if 0 <= r < GRID_N and 0 <= c < GRID_N and _in_dish(r, c):
            grid[r][c] = strain
            placed += 1
    return placed


def _create_initial_state() -> dict[str, Any]:
    grid = _empty_grid()
    _plant_cluster(grid, 6, 7, "GFP", 0)
    _plant_cluster(grid, 6, 14, "CYAN", 1)
    _plant_cluster(grid, 14, 7, "MCHERRY", 2)
    _plant_cluster(grid, 14, 13, "GOLD", 3)
    _plant_cluster(grid, 10, 10, "GFP", 3)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return {
        "generation": 1,
        "updated_at": now,
        "grid": grid,
        "inoculations": [
            {"user": "Yahtigin", "strain": "GFP", "coord": "6,7", "date": now[:10]},
            {"user": "Yahtigin", "strain": "CYAN", "coord": "6,14", "date": now[:10]},
            {"user": "Yahtigin", "strain": "MCHERRY", "coord": "14,7", "date": now[:10]},
            {"user": "Yahtigin", "strain": "GOLD", "coord": "14,13", "date": now[:10]},
        ],
    }


def load_state() -> dict[str, Any]:
    if STATE_PATH.exists():
        try:
            data = json.loads(STATE_PATH.read_text(encoding="utf-8"))
            if isinstance(data.get("grid"), list) and len(data["grid"]) == GRID_N:
                return data
        except Exception:
            pass
    return _create_initial_state()


def save_state(state: dict[str, Any]) -> None:
    write_lf(STATE_PATH, json.dumps(state, indent=2) + "\n")


def step_generation(state: dict[str, Any]) -> dict[str, Any]:
    """Advance circular agar dish 1 generation (B3/S23 Conway's Life with strain majority inheritance
    and automatic spore rescue if viable CFU drops below 16).
    """
    old = state["grid"]
    new = _empty_grid()
    live_count = 0

    for r in range(GRID_N):
        for c in range(GRID_N):
            if not _in_dish(r, c):
                continue
            neighbors: list[str] = []
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < GRID_N and 0 <= nc < GRID_N and old[nr][nc]:
                        neighbors.append(old[nr][nc])
            n_live = len(neighbors)
            if old[r][c]:
                if n_live in (2, 3):
                    new[r][c] = old[r][c]
                    live_count += 1
            else:
                if n_live == 3:
                    counts = collections.Counter(neighbors)
                    winner = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
                    new[r][c] = winner
                    live_count += 1

    if live_count < 16:
        gen = int(state.get("generation", 1))
        strains = list(STRAINS.keys())
        s1 = strains[gen % len(strains)]
        s2 = strains[(gen + 2) % len(strains)]
        _plant_cluster(new, 8, 8, s1, 0)
        _plant_cluster(new, 12, 12, s2, 1)

    state["grid"] = new
    state["generation"] = int(state.get("generation", 0)) + 1
    state["updated_at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return state


def inoculate_from_issue(state: dict[str, Any], title: str, author: str) -> str:
    """Parse issue title like '[PETRI] inoculate:GFP' or '[PETRI] inoculate:10,8:mCherry',
    plant a live colony cluster, step Conway's Life 1 generation, and record @author.
    """
    clean_author = re.sub(r"[^A-Za-z0-9_-]", "", author or "visitor")[:24] or "visitor"
    t_upper = (title or "").upper()

    strain = "GFP"
    for key in STRAINS:
        if key in t_upper:
            strain = key
            break

    coord_m = re.search(r"(\d{1,2})\s*,\s*(\d{1,2})", title or "")
    if coord_m:
        cr = max(3, min(GRID_N - 4, int(coord_m.group(1))))
        cc = max(3, min(GRID_N - 4, int(coord_m.group(2))))
        if not _in_dish(cr, cc):
            cr, cc = GRID_N // 2, GRID_N // 2
    else:
        h = hashlib.sha256(f"{clean_author}:{state['generation']}:{strain}".encode()).digest()
        candidates = [
            (r, c)
            for r in range(4, GRID_N - 4)
            for c in range(4, GRID_N - 4)
            if _in_dish(r, c)
        ]
        cr, cc = candidates[h[0] % len(candidates)]

    # Advance existing culture 1 generation, then stamp the fresh visitor inoculum cleanly on top!
    state = step_generation(state)
    pat_idx = (int(state.get("generation", 1)) + len(clean_author)) % len(INOCULUM_PATTERNS)
    placed = _plant_cluster(state["grid"], cr, cc, strain, pat_idx)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    state["updated_at"] = now

    log = state.get("inoculations", [])
    log.insert(0, {"user": clean_author, "strain": strain, "coord": f"{cr},{cc}", "date": now[:10]})
    state["inoculations"] = log[:12]

    species = STRAINS[strain]["species"]
    return (
        f"Inoculated **{species} ({strain})** ({placed} starter cells) at agar coordinate `({cr}, {cc})` "
        f"for @{clean_author}! The Petri dish has evolved to **Generation #{state['generation']}**."
    )


def build_petri_svg(state: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 325
    p = f"m15-{theme_name}"

    grid = state["grid"]
    dish_cx, dish_cy = 178.0, 182.0
    dish_r = 122.0
    cell_step = (dish_r * 1.82) / GRID_N
    origin_x = dish_cx - (GRID_N - 1) * cell_step / 2.0
    origin_y = dish_cy - (GRID_N - 1) * cell_step / 2.0

    strain_counts = {k: 0 for k in STRAINS}
    colonies_svg = []
    for r in range(GRID_N):
        for c in range(GRID_N):
            if not _in_dish(r, c):
                continue
            cx = origin_x + c * cell_step
            cy = origin_y + r * cell_step
            strain = grid[r][c]
            if strain in STRAINS:
                strain_counts[strain] += 1
                col = t[STRAINS[strain]["color_key"]]
                delay = ((r * 7 + c * 11) % 24) * 0.14
                rad = 3.9 + ((r + c) % 3) * 0.45
                colonies_svg.append(
                    f'<g class="{p}-col" style="animation-delay:{delay:.2f}s">'
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad + 2.4:.1f}" fill="{col}" opacity="0.22"/>'
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad:.1f}" fill="{col}" opacity="0.92"/>'
                    f'<circle cx="{cx - 0.9:.1f}" cy="{cy - 0.9:.1f}" r="{rad * 0.36:.1f}" fill="#FFFFFF" opacity="0.52"/>'
                    f"</g>"
                )
            else:
                colonies_svg.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.1" fill="{t["border_glow"]}" opacity="0.24"/>'
                )

    total_cfu = sum(strain_counts.values())

    # Center panels span x=346..802 (width=456); Right log spans x=814..974 (width=160) — zero overlap!
    bars_svg = []
    for idx, (skey, meta) in enumerate(STRAINS.items()):
        by = 124 + idx * 32
        cnt = strain_counts[skey]
        pct = (cnt / max(total_cfu, 1)) * 100.0
        bw = max(4.0, (pct / 100.0) * 184.0)
        col = t[meta["color_key"]]
        bars_svg.append(
            f'<circle cx="362" cy="{by}" r="5" fill="{col}"/>'
            f'<text x="374" y="{by + 3.5}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" fill="{t["text"]}">{skey}</text>'
            f'<text x="434" y="{by + 3.5}" font-family="{FONT_MONO}" font-size="8.2" fill="{t["text_dim"]}">{esc(meta["species"])}</text>'
            f'<rect x="556" y="{by - 6}" width="184" height="11" rx="5.5" fill="{t["surface_2"]}" stroke="{t["border"]}" stroke-width="0.8"/>'
            f'<rect x="556" y="{by - 6}" width="{bw:.1f}" height="11" rx="5.5" fill="{col}" opacity="0.88"/>'
            f'<text x="748" y="{by + 3.5}" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{col}">{cnt} CFU</text>'
        )

    # Inoculation Log (x=814..974): username truncated to [:10] (x=840..898), coord right-aligned at x=964 (x=930..964) — 32px clear gap!
    recent_svg = []
    for idx, entry in enumerate(state.get("inoculations", [])[:5]):
        ry = 112 + idx * 29
        skey = entry.get("strain", "GFP")
        col = t[STRAINS.get(skey, STRAINS["GFP"])["color_key"]]
        user = str(entry.get("user", "visitor"))[:10]
        coord = str(entry.get("coord", "—"))
        recent_svg.append(
            f'<circle cx="830" cy="{ry - 3}" r="3.6" fill="{col}"/>'
            f'<text x="840" y="{ry}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="{t["text"]}">@{esc(user)}</text>'
            f'<text x="964" y="{ry}" font-family="{FONT_MONO}" font-size="8.2" fill="{t["text_dim"]}" text-anchor="end">({esc(coord)})</text>'
            f'<text x="840" y="{ry + 11}" font-family="{FONT_MONO}" font-size="7.6" fill="{col}">{esc(skey)} • {esc(entry.get("date",""))}</text>'
        )

    css = f"""
    .{p}-col {{
      animation: {p}-grow 4s ease-in-out infinite alternate;
    }}
    @keyframes {p}-grow {{
      0%   {{ opacity: 0.78; }}
      100% {{ opacity: 1.0; }}
    }}
    """

    extra_defs = f"""    <radialGradient id="{p}-agar" cx="46%" cy="44%" r="58%">
      <stop offset="0%" stop-color="{t['agar_bg']}"/>
      <stop offset="85%" stop-color="{t['scope_bg']}"/>
      <stop offset="100%" stop-color="{t['border']}"/>
    </radialGradient>"""

    body = f"""{standard_defs(t, p, extra_defs)}

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <text x="28" y="30" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['gfp']}" letter-spacing="1">08 // INTERACTIVE PETRI DISH — LIVING AGAR COLONY (CONWAY LIFE)</text>
  <text x="972" y="30" font-family="{FONT_MONO}" font-size="9.6" fill="{t['text_dim']}" text-anchor="end">37.0°C INCUBATOR • LB AGAR + AMP + ARA • CLICK BADGES BELOW</text>
  <line x1="28" y1="42" x2="972" y2="42" stroke="{t['border']}" stroke-width="1"/>

  <!-- Circular Plastic Petri Dish -->
  <circle cx="{dish_cx}" cy="{dish_cy}" r="{dish_r + 11}" fill="{t['surface']}" stroke="{t['agar_rim']}" stroke-width="2.2"/>
  <circle cx="{dish_cx}" cy="{dish_cy}" r="{dish_r + 5}" fill="none" stroke="{t['dapi']}" stroke-width="1" stroke-opacity="0.35"/>
  <circle cx="{dish_cx}" cy="{dish_cy}" r="{dish_r}" fill="url(#{p}-agar)" stroke="{t['border_glow']}" stroke-width="1.4"/>
  <path d="M 92,112 A 110,110 0 0 1 258,104" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" opacity="0.16"/>

  <g filter="url(#{p}-softglow)">
    {"".join(colonies_svg)}
  </g>

  <text x="{dish_cx}" y="317" font-family="{FONT_MONO}" font-size="8.6" fill="{t['text_dim']}" text-anchor="middle">90 mm Polystyrene Dish • 21×21 Agar Lattice</text>

  <!-- Center Telemetry Row (width=456 total: 142 + 12 + 142 + 12 + 148 = 456 -> x=346..802) -->
  <g transform="translate(346, 56)">
    <rect x="0" y="0" width="142" height="42" rx="8" fill="{t['surface']}" stroke="{t['border']}"/>
    <text x="12" y="15" font-family="{FONT_MONO}" font-size="8.2" fill="{t['text_dim']}">GENERATION</text>
    <text x="12" y="33" font-family="{FONT_MONO}" font-size="16" font-weight="800" fill="{t['gfp']}">#{state['generation']}</text>

    <rect x="154" y="0" width="142" height="42" rx="8" fill="{t['surface']}" stroke="{t['border']}"/>
    <text x="166" y="15" font-family="{FONT_MONO}" font-size="8.2" fill="{t['text_dim']}">VIABLE COUNT</text>
    <text x="166" y="33" font-family="{FONT_MONO}" font-size="16" font-weight="800" fill="{t['dapi']}">{total_cfu} CFU</text>

    <rect x="308" y="0" width="148" height="42" rx="8" fill="{t['surface']}" stroke="{t['border']}"/>
    <text x="320" y="15" font-family="{FONT_MONO}" font-size="8.2" fill="{t['text_dim']}">LAST PASSAGE</text>
    <text x="320" y="32" font-family="{FONT_MONO}" font-size="9.8" font-weight="700" fill="{t['atp']}">{esc(state['updated_at'][:16])}</text>
  </g>

  <!-- Strain Distribution Panel (x=346..802) -->
  <rect x="346" y="106" width="456" height="148" rx="10" fill="{t['surface']}" stroke="{t['border']}"/>
  {"".join(bars_svg)}

  <!-- Bottom Action Hint Banner (71 chars @ 8.4px mono = ~358px inside 456px box -> zero overflow!) -->
  <rect x="346" y="264" width="456" height="42" rx="8" fill="{t['gfp_bg']}" stroke="{t['gfp']}" stroke-opacity="0.45"/>
  <text x="360" y="281" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" fill="{t['gfp']}">HOW TO INOCULATE THIS PLATE:</text>
  <text x="360" y="296" font-family="{FONT_MONO}" font-size="8.4" fill="{t['text_muted']}">Click any reporter badge below → submit pre-filled Issue → live in ~20s!</text>

  <!-- Right Panel: Inoculation Log (x=814..974) -->
  <rect x="814" y="56" width="160" height="250" rx="10" fill="{t['surface']}" stroke="{t['border']}"/>
  <text x="828" y="76" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" fill="{t['violet']}">INOCULATION LOG</text>
  <line x1="824" y1="86" x2="964" y2="86" stroke="{t['grid']}"/>
  {"".join(recent_svg)}
  <text x="894" y="295" font-family="{FONT_MONO}" font-size="8" fill="{t['text_dim']}" text-anchor="middle">Rule: B3/S23 + Strain Vote</text>
"""
    return svg_wrap(w, h, body, title="Interactive Living Petri Dish Colony", css=css)


def render_all(state: dict[str, Any]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for th in ("dark", "light"):
        svg = build_petri_svg(state, th)
        path = OUT_DIR / f"petri-dish-{th}.svg"
        write_lf(path, svg)
        print(f"Wrote {path.relative_to(ROOT)} ({len(svg):,} bytes)")


def _write_gh_output(key: str, value: str) -> None:
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if not gh_out or not value:
        return
    delim = f"EOF_{secrets.token_hex(8)}"
    with open(gh_out, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"{key}<<{delim}\n{value}\n{delim}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Interactive Petri Dish Colony manager")
    parser.add_argument("--init", action="store_true", help="Ensure state exists and render SVGs")
    parser.add_argument("--step", action="store_true", help="Advance 1 generation and render SVGs")
    parser.add_argument("--inoculate", action="store_true", help="Inoculate from ISSUE_TITLE / ISSUE_AUTHOR")
    args = parser.parse_args()

    state = load_state()
    reply_msg = ""
    if args.inoculate:
        title = os.environ.get("ISSUE_TITLE", "[PETRI] inoculate:GFP")
        author = os.environ.get("ISSUE_AUTHOR", "visitor")
        reply_msg = inoculate_from_issue(state, title, author)
        print(reply_msg)
    elif args.step:
        state = step_generation(state)
        print(f"Stepped Petri Dish to Generation #{state['generation']}")

    save_state(state)
    render_all(state)
    _write_gh_output("reply_message", reply_msg)


if __name__ == "__main__":
    main()
