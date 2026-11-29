#!/usr/bin/env python3
"""Generate monochrome Request/Response and 3D isometric SVGs for Neerad079's profile README."""

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

SANS = "'Helvetica Neue', Helvetica, Inter, 'Segoe UI', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"


def svg_wrap(width: int, height: int, title: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" fill="none" role="img" aria-label="{escape(title)}">\n'
        f"<title>{escape(title)}</title>\n"
        f"{body}\n"
        f"</svg>\n"
    )


def iso_slab(cx: float, cy: float, a: float, b: float, t: float, grad_id: str,
             left_fill: str = "#0e0e0e", right_fill: str = "#070707",
             stroke_col: str = "#3a3a3a", edge_col: str = "#8a8a8a", inner_grid: bool = False) -> str:
    """Return SVG markup for an isometric rectangular slab centered at top face (cx, cy)."""
    top_pts = f"{cx:.1f},{cy - b:.1f} {cx + a:.1f},{cy:.1f} {cx:.1f},{cy + b:.1f} {cx - a:.1f},{cy:.1f}"
    left_pts = f"{cx - a:.1f},{cy:.1f} {cx:.1f},{cy + b:.1f} {cx:.1f},{cy + b + t:.1f} {cx - a:.1f},{cy + t:.1f}"
    right_pts = f"{cx:.1f},{cy + b:.1f} {cx + a:.1f},{cy:.1f} {cx + a:.1f},{cy + t:.1f} {cx:.1f},{cy + b + t:.1f}"

    lines = [
        f'<polygon points="{left_pts}" fill="{left_fill}" stroke="{stroke_col}" stroke-width="1" stroke-linejoin="round"/>',
        f'<polygon points="{right_pts}" fill="{right_fill}" stroke="{stroke_col}" stroke-width="1" stroke-linejoin="round"/>',
        f'<polygon points="{top_pts}" fill="url(#{grad_id})" stroke="{stroke_col}" stroke-width="1" stroke-linejoin="round"/>',
    ]

    if inner_grid:
        # 3 lines parallel to each top edge (interpolating opposite edges at 1/4, 1/2, 3/4)
        for frac in (0.25, 0.5, 0.75):
            # Parallel to top-right -> bottom-left direction
            x1 = cx + frac * a
            y1 = (cy - b) + frac * b
            x2 = (cx - a) + frac * a
            y2 = cy + frac * b
            lines.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="#ffffff" stroke-opacity="0.06" stroke-width="1"/>'
            )
            # Parallel to top-left -> bottom-right direction
            x3 = cx - frac * a
            y3 = (cy - b) + frac * b
            x4 = (cx + a) - frac * a
            y4 = cy + frac * b
            lines.append(
                f'<line x1="{x3:.1f}" y1="{y3:.1f}" x2="{x4:.1f}" y2="{y4:.1f}" '
                f'stroke="#ffffff" stroke-opacity="0.06" stroke-width="1"/>'
            )

    lines.append(
        f'<polyline points="{cx - a:.1f},{cy:.1f} {cx:.1f},{cy + b:.1f} {cx + a:.1f},{cy:.1f}" '
        f'fill="none" stroke="{edge_col}" stroke-opacity="0.7" stroke-width="1.1" stroke-linejoin="round"/>'
    )
    return "\n    ".join(lines)


