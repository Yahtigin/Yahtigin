"""Module 16: Shared Community Genome / 'Add a Codon' Guestbook.

Hardened against:
  - Premature Stop codons (UAA / UAG / UGA read-through protection)
  - Backslash regex crashes in re.sub (uses callable lambda replacement + strips '\\')
  - URL / @mention / HTML / Markdown phishing injection into README.md
  - Loose English-word false positives (case-insensitive explicit codon:XXX\\b, uppercase-only fallback)
  - Username/Note horizontal overlap in rendered SVGs
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import secrets
from pathlib import Path
from typing import Any

from theme import CODON_TABLE, FONT_MONO, FONT_SANS, THEMES, aa_color, esc, standard_defs, svg_wrap, write_lf

ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / "data" / "community_genome.json"
OUT_DIR = ROOT / "assets" / "generated"
README_PATH = ROOT / "README.md"


def _utc_date_str() -> str:
    return dt.datetime.now(dt.timezone.utc).date().isoformat()


def _initial_state() -> dict[str, Any]:
    today = _utc_date_str()
    return {
        "protein_name": "pCOMM-YAHTIGIN",
        "entries": [
            {"codon": "AUG", "user": "Yahtigin", "note": "Translation initiated! Welcome to the lab.", "date": today},
            {"codon": "GGC", "user": "Yahtigin", "note": "Flexible glycine hinge for molecular modeling", "date": today},
            {"codon": "UAC", "user": "Yahtigin", "note": "Aromatic tyrosine chromophore core", "date": today},
            {"codon": "AAA", "user": "Yahtigin", "note": "Positively charged lysine DNA-binding motif", "date": today},
        ],
    }


def load_state() -> dict[str, Any]:
    if STATE_PATH.exists():
        try:
            data = json.loads(STATE_PATH.read_text(encoding="utf-8"))
            if isinstance(data.get("entries"), list) and data["entries"]:
                return data
        except Exception:
            pass
    return _initial_state()


def save_state(state: dict[str, Any]) -> None:
    write_lf(STATE_PATH, json.dumps(state, indent=2) + "\n")


def _sanitize_note(raw: str) -> str:
    txt = re.sub(r"[\r\n\t]+", " ", raw or "")
    # Strip URLs & @mentions so visitors cannot inject clickable phishing links into README.md
    txt = re.sub(r"https?://\S+", "", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\bwww\.\S+", "", txt, flags=re.IGNORECASE)
    txt = re.sub(r"@[A-Za-z0-9_-]+", "", txt)
    txt = re.sub(r"[\\<>|`*_#\[\]]", "", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt[:48] or "Added a codon to the community polypeptide!"


def add_codon_from_issue(state: dict[str, Any], title: str, body: str, author: str) -> tuple[bool, str]:
    clean_author = re.sub(r"[^A-Za-z0-9_-]", "", author or "visitor")[:24] or "visitor"

    # Rule 1: Explicit case-insensitive `codon:XXX` with strict word boundary
    m = re.search(r"codon\s*[:=]\s*([ACGTU]{3})\b", title or "", flags=re.IGNORECASE)
    # Rule 2 & 3: Uppercase-only nucleotide triplet fallback (avoids English words like 'cat', 'tag', 'act')
    if not m:
        clean_title = re.sub(r"\[GENOME\]", "", title or "", flags=re.IGNORECASE)
        m = re.search(r"\b([ACGTU]{3})\b", clean_title)
    if not m:
        m = re.search(r"\b([ACGTU]{3})\b", body or "")

    if not m:
        return (
            False,
            f"@{clean_author} Could not detect a valid 3-letter nucleotide codon (`A/U/G/C` or `A/T/G/C`) in your issue. "
            "Example title: `[GENOME] codon:CUG | Hello from Istanbul!`",
        )

    codon = m.group(1).upper().replace("T", "U")
    if codon not in CODON_TABLE:
        return False, f"@{clean_author} `{codon}` is not a valid RNA codon."

    one, three, full_name, prop, _ = CODON_TABLE[codon]
    if prop == "stop":
        return (
            False,
            f"Read-through protection active! `{codon}` ({full_name}) would prematurely truncate our community protein. "
            "Please submit any sense codon (e.g. `GGC`, `CUG`, `UGG`, `GAG`, `AAA`) instead!",
        )

    note_raw = ""
    if "|" in (title or ""):
        note_raw = title.split("|", 1)[1]
    elif body and body.strip():
        note_raw = body.strip().splitlines()[0]
    note = _sanitize_note(note_raw)

    today = _utc_date_str()
    state["entries"].append({"codon": codon, "user": clean_author, "note": note, "date": today})
    pos = len(state["entries"])
    return (
        True,
        f"Ribosome incorporated **`{codon}` → {three} ({full_name})** at residue position **#{pos}** for @{clean_author}! "
        f"The shared community polypeptide is now **{pos} aa** long.",
    )


def build_community_genome_svg(state: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 290
    p = f"m16-{theme_name}"

    entries = state.get("entries", [])
    total_aa = len(entries)
    bcol = {"A": t["base_A"], "U": t["base_U"], "G": t["base_G"], "C": t["base_C"]}

    full_rna = "".join(e["codon"] for e in entries)
    gc_pct = (sum(1 for b in full_rna if b in ("G", "C")) / max(len(full_rna), 1)) * 100.0
    mw_da = sum(CODON_TABLE.get(e["codon"], ("X", "Xaa", "Unknown", "polar", 110.0))[4] for e in entries)
    mw_da -= 18.015 * max(0, total_aa - 1)

    visible = entries[-11:]
    start_pos = total_aa - len(visible) + 1
    x0 = 58.0
    step = 75.0

    chain_svg = []
    if len(visible) > 0:
        end_x = x0 + len(visible) * step
        chain_svg.append(
            f'<line x1="{x0:.1f}" y1="118" x2="{end_x:.1f}" y2="118" stroke="{t["border_glow"]}" stroke-width="3" stroke-dasharray="4 3"/>'
        )

    for idx, entry in enumerate(visible):
        cx = x0 + idx * step
        codon = entry["codon"]
        one, three, _, prop, _ = CODON_TABLE.get(codon, ("X", "Xaa", "Unknown", "polar", 110.0))
        col = aa_color(prop, t)
        pos = start_pos + idx
        user = str(entry.get("user", "lab"))[:10]
        tspans = "".join(f'<tspan fill="{bcol.get(b, t["text"])}">{b}</tspan>' for b in codon)
        delay = idx * 0.16

        chain_svg.append(
            f'<g class="{p}-res" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{cx - 24:.1f}" y="64" width="48" height="20" rx="5" fill="{t["surface"]}" stroke="{t["border"]}"/>'
            f'<text x="{cx:.1f}" y="77.5" font-family="{FONT_MONO}" font-size="10.2" font-weight="800" text-anchor="middle">{tspans}</text>'
            f'<line x1="{cx:.1f}" y1="84" x2="{cx:.1f}" y2="96" stroke="{col}" stroke-width="1.4" opacity="0.7"/>'
            f'<circle cx="{cx:.1f}" cy="118" r="22" fill="{col}" fill-opacity="0.22" stroke="{col}" stroke-width="2"/>'
            f'<text x="{cx:.1f}" y="116" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" fill="{t["text"]}" text-anchor="middle">{three}</text>'
            f'<text x="{cx:.1f}" y="129" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" fill="{col}" text-anchor="middle">#{pos} ({one})</text>'
            f'<text x="{cx:.1f}" y="154" font-family="{FONT_MONO}" font-size="8.2" fill="{t["text_muted"]}" text-anchor="middle">@{esc(user)}</text>'
            f"</g>"
        )

    next_x = x0 + len(visible) * step
    chain_svg.append(
        f'<g class="{p}-slot">'
        f'<rect x="{next_x - 24:.1f}" y="64" width="48" height="20" rx="5" fill="{t["gfp_bg"]}" stroke="{t["gfp"]}" stroke-dasharray="3 2"/>'
        f'<text x="{next_x:.1f}" y="77.5" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" fill="{t["gfp"]}" text-anchor="middle">???</text>'
        f'<circle cx="{next_x:.1f}" cy="118" r="22" fill="{t["gfp_bg"]}" fill-opacity="0.55" stroke="{t["gfp"]}" stroke-width="1.8" stroke-dasharray="4 3"/>'
        f'<text x="{next_x:.1f}" y="116" font-family="{FONT_MONO}" font-size="11" font-weight="800" fill="{t["gfp"]}" text-anchor="middle">+AA</text>'
        f'<text x="{next_x:.1f}" y="128" font-family="{FONT_MONO}" font-size="7.6" fill="{t["gfp"]}" text-anchor="middle">A-Site</text>'
        f'<text x="{next_x:.1f}" y="154" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" fill="{t["gfp"]}" text-anchor="middle">YOUR TURN</text>'
        f"</g>"
    )

    # Recent Guestbook Notes Strip: username truncated to [:14] (x=132..218) -> 36px clean air before note at x=256!
    notes_svg = []
    latest_3 = list(reversed(entries[-3:]))
    for idx, entry in enumerate(latest_3):
        ny = 200 + idx * 24
        codon = entry["codon"]
        _, three, _, prop, _ = CODON_TABLE.get(codon, ("X", "Xaa", "Unknown", "polar", 110.0))
        col = aa_color(prop, t)
        user_short = str(entry.get("user", "lab"))[:14]
        notes_svg.append(
            f'<rect x="28" y="{ny - 13}" width="944" height="20" rx="5" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="0.7"/>'
            f'<text x="40" y="{ny}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" fill="{col}">{codon} → {three}</text>'
            f'<text x="132" y="{ny}" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" fill="{t["text"]}">@{esc(user_short)}</text>'
            f'<text x="256" y="{ny}" font-family="{FONT_SANS}" font-size="9.8" fill="{t["text_muted"]}">&quot;{esc(entry.get("note",""))}&quot;</text>'
            f'<text x="960" y="{ny}" font-family="{FONT_MONO}" font-size="8.4" fill="{t["text_dim"]}" text-anchor="end">{esc(entry.get("date",""))}</text>'
        )

    css = f"""
    .{p}-res {{
      animation: {p}-bob 3.4s ease-in-out infinite alternate;
    }}
    @keyframes {p}-bob {{
      0%   {{ transform: translateY(0px); }}
      100% {{ transform: translateY(-2.5px); }}
    }}
    .{p}-slot {{
      animation: {p}-pulse 2.2s ease-in-out infinite;
    }}
    @keyframes {p}-pulse {{
      0%, 100% {{ opacity: 0.65; }}
      50%      {{ opacity: 1.0; }}
    }}
    """

    body = f"""{standard_defs(t, p)}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <text x="28" y="30" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['violet']}" letter-spacing="1">09 // SHARED COMMUNITY GENOME — &quot;ADD A CODON&quot; GUESTBOOK</text>
  <text x="972" y="30" font-family="{FONT_MONO}" font-size="9.8" fill="{t['text_dim']}" text-anchor="end">{esc(state['protein_name'])} • {total_aa} aa • {mw_da:.0f} Da • GC {gc_pct:.1f}%</text>
  <line x1="28" y1="42" x2="972" y2="42" stroke="{t['border']}" stroke-width="1"/>

  {"".join(chain_svg)}

  <text x="28" y="179" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" fill="{t['dapi']}" letter-spacing="0.7">LATEST INCORPORATED RESIDUES</text>
  {"".join(notes_svg)}

  <text x="28" y="276" font-family="{FONT_MONO}" font-size="8.8" fill="{t['text_dim']}">Click a codon button below to open a pre-filled GitHub Issue — stop codons (UAA/UAG/UGA) are blocked by read-through protection!</text>
