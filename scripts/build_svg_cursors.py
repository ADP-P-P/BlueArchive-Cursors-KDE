#!/usr/bin/env python3
"""Generate KDE Plasma 6 SVG scalable cursors (cursors_scalable/) and high-DPI
SVG-rendered Xcursor fallbacks (cursors/) for BlueArchive and BlueArchive-Mini.
"""

from __future__ import annotations

import json
import math
import os
import shutil
import struct
import sys
from pathlib import Path

from PySide6.QtCore import QByteArray
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
KDE_OUT_ROOT = REPO_ROOT / "kde"

# Complete primary cursor -> alias mapping for BlueArchive SVG themes,
# covering all KDE Breeze, X11, GTK/Qt, and Wayland cursor-shape-v1 roles.
SVG_ROLE_MAP: dict[str, list[str]] = {
    "default": [
        "left_ptr",
        "arrow",
        "top_left_arrow",
        "wayland-cursor",
        "x-cursor",
    ],
    "right_ptr": [],
    "copy": [
        "dnd-copy",
        "1081e37283d90000800003c07f3ef6bf",
        "6407b0e94181790501fd1e167b474872",
        "b66166c04f8c3109214a4fbd64a50fc8",
    ],
    "alias": [
        "link",
        "dnd-link",
        "3085a0e285430894940527032f8b26df",
        "640fb0e74195791501fd1ed57b41487f",
        "a2a266d0498c3104214a47bd64ab0fc8",
    ],
    "context-menu": [],
    "dnd-ask": [],
    "no-drop": [
        "dnd-no-drop",
        "forbidden",
    ],
    "help": [
        "question_arrow",
        "whats_this",
        "left_ptr_help",
        "5c6cd98b3f3ebcb1f9c7f1c204630408",
        "d9ce0ab605698f320427677b458ad60b",
    ],
    "progress": [
        "left_ptr_watch",
        "half-busy",
        "00000000000000020006000e7e9ffc3f",
        "08e8e1c95fe2fc01f976f1e063a24ccd",
        "3ecb610c1bf2410f44200f48c40d3599",
    ],
    "wait": [
        "watch",
    ],
    "text": [
        "xterm",
        "ibeam",
    ],
    "vertical-text": [],
    "not-allowed": [
        "circle",
        "crossed_circle",
        "03b6e0fcb3499374a867c041f52298f0",
    ],
    "size_ver": [
        "size-ver",
        "ns-resize",
        "n-resize",
        "s-resize",
        "v_double_arrow",
        "sb_v_double_arrow",
        "top_side",
        "bottom_side",
        "double_arrow",
        "00008160000006810000408080010102",
        "2870a09082c103050810ffdffffe0204",
    ],
    "size_hor": [
        "size-hor",
        "ew-resize",
        "e-resize",
        "w-resize",
        "h_double_arrow",
        "sb_h_double_arrow",
        "left_side",
        "right_side",
        "028006030e0e7ebffc7f7070c0600140",
    ],
    "size_fdiag": [
        "size-fdiag",
        "nwse-resize",
        "nw-resize",
        "se-resize",
        "top_left_corner",
        "bottom_right_corner",
        "bd_double_arrow",
        "c7088f0f3e6c8088236ef8e1e3e70000",
    ],
    "size_bdiag": [
        "size-bdiag",
        "nesw-resize",
        "ne-resize",
        "sw-resize",
        "top_right_corner",
        "bottom_left_corner",
        "fd_double_arrow",
        "fcf1c3c7cd4491d801f1e1c78f100000",
    ],
    "col-resize": [
        "split_h",
        "14fef782d02440884392942c11205230",
    ],
    "row-resize": [
        "split_v",
    ],
    "fleur": [
        "size_all",
        "move",
    ],
    "all-scroll": [],
    "pointer": [
        "hand",
        "hand1",
        "hand2",
        "pointing_hand",
        "9d800788f1b08800ae810202380a0822",
        "e29285e634086352946a0e7090d73106",
    ],
    "grab": [
        "openhand",
    ],
    "grabbing": [
        "closedhand",
        "dnd-move",
        "dnd-none",
        "4498f0e0c1937ffe01fd06f973665830",
        "9081237383d90e509aa00f00170e968f",
        "fcf21c00b30f7e3f83fe0dfd12e71cff",
    ],
    "crosshair": [
        "cross",
        "tcross",
        "cross_reverse",
        "diamond_cross",
    ],
    "cell": [
        "plus",
    ],
    "pencil": [
        "draft",
        "draft_large",
        "draft_small",
    ],
    "color-picker": [],
    "center_ptr": [
        "up-arrow",
        "sb_up_arrow",
    ],
    "down-arrow": [
        "sb_down_arrow",
    ],
    "left-arrow": [
        "sb_left_arrow",
    ],
    "right-arrow": [
        "sb_right_arrow",
    ],
    "zoom-in": [],
    "zoom-out": [],
    "pirate": [],
}

BLUE = "#128afa"
WHITE = "#ffffff"
NOMINAL_SIZE = 32
RASTER_SIZES = [24, 32, 48, 64, 96]
STATIC_DELAY_MS = 50
MINI_SCALE = 0.70

SHADOW_FILTER = (
    '<filter id="shadow" x="-40%" y="-40%" width="180%" height="180%" '
    'color-interpolation-filters="sRGB">'
    '<feGaussianBlur stdDeviation="1.15"/>'
    "</filter>"
)
SHADOW_FILTER_SOFT = (
    '<filter id="shadow" x="-40%" y="-40%" width="180%" height="180%" '
    'color-interpolation-filters="sRGB">'
    '<feGaussianBlur stdDeviation="1.25"/>'
    "</filter>"
)


def rounded_polygon_geometry(
    pts: list[tuple[float, float]], radii: list[float] | float, samples_per_corner: int = 10
) -> tuple[str, list[tuple[float, float]]]:
    """Return (SVG path string, sampled convex polygon points) for a rounded polygon."""
    n = len(pts)
    r_list = [float(radii)] * n if isinstance(radii, (int, float)) else [float(r) for r in radii]

    svg_parts: list[str] = []
    poly_pts: list[tuple[float, float]] = []

    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p_curr = pts[i]
        p_next = pts[(i + 1) % n]
        r = r_list[i]

        v1 = (p_prev[0] - p_curr[0], p_prev[1] - p_curr[1])
        v2 = (p_next[0] - p_curr[0], p_next[1] - p_curr[1])
        len1 = math.hypot(*v1)
        len2 = math.hypot(*v2)
        u1 = (v1[0] / len1, v1[1] / len1)
        u2 = (v2[0] / len2, v2[1] / len2)

        dot = max(-1.0, min(1.0, u1[0] * u2[0] + u1[1] * u2[1]))
        half_angle = math.acos(dot) / 2.0
        dist = r / math.tan(half_angle) if half_angle > 1e-6 else 0.0
        dist = min(dist, len1 * 0.45, len2 * 0.45)

        t1 = (p_curr[0] + u1[0] * dist, p_curr[1] + u1[1] * dist)
        t2 = (p_curr[0] + u2[0] * dist, p_curr[1] + u2[1] * dist)

        if i == 0:
            svg_parts.append(f"M {t1[0]:.3f} {t1[1]:.3f}")
        else:
            svg_parts.append(f"L {t1[0]:.3f} {t1[1]:.3f}")
        svg_parts.append(f"Q {p_curr[0]:.3f} {p_curr[1]:.3f} {t2[0]:.3f} {t2[1]:.3f}")

        # Sample quadratic Bezier curve t1 -> p_curr -> t2 for polygon clipping
        for s in range(samples_per_corner + 1):
            t = s / samples_per_corner
            mt = 1.0 - t
            qx = mt * mt * t1[0] + 2 * mt * t * p_curr[0] + t * t * t2[0]
            qy = mt * mt * t1[1] + 2 * mt * t * p_curr[1] + t * t * t2[1]
            poly_pts.append((qx, qy))

    svg_parts.append("Z")
    return " ".join(svg_parts), poly_pts


