#!/usr/bin/env python3
"""Generate v3 Obsidian & Brushed Gold (#fcb700) SVGs with Garamond vector paths,
Portfolio SplitFlap + TechText animations, Inspira EncryptedText, and 5 standalone 3D project cards."""

from __future__ import annotations

import json
import struct
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
DIGITS_JSON = Path(__file__).resolve().parent / "garamond_digits.json"

SERIF_BODY = "'Palatino Linotype', 'Book Antiqua', Palatino, Georgia, serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

GOLD = "#fcb700"
GOLD_TRACE = "#fff4cc"
IVORY = "#edeae2"
BODY_TXT = "#a8a49c"
DESC_TXT = "#b8b4ac"
MUTED = "#68655e"
SCRAMBLE = "#46443f"
GUTTER = "#383632"

CIPHER_CHARS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#/_*%@&")


class TTFVectorFont:
    """Minimal pure-Python TrueType outline extractor converting glyf contours to SVG <path>."""

    def __init__(self, font_path: Path) -> None:
        data = font_path.read_bytes()
        _, num_tables = struct.unpack_from(">IH", data, 0)
        tables: dict[str, tuple[int, int]] = {}
        for i in range(num_tables):
            tag, _, off, length = struct.unpack_from(">4sIII", data, 12 + i * 16)
            tables[tag.decode("latin1")] = (off, length)

        self.data = data
        self.upm = struct.unpack_from(">H", data, tables["head"][0] + 18)[0]
        loca_fmt = struct.unpack_from(">h", data, tables["head"][0] + 50)[0]
        num_glyphs = struct.unpack_from(">H", data, tables["maxp"][0] + 4)[0]
        num_hmetrics = struct.unpack_from(">H", data, tables["hhea"][0] + 34)[0]

        # Parse cmap format 4
        cmap_off = tables["cmap"][0]
        n_sub = struct.unpack_from(">H", data, cmap_off + 2)[0]
        sub_off = None
        for i in range(n_sub):
            pid, eid, rel = struct.unpack_from(">HHI", data, cmap_off + 4 + i * 8)
            if (pid == 3 and eid == 1) or pid == 0:
                if struct.unpack_from(">H", data, cmap_off + rel)[0] == 4:
                    sub_off = cmap_off + rel
                    break
        if sub_off is None:
            raise RuntimeError(f"No format-4 cmap found in {font_path}")

        seg_cnt = struct.unpack_from(">H", data, sub_off + 6)[0] // 2
        end_off = sub_off + 14
        start_off = end_off + 2 * seg_cnt + 2
        delta_off = start_off + 2 * seg_cnt
        range_off = delta_off + 2 * seg_cnt
        self.cmap: dict[int, int] = {}
        for s in range(seg_cnt):
            ec = struct.unpack_from(">H", data, end_off + 2 * s)[0]
            sc = struct.unpack_from(">H", data, start_off + 2 * s)[0]
            if sc == 0xFFFF:
                continue
            delta = struct.unpack_from(">h", data, delta_off + 2 * s)[0]
            ro_pos = range_off + 2 * s
            ro = struct.unpack_from(">H", data, ro_pos)[0]
            for cp in range(sc, min(ec, 0x2FFF) + 1):
                if ro == 0:
                    gid = (cp + delta) & 0xFFFF
                else:
                    gid = struct.unpack_from(">H", data, ro_pos + ro + 2 * (cp - sc))[0]
                    if gid != 0:
                        gid = (gid + delta) & 0xFFFF
                if gid:
                    self.cmap[cp] = gid

        # Parse hmtx
        hmtx_off = tables["hmtx"][0]
        self.adv: list[int] = []
        last_a = 0
        for g in range(num_glyphs):
            if g < num_hmetrics:
                last_a = struct.unpack_from(">H", data, hmtx_off + 4 * g)[0]
            self.adv.append(last_a)

        # Parse loca & glyf
        loca_off = tables["loca"][0]
        if loca_fmt == 0:
            self.loca = [struct.unpack_from(">H", data, loca_off + 2 * i)[0] * 2 for i in range(num_glyphs + 1)]
        else:
            self.loca = [struct.unpack_from(">I", data, loca_off + 4 * i)[0] for i in range(num_glyphs + 1)]
        self.glyf_off = tables["glyf"][0]

    def _glyph_contours(self, gid: int) -> list[list[tuple[int, int, bool]]]:
        s0, s1 = self.loca[gid], self.loca[gid + 1]
        if s0 == s1:
            return []
        data = self.data
        p = self.glyf_off + s0
        n_cont = struct.unpack_from(">h", data, p)[0]
        if n_cont <= 0:
            return []
        p += 10
        ends = list(struct.unpack_from(f">{n_cont}H", data, p))
        p += 2 * n_cont
        ins_len = struct.unpack_from(">H", data, p)[0]
        p += 2 + ins_len
        n_pts = ends[-1] + 1
        flags: list[int] = []
        while len(flags) < n_pts:
            fl = data[p]
            p += 1
            flags.append(fl)
            if fl & 8:
                rep = data[p]
                p += 1
                flags.extend([fl] * rep)
        xs: list[int] = []
        cur = 0
        for fl in flags:
            if fl & 2:
                dx = data[p]
                p += 1
                cur += dx if (fl & 16) else -dx
            elif not (fl & 16):
                cur += struct.unpack_from(">h", data, p)[0]
                p += 2
            xs.append(cur)
        ys: list[int] = []
        cur = 0
        for fl in flags:
            if fl & 4:
                dy = data[p]
                p += 1
                cur += dy if (fl & 32) else -dy
            elif not (fl & 32):
                cur += struct.unpack_from(">h", data, p)[0]
                p += 2
            ys.append(cur)

        contours: list[list[tuple[int, int, bool]]] = []
        start = 0
        for end in ends:
            contours.append([(xs[k], ys[k], bool(flags[k] & 1)) for k in range(start, end + 1)])
            start = end + 1
        return contours

    def glyph_svg_d(self, ch: str, x_off: float, baseline_y: float, scale: float) -> tuple[str, float]:
        gid = self.cmap.get(ord(ch), 0)
        adv_w = self.adv[gid] * scale if gid < len(self.adv) else 0.0
        contours = self._glyph_contours(gid)
        if not contours:
            return "", adv_w

        def tx(px: float, py: float) -> tuple[float, float]:
            return (x_off + px * scale, baseline_y - py * scale)

        cmds: list[str] = []
        for pts in contours:
            n = len(pts)
            if n < 2:
                continue
            # Build explicit sequence of (on_pt, off_ctrl_or_none) segments around the loop
            # First establish a guaranteed on-curve starting anchor
            if pts[0][2]:
                sx, sy = tx(pts[0][0], pts[0][1])
                ordered = pts[1:] + [pts[0]]
            elif pts[-1][2]:
                sx, sy = tx(pts[-1][0], pts[-1][1])
                ordered = pts
            else:
                mx = (pts[-1][0] + pts[0][0]) / 2.0
                my = (pts[-1][1] + pts[0][1]) / 2.0
                sx, sy = tx(mx, my)
                ordered = pts + [(mx, my, True)]

            cmds.append(f"M{sx:.2f},{sy:.2f}")
            i = 0
            m = len(ordered)
            while i < m:
                px, py, on = ordered[i]
                if on:
                    gx, gy = tx(px, py)
                    cmds.append(f"L{gx:.2f},{gy:.2f}")
                    i += 1
                else:
                    cx, cy = tx(px, py)
                    if i + 1 < m:
                        nx, ny, n_on = ordered[i + 1]
                        if n_on:
                            gx, gy = tx(nx, ny)
                            cmds.append(f"Q{cx:.2f},{cy:.2f} {gx:.2f},{gy:.2f}")
                            i += 2
                        else:
                            mx, my = tx((px + nx) / 2.0, (py + ny) / 2.0)
                            cmds.append(f"Q{cx:.2f},{cy:.2f} {mx:.2f},{my:.2f}")
                            i += 1
                    else:
                        cmds.append(f"Q{cx:.2f},{cy:.2f} {sx:.2f},{sy:.2f}")
                        i += 1
            cmds.append("Z")

        return "".join(cmds), adv_w

    def measure_width(self, text: str, size_px: float, tracking: float = 0.0) -> float:
        scale = size_px / self.upm
        total = 0.0
        for idx, ch in enumerate(text):
            gid = self.cmap.get(ord(ch), 0)
            total += self.adv[gid] * scale if gid < len(self.adv) else 0.0
            if idx < len(text) - 1:
                total += tracking
        return total

    def render_text(
        self,
        text: str,
        x: float,
        baseline_y: float,
        size_px: float,
        fill: str = GOLD,
        tracking: float = 0.0,
        dashed_trace: bool = False,
    ) -> tuple[str, float]:
        scale = size_px / self.upm
        cur_x = x
        all_ds: list[str] = []
        for idx, ch in enumerate(text):
            d, adv_w = self.glyph_svg_d(ch, cur_x, baseline_y, scale)
            if d:
                all_ds.append(d)
            cur_x += adv_w + (tracking if idx < len(text) - 1 else 0.0)

        joined_d = "".join(all_ds)
        parts = [f'<path d="{joined_d}" fill="{fill}" fill-rule="nonzero"/>']
        if dashed_trace and joined_d:
            parts.append(
                f'<path d="{joined_d}" fill="none" stroke="{GOLD_TRACE}" stroke-opacity="0.35" '
                f'stroke-width="0.7" stroke-dasharray="4 3">'
                f'<animate attributeName="stroke-dashoffset" values="0;28" dur="6s" repeatCount="indefinite"/>'
                f"</path>"
            )
        return "\n  ".join(parts), cur_x - x

    def export_normalized_digits(self) -> dict[str, dict]:
        """Export digits 0-9 normalized to 1000-unit baseline-0 coordinates for Ubuntu CI use."""
        out: dict[str, dict] = {}
        scale = 1000.0 / self.upm
        for ch in "0123456789":
            d, adv_w = self.glyph_svg_d(ch, 0.0, 0.0, scale)
            out[ch] = {"d": d, "adv": round(adv_w, 2)}
        return out


