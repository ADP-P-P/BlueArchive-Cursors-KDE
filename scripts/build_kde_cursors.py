#!/usr/bin/env python3
"""Convert BlueArchive-Cursors Windows .cur/.ani themes into KDE Xcursor themes."""

from __future__ import annotations

import io
import os
import shutil
import struct
from dataclasses import dataclass
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
KDE_OUT_ROOT = REPO_ROOT / "kde"

TARGET_SIZES = [24, 32, 48, 64]
STATIC_DELAY_MS = 50

# Mapping from Windows INF cursor role / source filename to X11/Wayland primary cursor name
# and all relative symlinks expected by KDE Plasma, Qt, GTK, XWayland, and Chromium/Firefox.
ROLE_MAP: dict[str, tuple[str, list[str]]] = {
    "pointer": (
        "default",
        [
            "left_ptr",
            "arrow",
            "top_left_arrow",
            "wayland-cursor",
            "x-cursor",
            "context-menu",
            "right_ptr",
            "copy",
            "dnd-copy",
            "1081e37283d90000800003c07f3ef6bf",
            "6407b0e94181790501fd1e167b474872",
            "b66166c04f8c3109214a4fbd64a50fc8",
            "alias",
            "link",
            "3085a0e285430894940527032f8b26df",
            "640fb0e74195791501fd1ed57b41487f",
            "a2a266d0498c3104214a47bd64ab0fc8",
        ],
    ),
    "help": (
        "help",
        [
            "question_arrow",
            "whats_this",
            "left_ptr_help",
            "5c6cd98b3f3ebcb1f9c7f1c204630408",
            "d9ce0ab605698f320427677b458ad60b",
        ],
    ),
    "work": (
        "progress",
        [
            "left_ptr_watch",
            "half-busy",
            "00000000000000020006000e7e9ffc3f",
            "08e8e1c95fe2fc01f976f1e063a24ccd",
            "3ecb610c1bf2410f44200f48c40d3599",
        ],
    ),
    "busy": (
        "wait",
        [
            "watch",
        ],
    ),
    "text": (
        "text",
        [
            "xterm",
            "ibeam",
            "vertical-text",
        ],
    ),
    "unavailiable": (
        "not-allowed",
        [
            "no-drop",
            "dnd-no-drop",
            "forbidden",
            "circle",
            "crossed_circle",
            "03b6e0fcb3499374a867c041f52298f0",
        ],
    ),
    "vert": (
        "size_ver",
        [
            "ns-resize",
            "n-resize",
            "s-resize",
            "v_double_arrow",
            "sb_v_double_arrow",
            "top_side",
            "bottom_side",
            "row-resize",
            "split_v",
            "double_arrow",
            "00008160000006810000408080010102",
            "2870a09082c103050810ffdffffe0204",
        ],
    ),
    "horz": (
        "size_hor",
        [
            "ew-resize",
            "e-resize",
            "w-resize",
            "h_double_arrow",
            "sb_h_double_arrow",
            "left_side",
            "right_side",
            "col-resize",
            "split_h",
            "028006030e0e7ebffc7f7070c0600140",
            "14fef782d02440884392942c11205230",
        ],
    ),
    "dgn1": (
        "size_fdiag",
        [
            "nwse-resize",
            "nw-resize",
            "se-resize",
            "top_left_corner",
            "bottom_right_corner",
            "bd_double_arrow",
            "c7088f0f3e6c8088236ef8e1e3e70000",
        ],
    ),
    "dgn2": (
        "size_bdiag",
        [
            "nesw-resize",
            "ne-resize",
            "sw-resize",
            "top_right_corner",
            "bottom_left_corner",
            "fd_double_arrow",
            "fcf1c3c7cd4491d801f1e1c78f100000",
        ],
    ),
    "move": (
        "fleur",
        [
            "all-scroll",
            "size_all",
            "move",
            "dnd-move",
            "dnd-none",
            "grabbing",
            "closedhand",
            "4498f0e0c1937ffe01fd06f973665830",
            "9081237383d90e509aa00f00170e968f",
            "fcf21c00b30f7e3f83fe0dfd12e71cff",
        ],
    ),
    "link": (
        "pointer",
        [
            "hand",
            "hand1",
            "hand2",
            "pointing_hand",
            "openhand",
            "grab",
            "9d800788f1b08800ae810202380a0822",
            "e29285e634086352946a0e7090d73106",
        ],
    ),
    "cross": (
        "crosshair",
        [
            "cross",
            "tcross",
            "cell",
            "plus",
            "cross_reverse",
            "diamond_cross",
        ],
    ),
    "hand": (
        "pencil",
        [
            "draft",
            "draft_large",
            "draft_small",
            "color-picker",
        ],
    ),
    "alternate": (
        "center_ptr",
        [
            "up-arrow",
            "sb_up_arrow",
        ],
    ),
}