def build_hero() -> str:
    w, h = 1200, 560
    cx = 870.0
    a, b, t = 170.0, 98.0, 26.0
    slabs = [
        (0, 400.0, "DATABASE", "MySQL · Redis"),
        (1, 316.0, "REPOSITORY", "JPA · Hibernate"),
        (2, 232.0, "SERVICE", "business logic"),
        (3, 148.0, "CONTROLLER", "REST · DTO"),
    ]

    slab_groups = []
    for idx, cy, title, sub in slabs:
        slab_svg = iso_slab(cx, cy, a, b, t, "slabTop", inner_grid=True)
        line_x1 = cx + a + 6
        label_markup = (
            f'    <line x1="{line_x1:.0f}" y1="{cy:.0f}" x2="1062" y2="{cy:.0f}" stroke="#3a3a3a" stroke-width="1"/>\n'
            f'    <text x="1070" y="{cy - 2:.0f}" fill="#d4d4d4" font-family="{MONO}" font-size="11" letter-spacing="1.8">{escape(title)}</text>\n'
            f'    <text x="1070" y="{cy + 14:.0f}" fill="#5e5e5e" font-family="{MONO}" font-size="10">{escape(sub)}</text>'
        )
        if idx == 0:
            slab_groups.append(f'  <g>\n    {slab_svg}\n{label_markup}\n  </g>')
        else:
            lift = 7 * idx
            slab_groups.append(
                f'  <g>\n'
                f'    <animateTransform attributeName="transform" type="translate" values="0 0;0 -{lift};0 0" '
                f'dur="6s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>\n'
                f'    {slab_svg}\n{label_markup}\n'
                f'  </g>'
            )

    body = f"""  <defs>
    <radialGradient id="stackGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="groundShadow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="slabTop" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#2e2e2e"/>
      <stop offset="100%" stop-color="#121212"/>
    </linearGradient>
  </defs>

  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="#000000" stroke="#1f1f1f"/>

  <!-- Ambient monochrome depth behind 3D stack -->
  <circle cx="870" cy="290" r="300" fill="url(#stackGlow)"/>
  <ellipse cx="870" cy="540" rx="230" ry="20" fill="url(#groundShadow)"/>

  <!-- Left editorial typography -->
  <text x="64" y="86" fill="#5e5e5e" font-family="{MONO}" font-size="11" letter-spacing="3">N°079 / BACKEND ENGINEER</text>
  <text x="64" y="206" fill="#f5f5f5" font-family="{SANS}" font-size="64" font-weight="300" letter-spacing="-1">Neerad S Ramesh</text>
  <text x="64" y="254" fill="#a3a3a3" font-family="{SANS}" font-size="18">Backend engineer building secure, well-tested</text>
  <text x="64" y="282" fill="#a3a3a3" font-family="{SANS}" font-size="18">Java &amp; Spring Boot systems, with React on top.</text>

  <line x1="64" y1="326" x2="620" y2="326" stroke="#262626" stroke-width="1"/>

  <!-- Masthead fact row (revamped quiet status) -->
  <text x="64" y="362" fill="#5e5e5e" font-family="{MONO}" font-size="10.5" letter-spacing="2.5">BASED IN</text>
  <text x="64" y="388" fill="#ededed" font-family="{SANS}" font-size="15">Srinagar, India</text>

  <text x="226" y="362" fill="#5e5e5e" font-family="{MONO}" font-size="10.5" letter-spacing="2.5">STUDYING</text>
  <text x="226" y="388" fill="#ededed" font-family="{SANS}" font-size="15">B.Tech CSE · NIT Srinagar</text>

  <text x="446" y="362" fill="#5e5e5e" font-family="{MONO}" font-size="10.5" letter-spacing="2.5">STATUS</text>
  <circle cx="449" cy="383" r="2.5" fill="#ededed">
    <animate attributeName="opacity" values="1;0.3;1" dur="3.2s" repeatCount="indefinite"/>
  </circle>
  <text x="458" y="388" fill="#ededed" font-family="{SANS}" font-size="15">Open to SWE internships</text>

  <text x="64" y="470" fill="#5e5e5e" font-family="{MONO}" font-size="11" letter-spacing="1">java · spring boot · spring security · jpa · react · mysql · docker</text>

  <!-- Right 3D exploded 4-layer isometric architecture -->
{chr(10).join(slab_groups)}

  <!-- Request packet dropping through all four layers -->
  <line x1="870" y1="20" x2="870" y2="400" stroke="#ffffff" stroke-opacity="0.18" stroke-width="1" stroke-dasharray="2 5"/>
  <circle cx="870" cy="180" r="9" fill="#ffffff" opacity="0.15">
    <animate attributeName="cy" values="20;400" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;0.15;0.15;0" keyTimes="0;0.1;0.85;1" dur="3.2s" repeatCount="indefinite"/>
  </circle>
  <circle cx="870" cy="180" r="3.5" fill="#ffffff">
    <animate attributeName="cy" values="20;400" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.85;1" dur="3.2s" repeatCount="indefinite"/>
  </circle>
  <ellipse cx="870" cy="400" rx="0" ry="0" fill="none" stroke="#ffffff" stroke-width="1" stroke-opacity="0">
    <animate attributeName="rx" values="0;0;70" keyTimes="0;0.85;1" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="ry" values="0;0;40" keyTimes="0;0.85;1" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="stroke-opacity" values="0;0.5;0" keyTimes="0;0.85;1" dur="3.2s" repeatCount="indefinite"/>
  </ellipse>"""
    return svg_wrap(w, h, "Neerad S Ramesh, backend engineer. Exploded 3D view of a four-layer Spring architecture: controller, service, repository, database.", body)


