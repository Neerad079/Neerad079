#!/usr/bin/env python3
"""Generate dark and light theme native animated SVGs for Neerad079's GitHub Profile README."""

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

SANS_FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO_FONT = "'Cascadia Code', 'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES = {
    "dark": {
        "bg_outer": "#070709",
        "bg_card": "#0e0e13",
        "bg_elevated": "#14141c",
        "bg_chip": "#181822",
        "border": "#22222e",
        "border_hi": "#323244",
        "grid_dot": "#232332",
        "text_primary": "#ffffff",
        "text_secondary": "#d1d5db",
        "text_muted": "#8b929e",
        "text_subtle": "#5c6370",
        "accent_red": "#f9452d",
        "accent_lime": "#c7ff97",
        "accent_cyan": "#38bdf8",
        "accent_amber": "#f59e0b",
        "sheen_edge": "#ffffff",
        "sheen_mid": "#f9452d",
        "seam": "#050507",
        "glow_opacity": "0.18",
        "snake_dots": ["#14141c", "#1d3d29", "#2d6a4f", "#63b868", "#c7ff97"],
    },
    "light": {
        "bg_outer": "#fafafa",
        "bg_card": "#ffffff",
        "bg_elevated": "#f3f4f6",
        "bg_chip": "#eef0f4",
        "border": "#e2e4e9",
        "border_hi": "#cbd0d8",
        "grid_dot": "#dcdfe6",
        "text_primary": "#0b0c10",
        "text_secondary": "#374151",
        "text_muted": "#5b6270",
        "text_subtle": "#8b929e",
        "accent_red": "#e0351d",
        "accent_lime": "#16a34a",
        "accent_cyan": "#0284c7",
        "accent_amber": "#d97706",
        "sheen_edge": "#0b0c10",
        "sheen_mid": "#e0351d",
        "seam": "#dcdfe6",
        "glow_opacity": "0.10",
        "snake_dots": ["#ebedf0", "#d2f4c4", "#9be9a8", "#40c463", "#216e39"],
    },
}


def svg_wrap(width: int, height: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" fill="none" role="img">\n'
        f"{body}\n"
        f"</svg>\n"
    )


