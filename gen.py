#!/usr/bin/env python3
"""Build-time generator for the cat-on-keyboard entry image (stdlib only).

Renders a flat-bold illustration at 2x supersampling, downsamples, and
writes a PNG by hand (zlib + struct). Run once locally; the committed
assets/entry.png is what main.py copies at grade time.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024
SS = 2
RW, RH = W * SS, H * SS


def C(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


CREAM = C("F3E4C3")      # wall
WOOD = C("B07A45")       # desk
WOOD_D = C("8A5A33")     # desk dark
TEAL = C("1E7A7A")       # screen
TEAL_L = C("2FA3A3")     # screen light / rim light
TEAL_G = C("8FC9C9")     # screen glow
MINT = C("EAFBF5")       # screen text
INK = C("3D2E26")        # outlines / dark brown
BEZEL = C("33333D")      # monitor bezel
ORANGE = C("F09A3E")     # cat
ORANGE_L = C("F7B45C")   # cat light (muzzle / chest)
ORANGE_D = C("D9731A")   # tabby stripes
PINK = C("E86A7A")       # nose
PINK_E = C("F2A0A8")     # inner ear
KEY = C("F5EFE2")        # keycaps
KEY_D = C("D8CDB2")      # pressed keycap
WHITE = C("FFFFFF")
DARK = C("2B2118")       # pupils / mouth

buf = bytearray(RW * RH * 3)


def hline(x0, x1, y, col):
    if y < 0 or y >= RH:
        return
    x0 = max(0, x0)
    x1 = min(RW - 1, x1)
    for x in range(x0, x1 + 1):
        i = (y * RW + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = col


def fill_rect(x0, y0, x1, y1, col):
    x0, y0, x1, y1 = (int(round(v * SS)) for v in (x0, y0, x1, y1))
    for y in range(max(0, y0), min(RH, y1)):
        hline(x0, x1, y, col)


def fill_circle(cx, cy, r, col):
    cx, cy, r = int(round(cx * SS)), int(round(cy * SS)), int(round(r * SS))
    for y in range(max(0, cy - r), min(RH, cy + r + 1)):
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        hline(cx - dx, cx + dx, y, col)


def fill_ellipse(cx, cy, rx, ry, col):
    cx, cy = int(round(cx * SS)), int(round(cy * SS))
    rx, ry = rx * SS, ry * SS
    for y in range(max(0, cy - ry), min(RH, cy + ry + 1)):
        dy = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1 - dy * dy)))
        hline(cx - dx, cx + dx, y, col)


def fill_poly(pts, col):
    pts = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(math.floor(min(ys)))), min(RH - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x0, yp0 = pts[i]
            x1, yp1 = pts[(i + 1) % n]
            if (yp0 <= y < yp1) or (yp1 <= y < yp0):
                t = (y - yp0) / (yp1 - yp0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hline(int(xs[i]), int(xs[i + 1]), y, col)


def fill_rr(x, y, w, h, r, col):
    fill_rect(x + r, y, x + w - r, y + h, col)
    fill_rect(x, y + r, x + w, y + h - r, col)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        fill_circle(cx, cy, r, col)


def thick_line(x0, y0, x1, y1, w, col):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist * 2))
    for i in range(steps + 1):
        t = i / steps
        fill_circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, col)


def rot_rect(cx, cy, w, h, ang_deg, col):
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2),
                   (w / 2, h / 2), (-w / 2, h / 2)):
        pts.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    fill_poly(pts, col)
    return pts


# ---------------------------------------------------------------- font (5x7)
FONT = {
    "a": ["00000", "00000", "01110", "00001", "01111", "10001", "01111"],
    "s": ["00000", "00000", "01111", "10000", "01110", "00001", "11110"],
    "d": ["00001", "00001", "01111", "10001", "10001", "10001", "01111"],
    "f": ["00110", "01000", "01110", "01000", "01000", "01000", "01000"],
    "g": ["00000", "01111", "10001", "10001", "01111", "00001", "01110"],
    "h": ["10000", "10000", "11110", "10001", "10001", "10001", "10001"],
    "j": ["00010", "00000", "00110", "00010", "00010", "10010", "01100"],
    "k": ["10000", "10000", "10110", "11010", "11100", "11010", "10110"],
    "l": ["01100", "01000", "01000", "01000", "01000", "01000", "01110"],
    ";": ["00000", "00100", "00100", "00000", "00100", "01000", "10000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "q": ["00000", "01111", "10001", "10001", "01111", "00001", "01110"],
    "w": ["00000", "00000", "10001", "10001", "10101", "10101", "01010"],
    "e": ["00000", "00000", "01110", "10001", "11111", "10000", "01110"],
    "r": ["00000", "00000", "10110", "11001", "10000", "10000", "10000"],
    "t": ["01000", "01000", "11100", "01000", "01000", "01000", "00110"],
    "y": ["00000", "00000", "10001", "10001", "01111", "00001", "01110"],
    "u": ["00000", "00000", "10001", "10001", "10001", "10011", "01101"],
    "i": ["00100", "00000", "01100", "00100", "00100", "00100", "01110"],
    "o": ["00000", "00000", "01110", "10001", "10001", "10001", "01110"],
    "p": ["00000", "00000", "11110", "10001", "11110", "10000", "10000"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    " ": ["00000"] * 7,
}


def draw_text(x, y, text, scale, col):
    """Draw text at top-left (x, y); glyph advance is 6*scale."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row, bits in enumerate(glyph):
            for col_i, b in enumerate(bits):
                if b == "1":
                    fill_rect(cx + col_i * scale, y + row * scale,
                              cx + (col_i + 1) * scale, y + (row + 1) * scale,
                              col)
        cx += 6 * scale
    return cx


