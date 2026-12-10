"""Resilient zero-dependency GitHub profile & contribution data fetcher.

3-tier fallback strategy:
  1. GitHub GraphQL API with GH_PAT (if provided — supports private contributions)
  2. GitHub GraphQL API with default GITHUB_TOKEN (if authorized for public counts)
  3. Public GitHub contributions HTML + REST API (works with zero secrets)
  4. Clean deterministic UTC fallback if offline or rate-limited
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import urllib.request
from typing import Any

DEFAULT_USER = "Yahtigin"


def _utc_today() -> dt.date:
    return dt.datetime.now(dt.timezone.utc).date()


def _http_get(url: str, headers: dict[str, str] | None = None, timeout: int = 15) -> str:
    hdrs = {"User-Agent": "yahtigin-molbio-profile-sync"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: int = 15) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _fetch_contributions_graphql(username: str, token: str) -> tuple[list[dict[str, Any]], int] | None:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    try:
        res = _http_post_json(
            "https://api.github.com/graphql",
            {"query": query, "variables": {"login": username}},
            {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "yahtigin-molbio-profile-sync",
            },
        )
        cal = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        by_date: dict[str, dict[str, Any]] = {}
        for week in cal["weeks"]:
            for d in week["contributionDays"]:
                by_date[d["date"]] = {
                    "date": d["date"],
                    "level": level_map.get(d["contributionLevel"], 0),
                    "count": int(d["contributionCount"]),
                }
        days = [by_date[k] for k in sorted(by_date)]
        return days, int(cal["totalContributions"])
    except Exception:
        return None


def _fetch_contributions_public_html(username: str) -> tuple[list[dict[str, Any]], int] | None:
    try:
        html = _http_get(f"https://github.com/users/{username}/contributions")
        matches = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html)
        if not matches:
            matches = [(d, lvl) for lvl, d in re.findall(r'data-level="(\d)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html)]
        if not matches:
            return None
        # Deduplicate by date and sort chronologically
        by_date: dict[str, dict[str, Any]] = {}
        for d, lvl in matches:
            by_date[d] = {"date": d, "level": int(lvl), "count": int(lvl)}
        days = [by_date[k] for k in sorted(by_date)]
        total_m = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html)
        total = int(total_m.group(1).replace(",", "")) if total_m else sum(d["level"] for d in days)
        return days, total
    except Exception:
        return None


def _fallback_contributions() -> tuple[list[dict[str, Any]], int]:
    today = _utc_today()
    start = today - dt.timedelta(days=364)
    days = []
    for i in range(365):
        d = start + dt.timedelta(days=i)
        lvl = 2 if i in (360, 362, 364) else 0
        days.append({"date": d.isoformat(), "level": lvl, "count": lvl})
    return days, sum(d["count"] for d in days)


def _compute_streaks(days: list[dict[str, Any]]) -> tuple[int, int, int]:
    active_days = sum(1 for d in days if d["level"] > 0)
    longest = 0
    run = 0
    for d in days:
        if d["level"] > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    current = 0
    rev = list(reversed(days))
    start_idx = 1 if (len(rev) > 1 and rev[0]["level"] == 0 and rev[1]["level"] > 0) else 0
    for d in rev[start_idx:]:
        if d["level"] > 0:
            current += 1
        else:
            break
    return active_days, current, longest


def fetch_github_telemetry(username: str | None = None) -> dict[str, Any]:
    user = username or os.environ.get("GITHUB_USERNAME") or DEFAULT_USER
    pat = os.environ.get("GH_PAT", "").strip()
    gh_token = os.environ.get("GITHUB_TOKEN", "").strip()
    api_token = pat or gh_token

    # 1. Contributions: PAT GraphQL -> GITHUB_TOKEN GraphQL -> Public HTML -> Fallback
    contrib_res = None
    source = "fallback"
    if pat:
        contrib_res = _fetch_contributions_graphql(user, pat)
        if contrib_res:
            source = "graphql-pat"
    if not contrib_res and gh_token:
        contrib_res = _fetch_contributions_graphql(user, gh_token)
        if contrib_res:
            source = "graphql-token"
    if not contrib_res:
        contrib_res = _fetch_contributions_public_html(user)
        if contrib_res:
            source = "public-calendar"
    if not contrib_res:
        contrib_res = _fallback_contributions()
        source = "fallback"

    days, total_contribs = contrib_res
    active_days, current_streak, longest_streak = _compute_streaks(days)

    # 2. User profile & repos via REST API
    rest_headers = {"Accept": "application/vnd.github+json"}
    if api_token:
        rest_headers["Authorization"] = f"Bearer {api_token}"

    profile: dict[str, Any] = {
        "login": user,
        "public_repos": 1,
        "followers": 2,
        "following": 5,
        "created_at": "2023-06-20T10:33:25Z",
    }
    repos: list[dict[str, Any]] = []
    try:
        profile = json.loads(_http_get(f"https://api.github.com/users/{user}", rest_headers))
    except Exception:
        pass
    try:
        repos = json.loads(_http_get(f"https://api.github.com/users/{user}/repos?per_page=100&sort=updated", rest_headers))
    except Exception:
        pass

    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos if isinstance(r, dict))
    total_forks = sum(int(r.get("forks_count", 0)) for r in repos if isinstance(r, dict))
    lang_counts: dict[str, int] = {}
    for r in repos:
        if isinstance(r, dict) and r.get("language"):
            lang = str(r["language"])
            lang_counts[lang] = lang_counts.get(lang, 0) + 1

    created_str = str(profile.get("created_at", "2023-06-20T00:00:00Z"))[:10]
    try:
        created_date = dt.date.fromisoformat(created_str)
        years_active = max(0.1, (_utc_today() - created_date).days / 365.25)
    except Exception:
        years_active = 3.0

    recent_84 = days[-84:] if len(days) >= 84 else days
    weekly_sums = []
    for i in range(0, len(recent_84), 7):
        chunk = recent_84[i : i + 7]
        weekly_sums.append(sum(max(d["level"], d["count"]) for d in chunk))

    return {
        "username": profile.get("login", user),
        "source": source,
        "fetched_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "days": days,
        "total_contributions": total_contribs,
        "active_days": active_days,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "public_repos": int(profile.get("public_repos", len(repos) or 1)),
        "followers": int(profile.get("followers", 0)),
        "following": int(profile.get("following", 0)),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "years_active": round(years_active, 1),
        "created_date": created_str,
        "languages": lang_counts,
        "weekly_sums": weekly_sums,
    }


if __name__ == "__main__":
    data = fetch_github_telemetry()
    summary = {k: v for k, v in data.items() if k != "days"}
    summary["days_count"] = len(data["days"])
    print(json.dumps(summary, indent=2))
