"""
Crisp 4x-supersampled Pillow rendering helpers for PrepPulse Tkinter UI.
Replaces jagged un-antialiased Tk Canvas polygons with silky-smooth rounded
rectangles, pills, keycaps, spark logo, toggle switch, and vector-style icons.
Zero extra dependencies — uses Pillow (already in requirements.txt).
"""

import math
from PIL import Image, ImageDraw, ImageTk

_IMG_CACHE: dict[tuple, ImageTk.PhotoImage] = {}
SCALE = 4


def _hex_rgba(c: str, alpha: int = 255) -> tuple[int, int, int, int]:
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha)


def rounded_rect_photo(
    w: int,
    h: int,
    radius: int,
    fill: str,
    border: str | None = None,
    border_width: int = 1,
    bg: str | None = None,
) -> ImageTk.PhotoImage:
    key = ("rrect", w, h, radius, fill, border, border_width, bg)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    W, H = max(4, w * SCALE), max(4, h * SCALE)
    R = min(radius * SCALE, min(W, H) // 2)
    base_color = _hex_rgba(bg, 255) if bg else (0, 0, 0, 0)
    im = Image.new("RGBA", (W, H), base_color)
    d = ImageDraw.Draw(im)
    bw = border_width * SCALE if border else 0
    pad = max(1, bw // 2) if border else 0
    d.rounded_rectangle(
        [pad, pad, W - 1 - pad, H - 1 - pad],
        radius=max(1, R - pad),
        fill=_hex_rgba(fill),
        outline=_hex_rgba(border) if border else None,
        width=bw,
    )
    out = im.resize((max(1, w), max(1, h)), Image.LANCZOS)
    photo = ImageTk.PhotoImage(out)
    if len(_IMG_CACHE) > 256:
        _IMG_CACHE.clear()
    _IMG_CACHE[key] = photo
    return photo


def spark_badge_photo(size: int, bg: str, accent: str) -> ImageTk.PhotoImage:
    key = ("spark", size, bg, accent)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    S = size * SCALE
    im = Image.new("RGBA", (S, S), _hex_rgba(bg))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([2, 2, S - 3, S - 3], radius=int(S * 0.28), fill=_hex_rgba(accent))
    cx = cy = S / 2.0
    outer = S * 0.28
    inner = S * 0.085
    pts = []
    for i in range(8):
        ang = math.radians(i * 45 - 90)
        r = outer if i % 2 == 0 else inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=(255, 255, 255, 255))
    photo = ImageTk.PhotoImage(im.resize((size, size), Image.LANCZOS))
    _IMG_CACHE[key] = photo
    return photo


def toggle_pill_photo(
    w: int, h: int, bg: str, track: str, border: str, knob: str, dark_mode: bool
) -> ImageTk.PhotoImage:
    key = ("toggle", w, h, bg, track, border, knob, dark_mode)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    W, H = w * SCALE, h * SCALE
    im = Image.new("RGBA", (W, H), _hex_rgba(bg))
    d = ImageDraw.Draw(im)
    bw = max(2, int(1.1 * SCALE))
    pad = bw // 2
    d.rounded_rectangle(
        [pad, pad, W - 1 - pad, H - 1 - pad],
        radius=(H - 1 - 2 * pad) // 2,
        fill=_hex_rgba(track),
        outline=_hex_rgba(border),
        width=bw,
    )
    margin = int(3.0 * SCALE)
    diam = H - 2 * margin
    kx = W - margin - diam if dark_mode else margin
    d.ellipse([kx, margin, kx + diam, margin + diam], fill=_hex_rgba(knob))
    # Subtle crescent cutout inside knob in dark mode for crisp moon look
    if dark_mode:
        cut_off = int(diam * 0.28)
        d.ellipse(
            [kx + cut_off, margin - int(diam * 0.08), kx + diam + cut_off, margin + diam - int(diam * 0.08)],
            fill=_hex_rgba(track),
        )
    photo = ImageTk.PhotoImage(im.resize((w, h), Image.LANCZOS))
    _IMG_CACHE[key] = photo
    return photo


def network_pill_photo(
    w: int, h: int, bg: str, fill: str, border: str, accent: str, dot: str = "#3ad3a2"
) -> ImageTk.PhotoImage:
    """Demo-exact rounded Network indicator pill (monitor icon + live green dot)."""
    key = ("netpill", w, h, bg, fill, border, accent, dot)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    W, H = w * SCALE, h * SCALE
    im = Image.new("RGBA", (W, H), _hex_rgba(bg))
    d = ImageDraw.Draw(im)
    bw = max(2, int(1.0 * SCALE))
    pad = bw // 2
    d.rounded_rectangle(
        [pad, pad, W - 1 - pad, H - 1 - pad],
        radius=(H - 1 - 2 * pad) // 2,
        fill=_hex_rgba(fill),
        outline=_hex_rgba(border),
        width=bw,
    )
    # Monitor icon on left
    col = _hex_rgba(accent)
    mw, mh = int(12 * SCALE), int(8.5 * SCALE)
    mx = int(7 * SCALE)
    my = (H - mh) // 2 - int(1.0 * SCALE)
    lw = max(3, int(1.25 * SCALE))
    d.rounded_rectangle([mx, my, mx + mw, my + mh], radius=int(1.8 * SCALE), outline=col, width=lw)
    stem_x = mx + mw // 2
    d.line([(stem_x, my + mh), (stem_x, my + mh + int(2.3 * SCALE))], fill=col, width=lw)
    d.line([(stem_x - int(3 * SCALE), my + mh + int(2.3 * SCALE)), (stem_x + int(3 * SCALE), my + mh + int(2.3 * SCALE))], fill=col, width=lw)
    # Live dot on right
    dr = int(3.0 * SCALE)
    dx = W - int(9 * SCALE)
    dy = H // 2
    d.ellipse([dx - dr, dy - dr, dx + dr, dy + dr], fill=_hex_rgba(dot))
    photo = ImageTk.PhotoImage(im.resize((w, h), Image.LANCZOS))
    _IMG_CACHE[key] = photo
    return photo


def collapse_icon_photo(size: int, bg: str, fill: str, border: str, accent: str) -> ImageTk.PhotoImage:
    """Circular collapsed-mode floating button."""
    key = ("collapse_btn", size, bg, fill, border, accent)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    S = size * SCALE
    im = Image.new("RGBA", (S, S), _hex_rgba(bg))
    d = ImageDraw.Draw(im)
    bw = max(3, int(1.2 * SCALE))
    pad = bw
    d.ellipse([pad, pad, S - 1 - pad, S - 1 - pad], fill=_hex_rgba(fill), outline=_hex_rgba(border), width=bw)
    cx = cy = S / 2.0
    outer = S * 0.25
    inner = S * 0.08
    pts = []
    for i in range(8):
        ang = math.radians(i * 45 - 90)
        r = outer if i % 2 == 0 else inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=_hex_rgba(accent))
    photo = ImageTk.PhotoImage(im.resize((size, size), Image.LANCZOS))
    _IMG_CACHE[key] = photo
    return photo