def pill_polygon(x: float, y: float, w: float, h: float, arc_steps: int = 12) -> list[tuple[float, float]]:
    """Sample a vertical rounded pill (rx = w / 2) into a convex polygon."""
    r = w / 2.0
    cx = x + r
    top_cy = y + r
    bot_cy = y + h - r
    pts: list[tuple[float, float]] = []
    # Top semicircle: pi -> 2*pi (left to right across top)
    for i in range(arc_steps + 1):
        a = math.pi + math.pi * (i / arc_steps)
        pts.append((cx + r * math.cos(a), top_cy + r * math.sin(a)))
    # Bottom semicircle: 0 -> pi (right to left across bottom)
    for i in range(arc_steps + 1):
        a = math.pi * (i / arc_steps)
        pts.append((cx + r * math.cos(a), bot_cy + r * math.sin(a)))
    return pts


def clip_polygon_convex(
    subject: list[tuple[float, float]], clip_poly: list[tuple[float, float]]
) -> list[tuple[float, float]]:
    """Sutherland-Hodgman clipping against a clockwise (screen-coords) convex polygon."""
    if not subject or len(clip_poly) < 3:
        return []

    # Determine orientation of clip_poly in screen coordinates
    area2 = sum(
        clip_poly[i][0] * clip_poly[(i + 1) % len(clip_poly)][1]
        - clip_poly[(i + 1) % len(clip_poly)][0] * clip_poly[i][1]
        for i in range(len(clip_poly))
    )
    sign = 1.0 if area2 >= 0 else -1.0

    def inside(p: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> bool:
        return sign * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) >= -1e-9

    def intersect(
        p1: tuple[float, float], p2: tuple[float, float], a: tuple[float, float], b: tuple[float, float]
    ) -> tuple[float, float]:
        dcx, dcy = a[0] - b[0], a[1] - b[1]
        dpx, dpy = p1[0] - p2[0], p1[1] - p2[1]
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dcx * dpy - dcy * dpx
        if abs(denom) < 1e-12:
            return p2
        return ((n1 * dpx - n2 * dcx) / denom, (n1 * dpy - n2 * dcy) / denom)

    output = list(subject)
    for i in range(len(clip_poly)):
        a = clip_poly[i]
        b = clip_poly[(i + 1) % len(clip_poly)]
        inp = output
        output = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output


POINTER_PTS = [(4.4, 0.9), (24.4, 14.9), (7.0, 25.2)]
POINTER_PATH, POINTER_CLIP_POLY = rounded_polygon_geometry(POINTER_PTS, [1.8, 2.2, 2.1])
POINTER_SMALL_PTS = [(3.2, 0.8), (20.8, 13.0), (5.5, 22.0)]
POINTER_SMALL_PATH, _ = rounded_polygon_geometry(POINTER_SMALL_PTS, [1.5, 1.9, 1.8])
PILL_CLIP_POLY = pill_polygon(13.0, 1.0, 6.0, 30.0)


def wrap_svg(body: str, defs: str = "", scale: float = 1.0) -> str:
    if abs(scale - 1.0) > 1e-6:
        content = f'<g transform="translate(16,16) scale({scale:.4f}) translate(-16,-16)">{body}</g>'
    else:
        content = body
    defs_block = f"<defs>{defs}</defs>" if defs else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'
        f"{defs_block}{content}</svg>\n"
    )


def svg_pointer(fill: str, scale: float) -> str:
    body = (
        f'<path d="{POINTER_PATH}" transform="translate(-0.7, 2.1)" '
        f'fill="#000000" opacity="0.24" filter="url(#shadow)"/>'
        f'<path d="{POINTER_PATH}" fill="{fill}"/>'
    )
    return wrap_svg(body, defs=SHADOW_FILTER_SOFT, scale=scale)


def svg_help(scale: float) -> str:
    # Blue halo ring sits behind/around the top-right shoulder of the white pointer
    cx, cy, r = 19.2, 6.8, 4.3
    a_start = math.radians(125)
    a_end = math.radians(212)
    x1 = cx + r * math.cos(a_end)
    y1 = cy + r * math.sin(a_end)
    x2 = cx + r * math.cos(a_start)
    y2 = cy + r * math.sin(a_start)
    halo_d = f"M {x1:.3f} {y1:.3f} A {r:.3f} {r:.3f} 0 1 1 {x2:.3f} {y2:.3f}"
    body = (
        f'<path d="{POINTER_PATH}" transform="translate(-0.7, 2.1)" '
        f'fill="#000000" opacity="0.24" filter="url(#shadow)"/>'
        f'<path d="{halo_d}" transform="translate(-0.3, 0.9)" fill="none" '
        f'stroke="{BLUE}" stroke-width="2.0" stroke-linecap="round" opacity="0.30" filter="url(#shadow)"/>'
        f'<path d="{halo_d}" fill="none" stroke="{BLUE}" stroke-width="1.95" stroke-linecap="round"/>'
        f'<path d="{POINTER_PATH}" fill="{WHITE}"/>'
    )
    return wrap_svg(body, defs=SHADOW_FILTER_SOFT, scale=scale)


def svg_not_allowed(scale: float) -> str:
    ring_and_slash = (
        '<circle cx="16" cy="16" r="10.4" fill="none" stroke="__COL__" stroke-width="5.0"/>'
        '<line x1="8.7" y1="23.3" x2="23.3" y2="8.7" stroke="__COL__" stroke-width="4.4" stroke-linecap="butt"/>'
    )
    sh = (
        '<g transform="translate(-0.5, 1.6)" opacity="0.24" filter="url(#shadow)">'
        f'{ring_and_slash.replace("__COL__", "#000000")}</g>'
    )
    fg = ring_and_slash.replace("__COL__", BLUE)
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_pill_split(angle_deg: float, top_color: str, bottom_color: str, scale: float) -> str:
    # Draw two half-pills meeting cleanly at y=16 — no <clipPath> needed (QtSvg ignores clipPath).
    top_half = "M 13 16 L 13 4 A 3 3 0 0 1 19 4 L 19 16 Z"
    bot_half = "M 13 16 L 19 16 L 19 28 A 3 3 0 0 1 13 28 Z"
    pill_sh = (
        '<g transform="translate(-0.5, 1.5)" opacity="0.24" filter="url(#shadow)">'
        f'<rect x="13" y="1" width="6" height="30" rx="3" fill="#000000" '
        f'transform="rotate({angle_deg:.1f} 16 16)"/>'
        "</g>"
    )
    pill_fg = (
        f'<g transform="rotate({angle_deg:.1f} 16 16)">'
        f'<path d="{top_half}" fill="{top_color}"/>'
        f'<path d="{bot_half}" fill="{bottom_color}"/>'
        "</g>"
    )
    return wrap_svg(pill_sh + pill_fg, defs=SHADOW_FILTER, scale=scale)


