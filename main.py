#!/usr/bin/env python3
"""news-image-20261129 -- front page for Sunday 29 November 2026.

Pure-stdlib program: draws a 1024x1024 editorial front page with a
hand-built 5x7 capital font and writes a deterministic PNG (zlib level 9,
no ancillary chunks, no timestamps).

Hero: Spain general election -- PP wins, Sanchez concedes after 8 years,
Vox enters government for the first time (PP 134, PSOE 116, Vox 52).
Minis: Davis Cup final -- Italy beat Spain 2-1, fourth straight title;
World Chess Championship Game 5 -- Sindarov beats Gukesh, leads 3-2;
Premier League -- Arsenal 2-2 Man City, Timber's late leveller.

Writes entry.png to $MAKEFUN_OUTPUT_DIR (default "out").
"""
import math
import os
import struct
import zlib

W = 1024
H = 1024

CREAM = (246, 239, 220)
INK = (20, 20, 20)
DARK = (35, 35, 35)
RED = (198, 32, 32)
GOLD = (212, 175, 55)
SKY = (253, 233, 184)
BLUE_PP = (27, 106, 201)
RED_PSOE = (200, 40, 40)
GREEN_VOX = (46, 125, 50)
PITCH = (46, 139, 74)
BALL = (200, 220, 60)
WHITE = (255, 255, 255)
ITALY_GREEN = (0, 140, 70)
PALE_SUN = (255, 240, 170)

# Hand-built 5x7 capital font. Each glyph is 7 rows of 5 bits, "/"-joined.
FONT = {
    "A": "01110/10001/10001/11111/10001/10001/10001",
    "B": "11110/10001/10001/11110/10001/10001/11110",
    "C": "01110/10001/10000/10000/10000/10001/01110",
    "D": "11110/10001/10001/10001/10001/10001/11110",
    "E": "11111/10000/10000/11110/10000/10000/11111",
    "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01110/10001/10000/10111/10001/10001/01111",
    "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "01110/00100/00100/00100/00100/00100/01110",
    "J": "00111/00010/00010/00010/00010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001",
    "N": "10001/11001/10101/10011/10001/10001/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "Q": "01110/10001/10001/10001/10101/10010/01101",
    "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/11011/10001",
    "X": "10001/10001/01010/00100/01010/10001/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100",
    "Z": "11111/00001/00010/00100/01000/10000/11111",
    "0": "01110/10001/10011/10101/11001/10001/01110",
    "1": "00100/01100/00100/00100/00100/00100/01110",
    "2": "01110/10001/00001/00110/01000/10000/11111",
    "3": "11110/00001/00001/01110/00001/00001/11110",
    "4": "00010/00110/01010/10010/11111/00010/00010",
    "5": "11111/10000/11110/00001/00001/10001/01110",
    "6": "01110/10000/10000/11110/10001/10001/01110",
    "7": "11111/00001/00010/00100/01000/01000/01000",
    "8": "01110/10001/10001/01110/10001/10001/01110",
    "9": "01110/10001/10001/01111/00001/00001/01110",
    " ": "00000/00000/00000/00000/00000/00000/00000",
    ".": "00000/00000/00000/00000/00000/01100/01100",
    ",": "00000/00000/00000/00000/00000/01100/01000",
    "'": "00100/00100/01000/00000/00000/00000/00000",
    "-": "00000/00000/00000/01110/00000/00000/00000",
    "\u2014": "00000/00000/00000/11111/00000/00000/00000",
    ":": "00000/01100/01100/00000/01100/01100/00000",
    "!": "00100/00100/00100/00100/00100/00000/00100",
    "/": "00001/00010/00010/00100/01000/01000/10000",
    "(": "00010/00100/01000/01000/01000/00100/00010",
    ")": "01000/00100/00010/00010/00010/00100/01000",
    "&": "01100/10010/10100/01000/10101/10010/01101",
    "%": "11001/11010/00010/00100/01000/01011/10011",
}