"""
    return svg_wrap(w, h, body, title="Shared Community Genome Polypeptide Guestbook", css=css)


def update_readme_table(state: dict[str, Any]) -> None:
    if not README_PATH.exists():
        return
    content = README_PATH.read_text(encoding="utf-8")
    start_tag = "<!-- COMMUNITY_GENOME:START -->"
    end_tag = "<!-- COMMUNITY_GENOME:END -->"
    if start_tag not in content or end_tag not in content:
        return

    entries = state.get("entries", [])
    rows = [
        "| Pos | Codon | Amino Acid | Contributor | Lab Note |",
        "| :---: | :---: | :---: | :--- | :--- |",
    ]
    recent_entries = entries[-8:]
    offset = len(entries) - len(recent_entries)
    for idx, e in enumerate(recent_entries):
        pos = offset + idx + 1
        c = e["codon"]
        one, three, full, _, _ = CODON_TABLE.get(c, ("X", "Xaa", "Unknown", "polar", 110.0))
        user = re.sub(r"[^A-Za-z0-9_-]", "", str(e.get("user", "lab")))
        note = _sanitize_note(str(e.get("note", "")))
        rows.append(f"| `#{pos}` | `{c}` | **{three}** ({one}) — {full} | [@{user}](https://github.com/{user}) | {note} |")

    block = f"{start_tag}\n" + "\n".join(rows) + f"\n{end_tag}"
    pattern = re.compile(re.escape(start_tag) + r".*?" + re.escape(end_tag), re.DOTALL)
    # Callable lambda prevents re.sub backslash group-reference injection!
    write_lf(README_PATH, pattern.sub(lambda _: block, content))


def render_all(state: dict[str, Any]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for th in ("dark", "light"):
        svg = build_community_genome_svg(state, th)
        path = OUT_DIR / f"community-genome-{th}.svg"
        write_lf(path, svg)
        print(f"Wrote {path.relative_to(ROOT)} ({len(svg):,} bytes)")
    update_readme_table(state)


def _write_gh_output(key: str, value: str) -> None:
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if not gh_out or not value:
        return
    delim = f"EOF_{secrets.token_hex(8)}"
    with open(gh_out, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"{key}<<{delim}\n{value}\n{delim}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Community Genome Codon Guestbook manager")
    parser.add_argument("--init", action="store_true", help="Ensure state exists and render SVGs")
    parser.add_argument("--add", action="store_true", help="Add codon from ISSUE_TITLE / ISSUE_BODY / ISSUE_AUTHOR")
    args = parser.parse_args()

    state = load_state()
    reply_msg = ""
    if args.add:
        ok, reply_msg = add_codon_from_issue(
            state,
            os.environ.get("ISSUE_TITLE", ""),
            os.environ.get("ISSUE_BODY", ""),
            os.environ.get("ISSUE_AUTHOR", "visitor"),
        )
        print(("OK: " if ok else "REJECTED: ") + reply_msg)
        if ok:
            save_state(state)
            render_all(state)
    else:
        save_state(state)
        render_all(state)

    _write_gh_output("reply_message", reply_msg)


if __name__ == "__main__":
    main()