def build_link_pill(label: str) -> str:
    h = 36
    w = round(len(label) * 8.4 + 40)
    body = (
        f'  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="8" fill="#000000" stroke="#2e2e2e"/>\n'
        f'  <text x="{w / 2:.1f}" y="22.5" text-anchor="middle" fill="#ededed" font-family="{MONO}" '
        f'font-size="12" letter-spacing="2">{escape(label)}</text>'
    )
    return svg_wrap(w, h, label, body)


def build_section_header(method: str, path: str, status: str, latency: str) -> str:
    w, h = 1200, 72
    box_w = 68 if method == "POST" else 60
    path_x = 112 if method == "POST" else 104
    body = f"""  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="#000000" stroke="#1f1f1f"/>
  <rect x="24" y="22" width="{box_w}" height="28" rx="6" fill="none" stroke="#3a3a3a"/>
  <text x="{24 + box_w / 2:.1f}" y="40.5" text-anchor="middle" fill="#ededed" font-family="{MONO}" font-size="12" letter-spacing="1.5">{escape(method)}</text>
  <text x="{path_x}" y="45" fill="#f5f5f5" font-family="{MONO}" font-size="20" letter-spacing="1">{escape(path)}</text>
  <text x="1176" y="44" text-anchor="end" font-family="{MONO}" font-size="12"><tspan fill="#a3a3a3">{escape(status)}</tspan><tspan fill="#5e5e5e"> · {escape(latency)}</tspan></text>"""
    return svg_wrap(w, h, f"{method} {path} — {status} ({latency})", body)