def build_hero(t: dict, mode: str) -> str:
    w, h = 880, 276
    split_items = [
        "PRODUCTION-GRADE  //  JAVA &amp; SPRING BOOT 3.x",
        "STATELESS SECURITY  //  JWT · OAUTH 2.0 · RBAC",
        "AI-POWERED FULL-STACK  //  REACT 19 · NEMOTRON",
        "CLOUD-READY SYSTEMS  //  DOCKER · REDIS · MYSQL",
    ]

    # Split-flap SMIL keyTimes so item 0 is immediately visible at t=0 (12s total loop)
    flap_groups = []
    # 4 slots of 3s each inside 12s cycle:
    # Slot 0: visible 0..0.22, fades 0.22..0.25, hidden 0.25..0.97, fades in 0.97..1.0
    slot_specs = [
        ("1;1;0;0;1", "0;0.22;0.25;0.97;1"),
        ("0;0;1;1;0;0", "0;0.22;0.25;0.47;0.50;1"),
        ("0;0;1;1;0;0", "0;0.47;0.50;0.72;0.75;1"),
        ("0;0;1;1;0", "0;0.72;0.75;0.97;1"),
    ]
    for idx, label in enumerate(split_items):
        vals, times = slot_specs[idx]
        init_op = "1" if idx == 0 else "0"
        flap_groups.append(
            f'  <g opacity="{init_op}">\n'
            f'    <text x="56" y="200" fill="{t["text_primary"]}" font-family="{MONO_FONT}" '
            f'font-size="13.5" font-weight="700" letter-spacing="1.4">{label}</text>\n'
            f'    <animate attributeName="opacity" values="{vals}" keyTimes="{times}" dur="12s" repeatCount="indefinite"/>\n'
            f"  </g>"
        )

    body = f"""  <defs>
    <pattern id="hero-grid-{mode}" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.1" fill="{t["grid_dot"]}"/>
    </pattern>
    <radialGradient id="glow-red-{mode}" cx="82%" cy="22%" r="48%">
      <stop offset="0%" stop-color="{t["accent_red"]}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{t["accent_red"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glow-cyan-{mode}" cx="16%" cy="85%" r="45%">
      <stop offset="0%" stop-color="{t["accent_cyan"]}" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="{t["accent_cyan"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sheen-{mode}" x1="-40%" y1="0%" x2="20%" y2="0%">
      <stop offset="0%" stop-color="{t["sheen_edge"]}"/>
      <stop offset="45%" stop-color="{t["sheen_edge"]}"/>
      <stop offset="52%" stop-color="{t["sheen_mid"]}"/>
      <stop offset="60%" stop-color="{t["sheen_edge"]}"/>
      <stop offset="100%" stop-color="{t["sheen_edge"]}"/>
      <animate attributeName="x1" values="-40%;120%" dur="5.5s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="20%;180%" dur="5.5s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="rail-grad-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["border"]}" stop-opacity="0.3"/>
      <stop offset="50%" stop-color="{t["border_hi"]}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t["border"]}" stop-opacity="0.3"/>
    </linearGradient>
  </defs>

  <!-- Outer card -->
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{t["bg_outer"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect x="12" y="12" width="{w - 24}" height="{h - 24}" rx="12" fill="{t["bg_card"]}" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="12" y="12" width="{w - 24}" height="{h - 24}" rx="12" fill="url(#hero-grid-{mode})" opacity="0.7"/>

  <!-- Breathing radial glows -->
  <rect x="12" y="12" width="{w - 24}" height="{h - 24}" rx="12" fill="url(#glow-red-{mode})" opacity="{t["glow_opacity"]}">
    <animate attributeName="opacity" values="{t["glow_opacity"]};0.30;{t["glow_opacity"]}" dur="6s" repeatCount="indefinite"/>
  </rect>
  <rect x="12" y="12" width="{w - 24}" height="{h - 24}" rx="12" fill="url(#glow-cyan-{mode})" opacity="{t["glow_opacity"]}">
    <animate attributeName="opacity" values="0.22;{t["glow_opacity"]};0.22" dur="7.5s" repeatCount="indefinite"/>
  </rect>

  <!-- Blueprint corner brackets -->
  <path d="M 24 34 L 24 24 L 34 24" stroke="{t["accent_red"]}" stroke-width="1.5" stroke-linecap="round"/>
  <path d="M 846 24 L 856 24 L 856 34" stroke="{t["border_hi"]}" stroke-width="1.5" stroke-linecap="round"/>
  <path d="M 24 242 L 24 252 L 34 252" stroke="{t["border_hi"]}" stroke-width="1.5" stroke-linecap="round"/>
  <path d="M 846 252 L 856 252 L 856 242" stroke="{t["accent_cyan"]}" stroke-width="1.5" stroke-linecap="round"/>

  <!-- Top telemetry bar -->
  <circle cx="44" cy="40" r="4.5" fill="{t["accent_lime"]}"/>
  <circle cx="44" cy="40" r="4.5" stroke="{t["accent_lime"]}" stroke-width="1.5" opacity="0.8">
    <animate attributeName="r" values="4.5;11;4.5" dur="2.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.8;0;0.8" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <text x="58" y="44" fill="{t["accent_lime"]}" font-family="{MONO_FONT}" font-size="11.5" font-weight="700" letter-spacing="1.2">OPEN TO INTERNSHIPS &amp; SWE ROLES</text>
  <text x="844" y="44" text-anchor="end" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="11.5" letter-spacing="1.1">NIT SRINAGAR  //  34.12°N 74.84°E</text>

  <!-- Main Display Headline -->
  <text x="36" y="116" fill="url(#sheen-{mode})" font-family="{SANS_FONT}" font-size="48" font-weight="800" letter-spacing="4">NEERAD S RAMESH</text>
  <text x="38" y="148" fill="{t["text_secondary"]}" font-family="{SANS_FONT}" font-size="15.5" font-weight="500" letter-spacing="0.4">Java &amp; Spring Boot Developer  ·  Full-Stack &amp; AI Systems  ·  B.Tech CSE @ NIT Srinagar</text>

  <!-- Mechanical Split-Flap Housing -->
  <rect x="36" y="172" width="540" height="44" rx="8" fill="{t["bg_elevated"]}" stroke="{t["border_hi"]}" stroke-width="1.2"/>
  <line x1="37" y1="194" x2="575" y2="194" stroke="{t["seam"]}" stroke-width="1" opacity="0.85"/>
  <circle cx="45" cy="194" r="2" fill="{t["text_subtle"]}"/>
  <circle cx="567" cy="194" r="2" fill="{t["text_subtle"]}"/>
{chr(10).join(flap_groups)}

  <!-- Right Achievement Pill -->
  <rect x="592" y="172" width="252" height="44" rx="8" fill="{t["bg_elevated"]}" stroke="{t["border_hi"]}" stroke-width="1.2"/>
  <polygon points="614,185 616.8,191 623.2,191.7 618.4,196 619.8,202.3 614,199 608.2,202.3 609.6,196 604.8,191.7 611.2,191" fill="{t["accent_amber"]}"/>
  <text x="632" y="198" fill="{t["text_primary"]}" font-family="{MONO_FONT}" font-size="11.5" font-weight="700" letter-spacing="0.7">5★ HACKERRANK JAVA GOLD</text>

  <!-- Animated Signal Rail -->
  <line x1="36" y1="244" x2="844" y2="244" stroke="url(#rail-grad-{mode})" stroke-width="1.2"/>
  <circle cy="244" r="3.2" fill="{t["accent_red"]}">
    <animate attributeName="cx" values="36;844;36" dur="5.2s" repeatCount="indefinite"/>
  </circle>
  <circle cy="244" r="7" fill="{t["accent_red"]}" opacity="0.25">
    <animate attributeName="cx" values="36;844;36" dur="5.2s" repeatCount="indefinite"/>
  </circle>
  <circle cy="244" r="2.2" fill="{t["accent_cyan"]}" opacity="0.85">
    <animate attributeName="cx" values="844;36;844" dur="7.0s" repeatCount="indefinite"/>
  </circle>"""
    return svg_wrap(w, h, body)