def svg_fleur(scale: float) -> str:
    # Two L-shaped paths meeting along the diagonal (13,13)-(19,19), no <clipPath>.
    blue_l = "M 13 13 L 13 4 A 3 3 0 0 1 19 4 L 19 13 L 28 13 A 3 3 0 0 1 28 19 L 19 19 Z"
    white_l = "M 13 13 L 4 13 A 3 3 0 0 0 4 19 L 13 19 L 13 28 A 3 3 0 0 0 19 28 L 19 19 Z"
    sh = (
        '<g transform="translate(-0.5, 1.5)" opacity="0.22" filter="url(#shadow)">'
        '<rect x="13" y="1" width="6" height="30" rx="3" fill="#000000"/>'
        '<rect x="1" y="13" width="30" height="6" rx="3" fill="#000000"/>'
        "</g>"
    )
    fg = f'<path d="{blue_l}" fill="{BLUE}"/><path d="{white_l}" fill="{WHITE}"/>'
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_crosshair(scale: float) -> str:
    sh = (
        '<g transform="translate(-0.4, 1.4)" opacity="0.22" filter="url(#shadow)">'
        '<rect x="13.2" y="0.8" width="5.6" height="30.4" rx="2.8" fill="#000000"/>'
        '<rect x="0.8" y="13.2" width="30.4" height="5.6" rx="2.8" fill="#000000"/>'
        "</g>"
    )
    fg = (
        f'<rect x="13.2" y="0.8" width="5.6" height="30.4" rx="2.8" fill="{WHITE}"/>'
        f'<rect x="0.8" y="13.2" width="30.4" height="5.6" rx="2.8" fill="{WHITE}"/>'
    )
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_pencil(scale: float) -> str:
    # Build vertical pencil pointing down centered at x=16, rotated +45° around (16,16),
    # directly segmented into parts so no <clipPath> is needed.
    full_silhouette = (
        "M 13.3 5.3 A 2.7 2.7 0 0 1 18.7 5.3 "
        "L 18.7 22.8 L 16.55 29.0 A 0.58 0.58 0 0 1 15.45 29.0 L 13.3 22.8 Z"
    )
    eraser_cap = "M 13.3 6.8 L 13.3 5.3 A 2.7 2.7 0 0 1 18.7 5.3 L 18.7 6.8 Z"
    band_top = '<rect x="13.3" y="6.8" width="5.4" height="1.5" fill="' + WHITE + '"/>'
    shaft = '<rect x="13.3" y="8.3" width="5.4" height="13.5" fill="' + BLUE + '"/>'
    band_bot = '<rect x="13.3" y="21.8" width="5.4" height="1.5" fill="' + WHITE + '"/>'
    nib = "M 13.3 23.3 L 18.7 23.3 L 16.55 29.0 A 0.58 0.58 0 0 1 15.45 29.0 Z"

    sh = (
        f'<g transform="translate(-0.5, 1.4)" opacity="0.22" filter="url(#shadow)">'
        f'<path d="{full_silhouette}" fill="#000000" transform="rotate(45 16 16)"/>'
        "</g>"
    )
    fg = (
        '<g transform="rotate(45 16 16)">'
        f'<path d="{eraser_cap}" fill="{BLUE}"/>'
        f"{band_top}{shaft}{band_bot}"
        f'<path d="{nib}" fill="{BLUE}"/>'
        "</g>"
    )
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_center_ptr(scale: float) -> str:
    arrow_d = (
        "M 15.35 2.55 Q 16.0 1.65 16.65 2.55 "
        "L 21.1 9.55 Q 21.55 10.25 20.65 10.25 "
        "L 18.65 10.25 L 18.65 28.0 A 2.65 2.65 0 0 1 13.35 28.0 "
        "L 13.35 10.25 L 11.35 10.25 Q 10.45 10.25 10.9 9.55 Z"
    )
    sh = (
        f'<path d="{arrow_d}" transform="translate(-0.5, 1.5)" '
        f'fill="#000000" opacity="0.23" filter="url(#shadow)"/>'
    )
    fg = f'<path d="{arrow_d}" fill="{BLUE}"/>'
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_wait_frame(frame_idx: int, scale: float) -> str:
    cx, cy, r, sw = 16.0, 16.0, 9.6, 7.7
    center_deg = -90.0 + frame_idx * 30.0
    a1 = math.radians(center_deg - 44.0)
    a2 = math.radians(center_deg + 44.0)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
    arc_d = f"M {x1:.3f} {y1:.3f} A {r:.3f} {r:.3f} 0 0 1 {x2:.3f} {y2:.3f}"

    sh = (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" transform="translate(-0.4, 1.4)" '
        f'fill="none" stroke="#000000" stroke-width="{sw}" opacity="0.22" filter="url(#shadow)"/>'
    )
    fg = (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{WHITE}" stroke-width="{sw}"/>'
        f'<path d="{arc_d}" fill="none" stroke="{BLUE}" stroke-width="{sw}" stroke-linecap="round"/>'
    )
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def _triangle_grid(
    x0: float, y0: float, x1: float, y1: float, cols: int, rows: int
) -> list[tuple[list[tuple[float, float]], float, float]]:
    dx = (x1 - x0) / cols
    dy = (y1 - y0) / rows
    pts: list[list[tuple[float, float]]] = []
    for r in range(rows + 1):
        row_pts = []
        for c in range(cols + 1):
            px = x0 + c * dx
            py = y0 + r * dy
            if 0 < c < cols:
                px += math.sin(r * 2.1 + c * 1.7) * dx * 0.14
            if 0 < r < rows:
                py += math.cos(r * 1.3 + c * 2.5) * dy * 0.14
            row_pts.append((px, py))
        pts.append(row_pts)

    tris = []
    for r in range(rows):
        for c in range(cols):
            p00, p10 = pts[r][c], pts[r][c + 1]
            p01, p11 = pts[r + 1][c], pts[r + 1][c + 1]
            pair = [(p00, p10, p11), (p00, p11, p01)] if (r + c) % 2 == 0 else [(p00, p10, p01), (p10, p11, p01)]
            for a, b, d in pair:
                cx = (a[0] + b[0] + d[0]) / 3.0
                cy = (a[1] + b[1] + d[1]) / 3.0
                tris.append(([a, b, d], cx, cy))
    return tris


def _preclip_triangles(
    tris: list[tuple[list[tuple[float, float]], float, float]], clip_poly: list[tuple[float, float]]
) -> list[tuple[str, float, float]]:
    out = []
    for tri, cx, cy in tris:
        clipped = clip_polygon_convex(tri, clip_poly)
        if len(clipped) >= 3:
            pts_str = " ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in clipped)
            out.append((pts_str, cx, cy))
    return out


