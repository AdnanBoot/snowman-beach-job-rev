#!/usr/bin/env python3
"""Snowman on His First Beach Job — REVISION (close-up, big grin).

Stdlib-only program (the grader has no Pillow) that draws one 1024x1024
square PNG: a snowman on his first day selling ice cream, seen LARGE and
close, melting fast under a blazing sun but grinning like it is the best
day of his life. A little wooden sign in the sand says DAY 1 / I'M FINE —
the joke in one glance. Writes /output/entry.png.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024


# ---------------------------------------------------------------- PNG writer

def write_png(path, rgb):
    """rgb: bytes of W*H*3. Plain RGB PNG, filter 0 per row."""
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self):
        self.px = bytearray(b"\xff\xff\xff" * (W * H))

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def blend(self, x, y, color, alpha):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            for k in range(3):
                self.px[i + k] = int(self.px[i + k] * (1 - alpha)
                                     + color[k] * alpha)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(H, y1)):
            i = (y * W + max(0, x0)) * 3
            n = min(W, x1) - max(0, x0)
            if n > 0:
                self.px[i:i + n * 3] = bytes(color) * n

    def vgrad(self, y0, y1, top, bottom):
        for y in range(max(0, y0), min(H, y1)):
            t = (y - y0) / max(1, (y1 - y0 - 1))
            c = tuple(int(top[k] + (bottom[k] - top[k]) * t)
                      for k in range(3))
            self.rect(0, y, W, y + 1, c)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            dy = (y - cy) / ry
            if abs(dy) > 1:
                continue
            dx = rx * math.sqrt(1 - dy * dy)
            for x in range(int(cx - dx), int(cx + dx) + 1):
                if alpha >= 1.0:
                    self.set(x, y, color)
                else:
                    self.blend(x, y, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def poly(self, pts, color):
        pts = [(int(x), int(y)) for (x, y) in pts]
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(x, y, color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        r = width / 2.0
        for s in range(steps + 1):
            t = s / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            self.circle(int(x), int(y), int(r) + 1, color)

    def arc(self, cx, cy, r, a0, a1, width, color):
        steps = int(r * abs(a1 - a0)) + 1
        for s in range(steps + 1):
            a = a0 + (a1 - a0) * s / steps
            x = cx + r * math.cos(a)
            y = cy + r * math.sin(a)
            self.circle(int(x), int(y), width // 2 + 1, color)

    def ring(self, cx, cy, r, color, width=4):
        self.arc(cx, cy, r, 0, 2 * math.pi, width, color)


# ---------------------------------------------------------------- palette

SKY_TOP = (84, 178, 240)
SKY_BOT = (255, 226, 150)
SEA_TOP = (28, 150, 198)
SEA_BOT = (120, 210, 232)
SAND_TOP = (250, 214, 150)
SAND_BOT = (236, 186, 118)
SUN = (255, 214, 64)
SUN_CORE = (255, 238, 160)
CLOUD = (255, 255, 255)
SNOW = (255, 255, 255)
SNOW_SHADE = (196, 222, 240)
SNOW_DEEP = (158, 198, 226)
PUDDLE = (168, 212, 240)
PUDDLE_DARK = (140, 196, 232)
CARROT = (242, 116, 32)
CARROT_LT = (252, 158, 72)
COAL = (32, 32, 38)
BLUSH = (255, 148, 162)
SCARF = (224, 52, 52)
SCARF_DARK = (176, 32, 32)
HAT = (238, 200, 112)
HAT_BAND = (96, 62, 28)
STICK = (122, 84, 46)
PINK = (255, 148, 192)
MINT = (148, 232, 188)
CHOC = (150, 104, 68)
CONE = (232, 178, 106)
CART_WHITE = (255, 250, 240)
CART_PINK = (255, 112, 158)
CART_TEAL = (48, 176, 176)
UMB_PINK = (255, 108, 150)
UMB_WHITE = (255, 250, 240)
SIGN_WOOD = (188, 138, 82)
SIGN_BOARD = (255, 242, 196)
SIGN_INK = (64, 44, 24)


# ---------------------------------------------------------------- tiny 5x7 font

# Each glyph: 7 strings of 5 bits. Only the letters we need.
FONT = {
    "D": ("01110", "01001", "01001", "01001", "01001", "01001", "01110"),
    "A": ("01110", "01001", "01001", "01111", "01001", "01001", "01001"),
    "Y": ("01001", "01001", "01001", "00110", "00100", "00100", "00100"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "M": ("01001", "01111", "01111", "01001", "01001", "01001", "01001"),
    "F": ("01111", "01000", "01000", "01110", "01000", "01000", "01000"),
    "N": ("01001", "01101", "01011", "01001", "01001", "01001", "01001"),
    "E": ("01111", "01000", "01000", "01110", "01000", "01000", "01111"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


def draw_text(c, x, y, text, scale, color):
    """Draw text with the 5x7 font, top-left at (x, y)."""
    cx = x
    for ch in text:
        g = FONT.get(ch.upper(), FONT[" "])
        for row in range(7):
            for col in range(5):
                if g[row][col] == "1":
                    c.rect(cx + col * scale, y + row * scale,
                           cx + (col + 1) * scale, y + (row + 1) * scale,
                           color)
        cx += 6 * scale


def text_width(text, scale):
    return len(text) * 6 * scale - scale


# ---------------------------------------------------------------- scene

def draw_sky(c):
    c.vgrad(0, 430, SKY_TOP, SKY_BOT)
    # blazing sun, top left
    for k in range(12):
        a = k * math.pi / 6
        x0 = 128 + 96 * math.cos(a)
        y0 = 118 + 96 * math.sin(a)
        x1 = 128 + 138 * math.cos(a)
        y1 = 118 + 138 * math.sin(a)
        c.thick_line(int(x0), int(y0), int(x1), int(y1), 11, SUN)
    c.circle(128, 118, 82, SUN)
    c.circle(128, 118, 64, SUN_CORE)
    # clouds
    for (cx, cy, s) in [(700, 96, 1.0), (900, 180, 0.8), (430, 70, 0.6)]:
        c.ellipse(cx, cy, int(92 * s), int(30 * s), CLOUD)
        c.ellipse(cx - 56 * s, cy + 10 * s, int(56 * s), int(24 * s), CLOUD)
        c.ellipse(cx + 56 * s, cy + 10 * s, int(56 * s), int(24 * s), CLOUD)
    # seagulls
    for (gx, gy, s) in [(560, 150, 1.0), (650, 205, 0.8), (330, 190, 0.7)]:
        c.arc(gx - 15 * s, gy, 15 * s, math.pi * 1.15, math.pi * 1.85, 5,
              (58, 58, 68))
        c.arc(gx + 15 * s, gy, 15 * s, math.pi * 1.15, math.pi * 1.85, 5,
              (58, 58, 68))


def draw_sea(c):
    c.vgrad(400, 560, SEA_TOP, SEA_BOT)
    for ri, wy in enumerate([440, 490, 540]):
        off = 24 if ri % 2 else 0
        for x in range(-48 + off, W, 48):
            c.arc(x + 24, wy, 23, math.pi * 1.05, math.pi * 1.95, 5,
                  (255, 255, 255))
    # sun glitter
    for (gx, gy, r) in [(128, 452, 9), (100, 512, 6), (168, 516, 5),
                        (120, 548, 7)]:
        c.ellipse(gx, gy, r * 2, r // 2 + 2, (255, 244, 190), alpha=0.85)


def draw_sand(c):
    c.vgrad(550, H, SAND_TOP, SAND_BOT)
    # soft contact shadow under the snowman
    c.ellipse(470, 968, 300, 30, (214, 164, 96), alpha=0.55)
    # speckles
    for i in range(200):
        x = (i * 173) % W
        y = 580 + (i * 97) % 420
        c.set(x, y, (212, 168, 104))
        c.set(x + 1, y, (212, 168, 104))
    # shells
    for (sx, sy, col) in [(120, 940, (255, 200, 210)),
                          (940, 640, (255, 220, 180))]:
        c.ellipse(sx, sy, 16, 10, col)
        c.ellipse(sx, sy - 4, 10, 7, col)
    # starfish, bottom right
    cx, cy = 905, 960
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        tipx = cx + 30 * math.cos(a)
        tipy = cy + 30 * math.sin(a)
        a1 = a - 0.42
        a2 = a + 0.42
        c.poly([(cx, cy),
                (cx + 12 * math.cos(a1), cy + 12 * math.sin(a1)),
                (tipx, tipy),
                (cx + 12 * math.cos(a2), cy + 12 * math.sin(a2))],
               (255, 140, 90))
    c.circle(cx, cy, 10, (255, 140, 90))
    # beach ball, bottom right of the snowman
    bx, by = 830, 905
    c.circle(bx, by, 40, (255, 255, 255))
    c.poly([(bx, by - 40), (bx + 36, by - 18), (bx, by)], (255, 110, 150))
    c.poly([(bx, by - 40), (bx - 36, by - 18), (bx, by)], (48, 176, 176))
    c.poly([(bx, by + 40), (bx + 36, by + 18), (bx, by)], (255, 208, 64))
    c.poly([(bx, by + 40), (bx - 36, by + 18), (bx, by)], (255, 110, 150))
    c.circle(bx, by, 8, (255, 255, 255))


def draw_umbrella(c):
    # tall striped umbrella behind the cart, right side
    c.thick_line(850, 600, 850, 330, 11, (150, 110, 70))
    for i in range(8):
        a0 = math.pi + i * math.pi / 8
        a1 = math.pi + (i + 1) * math.pi / 8
        col = UMB_PINK if i % 2 == 0 else UMB_WHITE
        mid = (a0 + a1) / 2
        tip_x = 850 + 205 * math.cos(mid)
        tip_y = 330 + 102 * math.sin(mid)
        c.poly([(850, 330),
                (int(850 + 205 * math.cos(a0)), int(330 + 102 * math.sin(a0))),
                (int(tip_x), int(tip_y)),
                (int(850 + 205 * math.cos(a1)), int(330 + 102 * math.sin(a1)))],
               col)
    c.circle(850, 330, 13, CART_TEAL)


def draw_cart(c):
    # small cart, right edge — the snowman is the star, not the cart
    c.circle(760, 872, 30, (60, 60, 70))
    c.circle(760, 872, 14, (200, 200, 210))
    c.circle(940, 872, 30, (60, 60, 70))
    c.circle(940, 872, 14, (200, 200, 210))
    c.rect(700, 700, 1000, 842, CART_WHITE)
    c.rect(700, 700, 1000, 716, CART_TEAL)
    c.rect(700, 826, 1000, 842, CART_TEAL)
    # striped awning
    for i in range(6):
        x0 = 688 + i * 54
        col = CART_PINK if i % 2 == 0 else CART_WHITE
        c.poly([(x0, 646), (x0 + 54, 646), (x0 + 46, 700), (x0 + 8, 700)], col)
        c.circle(x0 + 27, 700, 9, col)
    c.rect(688, 638, 1012, 650, CART_TEAL)
    # cones on display
    for i, (sx, scoop) in enumerate([(730, PINK), (790, MINT), (850, CHOC),
                                     (910, (255, 220, 120)), (965, PINK)]):
        c.poly([(sx - 14, 700), (sx + 14, 700), (sx, 742)], CONE)
        c.circle(sx, 688, 17, scoop)
        c.circle(sx - 5, 683, 5, (255, 255, 255), alpha=0.7)
    # sign board with a tiny ice-cream drawing
    c.rect(740, 748, 960, 810, SIGN_BOARD)
    c.rect(740, 748, 960, 810, (0, 0, 0))
    c.rect(744, 752, 956, 806, SIGN_BOARD)
    c.poly([(850 - 12, 804), (850 + 12, 804), (850, 776)], CONE)
    c.circle(850, 768, 15, PINK)
    c.circle(850, 756, 10, MINT)


def draw_sign(c):
    # wooden sign stuck in the sand, bottom left: DAY 1 / I'M FINE
    c.thick_line(74, 900, 74, 990, 12, SIGN_WOOD)
    c.thick_line(174, 900, 174, 990, 12, SIGN_WOOD)
    c.rect(20, 836, 228, 906, SIGN_WOOD)
    c.rect(28, 844, 220, 898, SIGN_BOARD)
    draw_text(c, 28 + (192 - text_width("DAY 1", 4)) // 2, 850, "DAY 1", 4,
              SIGN_INK)
    draw_text(c, 28 + (192 - text_width("I'M FINE", 3)) // 2, 878, "I'M FINE",
              3, SIGN_INK)


def draw_snowman(c):
    bx, by = 470, 880    # bottom ball centre
    mx, my = 462, 660    # middle ball centre
    hx, hy = 452, 428    # head centre

    # --- big melt puddle (under everything)
    c.ellipse(bx, 972, 265, 40, PUDDLE_DARK, alpha=0.85)
    c.ellipse(bx, 968, 240, 34, PUDDLE)
    c.ellipse(bx - 205, 962, 80, 20, PUDDLE)
    c.ellipse(bx + 215, 966, 68, 17, PUDDLE)
    # sparkle on the puddle
    c.ellipse(bx - 90, 962, 26, 6, (255, 255, 255), alpha=0.8)
    c.ellipse(bx + 70, 972, 20, 5, (255, 255, 255), alpha=0.8)

    # --- stick arms (behind body)
    # left arm waving high, twig fingers spread
    c.thick_line(330, 690, 235, 545, 12, STICK)
    c.thick_line(235, 545, 210, 495, 8, STICK)
    c.thick_line(235, 545, 265, 500, 8, STICK)
    c.thick_line(235, 545, 195, 525, 8, STICK)
    # right arm reaching out with the cone
    c.thick_line(610, 690, 690, 640, 12, STICK)
    c.thick_line(690, 640, 725, 615, 8, STICK)

    # --- body: three balls, slumped and sagging in the heat
    # bottom ball: wide, melting flat
    c.ellipse(bx + 10, by + 8, 205, 148, SNOW_DEEP)
    c.ellipse(bx, by, 198, 142, SNOW)
    c.ellipse(bx - 60, by - 55, 80, 52, (255, 255, 255))
    # middle ball
    c.ellipse(mx + 8, my + 6, 152, 138, SNOW_DEEP)
    c.ellipse(mx, my, 146, 132, SNOW)
    # head: big and round
    c.ellipse(hx + 7, hy + 6, 158, 152, SNOW_DEEP)
    c.ellipse(hx, hy, 152, 146, SNOW)
    c.ellipse(hx - 52, hy - 52, 52, 34, (255, 255, 255))
    # warm rim light on the sun side (left)
    c.arc(hx - 6, hy - 2, 150, math.pi * 0.55, math.pi * 1.45, 10,
          (255, 236, 160), )

    # --- melt drips running down the body
    for (dx, y0, y1, w) in [(330, 760, 880, 11), (600, 740, 850, 10),
                            (470, 800, 920, 12), (545, 580, 700, 8)]:
        c.thick_line(dx, y0, dx, y1, w, PUDDLE)
        c.circle(dx, y1, w, PUDDLE)
    # drip off the hat brim
    c.thick_line(590, 300, 590, 348, 8, PUDDLE)
    c.circle(590, 352, 8, PUDDLE)

    # --- coal buttons
    for (bxx, byy) in [(462, 620), (462, 690), (462, 760)]:
        c.circle(bxx, byy, 13, COAL)
        c.circle(bxx - 4, byy - 4, 4, (130, 130, 140))

    # --- red scarf, fluttering in the sea breeze
    c.ellipse(458, 566, 132, 34, SCARF)
    c.ellipse(458, 572, 132, 26, SCARF_DARK)
    c.poly([(520, 576), (566, 584), (548, 700), (514, 688)], SCARF)
    c.poly([(520, 576), (566, 584), (556, 648), (526, 642)], SCARF_DARK)
    c.rect(514, 688, 552, 700, SCARF_DARK)

    # --- face: huge happy closed eyes, big grin, drooping carrot
    # happy closed eyes (upside-down U arcs), bigger than R1
    c.arc(hx - 58, hy - 18, 26, math.pi * 1.05, math.pi * 1.95, 9, COAL)
    c.arc(hx + 62, hy - 18, 26, math.pi * 1.05, math.pi * 1.95, 9, COAL)
    # carrot nose, drooping in the heat
    c.poly([(hx + 4, hy + 14), (hx + 118, hy + 46), (hx + 4, hy + 52)],
           CARROT)
    c.poly([(hx + 4, hy + 14), (hx + 62, hy + 30), (hx + 4, hy + 52)],
           CARROT_LT)
    # wide open grin
    c.arc(hx + 6, hy + 52, 56, math.pi * 0.15, math.pi * 0.85, 9, COAL)
    # blush
    c.ellipse(hx - 96, hy + 34, 24, 15, BLUSH)
    c.ellipse(hx + 104, hy + 34, 24, 15, BLUSH)
    # sweat drops: melting, but pretending otherwise
    c.ellipse(hx - 118, hy - 84, 10, 14, PUDDLE)
    c.ellipse(hx + 126, hy - 72, 9, 13, PUDDLE)
    c.ellipse(hx + 100, hy - 100, 7, 10, PUDDLE)

    # --- straw boater hat, tilted jauntily, sagging in the heat
    c.poly([(hx - 132, hy - 104), (hx + 142, hy - 130), (hx + 156, hy - 104),
            (hx - 118, hy - 78)], HAT)
    c.poly([(hx - 88, hy - 110), (hx + 94, hy - 134), (hx + 100, hy - 196),
            (hx - 82, hy - 172)], HAT)
    c.poly([(hx - 88, hy - 110), (hx + 94, hy - 134), (hx + 96, hy - 152),
            (hx - 86, hy - 128)], HAT_BAND)

    # --- melting ice cream cone in the right hand
    c.poly([(706, 600), (744, 600), (725, 656)], CONE)
    c.circle(725, 588, 30, PINK)
    c.circle(725, 566, 20, MINT)
    c.circle(717, 580, 7, (255, 255, 255), alpha=0.8)
    # cherry on top
    c.circle(725, 542, 10, (220, 40, 60))
    # scoop melting down the cone
    c.thick_line(742, 600, 748, 640, 7, PINK)
    c.circle(748, 644, 7, PINK)


def build():
    c = Canvas()
    draw_sky(c)
    draw_sea(c)
    draw_sand(c)
    draw_umbrella(c)
    draw_cart(c)
    draw_sign(c)
    draw_snowman(c)
    return bytes(c.px)


def main():
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
    write_png(out, build())
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
