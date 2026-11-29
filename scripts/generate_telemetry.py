#!/usr/bin/env python3
"""Fetch live GitHub metrics for Neerad079 and render dark/light telemetry SVGs."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

SANS_FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO_FONT = "'Cascadia Code', 'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES = {
    "dark": {
        "bg_card": "#0e0e13",
        "bg_elevated": "#14141c",
        "border": "#22222e",
        "border_hi": "#323244",
        "text_primary": "#ffffff",
        "text_secondary": "#d1d5db",
        "text_muted": "#8b929e",
        "text_subtle": "#5c6370",
        "accent_red": "#f9452d",
        "accent_lime": "#c7ff97",
        "accent_cyan": "#38bdf8",
        "accent_amber": "#f59e0b",
    },
    "light": {
        "bg_card": "#ffffff",
        "bg_elevated": "#f3f4f6",
        "border": "#e2e4e9",
        "border_hi": "#cbd0d8",
        "text_primary": "#0b0c10",
        "text_secondary": "#374151",
        "text_muted": "#5b6270",
        "text_subtle": "#8b929e",
        "accent_red": "#e0351d",
        "accent_lime": "#16a34a",
        "accent_cyan": "#0284c7",
        "accent_amber": "#d97706",
    },
}

LANG_COLORS = {
    "Java": "#f9452d",
    "JavaScript": "#f59e0b",
    "TypeScript": "#38bdf8",
    "CSS": "#a855f7",
    "HTML": "#fb7185",
    "Python": "#c7ff97",
    "Dockerfile": "#0ea5e9",
    "Shell": "#10b981",
    "C++": "#6366f1",
    "C": "#64748b",
}
FALLBACK_PALETTE = ["#f9452d", "#38bdf8", "#c7ff97", "#f59e0b", "#a855f7", "#64748b"]


def http_json(url: str, token: str | None = None, payload: dict | None = None) -> dict | list:
    headers = {
        "User-Agent": "Neerad079-Profile-Telemetry/1.0",
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_streaks(weeks: list[dict]) -> tuple[int, int]:
    days: list[tuple[str, int]] = []
    for week in weeks:
        for d in week.get("contributionDays", []):
            days.append((d["date"], int(d["contributionCount"])))
    days.sort(key=lambda x: x[0])

    longest = 0
    running = 0
    for _, count in days:
        if count > 0:
            running += 1
            if running > longest:
                longest = running
        else:
            running = 0

    current = 0
    if days:
        idx = len(days) - 1
        # Allow today (last element) to be 0 if day isn't finished yet
        if days[idx][1] == 0 and idx > 0:
            idx -= 1
        while idx >= 0 and days[idx][1] > 0:
            current += 1
            idx -= 1
    return current, longest


def fetch_graphql(username: str, token: str) -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
          totalCount
          nodes {
            name
            stargazerCount
            pushedAt
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name color }
              }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
                date
              }
            }
          }
        }
      }
    }
    """
    res = http_json(
        "https://api.github.com/graphql",
        token=token,
        payload={"query": query, "variables": {"login": username}},
    )
    if "errors" in res:
        raise RuntimeError(f"GraphQL errors: {res['errors']}")

    user = res["data"]["user"]
    repos = user["repositories"]["nodes"]
    public_repos = int(user["repositories"]["totalCount"])
    total_stars = sum(int(r["stargazerCount"]) for r in repos)

    lang_bytes: dict[str, int] = {}
    for r in repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_bytes[name] = lang_bytes.get(name, 0) + int(edge["size"])

    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    yearly_contribs = int(cal["totalContributions"])
    current_streak, longest_streak = compute_streaks(cal["weeks"])

    return {
        "mode": "graphql",
        "public_repos": public_repos,
        "total_stars": total_stars,
        "yearly_contribs": yearly_contribs,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "lang_bytes": lang_bytes,
    }