def build_about() -> str:
    w, h = 1200, 352

    def code_line(num: int, y: int, spans: list[tuple[str, str]], cursor_x: float | None = None) -> str:
        parts = [
            f'  <text x="44" y="{y}" text-anchor="end" fill="#3a3a3a" font-family="{MONO}" font-size="15">{num}</text>',
            f'  <text x="72" y="{y}" font-family="{MONO}" font-size="15" xml:space="preserve">',
        ]
        for color, txt in spans:
            parts.append(f'<tspan fill="{color}">{escape(txt)}</tspan>')
        parts.append("</text>")
        if cursor_x is not None:
            parts.append(
                f'\n  <rect x="{cursor_x}" y="{y - 13}" width="9" height="17" fill="#ededed">'
                f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" calcMode="discrete" repeatCount="indefinite"/>'
                f"</rect>"
            )
        return "".join(parts)

    C_P = "#5e5e5e"
    C_K = "#a3a3a3"
    C_S = "#f0f0f0"

    lines = [
        code_line(1, 86, [(C_P, "{")]),
        code_line(2, 113, [(C_K, '  "name"'), (C_P, ": "), (C_S, '"Neerad S Ramesh"'), (C_P, ",")]),
        code_line(3, 140, [(C_K, '  "role"'), (C_P, ": "), (C_S, '"Backend engineer · Java & Spring Boot"'), (C_P, ",")]),
        code_line(4, 167, [(C_K, '  "education"'), (C_P, ": "), (C_S, '"B.Tech CSE, NIT Srinagar (class of 2028)"'), (C_P, ",")]),
        code_line(5, 194, [(C_K, '  "building"'), (C_P, ": ["), (C_S, '"secure REST APIs"'), (C_P, ", "), (C_S, '"full-stack apps"'), (C_P, ", "), (C_S, '"AI-powered tools"'), (C_P, "],")]),
        code_line(6, 221, [(C_K, '  "principles"'), (C_P, ": ["), (C_S, '"layered architecture"'), (C_P, ", "), (C_S, '"stateless auth"'), (C_P, ", "), (C_S, '"tests before trust"'), (C_P, "],")]),
        code_line(7, 248, [(C_K, '  "honors"'), (C_P, ": ["), (C_S, '"HackerRank Java 5★"'), (C_P, ", "), (C_S, '"Razorpay AI BuildAthon 2026"'), (C_P, "],")]),
        code_line(8, 275, [(C_K, '  "status"'), (C_P, ": "), (C_S, '"open to SWE internships"')]),
        code_line(9, 302, [(C_P, "}")], cursor_x=88),
    ]

    body = f"""  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="#000000" stroke="#1f1f1f"/>
  <text x="28" y="34" fill="#5e5e5e" font-family="{MONO}" font-size="11">response.json</text>
  <text x="1172" y="34" text-anchor="end" fill="#5e5e5e" font-family="{MONO}" font-size="11">content-type: application/json</text>
  <line x1="1" y1="50" x2="{w - 1}" y2="50" stroke="#1f1f1f"/>
{chr(10).join(lines)}"""
    return svg_wrap(w, h, "JSON profile response for Neerad S Ramesh", body)