TEXT_TRIS_CLIPPED = _preclip_triangles(_triangle_grid(12.5, 0.5, 19.5, 31.5, cols=2, rows=8), PILL_CLIP_POLY)
BG_TRIS_CLIPPED = _preclip_triangles(_triangle_grid(3.5, 0.0, 26.5, 26.5, cols=5, rows=5), POINTER_CLIP_POLY)


def svg_text_frame(frame_idx: int, scale: float) -> str:
    sh = (
        '<rect x="13" y="1" width="6" height="30" rx="3" transform="translate(-0.5, 1.4)" '
        'fill="#000000" opacity="0.22" filter="url(#shadow)"/>'
    )
    fg_parts = [f'<rect x="13" y="1" width="6" height="30" rx="3" fill="{WHITE}"/>']
    if frame_idx > 0:
        u = frame_idx / 20.0
        wave_y = 35.0 - u * 39.0
        edge_fade = math.sin(min(1.0, u) * math.pi) ** 0.45
        for idx, (pts_str, _cx, cy) in enumerate(TEXT_TRIS_CLIPPED):
            jitter = ((idx * 37) % 7 - 3) * 0.55
            dist = abs((cy + jitter) - wave_y)
            alpha = min(0.95, math.exp(-(dist * dist) / (2.0 * 4.4 * 4.4)) * 0.95 * edge_fade)
            if alpha > 0.03:
                fg_parts.append(f'<polygon points="{pts_str}" fill="{BLUE}" fill-opacity="{alpha:.3f}"/>')
    return wrap_svg(sh + "".join(fg_parts), defs=SHADOW_FILTER, scale=scale)


def svg_vertical_text_frame(frame_idx: int, scale: float) -> str:
    sh = (
        '<rect x="1" y="13" width="30" height="6" rx="3" transform="translate(-0.5, 1.4)" '
        'fill="#000000" opacity="0.22" filter="url(#shadow)"/>'
    )
    fg_parts = [f'<rect x="13" y="1" width="6" height="30" rx="3" fill="{WHITE}"/>']
    if frame_idx > 0:
        u = frame_idx / 20.0
        wave_y = 35.0 - u * 39.0
        edge_fade = math.sin(min(1.0, u) * math.pi) ** 0.45
        for idx, (pts_str, _cx, cy) in enumerate(TEXT_TRIS_CLIPPED):
            jitter = ((idx * 37) % 7 - 3) * 0.55
            dist = abs((cy + jitter) - wave_y)
            alpha = min(0.95, math.exp(-(dist * dist) / (2.0 * 4.4 * 4.4)) * 0.95 * edge_fade)
            if alpha > 0.03:
                fg_parts.append(f'<polygon points="{pts_str}" fill="{BLUE}" fill-opacity="{alpha:.3f}"/>')
    fg = f'<g transform="rotate(90 16 16)">{"".join(fg_parts)}</g>'
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def _badge_pointer_base(badge_sh: str, badge_fg: str, scale: float) -> str:
    sh = (
        '<g transform="translate(-0.6, 1.8)" opacity="0.24" filter="url(#shadow)">'
        f'<path d="{POINTER_SMALL_PATH}" fill="#000000"/>'
        f"{badge_sh}"
        "</g>"
    )
    fg = f'<path d="{POINTER_SMALL_PATH}" fill="{WHITE}"/>' + badge_fg
    return wrap_svg(sh + fg, defs=SHADOW_FILTER_SOFT, scale=scale)


def svg_right_ptr(scale: float) -> str:
    body = (
        '<g transform="translate(32, 0) scale(-1, 1)">'
        f'<path d="{POINTER_PATH}" transform="translate(0.7, 2.1)" '
        'fill="#000000" opacity="0.24" filter="url(#shadow)"/>'
        f'<path d="{POINTER_PATH}" fill="{WHITE}"/>'
        "</g>"
    )
    return wrap_svg(body, defs=SHADOW_FILTER_SOFT, scale=scale)


def svg_copy(scale: float) -> str:
    bx, by, br = 22.8, 23.6, 6.2
    badge_sh = f'<circle cx="{bx}" cy="{by}" r="{br}" fill="#000000"/>'
    badge_fg = (
        f'<circle cx="{bx}" cy="{by}" r="{br}" fill="{BLUE}"/>'
        f'<rect x="{bx - 1.15:.2f}" y="{by - 3.6:.2f}" width="2.3" height="7.2" rx="1.15" fill="{WHITE}"/>'
        f'<rect x="{bx - 3.6:.2f}" y="{by - 1.15:.2f}" width="7.2" height="2.3" rx="1.15" fill="{WHITE}"/>'
    )
    return _badge_pointer_base(badge_sh, badge_fg, scale=scale)