def fetch_rest(username: str) -> dict:
    user = http_json(f"https://api.github.com/users/{username}")
    repos = http_json(f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated")

    owned = [r for r in repos if not r.get("fork")]
    public_repos = int(user.get("public_repos", len(owned)))
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in owned)

    current_year = str(datetime.now(timezone.utc).year)
    active_year = sum(1 for r in owned if str(r.get("pushed_at", "")).startswith(current_year))

    lang_bytes: dict[str, int] = {}
    rate_limited = False
    for r in owned:
        if not rate_limited:
            try:
                langs = http_json(r["languages_url"])
                if isinstance(langs, dict):
                    for lname, lbytes in langs.items():
                        lang_bytes[lname] = lang_bytes.get(lname, 0) + int(lbytes)
                    continue
            except urllib.error.HTTPError as err:
                if err.code in (403, 429):
                    rate_limited = True
            except Exception:
                pass
        primary = r.get("language")
        if primary:
            lang_bytes[primary] = lang_bytes.get(primary, 0) + 10000

    return {
        "mode": "rest",
        "public_repos": public_repos,
        "total_stars": total_stars,
        "active_year": active_year,
        "lang_bytes": lang_bytes,
    }


def build_stats_svg(t: dict, mode: str, username: str, metrics: dict) -> str:
    w, h = 880, 224
    lang_bytes: dict[str, int] = metrics["lang_bytes"]
    total_bytes = sum(lang_bytes.values()) or 1

    sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)
    top = sorted_langs[:5]
    rest_sum = sum(v for _, v in sorted_langs[5:])
    if rest_sum > 0:
        top.append(("Other", rest_sum))

    lang_items = []
    for idx, (name, val) in enumerate(top):
        pct = (val / total_bytes) * 100.0
        color = LANG_COLORS.get(name, FALLBACK_PALETTE[idx % len(FALLBACK_PALETTE)])
        if mode == "light" and color == "#c7ff97":
            color = "#16a34a"
        lang_items.append((name, pct, color))

    primary_lang = lang_items[0][0] if lang_items else "Java"

    if metrics["mode"] == "graphql":
        tiles = [
            ("PUBLIC REPOS", str(metrics["public_repos"]), t["accent_cyan"]),
            ("YEARLY CONTRIBS", str(metrics["yearly_contribs"]), t["accent_lime"]),
            ("TOTAL STARS", str(metrics["total_stars"]), t["accent_amber"]),
            ("LONGEST STREAK", f"{metrics['longest_streak']}d", t["accent_red"]),
        ]
    else:
        tiles = [
            ("PUBLIC REPOS", str(metrics["public_repos"]), t["accent_cyan"]),
            ("ACTIVE IN 2026", str(metrics["active_year"]), t["accent_lime"]),
            ("TOTAL STARS", str(metrics["total_stars"]), t["accent_amber"]),
            ("PRIMARY LANG", primary_lang, t["accent_red"]),
        ]

    # Left card: 2x2 stat tiles
    tile_svgs = []
    tile_coords = [(20, 56), (212, 56), (20, 128), (212, 128)]
    for (tx, ty), (label, val, acc) in zip(tile_coords, tiles):
        tile_svgs.append(
            f'  <rect x="{tx}" y="{ty}" width="182" height="60" rx="10" fill="{t["bg_elevated"]}" stroke="{t["border_hi"]}" stroke-width="1.1"/>\n'
            f'  <rect x="{tx}" y="{ty + 12}" width="3" height="36" rx="1.5" fill="{acc}"/>\n'
            f'  <text x="{tx + 14}" y="{ty + 21}" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="0.8">{escape(label)}</text>\n'
            f'  <text x="{tx + 14}" y="{ty + 47}" fill="{t["text_primary"]}" font-family="{SANS_FONT}" font-size="22" font-weight="800">{escape(val)}</text>'
        )

    # Right card: Segmented bar + 2-col legend
    bar_x, bar_y, bar_w, bar_h = 454, 62, 402, 14
    bar_segments = []
    cur_x = float(bar_x)
    for idx, (name, pct, color) in enumerate(lang_items):
        seg_w = (pct / 100.0) * bar_w
        if idx == len(lang_items) - 1:
            seg_w = (bar_x + bar_w) - cur_x
        bar_segments.append(
            f'  <rect x="{cur_x:.2f}" y="{bar_y}" width="{max(seg_w, 2.0):.2f}" height="{bar_h}" fill="{color}"/>'
        )
        cur_x += seg_w

    legend_svgs = []
    for idx, (name, pct, color) in enumerate(lang_items):
        col = idx % 2
        row = idx // 2
        lx = 456 + col * 204
        ly = 104 + row * 32
        legend_svgs.append(
            f'  <circle cx="{lx + 5}" cy="{ly}" r="5" fill="{color}"/>\n'
            f'  <text x="{lx + 18}" y="{ly + 4}" fill="{t["text_primary"]}" font-family="{MONO_FONT}" font-size="11.5" font-weight="700">{escape(name)}</text>\n'
            f'  <text x="{lx + 182}" y="{ly + 4}" text-anchor="end" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="11">{pct:.1f}%</text>'
        )

    synced = datetime.now(timezone.utc).strftime("%Y-%m-%d UTC")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" role="img">
  <defs>
    <clipPath id="lang-bar-clip-{mode}">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7"/>
    </clipPath>
    <linearGradient id="bar-sheen-{mode}" x1="-30%" y1="0%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
      <animate attributeName="x1" values="-30%;130%" dur="4.6s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="0%;160%" dur="4.6s" repeatCount="indefinite"/>
    </linearGradient>
  </defs>

  <!-- Left Card: Live Telemetry -->
  <rect x="1" y="1" width="414" height="{h - 2}" rx="14" fill="{t["bg_card"]}" stroke="{t["border"]}" stroke-width="1.4"/>
  <circle cx="24" cy="27" r="4" fill="{t["accent_lime"]}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <text x="36" y="31" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" letter-spacing="0.9">LIVE TELEMETRY // @{escape(username.upper())}</text>
{chr(10).join(tile_svgs)}
  <text x="22" y="207" fill="{t["text_subtle"]}" font-family="{MONO_FONT}" font-size="9.5">SYNCED {escape(synced)}</text>
  <text x="394" y="207" text-anchor="end" fill="{t["text_subtle"]}" font-family="{MONO_FONT}" font-size="9.5">SELF-HOSTED SVG</text>

  <!-- Right Card: Language Distribution -->
  <rect x="431" y="1" width="448" height="{h - 2}" rx="14" fill="{t["bg_card"]}" stroke="{t["border"]}" stroke-width="1.4"/>
  <circle cx="454" cy="27" r="4" fill="{t["accent_cyan"]}"/>
  <text x="466" y="31" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" letter-spacing="0.9">LANGUAGE DISTRIBUTION // OWNED REPOS</text>

  <g clip-path="url(#lang-bar-clip-{mode})">
{chr(10).join(bar_segments)}
    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="url(#bar-sheen-{mode})"/>
  </g>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7" stroke="{t["border_hi"]}" stroke-width="1"/>

{chr(10).join(legend_svgs)}

  <text x="456" y="207" fill="{t["text_subtle"]}" font-family="{MONO_FONT}" font-size="9.5">EXCLUDES FORKS · WEIGHTED BY CODE BYTES</text>
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    username = os.environ.get("GITHUB_USERNAME", "Neerad079").strip() or "Neerad079"
    token = os.environ.get("GITHUB_TOKEN", "").strip() or None

    metrics: dict | None = None
    if token:
        try:
            metrics = fetch_graphql(username, token)
        except Exception as exc:
            print(f"GraphQL fallback to REST due to: {exc}")

    if metrics is None:
        metrics = fetch_rest(username)

    for mode, theme in THEMES.items():
        svg = build_stats_svg(theme, mode, username, metrics)
        out = ASSETS_DIR / f"stats-{mode}.svg"
        out.write_text(svg, encoding="utf-8")
        print(f"Wrote {out}")

    print(f"Telemetry summary ({metrics['mode']}): {metrics}")


if __name__ == "__main__":
    main()