def svg_wrap(width: int, height: int, title: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" fill="none" role="img" aria-label="{escape(title)}">\n'
        f"<title>{escape(title)}</title>\n"
        f"{body}\n"
        f"</svg>\n"
    )


def iso_slab(
    cx: float,
    cy: float,
    a: float,
    b: float,
    t: float,
    grad_id: str,
    left_fill: str = "#0d0d0d",
    right_fill: str = "#060606",
    stroke_col: str = "#383838",
    edge_col: str = GOLD,
    edge_opacity: float = 0.65,
    inner_grid: bool = False,
) -> str:
    top_pts = f"{cx:.1f},{cy - b:.1f} {cx + a:.1f},{cy:.1f} {cx:.1f},{cy + b:.1f} {cx - a:.1f},{cy:.1f}"
    left_pts = f"{cx - a:.1f},{cy:.1f} {cx:.1f},{cy + b:.1f} {cx:.1f},{cy + b + t:.1f} {cx - a:.1f},{cy + t:.1f}"
    right_pts = f"{cx:.1f},{cy + b:.1f} {cx + a:.1f},{cy:.1f} {cx + a:.1f},{cy + t:.1f} {cx:.1f},{cy + b + t:.1f}"

    lines = [
        f'<polygon points="{left_pts}" fill="{left_fill}" stroke="{stroke_col}" stroke-width="1" stroke-linejoin="round"/>',
        f'<polygon points="{right_pts}" fill="{right_fill}" stroke="{stroke_col}" stroke-width="1" stroke-linejoin="round"/>',
        f'<polygon points="{top_pts}" fill="url(#{grad_id})" stroke="{stroke_col}" stroke-width="1" stroke-linejoin="round"/>',
    ]

    if inner_grid:
        for frac in (0.25, 0.5, 0.75):
            x1, y1 = cx + frac * a, (cy - b) + frac * b
            x2, y2 = (cx - a) + frac * a, cy + frac * b
            lines.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="#ffffff" stroke-opacity="0.05" stroke-width="1"/>'
            )
            x3, y3 = cx - frac * a, (cy - b) + frac * b
            x4, y4 = (cx + a) - frac * a, cy + frac * b
            lines.append(
                f'<line x1="{x3:.1f}" y1="{y3:.1f}" x2="{x4:.1f}" y2="{y4:.1f}" '
                f'stroke="#ffffff" stroke-opacity="0.05" stroke-width="1"/>'
            )

    lines.append(
        f'<polyline points="{cx - a:.1f},{cy:.1f} {cx:.1f},{cy + b:.1f} {cx + a:.1f},{cy:.1f}" '
        f'fill="none" stroke="{edge_col}" stroke-opacity="{edge_opacity}" stroke-width="1.15" stroke-linejoin="round"/>'
    )
    return "\n    ".join(lines)