THEMES = [
    {
        "dir_name": "BlueArchive",
        "theme_name": "Blue Archive",
        "comment": "Blue Archive cursor theme for KDE Plasma (ported from makipom/BlueArchive-Cursors)",
        "src_dir": REPO_ROOT,
        "files": {
            "pointer": "normal.cur",
            "help": "help.cur",
            "work": "background.ani",
            "busy": "loading.ani",
            "text": "text.ani",
            "unavailiable": "block.cur",
            "vert": "resizeNS.cur",
            "horz": "resizeWE.cur",
            "dgn1": "resizeDIAG1.cur",
            "dgn2": "resizeDIAG2.cur",
            "move": "move.cur",
            "link": "link.cur",
            "cross": "areaselect.cur",
            "hand": "pen.cur",
            "alternate": "alternativeselect.cur",
        },
    },
    {
        "dir_name": "BlueArchive-Mini",
        "theme_name": "Blue Archive Mini",
        "comment": "Blue Archive Mini cursor theme for KDE Plasma (ported from makipom/BlueArchive-Cursors)",
        "src_dir": REPO_ROOT / "Blue Archive mini",
        "files": {
            "pointer": "normal-mini.cur",
            "help": "help-mini.cur",
            "work": "background-mini.ani",
            "busy": "loading-mini.ani",
            "text": "text_mini.ani",
            "unavailiable": "block-mini.cur",
            "vert": "resizeNS-mini.cur",
            "horz": "resizeWE-mini.cur",
            "dgn1": "resizeDIAG1-mini.cur",
            "dgn2": "resizeDIAG2-mini.cur",
            "move": "move-mini.cur",
            "link": "link-mini.cur",
            "cross": "areaselect-mini.cur",
            "hand": "pen-mini.cur",
            "alternate": "alternativeselect-mini.cur",
        },
    },
    {
        "dir_name": "BlueArchive-Millennium",
        "theme_name": "Blue Archive (Millennium Edition)",
        "comment": "Blue Archive Millennium Edition cursor theme for KDE Plasma (ported from makipom/BlueArchive-Cursors)",
        "src_dir": REPO_ROOT / "Millennium Edition",
        "files": {
            "pointer": "millennium_base.cur",
            "help": "millennium_help_rio.cur",
            "work": "millennium_background_aris.ani",
            "busy": "millennium_loading_v1.ani",
            "text": "millennium_text.ani",
            "unavailiable": "millennium_block.cur",
            "vert": "millennium_NS.cur",
            "horz": "millennium_EW.cur",
            "dgn1": "millennium_diag1.cur",
            "dgn2": "millennium_diag2.cur",
            "move": "millennium_move.cur",
            "link": "millennium_link.cur",
            "cross": "millennium_areaselect.cur",
            "hand": "millennium_pen.cur",
            "alternate": "millennium_alternative.cur",
        },
    },
]

EXTRAS = [
    (REPO_ROOT / "Experimental", KDE_OUT_ROOT / "extras" / "Experimental"),
    (REPO_ROOT / "Millennium Edition" / "Optional", KDE_OUT_ROOT / "extras" / "Millennium-Optional"),
]


@dataclass
class CursorImage:
    image: Image.Image  # RGBA
    xhot: int
    yhot: int