def build_action_button(t: dict, mode: str, key: str, label: str, width: int, dot_color_key: str, pulse: bool = False) -> str:
    h = 40
    dot_color = t[dot_color_key]
    pulse_svg = ""
    if pulse:
        pulse_svg = (
            f'\n  <circle cx="20" cy="20" r="4" stroke="{dot_color}" stroke-width="1.4" opacity="0.75">\n'
            f'    <animate attributeName="r" values="4;9;4" dur="2.4s" repeatCount="indefinite"/>\n'
            f'    <animate attributeName="opacity" values="0.75;0;0.75" dur="2.4s" repeatCount="indefinite"/>\n'
            f"  </circle>"
        )

    body = f"""  <rect x="1" y="1" width="{width - 2}" height="{h - 2}" rx="10" fill="{t["bg_card"]}" stroke="{t["border_hi"]}" stroke-width="1.2"/>
  <rect x="1" y="1" width="{width - 2}" height="3" rx="1.5" fill="{dot_color}" opacity="0.65"/>
  <circle cx="20" cy="20" r="4" fill="{dot_color}"/>{pulse_svg}
  <text x="34" y="24.5" fill="{t["text_primary"]}" font-family="{MONO_FONT}" font-size="12.5" font-weight="700" letter-spacing="0.4">{escape(label)}</text>"""
    return svg_wrap(width, h, body)