def new_canvas():
    buf = bytearray(W * H * 3)
    r, g, b = CREAM
    for i in range(0, len(buf), 3):
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b
    return buf


def rect(buf, x, y, w, h, color):
    if w <= 0 or h <= 0:
        return
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    r, g, b = color
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b


def outline_rect(buf, x, y, w, h, color, t=3):
    rect(buf, x, y, w, t, color)
    rect(buf, x, y + h - t, w, t, color)
    rect(buf, x, y, t, h, color)
    rect(buf, x + w - t, y, t, h, color)


def circle(buf, cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        rect(buf, cx - dx, cy + dy, 2 * dx + 1, 1, color)


def ring(buf, cx, cy, r, color, t=2):
    circle(buf, cx, cy, r, color)
    circle(buf, cx, cy, max(0, r - t), CREAM)


def line(buf, x0, y0, x1, y1, color, w=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        rect(buf, x - w // 2, y - w // 2, w, w, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def poly(buf, pts, color):
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    ymin = max(0, min(ys))
    ymax = min(H - 1, max(ys))
    n = len(pts)
    for y in range(ymin, ymax + 1):
        xs = []
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            x0 = int(xs[i])
            x1 = int(xs[i + 1])
            rect(buf, x0, y, max(0, x1 - x0), 1, color)


def poly_outline(buf, pts, color, w=2):
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        line(buf, x0, y0, x1, y1, color, w)


def text_width(text, s):
    return len(text) * 6 * s - s if text else 0


def draw_text(buf, x, y, text, s, color, align="left"):
    w = text_width(text, s)
    if align == "center":
        x -= w // 2
    cx = x
    for ch in text:
        g = FONT.get(ch)
        if g:
            for r, row in enumerate(g.split("/")):
                for c, bit in enumerate(row):
                    if bit == "1":
                        rect(buf, cx + c * s, y + r * s, s, s, color)
        cx += 6 * s


def wrap(text, max_w, s):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            trial = word if not cur else cur + " " + word
            if text_width(trial, s) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def png_bytes(buf):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def draw_masthead(buf):
    # Outer frame, 6 px, inset 10 px.
    rect(buf, 10, 10, W - 20, 6, INK)
    rect(buf, 10, H - 16, W - 20, 6, INK)
    rect(buf, 10, 10, 6, H - 20, INK)
    rect(buf, W - 16, 10, 6, H - 20, INK)
    # Date line, large black caps, then a red rule.
    draw_text(buf, W // 2, 26, "SUNDAY 29 NOVEMBER 2026", 6, INK, "center")
    rect(buf, 40, 82, W - 80, 5, RED)


def draw_hero(buf):
    # Hero panel: pale sky, black 3 px frame.
    rect(buf, 40, 108, W - 80, 520, SKY)
    outline_rect(buf, 40, 108, W - 80, 520, INK, 3)
    # Headline + sublines.
    draw_text(buf, W // 2, 128, "SPAIN TURNS RIGHT", 9, INK, "center")
    draw_text(buf, W // 2, 206,
              "FEIJOO'S PP WINS \u2014 SANCHEZ CONCEDES AFTER 8 YEARS",
              3, INK, "center")
    draw_text(buf, W // 2, 238,
              "VOX ENTERS GOVERNMENT FOR THE FIRST TIME", 3, INK, "center")
    # Rising sun, upper right of the scene.
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        x0 = 880 + int(56 * math.cos(a))
        y0 = 340 + int(56 * math.sin(a))
        x1 = 880 + int(70 * math.cos(a))
        y1 = 340 + int(70 * math.sin(a))
        line(buf, x0, y0, x1, y1, RED, 4)
    circle(buf, 880, 340, 50, RED)
    circle(buf, 880, 340, 45, GOLD)
    # Madrid skyline silhouette along the bottom of the scene.
    towers = [(60, 70, 70), (140, 50, 95), (200, 80, 60), (290, 45, 110),
              (345, 90, 75), (445, 60, 100), (515, 75, 65), (600, 55, 90),
              (665, 85, 70), (760, 60, 105), (830, 70, 80), (910, 54, 95)]
    for (x, w, h) in towers:
        rect(buf, x, 560 - h, w, h, DARK)
    # Antenna on the tall tower at x 290.
    line(buf, 312, 450, 312, 424, DARK, 3)
    circle(buf, 312, 421, 3, RED)
    # Crowd in front of the skyline, right of the ballot box.
    crowd_colors = [BLUE_PP, RED, GOLD, GREEN_VOX, INK]
    for i, cx in enumerate(range(480, 952, 36)):
        c = crowd_colors[i % len(crowd_colors)]
        circle(buf, cx, 514, 9, c)
        rect(buf, cx - 11, 524, 22, 30, c)
    # Ballot box, front and centre-left, with Spanish stripes.
    papers = [[(330, 392), (372, 386), (376, 398), (334, 404)],
              [(360, 378), (400, 374), (404, 386), (364, 390)],
              [(310, 400), (350, 394), (354, 406), (314, 412)]]
    for p in papers:
        poly(buf, p, WHITE)
        poly_outline(buf, p, INK, 2)
    rect(buf, 289, 409, 172, 26, INK)          # lid outline
    rect(buf, 292, 412, 166, 20, RED)          # lid
    rect(buf, 345, 418, 60, 7, INK)            # slot
    rect(buf, 297, 427, 156, 116, INK)         # body outline
    rect(buf, 300, 430, 150, 110, WHITE)       # body
    rect(buf, 300, 455, 150, 18, RED)          # Spanish bands
    rect(buf, 300, 473, 150, 18, GOLD)
    rect(buf, 300, 491, 150, 18, RED)
    # Seat bar: PP 134 / PSOE 116 / Vox 52 (total 302), stacked.
    x = 60
    total = 904
    for seats, color, label in [(134, BLUE_PP, "PP 134"),
                                (116, RED_PSOE, "PSOE 116"),
                                (52, GREEN_VOX, "VOX 52")]:
        w = total * seats // 302
        rect(buf, x, 580, w, 32, color)
        draw_text(buf, x + w // 2, 589, label, 2, WHITE, "center")
        x += w
    outline_rect(buf, 60, 580, total, 32, INK, 2)


def draw_mini_tennis(buf):
    # Italian flag, top left of the visual.
    rect(buf, 60, 668, 30, 24, ITALY_GREEN)
    rect(buf, 90, 668, 30, 24, WHITE)
    rect(buf, 120, 668, 30, 24, RED)
    # Gold trophy: rim, cup, stem, base, handles.
    rect(buf, 150, 705, 12, 25, GOLD)
    rect(buf, 218, 705, 12, 25, GOLD)
    poly(buf, [(160, 700), (220, 700), (210, 750), (170, 750)], GOLD)
    rect(buf, 155, 695, 70, 10, GOLD)
    rect(buf, 185, 750, 10, 20, GOLD)
    rect(buf, 165, 770, 50, 10, INK)
    # Tennis ball with a seam.
    circle(buf, 270, 760, 26, BALL)
    line(buf, 250, 742, 290, 778, WHITE, 4)
    line(buf, 290, 742, 250, 778, WHITE, 4)
    # Headline + subline.
    y = 805
    for ln in wrap("ITALY'S FOUR-PEAT", 300, 3):
        draw_text(buf, 40, y, ln, 3, INK)
        y += 26
    y += 8
    for ln in wrap("MUSETTI & VAVASSORI BEAT ALCARAZ IN THE DECIDER",
                   300, 2):
        draw_text(buf, 40, y, ln, 2, INK)
        y += 19


def draw_mini_chess(buf):
    # 4x4 board.
    for r in range(4):
        for c in range(4):
            col = INK if (r + c) % 2 == 0 else CREAM
            rect(buf, 380 + c * 26, 665 + r * 26, 26, 26, col)
    outline_rect(buf, 380, 665, 104, 104, INK, 2)
    # White king, cross kept well inside the visual.
    rect(buf, 545, 760, 30, 10, WHITE)
    outline_rect(buf, 545, 760, 30, 10, INK, 2)
    poly(buf, [(548, 720), (572, 720), (566, 760), (554, 760)], WHITE)
    poly_outline(buf, [(548, 720), (572, 720), (566, 760), (554, 760)],
                 INK, 2)
    circle(buf, 560, 708, 12, WHITE)
    rect(buf, 557, 682, 6, 16, INK)
    rect(buf, 551, 688, 18, 6, INK)
    # Black queen, smaller, with a three-point crown.
    rect(buf, 605, 762, 26, 10, INK)
    poly(buf, [(608, 726), (628, 726), (622, 762), (614, 762)], INK)
    circle(buf, 618, 716, 10, INK)
    for cx in (610, 618, 626):
        circle(buf, cx, 700, 4, INK)
    # Flags row: Uzbekistan, then India.
    rect(buf, 380, 778, 90, 4, (0, 110, 200))
    rect(buf, 380, 782, 90, 4, WHITE)
    rect(buf, 380, 786, 90, 4, (0, 140, 70))
    rect(buf, 500, 778, 90, 4, (255, 153, 51))
    rect(buf, 500, 782, 90, 4, WHITE)
    rect(buf, 500, 786, 90, 4, (19, 136, 8))
    circle(buf, 545, 784, 3, (6, 60, 160))
    # Headline + subline.
    y = 805
    for ln in wrap("SINDAROV BREAKS THE DEADLOCK", 300, 3):
        draw_text(buf, 362, y, ln, 3, INK)
        y += 26
    y += 8
    for ln in wrap("FIRST WIN OF THE MATCH \u2014 LEADS 3-2", 300, 2):
        draw_text(buf, 362, y, ln, 2, INK)
        y += 19


def draw_mini_football(buf):
    # Floodlight poles.
    rect(buf, 700, 665, 6, 60, INK)
    rect(buf, 950, 665, 6, 60, INK)
    rect(buf, 690, 660, 26, 10, GOLD)
    rect(buf, 940, 660, 26, 10, GOLD)
    # Pitch with touchlines, halfway line, centre circle.
    rect(buf, 700, 700, 264, 90, PITCH)
    outline_rect(buf, 700, 700, 264, 90, WHITE, 2)
    line(buf, 832, 700, 832, 790, WHITE, 2)
    circle(buf, 832, 745, 18, WHITE)
    circle(buf, 832, 745, 15, PITCH)
    # Ball: white with black outline and studs.
    circle(buf, 834, 745, 17, INK)
    circle(buf, 834, 745, 15, WHITE)
    for (dx, dy) in ((-6, -6), (6, -4), (0, 6)):
        circle(buf, 834 + dx, 745 + dy, 2, INK)
    # Headline + subline.
    y = 805
    for ln in wrap("ARSENAL 2-2 CITY", 300, 3):
        draw_text(buf, 684, y, ln, 3, INK)
        y += 26
    y += 8
    for ln in wrap("TIMBER'S LATE LEVELLER KEEPS GUNNERS SIX CLEAR",
                   300, 2):
        draw_text(buf, 684, y, ln, 2, INK)
        y += 19


def main():
    buf = new_canvas()
    draw_masthead(buf)
    draw_hero(buf)
    # Red divider above the mini strip.
    rect(buf, 40, 640, W - 80, 5, RED)
    # Column dividers (stop above the footer line).
    rect(buf, 351, 655, 3, 275, INK)
    rect(buf, 673, 655, 3, 275, INK)
    draw_mini_tennis(buf)
    draw_mini_chess(buf)
    draw_mini_football(buf)
    # Footer line tying the page together.
    draw_text(buf, W // 2, 955,
              "THE WORLD IN ONE PAGE \u2014 SUNDAY 29 NOVEMBER 2026",
              2, INK, "center")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    data = png_bytes(buf)
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