def build_encrypted_text(
    text: str,
    x: float,
    y: float,
    font_size: float,
    char_w: float,
    revealed_fill: str = GOLD,
    scrambled_fill: str = SCRAMBLE,
    start_delay: float = 0.08,
    reveal_step: float = 0.05,
    loop_dur: float | None = None,
    font_weight: str = "400",
) -> str:
    """Inspira UI EncryptedText ported to pure declarative SVG SMIL."""
    nodes: list[str] = []
    n_c = len(CIPHER_CHARS)
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        cx = x + i * char_w
        t_lock = start_delay + i * reveal_step

        if loop_dur is None:
            # One-shot freeze decrypt: scramble 0..t_lock, real char t_lock..end
            dur = max(t_lock + 0.12, 0.25)
            lock_kt = round(t_lock / dur, 4)
            step = 0.07
            # 3 rotating cipher glyphs before lock
            for slot in range(3):
                c_ch = CIPHER_CHARS[(i * 7 + slot * 13 + ord(ch)) % n_c]
                vals: list[str] = []
                kts: list[str] = []
                t = 0.0
                frame = 0
                while t < t_lock - 0.005:
                    kt_val = round(t / dur, 4)
                    if not kts or kt_val > float(kts[-1]):
                        kts.append(f"{kt_val}")
                        vals.append("1" if (frame % 3) == slot else "0")
                    t += step
                    frame += 1
                kts.append(f"{lock_kt}")
                vals.append("0")
                kts.append("1")
                vals.append("0")
                nodes.append(
                    f'<text x="{cx:.1f}" y="{y}" fill="{scrambled_fill}" opacity="0" '
                    f'font-family="{MONO}" font-size="{font_size}" font-weight="{font_weight}">{escape(c_ch)}'
                    f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{";".join(kts)}" '
                    f'dur="{dur:.2f}s" calcMode="discrete" fill="freeze"/>'
                    f"</text>"
                )
            nodes.append(
                f'<text x="{cx:.1f}" y="{y}" fill="{revealed_fill}" opacity="1" '
                f'font-family="{MONO}" font-size="{font_size}" font-weight="{font_weight}">{escape(ch)}'
                f'<animate attributeName="opacity" values="0;1;1" keyTimes="0;{lock_kt};1" '
                f'dur="{dur:.2f}s" calcMode="discrete" fill="freeze"/>'
                f"</text>"
            )
        else:
            # Looping decrypt: scrambled 0..t_lock, revealed t_lock..(loop_dur-0.45), scrambled tail
            dur = loop_dur
            lock_kt = round(min(0.88, t_lock / dur), 4)
            tail_kt = round(max(lock_kt + 0.02, (dur - 0.45) / dur), 4)
            step = 0.08
            for slot in range(3):
                c_ch = CIPHER_CHARS[(i * 11 + slot * 17 + ord(ch)) % n_c]
                vals = []
                kts = []
                t = 0.0
                frame = 0
                while t < t_lock - 0.005:
                    kt_val = round(t / dur, 4)
                    if not kts or kt_val > float(kts[-1]):
                        kts.append(f"{kt_val}")
                        vals.append("1" if (frame % 3) == slot else "0")
                    t += step
                    frame += 1
                kts.append(f"{lock_kt}")
                vals.append("0")
                kts.append(f"{tail_kt}")
                vals.append("1" if slot == (i % 3) else "0")
                kts.append("1")
                vals.append("0")
                nodes.append(
                    f'<text x="{cx:.1f}" y="{y}" fill="{scrambled_fill}" opacity="0" '
                    f'font-family="{MONO}" font-size="{font_size}" font-weight="{font_weight}">{escape(c_ch)}'
                    f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{";".join(kts)}" '
                    f'dur="{dur:.2f}s" calcMode="discrete" repeatCount="indefinite"/>'
                    f"</text>"
                )
            nodes.append(
                f'<text x="{cx:.1f}" y="{y}" fill="{revealed_fill}" opacity="1" '
                f'font-family="{MONO}" font-size="{font_size}" font-weight="{font_weight}">{escape(ch)}'
                f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{lock_kt};{tail_kt};1" '
                f'dur="{dur:.2f}s" calcMode="discrete" repeatCount="indefinite"/>'
                f"</text>"
            )

    return "\n  ".join(nodes)


def build_split_flap_board(x0: float, y0: float) -> str:
    """16-tile mechanical split-flap board echoing Portfolio SplitFlapText.jsx in #fcb700."""
    words = [
        "PRODUCTION-GRADE",
        "HIGH-THROUGHPUT ",
        "FAULT-TOLERANT  ",
        "ENTERPRISE-SCALE",
    ]
    n_tiles = 16
    tw, th, gap = 25, 32, 3
    dur = 12.0  # 4 phrases * 3.0s each
    flip_pool = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-")

    parts: list[str] = []
    for col in range(n_tiles):
        tx = x0 + col * (tw + gap)
        cx = tx + tw / 2.0
        parts.append(
            f'<rect x="{tx}" y="{y0}" width="{tw}" height="{th}" rx="4" fill="#0c0c0c" stroke="#262626" stroke-width="1"/>'
        )
        parts.append(
            f'<line x1="{tx + 1}" y1="{y0 + th / 2:.1f}" x2="{tx + tw - 1}" y2="{y0 + th / 2:.1f}" '
            f'stroke="#000000" stroke-width="1"/>'
        )

        stagger = col * 0.035
        # For each of the 4 words, compute its visible window inside [0..1]
        # Word 0 starts visible at t=0 so static frame shows PRODUCTION-GRADE
        windows = []
        for w_idx in range(4):
            w_start = (w_idx * 3.0 + stagger) % dur
            w_end = ((w_idx + 1) * 3.0 + stagger - 0.18) % dur
            windows.append((w_start / dur, w_end / dur))

        # Word 0: visible [0 .. w0_end], hidden [w0_end .. w0_start], visible [w0_start .. 1]
        # Words 1..3: hidden [0 .. start], visible [start .. end], hidden [end .. 1]
        for w_idx, word in enumerate(words):
            ch = word[col]
            if ch == " ":
                continue
            s_kt, e_kt = windows[w_idx]
            if w_idx == 0:
                if s_kt < 0.1:
                    kt_str = f"0;{e_kt:.4f};0.985;1"
                    val_str = "1;0;1;1"
                else:
                    kt_str = f"0;{e_kt:.4f};{s_kt:.4f};1"
                    val_str = "1;0;1;1"
            else:
                kt_str = f"0;{s_kt:.4f};{e_kt:.4f};1"
                val_str = "0;1;0;0"
            parts.append(
                f'<text x="{cx:.1f}" y="{y0 + 21.5}" text-anchor="middle" fill="{GOLD}" '
                f'opacity="{"1" if w_idx == 0 else "0"}" font-family="{MONO}" font-size="15.5" font-weight="700">'
                f'{escape(ch)}'
                f'<animate attributeName="opacity" values="{val_str}" keyTimes="{kt_str}" '
                f'dur="{dur:.1f}s" calcMode="discrete" repeatCount="indefinite"/>'
                f'</text>'
            )

        # Brief mechanical flip glyph during transition gaps between words
        flip_ch = flip_pool[(col * 5 + 3) % len(flip_pool)]
        gap_kts = ["0"]
        gap_vals = ["0"]
        for w_idx in range(4):
            g_start = ((w_idx + 1) * 3.0 + stagger - 0.16) / dur
            g_end = ((w_idx + 1) * 3.0 + stagger) / dur
            if 0.0 < g_start < g_end < 1.0:
                gap_kts.extend([f"{g_start:.4f}", f"{g_end:.4f}"])
                gap_vals.extend(["1", "0"])
        gap_kts.append("1")
        gap_vals.append("0")
        parts.append(
            f'<text x="{cx:.1f}" y="{y0 + 21.5}" text-anchor="middle" fill="{SCRAMBLE}" opacity="0" '
            f'font-family="{MONO}" font-size="15.5" font-weight="700">{escape(flip_ch)}'
            f'<animate attributeName="opacity" values="{";".join(gap_vals)}" keyTimes="{";".join(gap_kts)}" '
            f'dur="{dur:.1f}s" calcMode="discrete" repeatCount="indefinite"/>'
            f'</text>'
        )

    return "\n  ".join(parts)


