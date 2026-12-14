"""Loaf Achieved: a flour-dusted kitchen robot hoists its first sourdough.

Pure-stdlib raster drawing: shapes are painted into an RGB buffer and
encoded as a PNG with zlib, so the entry runs anywhere Python 3 does.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        seg = bytes(color) * (min(W, x1) - max(0, x0))
        buf[row + max(0, x0) * 3:row + max(0, x0) * 3 + len(seg)] = seg


def ellipse(cx, cy, rx, ry, color, tilt=0.0):
    ct, st = math.cos(tilt), math.sin(tilt)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(cy - ext, cy + ext):
        for x in range(cx - ext, cx + ext):
            dx, dy = x - cx, y - cy
            u = (dx * ct + dy * st) / rx
            v = (-dx * st + dy * ct) / ry
            if u * u + v * v <= 1.0:
                put(x, y, color)


def ring(cx, cy, r, width, color):
    for y in range(cy - r - width, cy + r + width):
        for x in range(cx - r - width, cx + r + width):
            if abs(math.hypot(x - cx, y - cy) - r) <= width:
                put(x, y, color)


def thick_line(x0, y0, x1, y1, width, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        ellipse(x, y, width, width, color)


def dust(cx, cy, spread, count, seed):
    # Deterministic flour speckles around a centre.
    state = seed
    for _ in range(count):
        state = (state * 1103515245 + 12345) % (2 ** 31)
        dx = state % (2 * spread) - spread
        state = (state * 1103515245 + 12345) % (2 ** 31)
        dy = state % (2 * spread) - spread
        if dx * dx + dy * dy < spread * spread:
            ellipse(cx + dx, cy + dy, 5, 4, (252, 250, 244))


def paint():
    # Warm kitchen wall, floor, window glow, hanging pans.
    rect(0, 0, W, 760, (250, 226, 190))
    rect(0, 760, W, H, (196, 138, 92))
    for x in range(0, W, 128):
        rect(x, 760, x + 4, H, (176, 118, 76))
    rect(70, 80, 330, 380, (255, 244, 205))
    rect(70, 80, 330, 96, (150, 102, 66))
    rect(70, 364, 330, 380, (150, 102, 66))
    rect(70, 80, 86, 380, (150, 102, 66))
    rect(314, 80, 330, 380, (150, 102, 66))
    rect(192, 80, 208, 380, (150, 102, 66))
    ellipse(255, 165, 42, 42, (255, 205, 92))
    ring(830, 180, 62, 10, (120, 124, 132))
    thick_line(830, 118, 830, 70, 7, (90, 92, 100))
    ring(930, 300, 44, 9, (140, 110, 88))
    thick_line(930, 256, 930, 215, 6, (90, 92, 100))

    # Counter the robot stands behind.
    rect(90, 800, 934, 836, (150, 102, 66))
    rect(120, 836, 904, H, (176, 124, 82))

    # Robot body: rounded tin torso, apron, flour everywhere.
    ellipse(512, 760, 190, 210, (168, 196, 205))
    ellipse(512, 790, 150, 165, (248, 246, 238))          # apron
    rect(430, 640, 594, 660, (220, 120, 110))              # apron strap band
    ellipse(512, 860, 86, 52, (232, 226, 210))             # apron pocket
    dust(512, 790, 150, 260, 12345)
    # Buttons and a proud chest light.
    ellipse(512, 700, 16, 16, (240, 180, 70))
    ellipse(512, 700, 8, 8, (255, 226, 140))

    # Arms raised, hoisting the board overhead.
    thick_line(360, 680, 300, 430, 34, (140, 172, 184))
    thick_line(664, 680, 724, 430, 34, (140, 172, 184))
    ellipse(300, 425, 42, 42, (190, 214, 222))             # hands
    ellipse(724, 425, 42, 42, (190, 214, 222))
    dust(300, 425, 55, 60, 777)
    dust(724, 425, 55, 60, 888)

    # Head: dome, one glowing eye squinting with pride, cheek blush.
    ellipse(512, 520, 175, 150, (190, 214, 222))
    ellipse(512, 430, 120, 62, (205, 228, 234))
    thick_line(512, 378, 512, 330, 9, (120, 140, 150))     # antenna
    ellipse(512, 322, 22, 22, (240, 120, 105))
    ellipse(512, 322, 10, 10, (255, 190, 170))
    ellipse(445, 520, 58, 58, (52, 64, 78))                # eye socket
    ellipse(445, 520, 40, 40, (255, 196, 84))              # glowing eye
    ellipse(445, 520, 17, 17, (70, 48, 30))
    ellipse(458, 505, 9, 9, (255, 250, 235))
    # The other eye: a happy squint arc.
    for a in range(200, 341, 4):
        t = math.radians(a)
        ellipse(int(595 + 42 * math.cos(t)), int(545 + 30 * math.sin(t)),
                8, 8, (52, 64, 78))
    ellipse(395, 600, 40, 24, (244, 160, 145))             # blush
    ellipse(635, 600, 40, 24, (244, 160, 145))
    # Small open smile under the loaf's shadow.
    for a in range(15, 166, 4):
        t = math.radians(a)
        ellipse(int(512 + 46 * math.cos(t)), int(585 + 34 * math.sin(t)),
                8, 8, (90, 60, 55))
    dust(512, 470, 165, 170, 4242)                         # flour on face

    # Board, tilted, and the hilariously lopsided loaf sliding on it.
    thick_line(215, 415, 815, 355, 17, (176, 124, 82))
    thick_line(215, 432, 815, 372, 8, (150, 102, 66))
    ellipse(560, 300, 265, 118, (196, 128, 62), tilt=-0.10)   # crust
    ellipse(545, 282, 240, 98, (222, 160, 88), tilt=-0.10)
    ellipse(690, 255, 130, 82, (235, 182, 108), tilt=-0.18)   # tall end
    ellipse(385, 330, 95, 52, (210, 145, 76), tilt=-0.05)     # sagging end
    # Scoring slashes across the crust.
    for i, (sx, sy) in enumerate([(450, 268), (545, 248), (640, 232)]):
        thick_line(sx - 42, sy + 20, sx + 42, sy - 20, 9, (250, 230, 195))
    dust(555, 270, 230, 200, 999)

    # Flour sack tipped over on the counter, spill, paw-like prints.
    ellipse(205, 790, 78, 58, (238, 228, 205), tilt=0.5)
    rect(150, 730, 235, 762, (220, 120, 110))
    ellipse(320, 822, 110, 22, (252, 250, 244))
    dust(320, 815, 120, 120, 31337)
    ellipse(825, 800, 60, 44, (250, 244, 228))             # little bowl
    ellipse(825, 788, 60, 18, (255, 252, 246))


def write_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


if __name__ == "__main__":
    paint()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png")
    print("wrote /output/entry.png", size, "bytes")
