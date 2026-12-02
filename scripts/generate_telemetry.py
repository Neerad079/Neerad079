#!/usr/bin/env python3
"""Fetch GitHub contribution calendar and render Obsidian & Brushed Gold (#fcb700) 3D skyline (assets/activity.svg)."""

from __future__ import annotations

import json
import os
import re
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
DIGITS_JSON = Path(__file__).resolve().parent / "garamond_digits.json"

SERIF_BODY = "'Palatino Linotype', 'Book Antiqua', Palatino, Georgia, serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

GOLD = "#fcb700"
IVORY = "#edeae2"
MUTED = "#68655e"
GUTTER = "#383632"

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}

TOP_COLORS = ["#141414", "#3b2f10", "#75590c", "#b88706", "#fcb700"]
HEIGHTS = [2.0, 14.0, 26.0, 40.0, 56.0]


def shade_rgb(hex_color: str, factor: float) -> str:
    r = max(0, min(255, round(int(hex_color[1:3], 16) * factor)))
    g = max(0, min(255, round(int(hex_color[3:5], 16) * factor)))
    b = max(0, min(255, round(int(hex_color[5:7], 16) * factor)))
    return f"#{r:02x}{g:02x}{b:02x}"


def render_garamond_number(num_str: str, x: float, baseline_y: float, size_px: float, fill: str = GOLD) -> str:
    if not DIGITS_JSON.exists():
        return (
            f'<text x="{x}" y="{baseline_y}" fill="{fill}" font-family="{SERIF_BODY}" '
            f'font-size="{size_px}" font-weight="400">{escape(num_str)}</text>'
        )
    digits = json.loads(DIGITS_JSON.read_text(encoding="utf-8"))
    scale = size_px / 1000.0
    cur_x = x
    paths: list[str] = []
    for ch in num_str:
        info = digits.get(ch)
        if not info:
            continue
        if info["d"]:
            paths.append(
                f'<g transform="translate({cur_x:.2f},{baseline_y:.2f}) scale({scale:.5f})">'
                f'<path d="{info["d"]}" fill="{fill}" fill-rule="nonzero"/></g>'
            )
        cur_x += info["adv"] * scale
    return "\n  ".join(paths)