def build_hero(font: TTFVectorFont) -> str:
    w, h = 1200, 560
    cx = 874.0
    a, b, t = 166.0, 96.0, 26.0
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
            f'    <line x1="{line_x1:.0f}" y1="{cy:.0f}" x2="1060" y2="{cy:.0f}" stroke="#383838" stroke-width="1"/>\n'
            f'    <text x="1068" y="{cy - 2:.0f}" fill="{GOLD}" font-family="{MONO}" font-size="11" letter-spacing="1.6">{escape(title)}</text>\n'
            f'    <text x="1068" y="{cy + 14:.0f}" fill="{MUTED}" font-family="{MONO}" font-size="10">{escape(sub)}</text>'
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

    kicker_svg = build_encrypted_text(
        "N°079 // BACKEND & FULL-STACK",
        x=64,
        y=76,
        font_size=11,
        char_w=8.4,
        revealed_fill=GOLD,
        scrambled_fill=SCRAMBLE,
        start_delay=0.10,
        reveal_step=0.055,
        loop_dur=9.0,
    )

    name_size = 72.0
    if font.measure_width("Neerad S Ramesh", name_size) > 575.0:
        name_size = 66.0
    name_svg, _ = font.render_text("Neerad S Ramesh", 64.0, 176.0, name_size, fill=GOLD, dashed_trace=True)
    split_flap_svg = build_split_flap_board(64, 276)

    body = f"""  <defs>
    <radialGradient id="stackGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{GOLD}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{GOLD}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="groundShadow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{GOLD}" stop-opacity="0.05"/>
      <stop offset="100%" stop-color="{GOLD}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="slabTop" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#282828"/>
      <stop offset="100%" stop-color="#101010"/>
    </linearGradient>
  </defs>

  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="#000000" stroke="#1f1f1f"/>

  <!-- Subtle gold radial ambience behind 3D stack -->
  <circle cx="874" cy="290" r="300" fill="url(#stackGlow)"/>
  <ellipse cx="874" cy="540" rx="230" ry="20" fill="url(#groundShadow)"/>

  <!-- Encrypted Text Kicker -->
  {kicker_svg}

  <!-- Editorial Garamond Vector Headline + TechText Dashed Trace -->
  {name_svg}

  <text x="64" y="218" fill="{BODY_TXT}" font-family="{SERIF_BODY}" font-size="17">Architecting secure, well-tested Java &amp; Spring Boot</text>
  <text x="64" y="244" fill="{BODY_TXT}" font-family="{SERIF_BODY}" font-size="17">systems, with React 19 &amp; AI pipelines on top.</text>

  <!-- Mechanical Split-Flap Board -->
  {split_flap_svg}

  <line x1="64" y1="342" x2="608" y2="342" stroke="#242424" stroke-width="1"/>

  <!-- Quiet Editorial Masthead Row -->
  <text x="64" y="374" fill="{MUTED}" font-family="{MONO}" font-size="10.5" letter-spacing="2.5">BASED IN</text>
  <text x="64" y="400" fill="{IVORY}" font-family="{SERIF_BODY}" font-size="15">Srinagar, India</text>

  <text x="224" y="374" fill="{MUTED}" font-family="{MONO}" font-size="10.5" letter-spacing="2.5">STUDYING</text>
  <text x="224" y="400" fill="{IVORY}" font-family="{SERIF_BODY}" font-size="15">B.Tech CSE · NIT Srinagar</text>

  <text x="444" y="374" fill="{MUTED}" font-family="{MONO}" font-size="10.5" letter-spacing="2.5">STATUS</text>
  <circle cx="447" cy="395" r="2.5" fill="{GOLD}">
    <animate attributeName="opacity" values="1;0.3;1" dur="3.2s" repeatCount="indefinite"/>
  </circle>
  <text x="456" y="400" fill="{IVORY}" font-family="{SERIF_BODY}" font-size="15">Open to SWE internships</text>

  <text x="64" y="480" fill="{MUTED}" font-family="{MONO}" font-size="11" letter-spacing="0.8">java 21 · spring boot · spring security · jpa · react 19 · mysql · redis · docker</text>

  <!-- Right 3D Exploded 4-Layer Architecture -->
{chr(10).join(slab_groups)}

  <!-- Gold Request Packet Dropping Through All 4 Layers -->
  <line x1="874" y1="20" x2="874" y2="400" stroke="{GOLD}" stroke-opacity="0.22" stroke-width="1" stroke-dasharray="2 5"/>
  <circle cx="874" cy="180" r="9" fill="{GOLD}" opacity="0.18">
    <animate attributeName="cy" values="20;400" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;0.18;0.18;0" keyTimes="0;0.1;0.85;1" dur="3.2s" repeatCount="indefinite"/>
  </circle>
  <circle cx="874" cy="180" r="3.5" fill="{GOLD}">
    <animate attributeName="cy" values="20;400" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.85;1" dur="3.2s" repeatCount="indefinite"/>
  </circle>
  <ellipse cx="874" cy="400" rx="0" ry="0" fill="none" stroke="{GOLD}" stroke-width="1.2" stroke-opacity="0">
    <animate attributeName="rx" values="0;0;70" keyTimes="0;0.85;1" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="ry" values="0;0;40" keyTimes="0;0.85;1" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="stroke-opacity" values="0;0.55;0" keyTimes="0;0.85;1" dur="3.2s" repeatCount="indefinite"/>
  </ellipse>"""
    return svg_wrap(w, h, "Neerad S Ramesh — Backend & Full-Stack Engineer. Exploded 3D 4-layer Spring architecture.", body)