def build_featured_hireiq() -> str:
    w, h = 1200, 320
    body = f"""  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="#000000" stroke="#1f1f1f"/>

  <!-- Left panel -->
  <text x="40" y="58" fill="#5e5e5e" font-family="{MONO}" font-size="11" letter-spacing="2.5">FEATURED · RAZORPAY AI BUILDATHON 2026</text>
  <text x="40" y="112" fill="#f5f5f5" font-family="{SANS}" font-size="44" font-weight="300">HireIQ</text>
  <text x="40" y="150" fill="#a3a3a3" font-family="{SANS}" font-size="15">AI job assistant: scores a resume against a job description,</text>
  <text x="40" y="174" fill="#a3a3a3" font-family="{SANS}" font-size="15">rewrites bullets with the X-Y-Z formula and writes an interview brief.</text>
  <text x="40" y="222" fill="#d4d4d4" font-family="{MONO}" font-size="12">&lt; 3s analysis   ·   80%+ test coverage   ·   7 secured endpoints</text>
  <text x="40" y="268" fill="#5e5e5e" font-family="{MONO}" font-size="11">spring boot 3.3 · react 19 · nemotron · jwt · oauth2 · docker · junit 5</text>
  <text x="40" y="296" fill="#8a8a8a" font-family="{MONO}" font-size="11">hireiq.neerad.tech ↗</text>

  <!-- Right pipeline connectors -->
  <path d="M 800 160 L 836 160" stroke="#3a3a3a" stroke-dasharray="3 4" stroke-width="1.2"/>
  <path d="M 986 160 L 1022 160" stroke="#3a3a3a" stroke-dasharray="3 4" stroke-width="1.2"/>
  <path d="M 1087 184 L 1087 236" stroke="#3a3a3a" stroke-dasharray="3 4" stroke-width="1.2"/>
  <path d="M 1087 212 L 755 212 L 755 236" stroke="#3a3a3a" stroke-dasharray="3 4" stroke-width="1.2"/>
  <path d="M 921 212 L 921 236" stroke="#3a3a3a" stroke-dasharray="3 4" stroke-width="1.2"/>

  <!-- Pipeline animated white packets -->
  <circle r="3" fill="#ffffff">
    <animateMotion dur="1.6s" repeatCount="indefinite" path="M 800 160 L 836 160"/>
  </circle>
  <circle r="3" fill="#ffffff">
    <animateMotion dur="1.6s" begin="0.8s" repeatCount="indefinite" path="M 986 160 L 1022 160"/>
  </circle>
  <circle r="3" fill="#ffffff">
    <animateMotion dur="2.2s" begin="1.2s" repeatCount="indefinite" path="M 1087 184 L 1087 212 L 755 212 L 755 236"/>
  </circle>
  <circle r="3" fill="#ffffff">
    <animateMotion dur="2.2s" begin="1.5s" repeatCount="indefinite" path="M 1087 184 L 1087 212 L 921 212 L 921 236"/>
  </circle>
  <circle r="3" fill="#ffffff">
    <animateMotion dur="2.2s" begin="1.8s" repeatCount="indefinite" path="M 1087 184 L 1087 236"/>
  </circle>

  <!-- Pipeline boxes -->
  <rect x="680" y="136" width="120" height="48" rx="8" fill="#0a0a0a" stroke="#3a3a3a"/>
  <text x="740" y="164" text-anchor="middle" fill="#d4d4d4" font-family="{MONO}" font-size="11">RESUME + JD</text>

  <rect x="836" y="136" width="150" height="48" rx="8" fill="#0a0a0a" stroke="#3a3a3a"/>
  <text x="911" y="157" text-anchor="middle" fill="#d4d4d4" font-family="{MONO}" font-size="11">SPRING BOOT API</text>
  <text x="911" y="173" text-anchor="middle" fill="#5e5e5e" font-family="{MONO}" font-size="9.5">JWT · OAuth2</text>

  <rect x="1022" y="136" width="130" height="48" rx="8" fill="#0a0a0a" stroke="#3a3a3a"/>
  <text x="1087" y="157" text-anchor="middle" fill="#d4d4d4" font-family="{MONO}" font-size="11">NEMOTRON</text>
  <text x="1087" y="173" text-anchor="middle" fill="#5e5e5e" font-family="{MONO}" font-size="9.5">prompt pipeline</text>

  <!-- Output boxes -->
  <rect x="680" y="236" width="150" height="40" rx="8" fill="#0a0a0a" stroke="#3a3a3a"/>
  <text x="755" y="260" text-anchor="middle" fill="#d4d4d4" font-family="{MONO}" font-size="11">FIT SCORE</text>

  <rect x="846" y="236" width="150" height="40" rx="8" fill="#0a0a0a" stroke="#3a3a3a"/>
  <text x="921" y="260" text-anchor="middle" fill="#d4d4d4" font-family="{MONO}" font-size="11">X-Y-Z REWRITES</text>

  <rect x="1012" y="236" width="150" height="40" rx="8" fill="#0a0a0a" stroke="#3a3a3a"/>
  <text x="1087" y="260" text-anchor="middle" fill="#d4d4d4" font-family="{MONO}" font-size="11">INTERVIEW BRIEF</text>"""
    return svg_wrap(w, h, "HireIQ — AI job assistant built for Razorpay AI BuildAthon 2026", body)