def fetch_graphql(username: str, token: str) -> tuple[int, list[tuple[date, int]]]:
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
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8"),
        headers={
            "User-Agent": "Neerad079-Skyline/3.0",
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")

    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    total = int(cal["totalContributions"])
    days: list[tuple[date, int]] = []
    for week in cal["weeks"]:
        for day in week["contributionDays"]:
            d_obj = date.fromisoformat(day["date"])
            lvl = LEVEL_MAP.get(day["contributionLevel"], 0)
            days.append((d_obj, lvl))
    if not days:
        raise RuntimeError("GraphQL returned zero contribution days.")
    return total, days


def fetch_contributions_html(username: str) -> tuple[int, list[tuple[date, int]], bool]:
    req = urllib.request.Request(
        f"https://github.com/users/{username}/contributions",
        headers={"User-Agent": "Mozilla/5.0"},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        html = resp.read().decode("utf-8", errors="replace")

    days: list[tuple[date, int]] = []
    for td_tag in re.findall(r"<td\b[^>]*>", html, flags=re.IGNORECASE):
        m_date = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', td_tag)
        m_lvl = re.search(r'data-level="(\d)"', td_tag)
        if m_date and m_lvl:
            days.append((date.fromisoformat(m_date.group(1)), int(m_lvl.group(1))))

    if not days:
        raise RuntimeError("Failed to parse contribution calendar days from GitHub HTML.")

    # Per-day tooltips ("5 contributions on March 3rd.") include private
    # contributions when "Private contributions" is enabled on the profile.
    counts = [int(n.replace(",", "")) for n in re.findall(r"([\d,]+)\s+contributions?\s+on\s", html)]
    m_total = re.search(r"([\d,]+)\s+contributions\s+in the last year", html)
    if m_total:
        total = int(m_total.group(1).replace(",", ""))
        has_exact_total = True
    elif counts:
        total = sum(counts)
        has_exact_total = True
    else:
        total = sum(1 for _, lvl in days if lvl > 0)
        has_exact_total = False

    return total, days, has_exact_total


def compute_stats(days: list[tuple[date, int]]) -> tuple[int, int, int]:
    active_days = sum(1 for _, lvl in days if lvl > 0)

    longest = 0
    running = 0
    for _, lvl in days:
        if lvl > 0:
            running += 1
            if running > longest:
                longest = running
        else:
            running = 0

    current = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx][1] == 0 and idx > 0:
        idx -= 1
    while idx >= 0 and days[idx][1] > 0:
        current += 1
        idx -= 1

    return active_days, longest, current


def pts_str(coords: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)


def build_skyline_svg(username: str, total: int, days: list[tuple[date, int]], total_label: str) -> str:
    w, h = 1200, 440
    days_sorted = sorted(days, key=lambda x: x[0])
    active_days, longest_streak, current_streak = compute_stats(days_sorted)

    first_d = days_sorted[0][0]
    first_sunday = first_d - timedelta(days=(first_d.weekday() + 1) % 7)

    ux, uy = 14.4, 4.2
    vx, vy = -9.2, 7.6
    fill_frac = 0.82

    raw_items: list[tuple[int, int, int]] = []
    for d_obj, lvl in days_sorted:
        week_idx = (d_obj - first_sunday).days // 7
        day_idx = (d_obj.weekday() + 1) % 7
        raw_items.append((week_idx, day_idx, max(0, min(4, lvl))))

    max_w = max(item[0] for item in raw_items)
    ox, oy = 380.0, 110.0

    rightmost = ox + (max_w + fill_frac) * ux
    if rightmost > 1185.0:
        ox -= (rightmost - 1185.0)
    leftmost = ox - 6 * abs(vx)
    if leftmost < 300.0:
        ox += (300.0 - leftmost)

    topmost = oy - max(HEIGHTS)
    if topmost < 20.0:
        oy += (20.0 - topmost)
    bottommost = oy + (max_w + fill_frac) * uy + (6 + fill_frac) * vy
    if bottommost > 425.0:
        oy -= (bottommost - 425.0)

    raw_items.sort(key=lambda item: (item[0] + item[1], item[1]))

    bars_svg: list[str] = []
    denom_w = max(1, max_w)
    for week_idx, day_idx, lvl in raw_items:
        bx = ox + week_idx * ux + day_idx * vx
        by = oy + week_idx * uy + day_idx * vy

        p0 = (bx, by)
        p1 = (bx + fill_frac * ux, by + fill_frac * uy)
        p2 = (bx + fill_frac * ux + fill_frac * vx, by + fill_frac * uy + fill_frac * vy)
        p3 = (bx + fill_frac * vx, by + fill_frac * vy)

        top_col = TOP_COLORS[lvl]
        if lvl == 0:
            bars_svg.append(f'  <polygon points="{pts_str([p0, p1, p2, p3])}" fill="{top_col}"/>')
            continue

        bh = HEIGHTS[lvl]
        t0 = (p0[0], p0[1] - bh)
        t1 = (p1[0], p1[1] - bh)
        t2 = (p2[0], p2[1] - bh)
        t3 = (p3[0], p3[1] - bh)

        front_col = shade_rgb(top_col, 0.62)
        right_col = shade_rgb(top_col, 0.42)

        delay = max(0.01, min(0.85, round(0.6 * week_idx / denom_w, 3)))
        kt = f"0;{delay};1"

        final_front = pts_str([p3, p2, t2, t3])
        flat_front = pts_str([p3, p2, p2, p3])

        final_right = pts_str([p1, p2, t2, t1])
        flat_right = pts_str([p1, p2, p2, p1])

        final_top = pts_str([t0, t1, t2, t3])
        flat_top = pts_str([p0, p1, p2, p3])

        bars_svg.append(
            f'  <polygon points="{final_front}" fill="{front_col}">'
            f'<animate attributeName="points" values="{flat_front};{flat_front};{final_front}" keyTimes="{kt}" dur="2.4s" fill="freeze" begin="0s"/>'
            f"</polygon>"
        )
        bars_svg.append(
            f'  <polygon points="{final_right}" fill="{right_col}">'
            f'<animate attributeName="points" values="{flat_right};{flat_right};{final_right}" keyTimes="{kt}" dur="2.4s" fill="freeze" begin="0s"/>'
            f"</polygon>"
        )
        bars_svg.append(
            f'  <polygon points="{final_top}" fill="{top_col}">'
            f'<animate attributeName="points" values="{flat_top};{flat_top};{final_top}" keyTimes="{kt}" dur="2.4s" fill="freeze" begin="0s"/>'
            f"</polygon>"
        )

    synced = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    total_svg = render_garamond_number(str(total), 40.0, 140.0, 74.0, fill=GOLD)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" role="img" aria-label="3D isometric contribution skyline for {escape(username)}: {total} contributions in the last 12 months">
  <title>3D isometric contribution skyline for {escape(username)}</title>
  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="#000000" stroke="#1f1f1f"/>

  <!-- Left telemetry column -->
  <text x="40" y="60" fill="{MUTED}" font-family="{MONO}" font-size="11" letter-spacing="2.5">{escape(total_label)}</text>
  {total_svg}

  <text x="40" y="200" fill="{MUTED}" font-family="{MONO}" font-size="10.5" letter-spacing="2">LONGEST STREAK</text>
  <text x="40" y="226" fill="{IVORY}" font-family="{SERIF_BODY}" font-size="22">{longest_streak} days</text>

  <text x="40" y="256" fill="{MUTED}" font-family="{MONO}" font-size="10.5" letter-spacing="2">CURRENT STREAK</text>
  <text x="40" y="282" fill="{IVORY}" font-family="{SERIF_BODY}" font-size="22">{current_streak} days</text>

  <text x="40" y="312" fill="{MUTED}" font-family="{MONO}" font-size="10.5" letter-spacing="2">ACTIVE DAYS</text>
  <text x="40" y="338" fill="{IVORY}" font-family="{SERIF_BODY}" font-size="22">{active_days} days</text>

  <text x="40" y="404" fill="{GUTTER}" font-family="{MONO}" font-size="10">synced {escape(synced)} · @{escape(username)}</text>

  <!-- 3D isometric skyline -->
{chr(10).join(bars_svg)}
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    username = os.environ.get("GITHUB_USERNAME", "Neerad079").strip() or "Neerad079"
    token = os.environ.get("GITHUB_TOKEN", "").strip() or None

    total: int | None = None
    days: list[tuple[date, int]] | None = None
    total_label = "CONTRIBUTIONS · LAST 12 MONTHS"

    # Public profile calendar first: the Actions GITHUB_TOKEN only sees public
    # contributions via GraphQL, so it undercounts when private ones are shown.
    try:
        total, days, has_exact_total = fetch_contributions_html(username)
        if not has_exact_total:
            if token:
                raise RuntimeError("no exact total in HTML")
            total_label = "ACTIVE DAYS · LAST 12 MONTHS"
    except Exception as exc:
        print(f"HTML calendar failed ({exc}); falling back to GraphQL.")
        days = None

    if days is None:
        if not token:
            raise RuntimeError("No contribution data source available.")
        total, days = fetch_graphql(username, token)

    svg = build_skyline_svg(username, total, days, total_label)
    out = ASSETS_DIR / "activity.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"Wrote {out} ({out.stat().st_size} bytes, total={total}, days={len(days)})")


if __name__ == "__main__":
    main()
