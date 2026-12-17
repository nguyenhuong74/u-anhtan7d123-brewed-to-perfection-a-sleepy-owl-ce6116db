#!/usr/bin/env python3
"""Brewed to Perfection: a sleepy owl barista's first crooked-heart latte.

Draws one 1024x1024 storybook picture entirely with PIL primitives:
a tiny ruffled owl in a cafe apron, one eye shut, pouring steamed milk
into a big ceramic mug whose foam heart came out hilariously lopsided.
Rendered at 2x and downscaled for soft edges.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersampling factor
W = H = 1024


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def blob(cx, cy, rx, ry, wobble=0.0, phase=0.0, n=90):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + wobble * math.sin(3 * a + phase) + 0.4 * wobble * math.sin(7 * a + phase * 2)
        out.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    return out


def rot(seq, cx, cy, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa,
             cy + (x - cx) * sa + (y - cy) * ca) for x, y in seq]


# palette
INK = (74, 47, 35)
CREAM = (255, 244, 222)
WALL_TOP = (253, 231, 199)
WALL_BOT = (247, 205, 164)
WOOD = (166, 106, 66)
WOOD_D = (132, 79, 47)
OWL = (146, 96, 62)
OWL_D = (112, 69, 43)
OWL_L = (184, 132, 90)
BELLY = (250, 231, 199)
FACE = (252, 238, 210)
APRON = (122, 155, 124)
APRON_D = (94, 126, 99)
TERRA = (205, 106, 74)
TERRA_D = (172, 80, 54)
LATTE = (176, 118, 74)
LATTE_D = (146, 90, 52)
FOAM = (255, 250, 238)
STEEL = (196, 205, 212)
STEEL_D = (146, 158, 168)
PINK = (244, 160, 140)
SUN = (255, 205, 110)


def main():
    img = Image.new("RGB", (W * S, H * S), WALL_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- warm cafe wall, vertical gradient ----
    for y in range(H):
        t = y / H
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t) for i in range(3))
        d.line([(0, sc(y)), (sc(W), sc(y))], fill=c, width=S)

    # ---- arched morning window, upper left ----
    d.rounded_rectangle(box(56, 64, 372, 470), radius=sc(150),
                        fill=(255, 238, 196), outline=(150, 100, 66), width=sc(10))
    # sun + soft hills inside window
    win = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    wd = ImageDraw.Draw(win)
    wd.ellipse(box(110, 110, 250, 250), fill=SUN + (255,))
    wd.ellipse(box(96, 96, 264, 264), outline=(255, 220, 150, 160), width=sc(16))
    wd.polygon(pts(bez((56, 400), (170, 320), (260, 430), (372, 370)) +
                   [(372, 470), (56, 470)]), fill=(190, 205, 150, 255))
    mask = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box(56, 64, 372, 470), radius=sc(150), fill=255)
    img.paste(Image.alpha_composite(img.convert("RGBA"), win).convert("RGB"), (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.line(pts([(214, 70), (214, 464)]), fill=(150, 100, 66), width=sc(8))
    d.line(pts([(62, 282), (366, 282)]), fill=(150, 100, 66), width=sc(8))
    d.rounded_rectangle(box(56, 64, 372, 470), radius=sc(150),
                        outline=(150, 100, 66), width=sc(10))
    # sunbeams
    for i, (x0, y0, x1, y1) in enumerate([(250, 180, 760, 560), (300, 300, 860, 700),
                                          (180, 120, 560, 430)]):
        d.polygon(pts([(x0, y0), (x0 + 70, y0 + 30), (x1, y1), (x1 - 90, y1 - 40)]),
                  fill=(255, 224, 160, 42))

    # ---- shelf with sleepy mugs & jars, upper right (kept soft/simple) ----
    d.rounded_rectangle(box(640, 196, 972, 216), radius=sc(8), fill=WOOD)
    d.rounded_rectangle(box(640, 196, 972, 206), radius=sc(5), fill=(190, 132, 88))
    shelf_items = [(676, TERRA), (756, (122, 155, 124)), (836, (222, 170, 92))]
    for x, col in shelf_items:
        d.rounded_rectangle(box(x, 138, x + 56, 196), radius=sc(10), fill=col)
        d.arc(box(x + 40, 148, x + 78, 188), start=-70, end=80, fill=col, width=sc(9))
        d.ellipse(box(x + 4, 132, x + 52, 148), fill=LATTE_D)
    # jar of beans
    d.rounded_rectangle(box(912, 112, 966, 196), radius=sc(12), fill=(235, 220, 195))
    d.rounded_rectangle(box(908, 100, 970, 120), radius=sc(8), fill=WOOD_D)
    for bx, by in [(928, 150), (948, 168), (930, 180), (950, 140)]:
        d.ellipse(box(bx - 8, by - 6, bx + 8, by + 6), fill=(96, 58, 36))
    # hanging plant
    d.line(pts([(880, 0), (880, 66)]), fill=WOOD_D, width=sc(5))
    d.polygon(pts([(842, 66), (918, 66), (900, 118), (860, 118)]), fill=TERRA)
    for a in range(7):
        ang = math.radians(200 + a * 24)
        ex, ey = 880 + 62 * math.cos(ang), 74 - 46 * math.sin(ang) * -1
        leaf = blob(880 + 52 * math.cos(ang), 58 + 30 * math.sin(ang) * -0.4 - a * 2,
                    26, 13)
        d.polygon(pts(rot(leaf, leaf[0][0], leaf[0][1], a * 18 - 50)),
                  fill=(110, 152, 104))
    # bunting across the top
    rope = bez((400, 40), (600, 108), (820, 108), (1010, 30), 60)
    d.line(pts(rope), fill=(150, 100, 66), width=sc(4))
    flag_cols = [TERRA, (222, 170, 92), APRON, (222, 140, 140), (140, 170, 200)]
    for i in range(9):
        t = 0.06 + i * 0.11
        idx = int(t * (len(rope) - 1))
        x, y = rope[idx]
        d.polygon(pts([(x - 24, y), (x + 24, y + 2), (x, y + 52)]),
                  fill=flag_cols[i % len(flag_cols)])

    # ---- wooden counter ----
    d.rectangle(box(0, 756, 1024, 1024), fill=WOOD)
    d.rectangle(box(0, 756, 1024, 792), fill=(192, 134, 90))
    for y in (846, 922, 986):
        d.line(pts([(0, y), (1024, y + 6)]), fill=WOOD_D, width=sc(4))
    for x, y in [(120, 880), (420, 950), (880, 900), (660, 1000)]:
        d.arc(box(x - 34, y - 12, x + 34, y + 12), 0, 180, fill=WOOD_D, width=sc(3))

    # soft shadows on counter
    sh = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse(box(210, 760, 560, 830), fill=(90, 50, 30, 90))
    sd.ellipse(box(560, 880, 990, 985), fill=(90, 50, 30, 110))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
              sh.filter(ImageFilter.GaussianBlur(sc(14)))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # little step stool the tiny owl stands on
    d.rounded_rectangle(box(268, 724, 512, 762), radius=sc(12), fill=(120, 76, 48))
    d.rectangle(box(292, 762, 322, 812), fill=(102, 62, 38))
    d.rectangle(box(458, 762, 488, 812), fill=(102, 62, 38))

    # ============================================================ OWL
    cx, cy = 392, 512  # body centre
    # tail feathers peeking left
    for i, dy in enumerate((-6, 34, 74)):
        d.polygon(pts(rot(blob(238, 620 + dy, 74, 30), 238, 620 + dy, 24 + i * 10)),
                  fill=OWL_D)
    # body: round and slightly ruffled
    body = blob(cx, cy + 60, 178, 196, wobble=0.022, phase=1.2)
    d.polygon(pts(body), fill=OWL)
    d.line(pts(body + [body[0]]), fill=INK, width=sc(6), joint="curve")
    # belly
    belly = blob(cx, cy + 128, 118, 122, wobble=0.015, phase=0.4)
    d.polygon(pts(belly), fill=BELLY)
    # belly scallops
    for row, yy in enumerate((640, 682, 724)):
        for xx in (330, 392, 454):
            if row == 1 and xx == 392:
                continue
            d.arc(box(xx - 26, yy - 16, xx + 26, yy + 20), 15, 165,
                  fill=(222, 192, 150), width=sc(4))
    # wing resting at side (left), droopy with sleep
    wing_l = rot(blob(248, 590, 52, 118), 248, 590, 18)
    d.polygon(pts(wing_l), fill=OWL_D)
    d.line(pts(wing_l + [wing_l[0]]), fill=INK, width=sc(5), joint="curve")
    for i in range(3):
        d.arc(box(222, 560 + i * 44, 282, 620 + i * 44), 300, 120,
              fill=(86, 52, 32), width=sc(4))

    # feet on the stool
    for fx in (330, 440):
        for toe in (-26, 0, 26):
            d.line(pts([(fx, 742), (fx + toe, 762)]), fill=(232, 160, 74),
                   width=sc(11))
            d.ellipse(box(fx + toe - 8, 754, fx + toe + 8, 770), fill=(232, 160, 74))

    # ---- apron over belly ----
    apron = [(318, 540), (470, 540), (512, 756), (276, 756)]
    d.polygon(pts(apron), fill=APRON)
    d.line(pts(apron + [apron[0]]), fill=INK, width=sc(5), joint="curve")
    # neck strap + waist ties
    d.line(pts(bez((330, 545), (352, 452), (436, 452), (458, 545))), fill=APRON_D,
           width=sc(16))
    d.line(pts([(506, 610), (548, 584)]), fill=APRON_D, width=sc(13))
    # apron stripes + pocket with a tiny crooked heart patch
    for xx in (330, 392, 454):
        d.line(pts([(xx - 14, 548), (xx - 26, 750)]), fill=(140, 175, 144), width=sc(7))
    d.rounded_rectangle(box(344, 648, 446, 736), radius=sc(14), fill=APRON_D,
                        outline=CREAM, width=sc(4))
    d.line(pts([(344, 648), (446, 648)]), fill=CREAM, width=sc(4))
    # spoon poking from pocket
    d.line(pts([(420, 652), (446, 596)]), fill=STEEL_D, width=sc(9))
    d.ellipse(box(432, 566, 464, 604), fill=STEEL, outline=STEEL_D, width=sc(3))

    # ---- head ----
    hx, hy = 392, 386
    head = blob(hx, hy, 168, 152, wobble=0.02, phase=2.6)
    d.polygon(pts(head), fill=OWL)
    d.line(pts(head + [head[0]]), fill=INK, width=sc(6), joint="curve")
    # ruffled ear tufts, sticking out at sleepy angles
    for sgn, tilt in ((-1, -38), (1, 30)):
        for i in range(3):
            bx = hx + sgn * (104 + i * 20)
            by = hy - 118 + i * 16
            tuft = [(bx, by), (bx + sgn * (46 - i * 8), by - 44 + i * 18),
                    (bx + sgn * 26, by + 14)]
            d.polygon(pts(tuft), fill=OWL_D)
            d.line(pts(tuft + [tuft[0]]), fill=INK, width=sc(4), joint="curve")
    # stray ruffled feathers on top
    for (x0, y0, x1, y1, x2, y2) in [(352, 252, 340, 206, 376, 232),
                                     (404, 244, 416, 196, 438, 230),
                                     (300, 276, 262, 244, 300, 300)]:
        d.line(pts(bez((x0, y0), (x1, y1), (x2, y2), (x2, y2))), fill=OWL_D,
               width=sc(9))
    # heart-shaped face disc (two lobes)
    for sgn in (-1, 1):
        lobe = blob(hx + sgn * 66, hy - 6, 86, 96, wobble=0.012, phase=sgn)
        d.polygon(pts(lobe), fill=FACE)
    d.polygon(pts([(hx - 120, hy + 40), (hx + 120, hy + 40), (hx, hy + 138)]),
              fill=FACE)
    # brow feathers, heavy with sleep
    d.line(pts(bez((hx - 128, hy - 84), (hx - 80, hy - 112), (hx - 34, hy - 96),
                   (hx - 14, hy - 74))), fill=OWL_D, width=sc(13))
    d.line(pts(bez((hx + 14, hy - 70), (hx + 52, hy - 100), (hx + 104, hy - 104),
                   (hx + 130, hy - 78))), fill=OWL_D, width=sc(13))

    # LEFT eye: fully shut, a happy sleepy curve with lashes
    d.arc(box(hx - 118, hy - 52, hx - 30, hy + 30), start=15, end=165,
          fill=INK, width=sc(11))
    for lx, ly, dx, dy in [(-112, -8, -14, 14), (-74, 8, -4, 18), (-38, -8, 10, 14)]:
        d.line(pts([(hx + lx, hy + ly), (hx + lx + dx, hy + ly + dy)]),
               fill=INK, width=sc(7))
    # RIGHT eye: half-shut, heavy lid, pupil glancing down at the mug
    ex, ey = hx + 74, hy - 8
    d.ellipse(box(ex - 46, ey - 48, ex + 46, ey + 48), fill=(255, 255, 255),
              outline=INK, width=sc(5))
    d.ellipse(box(ex + 2, ey - 6, ex + 42, ey + 40), fill=(52, 34, 26))
    d.ellipse(box(ex + 22, ey + 2, ex + 36, ey + 18), fill=(255, 255, 255))
    # drooping eyelid covering the top half
    arc_top = [(ex + 46 * math.cos(math.radians(a)),
                ey + 48 * math.sin(math.radians(a))) for a in range(180, 361, 6)]
    lid = arc_top + bez((ex + 46, ey), (ex + 16, ey - 30), (ex - 20, ey - 26),
                        (ex - 46, ey))
    # clip lid to eye by drawing face-coloured shape then re-outline top
    d.polygon(pts(lid), fill=(232, 196, 156))
    d.line(pts(bez((ex - 46, ey), (ex - 20, ey - 26), (ex + 16, ey - 30),
                   (ex + 46, ey))), fill=INK, width=sc(9))
    d.arc(box(ex - 46, ey - 48, ex + 46, ey + 48), start=180, end=360,
          fill=INK, width=sc(5))
    # sleepy bags under eyes
    d.arc(box(hx - 106, hy + 6, hx - 42, hy + 44), 20, 160,
          fill=(216, 178, 140), width=sc(5))
    d.arc(box(ex - 34, ey + 26, ex + 40, ey + 62), 20, 160,
          fill=(216, 178, 140), width=sc(5))
    # blush + tiny beak, slightly open in concentration
    for sgn in (-1, 1):
        d.ellipse(box(hx + sgn * 118 - 34, hy + 34, hx + sgn * 118 + 34, hy + 72),
                  fill=PINK + (170,))
    d.polygon(pts([(hx - 24, hy + 42), (hx + 24, hy + 42), (hx + 4, hy + 82)]),
              fill=(240, 166, 76))
    d.line(pts([(hx - 24, hy + 42), (hx + 24, hy + 42), (hx + 4, hy + 82),
                (hx - 24, hy + 42)]), fill=INK, width=sc(4), joint="curve")
    d.ellipse(box(hx - 4, hy + 74, hx + 14, hy + 92), fill=(150, 70, 60))

    # Zzz drifting up from the shut-eye side (hand-drawn Z strokes)
    def zed(x, y, s, col, wdt):
        d.line(pts([(x, y), (x + s, y), (x, y + s), (x + s, y + s)]),
               fill=col, width=sc(wdt), joint="curve")
    zed(196, 300, 34, (120, 96, 140), 9)
    zed(158, 236, 48, (120, 96, 140), 11)
    zed(104, 152, 66, (120, 96, 140), 14)

    # ============================================================ MUG
    # big ceramic mug, foreground right; top surface wide so the
    # crooked heart reads at a glance
    mx, my = 736, 806          # centre of latte surface
    mrx, mry = 196, 74         # latte ellipse radii
    # saucer
    d.ellipse(box(mx - 238, 936, mx + 238, 1010), fill=(250, 240, 222),
              outline=INK, width=sc(5))
    d.ellipse(box(mx - 170, 950, mx + 170, 996), outline=(222, 198, 168), width=sc(4))
    # handle (behind body, right side)
    d.arc(box(mx + 118, 812, mx + 264, 962), start=-78, end=86,
          fill=TERRA_D, width=sc(34))
    d.arc(box(mx + 118, 812, mx + 264, 962), start=-78, end=86,
          fill=TERRA, width=sc(24))
    # mug body: gently tapered, rounded bottom
    body_pts = (bez((mx - mrx - 14, my), (mx - mrx - 6, 930), (mx - 130, 978),
                    (mx - 60, 982)) +
                bez((mx - 60, 982), (mx + 40, 990), (mx + 140, 976), (mx + 168, 930)) +
                bez((mx + 168, 930), (mx + mrx + 8, 880), (mx + mrx + 14, my + 6),
                    (mx + mrx + 14, my)))
    d.polygon(pts(body_pts), fill=TERRA)
    d.line(pts(body_pts), fill=INK, width=sc(6), joint="curve")
    # cream band + dots on the mug
    band = bez((mx - 196, 884), (mx - 60, 916), (mx + 90, 916), (mx + 192, 880))
    d.line(pts(band), fill=CREAM, width=sc(20))
    for dx in (-120, -40, 44, 122):
        d.ellipse(box(mx + dx - 11, 928, mx + dx + 11, 950), fill=CREAM)
    # rim + latte surface
    d.ellipse(box(mx - mrx - 16, my - mry - 14, mx + mrx + 16, my + mry + 14),
              fill=(252, 242, 226), outline=INK, width=sc(6))
    d.ellipse(box(mx - mrx, my - mry, mx + mrx, my + mry), fill=LATTE)
    d.ellipse(box(mx - mrx + 16, my - mry + 10, mx + mrx - 16, my + mry - 10),
              outline=LATTE_D, width=sc(5))
    # crema swirls
    for (sx, sy, sr) in [(-128, -26, 40), (132, 30, 34), (-96, 40, 28)]:
        d.arc(box(mx + sx - sr, my + sy - sr * 0.42, mx + sx + sr, my + sy + sr * 0.42),
              200, 520, fill=(206, 152, 102), width=sc(7))

    # ---- THE crooked heart: one huge lobe, one tiny lobe, bent tip ----
    # body first: from the big lobe's left edge sweeping down to a tip
    # that bends away, back up to the little lobe, with a clear top notch
    heart_body = (
        bez((mx - 122, my - 22), (mx - 118, my + 26), (mx - 84, my + 52),
            (mx - 40, my + 60))
        + bez((mx - 40, my + 60), (mx + 6, my + 44), (mx + 62, my + 30),
              (mx + 88, my + 2))
        + bez((mx + 88, my + 2), (mx + 60, my - 16), (mx + 26, my - 10),
              (mx + 4, my - 26))
        + bez((mx + 4, my - 26), (mx - 30, my - 44), (mx - 84, my - 48),
              (mx - 122, my - 22)))
    d.polygon(pts(heart_body), fill=FOAM)
    # huge left lobe vs shrivelled right lobe, sitting at different heights
    d.ellipse(box(mx - 128, my - 62, mx - 6, my - 2), fill=FOAM)
    d.ellipse(box(mx + 22, my - 40, mx + 92, my + 2), fill=FOAM)
    # notch shadow so the two lobes read as a heart, not a cloud
    d.polygon(pts([(mx - 2, my - 44), (mx + 26, my - 34), (mx + 4, my - 18)]),
              fill=LATTE)
    # a stray foam drip escaping the tiny lobe + foam dots
    d.ellipse(box(mx + 96, my - 30, mx + 140, my - 8), fill=FOAM)
    d.ellipse(box(mx + 138, my - 20, mx + 158, my - 4), fill=FOAM)
    for dx, dy, r in [(-152, 22, 9), (146, 40, 8), (-96, -56, 7)]:
        d.ellipse(box(mx + dx - r, my + dy - r * 0.6, mx + dx + r, my + dy + r * 0.6),
                  fill=FOAM)

    # steam curls rising off the latte
    for sx, ph in [(mx - 110, 0.0), (mx + 30, 1.6), (mx + 140, 3.1)]:
        curl = [(sx + 20 * math.sin(ph + k * 0.55), my - 96 - k * 17)
                for k in range(9)]
        d.line(pts([(x + 4, y + 3) for x, y in curl]), fill=(214, 178, 148, 160),
               width=sc(11), joint="curve")
        d.line(pts(curl), fill=(255, 255, 255, 215), width=sc(9), joint="curve")

    # ============================================================ POUR
    # right wing reaching out, holding the pitcher with great care
    wing_r = rot(blob(566, 596, 118, 46), 566, 596, -24)
    d.polygon(pts(wing_r), fill=OWL_D)
    d.line(pts(wing_r + [wing_r[0]]), fill=INK, width=sc(5), joint="curve")
    for i in range(3):
        d.arc(box(500 + i * 42, 556 - i * 16, 580 + i * 42, 624 - i * 16),
              290, 110, fill=(86, 52, 32), width=sc(4))

    # steel milk pitcher, tilted toward the mug; spout at ~(668, 560)
    pitcher = [(588, 512), (700, 540), (690, 668), (612, 676), (578, 588)]
    d.polygon(pts(pitcher), fill=STEEL)
    d.line(pts(pitcher + [pitcher[0]]), fill=INK, width=sc(5), joint="curve")
    # pitcher mouth (milk inside) + spout lip
    d.polygon(pts([(588, 512), (700, 540), (678, 566), (596, 542)]), fill=FOAM)
    d.line(pts([(588, 512), (700, 540), (678, 566), (596, 542), (588, 512)]),
           fill=STEEL_D, width=sc(4), joint="curve")
    d.polygon(pts([(700, 540), (726, 566), (690, 574)]), fill=STEEL_D)
    # handle gripped by wing tips
    d.arc(box(536, 520, 640, 644), start=96, end=292, fill=STEEL_D, width=sc(15))
    # shine
    d.line(pts(bez((612, 566), (620, 612), (626, 640), (632, 662))),
           fill=(240, 246, 250), width=sc(11))
    # wing-tip feathers clutching the handle
    for i, (fx, fy) in enumerate([(566, 560), (556, 592), (562, 624)]):
        d.polygon(pts(rot(blob(fx, fy, 34, 15), fx, fy, 30 + i * 18)), fill=OWL_D)

    # the milk stream: thin, wobbly, landing just off-centre (hence the heart)
    stream_l = bez((714, 568), (726, 648), (716, 716), (724, 772), 40)
    stream_r = bez((736, 772), (730, 700), (740, 630), (728, 570), 40)
    d.polygon(pts(stream_l + stream_r), fill=FOAM)
    d.ellipse(box(700, 760, 762, 790), fill=FOAM)  # splash where it lands
    for dx, dy in [(-16, -14), (34, -20), (8, -30)]:
        d.ellipse(box(724 + dx - 6, 766 + dy - 6, 724 + dx + 6, 766 + dy + 6),
                  fill=FOAM)
    # one rebellious drip falling wide of the mug
    d.ellipse(box(676, 700, 694, 730), fill=FOAM)
    d.polygon(pts([(678, 706), (692, 706), (685, 688)]), fill=FOAM)

    # scattered coffee beans + a croissant plate, front left of counter
    for bx, by, ang in [(150, 900, 20), (196, 936, -30), (120, 952, 55),
                        (512, 946, 10), (556, 978, -45)]:
        bean = rot(blob(bx, by, 22, 15), bx, by, ang)
        d.polygon(pts(bean), fill=(96, 58, 36))
        d.line(pts(rot([(bx - 18, by), (bx, by - 5), (bx + 18, by)], bx, by, ang)),
               fill=(64, 36, 22), width=sc(4))
    d.ellipse(box(238, 908, 470, 978), fill=(250, 240, 222), outline=INK, width=sc(5))
    crois = rot(blob(354, 924, 96, 40, wobble=0.05, phase=0.8), 354, 924, -6)
    d.polygon(pts(crois), fill=(222, 160, 92))
    d.line(pts(crois + [crois[0]]), fill=INK, width=sc(4), joint="curve")
    for dx in (-56, -18, 22, 58):
        d.arc(box(354 + dx - 24, 892, 354 + dx + 24, 952), 250, 80,
              fill=(184, 118, 62), width=sc(6))

    # gentle vignette to keep focus centre
    vig = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(vig).ellipse(box(-260, -260, 1284, 1284), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(sc(120)))
    dark = Image.new("RGB", (W * S, H * S), (120, 72, 44))
    img = Image.composite(img, Image.blend(img, dark, 0.35), vig)

    img = img.resize((W, H), Image.LANCZOS)
    out = "/output/entry.png"
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        img.save(out, "PNG", optimize=True)
    except OSError:
        img.save("./entry.png", "PNG", optimize=True)


if __name__ == "__main__":
    main()
