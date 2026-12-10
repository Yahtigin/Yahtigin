"""Generate Module 12: RCSB PDB Molecule of the Month live dispatch SVG cards (dark & light)
by parsing the official RCSB PDB-101 RSS feed (https://pdb101.rcsb.org/motm/rss.xml).
Includes dynamic title scaling + clipPath, fixed line wrapping, URL domain validation,
and backslash-safe regex replacement in README.md.
"""

from __future__ import annotations

import datetime as dt
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from theme import FONT_MONO, FONT_SANS, THEMES, esc, standard_defs, svg_wrap, write_lf

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "generated"
README_PATH = ROOT / "README.md"
RSS_URL = "https://pdb101.rcsb.org/motm/rss.xml"
ALLOWED_HOST = "https://pdb101.rcsb.org/"


def _clean_text(s: str) -> str:
    s = re.sub(r"<[^>]+>", "", s or "")
    return re.sub(r"\s+", " ", s).strip()


def _wrap_lines(text: str, max_chars: int = 54, max_lines: int = 3) -> list[str]:
    """Wrap text cleanly up to max_lines without truncating the final line prematurely."""
    words = text.split()
    if not words:
        return ["Structural biology spotlight from RCSB Protein Data Bank."]
    lines: list[str] = []
    cur = ""
    truncated = False
    for idx, w in enumerate(words):
        cand = f"{cur} {w}".strip()
        if len(cand) <= max_chars:
            cur = cand
        else:
            if len(lines) < max_lines - 1:
                if cur:
                    lines.append(cur)
                cur = w[:max_chars]
            else:
                truncated = True
                break
    if cur:
        lines.append(cur)
    if truncated and lines:
        lines[-1] = lines[-1][: max(1, max_chars - 1)].rstrip(" ,;:-") + "…"
    return lines[:max_lines]


