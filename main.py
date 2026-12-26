#!/usr/bin/env python3
"""
Eight Arms, One Ramen Pot — an original square illustration drawn with PIL.

One focused octopus chef runs the whole ramen counter at once:
  1. stirring the big pot          5. giving a thumbs-up
  2. lifting noodles with sticks   6. sprinkling spring onions
  3. pouring broth from a ladle    7. holding out a finished bowl
  4. wiping sweat with a towel     8. ringing the service bell

Writes /output/entry.png (fallback: ./output/entry.png) and prints the path.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
INK = (74, 38, 32)          # warm dark-brown outline
SKIN = (238, 118, 92)       # octopus coral
SKIN_D = (214, 88, 70)
SKIN_L = (250, 160, 128)
CREAM = (255, 243, 219)
WOOD = (146, 90, 52)
WOOD_D = (112, 64, 36)
WOOD_L = (184, 122, 72)
RED = (196, 52, 44)
GOLD = (245, 178, 66)


def bez(p0, p1, p2, n=60):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def arm(d, p0, p1, p2, w0=54, w1=30):
    """A tapered octopus arm: dark outline pass, then coral pass, then suckers."""
    pts = bez(p0, p1, p2)
    for extra, col in ((12, INK), (0, SKIN)):
        for i in range(len(pts) - 1):
            t = i / (len(pts) - 1)
            w = int(w0 + (w1 - w0) * t) + extra
            d.line([pts[i], pts[i + 1]], fill=col, width=w)
            r = w / 2
            d.ellipse([pts[i][0] - r, pts[i][1] - r, pts[i][0] + r, pts[i][1] + r], fill=col)
    # pale suckers along the underside
    for i in range(8, len(pts) - 6, 9):
        x, y = pts[i]
        r = 7
        d.ellipse([x - r, y + 6 - r, x + r, y + 6 + r], fill=SKIN_L, outline=SKIN_D, width=2)
    return pts[-1]


def steam(d, x, y, scale=1.0, col=(255, 252, 244)):
    for dx, ph in ((-26, 0.0), (0, 1.6), (26, 3.1)):
        pts = []
        for i in range(41):
            t = i / 40
            pts.append((x + dx * scale + math.sin(t * 5.2 + ph) * 9 * scale,
                        y - t * 74 * scale))
        d.line(pts, fill=col, width=max(3, int(4 * scale)))


def bowl(d, cx, cy, r=86, body=RED, rim=CREAM):
    """A ramen bowl: broth surface, noodles, egg, narutomaki, spring onions."""
    # body
    d.pieslice([cx - r, cy - r * 0.62, cx + r, cy + r * 1.05], 0, 180, fill=body, outline=INK, width=6)
    d.rectangle([cx - r, cy - 4, cx + r, cy + 6], fill=body)
    d.line([(cx - r, cy), (cx - r, cy + 4)], fill=INK, width=6)
    d.line([(cx + r, cy), (cx + r, cy + 4)], fill=INK, width=6)
    # foot
    d.ellipse([cx - r * 0.36, cy + r * 0.40, cx + r * 0.36, cy + r * 0.56],
              fill=body, outline=INK, width=5)
    # stripe on body
    d.arc([cx - r * 0.82, cy - r * 0.35, cx + r * 0.82, cy + r * 0.85], 15, 165,
          fill=CREAM, width=7)
    # broth
    d.ellipse([cx - r, cy - r * 0.30, cx + r, cy + r * 0.30], fill=(246, 196, 110),
              outline=INK, width=6)
    d.ellipse([cx - r * 0.86, cy - r * 0.23, cx + r * 0.86, cy + r * 0.23],
              fill=(250, 214, 140))
    # noodle swirls
    for ox, oy, rr in ((-0.38, 0.02, 0.30), (0.05, -0.06, 0.34), (0.42, 0.05, 0.26)):
        d.arc([cx + (ox - rr) * r, cy + (oy - rr * 0.55) * r,
               cx + (ox + rr) * r, cy + (oy + rr * 0.55) * r], 200, 520,
              fill=(255, 236, 170), width=max(4, int(r * 0.07)))
    # egg half
    ex, ey = cx - r * 0.52, cy - r * 0.05
    d.ellipse([ex - r * 0.20, ey - r * 0.15, ex + r * 0.20, ey + r * 0.15],
              fill=(255, 252, 240), outline=INK, width=4)
    d.ellipse([ex - r * 0.10, ey - r * 0.085, ex + r * 0.10, ey + r * 0.085], fill=GOLD)
    # narutomaki
    nx, ny = cx + r * 0.52, cy - r * 0.08
    d.ellipse([nx - r * 0.16, ny - r * 0.12, nx + r * 0.16, ny + r * 0.12],
              fill=(255, 252, 240), outline=INK, width=4)
    d.arc([nx - r * 0.09, ny - r * 0.07, nx + r * 0.09, ny + r * 0.07], 0, 300,
          fill=(240, 120, 150), width=max(3, int(r * 0.05)))
    # spring onions
    for ox, oy in ((-0.1, 0.10), (0.18, 0.12), (0.34, -0.02), (-0.28, -0.12), (0.02, -0.14)):
        gx, gy = cx + ox * r, cy + oy * r
        d.ellipse([gx - 7, gy - 5, gx + 7, gy + 5], outline=(70, 160, 80), width=4)


def lantern(img, cx, cy, r=52):
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for rr, a in ((r * 3.4, 26), (r * 2.4, 40), (r * 1.6, 58)):
        gd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 190, 90, a))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(img)
    d.line([(cx, 0), (cx, cy - r)], fill=INK, width=5)
    d.ellipse([cx - r, cy - r * 0.92, cx + r, cy + r * 0.92], fill=(255, 214, 130),
              outline=INK, width=6)
    for f in (-0.62, -0.3, 0.0, 0.3, 0.62):
        d.arc([cx - r * math.sqrt(max(0.05, 1 - f * f)), cy - r * 0.92,
               cx + r * math.sqrt(max(0.05, 1 - f * f)), cy + r * 0.92],
              90 if f >= 0 else 270, 270 if f >= 0 else 90, fill=(226, 150, 70), width=3)
    d.rounded_rectangle([cx - 20, cy - r - 12, cx + 20, cy - r + 6], radius=5, fill=RED, outline=INK, width=4)
    d.rounded_rectangle([cx - 20, cy + r - 6, cx + 20, cy + r + 12], radius=5, fill=RED, outline=INK, width=4)
    d.line([(cx, cy + r + 12), (cx, cy + r + 40)], fill=RED, width=6)


def background(img):
    d = ImageDraw.Draw(img)
    # warm wall gradient
    top, bot = (122, 58, 44), (196, 104, 62)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    # tile hints
    for x in range(0, W + 1, 128):
        d.line([(x, 0), (x, 700)], fill=(150, 78, 54), width=3)
    for y in range(0, 701, 128):
        d.line([(0, y), (W, y)], fill=(150, 78, 54), width=3)
    # noren curtain strips across the top
    for i in range(6):
        x = 24 + i * 168
        d.rounded_rectangle([x, -10, x + 140, 118], radius=10, fill=(44, 74, 96), outline=INK, width=5)
        d.ellipse([x + 45, 26, x + 95, 76], outline=CREAM, width=6)
    # menu board (simple, no words): bowl icons + lines
    d.rounded_rectangle([806, 150, 992, 330], radius=14, fill=(250, 238, 210), outline=WOOD_D, width=8)
    for row in range(3):
        y = 196 + row * 52
        d.pieslice([822, y - 22, 868, y + 26], 0, 180, fill=RED, outline=INK, width=4)
        d.ellipse([822, y - 10, 868, y + 6], fill=(250, 214, 140), outline=INK, width=4)
        for ln in range(2):
            d.line([(882, y - 8 + ln * 18), (966 - ln * 30, y - 8 + ln * 18)],
                   fill=(150, 110, 80), width=7)
    # shelf with jars, left
    d.rectangle([28, 318, 268, 338], fill=WOOD, outline=INK, width=5)
    for jx, jc in ((58, (120, 170, 90)), (128, (230, 170, 70)), (198, (200, 90, 70))):
        d.rounded_rectangle([jx, 248, jx + 52, 318], radius=10, fill=jc, outline=INK, width=5)
        d.rectangle([jx + 6, 232, jx + 46, 250], fill=WOOD_D, outline=INK, width=4)


def counter(d):
    # counter top slab
    d.polygon([(0, 742), (W, 742), (W, 792), (0, 792)], fill=WOOD_L, outline=INK, width=6)
    for x in range(40, W, 150):
        d.line([(x, 756), (x + 96, 756)], fill=(160, 104, 60), width=4)
    # counter front with vertical planks
    d.rectangle([0, 792, W, H], fill=WOOD)
    for x in range(0, W + 1, 128):
        d.line([(x, 792), (x, H)], fill=WOOD_D, width=5)
    d.line([(0, 792), (W, 792)], fill=INK, width=6)
    # hanging sign discs on the front (no words)
    for cx in (256, 512, 768):
        d.ellipse([cx - 44, 856, cx + 44, 944], fill=CREAM, outline=INK, width=6)
        d.pieslice([cx - 28, 884, cx + 28, 928], 0, 180, fill=RED, outline=INK, width=4)
        d.ellipse([cx - 28, 888, cx + 28, 902], fill=(250, 214, 140), outline=INK, width=4)


def octopus_head(d):
    cx, cy = 512, 408
    # body skirt behind counter
    d.polygon([(392, 560), (632, 560), (676, 780), (348, 780)], fill=SKIN, outline=INK, width=7)
    # apron
    d.polygon([(448, 580), (576, 580), (606, 780), (418, 780)], fill=(250, 246, 232), outline=INK, width=6)
    d.line([(448, 580), (512, 512)], fill=(250, 246, 232), width=20)
    d.line([(576, 580), (512, 512)], fill=(250, 246, 232), width=20)
    d.rounded_rectangle([478, 660, 546, 716], radius=10, outline=(190, 170, 140), width=5)
    # head dome
    d.ellipse([cx - 196, cy - 216, cx + 196, cy + 176], fill=SKIN, outline=INK, width=8)
    # head spots
    for sx, sy, sr in ((-128, -128, 20), (118, -146, 16), (-152, -52, 13), (150, -70, 12)):
        d.ellipse([cx + sx - sr, cy + sy - sr, cx + sx + sr, cy + sy + sr], fill=SKIN_L)
    # hachimaki headband
    band_top = bez((cx - 178, cy - 104), (cx, cy - 196), (cx + 178, cy - 104))
    band_bot = bez((cx + 186, cy - 44), (cx, cy - 128), (cx - 186, cy - 44))
    d.polygon(band_top + band_bot, fill=(252, 250, 242))
    d.line(band_top, fill=INK, width=6)
    d.line(band_bot, fill=INK, width=6)
    d.ellipse([cx - 29, cy - 158, cx + 29, cy - 100], fill=RED, outline=INK, width=5)
    # headband tails flying right
    d.polygon([(cx + 182, cy - 100), (cx + 254, cy - 128), (cx + 238, cy - 80),
               (cx + 186, cy - 70)], fill=(252, 250, 242), outline=INK, width=6)
    d.polygon([(cx + 184, cy - 70), (cx + 246, cy - 56), (cx + 222, cy - 16),
               (cx + 186, cy - 40)], fill=(252, 250, 242), outline=INK, width=6)
    # focused brows + eyes looking down at the work
    d.line([(cx - 118, cy - 6), (cx - 44, cy + 14)], fill=INK, width=13)
    d.line([(cx + 118, cy - 6), (cx + 44, cy + 14)], fill=INK, width=13)
    for ex in (cx - 80, cx + 80):
        d.ellipse([ex - 30, cy + 18, ex + 30, cy + 84], fill=(255, 255, 255), outline=INK, width=6)
        d.ellipse([ex - 15, cy + 42, ex + 15, cy + 78], fill=INK)
        d.ellipse([ex - 6, cy + 46, ex + 6, cy + 58], fill=(255, 255, 255))
    # determined little mouth
    d.arc([cx - 34, cy + 92, cx + 34, cy + 140], 15, 165, fill=INK, width=9)
    # blush
    for bx in (cx - 138, cx + 138):
        d.ellipse([bx - 34, cy + 66, bx + 34, cy + 102], fill=(246, 150, 128))
    # sweat drops flying off
    for sx, sy in ((cx - 214, cy - 196), (cx - 246, cy - 96), (cx + 240, cy - 210)):
        d.polygon([(sx, sy - 26), (sx - 15, sy + 12), (sx + 15, sy + 12)],
                  fill=(150, 205, 240), outline=INK, width=4)
        d.ellipse([sx - 15, sy - 4, sx + 15, sy + 22], fill=(150, 205, 240), outline=INK, width=4)


def main():
    img = Image.new("RGBA", (W, H), (255, 240, 220, 255))
    background(img)
    lantern(img, 120, 452, 46)
    lantern(img, 904, 452, 46)
    d = ImageDraw.Draw(img)

    # ---- back arms (behind head / counter) ----
    # 1. stirring the big pot (far left)
    arm(d, (392, 560), (196, 500), (188, 622))
    # 2. lifting noodles (left-centre, high)
    arm(d, (380, 600), (196, 486), (252, 360))
    # 4. wiping sweat (upper left of head)
    arm(d, (372, 520), (196, 402), (348, 296))
    # 5. thumbs-up (upper right of head)
    arm(d, (652, 520), (790, 400), (742, 262))

    octopus_head(d)
    counter(d)

    # ---- props on the counter ----
    # big stock pot, far left
    d.rounded_rectangle([52, 646, 252, 768], radius=22, fill=(96, 104, 112), outline=INK, width=7)
    d.ellipse([52, 622, 252, 672], fill=(246, 196, 110), outline=INK, width=7)
    d.ellipse([76, 632, 228, 662], fill=(250, 214, 140))
    d.arc([86, 624, 218, 668], 190, 500, fill=(255, 236, 170), width=8)
    d.rounded_rectangle([30, 688, 62, 722], radius=10, outline=INK, width=7)
    d.rounded_rectangle([242, 688, 274, 722], radius=10, outline=INK, width=7)
    # spoon from arm 1 into the pot
    d.line([(188, 622), (214, 692)], fill=WOOD_D, width=16)
    d.ellipse([192, 678, 240, 716], fill=WOOD_L, outline=INK, width=5)
    d.ellipse([164, 598, 212, 646], fill=SKIN, outline=INK, width=6)  # arm 1 tip gripping spoon
    steam(d, 152, 618, scale=1.15)

    # noodle-lift bowl (arm 2) — chopsticks + hanging noodles
    bowl(d, 300, 716, r=78)
    for i in range(9):
        x = 232 + i * 8
        pts = [(x + math.sin(t * 6 + i) * 5, 364 + t * 296) for t in
               [j / 30 for j in range(31)]]
        d.line(pts, fill=(255, 232, 160), width=6)
    d.line([(298, 342), (188, 268)], fill=WOOD_D, width=11)   # chopstick A
    d.line([(312, 366), (212, 302)], fill=WOOD_D, width=11)   # chopstick B
    d.ellipse([246, 330, 294, 378], fill=SKIN, outline=INK, width=6)  # arm 2 tip on the sticks
    steam(d, 300, 668, scale=0.8)

    # finished bowls along the counter
    bowl(d, 512, 736, r=72, body=(52, 96, 140))
    steam(d, 512, 692, scale=0.75)
    bowl(d, 796, 724, r=66, body=(70, 140, 96))
    steam(d, 796, 684, scale=0.7)

    # ---- front arms (over the counter) ----
    # 3. pouring broth from a ladle into the centre bowl
    arm(d, (420, 680), (318, 812), (430, 692), w0=48, w1=26)
    d.line([(430, 692), (492, 640)], fill=WOOD_D, width=14)          # ladle handle
    d.pieslice([468, 604, 556, 680], 0, 180, fill=(205, 210, 215), outline=INK, width=6)
    d.ellipse([468, 604, 556, 636], fill=(246, 196, 110), outline=INK, width=5)
    for i in range(3):  # broth stream
        x = 534 + i * 6
        pts = [(x + math.sin(t * 4 + i) * 3, 632 + t * 76) for t in
               [j / 20 for j in range(21)]]
        d.line(pts, fill=(250, 205, 120), width=5)

    # 6. sprinkling spring onions over the right bowl
    arm(d, (640, 612), (786, 528), (796, 596), w0=48, w1=24)
    for gx, gy in ((762, 636), (788, 652), (812, 634), (836, 656), (776, 676),
                   (804, 688), (828, 678), (752, 664), (846, 640), (792, 622)):
        d.ellipse([gx - 7, gy - 5, gx + 7, gy + 5], outline=(70, 170, 85), width=4)

    # 7. holding out a finished bowl, front centre-right
    bowl(d, 668, 786, r=80, body=RED)
    steam(d, 668, 736, scale=0.85)
    arm(d, (596, 748), (612, 892), (716, 856), w0=50, w1=30)
    d.ellipse([692, 824, 740, 872], fill=SKIN, outline=INK, width=6)  # tip curling up the bowl

    # 8. ringing the bell
    arm(d, (648, 672), (852, 842), (930, 660), w0=44, w1=20)
    # service bell, far right
    d.ellipse([884, 734, 978, 758], fill=(70, 70, 78), outline=INK, width=5)
    dome = [(931 + 44 * math.cos(math.radians(a)), 740 + 58 * math.sin(math.radians(a)))
            for a in range(180, 361, 6)]
    d.polygon(dome, fill=(222, 226, 232), outline=INK, width=6)
    d.ellipse([921, 672, 941, 692], fill=RED, outline=INK, width=4)
    for ang in (-50, -25, 0, 25, 50):  # ringing arcs
        a = math.radians(ang - 90)
        x0, y0 = 931 + math.cos(a) * 56, 700 + math.sin(a) * 56
        x1, y1 = 931 + math.cos(a) * 72, 700 + math.sin(a) * 72
        d.line([(x0, y0), (x1, y1)], fill=GOLD, width=7)
    d.ellipse([908, 640, 954, 688], fill=SKIN, outline=INK, width=6)  # arm 8 tip on the button

    # ---- hand details for arms 4 & 5 (drawn last, on top) ----
    # towel in arm 4, pressed to the forehead
    d.polygon([(322, 246), (428, 268), (416, 352), (314, 332)],
              fill=(240, 248, 250), outline=INK, width=6)
    d.line([(328, 280), (420, 300)], fill=(150, 205, 240), width=9)
    d.line([(324, 310), (416, 328)], fill=(150, 205, 240), width=9)
    d.ellipse([322, 272, 372, 322], fill=SKIN, outline=INK, width=5)  # gripping tip
    # thumbs-up hand on arm 5
    d.ellipse([700, 196, 782, 278], fill=SKIN, outline=INK, width=6)  # fist
    d.rounded_rectangle([716, 118, 756, 214], radius=19, fill=SKIN, outline=INK, width=6)
    for fx in (724, 744, 764):  # curled fingers
        d.arc([fx - 14, 214, fx + 14, 256], 0, 180, fill=SKIN_D, width=5)

    # warm vignette glow
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-260, -320, W + 260, 760], fill=(255, 196, 110, 44))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))

    out_dir = "/output" if os.access("/output", os.W_OK) or not os.path.exists("/output") \
        else os.path.join(os.getcwd(), "output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        img.convert("RGB").save(path)
    except OSError:
        out_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        img.convert("RGB").save(path)
    print(path)


if __name__ == "__main__":
    main()