def icon_photo(kind: str, size: int, color: str, bg: str) -> ImageTk.PhotoImage:
    key = ("icon", kind, size, color, bg)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    S = size * SCALE
    im = Image.new("RGBA", (S, S), _hex_rgba(bg))
    d = ImageDraw.Draw(im)
    col = _hex_rgba(color)
    lw = max(4, int(S * 0.072))
    k = S / 24.0
    cx = cy = S / 2.0

    def line(x1, y1, x2, y2, w=lw):
        d.line([(x1 * k, y1 * k), (x2 * k, y2 * k)], fill=col, width=w)
        r = w / 2.0
        for px, py in ((x1 * k, y1 * k), (x2 * k, y2 * k)):
            d.ellipse([px - r, py - r, px + r, py + r], fill=col)

    if kind == "plus":
        d.rounded_rectangle([4.5 * k, 4.5 * k, 19.5 * k, 19.5 * k], radius=3.5 * k, outline=col, width=lw)
        line(12, 8.2, 12, 15.8)
        line(8.2, 12, 15.8, 12)
    elif kind == "snip":
        d.ellipse([4.8 * k, 13.8 * k, 9.8 * k, 18.8 * k], outline=col, width=lw)
        d.ellipse([14.2 * k, 13.8 * k, 19.2 * k, 18.8 * k], outline=col, width=lw)
        line(9.0, 14.8, 17.5, 5.2)
        line(15.0, 14.8, 6.5, 5.2)
    elif kind == "frame":
        for x1, y1, x2, y2, x3, y3 in (
            (5, 9.2, 5, 5, 9.2, 5),
            (14.8, 5, 19, 5, 19, 9.2),
            (5, 14.8, 5, 19, 9.2, 19),
            (14.8, 19, 19, 19, 19, 14.8),
        ):
            line(x1, y1, x2, y2)
            line(x2, y2, x3, y3)
    elif kind == "fullshot":
        d.rounded_rectangle([4.2 * k, 6.2 * k, 19.8 * k, 17.8 * k], radius=2.8 * k, outline=col, width=lw)
        d.ellipse([9.0 * k, 9.0 * k, 15.0 * k, 15.0 * k], outline=col, width=lw)
    elif kind == "play":
        d.polygon([(7.5 * k, 5.5 * k), (18.8 * k, 12 * k), (7.5 * k, 18.5 * k)], fill=col)
    elif kind == "chat":
        d.rounded_rectangle([4.5 * k, 5.5 * k, 19.5 * k, 15.5 * k], radius=3.0 * k, outline=col, width=lw)
        line(9.0, 15.2, 7.0, 18.8)
        line(7.0, 18.8, 12.6, 15.2)
    elif kind == "gear":
        d.ellipse([7.0 * k, 7.0 * k, 17.0 * k, 17.0 * k], outline=col, width=lw)
        d.ellipse([10.0 * k, 10.0 * k, 14.0 * k, 14.0 * k], outline=col, width=max(3, lw - 1))
        for deg in range(0, 360, 45):
            rad = math.radians(deg)
            line(
                12 + 4.9 * math.cos(rad), 12 + 4.9 * math.sin(rad),
                12 + 7.4 * math.cos(rad), 12 + 7.4 * math.sin(rad),
                w=max(4, int(lw * 1.1)),
            )
    elif kind == "pin":
        line(8.2, 5.5, 15.8, 5.5)
        line(9.5, 5.5, 9.5, 12.0)
        line(14.5, 5.5, 14.5, 12.0)
        line(6.8, 12.5, 17.2, 12.5)
        line(12.0, 12.5, 12.0, 19.2)
    elif kind == "send":
        line(4.5, 11.2, 19.5, 4.5)
        line(19.5, 4.5, 13.0, 19.5)
        line(13.0, 19.5, 10.6, 13.4)
        line(10.6, 13.4, 4.5, 11.2)
        line(10.6, 13.4, 18.8, 5.2, w=max(3, lw - 1))
    elif kind == "close":
        line(7.5, 7.5, 16.5, 16.5)
        line(16.5, 7.5, 7.5, 16.5)
    elif kind == "chev":
        line(7.5, 9.8, 12.0, 14.5, w=max(4, int(lw * 1.1)))
        line(12.0, 14.5, 16.5, 9.8, w=max(4, int(lw * 1.1)))
    elif kind == "monitor":
        d.rounded_rectangle([3.5 * k, 4.8 * k, 20.5 * k, 15.2 * k], radius=2.2 * k, outline=col, width=lw)
        line(9.0, 18.8, 15.0, 18.8)
        line(12.0, 15.2, 12.0, 18.8)
    elif kind == "bulb":
        d.ellipse([7.0 * k, 4.0 * k, 17.0 * k, 14.0 * k], outline=col, width=lw)
        line(9.8, 14.2, 14.2, 14.2)
        line(9.5, 16.8, 14.5, 16.8)
        line(10.5, 19.2, 13.5, 19.2)
    elif kind == "collapse":
        d.ellipse([3.5 * k, 3.5 * k, 20.5 * k, 20.5 * k], outline=col, width=lw)
        line(9.5, 12.0, 14.5, 12.0)
    elif kind == "search":
        d.ellipse([4.8 * k, 4.8 * k, 15.6 * k, 15.6 * k], outline=col, width=lw)
        line(14.2, 14.2, 19.2, 19.2)
    elif kind == "eye":
        d.arc([3.2 * k, 6.2 * k, 20.8 * k, 18.8 * k], start=200, end=340, fill=col, width=lw)
        d.arc([3.2 * k, 5.2 * k, 20.8 * k, 17.8 * k], start=20, end=160, fill=col, width=lw)
        d.ellipse([9.4 * k, 9.4 * k, 14.6 * k, 14.6 * k], outline=col, width=lw)
    elif kind == "eye_off":
        d.arc([3.2 * k, 6.2 * k, 20.8 * k, 18.8 * k], start=200, end=340, fill=col, width=lw)
        d.arc([3.2 * k, 5.2 * k, 20.8 * k, 17.8 * k], start=20, end=160, fill=col, width=lw)
        line(5.2, 5.2, 18.8, 18.8)
    elif kind == "mic":
        d.rounded_rectangle([9.0 * k, 4.2 * k, 15.0 * k, 13.0 * k], radius=3.0 * k, outline=col, width=lw)
        d.arc([6.2 * k, 8.2 * k, 17.8 * k, 16.5 * k], start=0, end=180, fill=col, width=lw)
        line(12.0, 16.5, 12.0, 19.6)
        line(9.0, 19.6, 15.0, 19.6)
    elif kind == "bolt":
        d.polygon([
            (13.2 * k, 3.8 * k), (6.5 * k, 13.0 * k), (11.5 * k, 13.0 * k),
            (10.5 * k, 20.2 * k), (17.5 * k, 10.6 * k), (12.4 * k, 10.6 * k),
        ], fill=col)
    elif kind == "plus_circle":
        d.ellipse([4.2 * k, 4.2 * k, 19.8 * k, 19.8 * k], outline=col, width=lw)
        line(12.0, 8.5, 12.0, 15.5)
        line(8.5, 12.0, 15.5, 12.0)
    elif kind == "sun":
        d.ellipse([8.5 * k, 8.5 * k, 15.5 * k, 15.5 * k], outline=col, width=lw)
        for deg in range(0, 360, 45):
            rad = math.radians(deg)
            line(
                12 + 5.6 * math.cos(rad), 12 + 5.6 * math.sin(rad),
                12 + 7.8 * math.cos(rad), 12 + 7.8 * math.sin(rad),
                w=max(3, lw - 1),
            )
    elif kind == "copy":
        d.rounded_rectangle([8.2 * k, 8.2 * k, 18.8 * k, 18.8 * k], radius=2.2 * k, outline=col, width=lw)
        d.rounded_rectangle([5.0 * k, 5.0 * k, 14.5 * k, 14.5 * k], radius=2.2 * k, outline=col, width=lw)
    elif kind == "wave":
        line(5.5, 12.0, 5.5, 12.0, w=lw)
        line(8.8, 9.0, 8.8, 15.0, w=lw)
        line(12.0, 6.2, 12.0, 17.8, w=lw)
        line(15.2, 9.0, 15.2, 15.0, w=lw)
        line(18.5, 11.2, 18.5, 12.8, w=lw)
    elif kind == "left":
        line(14.5, 7.0, 9.0, 12.0)
        line(9.0, 12.0, 14.5, 17.0)
    elif kind == "right":
        line(9.5, 7.0, 15.0, 12.0)
        line(15.0, 12.0, 9.5, 17.0)

    photo = ImageTk.PhotoImage(im.resize((size, size), Image.LANCZOS))
    _IMG_CACHE[key] = photo
    return photo