def build_system_bento(t: dict, mode: str) -> str:
    w, h = 880, 292
    specs = [
        ("role", "Java &amp; Spring Boot Engineer", t["text_primary"]),
        ("edu", "B.Tech CSE · NIT Srinagar ('28)", t["text_secondary"]),
        ("core", "Spring Boot 3 · Security · JPA", t["text_secondary"]),
        ("front", "React 19 · Vite 6 · Modern CSS", t["text_secondary"]),
        ("infra", "Docker · Redis · MySQL · CI/CD", t["text_secondary"]),
        ("honors", "5★ Java · Razorpay AI · ISRO '26", t["accent_amber"]),
    ]

    spec_lines = []
    y = 92
    for key, val, val_color in specs:
        spec_lines.append(
            f'  <text x="24" y="{y}" fill="{t["accent_cyan"]}" font-family="{MONO_FONT}" font-size="12" font-weight="700">{key}</text>'
            f'  <text x="86" y="{y}" fill="{t["text_subtle"]}" font-family="{MONO_FONT}" font-size="12">:</text>'
            f'  <text x="102" y="{y}" fill="{val_color}" font-family="{MONO_FONT}" font-size="12">{val}</text>'
        )
        y += 28

    body = f"""  <!-- Left Bento: Terminal Specs -->
  <rect x="1" y="1" width="414" height="{h - 2}" rx="14" fill="{t["bg_card"]}" stroke="{t["border"]}" stroke-width="1.4"/>
  <path d="M 1 15 Q 1 1 15 1 L 401 1 Q 415 1 415 15 L 415 40 L 1 40 Z" fill="{t["bg_elevated"]}"/>
  <line x1="1" y1="40" x2="415" y2="40" stroke="{t["border"]}" stroke-width="1"/>
  <circle cx="22" cy="20" r="5" fill="{t["accent_red"]}"/>
  <circle cx="40" cy="20" r="5" fill="{t["accent_amber"]}"/>
  <circle cx="58" cy="20" r="5" fill="{t["accent_lime"]}"/>
  <text x="208" y="24" text-anchor="middle" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="11" font-weight="600">zsh — neerad@nit-srinagar</text>

  <text x="24" y="64" fill="{t["accent_red"]}" font-family="{MONO_FONT}" font-size="12.5" font-weight="700">$ neerad --specs</text>
{chr(10).join(spec_lines)}
  <text x="24" y="264" fill="{t["accent_cyan"]}" font-family="{MONO_FONT}" font-size="12" font-weight="700">focus</text>
  <text x="86" y="264" fill="{t["text_subtle"]}" font-family="{MONO_FONT}" font-size="12">:</text>
  <text x="102" y="264" fill="{t["accent_lime"]}" font-family="{MONO_FONT}" font-size="12" font-weight="700">Distributed Systems &amp; DSA</text>
  <rect x="292" y="253" width="8" height="14" rx="1.5" fill="{t["accent_red"]}">
    <animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;0.45;0.5;0.95;1" dur="1.1s" repeatCount="indefinite"/>
  </rect>

  <!-- Right Bento: Live Request Architecture Flow -->
  <rect x="431" y="1" width="448" height="{h - 2}" rx="14" fill="{t["bg_card"]}" stroke="{t["border"]}" stroke-width="1.4"/>
  <path d="M 431 15 Q 431 1 445 1 L 865 1 Q 879 1 879 15 L 879 40 L 431 40 Z" fill="{t["bg_elevated"]}"/>
  <line x1="431" y1="40" x2="879" y2="40" stroke="{t["border"]}" stroke-width="1"/>
  <text x="452" y="24" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="11" font-weight="700" letter-spacing="0.9">SYSTEM ARCHITECTURE // LIVE FLOW</text>
  <rect x="802" y="10" width="58" height="20" rx="10" fill="{t["bg_chip"]}" stroke="{t["border_hi"]}" stroke-width="1"/>
  <circle cx="815" cy="20" r="3" fill="{t["accent_lime"]}">
    <animate attributeName="opacity" values="1;0.35;1" dur="1.8s" repeatCount="indefinite"/>
  </circle>
  <text x="824" y="23.5" fill="{t["accent_lime"]}" font-family="{MONO_FONT}" font-size="10" font-weight="700">LIVE</text>

  <!-- Orthogonal Connector Paths -->
  <path id="flow-spa-sec-{mode}" d="M 612 88 L 664 88" stroke="{t["border_hi"]}" stroke-width="1.8" stroke-dasharray="4 3"/>
  <path id="flow-sec-boot-{mode}" d="M 760 114 L 760 129 L 655 129 L 655 144" stroke="{t["border_hi"]}" stroke-width="1.8" stroke-dasharray="4 3"/>
  <path id="flow-boot-redis-{mode}" d="M 590 194 L 590 210 L 515 210 L 515 224" stroke="{t["border_hi"]}" stroke-width="1.6" stroke-dasharray="4 3"/>
  <path id="flow-boot-mysql-{mode}" d="M 655 194 L 655 224" stroke="{t["border_hi"]}" stroke-width="1.6" stroke-dasharray="4 3"/>
  <path id="flow-boot-ai-{mode}" d="M 720 194 L 720 210 L 795 210 L 795 224" stroke="{t["border_hi"]}" stroke-width="1.6" stroke-dasharray="4 3"/>

  <!-- Animated Data Packets -->
  <circle r="3.5" fill="{t["accent_cyan"]}">
    <animateMotion dur="2.0s" repeatCount="indefinite" path="M 612 88 L 664 88"/>
  </circle>
  <circle r="3.5" fill="{t["accent_red"]}">
    <animateMotion dur="2.4s" begin="0.4s" repeatCount="indefinite" path="M 760 114 L 760 129 L 655 129 L 655 144"/>
  </circle>
  <circle r="3" fill="{t["accent_red"]}">
    <animateMotion dur="2.2s" begin="0.8s" repeatCount="indefinite" path="M 590 194 L 590 210 L 515 210 L 515 224"/>
  </circle>
  <circle r="3" fill="{t["accent_cyan"]}">
    <animateMotion dur="1.8s" begin="1.1s" repeatCount="indefinite" path="M 655 194 L 655 224"/>
  </circle>
  <circle r="3" fill="{t["accent_lime"]}">
    <animateMotion dur="2.2s" begin="1.4s" repeatCount="indefinite" path="M 720 194 L 720 210 L 795 210 L 795 224"/>
  </circle>

  <!-- Node 1: React 19 SPA -->
  <rect x="454" y="64" width="158" height="48" rx="9" fill="{t["bg_elevated"]}" stroke="{t["accent_cyan"]}" stroke-width="1.2"/>
  <text x="533" y="84" text-anchor="middle" fill="{t["text_primary"]}" font-family="{MONO_FONT}" font-size="11.5" font-weight="700">REACT 19 SPA</text>
  <text x="533" y="101" text-anchor="middle" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="10">Vite · Axios · UI</text>

  <!-- Node 2: Spring Security -->
  <rect x="664" y="64" width="192" height="48" rx="9" fill="{t["bg_elevated"]}" stroke="{t["accent_red"]}" stroke-width="1.2"/>
  <text x="760" y="84" text-anchor="middle" fill="{t["text_primary"]}" font-family="{MONO_FONT}" font-size="11.5" font-weight="700">SPRING SECURITY</text>
  <text x="760" y="101" text-anchor="middle" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="10">JWT · OAuth2 · RBAC</text>

  <!-- Node 3: Spring Boot Engine -->
  <rect x="525" y="144" width="260" height="50" rx="10" fill="{t["bg_elevated"]}" stroke="{t["accent_lime"]}" stroke-width="1.3"/>
  <text x="655" y="165" text-anchor="middle" fill="{t["text_primary"]}" font-family="{MONO_FONT}" font-size="12" font-weight="700">SPRING BOOT 3.x ENGINE</text>
  <text x="655" y="182" text-anchor="middle" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="10">REST Controllers · Services · DTOs</text>

  <!-- Bottom Row Nodes -->
  <rect x="454" y="224" width="122" height="46" rx="8" fill="{t["bg_elevated"]}" stroke="{t["border_hi"]}" stroke-width="1.1"/>
  <circle cx="469" cy="240" r="3.2" fill="{t["accent_red"]}"/>
  <text x="480" y="244" fill="{t["text_primary"]}" font-family="{MONO_FONT}" font-size="11" font-weight="700">REDIS CACHE</text>
  <text x="515" y="260" text-anchor="middle" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="9.5">Cache-Aside TTL</text>

  <rect x="594" y="224" width="122" height="46" rx="8" fill="{t["bg_elevated"]}" stroke="{t["border_hi"]}" stroke-width="1.1"/>
  <circle cx="609" cy="240" r="3.2" fill="{t["accent_cyan"]}"/>
  <text x="620" y="244" fill="{t["text_primary"]}" font-family="{MONO_FONT}" font-size="11" font-weight="700">MYSQL 8.0</text>
  <text x="655" y="260" text-anchor="middle" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="9.5">Hibernate · JPA</text>

  <rect x="734" y="224" width="122" height="46" rx="8" fill="{t["bg_elevated"]}" stroke="{t["border_hi"]}" stroke-width="1.1"/>
  <circle cx="749" cy="240" r="3.2" fill="{t["accent_lime"]}"/>
  <text x="760" y="244" fill="{t["text_primary"]}" font-family="{MONO_FONT}" font-size="11" font-weight="700">AI PIPELINE</text>
  <text x="795" y="260" text-anchor="middle" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="9.5">Nemotron · ML</text>"""
    return svg_wrap(w, h, body)