def svg_alias(scale: float) -> str:
    bx, by, br = 22.8, 23.6, 6.2
    badge_sh = f'<circle cx="{bx}" cy="{by}" r="{br}" fill="#000000"/>'
    arrow_curve = (
        '<path d="M 19.4 26.2 Q 19.8 22.2 24.6 22.2" fill="none" '
        f'stroke="{WHITE}" stroke-width="2.0" stroke-linecap="round"/>'
        '<path d="M 22.8 20.0 L 25.7 22.2 L 22.8 24.4" fill="none" '
        f'stroke="{WHITE}" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    badge_fg = f'<circle cx="{bx}" cy="{by}" r="{br}" fill="{BLUE}"/>{arrow_curve}'
    return _badge_pointer_base(badge_sh, badge_fg, scale=scale)


def svg_context_menu(scale: float) -> str:
    card_pts = [(16.8, 17.6), (29.2, 17.6), (29.2, 27.6), (26.6, 29.8), (16.8, 29.8)]
    card_path, _ = rounded_polygon_geometry(card_pts, [2.0, 2.0, 1.2, 1.2, 2.0])
    badge_sh = f'<path d="{card_path}" fill="#000000"/>'
    badge_fg = (
        f'<path d="{card_path}" fill="{BLUE}"/>'
        f'<rect x="19.3" y="20.4" width="7.4" height="1.7" rx="0.85" fill="{WHITE}"/>'
        f'<rect x="19.3" y="23.2" width="7.4" height="1.7" rx="0.85" fill="{WHITE}"/>'
        f'<rect x="19.3" y="26.0" width="5.2" height="1.7" rx="0.85" fill="{WHITE}"/>'
    )
    return _badge_pointer_base(badge_sh, badge_fg, scale=scale)


def svg_dnd_ask(scale: float) -> str:
    bx, by, br = 22.8, 23.6, 6.2
    badge_sh = f'<circle cx="{bx}" cy="{by}" r="{br}" fill="#000000"/>'
    q_path = (
        "M 20.8 21.1 C 20.8 19.6 21.7 18.9 22.9 18.9 "
        "C 24.1 18.9 24.9 19.6 24.9 20.7 "
        "C 24.9 21.7 24.1 22.2 23.4 22.7 "
        "C 22.9 23.0 22.8 23.4 22.8 23.9"
    )
    badge_fg = (
        f'<circle cx="{bx}" cy="{by}" r="{br}" fill="{BLUE}"/>'
        f'<path d="{q_path}" fill="none" stroke="{WHITE}" stroke-width="1.9" stroke-linecap="round"/>'
        f'<circle cx="22.8" cy="26.4" r="1.15" fill="{WHITE}"/>'
    )
    return _badge_pointer_base(badge_sh, badge_fg, scale=scale)


def svg_no_drop(scale: float) -> str:
    bx, by, br = 22.8, 23.6, 6.2
    badge_sh = f'<circle cx="{bx}" cy="{by}" r="{br}" fill="#000000"/>'
    badge_fg = (
        f'<circle cx="{bx}" cy="{by}" r="{br}" fill="{BLUE}"/>'
        f'<circle cx="{bx}" cy="{by}" r="3.6" fill="none" stroke="{WHITE}" stroke-width="1.7"/>'
        f'<line x1="{bx - 2.5:.2f}" y1="{by + 2.5:.2f}" x2="{bx + 2.5:.2f}" y2="{by - 2.5:.2f}" '
        f'stroke="{WHITE}" stroke-width="1.7" stroke-linecap="butt"/>'
    )
    return _badge_pointer_base(badge_sh, badge_fg, scale=scale)


def svg_zoom_in(scale: float) -> str:
    lens_cx, lens_cy, lens_r = 12.6, 12.6, 8.2
    handle = (
        '<line x1="18.9" y1="18.9" x2="27.4" y2="27.4" '
        'stroke="__COL__" stroke-width="4.8" stroke-linecap="round"/>'
    )
    ring = (
        f'<circle cx="{lens_cx}" cy="{lens_cy}" r="{lens_r}" '
        'fill="none" stroke="__COL__" stroke-width="3.6"/>'
    )
    plus = (
        '<rect x="11.3" y="8.4" width="2.6" height="8.4" rx="1.3" fill="__COL__"/>'
        '<rect x="8.4" y="11.3" width="8.4" height="2.6" rx="1.3" fill="__COL__"/>'
    )
    sh = (
        '<g transform="translate(-0.5, 1.5)" opacity="0.24" filter="url(#shadow)">'
        f'{handle.replace("__COL__", "#000000")}'
        f'{ring.replace("__COL__", "#000000")}'
        f'{plus.replace("__COL__", "#000000")}'
        "</g>"
    )
    fg = (
        handle.replace("__COL__", BLUE)
        + ring.replace("__COL__", WHITE)
        + plus.replace("__COL__", BLUE)
    )
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_zoom_out(scale: float) -> str:
    lens_cx, lens_cy, lens_r = 12.6, 12.6, 8.2
    handle = (
        '<line x1="18.9" y1="18.9" x2="27.4" y2="27.4" '
        'stroke="__COL__" stroke-width="4.8" stroke-linecap="round"/>'
    )
    ring = (
        f'<circle cx="{lens_cx}" cy="{lens_cy}" r="{lens_r}" '
        'fill="none" stroke="__COL__" stroke-width="3.6"/>'
    )
    minus = '<rect x="8.4" y="11.3" width="8.4" height="2.6" rx="1.3" fill="__COL__"/>'
    sh = (
        '<g transform="translate(-0.5, 1.5)" opacity="0.24" filter="url(#shadow)">'
        f'{handle.replace("__COL__", "#000000")}'
        f'{ring.replace("__COL__", "#000000")}'
        f'{minus.replace("__COL__", "#000000")}'
        "</g>"
    )
    fg = (
        handle.replace("__COL__", BLUE)
        + ring.replace("__COL__", WHITE)
        + minus.replace("__COL__", BLUE)
    )
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_dir_arrow(angle_deg: float, scale: float) -> str:
    arrow_d = (
        "M 15.35 2.55 Q 16.0 1.65 16.65 2.55 "
        "L 21.1 9.55 Q 21.55 10.25 20.65 10.25 "
        "L 18.65 10.25 L 18.65 28.0 A 2.65 2.65 0 0 1 13.35 28.0 "
        "L 13.35 10.25 L 11.35 10.25 Q 10.45 10.25 10.9 9.55 Z"
    )
    sh = (
        '<g transform="translate(-0.5, 1.5)" opacity="0.23" filter="url(#shadow)">'
        f'<path d="{arrow_d}" fill="#000000" transform="rotate({angle_deg:.1f} 16 16)"/>'
        "</g>"
    )
    fg = f'<path d="{arrow_d}" fill="{BLUE}" transform="rotate({angle_deg:.1f} 16 16)"/>'
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_pirate(scale: float) -> str:
    cx, cy, r = 16.0, 16.0, 11.2
    arcs = []
    for base_deg in (0, 90, 180, 270):
        a1 = math.radians(base_deg + 16)
        a2 = math.radians(base_deg + 74)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
        arcs.append(
            f'<path d="M {x1:.3f} {y1:.3f} A {r:.3f} {r:.3f} 0 0 1 {x2:.3f} {y2:.3f}" '
            'fill="none" stroke="__COL__" stroke-width="3.2" stroke-linecap="round"/>'
        )
    arcs_str = "".join(arcs)
    cross_x = (
        '<g transform="rotate(45 16 16)">'
        '<rect x="13.8" y="8.6" width="4.4" height="14.8" rx="2.2" fill="__COL__"/>'
        '<rect x="8.6" y="13.8" width="14.8" height="4.4" rx="2.2" fill="__COL__"/>'
        "</g>"
    )
    sh = (
        '<g transform="translate(-0.5, 1.5)" opacity="0.24" filter="url(#shadow)">'
        f'{arcs_str.replace("__COL__", "#000000")}'
        f'{cross_x.replace("__COL__", "#000000")}'
        "</g>"
    )
    fg = arcs_str.replace("__COL__", WHITE) + cross_x.replace("__COL__", BLUE)
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_grab(scale: float) -> str:
    fingers_and_palm = (
        '<rect x="9.8" y="4.8" width="3.5" height="11.8" rx="1.75" fill="__COL__"/>'
        '<rect x="14.0" y="3.2" width="3.5" height="13.4" rx="1.75" fill="__COL__"/>'
        '<rect x="18.2" y="4.5" width="3.5" height="12.1" rx="1.75" fill="__COL__"/>'
        '<rect x="22.4" y="7.8" width="3.3" height="10.2" rx="1.65" fill="__COL__"/>'
        '<rect x="5.6" y="13.2" width="3.6" height="9.0" rx="1.8" transform="rotate(-32 7.4 17.7)" fill="__COL__"/>'
        '<rect x="9.8" y="13.2" width="15.9" height="10.6" rx="4.2" fill="__COL__"/>'
    )
    cuff = '<rect x="11.2" y="25.0" width="13.1" height="3.6" rx="1.8" fill="__COL__"/>'
    sh = (
        '<g transform="translate(-0.5, 1.5)" opacity="0.23" filter="url(#shadow)">'
        f'{fingers_and_palm.replace("__COL__", "#000000")}'
        f'{cuff.replace("__COL__", "#000000")}'
        "</g>"
    )
    fg = fingers_and_palm.replace("__COL__", WHITE) + cuff.replace("__COL__", BLUE)
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_grabbing(scale: float) -> str:
    fist = (
        '<rect x="9.6" y="9.8" width="3.6" height="7.4" rx="1.8" fill="__COL__"/>'
        '<rect x="13.8" y="8.8" width="3.6" height="8.4" rx="1.8" fill="__COL__"/>'
        '<rect x="18.0" y="9.4" width="3.6" height="7.8" rx="1.8" fill="__COL__"/>'
        '<rect x="22.2" y="10.8" width="3.3" height="6.6" rx="1.65" fill="__COL__"/>'
        '<rect x="7.4" y="13.4" width="18.1" height="10.0" rx="4.4" fill="__COL__"/>'
    )
    cuff = '<rect x="10.6" y="24.8" width="13.2" height="3.6" rx="1.8" fill="__COL__"/>'
    grooves = (
        f'<rect x="13.1" y="11.2" width="1.1" height="3.2" rx="0.55" fill="{WHITE}" opacity="0.88"/>'
        f'<rect x="17.3" y="10.8" width="1.1" height="3.4" rx="0.55" fill="{WHITE}" opacity="0.88"/>'
        f'<rect x="21.5" y="11.6" width="1.1" height="3.0" rx="0.55" fill="{WHITE}" opacity="0.88"/>'
    )
    sh = (
        '<g transform="translate(-0.5, 1.5)" opacity="0.23" filter="url(#shadow)">'
        f'{fist.replace("__COL__", "#000000")}'
        f'{cuff.replace("__COL__", "#000000")}'
        "</g>"
    )
    fg = fist.replace("__COL__", BLUE) + grooves + cuff.replace("__COL__", WHITE)
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_color_picker(scale: float) -> str:
    full_sil = (
        "M 13.0 5.4 A 3.0 3.0 0 0 1 19.0 5.4 "
        "L 19.0 10.6 L 20.6 10.6 A 1.3 1.3 0 0 1 20.6 13.2 L 18.6 13.2 "
        "L 18.6 22.8 L 16.8 29.2 A 0.8 0.8 0 0 1 15.2 29.2 L 13.4 22.8 "
        "L 13.4 13.2 L 11.4 13.2 A 1.3 1.3 0 0 1 11.4 10.6 L 13.0 10.6 Z"
    )
    bulb = "M 13.0 10.6 L 13.0 5.4 A 3.0 3.0 0 0 1 19.0 5.4 L 19.0 10.6 Z"
    collar = f'<rect x="10.2" y="10.6" width="11.6" height="2.6" rx="1.3" fill="{BLUE}"/>'
    tube_top = f'<rect x="13.4" y="13.2" width="5.2" height="5.2" fill="{WHITE}"/>'
    tube_liq = f'<rect x="13.4" y="18.4" width="5.2" height="4.4" fill="{BLUE}"/>'
    tip = "M 13.4 22.8 L 18.6 22.8 L 16.8 29.2 A 0.8 0.8 0 0 1 15.2 29.2 Z"
    sh = (
        '<g transform="translate(-0.5, 1.4)" opacity="0.22" filter="url(#shadow)">'
        f'<path d="{full_sil}" fill="#000000" transform="rotate(45 16 16)"/>'
        "</g>"
    )
    fg = (
        '<g transform="rotate(45 16 16)">'
        f'<path d="{bulb}" fill="{BLUE}"/>'
        f"{collar}{tube_top}{tube_liq}"
        f'<path d="{tip}" fill="{WHITE}"/>'
        "</g>"
    )
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_all_scroll(scale: float) -> str:
    up_tri, _ = rounded_polygon_geometry([(16.0, 2.0), (21.2, 9.2), (10.8, 9.2)], [1.4, 1.2, 1.2])
    right_tri, _ = rounded_polygon_geometry([(30.0, 16.0), (22.8, 21.2), (22.8, 10.8)], [1.4, 1.2, 1.2])
    down_tri, _ = rounded_polygon_geometry([(16.0, 30.0), (10.8, 22.8), (21.2, 22.8)], [1.4, 1.2, 1.2])
    left_tri, _ = rounded_polygon_geometry([(2.0, 16.0), (9.2, 10.8), (9.2, 21.2)], [1.4, 1.2, 1.2])
    sh = (
        '<g transform="translate(-0.5, 1.5)" opacity="0.23" filter="url(#shadow)">'
        f'<path d="{up_tri}" fill="#000000"/>'
        f'<path d="{right_tri}" fill="#000000"/>'
        f'<path d="{down_tri}" fill="#000000"/>'
        f'<path d="{left_tri}" fill="#000000"/>'
        '<circle cx="16" cy="16" r="3.4" fill="#000000"/>'
        "</g>"
    )
    fg = (
        f'<path d="{up_tri}" fill="{BLUE}"/>'
        f'<path d="{right_tri}" fill="{BLUE}"/>'
        f'<path d="{down_tri}" fill="{WHITE}"/>'
        f'<path d="{left_tri}" fill="{WHITE}"/>'
        f'<circle cx="16" cy="16" r="3.4" fill="{BLUE}"/>'
    )
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_col_resize(scale: float) -> str:
    left_tri, _ = rounded_polygon_geometry([(2.0, 16.0), (10.2, 10.2), (10.2, 21.8)], [1.5, 1.3, 1.3])
    right_tri, _ = rounded_polygon_geometry([(30.0, 16.0), (21.8, 21.8), (21.8, 10.2)], [1.5, 1.3, 1.3])
    bar = '<rect x="13.5" y="3.2" width="5.0" height="25.6" rx="2.5" fill="__COL__"/>'
    sh = (
        '<g transform="translate(-0.5, 1.5)" opacity="0.23" filter="url(#shadow)">'
        f'{bar.replace("__COL__", "#000000")}'
        f'<path d="{left_tri}" fill="#000000"/>'
        f'<path d="{right_tri}" fill="#000000"/>'
        "</g>"
    )
    fg = (
        bar.replace("__COL__", WHITE)
        + f'<path d="{left_tri}" fill="{BLUE}"/>'
        + f'<path d="{right_tri}" fill="{BLUE}"/>'
    )
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_row_resize(scale: float) -> str:
    up_tri, _ = rounded_polygon_geometry([(16.0, 2.0), (21.8, 10.2), (10.2, 10.2)], [1.5, 1.3, 1.3])
    down_tri, _ = rounded_polygon_geometry([(16.0, 30.0), (10.2, 21.8), (21.8, 21.8)], [1.5, 1.3, 1.3])
    bar = '<rect x="3.2" y="13.5" width="25.6" height="5.0" rx="2.5" fill="__COL__"/>'
    sh = (
        '<g transform="translate(-0.5, 1.5)" opacity="0.23" filter="url(#shadow)">'
        f'{bar.replace("__COL__", "#000000")}'
        f'<path d="{up_tri}" fill="#000000"/>'
        f'<path d="{down_tri}" fill="#000000"/>'
        "</g>"
    )
    fg = (
        bar.replace("__COL__", WHITE)
        + f'<path d="{up_tri}" fill="{BLUE}"/>'
        + f'<path d="{down_tri}" fill="{BLUE}"/>'
    )
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_cell(scale: float) -> str:
    sh = (
        '<g transform="translate(-0.4, 1.4)" opacity="0.22" filter="url(#shadow)">'
        '<rect x="12.2" y="2.0" width="7.6" height="28.0" rx="2.6" fill="#000000"/>'
        '<rect x="2.0" y="12.2" width="28.0" height="7.6" rx="2.6" fill="#000000"/>'
        "</g>"
    )
    fg = (
        f'<rect x="12.2" y="2.0" width="7.6" height="28.0" rx="2.6" fill="{WHITE}"/>'
        f'<rect x="2.0" y="12.2" width="28.0" height="7.6" rx="2.6" fill="{WHITE}"/>'
        f'<rect x="13.2" y="13.2" width="5.6" height="5.6" rx="1.4" fill="{BLUE}"/>'
    )
    return wrap_svg(sh + fg, defs=SHADOW_FILTER, scale=scale)


def svg_progress_frame(frame_idx: int, scale: float) -> str:
    sh = (
        f'<path d="{POINTER_PATH}" transform="translate(-0.7, 2.1)" '
        f'fill="#000000" opacity="0.24" filter="url(#shadow)"/>'
    )
    if frame_idx == 0:
        fg = f'<path d="{POINTER_PATH}" fill="{WHITE}"/>'
    elif frame_idx == 40:
        fg = f'<path d="{POINTER_PATH}" fill="{BLUE}"/>'
    else:
        t = frame_idx / 40.0
        s = t * t * (3.0 - 2.0 * t)
        s = 0.25 * t + 0.75 * (s ** 1.45)

        shard_alphas: list[float] = []
        for idx, (_pts_str, cx, cy) in enumerate(BG_TRIS_CLIPPED):
            spatial = ((26.0 - cy) * 0.35 + (cx - 4.0) * 0.25) / 14.0
            pseudo = ((idx * 53 + 17) % 19) / 19.0
            thresh = 0.12 + 0.68 * (0.45 * spatial + 0.55 * pseudo)
            a = max(0.0, min(1.0, (s - (thresh - 0.22)) / 0.45))
            if t > 0.85:
                blend = (t - 0.85) / 0.15
                a = a * (1.0 - blend) + blend
            shard_alphas.append(a)

        # Base tint prevents anti-aliased hairline gaps between adjacent shards at high opacity
        base_alpha = min(shard_alphas) if shard_alphas else 0.0
        fg_parts = [f'<path d="{POINTER_PATH}" fill="{WHITE}"/>']
        if base_alpha > 0.01:
            fg_parts.append(f'<path d="{POINTER_PATH}" fill="{BLUE}" fill-opacity="{base_alpha:.3f}"/>')
        for (pts_str, _cx, _cy), a in zip(BG_TRIS_CLIPPED, shard_alphas):
            # Adjust overlay opacity over base_alpha: a_total = base + rel * (1 - base)
            rel = (a - base_alpha) / max(1e-6, 1.0 - base_alpha) if a > base_alpha else 0.0
            if rel > 0.02:
                fg_parts.append(f'<polygon points="{pts_str}" fill="{BLUE}" fill-opacity="{rel:.3f}"/>')
        fg = "".join(fg_parts)

    return wrap_svg(sh + fg, defs=SHADOW_FILTER_SOFT, scale=scale)


def render_svg_to_qimage(svg_text: str, size: int) -> QImage:
    renderer = QSvgRenderer(QByteArray(svg_text.encode("utf-8")))
    if not renderer.isValid():
        raise ValueError("Invalid SVG generated")
    img = QImage(size, size, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(0)
    painter = QPainter(img)
    renderer.render(painter)
    painter.end()
    return img


def write_xcursor_from_svgs(
    frames_svg: list[str],
    seq_indices: list[int],
    delays_ms: list[int],
    xhot_base: float,
    yhot_base: float,
    out_path: Path,
) -> None:
    chunks: list[tuple[int, int, int, int, bytes]] = []
    for size in RASTER_SIZES:
        rendered_cache: dict[int, bytes] = {}
        xhot = min(size - 1, max(0, round(xhot_base * size / NOMINAL_SIZE)))
        yhot = min(size - 1, max(0, round(yhot_base * size / NOMINAL_SIZE)))
        for step_idx, frame_idx in enumerate(seq_indices):
            if frame_idx not in rendered_cache:
                img = render_svg_to_qimage(frames_svg[frame_idx], size)
                if img.bytesPerLine() != size * 4:
                    raise RuntimeError(f"Unexpected stride {img.bytesPerLine()} for size {size}")
                rendered_cache[frame_idx] = bytes(img.constBits())
            chunks.append((size, xhot, yhot, delays_ms[step_idx], rendered_cache[frame_idx]))

    ntoc = len(chunks)
    pos = 16 + ntoc * 12
    toc_entries = bytearray()
    chunk_blobs = bytearray()
    for size, xhot, yhot, delay_ms, pixels in chunks:
        toc_entries += struct.pack("<III", 0xFFFD0002, size, pos)
        chunk_blobs += struct.pack("<9I", 36, 0xFFFD0002, size, 1, size, size, xhot, yhot, delay_ms)
        chunk_blobs += pixels
        pos += 36 + len(pixels)

    file_header = struct.pack("<4sIII", b"Xcur", 16, 0x00010000, ntoc)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(file_header + toc_entries + chunk_blobs)


def build_theme(dir_name: str, theme_name: str, comment: str, scale: float) -> None:
    theme_dir = KDE_OUT_ROOT / dir_name
    cursors_dir = theme_dir / "cursors"
    scalable_dir = theme_dir / "cursors_scalable"
    if theme_dir.exists():
        shutil.rmtree(theme_dir)
    cursors_dir.mkdir(parents=True, exist_ok=True)
    scalable_dir.mkdir(parents=True, exist_ok=True)

    (theme_dir / "index.theme").write_text(
        f"[Icon Theme]\nName={theme_name}\nComment={comment}\nInherits=breeze_cursors\n",
        encoding="utf-8",
    )

    def scale_hot(hx: float, hy: float) -> tuple[float, float]:
        if abs(scale - 1.0) < 1e-6:
            return hx, hy
        return round(16.0 + (hx - 16.0) * scale, 2), round(16.0 + (hy - 16.0) * scale, 2)

    wait_seq = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 0]
    wait_rates = [1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1]
    wait_delays = [max(1, round(j * 1000 / 60)) for j in wait_rates]

    text_seq = list(range(21)) + [0]
    text_rates = [3, 2, 2, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 2, 2, 3, 3, 1]
    text_delays = [max(1, round(j * 1000 / 60)) for j in text_rates]

    prog_seq = list(range(41)) + list(range(39, -1, -1))
    prog_delays = [max(1, round(2 * 1000 / 60))] * len(prog_seq)

    specs: dict[str, tuple[list[str], list[int], list[int], tuple[float, float]]] = {
        "default": ([svg_pointer(WHITE, scale)], [0], [STATIC_DELAY_MS], scale_hot(5.0, 2.0)),
        "right_ptr": ([svg_right_ptr(scale)], [0], [STATIC_DELAY_MS], scale_hot(27.0, 2.0)),
        "copy": ([svg_copy(scale)], [0], [STATIC_DELAY_MS], scale_hot(4.0, 1.8)),
        "alias": ([svg_alias(scale)], [0], [STATIC_DELAY_MS], scale_hot(4.0, 1.8)),
        "context-menu": ([svg_context_menu(scale)], [0], [STATIC_DELAY_MS], scale_hot(4.0, 1.8)),
        "dnd-ask": ([svg_dnd_ask(scale)], [0], [STATIC_DELAY_MS], scale_hot(4.0, 1.8)),
        "no-drop": ([svg_no_drop(scale)], [0], [STATIC_DELAY_MS], scale_hot(4.0, 1.8)),
        "pointer": ([svg_pointer(BLUE, scale)], [0], [STATIC_DELAY_MS], scale_hot(5.0, 2.0)),
        "help": ([svg_help(scale)], [0], [STATIC_DELAY_MS], scale_hot(5.0, 2.0)),
        "not-allowed": ([svg_not_allowed(scale)], [0], [STATIC_DELAY_MS], scale_hot(15.5, 15.5)),
        "size_ver": ([svg_pill_split(0.0, BLUE, WHITE, scale)], [0], [STATIC_DELAY_MS], scale_hot(15.5, 15.5)),
        "size_hor": ([svg_pill_split(90.0, BLUE, WHITE, scale)], [0], [STATIC_DELAY_MS], scale_hot(15.5, 15.5)),
        "size_fdiag": ([svg_pill_split(-45.0, BLUE, WHITE, scale)], [0], [STATIC_DELAY_MS], scale_hot(15.5, 15.5)),
        "size_bdiag": ([svg_pill_split(45.0, WHITE, BLUE, scale)], [0], [STATIC_DELAY_MS], scale_hot(15.5, 15.5)),
        "col-resize": ([svg_col_resize(scale)], [0], [STATIC_DELAY_MS], scale_hot(16.0, 16.0)),
        "row-resize": ([svg_row_resize(scale)], [0], [STATIC_DELAY_MS], scale_hot(16.0, 16.0)),
        "fleur": ([svg_fleur(scale)], [0], [STATIC_DELAY_MS], scale_hot(15.5, 15.5)),
        "all-scroll": ([svg_all_scroll(scale)], [0], [STATIC_DELAY_MS], scale_hot(16.0, 16.0)),
        "grab": ([svg_grab(scale)], [0], [STATIC_DELAY_MS], scale_hot(16.0, 16.0)),
        "grabbing": ([svg_grabbing(scale)], [0], [STATIC_DELAY_MS], scale_hot(16.0, 16.0)),
        "crosshair": ([svg_crosshair(scale)], [0], [STATIC_DELAY_MS], scale_hot(15.5, 15.5)),
        "cell": ([svg_cell(scale)], [0], [STATIC_DELAY_MS], scale_hot(16.0, 16.0)),
        "pencil": ([svg_pencil(scale)], [0], [STATIC_DELAY_MS], scale_hot(6.5, 25.5)),
        "color-picker": ([svg_color_picker(scale)], [0], [STATIC_DELAY_MS], scale_hot(6.0, 26.0)),
        "center_ptr": ([svg_center_ptr(scale)], [0], [STATIC_DELAY_MS], scale_hot(15.5, 2.0)),
        "down-arrow": ([svg_dir_arrow(180.0, scale)], [0], [STATIC_DELAY_MS], scale_hot(15.5, 30.0)),
        "left-arrow": ([svg_dir_arrow(-90.0, scale)], [0], [STATIC_DELAY_MS], scale_hot(2.0, 15.5)),
        "right-arrow": ([svg_dir_arrow(90.0, scale)], [0], [STATIC_DELAY_MS], scale_hot(30.0, 15.5)),
        "zoom-in": ([svg_zoom_in(scale)], [0], [STATIC_DELAY_MS], scale_hot(12.6, 12.6)),
        "zoom-out": ([svg_zoom_out(scale)], [0], [STATIC_DELAY_MS], scale_hot(12.6, 12.6)),
        "pirate": ([svg_pirate(scale)], [0], [STATIC_DELAY_MS], scale_hot(16.0, 16.0)),
        "wait": ([svg_wait_frame(i, scale) for i in range(12)], wait_seq, wait_delays, scale_hot(15.5, 15.5)),
        "text": ([svg_text_frame(i, scale) for i in range(21)], text_seq, text_delays, scale_hot(15.5, 15.5)),
        "vertical-text": (
            [svg_vertical_text_frame(i, scale) for i in range(21)],
            text_seq,
            text_delays,
            scale_hot(15.5, 15.5),
        ),
        "progress": ([svg_progress_frame(i, scale) for i in range(41)], prog_seq, prog_delays, scale_hot(5.0, 2.0)),
    }

    for primary_name, aliases in SVG_ROLE_MAP.items():
        frames_svg, seq_indices, delays_ms, (hx, hy) = specs[primary_name]
        sc_dir = scalable_dir / primary_name
        sc_dir.mkdir(parents=True, exist_ok=True)
        meta_entries = []
        if len(frames_svg) == 1:
            fname = f"{primary_name}.svg"
            (sc_dir / fname).write_text(frames_svg[0], encoding="utf-8")
            meta_entries.append(
                {
                    "filename": fname,
                    "hotspot_x": hx,
                    "hotspot_y": hy,
                    "nominal_size": NOMINAL_SIZE,
                }
            )
        else:
            for idx, svg_txt in enumerate(frames_svg):
                fname = f"{primary_name}-{idx:02d}.svg"
                (sc_dir / fname).write_text(svg_txt, encoding="utf-8")
            for step_idx, frame_idx in enumerate(seq_indices):
                meta_entries.append(
                    {
                        "filename": f"{primary_name}-{frame_idx:02d}.svg",
                        "delay": delays_ms[step_idx],
                        "hotspot_x": hx,
                        "hotspot_y": hy,
                        "nominal_size": NOMINAL_SIZE,
                    }
                )
        (sc_dir / "metadata.json").write_text(json.dumps(meta_entries, indent=4) + "\n", encoding="utf-8")

        write_xcursor_from_svgs(frames_svg, seq_indices, delays_ms, hx, hy, cursors_dir / primary_name)

        for alias in aliases:
            c_link = cursors_dir / alias
            if c_link.exists() or c_link.is_symlink():
                c_link.unlink()
            os.symlink(primary_name, c_link)

            s_link = scalable_dir / alias
            if s_link.exists() or s_link.is_symlink():
                s_link.unlink()
            os.symlink(primary_name, s_link)


def main() -> None:
    _app = QGuiApplication.instance() or QGuiApplication([])
    build_theme(
        dir_name="BlueArchive-SVG",
        theme_name="Blue Archive (SVG)",
        comment="Blue Archive vector cursor theme for KDE Plasma (ported from makipom/BlueArchive-Cursors)",
        scale=1.0,
    )
    print("Built SVG + high-DPI Xcursor theme: BlueArchive-SVG")
    build_theme(
        dir_name="BlueArchive-Mini-SVG",
        theme_name="Blue Archive Mini (SVG)",
        comment="Blue Archive Mini vector cursor theme for KDE Plasma (ported from makipom/BlueArchive-Cursors)",
        scale=MINI_SCALE,
    )
    print("Built SVG + high-DPI Xcursor theme: BlueArchive-Mini-SVG")


if __name__ == "__main__":
    main()