def decode_dib_rgba(payload: bytes, expected_w: int, expected_h: int) -> Image.Image:
    bi_size, bi_width, bi_height, _planes, bpp, bi_comp, _size_img, _xppm, _yppm, clr_used, _clr_imp = struct.unpack_from(
        "<IiiHHIIiiII", payload, 0
    )
    if bi_comp not in (0, 3):
        raise ValueError(f"Unsupported BMP compression: {bi_comp}")

    w = abs(bi_width) if bi_width else expected_w
    top_down = bi_height < 0
    # In ICO/CUR DIBs, biHeight is the combined height of XOR + AND masks.
    h = abs(bi_height) // 2 if bi_height else expected_h

    offset = bi_size
    if bi_comp == 3 and bi_size == 40:
        # BITFIELD masks (3 DWORDs) follow BITMAPINFOHEADER
        offset += 12

    palette: list[tuple[int, int, int]] = []
    if bpp <= 8:
        num_colors = clr_used if clr_used > 0 else (1 << bpp)
        for i in range(num_colors):
            b, g, r, _ = payload[offset + i * 4 : offset + (i + 1) * 4]
            palette.append((r, g, b))
        offset += num_colors * 4

    xor_stride = ((w * bpp + 31) // 32) * 4
    and_stride = ((w + 31) // 32) * 4
    xor_offset = offset
    and_offset = xor_offset + xor_stride * h

    def read_and_bit(src_y: int, x: int) -> int:
        if and_offset + (src_y + 1) * and_stride > len(payload):
            return 0
        byte = payload[and_offset + src_y * and_stride + (x >> 3)]
        return (byte >> (7 - (x & 7))) & 1

    rgba = bytearray(w * h * 4)
    all_alpha_zero = True

    for y in range(h):
        src_y = y if top_down else (h - 1 - y)
        row_off = xor_offset + src_y * xor_stride
        for x in range(w):
            dst = (y * w + x) * 4
            if bpp == 32:
                b, g, r, a = payload[row_off + x * 4 : row_off + x * 4 + 4]
                if a != 0:
                    all_alpha_zero = False
                rgba[dst : dst + 4] = bytes((r, g, b, a))
            elif bpp == 24:
                b, g, r = payload[row_off + x * 3 : row_off + x * 3 + 3]
                a = 0 if read_and_bit(src_y, x) else 255
                rgba[dst : dst + 4] = bytes((r, g, b, a))
            elif bpp == 8:
                idx = payload[row_off + x]
                r, g, b = palette[idx]
                a = 0 if read_and_bit(src_y, x) else 255
                rgba[dst : dst + 4] = bytes((r, g, b, a))
            elif bpp == 4:
                byte = payload[row_off + (x >> 1)]
                idx = (byte >> 4) if (x & 1) == 0 else (byte & 0x0F)
                r, g, b = palette[idx]
                a = 0 if read_and_bit(src_y, x) else 255
                rgba[dst : dst + 4] = bytes((r, g, b, a))
            elif bpp == 1:
                byte = payload[row_off + (x >> 3)]
                idx = (byte >> (7 - (x & 7))) & 1
                r, g, b = palette[idx]
                a = 0 if read_and_bit(src_y, x) else 255
                rgba[dst : dst + 4] = bytes((r, g, b, a))
            else:
                raise ValueError(f"Unsupported BMP bit depth: {bpp}")

    if bpp == 32 and all_alpha_zero:
        for y in range(h):
            src_y = y if top_down else (h - 1 - y)
            for x in range(w):
                dst = (y * w + x) * 4
                rgba[dst + 3] = 0 if read_and_bit(src_y, x) else 255

    return Image.frombytes("RGBA", (w, h), bytes(rgba))


def parse_cur_bytes(data: bytes) -> list[CursorImage]:
    _reserved, itype, count = struct.unpack_from("<HHH", data, 0)
    if itype not in (1, 2):
        raise ValueError(f"Unexpected CUR/ICO type: {itype}")
    images: list[CursorImage] = []
    for i in range(count):
        w, h, _cc, _res, xhot, yhot, size, offset = struct.unpack_from("<BBBBHHII", data, 6 + i * 16)
        w = 256 if w == 0 else w
        h = 256 if h == 0 else h
        payload = data[offset : offset + size]
        if payload.startswith(b"\x89PNG\r\n\x1a\n"):
            im = Image.open(io.BytesIO(payload)).convert("RGBA")
        else:
            im = decode_dib_rgba(payload, w, h)
        images.append(CursorImage(image=im, xhot=xhot, yhot=yhot))
    return images


def parse_ani_bytes(data: bytes) -> list[tuple[list[CursorImage], int]]:
    if data[:4] != b"RIFF" or data[8:12] != b"ACON":
        raise ValueError("Not a valid RIFF ACON .ani file")

    pos = 12
    disp_rate = 1
    rates: list[int] | None = None
    seq: list[int] | None = None
    frames: list[list[CursorImage]] = []

    while pos + 8 <= len(data):
        cid = data[pos : pos + 4]
        csz = struct.unpack_from("<I", data, pos + 4)[0]
        cdata = data[pos + 8 : pos + 8 + csz]
        if cid == b"anih":
            _cb, _nf, _ns, _iw, _ih, _bpp, _pl, disp_rate, _bf = struct.unpack_from("<9I", cdata, 0)
        elif cid == b"rate":
            rates = list(struct.unpack_from(f"<{len(cdata) // 4}I", cdata, 0))
        elif cid == b"seq ":
            seq = list(struct.unpack_from(f"<{len(cdata) // 4}I", cdata, 0))
        elif cid == b"LIST" and cdata[:4] == b"fram":
            lpos = 4
            while lpos + 8 <= len(cdata):
                lid = cdata[lpos : lpos + 4]
                lsz = struct.unpack_from("<I", cdata, lpos + 4)[0]
                ldata = cdata[lpos + 8 : lpos + 8 + lsz]
                if lid == b"icon":
                    frames.append(parse_cur_bytes(ldata))
                lpos += 8 + lsz + (lsz & 1)
        pos += 8 + csz + (csz & 1)

    indices = seq if seq is not None else list(range(len(frames)))
    steps: list[tuple[list[CursorImage], int]] = []
    for step_idx, frame_idx in enumerate(indices):
        jiffies = rates[step_idx] if rates is not None and step_idx < len(rates) else disp_rate
        delay_ms = STATIC_DELAY_MS if jiffies == 0 else max(1, round(jiffies * 1000 / 60))
        steps.append((frames[frame_idx], delay_ms))
    return steps


def select_and_scale(variants: list[CursorImage], target_size: int) -> tuple[Image.Image, int, int]:
    for v in variants:
        if v.image.size == (target_size, target_size):
            xhot = min(target_size - 1, max(0, v.xhot))
            yhot = min(target_size - 1, max(0, v.yhot))
            return v.image, xhot, yhot

    ge = [v for v in variants if v.image.size[0] >= target_size and v.image.size[1] >= target_size]
    if ge:
        src = min(ge, key=lambda v: v.image.size[0])
    else:
        src = max(variants, key=lambda v: v.image.size[0])

    sw, sh = src.image.size
    resized = src.image.resize((target_size, target_size), Image.Resampling.LANCZOS)
    xhot = min(target_size - 1, max(0, round(src.xhot * target_size / sw)))
    yhot = min(target_size - 1, max(0, round(src.yhot * target_size / sh)))
    return resized, xhot, yhot


def rgba_to_premultiplied_argb_le(im: Image.Image) -> bytes:
    raw = im.tobytes()
    out = bytearray(len(raw))
    for i in range(0, len(raw), 4):
        r = raw[i]
        g = raw[i + 1]
        b = raw[i + 2]
        a = raw[i + 3]
        if a == 255:
            out[i] = b
            out[i + 1] = g
            out[i + 2] = r
            out[i + 3] = 255
        elif a == 0:
            # Keep zeroed premultiplied pixels
            pass
        else:
            out[i] = (b * a + 127) // 255
            out[i + 1] = (g * a + 127) // 255
            out[i + 2] = (r * a + 127) // 255
            out[i + 3] = a
    return bytes(out)


def write_xcursor(steps: list[tuple[list[CursorImage], int]], out_path: Path, sizes: list[int]) -> None:
    chunks: list[tuple[int, int, int, int, int, int, bytes]] = []
    for size in sizes:
        for variants, delay_ms in steps:
            im, xhot, yhot = select_and_scale(variants, size)
            w, h = im.size
            pixels = rgba_to_premultiplied_argb_le(im)
            chunks.append((size, w, h, xhot, yhot, delay_ms, pixels))

    ntoc = len(chunks)
    header_size = 16
    toc_size = ntoc * 12
    pos = header_size + toc_size

    toc_entries = bytearray()
    chunk_blobs = bytearray()
    for size, w, h, xhot, yhot, delay_ms, pixels in chunks:
        toc_entries += struct.pack("<III", 0xFFFD0002, size, pos)
        chunk_header = struct.pack("<9I", 36, 0xFFFD0002, size, 1, w, h, xhot, yhot, delay_ms)
        chunk_blobs += chunk_header
        chunk_blobs += pixels
        pos += 36 + len(pixels)

    file_header = struct.pack("<4sIII", b"Xcur", 16, 0x00010000, ntoc)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(file_header + toc_entries + chunk_blobs)


def convert_cursor_file(src_path: Path, dst_path: Path) -> None:
    data = src_path.read_bytes()
    if src_path.suffix.lower() == ".cur":
        steps = [(parse_cur_bytes(data), STATIC_DELAY_MS)]
    elif src_path.suffix.lower() == ".ani":
        steps = parse_ani_bytes(data)
    else:
        raise ValueError(f"Unsupported cursor extension: {src_path}")

    max_src = max(v.image.size[0] for v in steps[0][0])
    sizes = list(TARGET_SIZES)
    if max_src >= 96 and 96 not in sizes:
        sizes.append(96)
    if max_src >= 128 and 128 not in sizes:
        sizes.append(128)

    write_xcursor(steps, dst_path, sizes)


def build_theme(theme: dict) -> None:
    theme_dir = KDE_OUT_ROOT / theme["dir_name"]
    cursors_dir = theme_dir / "cursors"
    if theme_dir.exists():
        shutil.rmtree(theme_dir)
    cursors_dir.mkdir(parents=True, exist_ok=True)

    index_content = (
        "[Icon Theme]\n"
        f"Name={theme['theme_name']}\n"
        f"Comment={theme['comment']}\n"
        "Inherits=breeze_cursors\n"
    )
    (theme_dir / "index.theme").write_text(index_content, encoding="utf-8")

    src_dir: Path = theme["src_dir"]
    for role, src_name in theme["files"].items():
        primary_name, aliases = ROLE_MAP[role]
        src_path = src_dir / src_name
        if not src_path.is_file():
            raise FileNotFoundError(f"Missing source cursor: {src_path}")
        dst_path = cursors_dir / primary_name
        convert_cursor_file(src_path, dst_path)

        for alias in aliases:
            link_path = cursors_dir / alias
            if link_path.exists() or link_path.is_symlink():
                link_path.unlink()
            os.symlink(primary_name, link_path)


def build_extras() -> None:
    for src_root, dst_root in EXTRAS:
        if dst_root.exists():
            shutil.rmtree(dst_root)
        for src_path in sorted(src_root.rglob("*")):
            if src_path.is_file() and src_path.suffix.lower() in (".cur", ".ani"):
                rel = src_path.relative_to(src_root).with_suffix("")
                dst_path = dst_root / rel
                convert_cursor_file(src_path, dst_path)


def main() -> None:
    for theme in THEMES:
        build_theme(theme)
        print(f"Built theme: {theme['dir_name']}")
    build_extras()
    print("Built extras under kde/extras/")


if __name__ == "__main__":
    main()