def build_project_card(
    t: dict,
    mode: str,
    tag: str,
    action_text: str,
    title: str,
    desc1: str,
    desc2: str,
    metrics: list[str],
    chips: list[str],
    accent_key: str,
) -> str:
    w, h = 432, 218
    accent = t[accent_key]

    # Metric pills row (y=132)
    metric_svgs = []
    mx = 22
    for m in metrics:
        pw = max(72, int(len(m) * 6.5) + 18)
        metric_svgs.append(
            f'  <rect x="{mx}" y="132" width="{pw}" height="24" rx="6" fill="{t["bg_elevated"]}" stroke="{t["border_hi"]}" stroke-width="1"/>\n'
            f'  <text x="{mx + pw / 2:.1f}" y="148" text-anchor="middle" fill="{t["text_primary"]}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700">{escape(m)}</text>'
        )
        mx += pw + 8

    # Tech chips row (y=172)
    chip_svgs = []
    cx = 22
    for c in chips:
        cw = max(52, int(len(c) * 6.1) + 16)
        if cx + cw > w - 20:
            break
        chip_svgs.append(
            f'  <rect x="{cx}" y="172" width="{cw}" height="22" rx="11" fill="{t["bg_chip"]}" stroke="{t["border"]}" stroke-width="1"/>\n'
            f'  <text x="{cx + cw / 2:.1f}" y="186.5" text-anchor="middle" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="10">{escape(c)}</text>'
        )
        cx += cw + 6

    body = f"""  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{t["bg_card"]}" stroke="{t["border"]}" stroke-width="1.4"/>
  <rect x="18" y="1" width="{w - 36}" height="3" rx="1.5" fill="{accent}" opacity="0.85"/>

  <!-- Header Tag + Action -->
  <circle cx="28" cy="28" r="4" fill="{accent}">
    <animate attributeName="opacity" values="1;0.45;1" dur="2.8s" repeatCount="indefinite"/>
  </circle>
  <text x="40" y="32" fill="{accent}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" letter-spacing="0.8">{escape(tag)}</text>
  <text x="{w - 22}" y="32" text-anchor="end" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="11" font-weight="700">{escape(action_text)}</text>

  <!-- Title & Description -->
  <text x="22" y="66" fill="{t["text_primary"]}" font-family="{SANS_FONT}" font-size="20" font-weight="700">{escape(title)}</text>
  <text x="22" y="92" fill="{t["text_secondary"]}" font-family="{SANS_FONT}" font-size="12.5">{escape(desc1)}</text>
  <text x="22" y="111" fill="{t["text_secondary"]}" font-family="{SANS_FONT}" font-size="12.5">{escape(desc2)}</text>

  <!-- Metrics -->
{chr(10).join(metric_svgs)}

  <!-- Tech Stack Chips -->
{chr(10).join(chip_svgs)}"""
    return svg_wrap(w, h, body)