def build_link_pill(label: str) -> str:
    h = 36
    w = round(len(label) * 8.4 + 40)
    body = (
        f'  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="8" fill="#000000" stroke="#2c2a24"/>\n'
        f'  <text x="{w / 2:.1f}" y="22.5" text-anchor="middle" fill="{GOLD}" font-family="{MONO}" '
        f'font-size="12" letter-spacing="2">{escape(label)}</text>'
    )
    return svg_wrap(w, h, label, body)


def build_section_header(method: str, path: str, status: str, latency: str) -> str:
    w, h = 1200, 72
    box_w = 68 if method == "POST" else 60
    path_x = 112 if method == "POST" else 104
    enc_path = build_encrypted_text(
        path,
        x=path_x,
        y=44,
        font_size=19,
        char_w=12.4,
        revealed_fill=GOLD,
        scrambled_fill=SCRAMBLE,
        start_delay=0.08,
        reveal_step=0.06,
        loop_dur=None,
    )
    body = f"""  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="#000000" stroke="#1f1f1f"/>
  <rect x="24" y="22" width="{box_w}" height="28" rx="6" fill="none" stroke="#5c4400"/>
  <text x="{24 + box_w / 2:.1f}" y="40.5" text-anchor="middle" fill="{GOLD}" font-family="{MONO}" font-size="12" letter-spacing="1.5">{escape(method)}</text>
  {enc_path}
  <text x="1176" y="44" text-anchor="end" font-family="{MONO}" font-size="12"><tspan fill="{IVORY}">{escape(status)}</tspan><tspan fill="{MUTED}"> · {escape(latency)}</tspan></text>"""
    return svg_wrap(w, h, f"{method} {path} — {status} ({latency})", body)


def build_about() -> str:
    w, h = 1200, 352

    def code_line(num: int, y: int, spans: list[tuple[str, str]], cursor_x: float | None = None) -> str:
        parts = [
            f'  <text x="44" y="{y}" text-anchor="end" fill="{GUTTER}" font-family="{MONO}" font-size="15">{num}</text>',
            f'  <text x="72" y="{y}" font-family="{MONO}" font-size="15" xml:space="preserve">',
        ]
        for color, txt in spans:
            parts.append(f'<tspan fill="{color}">{escape(txt)}</tspan>')
        parts.append("</text>")
        if cursor_x is not None:
            parts.append(
                f'\n  <rect x="{cursor_x}" y="{y - 13}" width="9" height="17" fill="{GOLD}">'
                f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" calcMode="discrete" repeatCount="indefinite"/>'
                f"</rect>"
            )
        return "".join(parts)

    C_P = "#5c5a54"
    C_K = GOLD
    C_S = IVORY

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
  <text x="28" y="34" fill="{MUTED}" font-family="{MONO}" font-size="11">response.json</text>
  <text x="1172" y="34" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="11">content-type: application/json</text>
  <line x1="1" y1="50" x2="{w - 1}" y2="50" stroke="#1f1f1f"/>
{chr(10).join(lines)}"""
    return svg_wrap(w, h, "JSON profile response for Neerad S Ramesh", body)


def build_project_shell(
    font: TTFVectorFont,
    kicker: str,
    title: str,
    desc1: str,
    desc2: str,
    specs: str,
    pills: list[str],
    footer_hint: str,
    scene_svg: str,
    scene_defs: str = "",
) -> str:
    w, h = 1200, 308
    title_size = 42.0
    if font.measure_width(title, title_size) > 550.0:
        title_size = 36.0
    title_svg, _ = font.render_text(title, 42.0, 102.0, title_size, fill=GOLD)

    # Render rounded tech-stack pills within x=42..615
    pill_svgs: list[str] = []
    px, py = 42, 230
    max_x = 615
    for p in pills:
        pw = max(44, round(len(p) * 6.1 + 18))
        if px + pw > max_x:
            px = 42
            py += 29
        pill_svgs.append(
            f'  <rect x="{px}" y="{py}" width="{pw}" height="24" rx="6" fill="#0e0e0e" stroke="#2a2824"/>\n'
            f'  <text x="{px + pw / 2:.1f}" y="{py + 15.5}" text-anchor="middle" fill="{IVORY}" '
            f'font-family="{MONO}" font-size="10.5">{escape(p)}</text>'
        )
        px += pw + 7
    footer_y = max(286, py + 44)

    body = f"""  <defs>
    <linearGradient id="projSlab" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#282828"/>
      <stop offset="100%" stop-color="#101010"/>
    </linearGradient>
    <radialGradient id="projGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{GOLD}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{GOLD}" stop-opacity="0"/>
    </radialGradient>
    {scene_defs}
  </defs>

  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="#000000" stroke="#1f1f1f"/>
  <circle cx="910" cy="154" r="220" fill="url(#projGlow)"/>
  <line x1="630" y1="28" x2="630" y2="{h - 28}" stroke="#191919" stroke-width="1"/>

  <!-- Left Editorial Content -->
  <text x="42" y="50" fill="{MUTED}" font-family="{MONO}" font-size="11" letter-spacing="2.2">{escape(kicker)}</text>
  {title_svg}
  <text x="42" y="138" fill="{DESC_TXT}" font-family="{SERIF_BODY}" font-size="14.5">{escape(desc1)}</text>
  <text x="42" y="162" fill="{DESC_TXT}" font-family="{SERIF_BODY}" font-size="14.5">{escape(desc2)}</text>
  <text x="42" y="206" fill="{GOLD}" font-family="{MONO}" font-size="11.5">{escape(specs)}</text>