def draw_k_rot(cx, cy, size, ang_deg, col):
    """Draw a bold "K" with thick strokes, rotated ang_deg about (cx, cy)."""
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)

    def rot(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    h = size / 2
    w = size * 0.30
    sw = max(4, size * 0.16)
    x0, y0 = rot(-w, -h)
    x1, y1 = rot(-w, h)
    thick_line(x0, y0, x1, y1, sw, col)          # stem
    mx, my = rot(-w, 0)
    x0, y0 = rot(w, -h)
    thick_line(mx, my, x0, y0, sw, col)          # upper diagonal
    x0, y0 = rot(w, h)
    thick_line(mx, my, x0, y0, sw, col)          # lower diagonal


def draw_text_rot(cx, cy, text, scale, ang_deg, col):
    """Draw text centred on (cx, cy), rotated ang_deg (chunky dots)."""
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    total_w = (len(text) * 6 - 1) * scale
    total_h = 7 * scale
    for ci, ch in enumerate(text):
        glyph = FONT.get(ch, FONT[" "])
        for row, bits in enumerate(glyph):
            for col_i, b in enumerate(bits):
                if b == "1":
                    lx = ci * 6 * scale + col_i * scale + scale / 2 - total_w / 2
                    ly = row * scale + scale / 2 - total_h / 2
                    rx = cx + lx * ca - ly * sa
                    ry = cy + lx * sa + ly * ca
                    fill_circle(rx, ry, scale * 0.55, col)


# ------------------------------------------------------------------- scene
def draw_scene():
    # Wall + desk
    fill_rect(0, 0, W, H, CREAM)
    fill_rect(0, 770, W, H, WOOD)
    fill_rect(0, 770, W, 778, WOOD_D)
    fill_rect(0, 880, W, 884, WOOD_D)
    fill_rect(0, 968, W, 972, WOOD_D)

    # Monitor (behind cat, left-top) + glow + stand
    fill_rr(30, 80, 430, 400, 24, TEAL_G)
    fill_rect(228, 456, 262, 772, BEZEL)
    fill_rr(180, 760, 130, 22, 10, BEZEL)
    fill_rr(52, 104, 386, 352, 18, BEZEL)
    fill_rr(74, 126, 342, 308, 10, TEAL)
    # window title bar + dots
    fill_rect(74, 126, 416, 152, TEAL_L)
    for dx in (95, 115, 135):
        fill_circle(dx, 139, 5, MINT)
    # gibberish the cat just typed
    draw_text(78, 178, "asdfghjkl;'", 5, MINT)
    draw_text(78, 258, "qwertyuiop", 5, MINT)
    fill_rect(384, 258, 398, 293, MINT)          # cursor block
    draw_text(78, 340, "qwerty asdf", 4, MINT)

    # Cat body (behind keyboard)
    fill_ellipse(610, 800, 270, 190, ORANGE)
    fill_ellipse(610, 815, 190, 120, ORANGE_L)

    # Keyboard base (light perspective trapezoid)
    fill_poly([(70, 800), (954, 800), (1004, 1000), (20, 1000)], C("4A3226"))

    # Key rows
    gap = 8
    row_tops = [812, 850, 888, 926, 964]
    enter_box = None
    for ri, yt in enumerate(row_tops):
        frac = (yt - 800) / 200.0
        left = 70 + (20 - 70) * frac
        right = 954 + (1004 - 954) * frac
        kw = (right - left - 13 * gap) / 14.0
        for ki in range(14):
            kx = left + ki * (kw + gap)
            if ri == 2 and ki >= 11:
                continue  # Enter key spans last three slots
            fill_rr(kx, yt, kw, 30, 6, KEY)
        if ri == 2:
            ex0 = left + 11 * (kw + gap)
            enter_box = (ex0, yt, right, yt + 30)
            fill_rr(ex0, yt, right - ex0, 30, 6, TEAL)  # teal Enter, pressed

    # Front leg reaching down to the Enter key
    ex0, ey0, ex1, ey1 = enter_box
    paw_cx = (ex0 + ex1) / 2
    paw_cy = ey0 + 15
    thick_line(720, 775, paw_cx - 10, paw_cy - 8, 90, ORANGE)
    # Paw pressing Enter (smaller than the key so teal shows around it)
    fill_ellipse(paw_cx, paw_cy, 60, 40, ORANGE)
    for dx in (-24, 0, 24):
        thick_line(paw_cx + dx - 7, paw_cy + 28, paw_cx + dx + 7,
                   paw_cy + 32, 5, ORANGE_D)
    # One loose keycap tipped over beside the paw, fully on the keyboard
    rot_rect(958, 958, 66, 66, 25, INK)
    rot_rect(958, 958, 56, 56, 25, KEY)

    # --- Cat head ---
    # Ears, tilted slightly back (outward)
    fill_poly([(395, 320), (428, 162), (548, 292)], ORANGE)
    fill_poly([(652, 292), (772, 162), (805, 320)], ORANGE)
    fill_poly([(425, 295), (442, 205), (510, 278)], PINK_E)
    fill_poly([(690, 278), (758, 205), (775, 295)], PINK_E)
    # Head
    fill_ellipse(600, 430, 235, 215, ORANGE)
    # Forehead tabby stripes
    rot_rect(545, 278, 20, 55, -8, ORANGE_D)
    rot_rect(600, 268, 20, 60, 0, ORANGE_D)
    rot_rect(655, 278, 20, 55, 8, ORANGE_D)
    # Cheek stripes
    rot_rect(398, 440, 16, 50, 25, ORANGE_D)
    rot_rect(802, 440, 16, 50, -25, ORANGE_D)
    # Teal rim light from the glowing screen (left edge of head, solid arc)
    for deg in range(140, 221, 2):
        a = math.radians(deg)
        fill_circle(600 + 232 * math.cos(a), 430 + 212 * math.sin(a), 6, TEAL_L)
    # Muzzle
    fill_ellipse(600, 525, 115, 75, ORANGE_L)
    # Wide innocent eyes staring at the viewer
    for ex in (505, 695):
        fill_ellipse(ex, 415, 56, 66, INK)
        fill_ellipse(ex, 415, 50, 60, WHITE)
        fill_circle(ex, 418, 21, DARK)
        fill_circle(ex - 8, 406, 8, WHITE)
    # Nose + little "o" mouth
    fill_poly([(575, 495), (625, 495), (600, 525)], PINK)
    fill_circle(600, 560, 15, DARK)
    # Whiskers
    for x0, y0, x1, y1 in ((410, 505, 305, 478), (408, 535, 300, 535),
                           (410, 565, 312, 592)):
        thick_line(x0, y0, x1, y1, 4, INK)
    for x0, y0, x1, y1 in ((790, 505, 895, 478), (792, 535, 900, 535),
                           (790, 565, 888, 592)):
        thick_line(x0, y0, x1, y1, 4, INK)

    # Twist: the popped-off keycap stuck on the cat's left ear, "K" showing
    rot_rect(475, 198, 86, 86, -25, INK)
    rot_rect(475, 198, 76, 76, -25, KEY)
    draw_k_rot(475, 198, 38, -25, INK)


def save_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                for dx in range(SS):
                    i = ((y * SS + dy) * RW + (x * SS + dx)) * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    print("wrote", path, len(png), "bytes")


if __name__ == "__main__":
    draw_scene()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "assets", "entry.png")
    save_png(out)