def build_stack(t: dict, mode: str) -> str:
    w, h = 880, 260
    categories = [
        {
            "x": 1,
            "y": 1,
            "title": "01 // BACKEND & SECURITY",
            "accent": t["accent_red"],
            "items": ["Java 17/21", "Spring Boot 3.x", "Spring Security", "JWT", "OAuth 2.0", "Hibernate / JPA", "REST APIs", "Maven"],
        },
        {
            "x": 448,
            "y": 1,
            "title": "02 // DATA & CACHING",
            "accent": t["accent_cyan"],
            "items": ["MySQL 8.0", "Redis", "Cache-Aside", "SQL & HQL", "JDBC", "3NF Schema", "DAO / DTO"],
        },
        {
            "x": 1,
            "y": 136,
            "title": "03 // FRONTEND & UI",
            "accent": t["accent_lime"],
            "items": ["React 19", "Vite 6", "JavaScript ES6+", "HTML5", "CSS3", "Axios", "Leaflet"],
        },
        {
            "x": 448,
            "y": 136,
            "title": "04 // DEVOPS, QA & DSA",
            "accent": t["accent_amber"],
            "items": ["Docker", "Docker Compose", "GitHub Actions", "JUnit 5", "Mockito", "Git", "Postman", "C++"],
        },
    ]

    cards_svg = []
    cw, ch = 431, 123
    for cat in categories:
        cx0, cy0 = cat["x"], cat["y"]
        acc = cat["accent"]
        cards_svg.append(
            f'  <rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="13" fill="{t["bg_card"]}" stroke="{t["border"]}" stroke-width="1.3"/>\n'
            f'  <rect x="{cx0 + 18}" y="{cy0}" width="110" height="2.5" rx="1.2" fill="{acc}" opacity="0.85"/>\n'
            f'  <circle cx="{cx0 + 22}" cy="{cy0 + 24}" r="3.8" fill="{acc}"/>\n'
            f'  <text x="{cx0 + 34}" y="{cy0 + 28}" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="11" font-weight="700" letter-spacing="0.9">{escape(cat["title"])}</text>'
        )

        # Flow pills across 2 neat rows inside inner width (cw - 36)
        px = cx0 + 18
        py = cy0 + 44
        max_x = cx0 + cw - 16
        for item in cat["items"]:
            pw = max(48, int(len(item) * 6.5) + 20)
            if px + pw > max_x:
                px = cx0 + 18
                py += 34
            cards_svg.append(
                f'  <rect x="{px}" y="{py}" width="{pw}" height="26" rx="7" fill="{t["bg_elevated"]}" stroke="{t["border_hi"]}" stroke-width="1"/>\n'
                f'  <text x="{px + pw / 2:.1f}" y="{py + 17}" text-anchor="middle" fill="{t["text_primary"]}" font-family="{MONO_FONT}" font-size="11" font-weight="600">{escape(item)}</text>'
            )
            px += pw + 8

    return svg_wrap(w, h, "\n".join(cards_svg))