def build_iso_icon(kind: str) -> str:
    w, h = 120, 120
    defs = (
        '  <defs>\n'
        '    <linearGradient id="isoTop" x1="0%" y1="0%" x2="0%" y2="100%">\n'
        '      <stop offset="0%" stop-color="#3a3a3a"/>\n'
        '      <stop offset="100%" stop-color="#161616"/>\n'
        '    </linearGradient>\n'
        '  </defs>'
    )
    float_anim = (
        '<animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" '
        'dur="5s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>'
    )

    if kind == "portal":
        a, t = 34.0, 34.0
        b = a * 0.577
        cx, cy = 60.0, 48.0
        cube = iso_slab(cx, cy, a, b, t, "isoTop", left_fill="#0f0f0f", right_fill="#080808", stroke_col="#4a4a4a", edge_col="#a3a3a3")
        # Right face center ~ (cx + a/2, cy + b/2 + t/2) = (77, 74.8)
        keyhole = (
            '<circle cx="77" cy="70" r="4.2" fill="#000000" stroke="#8a8a8a" stroke-width="1"/>\n'
            '    <polygon points="75.2,73.5 78.8,73.5 79.8,82 74.2,82" fill="#000000" stroke="#8a8a8a" stroke-width="1" stroke-linejoin="round"/>'
        )
        inner = f"{cube}\n    {keyhole}"
        title = "Isometric lock cube icon for Student Login Portal"
    elif kind == "forms":
        a, t = 38.0, 6.0
        b = a * 0.577
        sheets = []
        for cy in (72.0, 56.0, 40.0):
            sheets.append(iso_slab(60.0, cy, a, b, t, "isoTop", left_fill="#0f0f0f", right_fill="#080808", stroke_col="#4a4a4a", edge_col="#a3a3a3"))
        # 3 short lines on top sheet top face
        lines = (
            '<line x1="48" y1="36" x2="64" y2="27" stroke="#8a8a8a" stroke-width="1.3" stroke-linecap="round"/>\n'
            '    <line x1="55" y1="40" x2="71" y2="31" stroke="#8a8a8a" stroke-width="1.3" stroke-linecap="round"/>\n'
            '    <line x1="62" y1="44" x2="75" y2="37" stroke="#8a8a8a" stroke-width="1.3" stroke-linecap="round"/>'
        )
        inner = "\n    ".join(sheets) + "\n    " + lines
        title = "Isometric stacked sheets icon for Google Forms Clone"
    elif kind == "ems":
        a = 18.0
        b = a * 0.577
        # 2x2 cubes sharing common ground plane offsets, back -> left -> right -> front
        cubes_spec = [
            (60.0, 66.0, 30.0),
            (42.0, 76.0, 18.0),
            (78.0, 76.0, 24.0),
            (60.0, 86.0, 12.0),
        ]
        cubes = [
            iso_slab(cx, base_y - ht, a, b, ht, "isoTop", left_fill="#0f0f0f", right_fill="#080808", stroke_col="#4a4a4a", edge_col="#a3a3a3")
            for cx, base_y, ht in cubes_spec
        ]
        inner = "\n    ".join(cubes)
        title = "Isometric 2x2 cluster icon for Employee Management System"
    elif kind == "cache":
        base_a, base_t = 32.0, 20.0
        base_b = base_a * 0.577
        small_a, small_t = 15.0, 14.0
        small_b = small_a * 0.577
        base_cube = iso_slab(60.0, 74.0, base_a, base_b, base_t, "isoTop", left_fill="#0f0f0f", right_fill="#080808", stroke_col="#4a4a4a", edge_col="#a3a3a3")
        small_cube = iso_slab(60.0, 26.0, small_a, small_b, small_t, "isoTop", left_fill="#0f0f0f", right_fill="#080808", stroke_col="#4a4a4a", edge_col="#a3a3a3")
        inner = (
            f'{base_cube}\n'
            f'    <line x1="60" y1="49" x2="60" y2="70" stroke="#5e5e5e" stroke-dasharray="2 3" stroke-width="1.2"/>\n'
            f'    <g>\n'
            f'      <animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="3s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>\n'
            f'      {small_cube}\n'
            f'    </g>'
        )
        title = "Isometric cached cube icon for Spring Boot Redis Cache"
    else:
        raise ValueError(f"Unknown iso icon kind: {kind}")

    body = f"{defs}\n  <g>\n    {float_anim}\n    {inner}\n  </g>"
    return svg_wrap(w, h, title, body)


