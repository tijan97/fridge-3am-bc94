"""Draw 'The Fridge at 3 A.M.' — the pickles' secret poker game.

Pre-renders entry.png (1024x1024). main.py ships the finished PNG to
/output/entry.png with the standard library only, so the grader never
needs Pillow. Run this script locally to regenerate the artwork.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
random.seed(300)  # 3:00 a.m., of course


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, top, bottom):
    img = Image.new("RGB", size)
    d = ImageDraw.Draw(img)
    for y in range(size[1]):
        d.line([(0, y), (size[0], y)], fill=lerp(top, bottom, y / size[1]))
    return img


def overlay(base, draw_fn):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    base.alpha_composite(layer)


def heart(d, cx, cy, s, colour):
    d.ellipse([cx - s, cy - s * 0.75, cx, cy + s * 0.25], fill=colour)
    d.ellipse([cx, cy - s * 0.75, cx + s, cy + s * 0.25], fill=colour)
    d.polygon([(cx - s * 0.92, cy - s * 0.05), (cx + s * 0.92, cy - s * 0.05),
               (cx, cy + s)], fill=colour)


def spade(d, cx, cy, s, colour):
    d.ellipse([cx - s, cy - s * 0.2, cx, cy + s * 0.8], fill=colour)
    d.ellipse([cx, cy - s * 0.2, cx + s, cy + s * 0.8], fill=colour)
    d.polygon([(cx - s * 0.92, cy + s * 0.1), (cx + s * 0.92, cy + s * 0.1),
               (cx, cy - s)], fill=colour)
    d.polygon([(cx - s * 0.18, cy + s * 0.55), (cx + s * 0.18, cy + s * 0.55),
               (cx + s * 0.42, cy + s * 1.05), (cx - s * 0.42, cy + s * 1.05)],
              fill=colour)


def diamond(d, cx, cy, s, colour):
    d.polygon([(cx, cy - s), (cx + s * 0.7, cy), (cx, cy + s),
               (cx - s * 0.7, cy)], fill=colour)


def club(d, cx, cy, s, colour):
    for dx, dy in [(0, -0.55), (-0.55, 0.15), (0.55, 0.15)]:
        r = s * 0.58
        d.ellipse([cx + dx * s - r, cy + dy * s - r,
                    cx + dx * s + r, cy + dy * s + r], fill=colour)
    d.polygon([(cx - s * 0.16, cy + s * 0.3), (cx + s * 0.16, cy + s * 0.3),
               (cx + s * 0.42, cy + s * 1.05), (cx - s * 0.42, cy + s * 1.05)],
              fill=colour)


PIPS = {"heart": (heart, (214, 40, 57)), "spade": (spade, (35, 42, 66)),
        "diamond": (diamond, (214, 40, 57)), "club": (club, (35, 42, 66))}


def card(w, h, suit, face_down=False):
    img = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, w + 4, h + 4], radius=14,
                        fill=(250, 248, 240, 255), outline=(180, 175, 160, 255),
                        width=3)
    if face_down:
        d.rounded_rectangle([16, 16, w - 8, h - 8], radius=10,
                            fill=(178, 34, 52, 255))
        for yy in range(34, h - 18, 30):
            for xx in range(34, w - 18, 30):
                diamond(d, xx, yy, 8, (240, 210, 190, 255))
    else:
        fn, colour = PIPS[suit]
        fn(d, w // 2 + 4, h // 2 + 2, min(w, h) * 0.30, colour + (255,))
        fn(d, 26, 30, 13, colour + (255,))
        fn(d, w - 18, h - 22, 13, colour + (255,))
    return img


def paste_rot(base, img, cx, cy, angle):
    rot = img.rotate(angle, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(rot, (int(cx - rot.width / 2), int(cy - rot.height / 2)))


def pickle(w, h, mood, accessory=None):
    """One poker-faced pickle on its own transparent layer."""
    pad = 70
    img = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = pad, pad, pad + w, pad + h
    # soft shadow body, then the pickle itself
    d.rounded_rectangle([x0 + 8, y0 + 14, x1 + 8, y1 + 14], radius=w // 2,
                        fill=(0, 0, 0, 70))
    d.rounded_rectangle([x0, y0, x1, y1], radius=w // 2, fill=(74, 148, 52, 255))
    d.rounded_rectangle([x0 + 14, y0 + 16, x0 + w * 0.52, y1 - 30],
                        radius=w // 3, fill=(104, 183, 70, 255))
    d.rounded_rectangle([x0 + 26, y0 + 40, x0 + w * 0.40, y1 - 90],
                        radius=w // 4, fill=(140, 210, 96, 200))
    # bumps: sparse and pale, texture rather than warts
    for _ in range(20):
        bx = random.uniform(x0 + 26, x1 - 26)
        by = random.uniform(y0 + 36, y1 - 36)
        r = random.uniform(3.5, 6.5)
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=(62, 130, 46, 110))
        d.ellipse([bx - r * 0.5, by - r * 0.7, bx + r * 0.2, by],
                  fill=(186, 232, 146, 150))
    cx = pad + w / 2
    eye_y = y0 + h * 0.34
    if mood == "smug":  # half-lidded, looking sideways at the pot
        for sgn in (-1, 1):
            ex = cx + sgn * w * 0.20
            d.pieslice([ex - 27, eye_y - 27, ex + 27, eye_y + 27], 0, 180,
                       fill=(255, 255, 250, 255))
            d.ellipse([ex - 2, eye_y - 4, ex + 20, eye_y + 18],
                      fill=(28, 32, 40, 255))
            d.line([(ex - 28, eye_y), (ex + 28, eye_y)],
                   fill=(44, 96, 34, 255), width=7)
            d.arc([ex - 30, eye_y - 34, ex + 30, eye_y + 6], 195, 345,
                  fill=(44, 96, 34, 255), width=6)
        d.arc([cx - 42, eye_y + 44, cx + 58, eye_y + 118], 15, 120,
              fill=(38, 74, 28, 255), width=9)  # crooked grin
    elif mood == "nervous":  # wide eyes, gritted teeth
        for sgn in (-1, 1):
            ex = cx + sgn * w * 0.20
            d.ellipse([ex - 28, eye_y - 32, ex + 28, eye_y + 32],
                      fill=(255, 255, 250, 255))
            d.ellipse([ex - 11, eye_y - 8, ex + 11, eye_y + 16],
                      fill=(28, 32, 40, 255))
            d.ellipse([ex - 5, eye_y - 4, ex + 3, eye_y + 4],
                      fill=(255, 255, 255, 255))
            d.line([(ex - 26, eye_y - 52), (ex + 24, eye_y - 40)],
                   fill=(44, 96, 34, 255), width=8)
        d.rounded_rectangle([cx - 44, eye_y + 58, cx + 44, eye_y + 96],
                            radius=12, fill=(255, 252, 244, 255),
                            outline=(38, 74, 28, 255), width=5)
        for tx in range(-22, 44, 22):
            d.line([(cx + tx, eye_y + 60), (cx + tx, eye_y + 94)],
                   fill=(190, 185, 170, 255), width=4)
    else:  # panic: raised brows, open mouth
        for sgn in (-1, 1):
            ex = cx + sgn * w * 0.20
            d.ellipse([ex - 27, eye_y - 34, ex + 27, eye_y + 30],
                      fill=(255, 255, 250, 255))
            d.ellipse([ex - 12, eye_y - 20, ex + 12, eye_y + 6],
                      fill=(28, 32, 40, 255))
            d.arc([ex - 30, eye_y - 78, ex + 30, eye_y - 34], 200, 340,
                  fill=(44, 96, 34, 255), width=8)
        d.ellipse([cx - 30, eye_y + 56, cx + 30, eye_y + 122],
                  fill=(96, 32, 40, 255))
        d.ellipse([cx - 18, eye_y + 92, cx + 18, eye_y + 120],
                  fill=(214, 96, 110, 255))
    # rosy cheeks
    for sgn in (-1, 1):
        chx = cx + sgn * w * 0.34
        d.ellipse([chx - 24, eye_y + 40, chx + 24, eye_y + 72],
                  fill=(240, 140, 110, 110))
    if accessory == "visor":
        d.pieslice([cx - w * 0.46, y0 - 26, cx + w * 0.46, y0 + 96],
                   180, 360, fill=(200, 44, 58, 255))
        d.ellipse([cx - w * 0.62, y0 + 8, cx + w * 0.62, y0 + 52],
                  fill=(168, 32, 46, 255))
    elif accessory == "headband":
        d.rectangle([x0 + 6, y0 + h * 0.13, x1 - 6, y0 + h * 0.13 + 34],
                    fill=(240, 176, 32, 255))
        d.polygon([(x1 - 10, y0 + h * 0.13 + 10), (x1 + 44, y0 + h * 0.13 - 16),
                   (x1 + 30, y0 + h * 0.13 + 40)], fill=(214, 150, 24, 255))
    elif accessory == "bow":
        for sgn in (-1, 1):
            d.polygon([(cx, y0 + 6), (cx + sgn * 56, y0 - 34),
                       (cx + sgn * 58, y0 + 34)], fill=(238, 110, 160, 255))
        d.ellipse([cx - 16, y0 - 12, cx + 16, y0 + 20], fill=(214, 76, 130, 255))
    return img


def arm(base, pts, width=26):
    d = ImageDraw.Draw(base)
    d.line(pts, fill=(62, 132, 46, 255), width=width, joint="curve")
    hx, hy = pts[-1]
    d.ellipse([hx - 20, hy - 20, hx + 20, hy + 20], fill=(84, 162, 58, 255))
    for ang in (-0.7, 0, 0.7):
        fx, fy = hx + 26 * math.cos(ang - 0.4), hy + 26 * math.sin(ang - 0.4)
        d.line([(hx, hy), (fx, fy)], fill=(84, 162, 58, 255), width=11)


def chip_stack(base, cx, cy, colours, n=5):
    d = ImageDraw.Draw(base)
    for i in range(n):
        yy = cy - i * 13
        d.ellipse([cx - 34, yy - 13, cx + 34, yy + 13], fill=colours[i % len(colours)])
        d.ellipse([cx - 34, yy - 13, cx + 34, yy + 13],
                  outline=(255, 255, 255, 160), width=3)
        d.ellipse([cx - 13, yy - 6, cx + 13, yy + 6],
                  fill=(255, 244, 214, 255))


def main():
    img = vgrad((W, H), (30, 58, 92), (10, 24, 42)).convert("RGBA")
    d = ImageDraw.Draw(img)

    # fridge cavity: pale inner walls, darker at the edges
    d.rounded_rectangle([26, 22, 998, 1002], radius=46,
                        outline=(168, 196, 214, 255), width=16)
    d.rounded_rectangle([48, 44, 976, 980], radius=36,
                        outline=(90, 130, 162, 255), width=5)
    # door bins on both sides, barely there
    for sx in (58, 900):
        for yy in (380, 560, 740):
            d.rounded_rectangle([sx, yy, sx + 66, yy + 130], radius=14,
                                fill=(120, 168, 200, 34),
                                outline=(170, 205, 228, 96), width=4)

    # bulb glow + light cone over the table
    def glow(dd):
        for r in range(330, 30, -18):
            a = int(10 + 60 * (1 - r / 330))
            dd.ellipse([512 - r, 118 - r, 512 + r, 118 + r],
                       fill=(255, 214, 130, a))
        dd.polygon([(452, 120), (572, 120), (880, 800), (144, 800)],
                   fill=(255, 206, 120, 34))
    overlay(img, glow)
    d = ImageDraw.Draw(img)
    d.polygon([(484, 52), (540, 52), (530, 100), (494, 100)],
              fill=(96, 112, 130, 255))
    d.ellipse([478, 88, 546, 160], fill=(255, 226, 150, 255))
    d.ellipse([496, 100, 530, 140], fill=(255, 250, 220, 255))

    # clock on the back wall: exactly 3:00
    cx, cy, r = 150, 152, 62
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 244, 246, 255),
              outline=(52, 74, 96, 255), width=9)
    for k in range(12):
        a = k * math.pi / 6
        d.line([(cx + (r - 16) * math.sin(a), cy - (r - 16) * math.cos(a)),
                (cx + (r - 7) * math.sin(a), cy - (r - 7) * math.cos(a))],
               fill=(52, 74, 96, 255), width=5)
    d.line([(cx, cy), (cx + 34, cy)], fill=(30, 40, 56, 255), width=10)
    d.line([(cx, cy), (cx, cy - 46)], fill=(30, 40, 56, 255), width=8)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(200, 44, 58, 255))

    # ---- top shelf ------------------------------------------------------
    d.rectangle([70, 300, 954, 316], fill=(190, 214, 230, 255))
    d.rectangle([70, 316, 954, 326], fill=(110, 150, 180, 255))
    # cake slice pretending it was never touched (one bite gone)
    d.ellipse([118, 282, 330, 308], fill=(226, 236, 242, 255))
    d.polygon([(150, 284), (300, 284), (300, 196)], fill=(246, 196, 210, 255))
    d.polygon([(150, 284), (300, 284), (300, 252), (196, 252)],
              fill=(255, 240, 226, 255))
    d.polygon([(196, 252), (300, 252), (300, 224), (240, 224)],
              fill=(240, 150, 180, 255))
    for bx, by in [(196, 238), (238, 222), (272, 208)]:
        d.ellipse([bx - 15, by - 15, bx + 15, by + 15], fill=(206, 36, 64, 255))
        d.ellipse([bx - 6, by - 9, bx + 2, by - 2], fill=(255, 190, 200, 255))
    d.ellipse([146, 246, 192, 290], fill=(13, 30, 52, 255))  # the bite
    # jam jars
    for jx, jc in [(392, (196, 44, 74)), (472, (240, 150, 40))]:
        d.rounded_rectangle([jx, 206, jx + 64, 300], radius=12,
                            fill=jc + (255,))
        d.rounded_rectangle([jx + 8, 216, jx + 26, 292], radius=8,
                            fill=(255, 255, 255, 90))
        d.rectangle([jx - 3, 188, jx + 67, 208], fill=(214, 220, 224, 255))
    # milk carton standing guard, arms crossed, deeply suspicious
    mx = 800
    d.polygon([(mx, 300), (mx, 196), (mx + 52, 150), (mx + 104, 196),
               (mx + 104, 300)], fill=(248, 250, 252, 255))
    d.polygon([(mx, 196), (mx + 52, 150), (mx + 104, 196)],
              fill=(66, 132, 196, 255))
    d.rectangle([mx, 252, mx + 104, 300], fill=(66, 132, 196, 255))
    d.ellipse([mx + 30, 208, mx + 46, 230], fill=(30, 40, 56, 255))
    d.ellipse([mx + 58, 208, mx + 74, 230], fill=(30, 40, 56, 255))
    d.line([(mx + 24, 202), (mx + 48, 212)], fill=(30, 40, 56, 255), width=6)
    d.line([(mx + 80, 202), (mx + 56, 212)], fill=(30, 40, 56, 255), width=6)
    d.line([(mx + 38, 244), (mx + 66, 244)], fill=(30, 40, 56, 255), width=6)
    d.line([(mx + 4, 266), (mx + 100, 286)], fill=(168, 192, 212, 255), width=16)
    d.line([(mx + 100, 266), (mx + 4, 286)], fill=(146, 172, 196, 255), width=16)

    # ---- the players ----------------------------------------------------
    # hidden ace behind the dealer's back, peeking out for the viewer
    paste_rot(img, card(104, 148, "heart"), 668, 560, -18)
    paste_rot(img, pickle(238, 330, "smug", "visor"), 512, 520, 0)
    paste_rot(img, pickle(216, 300, "nervous", "bow"), 232, 548, 5)
    paste_rot(img, pickle(216, 300, "panic", "headband"), 792, 548, -5)
    d = ImageDraw.Draw(img)
    # sweat flying off the panicking pickle
    for sx, sy, sr in [(672, 452, 13), (646, 500, 10), (900, 446, 12),
                       (928, 502, 10), (700, 404, 9)]:
        d.polygon([(sx, sy - sr * 1.7), (sx - sr, sy + sr * 0.6),
                   (sx + sr, sy + sr * 0.6)], fill=(150, 214, 250, 255))
        d.ellipse([sx - sr, sy - sr * 0.3, sx + sr, sy + sr * 1.1],
                  fill=(150, 214, 250, 255))

    # ---- the table: a cheese wheel with a green felt top ----------------
    d.polygon([(392, 742), (632, 742), (586, 884), (438, 884)],
              fill=(120, 76, 40, 255))                      # crate under it
    for yy in (782, 826):
        d.line([(420, yy), (604, yy)], fill=(92, 56, 28, 255), width=8)
    d.ellipse([150, 606, 874, 802], fill=(226, 164, 44, 255))   # cheese rim
    d.ellipse([150, 606, 874, 802], outline=(178, 118, 26, 255), width=8)
    for hx, hy, hr in [(238, 742, 26), (806, 724, 20), (700, 776, 15)]:
        d.ellipse([hx - hr, hy - hr * 0.55, hx + hr, hy + hr * 0.55],
                  fill=(196, 132, 32, 255))
    d.ellipse([186, 622, 838, 786], fill=(22, 112, 66, 255))    # felt
    d.ellipse([222, 640, 802, 768], outline=(255, 240, 200, 170), width=5)

    # community cards + the pot: one glorious cheese wedge
    paste_rot(img, card(88, 126, "spade"), 404, 700, -9)
    paste_rot(img, card(88, 126, "diamond"), 512, 690, 2)
    paste_rot(img, card(88, 126, "club"), 620, 700, 10)
    d = ImageDraw.Draw(img)
    d.polygon([(462, 776), (562, 776), (512, 706)], fill=(250, 196, 64, 255))
    d.polygon([(462, 776), (562, 776), (512, 740)], fill=(240, 172, 40, 255))
    for hx, hy, hr in [(500, 756, 11), (530, 764, 8)]:
        d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(214, 146, 30, 255))
    chip_stack(img, 252, 730, [(214, 40, 57, 255), (248, 248, 244, 255)], 6)
    chip_stack(img, 776, 726, [(52, 110, 200, 255), (248, 248, 244, 255)], 5)
    chip_stack(img, 452, 790, [(240, 176, 32, 255), (74, 148, 52, 255)], 3)
    chip_stack(img, 580, 790, [(214, 40, 57, 255), (52, 110, 200, 255)], 3)
    # scattered peas, the small change
    d = ImageDraw.Draw(img)
    for px, py in [(338, 776), (368, 788), (664, 782), (640, 764), (452, 796)]:
        d.ellipse([px - 13, py - 13, px + 13, py + 13], fill=(96, 196, 84, 255))
        d.ellipse([px - 6, py - 8, px + 2, py], fill=(190, 240, 170, 255))

    # one arm only: the panicking pickle shoving its chips all-in
    arm(img, [(712, 648), (752, 688), (772, 712)], width=30)
    # left pickle's two cards, held close
    paste_rot(img, card(84, 120, "", face_down=True), 300, 640, -14)
    paste_rot(img, card(84, 120, "", face_down=True), 352, 648, 8)

    # ---- main shelf + crisper below --------------------------------------
    d = ImageDraw.Draw(img)
    d.rectangle([70, 884, 954, 900], fill=(190, 214, 230, 255))
    for dx in (96, 560):
        d.rounded_rectangle([dx, 916, dx + 368, 972], radius=16,
                            fill=(140, 190, 220, 70),
                            outline=(180, 212, 232, 170), width=4)
    d.polygon([(196, 962), (238, 922), (262, 962)], fill=(240, 128, 40, 255))
    d.ellipse([660, 918, 742, 968], fill=(70, 160, 80, 255))
    d.ellipse([800, 926, 868, 968], fill=(200, 60, 70, 255))

    # ---- viewer is the fourth player: a fan of cards, pickle hands ------
    paste_rot(img, card(150, 214, "club"), 398, 968, 24)
    paste_rot(img, card(150, 214, "heart"), 512, 940, 0)
    paste_rot(img, card(150, 214, "spade"), 626, 968, -24)
    d = ImageDraw.Draw(img)
    for hx in (398, 626):  # pickle thumbs gripping the fan from below
        d.ellipse([hx - 40, 1000, hx + 40, 1080], fill=(74, 148, 52, 255))
        d.ellipse([hx - 28, 1012, hx + 4, 1046], fill=(104, 183, 70, 255))
        d.ellipse([hx - 17, 968, hx + 17, 1018], fill=(84, 162, 58, 255))

    # cold mist + sparkle + vignette
    def mist(dd):
        for _ in range(26):
            mx2, my2 = random.uniform(90, 934), random.uniform(840, 970)
            rw, rh = random.uniform(60, 170), random.uniform(12, 30)
            dd.ellipse([mx2 - rw, my2 - rh, mx2 + rw, my2 + rh],
                       fill=(220, 240, 255, 26))
        for _ in range(28):
            sx, sy = random.uniform(70, 954), random.uniform(60, 900)
            sr = random.uniform(2, 4.5)
            dd.line([(sx - sr * 2, sy), (sx + sr * 2, sy)],
                    fill=(230, 246, 255, 96), width=2)
            dd.line([(sx, sy - sr * 2), (sx, sy + sr * 2)],
                    fill=(230, 246, 255, 96), width=2)
    overlay(img, mist)
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-260, -200, W + 260, H + 200], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(140))
    dark = Image.new("RGBA", (W, H), (4, 10, 22, 255))
    img = Image.composite(img, dark, vig)

    img.convert("RGB").save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