def build_seed_snake(t: dict, mode: str) -> str:
    """Seed local contribution-grid snake SVG matching Neerad's palette until GitHub Actions updates it."""
    w, h = 880, 184
    cols, rows = 52, 7
    cell, gap = 11, 4
    ox, oy = 48, 38
    dots = t["snake_dots"]

    # Deterministic visual contribution pattern
    grid_rects = []
    for c in range(cols):
        for r in range(rows):
            x = ox + c * (cell + gap)
            y = oy + r * (cell + gap)
            score = (c * 7 + r * 11 + (c // 4) * 3) % 13
            if c < 18 and score > 8:
                lvl = 1
            elif score >= 11:
                lvl = 4
            elif score >= 9:
                lvl = 3
            elif score >= 6:
                lvl = 2
            elif score >= 4:
                lvl = 1
            else:
                lvl = 0
            grid_rects.append(f'  <rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{dots[lvl]}"/>')

    # Smooth horizontal/serpentine snake path across grid
    snake_path = (
        f"M {ox + 5} {oy + 20} L {ox + 185} {oy + 20} L {ox + 185} {oy + 50} "
        f"L {ox + 425} {oy + 50} L {ox + 425} {oy + 35} L {ox + 680} {oy + 35} "
        f"L {ox + 680} {oy + 80} L {ox + 765} {oy + 80}"
    )

    body = f"""  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{t["bg_card"]}" stroke="{t["border"]}" stroke-width="1.3"/>
  <text x="24" y="24" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" letter-spacing="0.9">CONTRIBUTION MATRIX // SNAKE TELEMETRY</text>
  <text x="{w - 24}" y="24" text-anchor="end" fill="{t["text_subtle"]}" font-family="{MONO_FONT}" font-size="10">AUTO-SYNCED BY GITHUB ACTIONS</text>
{chr(10).join(grid_rects)}

  <!-- Animated snake trail segments -->
  <path d="{snake_path}" stroke="{t["accent_red"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" opacity="0.22"/>
  <circle r="5.5" fill="{t["accent_red"]}">
    <animateMotion dur="9s" repeatCount="indefinite" path="{snake_path}"/>
  </circle>
  <circle r="4.5" fill="{t["accent_red"]}" opacity="0.78">
    <animateMotion dur="9s" begin="-0.16s" repeatCount="indefinite" path="{snake_path}"/>
  </circle>
  <circle r="3.8" fill="{t["accent_red"]}" opacity="0.55">
    <animateMotion dur="9s" begin="-0.32s" repeatCount="indefinite" path="{snake_path}"/>
  </circle>
  <circle r="3.0" fill="{t["accent_red"]}" opacity="0.35">
    <animateMotion dur="9s" begin="-0.48s" repeatCount="indefinite" path="{snake_path}"/>
  </circle>

  <!-- Legend -->
  <text x="{ox}" y="164" fill="{t["text_subtle"]}" font-family="{MONO_FONT}" font-size="9.5">LESS</text>
  <rect x="{ox + 34}" y="156" width="9" height="9" rx="2" fill="{dots[0]}"/>
  <rect x="{ox + 47}" y="156" width="9" height="9" rx="2" fill="{dots[1]}"/>
  <rect x="{ox + 60}" y="156" width="9" height="9" rx="2" fill="{dots[2]}"/>
  <rect x="{ox + 73}" y="156" width="9" height="9" rx="2" fill="{dots[3]}"/>
  <rect x="{ox + 86}" y="156" width="9" height="9" rx="2" fill="{dots[4]}"/>
  <text x="{ox + 101}" y="164" fill="{t["text_subtle"]}" font-family="{MONO_FONT}" font-size="9.5">MORE</text>"""
    return svg_wrap(w, h, body)


def build_footer(t: dict, mode: str) -> str:
    w, h = 880, 96
    body = f"""  <defs>
    <clipPath id="footer-clip-{mode}">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14"/>
    </clipPath>
  </defs>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{t["bg_card"]}" stroke="{t["border"]}" stroke-width="1.3"/>
  <g clip-path="url(#footer-clip-{mode})">
    <path d="M -120 68 Q 40 44 200 68 T 520 68 T 840 68 T 1160 68 L 1160 110 L -120 110 Z" fill="{t["accent_red"]}" opacity="0.10">
      <animateTransform attributeName="transform" type="translate" values="0,0;-320,0;0,0" dur="12s" repeatCount="indefinite"/>
    </path>
    <path d="M -120 74 Q 40 54 200 74 T 520 74 T 840 74 T 1160 74 L 1160 110 L -120 110 Z" fill="{t["accent_cyan"]}" opacity="0.10">
      <animateTransform attributeName="transform" type="translate" values="-160,0;160,0;-160,0" dur="15s" repeatCount="indefinite"/>
    </path>
  </g>
  <circle cx="38" cy="40" r="4" fill="{t["accent_lime"]}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <text x="54" y="44" fill="{t["text_primary"]}" font-family="{MONO_FONT}" font-size="12" font-weight="700" letter-spacing="1.1">ENGINEERED BY NEERAD S RAMESH  //  LET'S BUILD SOMETHING RESILIENT</text>
  <text x="844" y="44" text-anchor="end" fill="{t["text_muted"]}" font-family="{MONO_FONT}" font-size="11">github.com/Neerad079</text>"""
    return svg_wrap(w, h, body)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    projects = [
        (
            "hireiq",
            "01 // RAZORPAY AI BUILDATHON '26",
            "LIVE ↗",
            "HireIQ — AI Job Assistant",
            "AI career platform scoring resumes, rewriting bullets",
            "with Google X-Y-Z & generating interview defense briefs.",
            ["< 3s Latency", "80%+ Test Cov", "7 Secured APIs"],
            ["Spring Boot 3.3", "React 19", "Nemotron", "OAuth 2.0", "Docker"],
            "accent_lime",
        ),
        (
            "urbanheat",
            "02 // ISRO HACKATHON '26",
            "OVERVIEW ↗",
            "Urban Heat Mitigation AI",
            "Physics-constrained AI system turning Landsat 9,",
            "Sentinel-2 & ERA5 data into urban cooling plans.",
            ["500m Grid", "19 Constraints", "4 Scenarios"],
            ["Java 17", "Spring Boot", "React", "Leaflet", "Python ML"],
            "accent_cyan",
        ),
        (
            "portal",
            "03 // 4-LAYER SECURITY",
            "SOURCE ↗",
            "Student Login Portal",
            "Multi-role identity portal isolating HTTP, service,",
            "and persistence layers with stateless JWT & RBAC.",
            ["40+ Commits", "Admin / Student", "BCrypt + JWT"],
            ["Spring Security", "JWT", "RBAC", "Hibernate", "MySQL"],
            "accent_red",
        ),
        (
            "forms",
            "04 // RELATIONAL ENGINE",
            "SOURCE ↗",
            "Google Forms Clone Backend",
            "Dynamic survey engine on a normalized 4-entity schema",
            "with transaction-safe DAOs & custom HQL aggregations.",
            ["4-Entity 3NF", "100% Rollback", "HQL Queries"],
            ["Java", "Hibernate ORM", "MySQL", "JDBC", "DAO Pattern"],
            "accent_amber",
        ),
    ]

    buttons = [
        ("btn-portfolio", "Portfolio ↗", 176, "accent_red", False),
        ("btn-hireiq", "HireIQ Live ↗", 176, "accent_lime", True),
        ("btn-resume", "Resume PDF ↗", 166, "accent_cyan", False),
        ("btn-email", "Email Me ↗", 152, "accent_amber", False),
    ]

    written = []
    for mode, theme in THEMES.items():
        files = {
            f"hero-{mode}.svg": build_hero(theme, mode),
            f"system-bento-{mode}.svg": build_system_bento(theme, mode),
            f"stack-{mode}.svg": build_stack(theme, mode),
            f"github-snake-{mode}.svg": build_seed_snake(theme, mode),
            f"footer-{mode}.svg": build_footer(theme, mode),
        }
        for bkey, blabel, bw, bcolor, bpulse in buttons:
            files[f"{bkey}-{mode}.svg"] = build_action_button(theme, mode, bkey, blabel, bw, bcolor, bpulse)
        for pkey, ptag, pact, ptitle, pd1, pd2, pmet, pchips, pacc in projects:
            files[f"project-{pkey}-{mode}.svg"] = build_project_card(
                theme, mode, ptag, pact, ptitle, pd1, pd2, pmet, pchips, pacc
            )

        for fname, content in files.items():
            out = ASSETS_DIR / fname
            out.write_text(content, encoding="utf-8")
            written.append(out)

    print(f"Generated {len(written)} SVG files in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