def build_stack() -> str:
    w, h = 1200, 340
    rows = [
        ("├─", "lang", ["java:21 (primary)", "sql", "c++", "javascript"]),
        ("├─", "backend", ["spring-boot", "spring-security", "jwt", "oauth2", "spring-data-jpa", "hibernate"]),
        ("├─", "data", ["mysql:8", "redis", "jdbc"]),
        ("├─", "frontend", ["react:19", "vite", "thymeleaf", "html", "css"]),
        ("├─", "testing", ["junit:5", "mockito", "postman"]),
        ("└─", "ops", ["docker", "docker-compose", "github-actions", "maven", "git"]),
    ]

    row_svgs = []
    y = 108
    for glyph, group, deps in rows:
        dep_spans = []
        for idx, d in enumerate(deps):
            if idx > 0:
                dep_spans.append('<tspan fill="#3a3a3a"> · </tspan>')
            dep_spans.append(f'<tspan fill="#ededed">{escape(d)}</tspan>')
        row_svgs.append(
            f'  <text x="40" y="{y}" fill="#3a3a3a" font-family="{MONO}" font-size="14">{escape(glyph)}</text>\n'
            f'  <text x="80" y="{y}" fill="#a3a3a3" font-family="{MONO}" font-size="14">{escape(group)}</text>\n'
            f'  <text x="200" y="{y}" font-family="{MONO}" font-size="14">{"".join(dep_spans)}</text>'
        )
        y += 30

    build_y = y + 18
    body = f"""  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="#000000" stroke="#1f1f1f"/>
  <text x="40" y="40" fill="#5e5e5e" font-family="{MONO}" font-size="13">$ mvn dependency:tree</text>
  <text x="40" y="74" fill="#ededed" font-family="{MONO}" font-size="14">com.neerad:engineer:jar:2026</text>
{chr(10).join(row_svgs)}
  <text x="40" y="{build_y}" font-family="{MONO}" font-size="14"><tspan fill="#5e5e5e">[INFO] </tspan><tspan fill="#ededed">BUILD SUCCESS</tspan></text>
  <rect x="218" y="{build_y - 12}" width="9" height="16" fill="#ededed">
    <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" calcMode="discrete" repeatCount="indefinite"/>
  </rect>"""
    return svg_wrap(w, h, "Maven dependency tree of Neerad S Ramesh's tech stack", body)


def build_footer() -> str:
    w, h = 1200, 88
    body = f"""  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="#000000" stroke="#1f1f1f"/>
  <text x="28" y="50" fill="#5e5e5e" font-family="{MONO}" font-size="11">HTTP/1.1 200 OK · Connection: close</text>
  <line x1="420" y1="44" x2="780" y2="44" stroke="#262626" stroke-width="1"/>
  <circle cx="420" cy="44" r="2" fill="#ffffff" opacity="0">
    <animate attributeName="cx" values="420;780" dur="6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="6s" repeatCount="indefinite"/>
  </circle>
  <text x="1172" y="50" text-anchor="end" fill="#5e5e5e" font-family="{MONO}" font-size="11">© 2026 Neerad S Ramesh</text>"""
    return svg_wrap(w, h, "HTTP/1.1 200 OK — Connection close — Neerad S Ramesh", body)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        "hero.svg": build_hero(),
        "link-portfolio.svg": build_link_pill("PORTFOLIO ↗"),
        "link-hireiq.svg": build_link_pill("HIREIQ ↗"),
        "link-resume.svg": build_link_pill("RESUME ↗"),
        "link-email.svg": build_link_pill("EMAIL ↗"),
        "h-about.svg": build_section_header("GET", "/v1/about", "200 OK", "12ms"),
        "h-projects.svg": build_section_header("GET", "/v1/projects", "200 OK", "38ms"),
        "h-stack.svg": build_section_header("GET", "/v1/stack", "200 OK", "9ms"),
        "h-activity.svg": build_section_header("GET", "/v1/activity", "200 OK", "21ms"),
        "h-contact.svg": build_section_header("POST", "/v1/contact", "201 Created", "4ms"),
        "about.svg": build_about(),
        "featured-hireiq.svg": build_featured_hireiq(),
        "iso-portal.svg": build_iso_icon("portal"),
        "iso-forms.svg": build_iso_icon("forms"),
        "iso-ems.svg": build_iso_icon("ems"),
        "iso-cache.svg": build_iso_icon("cache"),
        "stack.svg": build_stack(),
        "footer.svg": build_footer(),
    }

    for name, content in outputs.items():
        (ASSETS_DIR / name).write_text(content, encoding="utf-8")

    print(f"Generated {len(outputs)} monochrome SVGs in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