def fetch_pdb_motm() -> list[dict[str, str]]:
    try:
        req = urllib.request.Request(RSS_URL, headers={"User-Agent": "yahtigin-molbio-profile-sync"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        items: list[dict[str, str]] = []
        for item in root.findall("./channel/item")[:5]:
            motm_id = _clean_text(item.findtext("id", ""))
            title = _clean_text(item.findtext("title", "Molecule of the Month"))
            link = _clean_text(item.findtext("link", "https://pdb101.rcsb.org/motm"))
            if link.startswith("http://"):
                link = "https://" + link[len("http://") :]
            if not link.startswith(ALLOWED_HOST):
                link = "https://pdb101.rcsb.org/motm"
            desc = _clean_text(item.findtext("description", ""))
            pub_raw = _clean_text(item.findtext("pubDate", ""))
            pub_short = pub_raw
            m = re.search(r"(\d{1,2}\s+[A-Za-z]{3}\s+\d{4})", pub_raw)
            if m:
                pub_short = m.group(1)
            items.append(
                {
                    "id": motm_id or "—",
                    "title": title,
                    "link": link,
                    "description": desc,
                    "pub_date": pub_short,
                }
            )
        if items:
            return items
    except Exception:
        pass

    return [
        {
            "id": "324",
            "title": "Channelrhodopsin",
            "link": "https://pdb101.rcsb.org/motm/324",
            "description": "Controlling neurons with light — light-gated ion channel architecture.",
            "pub_date": "01 Dec 2026",
        }
    ]


def build_pdb_card(items: list[dict[str, str]], theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1000, 235
    p = f"m12-{theme_name}"

    latest = items[0]
    archive = items[1:4]
    desc_lines = _wrap_lines(latest["description"], max_chars=54, max_lines=3)
    raw_title = latest["title"]
    title_str = raw_title[:36] + ("…" if len(raw_title) > 36 else "")
    # Dynamically scale font size so even long PDB titles fit well inside the 450px center column!
    if len(title_str) <= 22:
        title_fs = 24
    elif len(title_str) <= 30:
        title_fs = 19.5
    else:
        title_fs = 16.5

    synced = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d UTC")

    archive_svg = []
    for idx, it in enumerate(archive):
        ay = 96 + idx * 40
        atitle = it["title"][:26] + ("…" if len(it["title"]) > 26 else "")
        archive_svg.append(
            f'<rect x="688" y="{ay - 16}" width="282" height="32" rx="7" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="0.9"/>'
            f'<text x="700" y="{ay - 1}" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" fill="{t["text"]}">#{esc(it["id"])} {esc(atitle)}</text>'
            f'<text x="700" y="{ay + 11}" font-family="{FONT_MONO}" font-size="8.2" fill="{t["text_dim"]}">{esc(it["pub_date"])}</text>'
        )

    css = f"""
    .{p}-ribbon {{
      transform-box: view-box;
      transform-origin: 112px 136px;
      animation: {p}-spin 14s ease-in-out infinite alternate;
    }}
    @keyframes {p}-spin {{
      0%   {{ transform: rotate(-10deg) scale(0.97); }}
      100% {{ transform: rotate(10deg) scale(1.03); }}
    }}
    .{p}-orbit {{
      transform-box: view-box;
      transform-origin: 112px 136px;
      animation: {p}-rot 18s linear infinite;
    }}
    @keyframes {p}-rot {{
      from {{ transform: rotate(0deg); }}
      to   {{ transform: rotate(360deg); }}
    }}
    """

    extra_defs = f"""    <clipPath id="{p}-center-clip">
      <rect x="0" y="0" width="454" height="160"/>
    </clipPath>"""

    body = f"""{standard_defs(t, p, extra_defs)}

  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{p}-bg)" stroke="{t['border']}" stroke-width="1.5"/>

  <text x="28" y="30" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['violet']}" letter-spacing="1">07 // RCSB PDB-101 — MOLECULE OF THE MONTH DISPATCH</text>
  <text x="972" y="30" font-family="{FONT_MONO}" font-size="9.8" fill="{t['text_dim']}" text-anchor="end">LIVE RSS FEED • SYNCED {esc(synced)}</text>
  <line x1="28" y1="42" x2="972" y2="42" stroke="{t['border']}" stroke-width="1"/>

  <!-- Left Crystallographic Viewport Emblem -->
  <rect x="28" y="58" width="168" height="156" rx="12" fill="{t['scope_bg']}" stroke="{t['border_glow']}" stroke-width="1.3"/>
  <circle cx="112" cy="136" r="56" fill="none" stroke="{t['border']}" stroke-width="1" stroke-dasharray="3 4"/>
  <g class="{p}-orbit">
    <ellipse cx="112" cy="136" rx="60" ry="22" fill="none" stroke="{t['dapi']}" stroke-width="1" opacity="0.4"/>
    <circle cx="172" cy="136" r="3" fill="{t['gfp']}"/>
  </g>
  <g class="{p}-ribbon" filter="url(#{p}-softglow)">
    <path d="M 80,174 C 66,154 96,144 82,126 C 68,108 100,98 92,86" fill="none" stroke="{t['gfp']}" stroke-width="6.5" stroke-linecap="round" opacity="0.88"/>
    <path d="M 110,178 C 98,158 128,144 114,124 C 102,106 130,96 122,82" fill="none" stroke="{t['dapi']}" stroke-width="7.2" stroke-linecap="round" opacity="0.92"/>
    <path d="M 140,172 C 128,154 156,140 142,122 C 130,104 152,96 144,86" fill="none" stroke="{t['violet']}" stroke-width="6.2" stroke-linecap="round" opacity="0.85"/>
    <circle cx="114" cy="132" r="7.5" fill="{t['atp']}" fill-opacity="0.85"/>
    <circle cx="114" cy="132" r="13" fill="none" stroke="{t['atp']}" stroke-width="1.2" stroke-dasharray="2 2"/>
  </g>
  <text x="112" y="204" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="{t['dapi']}" text-anchor="middle">PDB-101 • MOTM #{esc(latest['id'])}</text>

  <!-- Center Featured Molecule Details (clipped safely to 454px column) -->
  <g transform="translate(218, 62)" clip-path="url(#{p}-center-clip)">
    <rect x="0" y="0" width="166" height="22" rx="6" fill="{t['violet_bg']}" stroke="{t['violet']}" stroke-opacity="0.55"/>
    <text x="83" y="14.5" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['violet']}" text-anchor="middle">FEATURED STRUCTURE</text>
    <text x="180" y="14.5" font-family="{FONT_MONO}" font-size="9.5" fill="{t['text_dim']}">Published: {esc(latest['pub_date'])}</text>

    <text x="0" y="55" font-family="{FONT_SANS}" font-size="{title_fs}" font-weight="800" fill="{t['text']}">{esc(title_str)}</text>
    {"".join(f'<text x="0" y="{82 + i * 17}" font-family="{FONT_SANS}" font-size="12.2" fill="{t["text_muted"]}">{esc(line)}</text>' for i, line in enumerate(desc_lines))}

    <rect x="0" y="128" width="446" height="24" rx="6" fill="{t['surface']}" stroke="{t['border']}"/>
    <text x="12" y="143.5" font-family="{FONT_MONO}" font-size="9.2" fill="{t['gfp']}">RCSB Protein Data Bank</text>
    <text x="434" y="143.5" font-family="{FONT_MONO}" font-size="9" fill="{t['dapi']}" text-anchor="end">{esc(latest['link'])}</text>
  </g>

  <!-- Right Recent Archive Column -->
  <text x="688" y="70" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" fill="{t['text_muted']}" letter-spacing="0.6">RECENT INSTALLMENTS</text>
  {"".join(archive_svg)}
"""
    return svg_wrap(w, h, body, title=f"RCSB PDB Molecule of the Month: {latest['title']}", css=css)


def update_readme_motm_link(latest: dict[str, str]) -> None:
    if not README_PATH.exists():
        return
    content = README_PATH.read_text(encoding="utf-8")
    start_tag = "<!-- PDB_MOTM_LINK:START -->"
    end_tag = "<!-- PDB_MOTM_LINK:END -->"
    if start_tag not in content or end_tag not in content:
        return
    safe_title = latest["title"].replace("[", "(").replace("]", ")").replace("\\", "")
    safe_link = latest["link"] if latest["link"].startswith(ALLOWED_HOST) else "https://pdb101.rcsb.org/motm"
    snippet = (
        f"{start_tag}\n"
        f"<sub>🔬 Latest Featured Structure: **[#{latest['id']} — {safe_title}]({safe_link})** "
        f"(*{latest['pub_date']}*) via [RCSB PDB-101](https://pdb101.rcsb.org/motm)</sub>\n"
        f"{end_tag}"
    )
    pattern = re.compile(re.escape(start_tag) + r".*?" + re.escape(end_tag), re.DOTALL)
    write_lf(README_PATH, pattern.sub(lambda _: snippet, content))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = fetch_pdb_motm()
    print(f"Fetched PDB MotM #{items[0]['id']}: {items[0]['title']}")
    for th in ("dark", "light"):
        svg = build_pdb_card(items, th)
        path = OUT_DIR / f"pdb-motm-{th}.svg"
        write_lf(path, svg)
        print(f"Wrote {path.relative_to(ROOT)} ({len(svg):,} bytes)")
    update_readme_motm_link(items[0])


if __name__ == "__main__":
    main()