{chr(10).join(pill_svgs)}

  <text x="42" y="{footer_y}" fill="{MUTED}" font-family="{MONO}" font-size="10.5">{escape(footer_hint)}</text>

  <!-- Right 3D Isometric Scene -->
  {scene_svg}"""
    return svg_wrap(w, h, f"{title} — {kicker}", body)


def build_project_hireiq(font: TTFVectorFont) -> str:
    # 3 upper iso slabs -> 3 lower iso output slabs with flowing #fcb700 packets
    top_nodes = [
        (725.0, 88.0, "RESUME + JD", ""),
        (905.0, 88.0, "SPRING API", "JWT · OAuth2"),
        (1085.0, 88.0, "NEMOTRON", "AI pipeline"),
    ]
    out_nodes = [
        (725.0, 224.0, "FIT SCORE"),
        (905.0, 224.0, "X-Y-Z"),
        (1085.0, 224.0, "BRIEF"),
    ]
    scene_parts = [
        '<path d="M 768 88 L 862 88" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        '<path d="M 948 88 L 1042 88" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        '<path d="M 1085 126 L 1085 164 L 725 164 L 725 198" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        '<path d="M 905 164 L 905 198" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        '<path d="M 1085 164 L 1085 198" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        f'<circle r="3" fill="{GOLD}"><animateMotion dur="1.6s" repeatCount="indefinite" path="M 768 88 L 862 88"/></circle>',
        f'<circle r="3" fill="{GOLD}"><animateMotion dur="1.6s" begin="0.7s" repeatCount="indefinite" path="M 948 88 L 1042 88"/></circle>',
        f'<circle r="2.8" fill="{GOLD}"><animateMotion dur="2.3s" begin="1.1s" repeatCount="indefinite" path="M 1085 126 L 1085 164 L 725 164 L 725 198"/></circle>',
        f'<circle r="2.8" fill="{GOLD}"><animateMotion dur="2.3s" begin="1.4s" repeatCount="indefinite" path="M 1085 126 L 1085 164 L 905 164 L 905 198"/></circle>',
        f'<circle r="2.8" fill="{GOLD}"><animateMotion dur="2.3s" begin="1.7s" repeatCount="indefinite" path="M 1085 126 L 1085 198"/></circle>',
    ]
    for cx, cy, lbl, sub in top_nodes:
        scene_parts.append(iso_slab(cx, cy, 48, 27, 14, "projSlab"))
        scene_parts.append(
            f'<text x="{cx}" y="{cy + 50:.0f}" text-anchor="middle" fill="{IVORY}" font-family="{MONO}" font-size="10">{lbl}</text>'
        )
        if sub:
            scene_parts.append(
                f'<text x="{cx}" y="{cy + 63:.0f}" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="9">{sub}</text>'
            )
    for idx, (cx, cy, lbl) in enumerate(out_nodes):
        scene_parts.append(
            f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" '
            f'dur="{4.5 + idx * 0.6:.1f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>'
            + iso_slab(cx, cy, 46, 25, 11, "projSlab")
            + f'<text x="{cx}" y="{cy + 46:.0f}" text-anchor="middle" fill="{GOLD}" font-family="{MONO}" font-size="10">{lbl}</text></g>'
        )

    return build_project_shell(
        font,
        kicker="01 // FEATURED · RAZORPAY AI BUILDATHON 2026",
        title="HireIQ",
        desc1="Full-stack AI career platform that scores resumes against job descriptions,",
        desc2="rewrites bullets with Google's X-Y-Z formula, and builds interview briefs.",
        specs="< 3s analysis   ·   80%+ test coverage   ·   7 secured endpoints",
        pills=["Spring Boot 3.3", "React 19", "Nemotron", "JWT + OAuth2", "MySQL", "Docker", "JUnit 5"],
        footer_hint="hireiq.neerad.tech ↗",
        scene_svg="\n  ".join(scene_parts),
    )


def build_project_portal(font: TTFVectorFont) -> str:
    # Left plinth CLIENT -> central 3D Vault Cube with gold keyhole -> ADMIN & STUDENT chambers
    vault = iso_slab(900.0, 128.0, 56.0, 32.0, 48.0, "projSlab", inner_grid=True)
    keyhole = (
        f'<circle cx="928" cy="166" r="5.5" fill="#000000" stroke="{GOLD}" stroke-width="1.3"/>\n'
        f'    <polygon points="925.5,171 930.5,171 932,184 924,184" fill="#000000" stroke="{GOLD}" stroke-width="1.3" stroke-linejoin="round"/>'
    )
    client_slab = iso_slab(715.0, 152.0, 42.0, 24.0, 14.0, "projSlab")
    admin_slab = iso_slab(1090.0, 96.0, 44.0, 25.0, 14.0, "projSlab")
    student_slab = iso_slab(1090.0, 206.0, 44.0, 25.0, 14.0, "projSlab")

    scene_parts = [
        '<path d="M 757 152 L 844 152" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        '<path d="M 956 144 L 1004 144 L 1004 96 L 1046 96" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        '<path d="M 956 164 L 1004 164 L 1004 206 L 1046 206" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        f'<circle r="3.2" fill="{GOLD}"><animateMotion dur="2.0s" repeatCount="indefinite" path="M 757 152 L 844 152"/></circle>',
        f'<circle r="3" fill="{GOLD}"><animateMotion dur="2.2s" begin="0.8s" repeatCount="indefinite" path="M 956 144 L 1004 144 L 1004 96 L 1046 96"/></circle>',
        f'<circle r="3" fill="{GOLD}"><animateMotion dur="2.2s" begin="1.3s" repeatCount="indefinite" path="M 956 164 L 1004 164 L 1004 206 L 1046 206"/></circle>',
        client_slab,
        f'<text x="715" y="200" text-anchor="middle" fill="{IVORY}" font-family="{MONO}" font-size="10">CLIENT</text>',
        f'<text x="715" y="213" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="9">Bearer JWT</text>',
        f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="5.5s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>{vault}\n    {keyhole}</g>',
        f'<text x="900" y="232" text-anchor="middle" fill="{GOLD}" font-family="{MONO}" font-size="10.5">JWT AUTH FILTER</text>',
        f'<text x="900" y="246" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="9">BCrypt · Security Chain</text>',
        admin_slab,
        f'<text x="1090" y="143" text-anchor="middle" fill="{IVORY}" font-family="{MONO}" font-size="10">ADMIN</text>',
        student_slab,
        f'<text x="1090" y="253" text-anchor="middle" fill="{IVORY}" font-family="{MONO}" font-size="10">STUDENT</text>',
    ]

    return build_project_shell(
        font,
        kicker="02 // SPRING SECURITY · STATELESS JWT · RBAC",
        title="Student Login Portal",
        desc1="Multi-role identity portal isolating HTTP, service, and persistence layers.",
        desc2="Custom JwtAuthFilter runs before Spring auth with BCrypt hashing at rest.",
        specs="4-layer MVC   ·   Admin & Student RBAC   ·   40+ feature-branch commits",
        pills=["Java", "Spring Boot", "Spring Security", "JWT", "Hibernate", "MySQL", "BCrypt"],
        footer_hint="github.com/Neerad079/student-portal ↗",
        scene_svg="\n  ".join(scene_parts),
    )


def build_project_forms(font: TTFVectorFont) -> str:
    # Wide TX/HQL base slab + 4 floating terraced isometric entity slabs (FORMS, QUESTIONS, USERS, RESPONSES)
    base_slab = iso_slab(905.0, 206.0, 124.0, 44.0, 16.0, "projSlab", inner_grid=True)
    entities = [
        (745.0, 80.0, "FORMS", 0.0),
        (905.0, 58.0, "QUESTIONS", 0.7),
        (1065.0, 80.0, "USERS", 1.4),
        (905.0, 124.0, "RESPONSES", 2.1),
    ]
    scene_parts = [
        base_slab,
        f'<text x="905" y="280" text-anchor="middle" fill="{GOLD}" font-family="{MONO}" font-size="10.5">TRANSACTIONAL DAO · HQL AGGREGATION</text>',
        '<path d="M 745 108 L 745 170 L 870 198" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.1"/>',
        '<path d="M 1065 108 L 1065 170 L 940 198" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.1"/>',
        f'<circle r="2.8" fill="{GOLD}"><animateMotion dur="2.4s" repeatCount="indefinite" path="M 745 108 L 745 170 L 870 198"/></circle>',
        f'<circle r="2.8" fill="{GOLD}"><animateMotion dur="2.4s" begin="1.1s" repeatCount="indefinite" path="M 1065 108 L 1065 170 L 940 198"/></circle>',
    ]
    for cx, cy, lbl, phase in entities:
        slab = iso_slab(cx, cy, 48.0, 26.0, 10.0, "projSlab")
        scene_parts.append(
            f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" '
            f'dur="5.2s" begin="{phase}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>'
            f'{slab}'
            f'<text x="{cx}" y="{cy + 4:.0f}" text-anchor="middle" fill="{IVORY}" font-family="{MONO}" font-size="9.5">{lbl}</text></g>'
        )

    return build_project_shell(
        font,
        kicker="03 // HIBERNATE ORM · NORMALIZED 3NF SCHEMA",
        title="Google Forms Clone",
        desc1="Dynamic survey engine on a normalized four-entity schema handling arbitrary",
        desc2="question types without migrations, with rollback-safe DAOs & HQL queries.",
        specs="4-entity 3NF   ·   100% rollback guarantee   ·   HQL aggregations",
        pills=["Java", "Hibernate ORM", "MySQL", "JDBC", "DAO Pattern", "HQL"],
        footer_hint="github.com/Neerad079/google-form-clone-backend ↗",
        scene_svg="\n  ".join(scene_parts),
    )


def build_project_ems(font: TTFVectorFont) -> str:
    # Dual upper blocks (REST API & THYMELEAF) -> central SERVICE cube -> 2x2 MYSQL record cluster
    rest_slab = iso_slab(760.0, 62.0, 52.0, 28.0, 12.0, "projSlab")
    thym_slab = iso_slab(1050.0, 62.0, 52.0, 28.0, 12.0, "projSlab")
    svc_slab = iso_slab(905.0, 124.0, 48.0, 26.0, 16.0, "projSlab", inner_grid=True)

    # 2x2 MySQL record cluster at bottom
    a = 24.0
    b = a * 0.577
    cluster_spec = [
        (905.0, 232.0, 28.0),
        (876.0, 248.0, 18.0),
        (934.0, 248.0, 22.0),
        (905.0, 264.0, 13.0),
    ]
    cluster = [iso_slab(cx, by - ht, a, b, ht, "projSlab") for cx, by, ht in cluster_spec]

    scene_parts = [
        '<path d="M 812 72 L 870 110" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        '<path d="M 998 72 L 940 110" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        '<path d="M 905 166 L 905 204" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        f'<circle r="3" fill="{GOLD}"><animateMotion dur="2.0s" repeatCount="indefinite" path="M 812 72 L 870 110"/></circle>',
        f'<circle r="3" fill="{GOLD}"><animateMotion dur="2.0s" begin="0.8s" repeatCount="indefinite" path="M 998 72 L 940 110"/></circle>',
        f'<circle r="3" fill="{GOLD}"><animateMotion dur="1.6s" begin="1.1s" repeatCount="indefinite" path="M 905 166 L 905 204"/></circle>',
        rest_slab,
        f'<text x="760" y="66" text-anchor="middle" fill="{IVORY}" font-family="{MONO}" font-size="10">REST API</text>',
        f'<text x="760" y="108" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="9">/api/employee</text>',
        thym_slab,
        f'<text x="1050" y="66" text-anchor="middle" fill="{IVORY}" font-family="{MONO}" font-size="10">THYMELEAF</text>',
        f'<text x="1050" y="108" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="9">/ui/employees</text>',
        svc_slab,
        f'<text x="905" y="128" text-anchor="middle" fill="{GOLD}" font-family="{MONO}" font-size="10">SERVICE</text>',
        *cluster,
        f'<text x="905" y="290" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="10">MYSQL 8 · JPA VALIDATION</text>',
    ]

    return build_project_shell(
        font,
        kicker="04 // SPRING BOOT 4 · JAVA 21 · DUAL SURFACE",
        title="Employee Management",
        desc1="Enterprise service exposing both a headless JSON API (/api/employee) and a",
        desc2="Thymeleaf UI, with Jakarta validation & @RestControllerAdvice error mapping.",
        specs="REST + Thymeleaf   ·   Jakarta validation   ·   400 / 404 / 409 contracts",
        pills=["Java 21", "Spring Boot 4", "JPA", "MySQL 8", "Thymeleaf", "Maven"],
        footer_hint="github.com/Neerad079/Employee-Management-System ↗",
        scene_svg="\n  ".join(scene_parts),
    )


def build_project_cache(font: TTFVectorFont) -> str:
    # Elevated floating 3D REDIS TTL prism hovering above wide MYSQL DB base block
    mysql_base = iso_slab(940.0, 206.0, 106.0, 44.0, 22.0, "projSlab", inner_grid=True)
    redis_prism = iso_slab(940.0, 82.0, 66.0, 32.0, 24.0, "projSlab", inner_grid=True)
    req_node = iso_slab(720.0, 128.0, 44.0, 24.0, 14.0, "projSlab")

    scene_parts = [
        mysql_base,
        f'<text x="940" y="286" text-anchor="middle" fill="{MUTED}" font-family="{MONO}" font-size="10">MYSQL PRIMARY DB</text>',
        '<line x1="940" y1="138" x2="940" y2="188" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        '<path d="M 764 128 L 874 96" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        '<path d="M 764 140 L 834 206" stroke="#383838" stroke-dasharray="3 4" stroke-width="1.2"/>',
        # Fast HIT packet: Request -> Redis -> back
        f'<circle r="3.4" fill="{GOLD}"><animateMotion dur="1.7s" repeatCount="indefinite" path="M 764 128 L 874 96 L 764 128"/></circle>',
        # Secondary MISS packet: Request -> MySQL -> hydrate Redis
        f'<circle r="2.8" fill="{IVORY}" opacity="0.85"><animateMotion dur="3.0s" begin="0.6s" repeatCount="indefinite" path="M 764 140 L 834 206 L 940 188 L 940 120"/></circle>',
        req_node,
        f'<text x="720" y="131" text-anchor="middle" fill="{IVORY}" font-family="{MONO}" font-size="10">REQUEST</text>',
        f'<text x="804" y="96" fill="{GOLD}" font-family="{MONO}" font-size="9.5">HIT</text>',
        f'<text x="784" y="190" fill="{MUTED}" font-family="{MONO}" font-size="9.5">MISS</text>',
        f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="3.6s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>'
        f'{redis_prism}'
        f'<text x="940" y="86" text-anchor="middle" fill="{GOLD}" font-family="{MONO}" font-size="11">REDIS TTL</text></g>',
    ]

    return build_project_shell(
        font,
        kicker="05 // DISTRIBUTED CACHING · CACHE-ASIDE TTL",
        title="Spring Boot Redis Cache",
        desc1="Cache-Aside architecture placing Redis in front of MySQL: first requests",
        desc2="hydrate the cache with a TTL, and repeat reads return straight from memory.",
        specs="Cache-Aside pattern   ·   TTL expiry   ·   Zero repeat DB hits",
        pills=["Java", "Spring Boot", "Redis", "MySQL", "Spring Data JPA"],
        footer_hint="github.com/Neerad079/spring-boot-redis-cache ↗",
        scene_svg="\n  ".join(scene_parts),
    )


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
                dep_spans.append(f'<tspan fill="{GUTTER}"> · </tspan>')
            dep_spans.append(f'<tspan fill="{IVORY}">{escape(d)}</tspan>')
        row_svgs.append(
            f'  <text x="40" y="{y}" fill="{GUTTER}" font-family="{MONO}" font-size="14">{escape(glyph)}</text>\n'
            f'  <text x="80" y="{y}" fill="{GOLD}" font-family="{MONO}" font-size="14">{escape(group)}</text>\n'
            f'  <text x="200" y="{y}" font-family="{MONO}" font-size="14">{"".join(dep_spans)}</text>'
        )
        y += 30

    build_y = y + 18
    body = f"""  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="#000000" stroke="#1f1f1f"/>
  <text x="40" y="40" fill="{MUTED}" font-family="{MONO}" font-size="13">$ mvn dependency:tree</text>
  <text x="40" y="74" fill="{IVORY}" font-family="{MONO}" font-size="14">com.neerad:engineer:jar:2026</text>
{chr(10).join(row_svgs)}
  <text x="40" y="{build_y}" font-family="{MONO}" font-size="14"><tspan fill="{MUTED}">[INFO] </tspan><tspan fill="{GOLD}">BUILD SUCCESS</tspan></text>
  <rect x="218" y="{build_y - 12}" width="9" height="16" fill="{GOLD}">
    <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" calcMode="discrete" repeatCount="indefinite"/>
  </rect>"""
    return svg_wrap(w, h, "Maven dependency tree of Neerad S Ramesh's tech stack", body)


def build_footer() -> str:
    w, h = 1200, 88
    body = f"""  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="#000000" stroke="#1f1f1f"/>
  <text x="28" y="50" fill="{MUTED}" font-family="{MONO}" font-size="11">HTTP/1.1 200 OK · Connection: close</text>
  <line x1="420" y1="44" x2="780" y2="44" stroke="#262626" stroke-width="1"/>
  <circle cx="420" cy="44" r="2.2" fill="{GOLD}" opacity="0">
    <animate attributeName="cx" values="420;780" dur="6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="6s" repeatCount="indefinite"/>
  </circle>
  <text x="1172" y="50" text-anchor="end" fill="{MUTED}" font-family="{MONO}" font-size="11">© 2026 Neerad S Ramesh</text>"""
    return svg_wrap(w, h, "HTTP/1.1 200 OK — Connection close — Neerad S Ramesh", body)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    gara = Path(r"C:\Windows\Fonts\GARA.TTF")
    pala = Path(r"C:\Windows\Fonts\pala.ttf")
    font = TTFVectorFont(gara if gara.exists() else pala)

    # Export Garamond 0-9 normalized glyph paths for generate_telemetry.py (works cross-platform on Ubuntu CI)
    DIGITS_JSON.write_text(json.dumps(font.export_normalized_digits(), indent=2), encoding="utf-8")

    outputs = {
        "hero.svg": build_hero(font),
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
        "project-hireiq.svg": build_project_hireiq(font),
        "project-portal.svg": build_project_portal(font),
        "project-forms.svg": build_project_forms(font),
        "project-ems.svg": build_project_ems(font),
        "project-cache.svg": build_project_cache(font),
        "stack.svg": build_stack(),
        "footer.svg": build_footer(),
    }

    for name, content in outputs.items():
        (ASSETS_DIR / name).write_text(content, encoding="utf-8")

    print(f"Generated {len(outputs)} v3 Obsidian & Gold SVGs in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
