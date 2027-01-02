"""Cartoon art for Honey Bunny Kidz: characters (sprites) and backgrounds, drawn with PIL."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = (95, 62, 72, 255)      # soft cartoon outline
SS = 2                        # supersampling


def E(d, cx, cy, rx, ry, fill, ol=OUT, w=7):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill, outline=ol if w else None, width=w)


def finish(img, size):
    return img.resize(size, Image.LANCZOS)


def eye(d, x, y, r, state, mood=0):
    if state == "closed":
        d.arc([x - r, y - r * 0.6, x + r, y + r * 0.9], 200, 340, fill=OUT, width=9)
        d.arc([x - r, y - r * 0.9, x + r, y + r * 0.6], 20, 160, fill=OUT, width=9)
        return
    E(d, x, y, r, r * 1.22, (45, 32, 40, 255), w=0)
    E(d, x + r * 0.3, y - r * 0.42, r * 0.34, r * 0.34, (255, 255, 255, 255), w=0)
    E(d, x - r * 0.28, y + r * 0.42, r * 0.16, r * 0.16, (255, 255, 255, 230), w=0)


def mouth(d, x, y, s, m):
    if m == 0:
        d.arc([x - 40 * s, y - 24 * s, x, y + 14 * s], 20, 160, fill=OUT, width=8)
        d.arc([x, y - 24 * s, x + 40 * s, y + 14 * s], 20, 160, fill=OUT, width=8)
    else:
        h = (14 + 13 * m) * s
        E(d, x, y + h * 0.6, 26 * s, h, (150, 50, 70, 255), w=7)
        E(d, x, y + h * 1.15, 15 * s, h * 0.38, (245, 130, 150, 255), w=0)


def cheeks(layer, pts, rx, ry):
    c = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(c)
    for (x, y) in pts:
        cd.ellipse([x - rx, y - ry, x + rx, y + ry], fill=(255, 140, 160, 120))
    c = c.filter(ImageFilter.GaussianBlur(6))
    layer.alpha_composite(c)


# ---------------------------------------------------------------- characters

def star_pts(cx, cy, r, ri=None, rot=-math.pi / 2):
    ri = r * 0.45 if ri is None else ri
    return [(cx + (r if k % 2 == 0 else ri) * math.cos(rot + k * math.pi / 5),
             cy + (r if k % 2 == 0 else ri) * math.sin(rot + k * math.pi / 5)) for k in range(10)]


def _suit(im, shape, fill, stripes=(), dots=None, ol=OUT):
    """Paint a costume body over the sprite: shape = ("ellipse", cx, cy, rx, ry) or ("poly", pts).
    stripes = [(y0, y1, colour)] bands clipped to the shape; dots = (colour, [(x, y, r)])."""
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    mask = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(mask)
    if shape[0] == "ellipse":
        _, cx, cy, rx, ry = shape
        box = [cx - rx, cy - ry, cx + rx, cy + ry]
        ld.ellipse(box, fill=fill); md.ellipse(box, fill=255)
    else:
        ld.polygon(shape[1], fill=fill); md.polygon(shape[1], fill=255)
    for (y0, y1, col) in stripes:
        ld.rectangle([0, y0, im.width, y1], fill=col)
    if dots:
        col, pts = dots
        for (x, y, r) in pts:
            ld.ellipse([x - r, y - r * 1.3, x + r, y + r * 1.3], fill=col)
    lay.putalpha(Image.composite(lay.getchannel("A"), Image.new("L", im.size, 0), mask))
    im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    if shape[0] == "ellipse":
        d.ellipse(box, outline=ol, width=7)
    else:
        d.polygon(shape[1], outline=ol, width=7)
    return d


def _strawberry_pts(cx, cy, rx, ry, n=60):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        s = math.sin(a)
        pts.append((cx + rx * math.cos(a) * (1 - 0.42 * max(0.0, s) ** 1.5), cy + ry * s * (1.08 if s > 0 else 0.85)))
    return pts


def _leaf_crown(d, cx, cy, s, col=(110, 190, 90, 255)):
    for k in range(5):
        a = math.pi + k * math.pi / 4
        tip = (cx + math.cos(a) * 70 * s, cy + math.sin(a) * 34 * s + 14 * s)
        l = (cx + math.cos(a - 0.35) * 26 * s, cy + math.sin(a - 0.35) * 14 * s)
        r = (cx + math.cos(a + 0.35) * 26 * s, cy + math.sin(a + 0.35) * 14 * s)
        d.polygon([l, tip, r], fill=col, outline=OUT, width=6)
    E(d, cx, cy, 24 * s, 14 * s, col)
    d.line([cx, cy - 8 * s, cx + 8 * s, cy - 48 * s], fill=(120, 90, 60, 255), width=int(12 * s))

def bunny(eyes="open", m=0, fur=(236, 196, 140), inner=(255, 182, 193), bow=True, h=520, costume=None):
    W, H = 800, 1160
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for side in (-1, 1):  # ears on their own layer so they can tilt
        ear = Image.new("RGBA", (260, 460), (0, 0, 0, 0))
        ed = ImageDraw.Draw(ear)
        E(ed, 130, 230, 62, 200, fur + (255,))
        E(ed, 130, 250, 30, 150, inner + (255,), w=0)
        ear = ear.rotate(-side * 12, resample=Image.BICUBIC, expand=False)
        im.alpha_composite(ear, (int(400 + side * 95 - 130), 0))
    d = ImageDraw.Draw(im)
    for side in (-1, 1):
        if costume == "raincoat":   # shiny red rain boots
            d.rounded_rectangle([400 + side * 115 - 82, 985, 400 + side * 115 + 82, 1132], 34, fill=(232, 74, 88, 255), outline=OUT, width=7)
            d.rounded_rectangle([400 + side * 115 - 82, 985, 400 + side * 115 + 82, 1018], 14, fill=(250, 120, 130, 255), outline=OUT, width=6)
            E(d, 400 + side * 115 - 40, 1070, 12, 30, (255, 255, 255, 150), w=0)
        else:
            E(d, 400 + side * 115, 1080, 95, 48, fur + (255,))
    E(d, 400, 880, 215, 215, fur + (255,))
    E(d, 400, 915, 130, 150, (255, 244, 225, 255), w=0)
    for side in (-1, 1):
        E(d, 400 + side * 185, 840, 55, 82, fur + (255,))
    if costume == "strawberry":   # red strawberry suit with yellow seeds and a leafy collar
        seeds = [(400 + dx, 800 + dy, 11) for dy in (0, 75, 150, 220) for dx in range(-180 + (dy // 75 % 2) * 45, 200, 90)
                 if abs(dx) < 205 - dy * 0.55]
        d = _suit(im, ("poly", _strawberry_pts(400, 875, 250, 215)), (238, 62, 82, 255), dots=((255, 225, 110, 255), seeds))
        for side in (-1, 1):
            E(d, 400 + side * 246, 850, 44, 58, fur + (255,))
        for k in range(-3, 4):
            x = 400 + k * 62
            d.polygon([(x - 42, 745), (x + 42, 745), (x + k * 12, 830 - abs(k) * 8)], fill=(110, 190, 90, 255), outline=OUT, width=6)
    elif costume == "pajamas":    # soft blue star pajamas with buttons
        stars = [(400 + dx, 800 + dy, 9) for dy in (0, 90, 180) for dx in (-140, -50, 50, 140) if not (dy == 0 and abs(dx) < 60)]
        d = _suit(im, ("ellipse", 400, 880, 215, 215), (178, 205, 250, 255), dots=((255, 255, 255, 235), stars))
        for side in (-1, 1):
            E(d, 400 + side * 185, 840, 55, 82, (178, 205, 250, 255))
            E(d, 400 + side * 185, 905, 40, 18, (255, 255, 255, 255), w=4)
        for yy in (760, 840, 920):
            E(d, 400, yy, 15, 15, (255, 215, 120, 255), w=4)
    elif costume == "raincoat":   # sunny yellow raincoat with big buttons and a pocket
        COAT = (255, 212, 70, 255)
        d = _suit(im, ("ellipse", 400, 885, 222, 222), COAT, stripes=[(1040, 1060, (240, 185, 50, 255))])
        for side in (-1, 1):
            E(d, 400 + side * 188, 845, 58, 86, COAT)
            E(d, 400 + side * 188, 920, 36, 20, fur + (255,), w=5)
        d.line([400, 690, 400, 1100], fill=(225, 170, 40, 255), width=8)
        for yy in (770, 860, 950):
            E(d, 430, yy, 16, 16, (90, 160, 230, 255), w=4)
        d.rounded_rectangle([250, 930, 340, 1000], 14, fill=(250, 196, 55, 255), outline=OUT, width=5)
        d.polygon([(330, 680), (400, 760), (470, 680)], fill=(240, 185, 50, 255), outline=OUT, width=6)
    E(d, 400, 545, 268, 238, fur + (255,))
    for side in (-1, 1):
        eye(d, 400 + side * 98, 525, 44, eyes)
    cheeks(im, [(262, 615), (538, 615)], 50, 30)
    d = ImageDraw.Draw(im)
    E(d, 400, 592, 24, 17, (240, 120, 140, 255), w=5)
    mouth(d, 400, 625, 1, m)
    if bow:
        bx, by = 290, 330
        d.polygon([(bx, by), (bx - 85, by - 55), (bx - 85, by + 55)], fill=(255, 105, 160, 255), outline=OUT, width=7)
        d.polygon([(bx, by), (bx + 85, by - 55), (bx + 85, by + 55)], fill=(255, 105, 160, 255), outline=OUT, width=7)
        E(d, bx, by, 26, 26, (255, 150, 195, 255))
    if costume == "cosy":  # chilly-day outfit (ep023): pink fluffy earmuffs + green striped scarf
        GR, GL = (110, 195, 125, 255), (170, 230, 175, 255)
        d.rounded_rectangle([200, 745, 600, 830], 40, fill=GR, outline=OUT, width=8)
        for xx in (270, 360, 450, 540):
            d.line([(xx, 752), (xx, 823)], fill=GL, width=16)
        d.polygon([(470, 800), (545, 800), (560, 1010), (480, 1010)], fill=GR, outline=OUT, width=7)
        for yy in (870, 940):
            d.line([(474, yy), (552, yy)], fill=(255, 255, 255, 255), width=12)
        d.arc([150, 300, 650, 760], 200, 340, fill=OUT, width=30)
        d.arc([150, 300, 650, 760], 200, 340, fill=(255, 150, 190, 255), width=18)
        for side in (-1, 1):
            E(d, 400 + side * 262, 500, 66, 72, (255, 170, 205, 255), w=8)
            E(d, 400 + side * 262 - 14, 482, 22, 18, (255, 225, 238, 255), w=0)
    if costume == "strawberry":
        _leaf_crown(d, 400, 312, 2.4)
    return finish(im, (int(h * W / H), h))


def _drops(d, pts, col=(120, 190, 250, 255)):
    """Shiny water drops (teardrop shapes) at (x, y, r)."""
    for (x, y, r) in pts:
        d.polygon([(x, y - r * 2.1), (x - r * 0.85, y - r * 0.3), (x + r * 0.85, y - r * 0.3)], fill=col)
        E(d, x, y, r, r, col, w=4)
        E(d, x - r * 0.35, y - r * 0.3, r * 0.28, r * 0.28, (255, 255, 255, 230), w=0)


def duckling(eyes="open", m=0, h=330, beads=False, costume=None):
    W, H = 800, 860
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    Y = (255, 214, 80, 255)
    for side in (-1, 1):
        E(d, 400 + side * 80, 820, 75, 32, (255, 150, 60, 255))
    E(d, 420, 620, 270, 200, Y)
    E(d, 560, 610, 110, 80, (250, 196, 60, 255))
    E(d, 380, 330, 210, 200, Y)
    d.polygon([(350, 140), (390, 70), (410, 145)], fill=Y, outline=OUT, width=7)
    d.polygon([(390, 140), (450, 85), (440, 150)], fill=Y, outline=OUT, width=7)
    for side in (-1, 1):
        eye(d, 380 + side * 80, 300, 34, eyes)
    cheeks(im, [(270, 380), (490, 380)], 40, 24)
    d = ImageDraw.Draw(im)
    op = 10 + 18 * m
    E(d, 380, 405 - op * 0.2, 80, 32, (255, 150, 60, 255))
    E(d, 380, 440 + op * 0.6, 62, 18 + op * 0.7, (255, 135, 50, 255))
    if beads:   # raindrops sitting on top of waterproof feathers, ready to roll off
        _drops(d, [(560, 460, 34), (660, 520, 30), (455, 445, 26), (290, 150, 26), (480, 170, 24), (610, 600, 26)])
    if costume == "cosy":  # ep026 snow day: little teal knit hat with a white pompom + a pink scarf
        TE, TL = (70, 185, 180, 255), (130, 220, 210, 255)
        d.chord([200, 70, 560, 410], 180, 360, fill=TE, outline=OUT, width=7)
        for xx in (270, 330, 380, 430, 490):
            d.line([(xx, 100 + abs(xx - 380) * 0.4), (xx, 220)], fill=TL, width=9)
        d.rounded_rectangle([188, 200, 572, 252], 24, fill=(255, 245, 240, 255), outline=OUT, width=7)
        E(d, 380, 70, 48, 44, (255, 255, 255, 255), w=6)
        PK = (255, 140, 175, 255)
        d.polygon([(470, 515), (530, 515), (545, 650), (485, 655)], fill=PK, outline=OUT, width=6)
        d.rounded_rectangle([215, 480, 560, 548], 32, fill=PK, outline=OUT, width=7)
        for xx in (300, 380, 460):
            d.line([(xx, 486), (xx, 542)], fill=(255, 190, 210, 255), width=12)
    return finish(im, (int(h * W / H), h))


def owl(eyes="open", m=0, h=420):
    W, H = 800, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    B, L = (150, 104, 78, 255), (232, 205, 170, 255)
    d.polygon([(190, 260), (230, 90), (320, 200)], fill=B, outline=OUT, width=7)
    d.polygon([(610, 260), (570, 90), (480, 200)], fill=B, outline=OUT, width=7)
    E(d, 400, 560, 290, 390, B)
    E(d, 400, 690, 190, 230, L, w=0)
    for row in range(4):
        for k in range(-2, 3):
            x, y = 400 + k * 70 + (35 if row % 2 else 0), 560 + row * 70
            if abs(x - 400) < 170:
                d.arc([x - 28, y - 18, x + 28, y + 22], 20, 160, fill=(190, 150, 115, 255), width=6)
    for side in (-1, 1):
        E(d, 400 + side * 300, 600, 70, 210, (125, 85, 62, 255))
    for side in (-1, 1):
        E(d, 400 + side * 120, 360, 118, 118, (255, 245, 225, 255))
        eye(d, 400 + side * 120, 360, 52, eyes)
    cheeks(im, [(240, 470), (560, 470)], 40, 22)
    d = ImageDraw.Draw(im)
    op = 12 * m
    d.polygon([(370, 440), (430, 440), (400, 500 + op)], fill=(250, 170, 60, 255), outline=OUT, width=6)
    for side in (-1, 1):
        for t in (-1, 0, 1):
            E(d, 400 + side * 90 + t * 28, 950, 16, 30, (250, 170, 60, 255), w=5)
    return finish(im, (int(h * W / H), h))


def moon(eyes="closed", m=0, h=300):
    W = H = 900
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([60, 60, 840, 840], fill=(255, 245, 200, 110))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    d = ImageDraw.Draw(im)
    E(d, 450, 450, 300, 300, (255, 240, 180, 255), ol=(200, 170, 110, 255))
    for (x, y, r) in ((330, 330, 40), (560, 300, 28), (590, 560, 35), (300, 580, 22)):
        E(d, x, y, r, r, (245, 225, 160, 255), w=0)
    for side in (-1, 1):
        eye(d, 450 + side * 100, 440, 40, eyes)
    cheeks(im, [(320, 520), (580, 520)], 45, 26)
    d = ImageDraw.Draw(im)
    mouth(d, 450, 540, 1.1, m)
    return finish(im, (int(h * W / H), h))


def kitten(eyes="open", m=0, fur=(250, 236, 222), patch=(244, 170, 110), h=420, costume=None, bell=True):
    W, H = 900, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    F, P = fur + (255,), patch + (255,)
    # curly tail
    d.arc([560, 560, 820, 860], 200, 470, fill=OUT, width=52)
    d.arc([560, 560, 820, 860], 200, 470, fill=P, width=38)
    # feet + body
    for side in (-1, 1):
        E(d, 450 + side * 95, 950, 80, 42, F)
    E(d, 450, 790, 185, 175, F)
    E(d, 450, 820, 110, 120, (255, 250, 244, 255), w=0)
    for side in (-1, 1):
        E(d, 450 + side * 120, 880, 48, 62, F)
        for t in (-1, 0, 1):
            d.line([450 + side * 120 + t * 16, 920, 450 + side * 120 + t * 16, 940], fill=OUT, width=5)
    if costume == "star":   # big twinkly yellow star suit
        sp = [(450 + dx, 800 + dy, 9) for (dx, dy) in ((-150, -10), (140, 0), (-60, 90), (70, 110), (0, 20), (-110, 170), (120, 180))]
        d = _suit(im, ("poly", star_pts(450, 790, 300, 150, rot=-math.pi / 2)), (255, 214, 70, 255), dots=((255, 250, 210, 255), sp))
        for side in (-1, 1):
            E(d, 450 + side * 95, 950, 80, 42, F)
    # ears
    for side in (-1, 1):
        bx = 450 + side * 175
        d.polygon([(bx - side * 95, 250), (bx + side * 70, 70), (bx + side * 90, 310)], fill=P if side < 0 else F, outline=OUT, width=7)
        d.polygon([(bx - side * 55, 245), (bx + side * 60, 125), (bx + side * 68, 285)], fill=(255, 180, 195, 255))
    # head
    E(d, 450, 420, 285, 235, F)
    d.ellipse([205, 250, 425, 480], fill=P)                   # round orange patch over left eye
    d.ellipse([165, 185, 735, 655], outline=OUT, width=7)
    for k in (-1, 0, 1):  # forehead stripes
        d.line([450 + k * 40, 195, 450 + k * 30, 250], fill=(240, 160, 100, 255), width=12)
    for side in (-1, 1):
        eye(d, 450 + side * 110, 410, 50, eyes)
    cheeks(im, [(300, 500), (600, 500)], 52, 30)
    d = ImageDraw.Draw(im)
    d.polygon([(425, 470), (475, 470), (450, 498)], fill=(245, 125, 150, 255), outline=OUT, width=4)
    for side in (-1, 1):  # whiskers
        for k in (-1, 0, 1):
            d.line([450 + side * 130, 505 + k * 22, 450 + side * 250, 490 + k * 40], fill=OUT, width=5)
    mouth(d, 450, 520, 0.85, m)
    # pink collar with bell
    d.arc([300, 560, 600, 680], 20, 160, fill=(255, 105, 160, 255), width=26)
    if bell:
        E(d, 450, 690, 26, 26, (255, 215, 80, 255), w=5)
    else:  # empty little ring where the bell should be
        d.ellipse([440, 668, 460, 690], outline=(255, 105, 160, 255), width=6)
    if costume == "star":   # sparkly headband with a little star
        d.arc([215, 150, 685, 520], 205, 335, fill=(255, 170, 210, 255), width=22)
        d.polygon(star_pts(450, 150, 62), fill=(255, 214, 70, 255), outline=OUT, width=6)
    return finish(im, (int(h * W / H), h))


def lamb(eyes="open", m=0, h=400, foam=False, costume=None):
    W, H = 900, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    WOOL, FACE, LEG = (253, 251, 246, 255), (255, 232, 214, 255), (150, 118, 120, 255)

    def puff(circles):
        for (x, y, r) in circles:
            E(d, x, y, r, r, WOOL, w=7)
        for (x, y, r) in circles:
            E(d, x, y, r - 7, r - 7, WOOL, w=0)
    # little legs
    for side in (-1, 1):
        d.rounded_rectangle([450 + side * 95 - 34, 820, 450 + side * 95 + 34, 985], 30, fill=LEG, outline=OUT, width=7)
    # fluffy body
    body = [(450, 715, 140)] + [(450 + 195 * math.cos(a), 720 + 118 * math.sin(a), 78)
                                 for a in [k * math.pi * 2 / 11 for k in range(11)]]
    puff(body)
    # floppy ears
    for side in (-1, 1):
        ear = Image.new("RGBA", (300, 160), (0, 0, 0, 0))
        ed = ImageDraw.Draw(ear)
        E(ed, 150, 80, 120, 52, FACE)
        E(ed, 150 + side * 15, 80, 78, 28, (255, 180, 195, 255), w=0)
        ear = ear.rotate(side * -22, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(ear, (int(450 + side * 265 - ear.width / 2), int(350 - ear.height / 2)))
    d = ImageDraw.Draw(im)
    # face
    E(d, 450, 430, 230, 215, FACE)
    # wool tuft on top
    puff([(450 + dx, 215 + dy, r) for dx, dy, r in ((-95, 40, 70), (0, 0, 85), (95, 40, 70), (-50, 70, 60), (50, 70, 60))])
    # lavender bow
    bx, by = 585, 225
    d.polygon([(bx, by), (bx - 70, by - 48), (bx - 70, by + 48)], fill=(185, 150, 245, 255), outline=OUT, width=7)
    d.polygon([(bx, by), (bx + 70, by - 48), (bx + 70, by + 48)], fill=(185, 150, 245, 255), outline=OUT, width=7)
    E(d, bx, by, 22, 22, (215, 190, 255, 255))
    for side in (-1, 1):
        eye(d, 450 + side * 95, 420, 44, eyes)
    cheeks(im, [(315, 505), (585, 505)], 48, 28)
    d = ImageDraw.Draw(im)
    E(d, 450, 492, 22, 15, (240, 120, 140, 255), w=5)
    mouth(d, 450, 525, 0.85, m)
    if foam:
        _foam(im)
    if costume in ("cosy", "flake", "mittflake"):  # first-snow outfit (ep024): blue scarf with white dots + red mittens
        d = ImageDraw.Draw(im)
        BLUE, BL2 = (90, 150, 235, 255), (150, 195, 250, 255)
        d.polygon([(520, 640), (600, 640), (615, 850), (535, 850)], fill=BLUE, outline=OUT, width=7)   # scarf tail
        for k in range(4):
            d.line([(540 + k * 22, 850), (544 + k * 22, 890)], fill=BLUE, width=10)
        d.rounded_rectangle([265, 590, 635, 685], 44, fill=BLUE, outline=OUT, width=8)
        for (x, y) in ((320, 625), (395, 650), (470, 620), (545, 652), (590, 618), (575, 760), (560, 810)):
            E(d, x, y, 11, 11, (255, 255, 255, 255), w=0)
        RED = (232, 72, 80, 255)
        for side in (-1, 1):   # red mittens held out at her sides
            cx, cy = 450 + side * 238, 790
            E(d, cx - side * 0, cy, 62, 70, RED)
            E(d, cx + side * 52, cy - 30, 22, 30, RED, w=6)
            d.rounded_rectangle([cx - 58, cy + 48, cx + 58, cy + 78], 12, fill=(255, 255, 255, 255), outline=OUT, width=5)
            hx, hy = cx, cy - 8
            d.polygon([(hx - 22, hy - 4), (hx, hy + 22), (hx + 22, hy - 4)], fill=(255, 200, 215, 255))
            E(d, hx - 11, hy - 7, 12, 11, (255, 200, 215, 255), w=0)
            E(d, hx + 11, hy - 7, 12, 11, (255, 200, 215, 255), w=0)
    if costume == "flake":  # a snowflake landed right on her nose (funny moment)
        d = ImageDraw.Draw(im)
        _flake(d, 450, 470, 46, w=9)
    if costume == "mittflake":  # ep030: a snowflake resting on her cold red mitten (it does NOT melt)
        d = ImageDraw.Draw(im)
        _flake(d, 688, 712, 52, w=10)
        for (x, y) in ((630, 650), (752, 660), (700, 640)):
            d.line([(x - 12, y), (x + 12, y)], fill=(255, 255, 255, 255), width=5)
            d.line([(x, y - 12), (x, y + 12)], fill=(255, 255, 255, 255), width=5)
    parts = set(costume.split("+")) if costume and costume not in ("cosy", "flake", "mittflake") else set()
    if parts:  # ep027 dressing-routine stages, e.g. "hat+scarf+mitts+boots"
        _lamb_dress(im, parts)
    return finish(im, (int(h * W / H), h))


def _red_mitten(d, cx, cy, side, s=1.0):
    RED = (232, 72, 80, 255)
    E(d, cx, cy, 62 * s, 70 * s, RED)
    E(d, cx + side * 52 * s, cy - 30 * s, 22 * s, 30 * s, RED, w=6)
    d.rounded_rectangle([cx - 58 * s, cy + 48 * s, cx + 58 * s, cy + 78 * s], 12, fill=(255, 255, 255, 255), outline=OUT, width=5)
    hx, hy = cx, cy - 8 * s
    d.polygon([(hx - 22 * s, hy - 4 * s), (hx, hy + 22 * s), (hx + 22 * s, hy - 4 * s)], fill=(255, 200, 215, 255))
    E(d, hx - 11 * s, hy - 7 * s, 12 * s, 11 * s, (255, 200, 215, 255), w=0)
    E(d, hx + 11 * s, hy - 7 * s, 12 * s, 11 * s, (255, 200, 215, 255), w=0)


def _lamb_dress(im, parts):
    """Lulu getting dressed for the snow (ep027 Mitten Song): hat (yellow knit, lavender pompom), scarf (blue
    dotted, as ep024), mitts (two red mittens), mitt1 (only one red mitten), mitear (a red mitten stuck on
    her ear - funny), boots (green snow boots)."""
    d = ImageDraw.Draw(im)
    if "boots" in parts:
        G, GL = (90, 185, 130, 255), (150, 220, 175, 255)
        for side in (-1, 1):
            x = 450 + side * 95
            d.rounded_rectangle([x - 50, 870, x + 50, 992], 26, fill=G, outline=OUT, width=7)
            E(d, x + side * 30, 968, 52, 26, G, w=7)
            d.rounded_rectangle([x - 56, 860, x + 56, 900], 14, fill=(255, 255, 255, 255), outline=OUT, width=5)
            d.line([(x - 30, 935), (x + 30, 935)], fill=GL, width=8)
    if "scarf" in parts:
        BLUE = (90, 150, 235, 255)
        d.polygon([(520, 640), (600, 640), (615, 850), (535, 850)], fill=BLUE, outline=OUT, width=7)
        for k in range(4):
            d.line([(540 + k * 22, 850), (544 + k * 22, 890)], fill=BLUE, width=10)
        d.rounded_rectangle([265, 590, 635, 685], 44, fill=BLUE, outline=OUT, width=8)
        for (x, y) in ((320, 625), (395, 650), (470, 620), (545, 652), (590, 618), (575, 760), (560, 810)):
            E(d, x, y, 11, 11, (255, 255, 255, 255), w=0)
    if "mitts" in parts or "mitt1" in parts:
        for side in ((-1, 1) if "mitts" in parts else (-1,)):
            _red_mitten(d, 450 + side * 238, 790, side)
    if "hat" in parts:
        PU, PL = (255, 196, 60, 255), (255, 225, 130, 255)
        d.chord([248, 70, 652, 470], 180, 360, fill=PU, outline=OUT, width=8)
        for xx in (320, 385, 450, 515, 580):
            d.line([(xx, 100 + abs(xx - 450) * 0.45), (xx, 255)], fill=PL, width=11)
        d.rounded_rectangle([232, 238, 668, 302], 30, fill=(255, 245, 250, 255), outline=OUT, width=8)
        for xx in range(262, 650, 34):
            d.line([(xx, 248), (xx, 292)], fill=(235, 220, 240, 255), width=6)
        E(d, 450, 68, 58, 54, (190, 150, 245, 255), w=7)
        E(d, 432, 52, 16, 12, (220, 200, 255, 255), w=0)
    if "mitear" in parts:  # a red mitten popped onto her floppy ear (silly!)
        _red_mitten(d, 740, 352, 1, 1.15)


def boots_prop(eyes="open", m=0, h=150):
    """A pair of green snow boots with white fluffy cuffs (prop)."""
    W, H = 620, 460
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    G, GL = (90, 185, 130, 255), (150, 220, 175, 255)
    for x in (170, 450):
        d.rounded_rectangle([x - 90, 90, x + 70, 430], 40, fill=G, outline=OUT, width=9)
        E(d, x + 40, 395, 95, 48, G, w=9)
        d.rounded_rectangle([x - 100, 60, x + 80, 130], 24, fill=(255, 255, 255, 255), outline=OUT, width=7)
        d.line([(x - 60, 300), (x + 40, 300)], fill=GL, width=12)
    return finish(im, (int(h * W / H), h))


def mitten_prop(eyes="open", m=0, h=150):
    """One red mitten with a pink heart (Lulu's - for the 'where is the other mitten?' moment)."""
    W, H = 300, 320
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _red_mitten(d, 150, 160, 1, 1.9)
    return finish(im, (int(h * W / H), h))


def hat_prop(eyes="open", m=0, h=150):
    """Lulu's yellow knit hat with a lavender pompom (prop)."""
    W, H = 520, 460
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([40, 90, 480, 640], 180, 360, fill=(255, 196, 60, 255), outline=OUT, width=9)
    for xx in (130, 195, 260, 325, 390):
        d.line([(xx, 140 + abs(xx - 260) * 0.4), (xx, 350)], fill=(255, 225, 130, 255), width=12)
    d.rounded_rectangle([25, 330, 495, 440], 40, fill=(255, 245, 250, 255), outline=OUT, width=9)
    E(d, 260, 82, 74, 68, (190, 150, 245, 255), w=8)
    return finish(im, (int(h * W / H), h))


def _flake(d, cx, cy, r, col=(255, 255, 255, 255), ol=(120, 170, 230, 255), w=10):
    """A six-armed snowflake crystal with little side branches (drawn outline first, then white)."""
    for (c, ww) in ((ol, w + 10), (col, w)):
        for k in range(6):
            a = k * math.pi / 3 - math.pi / 2
            x1, y1 = cx + math.cos(a) * r, cy + math.sin(a) * r
            d.line([(cx, cy), (x1, y1)], fill=c, width=ww)
            for f in (0.55,):
                bx, by = cx + math.cos(a) * r * f, cy + math.sin(a) * r * f
                for s in (-1, 1):
                    a2 = a + s * 0.75
                    d.line([(bx, by), (bx + math.cos(a2) * r * 0.32, by + math.sin(a2) * r * 0.32)], fill=c, width=max(2, int(ww * 0.8)))
            d.ellipse([x1 - ww * 0.75, y1 - ww * 0.75, x1 + ww * 0.75, y1 + ww * 0.75], fill=c)
        d.ellipse([cx - r * 0.16 - (ww - w) / 2, cy - r * 0.16 - (ww - w) / 2, cx + r * 0.16 + (ww - w) / 2, cy + r * 0.16 + (ww - w) / 2], fill=c)


def snowflake(eyes="open", m=0, h=150, col=(255, 255, 255, 255)):
    """One big shiny snowflake (ep024 counting prop): six arms, soft blue outline, a little sparkle."""
    W, H = 500, 500
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _flake(d, 250, 250, 200, col=col, w=26)
    E(d, 250, 250, 34, 34, (210, 235, 255, 255), ol=(120, 170, 230, 255), w=6)
    E(d, 238, 238, 10, 10, (255, 255, 255, 255), w=0)
    return finish(im, (int(h * W / H), h))


def snowdrift(eyes="open", m=0, h=150):
    """A big soft mound of snow with blue shading and sparkles. List it AFTER a character in the cast
    to tuck that friend IN the snow (only ears / bow peek out) - Lulu's white wool hides perfectly."""
    W, H = 1100, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([20, 60, 1080, 1060], 180, 360, fill=(250, 252, 255, 255), outline=(140, 170, 215, 255), width=9)
    d.rectangle([28, 545, 1072, 560], fill=(250, 252, 255, 255))
    for (x0, y0, x1, y1) in ((150, 420, 470, 520), (600, 400, 960, 510)):
        d.ellipse([x0, y0, x1, y1], fill=(228, 238, 252, 255))
    d.chord([60, 120, 1040, 1000], 200, 340, fill=(255, 255, 255, 255))
    rnd = random.Random(5)
    for i in range(26):
        a = rnd.uniform(math.pi * 1.1, math.pi * 1.9)
        rr = rnd.uniform(0.3, 0.9)
        x, y = 550 + math.cos(a) * 500 * rr, 560 + math.sin(a) * 470 * rr
        s = rnd.uniform(8, 16)
        d.line([(x - s, y), (x + s, y)], fill=(170, 205, 250, 255), width=4)
        d.line([(x, y - s), (x, y + s)], fill=(170, 205, 250, 255), width=4)
    return finish(im, (int(h * W / H), h))


def puppy(eyes="open", m=0, h=400, costume=None):
    W, H = 900, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    FUR, LIGHT, EAR = (238, 190, 120, 255), (255, 243, 225, 255), (176, 116, 78, 255)
    # happy wagging tail
    d.arc([590, 560, 830, 800], 175, 335, fill=OUT, width=52)
    d.arc([590, 560, 830, 800], 175, 335, fill=FUR, width=38)
    # feet + body
    for side in (-1, 1):
        E(d, 450 + side * 100, 950, 85, 44, FUR)
        E(d, 450 + side * 100, 958, 50, 22, LIGHT, w=0)
    E(d, 450, 790, 190, 178, FUR)
    E(d, 450, 820, 112, 125, LIGHT, w=0)
    for side in (-1, 1):
        E(d, 450 + side * 125, 880, 50, 64, FUR)
    if costume == "pajamas":  # mint-green sleepover pajamas with little yellow moons (ep022)
        PJ = (170, 225, 200, 255)
        d = _suit(im, ("ellipse", 450, 790, 195, 182), PJ)
        for side in (-1, 1):
            E(d, 450 + side * 128, 875, 54, 68, PJ)
            E(d, 450 + side * 128, 940, 40, 20, FUR, w=5)
        for (x, y) in ((360, 720), (540, 740), (420, 850), (560, 870), (330, 900)):
            d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(255, 225, 110, 255))
            d.ellipse([x - 8, y - 26, x + 28, y + 10], fill=PJ)
        for yy in (700, 790, 880):
            E(d, 450, yy, 12, 12, (255, 255, 255, 255), w=4)
    if costume == "firefighter":  # pretend firefighter coat (yellow with shiny stripes)
        COAT = (255, 200, 60, 255)
        d = _suit(im, ("ellipse", 450, 790, 195, 182), COAT, stripes=[(850, 880, (235, 240, 245, 255)), (880, 888, (200, 205, 215, 255))])
        for side in (-1, 1):
            E(d, 450 + side * 128, 875, 54, 68, COAT)
            d.rectangle([450 + side * 128 - 52, 900, 450 + side * 128 + 52, 918], fill=(235, 240, 245, 255))
            E(d, 450 + side * 128, 940, 40, 20, FUR, w=5)
        d.line([450, 640, 450, 960], fill=(210, 150, 40, 255), width=8)
        for yy in (720, 800):
            E(d, 450 - 30, yy, 13, 13, (90, 70, 60, 255), w=0)
    # head
    E(d, 450, 420, 280, 240, FUR)
    E(d, 340, 330, 70, 60, (225, 170, 100, 255), w=0)          # little patch above eye
    # floppy ears hanging down
    for side in (-1, 1):
        ear = Image.new("RGBA", (220, 380), (0, 0, 0, 0))
        ed = ImageDraw.Draw(ear)
        E(ed, 110, 190, 88, 170, EAR)
        ear = ear.rotate(side * 14, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(ear, (int(450 + side * 265 - ear.width / 2), int(410 - ear.height / 2)))
    d = ImageDraw.Draw(im)
    # muzzle
    E(d, 450, 520, 140, 100, LIGHT, w=6)
    for side in (-1, 1):
        eye(d, 450 + side * 105, 400, 46, eyes)
    cheeks(im, [(295, 510), (605, 510)], 50, 28)
    d = ImageDraw.Draw(im)
    E(d, 450, 478, 40, 28, (70, 45, 50, 255), w=0)               # nose
    E(d, 462, 470, 12, 8, (255, 255, 255, 200), w=0)
    mouth(d, 450, 535, 0.85, m)
    # blue collar with gold star tag
    d.arc([290, 560, 610, 690], 20, 160, fill=(90, 160, 240, 255), width=28)
    cx, cy, r = 450, 700, 30
    pts = [(cx + (r if k % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + k * math.pi / 5),
            cy + (r if k % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=(255, 215, 80, 255), outline=OUT, width=4)
    if costume == "drippy":  # rain-soaked fur: little drops flying off for a big shake
        _drops(d, [(120, 330, 36), (80, 540, 30), (780, 330, 36), (830, 540, 30), (200, 150, 30), (700, 150, 30), (450, 100, 32)])
        for (x, y) in ((260, 300), (640, 300), (450, 230)):
            d.arc([x - 40, y - 40, x + 40, y + 40], 200, 340, fill=(120, 190, 250, 255), width=8)
    if costume == "firefighter":  # soft red pretend helmet with a gold star badge
        RED, DARK = (236, 70, 70, 255), (196, 45, 55, 255)
        E(d, 450, 268, 300, 48, DARK)
        d.chord([255, 70, 645, 400], 180, 360, fill=RED, outline=OUT, width=7)
        d.line([450, 78, 450, 230], fill=DARK, width=14)
        d.polygon(star_pts(450, 185, 52), fill=(255, 215, 80, 255), outline=OUT, width=5)
    if costume == "leafy":  # popped out of the leaf pile: a few leaves stuck on head and ears
        for (x, y, L, c, r) in ((330, 190, 150, "red", -0.5), (470, 165, 170, "yellow", 0.3), (590, 215, 140, "orange", 0.9),
                                (190, 520, 120, "orange", -0.2), (710, 540, 120, "red", 0.4)):
            _leaf(d, x, y, L, c, r)
    if costume == "captain":  # folded paper captain hat (pretend ship game) with a gold star
        d.polygon([(250, 250), (650, 250), (450, 28)], fill=(255, 255, 255, 255), outline=OUT, width=8)
        d.line([(300, 222), (450, 70), (600, 222)], fill=(225, 230, 240, 255), width=6)
        d.rounded_rectangle([238, 222, 662, 272], 14, fill=(90, 160, 240, 255), outline=OUT, width=7)
        d.polygon(star_pts(450, 165, 40), fill=(255, 215, 80, 255), outline=OUT, width=5)
    if costume == "muddy":  # muddy paws, ears, nose-tip and tail after playing outside
        MUD = (150, 105, 70, 235)
        for (x, y, rx, ry) in ((360, 945, 60, 30), (560, 950, 55, 28), (330, 880, 34, 30), (575, 885, 32, 28),
                               (180, 560, 40, 52), (725, 575, 38, 48), (560, 300, 46, 34), (395, 600, 34, 22),
                               (760, 640, 36, 30), (520, 760, 40, 34)):
            E(d, x, y, rx, ry, MUD, w=0)
            E(d, x + rx * 0.5, y + ry * 0.7, rx * 0.35, ry * 0.3, MUD, w=0)
    if costume == "bubbly":  # bubble-bath foam crown on the head + a few bubbles on the ears
        for (x, y, r) in ((300, 215, 70), (380, 165, 82), (470, 145, 90), (560, 170, 80), (630, 220, 66),
                          (420, 95, 52), (520, 85, 48), (470, 40, 38), (175, 470, 46), (735, 480, 44)):
            E(d, x, y, r, r * 0.92, (255, 255, 255, 255), ol=(170, 200, 230, 255), w=6)
            E(d, x - r * 0.35, y - r * 0.38, r * 0.2, r * 0.15, (215, 240, 255, 255), w=0)
    if costume == "towel":  # snug in a soft aqua towel wrapped like a cape, after the bath
        TW, TL = (130, 210, 215, 255), (170, 228, 230, 255)
        cape = [(300, 640), (600, 640), (700, 760), (720, 960), (180, 960), (200, 760)]
        d = _suit(im, ("poly", cape), TW, stripes=[(880, 902, (255, 255, 255, 255)), (912, 922, (255, 255, 255, 255))])
        d.polygon([(450, 650), (520, 650), (470, 960), (440, 960)], fill=TL)
        d.line([(450, 650), (450, 960)], fill=OUT, width=6)
        d.rounded_rectangle([280, 615, 620, 672], 26, fill=TL, outline=OUT, width=7)   # rolled collar
        for x in (190, 710):
            d.arc([x - 40, 920, x + 40, 990], 200, 340, fill=OUT, width=6)
        _drops(d, [(250, 210, 22), (650, 215, 22)])
    if costume in ("cosy", "elbow", "snowy", "flakenose", "drip"):  # chilly-day outfit (ep023): blue striped scarf + yellow mittens
        BLUE, BL2 = (95, 155, 235, 255), (150, 195, 250, 255)
        d.polygon([(372, 640), (452, 640), (440, 860), (360, 860)], fill=BLUE, outline=OUT, width=7)
        for yy in (700, 770):
            d.line([(368, yy), (446, yy)], fill=(255, 255, 255, 255), width=12)
        for k in range(4):
            d.line([(370 + k * 22, 860), (366 + k * 22, 900)], fill=BLUE, width=10)
        d.rounded_rectangle([270, 585, 630, 680], 44, fill=BLUE, outline=OUT, width=8)
        for xx in (340, 450, 560):
            d.line([(xx, 592), (xx, 673)], fill=BL2, width=16)
        if costume in ("cosy", "snowy", "flakenose", "drip"):
            for side in (-1, 1):
                E(d, 450 + side * 128, 892, 58, 66, (255, 210, 70, 255))
                E(d, 450 + side * 128 + side * 50, 868, 22, 30, (255, 210, 70, 255), w=6)
                d.rounded_rectangle([450 + side * 128 - 56, 830, 450 + side * 128 + 56, 856], 12, fill=(255, 255, 255, 255), outline=OUT, width=5)
    if costume in ("cosy", "elbow", "snowy", "flakenose", "drip"):  # red knit hat with a fluffy pompom
        RED, RL = (236, 78, 82, 255), (250, 130, 130, 255)
        d.chord([238, 70, 662, 440], 180, 360, fill=RED, outline=OUT, width=8)
        for xx in (320, 385, 450, 515, 580):
            d.line([(xx, 110 + abs(xx - 450) * 0.35), (xx, 250)], fill=RL, width=10)
        d.rounded_rectangle([220, 222, 680, 292], 30, fill=(255, 245, 240, 255), outline=OUT, width=8)
        for xx in range(250, 660, 34):
            d.line([(xx, 232), (xx, 282)], fill=(240, 215, 215, 255), width=6)
        E(d, 450, 72, 62, 58, (255, 255, 255, 255), w=7)
        E(d, 432, 56, 18, 14, (235, 240, 250, 255), w=0)
    if costume == "elbow":  # sneezing INTO his elbow: arm (with yellow mitten) across the muzzle
        arm = Image.new("RGBA", (900, 1000), (0, 0, 0, 0))
        ad = ImageDraw.Draw(arm)
        E(ad, 620, 700, 62, 120, FUR)                              # upper arm from the shoulder
        E(ad, 470, 548, 205, 64, FUR)                              # forearm across the muzzle
        E(ad, 600, 600, 70, 70, FUR, w=0)                          # the elbow bend
        E(ad, 268, 520, 66, 58, (255, 210, 70, 255))               # mitten at the far side
        ad.rounded_rectangle([318, 488, 352, 556], 10, fill=(255, 255, 255, 255), outline=OUT, width=5)
        im.alpha_composite(arm)
        d = ImageDraw.Draw(im)
        for (x, y, r) in ((700, 470, 16), (735, 520, 12), (690, 560, 10)):   # little sneeze puffs
            E(d, x, y, r, r, (255, 255, 255, 230), ol=(200, 215, 235, 255), w=4)
    if costume == "bighat":  # Mama's big purple hat, slipped down over Pip's eyes (funny moment)
        PUR, PL = (170, 120, 215, 255), (200, 160, 240, 255)
        d.chord([150, 30, 750, 900], 180, 360, fill=PUR, outline=OUT, width=9)
        d.rounded_rectangle([110, 380, 790, 470], 40, fill=PL, outline=OUT, width=9)
        for (x, y) in ((300, 300), (420, 210), (560, 280)):
            for a in range(5):
                ang = a * 2 * math.pi / 5
                E(d, x + 26 * math.cos(ang), y + 26 * math.sin(ang), 20, 20, (255, 200, 220, 255), w=4)
            E(d, x, y, 14, 14, (255, 225, 110, 255), w=4)
        E(d, 450, 46, 46, 40, (255, 255, 255, 255), w=7)
    if costume == "snowy":  # ep024: snow on top of his hat, on his ears and back, flakes on his brown ears
        SN, SO = (255, 255, 255, 255), (150, 180, 225, 255)
        cap = ((450, 70, 125, 55), (370, 112, 72, 36), (532, 116, 72, 34), (450, 120, 110, 30))
        for (x, y, rx, ry) in cap:
            E(d, x, y, rx + 6, ry + 6, SO, w=0)
        for (x, y, rx, ry) in cap:
            E(d, x, y, rx, ry, SN, w=0)
        E(d, 420, 52, 30, 14, (235, 244, 255, 255), w=0)
        for (x, y) in ((205, 420), (695, 420), (250, 520), (650, 530)):
            _flake(d, x, y, 30, w=6)
        for (x, y, r) in ((610, 700, 24),):
            E(d, x, y, r * 1.3, r, SN, ol=SO, w=5)
    if costume == "flakenose":  # ep030: a big snowflake lands right on Pip's warm nose (it tickles!)
        _flake(d, 450, 450, 50, w=10)
    if costume == "drip":  # ep030: the snowflake melted - a shiny water drop hangs off his nose (funny)
        E(d, 450, 470, 26, 16, (255, 120, 140, 110), w=0)
        d.polygon([(450, 470), (428, 525), (472, 525)], fill=(150, 205, 250, 255))
        E(d, 450, 530, 26, 26, (150, 205, 250, 255), ol=(80, 140, 220, 255), w=6)
        d.polygon([(450, 468), (429, 522), (471, 522)], fill=(150, 205, 250, 255))
        E(d, 441, 524, 8, 9, (255, 255, 255, 255), w=0)
    if costume == "soapy":  # washing paws: soap foam on both paws + a few bubbles
        for side in (-1, 1):
            for (dx, dy, r) in ((0, 0, 58), (-40, -30, 40), (40, -36, 42), (-20, 45, 38), (35, 40, 36), (0, -70, 30)):
                E(d, 450 + side * 128 + dx, 880 + dy, r, r * 0.92, (255, 255, 255, 255), ol=(170, 200, 230, 255), w=5)
        for (x, y, r) in ((200, 760, 26), (720, 740, 22), (170, 660, 16), (760, 650, 18)):
            E(d, x, y, r, r, (235, 248, 255, 200), ol=(170, 200, 230, 255), w=4)
    if costume == "shiver":  # ep028: chilly Pip (no hat): wobbly shiver lines, a frosty puff, rosy nose tip
        for side in (-1, 1):
            for k, yy in enumerate((330, 470, 610)):
                x0 = 450 + side * (300 + k * 18)
                pts = [(x0 + side * 14 * (j % 2), yy + j * 22) for j in range(6)]
                d.line(pts, fill=(120, 175, 240, 255), width=9, joint="curve")
        for (x, y, r) in ((560, 600, 22), (610, 570, 28), (670, 535, 34)):
            E(d, x, y, r, r * 0.8, (250, 252, 255, 230), ol=(180, 205, 240, 255), w=4)
        E(d, 450, 470, 22, 14, (255, 120, 140, 160), w=0)
    if costume == "wrapped":  # ep028: funny - Mama's long green scarf wound round and round up to his eyes
        G, GL = (95, 185, 120, 255), (150, 220, 165, 255)
        d.polygon([(600, 640), (690, 640), (720, 930), (620, 930)], fill=G, outline=OUT, width=7)
        for yy in (720, 820):
            d.line([(612, yy), (708, yy)], fill=GL, width=14)
        for k in range(5):
            d.line([(628 + k * 22, 930), (630 + k * 22, 975)], fill=G, width=10)
        for k, (yy, ww) in enumerate(((655, 230), (590, 245), (520, 245), (462, 225))):
            d.rounded_rectangle([450 - ww, yy - 40, 450 + ww, yy + 40], 38, fill=G if k % 2 == 0 else (110, 198, 135, 255), outline=OUT, width=8)
            for xx in range(450 - ww + 40, 450 + ww - 20, 70):
                d.line([(xx, yy - 30), (xx + 12, yy + 30)], fill=GL, width=10)
    return finish(im, (int(h * W / H), h))


def feather_down(eyes="open", m=0, h=150):
    """ep028: a soft fluffy down feather (what keeps ducks warm under their outer feathers). No voice."""
    W, H = 420, 700
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(3)
    spine = [(210 + 40 * math.sin(t / 10 * 2.4), 640 - t * 58) for t in range(11)]
    for i, (x, y) in enumerate(spine[1:], 1):
        w = 150 * math.sin(i / 11 * math.pi) + 30
        for side in (-1, 1):
            for k in range(3):
                ex = x + side * w * rnd.uniform(0.8, 1.05)
                ey = y - rnd.uniform(10, 60)
                d.line([(x, y), ((x + ex) / 2 + side * 10, (y + ey) / 2 - 18), (ex, ey)], fill=(255, 238, 170, 255), width=26, joint="curve")
    for i, (x, y) in enumerate(spine[1:], 1):
        w = 150 * math.sin(i / 11 * math.pi) + 30
        for side in (-1, 1):
            ex = x + side * w * 0.7
            d.line([(x, y), (ex, y - 40)], fill=(255, 250, 225, 255), width=12)
    d.line(spine, fill=(215, 170, 110, 255), width=12, joint="curve")
    return finish(im, (int(h * W / H), h))


def yarn(eyes="open", m=0, h=150):
    W = H = 400
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    E(d, 200, 200, 170, 170, (255, 130, 180, 255))
    for k in range(-3, 4):
        d.arc([60 + k * 10, 60 - k * 25, 340 + k * 10, 340 + k * 25], 200, 340, fill=(230, 90, 150, 255), width=8)
    d.arc([40, 150, 360, 520], 250, 300, fill=(230, 90, 150, 255), width=8)
    d.line([300, 330, 390, 390], fill=(230, 90, 150, 255), width=9)
    return finish(im, (h, h))


def _pumpkin_body(d, cx, cy, rx, ry, col=(255, 150, 50, 255), rib=(235, 120, 35, 255)):
    """Round cartoon pumpkin made of overlapping lobes."""
    for k, f in ((-2, 0.55), (2, 0.55), (-1, 0.75), (1, 0.75), (0, 0.6)):
        E(d, cx + k * rx * 0.24, cy, rx * f, ry, col)
    for k in (-1, 1):
        d.arc([cx + k * rx * 0.24 - rx * 0.2, cy - ry * 0.95, cx + k * rx * 0.24 + rx * 0.2, cy + ry * 0.95], 100 if k < 0 else -80, 260 if k < 0 else 80, fill=rib, width=6)


def _stem(d, cx, top, s):
    d.polygon([(cx - 22 * s, top + 10 * s), (cx - 12 * s, top - 60 * s), (cx + 18 * s, top - 70 * s), (cx + 22 * s, top + 10 * s)],
              fill=(110, 150, 70, 255), outline=OUT, width=6)
    E(d, cx + 70 * s, top - 30 * s, 55 * s, 26 * s, (120, 190, 90, 255), w=6)
    d.arc([cx - 60 * s, top - 80 * s, cx + 10 * s, top - 10 * s], 180, 320, fill=(110, 170, 80, 255), width=7)


def pumpkin(eyes="open", m=0, h=150, face=None):
    W, H = 600, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _pumpkin_body(d, 300, 320, 260, 185)
    _stem(d, 300, 145, 1.0)
    if face == "smile":
        dark = (120, 55, 30, 255)
        glow = (255, 220, 110, 255)
        for side in (-1, 1):
            d.polygon([(300 + side * 95, 250), (300 + side * 55, 320), (300 + side * 135, 320)], fill=glow, outline=dark, width=6)
        d.chord([180, 300, 420, 450], 15, 165, fill=glow, outline=dark, width=6)
        d.rectangle([285, 400, 315, 440], fill=(255, 150, 50, 255))
    return finish(im, (int(h * W / H), h))


PUMPKIN_COLS = {"orange": ((255, 150, 50, 255), (235, 120, 35, 255)), "yellow": ((255, 214, 80, 255), (232, 180, 50, 255)),
                "white": ((252, 244, 228, 255), (225, 212, 190, 255)), "green": ((150, 205, 110, 255), (115, 170, 85, 255)),
                "coral": ((255, 128, 100, 255), (232, 98, 78, 255))}


def painted_pumpkin(eyes="open", m=0, h=150, col="orange", face="happy"):
    """Little pumpkin with a face PAINTED on (no carving): happy, sleepy, silly, surprised, giggle."""
    W, H = 600, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, r = PUMPKIN_COLS[col]
    _pumpkin_body(d, 300, 320, 260, 185, c, r)
    _stem(d, 300, 145, 1.0)
    P = (70, 45, 55, 255)
    ex, ey, er = 95, 290, 30
    if face in ("happy", "surprised"):
        for sd in (-1, 1):
            rr = er * (1.25 if face == "surprised" else 1.0)
            E(d, 300 + sd * ex, ey, rr, rr * 1.2, P, w=0)
            E(d, 300 + sd * ex + rr * 0.3, ey - rr * 0.4, rr * 0.33, rr * 0.33, (255, 255, 255, 255), w=0)
    elif face in ("sleepy", "giggle"):
        for sd in (-1, 1):
            if face == "sleepy":
                d.arc([300 + sd * ex - 38, ey - 25, 300 + sd * ex + 38, ey + 25], 20, 160, fill=P, width=11)
            else:
                d.arc([300 + sd * ex - 38, ey - 15, 300 + sd * ex + 38, ey + 40], 200, 340, fill=P, width=11)
    elif face == "silly":
        E(d, 300 - ex, ey, er, er * 1.2, P, w=0)
        E(d, 300 - ex + 9, ey - 12, 10, 10, (255, 255, 255, 255), w=0)
        d.line([300 + ex - 36, ey - 18, 300 + ex + 30, ey], fill=P, width=11)
        d.line([300 + ex - 36, ey + 18, 300 + ex + 30, ey], fill=P, width=11)
    # pink painted cheeks
    for sd in (-1, 1):
        E(d, 300 + sd * 165, 355, 38, 22, (255, 150, 170, 255), w=0)
    if face == "happy":
        d.arc([215, 300, 385, 420], 20, 160, fill=P, width=12)
    elif face == "sleepy":
        E(d, 300, 385, 22, 26, P, w=0)
        for k, (zx, zy, zs) in enumerate(((430, 170, 1.0), (480, 120, 0.7))):
            z = 36 * zs
            d.line([zx, zy, zx + z, zy, zx, zy + z, zx + z, zy + z], fill=(120, 110, 200, 255), width=8)
    elif face == "silly":
        d.chord([220, 320, 380, 420], 0, 180, fill=P)
        E(d, 315, 418, 34, 30, (250, 120, 150, 255), ol=P, w=6)
    elif face == "surprised":
        E(d, 300, 392, 30, 36, P, w=0)
    elif face == "giggle":
        d.chord([215, 320, 385, 440], 0, 180, fill=P)
        E(d, 300, 412, 34, 16, (250, 120, 150, 255), w=0)
    return finish(im, (int(h * W / H), h))


def pumpkin_suit(eyes="open", m=0, h=420):
    """A friend dressed up in a big pumpkin costume (Pip inside: puppy feet, waggy tail, peeking eyes)."""
    W, H = 1000, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    FUR = (238, 190, 120, 255)
    d.arc([740, 430, 950, 640], 140, 330, fill=OUT, width=52)       # waggy tail peeking out
    d.arc([740, 430, 950, 640], 140, 330, fill=FUR, width=38)
    for side in (-1, 1):
        E(d, 450 + side * 110, 950, 85, 44, FUR)
        E(d, 450 + side * 110, 958, 50, 22, (255, 243, 225, 255), w=0)
    _pumpkin_body(d, 450, 600, 340, 320)
    _stem(d, 450, 285, 1.5)
    # peek window with eyes
    E(d, 450, 520, 210, 105, (238, 190, 120, 255), ol=(150, 75, 30, 255), w=10)
    for side in (-1, 1):
        eye(d, 450 + side * 90, 515, 44, eyes)
    cheeks(im, [(320, 560), (580, 560)], 40, 22)
    d = ImageDraw.Draw(im)
    E(d, 450, 552, 26, 18, (70, 45, 50, 255), w=0)
    # costume smile (opens when talking)
    if m == 0:
        d.arc([360, 640, 540, 740], 15, 165, fill=(150, 75, 30, 255), width=12)
    else:
        hh = 30 + 18 * m
        d.chord([370, 670 - hh, 530, 690 + hh], 0, 180, fill=(150, 50, 70, 255), outline=(150, 75, 30, 255), width=8)
    return finish(im, (int(h * W / H), h))


def autumn_tree(d, W, H, x, ground, s=1.0, cols=((255, 160, 60), (245, 110, 70), (255, 205, 80)), sw=None):
    sw = sw or s
    d.rectangle([x - W * 0.03 * sw, H * (ground - 0.55 * s), x + W * 0.03 * sw, H * ground], fill=(130, 85, 60))
    for i, (dx, dy, r) in enumerate(((0, 0.62, 0.12), (-0.08, 0.52, 0.09), (0.08, 0.52, 0.09), (0, 0.45, 0.1), (-0.05, 0.7, 0.08), (0.06, 0.68, 0.08))):
        cx, cy, rr = x + dx * W * sw, H * (ground - dy * s), r * W * sw
        d.ellipse([cx - rr, cy - rr * 0.85, cx + rr, cy + rr * 0.85], fill=cols[i % len(cols)])


def sunflower(d, x, ground, H, s=1.0):
    d.line([x, ground, x, ground - H * 0.42 * s], fill=(90, 160, 80), width=int(14 * s))
    d.ellipse([x - 70 * s, ground - H * 0.27 * s, x - 5, ground - H * 0.23 * s], fill=(110, 185, 95))
    cy = ground - H * 0.45 * s
    for k in range(14):
        a = k * math.pi * 2 / 14
        px, py = x + math.cos(a) * 62 * s, cy + math.sin(a) * 62 * s
        d.ellipse([px - 30 * s, py - 30 * s, px + 30 * s, py + 30 * s], fill=(255, 205, 40))
    d.ellipse([x - 45 * s, cy - 45 * s, x + 45 * s, cy + 45 * s], fill=(150, 95, 50))


def rose_bush(d, x, ground, H, s=1.0):
    for dx, dy, r in ((0, 0.10, 0.11), (-0.09, 0.06, 0.08), (0.09, 0.06, 0.08)):
        cx, cy, rr = x + dx * H, ground - dy * H * s, r * H * s
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr * 0.7], fill=(80, 160, 90))
    rnd = random.Random(int(x))
    for _ in range(9):
        fx, fy = x + rnd.uniform(-0.15, 0.15) * H * s, ground - rnd.uniform(0.04, 0.19) * H * s
        r = 0.022 * H * s
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(235, 60, 80))
        d.ellipse([fx - r * 0.45, fy - r * 0.45, fx + r * 0.45, fy + r * 0.45], fill=(200, 35, 60))


def cricket(eyes="open", m=0, h=150):
    """Tiny friendly cricket: round green body, big head, curly antennae, little legs."""
    W, H = 900, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    G, LG, DG = (130, 205, 95, 255), (190, 235, 150, 255), (95, 165, 70, 255)
    # back jumping legs
    for x0 in (560, 640):
        d.line([x0, 560, x0 + 110, 420, x0 + 150, 690], fill=OUT, width=34, joint="curve")
        d.line([x0, 560, x0 + 110, 420, x0 + 150, 690], fill=DG, width=20, joint="curve")
    # little front legs
    for x0 in (330, 420):
        d.line([x0, 600, x0 - 20, 700], fill=OUT, width=24)
        d.line([x0, 600, x0 - 20, 700], fill=DG, width=12)
    E(d, 530, 540, 230, 150, G)                       # body
    E(d, 560, 470, 170, 70, DG, w=5)                  # folded wings
    d.line([440, 470, 690, 470], fill=(80, 140, 60, 255), width=5)
    # antennae
    d.arc([120, 20, 380, 300], 200, 300, fill=OUT, width=10)
    d.arc([200, -20, 470, 260], 210, 300, fill=OUT, width=10)
    E(d, 140, 115, 18, 18, (255, 220, 110, 255), w=4)
    E(d, 235, 55, 18, 18, (255, 220, 110, 255), w=4)
    E(d, 310, 430, 200, 185, G)                       # head
    E(d, 310, 500, 120, 70, LG, w=0)
    for side in (-1, 1):
        eye(d, 310 + side * 78, 400, 42, eyes)
    cheeks(im, [(200, 490), (420, 490)], 36, 20)
    d = ImageDraw.Draw(im)
    mouth(d, 310, 500, 0.7, m)
    return finish(im, (int(h * W / H), h))


def frog(eyes="open", m=0, h=200):
    """Cute little green frog with big eyes on top and a wide smile."""
    W, H = 900, 820
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    G, LG, DG = (120, 200, 110, 255), (205, 240, 170, 255), (95, 170, 90, 255)
    for side in (-1, 1):                              # back legs
        E(d, 450 + side * 270, 690, 150, 95, DG)
        E(d, 450 + side * 330, 775, 95, 34, G)
    E(d, 450, 560, 300, 230, G)                       # body
    E(d, 450, 630, 190, 150, LG, w=0)
    for side in (-1, 1):                              # front feet
        E(d, 450 + side * 120, 780, 70, 32, G)
    E(d, 450, 380, 320, 200, G)                       # head
    for side in (-1, 1):                              # eye bumps
        E(d, 450 + side * 165, 220, 115, 110, G)
        E(d, 450 + side * 165, 225, 82, 80, (255, 255, 255, 255), w=0)
        eye(d, 450 + side * 165, 230, 46, eyes)
    cheeks(im, [(250, 430), (650, 430)], 52, 30)
    d = ImageDraw.Draw(im)
    for side in (-1, 1):
        E(d, 450 + side * 30, 360, 8, 6, (70, 120, 65, 255), w=0)
    if m == 0:
        d.arc([300, 340, 600, 470], 25, 155, fill=OUT, width=10)
    else:
        hh = 30 + 26 * m
        d.chord([310, 420 - hh * 0.3, 590, 430 + hh], 0, 180, fill=(150, 50, 70, 255), outline=OUT, width=8)
        E(d, 450, 425 + hh * 0.8, 60, hh * 0.25, (245, 130, 150, 255), w=0)
    return finish(im, (int(h * W / H), h))


def ball(eyes="open", m=0, h=150):
    """Pip's red play ball: a big CIRCLE."""
    W = H = 400
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    E(d, 200, 200, 180, 180, (240, 80, 80, 255), w=9)
    d.arc([40, 90, 360, 330], 200, 340, fill=(255, 255, 255, 255), width=26)
    d.arc([40, 70, 360, 310], 20, 160, fill=(255, 210, 90, 255), width=26)
    E(d, 120, 110, 34, 22, (255, 255, 255, 200), w=0)
    return finish(im, (h, h))


def block(eyes="open", m=0, h=150):
    """A blue toy block: a SQUARE with a yellow star."""
    W = H = 400
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 380, 380], 26, fill=(95, 160, 240, 255), outline=OUT, width=10)
    d.rounded_rectangle([55, 55, 345, 345], 18, outline=(170, 210, 255, 255), width=10)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = 110 if k % 2 == 0 else 46
        pts.append((200 + r * math.cos(a), 210 + r * math.sin(a)))
    d.polygon(pts, fill=(255, 215, 80, 255), outline=OUT, width=7)
    return finish(im, (h, h))


def sandwich(eyes="open", m=0, h=150):
    """A triangle jam sandwich: a TRIANGLE."""
    W, H = 460, 400
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tri = [(230, 28), (24, 376), (436, 376)]
    d.polygon(tri, fill=(225, 165, 95, 255))
    d.line(tri + [tri[0]], fill=OUT, width=12, joint="curve")
    d.polygon([(230, 82), (72, 350), (388, 350)], fill=(255, 246, 225, 255))
    for (x, y, r) in ((230, 255, 62), (180, 300, 40), (285, 300, 44), (230, 315, 40)):
        E(d, x, y, r, r * 0.8, (235, 90, 120, 255), w=0)
    E(d, 212, 238, 14, 10, (255, 170, 190, 255), w=0)
    return finish(im, (int(h * W / H), h))


def pillow(eyes="open", m=0, h=150, col=(255, 150, 180)):
    """A soft square cushion with corner tufts and a button (prop)."""
    W, H = 460, 380
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dark = tuple(max(0, int(c * 0.82)) for c in col)
    for (x, y) in ((40, 40), (420, 40), (40, 340), (420, 340)):
        E(d, x, y, 34, 34, col + (255,), w=7)
    d.rounded_rectangle([30, 30, 430, 350], 90, fill=col + (255,), outline=OUT, width=9)
    d.rounded_rectangle([80, 75, 380, 305], 70, outline=dark + (255,), width=6)
    E(d, 230, 190, 20, 20, dark + (255,), w=5)
    E(d, 150, 110, 40, 18, (255, 255, 255, 110), w=0)
    return finish(im, (int(h * W / H), h))


def swing_set(d, W, H, x, ground, s):
    """A-frame swing set (triangle legs) with a little seat."""
    top, half = H * (ground - 0.36 * s), H * 0.17 * s
    col = (235, 120, 110)
    for cx in (x - H * 0.2 * s, x + H * 0.2 * s):
        d.line([(cx, top), (cx - half * 0.7, H * ground)], fill=col, width=int(16 * s) + 2)
        d.line([(cx, top), (cx + half * 0.7, H * ground)], fill=col, width=int(16 * s) + 2)
    d.line([(x - H * 0.22 * s, top), (x + H * 0.22 * s, top)], fill=(240, 175, 90), width=int(18 * s) + 2)
    for k in (-1, 1):
        d.line([(x + k * H * 0.06 * s, top), (x + k * H * 0.06 * s, H * (ground - 0.1 * s))], fill=(150, 120, 110), width=int(5 * s) + 2)
    d.rounded_rectangle([x - H * 0.08 * s, H * (ground - 0.11 * s), x + H * 0.08 * s, H * (ground - 0.085 * s)], 8, fill=(120, 190, 240))


def snail(eyes="open", m=0, h=150):
    """Tiny friendly snail: pastel swirl shell, two eye stalks, little smile (prop, slow)."""
    W, H = 760, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    BODY, SH, SH2 = (200, 230, 150, 255), (255, 185, 140, 255), (245, 140, 120, 255)
    d.rounded_rectangle([60, 400, 700, 520], 60, fill=BODY, outline=OUT, width=8)
    for side in (0, 1):  # eye stalks
        sx = 560 + side * 90
        d.line([sx, 410, sx + 20 * (side * 2 - 1) + 10, 150], fill=OUT, width=26)
        d.line([sx, 410, sx + 20 * (side * 2 - 1) + 10, 150], fill=BODY, width=14)
        E(d, sx + 20 * (side * 2 - 1) + 10, 140, 52, 52, (255, 255, 255, 255))
        eye(d, sx + 20 * (side * 2 - 1) + 10, 145, 28, eyes)
    E(d, 300, 290, 210, 200, SH, w=9)
    pts = []
    for k in range(120):
        a = k / 120 * math.pi * 4.2
        r = 175 * (1 - k / 135)
        pts.append((300 + r * math.cos(a), 300 + r * math.sin(a)))
    d.line(pts, fill=SH2, width=22, joint="curve")
    E(d, 220, 190, 40, 24, (255, 235, 220, 200), w=0)
    cheeks(im, [(660, 470)], 26, 16)
    d = ImageDraw.Draw(im)
    if m == 0:
        d.arc([580, 430, 680, 495], 20, 160, fill=OUT, width=8)
    else:
        d.chord([590, 445, 680, 470 + 14 * m], 0, 180, fill=(150, 50, 70, 255), outline=OUT, width=6)
    return finish(im, (int(h * W / H), h))


def basket(eyes="open", m=0, h=150):
    """Wicker picnic basket with a red-checked cloth and a handle (prop)."""
    W, H = 560, 460
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.arc([110, 20, 450, 330], 180, 360, fill=OUT, width=34)
    d.arc([110, 20, 450, 330], 180, 360, fill=(205, 150, 90, 255), width=20)
    d.polygon([(40, 180), (520, 180), (470, 440), (90, 440)], fill=(225, 170, 105, 255))
    for k in range(1, 5):
        y = 180 + k * 52
        d.line([(40 + k * 10, y), (520 - k * 10, y)], fill=(190, 130, 75, 255), width=6)
    d.line([(40, 180), (520, 180), (470, 440), (90, 440), (40, 180)], fill=OUT, width=9, joint="curve")
    for i in range(6):  # checked cloth peeking out
        c = (240, 90, 100, 255) if i % 2 == 0 else (255, 255, 255, 255)
        d.polygon([(70 + i * 70, 180), (140 + i * 70, 180), (130 + i * 70, 140), (80 + i * 70, 140)], fill=c, outline=OUT)
    E(d, 380, 135, 40, 38, (230, 60, 70, 255), w=6)  # apple
    d.line([380, 98, 388, 78], fill=(110, 78, 60, 255), width=7)
    return finish(im, (int(h * W / H), h))


def bell(eyes="open", m=0, h=150):
    """Mimi's little golden collar bell with a pink bow (prop, no voice)."""
    W, H = 420, 440
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for s in (-1, 1):  # pink bow on top
        d.polygon([(210, 70), (210 + s * 120, 15), (210 + s * 120, 125)], fill=(255, 120, 170, 255), outline=OUT, width=7)
    E(d, 210, 70, 30, 28, (255, 150, 190, 255), w=6)
    E(d, 210, 270, 165, 155, (255, 210, 70, 255), w=8)          # round bell
    d.arc([70, 140, 350, 400], 200, 250, fill=(255, 245, 190, 255), width=18)  # shine
    d.line([60, 285, 360, 285], fill=(220, 160, 40, 255), width=10)
    d.ellipse([175, 320, 245, 380], fill=OUT)                    # slot
    d.rectangle([200, 260, 220, 330], fill=OUT)
    E(d, 120, 230, 18, 18, (255, 255, 240, 255), w=0)            # sparkle dot
    return finish(im, (int(h * W / H), h))




def slide(d, W, H, x, ground, s):
    """Little playground slide: ladder on the right, platform, wavy yellow chute down to the left.
    Platform top (where a friend can stand) is at y = ground - 0.26*s (fraction of H), centre x."""
    top = H * (ground - 0.26 * s)
    pw = H * 0.075 * s
    leg = (120, 170, 235)
    for lx in (x - pw, x + pw):  # posts
        d.rectangle([lx - 8 * s, top, lx + 8 * s, H * ground], fill=leg)
    for k in range(1, 6):  # ladder rungs
        yy = top + k * (H * ground - top) / 6
        d.line([x - pw, yy, x + pw, yy], fill=(250, 250, 255), width=int(9 * s) + 2)
    d.rounded_rectangle([x - pw - 14 * s, top - 14 * s, x + pw + 14 * s, top + 10 * s], 8, fill=(240, 120, 130))
    for lx in (x - pw - 6 * s, x + pw + 6 * s):  # little rails
        d.line([lx, top - 70 * s, lx, top], fill=(240, 120, 130), width=int(10 * s) + 2)
    d.line([x - pw - 6 * s, top - 70 * s, x + pw + 6 * s, top - 70 * s], fill=(240, 120, 130), width=int(10 * s) + 2)
    sx0, sx1 = x - pw, x - pw - H * 0.3 * s
    pts_top, pts_bot = [], []
    for t in np.linspace(0, 1, 30):
        xx = sx0 + (sx1 - sx0) * t
        yy = top + (H * ground - 10 - top) * (t * t * (3 - 2 * t))
        pts_top.append((xx, yy - 16 * s)); pts_bot.append((xx, yy + 16 * s))
    d.polygon(pts_top + pts_bot[::-1], fill=(255, 210, 80))
    d.line(pts_top, fill=(240, 170, 50), width=int(8 * s) + 2)


LEAF_COLS = {"red": ((235, 80, 70, 255), (190, 50, 50, 255)), "orange": ((255, 150, 50, 255), (220, 110, 30, 255)),
             "yellow": ((255, 210, 70, 255), (220, 170, 40, 255)), "brown": ((185, 120, 75, 255), (140, 85, 50, 255))}


def _leaf_pts(cx, cy, L, wdt, rot):
    """Maple-ish rounded leaf outline (5 soft lobes) centred at cx, cy, length L, rotated rot rad."""
    pts = []
    for k in range(80):
        a = k / 80 * 2 * math.pi
        r = 1 + 0.22 * math.cos(5 * a) ** 2 * (1 if math.sin(a) < 0.6 else 0.3)
        px, py = math.cos(a) * wdt * r, math.sin(a) * L * 0.5 * r
        pts.append((cx + px * math.cos(rot) - py * math.sin(rot), cy + px * math.sin(rot) + py * math.cos(rot)))
    return pts


def _leaf(d, cx, cy, L, col, rot=0.0, ol=True):
    fill, vein = LEAF_COLS[col]
    d.polygon(_leaf_pts(cx, cy, L, L * 0.42, rot), fill=fill, outline=OUT if ol else None, width=max(2, int(L / 30)) if ol else 1)
    ex, ey = math.sin(-rot) * L * 0.5, math.cos(rot) * L * 0.5
    d.line([cx - ex * 0.8, cy - ey * 0.8, cx + ex * 1.15, cy + ey * 1.15], fill=vein, width=max(2, int(L / 22)))


def leaf(eyes="open", m=0, h=150, col="red"):
    """One big autumn leaf (prop, no voice) in red / orange / yellow / brown."""
    W, H = 420, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([210, 430, 225, 505], fill=OUT, width=16)
    d.line([210, 430, 225, 505], fill=LEAF_COLS[col][1], width=8)
    _leaf(d, 210, 240, 380, col, 0.0)
    E(d, 150, 170, 26, 16, (255, 255, 255, 120), w=0)  # soft shine
    return finish(im, (int(h * W / H), h))


def leafpile(eyes="open", m=0, h=150):
    """Big soft mound of colourful autumn leaves. Draw it AFTER a character in the cast list to put
    that friend IN the pile (only the head peeks out)."""
    W, H = 1100, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([20, 60, 1080, 1060], 180, 360, fill=(230, 140, 60, 255), outline=OUT, width=9)
    d.rectangle([28, 545, 1072, 560], fill=(230, 140, 60, 255))
    rnd = random.Random(11)
    cols = ["red", "orange", "yellow", "brown", "orange", "yellow"]
    for i in range(70):
        a = rnd.uniform(math.pi * 1.04, math.pi * 1.96)
        rr = rnd.uniform(0.25, 0.97)
        cx, cy = 550 + math.cos(a) * 520 * rr, 560 + math.sin(a) * 490 * rr
        _leaf(d, cx, cy, rnd.uniform(70, 110), cols[i % 6], rnd.uniform(0, 6.28))
    return finish(im, (int(h * W / H), h))


def rake(eyes="open", m=0, h=150):
    """Grown-up's wooden leaf rake, standing up (prop). Mama does the raking."""
    W, H = 300, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([135, 20, 165, 820], 14, fill=(200, 145, 95, 255), outline=OUT, width=6)
    d.polygon([(150, 800), (20, 900), (280, 900)], fill=(120, 190, 120, 255), outline=OUT, width=6)
    for k in range(7):
        x = 30 + k * 40
        d.rounded_rectangle([x - 7, 890, x + 7, 985], 6, fill=(120, 190, 120, 255), outline=OUT, width=4)
    return finish(im, (int(h * W / H), h))



TB_COLS = {"lavender": ((190, 155, 245), "cloud"), "pink": ((255, 140, 180), "heart"),
           "blue": ((100, 170, 245), "star"), "yellow": ((255, 205, 70), "dot")}


def toothbrush(eyes="open", m=0, h=150, col="lavender", paste=False):
    """A child's toothbrush standing up: coloured handle with a little sticker, soft white bristles.
    lavender+cloud = Lulu, pink+heart = Honey, blue+star = Pip, yellow+dot = Dotty."""
    W, H = 200, 620
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, deco = TB_COLS[col]
    dark = tuple(int(v * 0.8) for v in c)
    if paste:  # a tiny pea-sized dab of toothpaste
        E(d, 100, 40, 34, 28, (235, 250, 248, 255), w=6)
        E(d, 100, 34, 20, 9, (150, 225, 210, 255), w=0)
    # bristles: one soft tuft block with bumpy top and blue stripes
    d.rounded_rectangle([36, 78, 164, 172], 16, fill=(255, 255, 255, 255), outline=OUT, width=6)
    for i in range(5):
        E(d, 49 + i * 25.5, 80, 15, 13, (255, 255, 255, 255), w=0)
    d.arc([34, 64, 166, 100], 180, 360, fill=None, width=0)
    for x in (68, 100, 132):
        d.line([x, 92, x, 160], fill=(170, 220, 245, 255), width=9)
    d.rounded_rectangle([34, 160, 166, 230], 26, fill=c + (255,), outline=OUT, width=8)       # head
    d.rounded_rectangle([70, 215, 130, 600], 30, fill=c + (255,), outline=OUT, width=8)       # handle
    d.rounded_rectangle([82, 470, 118, 585], 18, fill=dark + (255,))                         # grip
    cx, cy = 100, 340
    if deco == "cloud":
        for dx, dy, r in ((-16, 6, 18), (0, -8, 22), (17, 6, 18)):
            E(d, cx + dx, cy + dy, r, r, (255, 255, 255, 255), w=0)
    elif deco == "heart":
        E(d, cx - 11, cy - 6, 15, 15, (255, 255, 255, 255), w=0); E(d, cx + 11, cy - 6, 15, 15, (255, 255, 255, 255), w=0)
        d.polygon([(cx - 25, cy - 1), (cx + 25, cy - 1), (cx, cy + 26)], fill=(255, 255, 255, 255))
    elif deco == "star":
        d.polygon(star_pts(cx, cy, 26), fill=(255, 235, 120, 255))
    else:
        E(d, cx, cy, 16, 16, (255, 255, 255, 255), w=0)
    d.line([88, 250, 88, 300], fill=(255, 255, 255, 150), width=6)
    return finish(im, (int(h * W / H), h))


def toothpaste(eyes="open", m=0, h=150):
    """A plain kids' toothpaste tube (no brand): white tube, mint stripe, star, round cap."""
    W, H = 480, 260
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(40, 40), (380, 70), (380, 190), (40, 220)], fill=(255, 255, 255, 255), outline=OUT, width=8)
    d.rectangle([22, 32, 52, 228], fill=(200, 235, 230, 255), outline=OUT, width=7)
    d.polygon([(120, 110), (380, 112), (380, 148), (120, 150)], fill=(140, 220, 200, 255))
    d.polygon(star_pts(215, 130, 34), fill=(255, 200, 90, 255), outline=OUT, width=4)
    d.rounded_rectangle([380, 92, 456, 168], 18, fill=(150, 210, 245, 255), outline=OUT, width=7)
    return finish(im, (int(h * W / H), h))


def _foam(im):
    """Soft white toothpaste-foam bubbles around a mouth area of a character image (in-place)."""
    d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    for (x, y, r) in ((372, 548, 36), (412, 592, 30), (500, 592, 32), (538, 552, 34), (330, 512, 22),
                      (456, 612, 26), (578, 512, 22), (300, 560, 18), (612, 562, 16)):
        E(d, x, y, r, r, (255, 255, 255, 245), ol=(170, 200, 215, 255), w=4)
        E(d, x - r * 0.35, y - r * 0.35, r * 0.25, r * 0.25, (210, 240, 255, 255), w=0)


def cloudy(eyes="open", m=0, h=300, full=True):
    """Cloudy: a small, sleepy, fluffy cloud friend (ep018). full=True: tummy heavy with raindrops."""
    W, H = 1000, 800
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    WHITE = (250, 250, 255, 255) if not full else (236, 240, 252, 255)
    puffs = [(500, 430, 250), (280, 470, 160), (720, 470, 160), (370, 300, 150), (630, 300, 150),
             (500, 230, 140), (160, 560, 105), (840, 560, 105), (500, 580, 210)]
    for (x, y, r) in puffs:
        E(d, x, y, r, r * 0.92, WHITE, w=8)
    for (x, y, r) in puffs:
        E(d, x, y, r - 8, r * 0.92 - 8, WHITE, w=0)
    if full:  # soft blue-grey tummy full of raindrops
        tum = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(tum).ellipse([220, 520, 780, 760], fill=(170, 190, 230, 150))
        tum = tum.filter(ImageFilter.GaussianBlur(28))
        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)
        for (x, y, r) in puffs:
            md.ellipse([x - r + 8, y - r * 0.92 + 8, x + r - 8, y + r * 0.92 - 8], fill=255)
        clear = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        clear.paste(tum, (0, 0), mask)
        im.alpha_composite(clear)
        d = ImageDraw.Draw(im)
        _drops(d, [(340, 660, 30), (470, 700, 27), (600, 675, 31), (720, 625, 24), (240, 600, 22)])
    else:  # light and happy: little sparkles
        for (x, y, r) in ((110, 300, 34), (900, 260, 30), (860, 120, 20), (150, 140, 22)):
            d.polygon(star_pts(x, y, r), fill=(255, 225, 110, 255), outline=OUT, width=5)
    for side in (-1, 1):
        eye(d, 500 + side * 105, 410, 40, eyes)
    cheeks(im, [(345, 485), (655, 485)], 50, 28)
    d = ImageDraw.Draw(im)
    mouth(d, 500, 480, 0.85, m)
    return finish(im, (int(h * W / H), h))


def flowerbed(eyes="open", m=0, h=150, thirsty=False):
    """Three garden flowers (red, yellow, blue) in a little soil bed; thirsty = drooping and sleepy."""
    W, H = 1200, 800
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cols = [((240, 80, 85, 255), (255, 150, 150, 255)), ((255, 205, 60, 255), (255, 235, 150, 255)),
            ((90, 150, 245, 255), (165, 200, 255, 255))]
    for i, (pet, light) in enumerate(cols):
        x0 = 260 + i * 340
        if thirsty:
            hx, hy = x0 + 120, 470
            pts = [(x0, 700), (x0, 560), (x0 + 15, 450), (x0 + 55, 390), (x0 + 100, 385), (hx, hy - 60)]
            for a, b in zip(pts, pts[1:]):
                d.line([a, b], fill=(90, 160, 80, 255), width=22)
                E(d, b[0], b[1], 11, 11, (90, 160, 80, 255), w=0)
            pet = tuple(int(v * 0.82) for v in pet[:3]) + (255,)
        else:
            hx, hy = x0, 250
            d.line([(x0, 700), (x0, hy)], fill=(90, 170, 80, 255), width=22)
        for side in (-1, 1):  # leaves
            lx = x0 + side * 55
            E(d, lx, 560, 60, 26, (110, 190, 95, 255), w=6)
        r = 78
        for k in range(6):
            a = k * math.pi / 3
            E(d, hx + math.cos(a) * r, hy + math.sin(a) * r, 58, 58, pet, w=6)
        E(d, hx, hy, 70, 70, (255, 240, 200, 255), w=6)
        ey = "closed" if thirsty else eyes
        for side in (-1, 1):
            eye(d, hx + side * 26, hy - 6, 13, ey)
        if thirsty:
            d.arc([hx - 20, hy + 22, hx + 20, hy + 40], 200, 340, fill=OUT, width=6)
        else:
            d.arc([hx - 22, hy + 6, hx + 22, hy + 36], 20, 160, fill=OUT, width=7)
    # soil bed
    d.rounded_rectangle([90, 660, 1110, 790], 60, fill=(150, 100, 70, 255), outline=OUT, width=7)
    for k in range(9):
        E(d, 160 + k * 110, 715, 16, 9, (120, 80, 55, 255), w=0)
    return finish(im, (int(h * W / H), h))


def on_swing(eyes="open", m=0, h=520, who=None, kw=None):
    """A friend sitting on a swing: two ropes from the top edge (the pivot on the beam) down to a wooden seat.
    The sprite's top-centre is the pivot, so render.py can rock it like a pendulum ("swing": degrees)."""
    W, H = 600, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    seat_y = 930
    ROPE = (150, 115, 100, 255)
    for rx in (95, 505):
        d.line([(rx, 0), (rx, seat_y)], fill=OUT, width=16)
        d.line([(rx, 0), (rx, seat_y)], fill=ROPE, width=9)
    if who:
        fn, ckw, frac = who
        ch = fn(eyes=eyes, m=m, h=int(H * frac), **(kw or ckw))
        im.alpha_composite(ch, (int(W / 2 - ch.width / 2), int(seat_y + 25 - ch.height)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, seat_y - 18, 540, seat_y + 30], 16, fill=(120, 190, 240, 255), outline=OUT, width=8)
    d.line([(80, seat_y - 2), (520, seat_y - 2)], fill=(175, 220, 250, 255), width=6)
    return finish(im, (int(h * W / H), h))


# ---------------------------------------------------------------- ep020: where animals sleep
def birdie(eyes="open", m=0, h=150, col=(120, 180, 245), belly=(255, 240, 215), puff=False):
    """Little round baby bird (no voice; sfx tweet). Colours: blue / pink / yellow."""
    W, H = 600, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dark = tuple(max(0, int(v * 0.8)) for v in col)
    # tail + feet
    d.polygon([(110, 330), (20, 260), (40, 360)], fill=dark + (255,), outline=OUT, width=7)
    for fx in (250, 350):
        d.line([fx, 480, fx, 540], fill=(245, 160, 60, 255), width=12)
        d.line([fx - 25, 545, fx + 25, 545], fill=(245, 160, 60, 255), width=12)
    if puff:  # ep028: feathers puffed up into a round fluffy ball to keep warm
        for k in range(22):
            a = k * 2 * math.pi / 22
            E(d, 300 + math.cos(a) * 232, 300 + math.sin(a) * 206, 44, 44, col + (255,), w=6)
        E(d, 300, 300, 240, 214, col + (255,), w=0)
        E(d, 310, 370, 165, 140, belly + (255,), w=0)
        for k in range(8):
            a = math.pi * (0.15 + k * 0.1)
            E(d, 310 + math.cos(a) * 150, 370 + math.sin(a) * 120, 26, 26, belly + (255,), w=0)
    else:
        E(d, 300, 300, 215, 200, col + (255,))
        E(d, 310, 360, 130, 115, belly + (255,), w=0)
    # head tuft
    for k, (dx, a) in enumerate(((-18, -0.4), (0, 0), (18, 0.4))):
        x0, y0 = 300 + dx, 112
        d.line([x0, y0, x0 + math.sin(a) * 50, y0 - 60], fill=col + (255,), width=16)
    # wing
    E(d, 140, 330, 70, 105, dark + (255,))
    for side in (-1, 1):
        eye(d, 300 + side * 75, 235, 34, eyes)
    cheeks(im, [(195, 300), (405, 300)], 34, 20)
    d = ImageDraw.Draw(im)
    op = 14 * m
    d.polygon([(268, 280), (332, 280), (300, 335 + op)], fill=(250, 170, 60, 255), outline=OUT, width=6)
    if m:
        d.line([272, 292, 328, 292], fill=OUT, width=5)
    return finish(im, (int(h * W / H), h))


def nest(eyes="open", m=0, h=150):
    """Cosy woven twig nest (front half). List it AFTER the birds in the cast so they sit IN it."""
    W, H = 900, 380
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([20, -260, 880, 370], 0, 180, fill=(170, 120, 75, 255), outline=OUT, width=9)
    d.rectangle([28, 50, 872, 58], fill=(170, 120, 75, 255))
    rnd = random.Random(5)
    for i in range(46):  # woven twigs
        y = rnd.uniform(70, 330)
        half = math.sqrt(max(0.0, 1 - ((y - 55) / 315) ** 2)) * 420
        x0 = 450 + rnd.uniform(-half, half * 0.3)
        L = rnd.uniform(90, 220)
        a = rnd.uniform(-0.35, 0.35)
        x1 = min(450 + half, x0 + L * math.cos(a))
        d.line([x0, y, x1, y + L * math.sin(a)], fill=rnd.choice([(130, 88, 55, 255), (200, 150, 95, 255), (150, 105, 65, 255)]), width=10)
    d.rounded_rectangle([10, 22, 890, 78], 28, fill=(190, 138, 88, 255), outline=OUT, width=8)  # rim
    for x in range(60, 860, 70):
        d.arc([x - 40, 26, x + 40, 74], 200, 340, fill=(140, 95, 60, 255), width=7)
    return finish(im, (int(h * W / H), h))


def burrow_front(eyes="open", m=0, h=150):
    """Grassy earth lip at the burrow door. List it AFTER the bunny so only the head peeks out."""
    W, H = 900, 300
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([0, 40, 900, 560], 180, 360, fill=(150, 108, 78, 255), outline=OUT, width=8)
    d.rectangle([8, 296, 892, 300], fill=(150, 108, 78, 255))
    d.chord([40, 70, 860, 520], 180, 360, fill=(120, 196, 100, 255))
    rnd = random.Random(9)
    for i in range(40):  # grass blades on top of the lip
        x = rnd.uniform(60, 840)
        top = 300 - math.sqrt(max(0.0, 1 - ((x - 450) / 410) ** 2)) * 225
        d.polygon([(x - 14, top + 30), (x + rnd.uniform(-20, 20), top - rnd.uniform(20, 55)), (x + 14, top + 30)], fill=(95, 175, 85, 255))
    for x, c in ((180, (255, 240, 120)), (700, (255, 180, 210)), (520, (255, 255, 255))):  # tiny flowers
        y = 300 - math.sqrt(max(0.0, 1 - ((x - 450) / 410) ** 2)) * 200
        for k in range(5):
            a = k * 1.2566
            E(d, x + math.cos(a) * 16, y + math.sin(a) * 16, 13, 13, c + (255,), w=0)
        E(d, x, y, 10, 10, (255, 190, 70, 255), w=0)
    return finish(im, (int(h * W / H), h))


def hole_rim(eyes="open", m=0, h=150):
    """Lower part of Ollie's tree hole in trunk colour (owl_tree trunk). List it AFTER Ollie so he peeks out."""
    W, H = 700, 260
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([-30, -300, 730, 258], 0, 180, fill=(120, 84, 66, 255))
    mask = Image.new("L", (W, H), 255)
    ImageDraw.Draw(mask).ellipse([30, -230, 670, 110], fill=0)
    im.putalpha(Image.fromarray(np.minimum(np.array(im.getchannel("A")), np.array(mask))))
    d = ImageDraw.Draw(im)
    d.arc([30, -230, 670, 110], 8, 172, fill=(95, 62, 46, 255), width=26)
    return finish(im, (int(h * W / H), h))


def pet_bed(eyes="open", m=0, h=150):
    """Pip's cosy round sleepover basket bed with a blue star blanket (front rim). List it AFTER Pip."""
    W, H = 1000, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([0, -120, 1000, 420], 0, 180, fill=(205, 150, 95, 255), outline=OUT, width=9)
    for k in range(1, 5):
        y = 150 + k * 50
        d.arc([30 + k * 30, -120 + k * 18, 970 - k * 30, 420 - k * 6], 20, 160, fill=(175, 122, 75, 255), width=7)
    # blanket draped over the front
    d.chord([120, -60, 880, 330], 0, 180, fill=(120, 170, 240, 255), outline=OUT, width=7)
    for x, y in ((250, 170), (420, 230), (600, 220), (760, 160), (500, 120)):
        d.polygon(star_pts(x, y, 30, 13), fill=(255, 230, 120, 255))
    d.rounded_rectangle([0, 120, 1000, 190], 34, fill=(225, 172, 112, 255), outline=OUT, width=8)  # rim
    return finish(im, (int(h * W / H), h))

def tub(eyes="open", m=0, h=150):
    """Front of a white claw-foot bathtub topped with a big soft mound of bubbles. List it AFTER the friend in the bath."""
    W, H = 1500, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x in (230, 1270):  # little golden feet
        d.rounded_rectangle([x - 55, 640, x + 55, 750], 30, fill=(240, 195, 90, 255), outline=OUT, width=8)
    d.rounded_rectangle([60, 250, 1440, 700], 200, fill=(255, 255, 255, 255), outline=OUT, width=10)
    d.rounded_rectangle([40, 225, 1460, 300], 38, fill=(245, 248, 252, 255), outline=OUT, width=9)
    d.arc([180, 330, 1320, 660], 20, 160, fill=(215, 230, 240, 255), width=14)
    for x, c in ((360, (255, 170, 195, 255)), (750, (130, 200, 245, 255)), (1140, (255, 210, 90, 255))):
        d.polygon(star_pts(x, 470, 34, 15), fill=c)
    rnd = random.Random(5)
    for k in range(26):  # bubble foam along the rim
        x = 70 + k * 53 + rnd.uniform(-10, 10)
        r = rnd.uniform(48, 82)
        y = 222 - rnd.uniform(0, 60)
        E(d, x, y, r, r * 0.9, (255, 255, 255, 255), ol=(175, 205, 232, 255), w=6)
        E(d, x - r * 0.3, y - r * 0.35, r * 0.2, r * 0.14, (210, 238, 255, 255), w=0)
    return finish(im, (int(h * W / H), h))


def bigbubble(eyes="open", m=0, h=150):
    """One big shiny soap bubble (prop) with a rainbow sheen, for counting and popping."""
    S = 400
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([20, 20, 380, 380], fill=(200, 230, 255, 70), outline=(140, 190, 240, 255), width=10)
    d.arc([45, 45, 355, 355], 200, 260, fill=(255, 170, 210, 230), width=14)
    d.arc([45, 45, 355, 355], 20, 80, fill=(170, 230, 190, 220), width=12)
    d.arc([60, 60, 340, 340], 100, 150, fill=(255, 230, 140, 220), width=10)
    E(d, 125, 120, 46, 30, (255, 255, 255, 240), w=0)
    E(d, 95, 170, 14, 14, (255, 255, 255, 230), w=0)
    return finish(im, (h, h))


def duck_toy(eyes="open", m=0, h=150):
    """Little yellow rubber bath duck toy (plain, no brand)."""
    W, H = 500, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    Y = (255, 215, 70, 255)
    E(d, 240, 300, 210, 110, Y)
    d.polygon([(400, 230), (480, 175), (450, 290)], fill=Y, outline=OUT, width=7)
    E(d, 170, 150, 115, 110, Y)
    d.polygon([(55, 150), (5, 175), (60, 195)], fill=(255, 140, 60, 255), outline=OUT, width=6)
    E(d, 140, 125, 17, 20, (45, 32, 40, 255), w=0)
    E(d, 146, 118, 6, 6, (255, 255, 255, 255), w=0)
    d.arc([180, 250, 360, 360], 200, 330, fill=(235, 180, 40, 255), width=10)
    return finish(im, (int(h * W / H), h))


def boat_toy(eyes="open", m=0, h=150):
    """Little blue toy boat with a white sail and a red flag."""
    W, H = 500, 460
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([250, 60, 250, 330], fill=(150, 105, 70, 255), width=14)
    d.polygon([(262, 80), (262, 300), (430, 300)], fill=(255, 255, 255, 255), outline=OUT, width=7)
    d.polygon([(238, 110), (238, 300), (100, 300)], fill=(240, 245, 255, 255), outline=OUT, width=7)
    d.polygon([(250, 60), (320, 80), (250, 100)], fill=(240, 80, 80, 255), outline=OUT, width=5)
    d.polygon([(20, 320), (480, 320), (410, 440), (90, 440)], fill=(90, 160, 240, 255), outline=OUT, width=8)
    for x in (170, 250, 330):
        E(d, x, 375, 16, 16, (255, 255, 255, 255), w=0)
    return finish(im, (int(h * W / H), h))


def cup_toy(eyes="open", m=0, h=150):
    """Red plastic bath cup for pouring water (prop)."""
    W, H = 380, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.arc([230, 120, 370, 300], 270, 90, fill=OUT, width=36)
    d.arc([230, 120, 370, 300], 270, 90, fill=(240, 80, 80, 255), width=22)
    d.polygon([(20, 60), (300, 60), (260, 400), (60, 400)], fill=(240, 80, 80, 255), outline=OUT, width=8)
    d.ellipse([20, 35, 300, 85], fill=(200, 55, 60, 255), outline=OUT, width=7)
    d.line([80, 130, 95, 340], fill=(255, 170, 170, 255), width=14)
    return finish(im, (int(h * W / H), h))


def night_light(eyes="open", m=0, h=150, on=True):
    """Pip's little star night light (ep022): a smiley star on a round wooden base. on=False = pale and sleepy (switched off)."""
    W, H = 520, 600
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if on:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([90, 70, 430, 420], fill=(255, 230, 140, 150))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(28)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([150, 470, 370, 590], 40, fill=(205, 150, 100, 255), outline=OUT, width=8)
    d.rounded_rectangle([230, 420, 290, 480], 14, fill=(225, 172, 112, 255), outline=OUT, width=7)
    star = (255, 222, 95, 255) if on else (226, 220, 236, 255)
    d.polygon(star_pts(260, 250, 210, 105, rot=-math.pi / 2), fill=star, outline=OUT, width=9)
    if on:
        d.polygon(star_pts(260, 250, 150, 76), fill=(255, 240, 160, 255))
    for side in (-1, 1):
        if on:
            eye(d, 260 + side * 45, 245, 18, "open")
        else:
            d.arc([260 + side * 45 - 20, 232, 260 + side * 45 + 20, 262], 20, 160, fill=OUT, width=7)
    cheeks(im, [(195, 285), (325, 285)], 22, 13)
    d = ImageDraw.Draw(im)
    d.arc([235, 270, 285, 305], 20, 160, fill=OUT, width=7)
    return finish(im, (int(h * W / H), h))


def shadow(eyes="open", m=0, h=150, who="bunny"):
    """A soft, friendly wall shadow (ep022 shadow game): the silhouette of Honey (long ears) or Pip (floppy ears)."""
    src = bunny(h=1000) if who == "bunny" else puppy(h=1000)
    a = src.getchannel("A").point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.GaussianBlur(10))
    im = Image.new("RGBA", src.size, (82, 70, 150, 255))
    im.putalpha(a.point(lambda v: int(v * 0.55)))
    return finish(im, (int(h * src.width / src.height), h))


def star_friend(eyes="open", m=0, h=150, col=(255, 222, 95)):
    """A little twinkly star friend with a sleepy smile (prop for counting stars, no voice)."""
    S = 500
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([90, 90, 410, 410], fill=col + (110,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(25)))
    d = ImageDraw.Draw(im)
    d.polygon(star_pts(250, 265, 200, 100), fill=col + (255,), outline=OUT, width=9)
    for side in (-1, 1):
        eye(d, 250 + side * 45, 260, 17, eyes)
    cheeks(im, [(185, 300), (315, 300)], 22, 13)
    d = ImageDraw.Draw(im)
    d.arc([225, 285, 275, 320], 20, 160, fill=OUT, width=7)
    return finish(im, (h, h))


def firefly(eyes="open", m=0, h=150):
    """Tiny friendly firefly: round lavender body, see-through wings, and a glowing yellow-green tail light."""
    W, H = 520, 460
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([260, 210, 460, 410], fill=(230, 255, 140, 170))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(im)
    for (cx, cy, rot) in ((210, 140, -25), (300, 130, 25)):
        wing = Image.new("RGBA", (220, 160), (0, 0, 0, 0))
        ImageDraw.Draw(wing).ellipse([5, 5, 215, 155], fill=(235, 245, 255, 170), outline=(150, 170, 210, 255), width=6)
        wing = wing.rotate(rot, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(wing, (int(cx - wing.width / 2), int(cy - wing.height / 2)))
    d = ImageDraw.Draw(im)
    E(d, 360, 310, 95, 85, (235, 255, 150, 255), ol=(170, 190, 80, 255))
    E(d, 360, 310, 60, 52, (255, 255, 210, 255), w=0)
    E(d, 240, 270, 105, 95, (160, 140, 220, 255))
    E(d, 150, 230, 85, 80, (175, 155, 230, 255))
    for side in (-1, 1):
        d.line([150 + side * 25, 160, 150 + side * 55, 80], fill=OUT, width=7)
        E(d, 150 + side * 55, 75, 14, 14, (255, 225, 120, 255), w=5)
    for side in (-1, 1):
        eye(d, 150 + side * 30, 225, 15, eyes)
    cheeks(im, [(105, 260), (195, 260)], 17, 10)
    d = ImageDraw.Draw(im)
    d.arc([130, 250, 170, 280], 20, 160, fill=OUT, width=6)
    return finish(im, (int(h * W / H), h))


def star_shape(eyes="open", m=0, h=150, shape="triangle"):
    """ep025: a 'star picture' - little smiley stars joined by soft dotted lines (triangle / square / heart)."""
    S = 600
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    if shape == "triangle":
        pts = [(300, 80), (530, 500), (70, 500)]
    elif shape == "square":
        pts = [(90, 90), (510, 90), (510, 510), (90, 510)]
    else:  # heart
        pts = []
        for tt in (0.0, 0.85, 1.65, 2.4, 3.14159, 3.88, 4.63, 5.43):
            hx = 16 * math.sin(tt) ** 3
            hy = 13 * math.cos(tt) - 5 * math.cos(2 * tt) - 2 * math.cos(3 * tt) - math.cos(4 * tt)
            pts.append((300 + hx * 15.5, 252 - hy * 15.5))
    g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        n = int(math.hypot(x1 - x0, y1 - y0) / 34)
        for k in range(1, n):
            t = k / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            gd.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 245, 190, 255))
    glow = g.filter(ImageFilter.GaussianBlur(8))
    im.alpha_composite(glow)
    im.alpha_composite(g)
    d = ImageDraw.Draw(im)
    cols = [(255, 222, 95), (255, 170, 200), (150, 205, 255), (255, 222, 95), (255, 170, 200), (150, 205, 255)]
    for i, (x, y) in enumerate(pts):
        c = cols[i % len(cols)]
        hl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(hl).ellipse([x - 60, y - 60, x + 60, y + 60], fill=c + (120,))
        im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(16)))
        d = ImageDraw.Draw(im)
        d.polygon(star_pts(x, y + 4, 62, 31), fill=c + (255,), outline=OUT, width=6)
        for side in (-1, 1):
            d.arc([x + side * 15 - 7, y - 2, x + side * 15 + 7, y + 8], 200, 340, fill=OUT, width=4)
        d.arc([x - 9, y + 8, x + 9, y + 20], 20, 160, fill=OUT, width=4)
    return finish(im, (h, h))


def pup_sneeze(eyes="open", m=0, h=400):
    """Pip sneezing into his elbow (ep023): eyes squeezed shut, arm across his muzzle."""
    return puppy(eyes="closed", m=m, h=h, costume="elbow")


def knit_hat(eyes="open", m=0, h=150):
    """Pip's red knit hat with a white ribbed brim and a fluffy pompom (prop)."""
    W, H = 520, 460
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([40, 90, 480, 640], 180, 360, fill=(236, 78, 82, 255), outline=OUT, width=9)
    for xx in (130, 195, 260, 325, 390):
        d.line([(xx, 140 + abs(xx - 260) * 0.4), (xx, 350)], fill=(250, 130, 130, 255), width=12)
    d.rounded_rectangle([25, 330, 495, 440], 40, fill=(255, 245, 240, 255), outline=OUT, width=9)
    for xx in range(60, 470, 36):
        d.line([(xx, 345), (xx, 425)], fill=(240, 215, 215, 255), width=7)
    E(d, 260, 82, 74, 68, (255, 255, 255, 255), w=8)
    E(d, 238, 62, 22, 16, (235, 240, 250, 255), w=0)
    return finish(im, (int(h * W / H), h))


def scarf(eyes="open", m=0, h=150):
    """A long blue striped scarf hanging over a peg-shape (prop), with fringe at both ends."""
    W, H = 520, 700
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    BLUE = (95, 155, 235, 255)
    d.arc([100, 30, 420, 330], 180, 360, fill=OUT, width=110)
    d.arc([108, 38, 412, 322], 180, 360, fill=BLUE, width=94)
    for (x0, x1) in ((100, 210), (310, 420)):
        d.rounded_rectangle([x0, 170, x1, 620], 20, fill=BLUE, outline=OUT, width=8)
        for yy in (300, 420, 540):
            d.rectangle([x0 + 6, yy, x1 - 6, yy + 28], fill=(255, 255, 255, 255))
        for k in range(5):
            xx = x0 + 14 + k * (x1 - x0 - 28) / 4
            d.line([(xx, 618), (xx, 680)], fill=BLUE, width=12)
    return finish(im, (int(h * W / H), h))


def mittens(eyes="open", m=0, h=150):
    """A pair of yellow mittens with white cuffs and a little heart (prop for counting: one, two)."""
    W, H = 640, 460
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    Y = (255, 210, 70, 255)
    for cx, side in ((170, -1), (470, 1)):
        E(d, cx + side * -88, 200, 42, 60, Y, w=8)                  # thumb
        d.rounded_rectangle([cx - 105, 70, cx + 105, 350], 100, fill=Y, outline=OUT, width=8)
        d.rounded_rectangle([cx - 112, 320, cx + 112, 430], 26, fill=(255, 255, 255, 255), outline=OUT, width=8)
        for xx in range(cx - 90, cx + 100, 30):
            d.line([(xx, 332), (xx, 418)], fill=(230, 230, 236, 255), width=6)
        hx, hy = cx, 190
        d.polygon([(hx - 34, hy - 8), (hx, hy + 36), (hx + 34, hy - 8)], fill=(255, 120, 150, 255))
        E(d, hx - 18, hy - 12, 19, 18, (255, 120, 150, 255), w=0)
        E(d, hx + 18, hy - 12, 19, 18, (255, 120, 150, 255), w=0)
    return finish(im, (int(h * W / H), h))


def tissue_box(eyes="open", m=0, h=150):
    """A plain pastel tissue box with a soft white tissue poking out (prop, no brand)."""
    W, H = 560, 480
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 200, 520, 460], 24, fill=(170, 220, 240, 255), outline=OUT, width=9)
    for (x, y) in ((120, 300), (260, 380), (400, 290), (450, 400), (170, 410)):
        E(d, x, y, 18, 18, (255, 255, 255, 255), w=0)
    d.rounded_rectangle([170, 190, 390, 236], 20, fill=(120, 185, 215, 255), outline=OUT, width=6)
    d.polygon([(200, 215), (230, 70), (280, 20), (300, 110), (350, 40), (370, 215)], fill=(255, 255, 255, 255), outline=OUT, width=7)
    return finish(im, (int(h * W / H), h))


CHARS = {
    "honey": dict(fn=bunny, kw=dict(), h=0.44),
    "mama": dict(fn=bunny, kw=dict(fur=(246, 228, 205), bow=False), h=0.54),
    "dotty": dict(fn=duckling, kw=dict(), h=0.28),
    "ollie": dict(fn=owl, kw=dict(), h=0.36),
    "moon": dict(fn=moon, kw=dict(), h=0.30),
    "mimi": dict(fn=kitten, kw=dict(), h=0.40),
    "yarn": dict(fn=yarn, kw=dict(), h=0.12),
    "lulu": dict(fn=lamb, kw=dict(), h=0.40),
    "pip": dict(fn=puppy, kw=dict(), h=0.40),
    "pumpkin": dict(fn=pumpkin, kw=dict(), h=0.13),
    "pumpkin_smile": dict(fn=pumpkin, kw=dict(face="smile"), h=0.13),
    "p_happy": dict(fn=painted_pumpkin, kw=dict(col="orange", face="happy"), h=0.13),
    "p_sleepy": dict(fn=painted_pumpkin, kw=dict(col="yellow", face="sleepy"), h=0.13),
    "p_silly": dict(fn=painted_pumpkin, kw=dict(col="white", face="silly"), h=0.13),
    "p_surprised": dict(fn=painted_pumpkin, kw=dict(col="green", face="surprised"), h=0.13),
    "p_giggle": dict(fn=painted_pumpkin, kw=dict(col="coral", face="giggle"), h=0.13),
    "pumpkinpip": dict(fn=pumpkin_suit, kw=dict(), h=0.42),
    "honey_berry": dict(fn=bunny, kw=dict(costume="strawberry", bow=False), h=0.44),
    "honey_pj": dict(fn=bunny, kw=dict(costume="pajamas"), h=0.44),
    "pip_fire": dict(fn=puppy, kw=dict(costume="firefighter"), h=0.40),
    "mimi_star": dict(fn=kitten, kw=dict(costume="star"), h=0.40),
    "honey_rain": dict(fn=bunny, kw=dict(costume="raincoat"), h=0.44),
    "dotty_beads": dict(fn=duckling, kw=dict(beads=True), h=0.28),
    "pip_drip": dict(fn=puppy, kw=dict(costume="drippy"), h=0.40),
    "cricket": dict(fn=cricket, kw=dict(), h=0.12),
    "frog": dict(fn=frog, kw=dict(), h=0.16),
    "ball": dict(fn=ball, kw=dict(), h=0.15),
    "block": dict(fn=block, kw=dict(), h=0.15),
    "sandwich": dict(fn=sandwich, kw=dict(), h=0.13),
    "pip_captain": dict(fn=puppy, kw=dict(costume="captain"), h=0.40),
    "pillow_pink": dict(fn=pillow, kw=dict(col=(255, 150, 185)), h=0.11),
    "pillow_blue": dict(fn=pillow, kw=dict(col=(110, 175, 245)), h=0.11),
    "pillow_yellow": dict(fn=pillow, kw=dict(col=(255, 210, 80)), h=0.11),
    "pillow_green": dict(fn=pillow, kw=dict(col=(130, 210, 120)), h=0.11),
    "snail": dict(fn=snail, kw=dict(), h=0.09),
    "basket": dict(fn=basket, kw=dict(), h=0.13),
    "bell": dict(fn=bell, kw=dict(), h=0.08),
    "mimi_nobell": dict(fn=kitten, kw=dict(bell=False), h=0.40),
    "leaf_red": dict(fn=leaf, kw=dict(col="red"), h=0.10),
    "leaf_orange": dict(fn=leaf, kw=dict(col="orange"), h=0.10),
    "leaf_yellow": dict(fn=leaf, kw=dict(col="yellow"), h=0.10),
    "leaf_brown": dict(fn=leaf, kw=dict(col="brown"), h=0.10),
    "leafpile": dict(fn=leafpile, kw=dict(), h=0.20),
    "rake": dict(fn=rake, kw=dict(), h=0.36),
    "pip_leafy": dict(fn=puppy, kw=dict(costume="leafy"), h=0.40),
    "tb_lulu": dict(fn=toothbrush, kw=dict(col="lavender"), h=0.17),
    "tb_honey": dict(fn=toothbrush, kw=dict(col="pink"), h=0.17),
    "tb_pip": dict(fn=toothbrush, kw=dict(col="blue"), h=0.17),
    "tb_dotty": dict(fn=toothbrush, kw=dict(col="yellow"), h=0.17),
    "tb_lulu_paste": dict(fn=toothbrush, kw=dict(col="lavender", paste=True), h=0.18),
    "toothpaste": dict(fn=toothpaste, kw=dict(), h=0.07),
    "lulu_foam": dict(fn=lamb, kw=dict(foam=True), h=0.40),
    "cloudy": dict(fn=cloudy, kw=dict(full=True), h=0.24),
    "cloudy_light": dict(fn=cloudy, kw=dict(full=False), h=0.24),
    "flowers_thirsty": dict(fn=flowerbed, kw=dict(thirsty=True), h=0.26),
    "flowers_happy": dict(fn=flowerbed, kw=dict(thirsty=False), h=0.26),
    "swing_empty": dict(fn=on_swing, kw=dict(), h=0.53),
    "pip_swing": dict(fn=on_swing, kw=dict(who=(puppy, dict(), 0.70)), h=0.53),
    "lulu_swing": dict(fn=on_swing, kw=dict(who=(lamb, dict(), 0.70)), h=0.53),
    "honey_swing": dict(fn=on_swing, kw=dict(who=(bunny, dict(), 0.78)), h=0.53),
    "dotty_swing": dict(fn=on_swing, kw=dict(who=(duckling, dict(), 0.50)), h=0.53),
    "pip_leafy_swing": dict(fn=on_swing, kw=dict(who=(puppy, dict(costume="leafy"), 0.70)), h=0.53),
    "birdie": dict(fn=birdie, kw=dict(), h=0.10),
    "birdie_pink": dict(fn=birdie, kw=dict(col=(250, 150, 190)), h=0.10),
    "birdie_yellow": dict(fn=birdie, kw=dict(col=(255, 210, 80)), h=0.10),
    "nest": dict(fn=nest, kw=dict(), h=0.09),
    "wildbun": dict(fn=bunny, kw=dict(fur=(196, 190, 200), inner=(250, 190, 205), bow=False), h=0.26),
    "burrow_front": dict(fn=burrow_front, kw=dict(), h=0.12),
    "hole_rim": dict(fn=hole_rim, kw=dict(), h=0.09),
    "pet_bed": dict(fn=pet_bed, kw=dict(), h=0.15),
    "pip_muddy": dict(fn=puppy, kw=dict(costume="muddy"), h=0.40),
    "pip_bubbly": dict(fn=puppy, kw=dict(costume="bubbly"), h=0.40),
    "pip_towel": dict(fn=puppy, kw=dict(costume="towel"), h=0.40),
    "tub": dict(fn=tub, kw=dict(), h=0.24),
    "bigbubble": dict(fn=bigbubble, kw=dict(), h=0.10),
    "duck_toy": dict(fn=duck_toy, kw=dict(), h=0.07),
    "boat_toy": dict(fn=boat_toy, kw=dict(), h=0.08),
    "cup_toy": dict(fn=cup_toy, kw=dict(), h=0.07),
    "pip_pj": dict(fn=puppy, kw=dict(costume="pajamas"), h=0.40),
    "nightlight": dict(fn=night_light, kw=dict(on=True), h=0.13),
    "nightlight_off": dict(fn=night_light, kw=dict(on=False), h=0.13),
    "shadow_bunny": dict(fn=shadow, kw=dict(who="bunny"), h=0.50),
    "shadow_puppy": dict(fn=shadow, kw=dict(who="puppy"), h=0.42),
    "star_friend": dict(fn=star_friend, kw=dict(), h=0.09),
    "star_pink": dict(fn=star_friend, kw=dict(col=(255, 170, 200)), h=0.09),
    "star_blue": dict(fn=star_friend, kw=dict(col=(150, 205, 255)), h=0.09),
    "firefly": dict(fn=firefly, kw=dict(), h=0.07),
    "pip_cosy": dict(fn=puppy, kw=dict(costume="cosy"), h=0.40),
    "pip_elbow": dict(fn=pup_sneeze, kw=dict(), h=0.40),
    "pip_bighat": dict(fn=puppy, kw=dict(costume="bighat"), h=0.40),
    "pip_soapy": dict(fn=puppy, kw=dict(costume="soapy"), h=0.40),
    "honey_cosy": dict(fn=bunny, kw=dict(costume="cosy"), h=0.44),
    "hat_red": dict(fn=knit_hat, kw=dict(), h=0.09),
    "scarf_blue": dict(fn=scarf, kw=dict(), h=0.15),
    "mittens_yellow": dict(fn=mittens, kw=dict(), h=0.08),
    "tissue_box": dict(fn=tissue_box, kw=dict(), h=0.08),
    "lulu_cosy": dict(fn=lamb, kw=dict(costume="cosy"), h=0.40),
    "lulu_flake": dict(fn=lamb, kw=dict(costume="flake"), h=0.40),
    "pip_snowy": dict(fn=puppy, kw=dict(costume="snowy"), h=0.40),
    "snowflake": dict(fn=snowflake, kw=dict(), h=0.07),
    "snowflake_blue": dict(fn=snowflake, kw=dict(col=(200, 228, 255, 255)), h=0.07),
    "snowdrift": dict(fn=snowdrift, kw=dict(), h=0.20),
    "stars_triangle": dict(fn=star_shape, kw=dict(shape="triangle"), h=0.30),
    "stars_square": dict(fn=star_shape, kw=dict(shape="square"), h=0.30),
    "stars_heart": dict(fn=star_shape, kw=dict(shape="heart"), h=0.30),
}


def sprites(cid, H, scale=1.0):
    c = CHARS[cid]
    hh = int(H * c["h"] * scale)
    return {(e, m): c["fn"](eyes=e, m=m, h=hh, **c["kw"]) for e in ("open", "closed") for m in (0, 1, 2)}


# ---------------------------------------------------------------- backgrounds
def grad(W, H, top, bot):
    t = np.linspace(0, 1, H)[:, None, None]
    a = (np.array(top)[None, None] * (1 - t) + np.array(bot)[None, None] * t)
    return Image.fromarray(np.repeat(a, W, axis=1).astype(np.uint8), "RGB").convert("RGBA")


def hills(d, W, H, base, amp, col, seed, ol=None):
    pts = [(0, H)]
    for x in range(0, W + 20, 20):
        y = base * H - amp * H * (0.5 + 0.5 * math.sin(x / W * math.pi * 2.2 + seed)) \
            - amp * H * 0.3 * math.sin(x / W * math.pi * 5 + seed * 2)
        pts.append((x, y))
    pts.append((W, H))
    d.polygon(pts, fill=col)


def cloud(d, x, y, s, col):
    for dx, dy, r in ((0, 0, 60), (60, -25, 70), (125, 0, 58), (60, 20, 60)):
        d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=col)


def flowers(d, W, H, y0, n, seed, night=False):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(0, W), rnd.uniform(y0, H)
        r = H * 0.009 * (0.7 + (y - y0) / (H - y0))
        c = rnd.choice([(255, 170, 200), (255, 230, 120), (200, 180, 255), (255, 255, 255)])
        if night:
            c = tuple(int(v * 0.45) + 20 for v in c)
        for k in range(5):
            a = k * math.pi * 2 / 5
            d.ellipse([x + math.cos(a) * r - r, y + math.sin(a) * r - r, x + math.cos(a) * r + r, y + math.sin(a) * r + r], fill=c)
        d.ellipse([x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7], fill=(255, 200, 80) if not night else (120, 100, 60))


def tree(d, W, H, x, night):
    trunk = (110, 78, 60) if not night else (62, 48, 58)
    leaf = (110, 190, 110) if not night else (40, 80, 85)
    d.rectangle([x - W * 0.045, H * 0.25, x + W * 0.045, H * 0.92], fill=trunk)
    d.polygon([(x, H * 0.48), (x - W * 0.2, H * 0.40), (x - W * 0.2, H * 0.44), (x, H * 0.55)], fill=trunk)
    for dx, dy, r in ((0, 0.12, 0.17), (-0.12, 0.2, 0.13), (0.12, 0.2, 0.13), (-0.2, 0.32, 0.1), (0.07, 0.03, 0.12)):
        cx, cy, rr = x + dx * W, dy * H, r * W
        d.ellipse([cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8], fill=leaf)


def background(kind, W, H):
    """Returns (bg RGBA, fg RGBA or None, stars list)."""
    stars, fg = [], None
    rnd = random.Random(7)
    ground = 0.86 if W > H else 0.74
    if kind == "day":
        im = grad(W, H, (150, 210, 250), (235, 245, 255))
        d = ImageDraw.Draw(im)
        d.ellipse([W * 0.8, H * 0.06, W * 0.8 + H * 0.16, H * 0.22], fill=(255, 230, 120))
        for i in range(4):
            cloud(d, rnd.uniform(0, W * 0.8), rnd.uniform(H * 0.06, H * 0.3), H / 900, (255, 255, 255))
        hills(d, W, H, ground - 0.12, 0.08, (150, 215, 140), 1)
        hills(d, W, H, ground - 0.02, 0.05, (120, 200, 115), 3)
        flowers(d, W, H, ground * H, 60, 2)
    elif kind in ("night", "oak"):
        im = grad(W, H, (20, 24, 70), (95, 70, 140))
        d = ImageDraw.Draw(im)
        for _ in range(int(140 * W * H / (1920 * 1080))):
            stars.append((rnd.uniform(0, W), rnd.uniform(0, H * (ground - 0.25)), rnd.uniform(1.5, 4), rnd.uniform(0, 6.28)))
        hills(d, W, H, ground - 0.12, 0.08, (45, 85, 110), 1)
        if kind == "oak":
            tree(d, W, H, W * 0.74 if W > H else W * 0.62, True)
        hills(d, W, H, ground - 0.02, 0.05, (40, 105, 100), 3)
        if kind == "night":
            d.ellipse([W * 0.55, H * (ground - 0.03), W * 0.95, H * (ground + 0.07)], fill=(70, 110, 170))
            d.ellipse([W * 0.6, H * (ground - 0.01), W * 0.9, H * (ground + 0.05)], fill=(90, 135, 190))
        flowers(d, W, H, ground * H, 40, 2, night=True)
    elif kind in ("garden", "garden_pond", "porch"):
        im = grad(W, H, (165, 220, 252), (240, 248, 255))
        d = ImageDraw.Draw(im)
        d.ellipse([W * 0.06, H * 0.06, W * 0.06 + H * 0.15, H * 0.21], fill=(255, 232, 120))
        for i in range(3):
            cloud(d, rnd.uniform(W * 0.25, W * 0.85), rnd.uniform(H * 0.05, H * 0.25), H / 1000, (255, 255, 255))
        hills(d, W, H, ground - 0.12, 0.07, (160, 220, 150), 2)
        if kind == "porch":  # little cottage
            hx, hw = W * (0.66 if W > H else 0.5), min(W, H) * 0.55
            d.rectangle([hx - hw / 2, H * (ground - 0.42), hx + hw / 2, H * ground], fill=(255, 225, 190))
            d.polygon([(hx - hw * 0.62, H * (ground - 0.40)), (hx, H * (ground - 0.66)), (hx + hw * 0.62, H * (ground - 0.40))], fill=(220, 100, 110))
            d.rounded_rectangle([hx - hw * 0.12, H * (ground - 0.26), hx + hw * 0.12, H * ground], 30, fill=(150, 100, 70))
            for wx in (hx - hw * 0.33, hx + hw * 0.33):
                d.rectangle([wx - hw * 0.1, H * (ground - 0.32), wx + hw * 0.1, H * (ground - 0.18)], fill=(150, 205, 245), outline=(255, 255, 255), width=6)
        hills(d, W, H, ground - 0.02, 0.04, (125, 200, 115), 4)
        if kind == "garden":
            rose_bush(d, W * (0.62 if W > H else 0.75), H * ground, H)
            sunflower(d, W * (0.88 if W > H else 0.2), H * ground, H)
        if kind == "garden_pond":
            d.ellipse([W * 0.5, H * (ground - 0.03), W * 0.97, H * (ground + 0.08)], fill=(80, 150, 230))
            d.ellipse([W * 0.55, H * (ground - 0.01), W * 0.92, H * (ground + 0.06)], fill=(110, 180, 245))
        flowers(d, W, H, ground * H, 55, 5)
    elif kind == "meadow":
        im = grad(W, H, (130, 205, 250), (250, 245, 225))
        d = ImageDraw.Draw(im)
        # soft rainbow arc
        rx, ry, rr = W * 0.5, H * (ground - 0.05), min(W, H) * (0.62 if W > H else 0.55)
        bands = [(255, 150, 150), (255, 200, 130), (255, 240, 140), (160, 225, 150), (150, 200, 255), (200, 170, 245)]
        rain = Image.new("RGBA", (W, H), (200, 200, 230, 0))
        rd = ImageDraw.Draw(rain)
        bw = rr * 0.07
        for i, c in enumerate(bands):
            r = rr - i * bw
            rd.ellipse([rx - r, ry - r, rx + r, ry + r], outline=c + (200,), width=int(bw) + 2)
        im.alpha_composite(rain.filter(ImageFilter.GaussianBlur(3)))
        d = ImageDraw.Draw(im)
        d.ellipse([W * 0.84, H * 0.05, W * 0.84 + H * 0.14, H * 0.19], fill=(255, 225, 110))
        for i in range(3):
            cloud(d, rnd.uniform(0, W * 0.75), rnd.uniform(H * 0.05, H * 0.22), H / 1000, (255, 255, 255))
        hills(d, W, H, ground - 0.10, 0.07, (170, 225, 140), 5)
        hills(d, W, H, ground - 0.01, 0.04, (130, 205, 110), 6)
        # tulips along the back
        for k in range(9):
            tx = W * (0.04 + k * 0.118) + rnd.uniform(-20, 20)
            ty = H * (ground - 0.03) + rnd.uniform(-10, 10)
            s = H / 1080
            d.line([tx, ty, tx, ty - 70 * s], fill=(90, 160, 80), width=int(8 * s) + 1)
            c = rnd.choice([(255, 120, 150), (255, 200, 80), (200, 140, 240), (255, 160, 90)])
            d.pieslice([tx - 24 * s, ty - 112 * s, tx + 24 * s, ty - 64 * s], 0, 180, fill=c)
            d.polygon([(tx - 24 * s, ty - 88 * s), (tx - 12 * s, ty - 118 * s), (tx, ty - 92 * s), (tx + 12 * s, ty - 118 * s), (tx + 24 * s, ty - 88 * s)], fill=c)
        # butterflies
        for k in range(4):
            bx, by, s = rnd.uniform(W * 0.05, W * 0.95), rnd.uniform(H * 0.25, H * 0.5), H / 1080
            c = rnd.choice([(255, 170, 210), (170, 210, 255), (255, 220, 120)])
            for side in (-1, 1):
                d.ellipse([bx + side * 22 * s - 18 * s, by - 20 * s, bx + side * 22 * s + 18 * s, by + 6 * s], fill=c)
                d.ellipse([bx + side * 16 * s - 11 * s, by + 2 * s, bx + side * 16 * s + 11 * s, by + 20 * s], fill=c)
            d.line([bx, by - 16 * s, bx, by + 16 * s], fill=(95, 62, 72), width=int(5 * s) + 1)
        flowers(d, W, H, ground * H, 55, 11)
    elif kind == "pumpkin_patch":
        im = grad(W, H, (150, 205, 245), (255, 228, 185))
        d = ImageDraw.Draw(im)
        d.ellipse([W * 0.08, H * 0.07, W * 0.08 + H * 0.14, H * 0.21], fill=(255, 220, 110))
        for i in range(3):
            cloud(d, rnd.uniform(W * 0.25, W * 0.85), rnd.uniform(H * 0.05, H * 0.22), H / 1000, (255, 250, 245))
        hills(d, W, H, ground - 0.14, 0.07, (225, 195, 130), 2)
        if W > H:
            autumn_tree(d, W, H, W * 0.1, ground - 0.08, 0.9)
            autumn_tree(d, W, H, W * 0.9, ground - 0.09, 1.0, ((245, 110, 70), (255, 185, 70), (230, 140, 60)))
        else:
            autumn_tree(d, W, H, W * 0.12, ground - 0.08, 0.62, sw=1.5)
            autumn_tree(d, W, H, W * 0.88, ground - 0.09, 0.68, ((245, 110, 70), (255, 185, 70), (230, 140, 60)), sw=1.6)
        hills(d, W, H, ground - 0.04, 0.035, (170, 195, 105), 4)
        # wooden fence
        fy0, fy1 = H * (ground - 0.15), H * (ground - 0.04)
        step = W / 14
        for k in range(15):
            fx = k * step + step * 0.3
            d.rounded_rectangle([fx - 9, fy0, fx + 9, fy1], 6, fill=(205, 150, 105))
        for fy in (fy0 + (fy1 - fy0) * 0.25, fy0 + (fy1 - fy0) * 0.65):
            d.rectangle([0, fy - 7, W, fy + 7], fill=(190, 135, 95))
        # hay bale
        hx, hy, hw = W * (0.8 if W > H else 0.72), H * (ground - 0.02), min(W, H) * 0.18
        d.rounded_rectangle([hx - hw / 2, hy - hw * 0.55, hx + hw / 2, hy], 20, fill=(240, 205, 110), outline=(200, 160, 80), width=5)
        for k in range(1, 4):
            d.line([hx - hw / 2 + 10, hy - hw * 0.55 * k / 4, hx + hw / 2 - 10, hy - hw * 0.55 * k / 4], fill=(215, 175, 85), width=4)
        d.rectangle([0, H * ground, W, H], fill=(150, 175, 90))
        hills(d, W, H, ground + 0.01, 0.02, (150, 175, 90), 7)
        # pumpkins in the patch with curly vines
        s = H / 1080
        spots = [(0.05, 0.02, 0.9), (0.21, 0.07, 0.7), (0.38, 0.02, 0.55), (0.62, 0.08, 0.65), (0.95, 0.03, 1.0), (0.72, 0.0, 0.5), (0.5, 0.11, 0.8)]
        if W < H:
            spots = [(0.1, 0.05, 1.0), (0.35, 0.12, 0.8), (0.9, 0.06, 1.1), (0.65, 0.16, 0.9)]
        for (px, py, ps) in spots:
            x, y = W * px, H * (ground + py)
            d.arc([x - 120 * s, y - 40 * s, x + 30 * s, y + 30 * s], 160, 340, fill=(100, 150, 70), width=int(6 * s) + 1)
            pr = 70 * s * ps
            for k, f in ((-1, 0.62), (1, 0.62), (0, 0.7)):
                d.ellipse([x + k * pr * 0.35 - pr * f, y - pr * 0.75, x + k * pr * 0.35 + pr * f, y + pr * 0.15], fill=(250, 145, 50), outline=(205, 105, 35), width=3)
            d.rectangle([x - 6 * s * ps, y - pr * 0.95, x + 6 * s * ps, y - pr * 0.7], fill=(110, 150, 70))
        # falling leaves
        for k in range(10):
            lx, ly = rnd.uniform(0, W), rnd.uniform(H * 0.1, H * (ground - 0.2))
            c = rnd.choice([(255, 160, 60), (240, 110, 70), (255, 205, 80)])
            d.ellipse([lx - 14 * s, ly - 8 * s, lx + 14 * s, ly + 8 * s], fill=c)
    elif kind == "sunset":
        im = grad(W, H, (125, 115, 200), (255, 190, 150))
        d = ImageDraw.Draw(im)
        sx, sy, sr = W * (0.3 if W > H else 0.5), H * (ground - 0.13), min(W, H) * 0.16
        glow = Image.new("RGBA", (W, H), (255, 220, 150, 0))
        ImageDraw.Draw(glow).ellipse([sx - sr * 2.2, sy - sr * 2.2, sx + sr * 2.2, sy + sr * 2.2], fill=(255, 220, 150, 120))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
        d = ImageDraw.Draw(im)
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 175, 95))
        for i in range(4):
            cloud(d, rnd.uniform(0, W * 0.85), rnd.uniform(H * 0.06, H * 0.3), H / 950, (255, 200, 210))
        for _ in range(int(25 * W * H / (1920 * 1080))):
            stars.append((rnd.uniform(0, W), rnd.uniform(0, H * 0.18), rnd.uniform(1.2, 2.6), rnd.uniform(0, 6.28)))
        hills(d, W, H, ground - 0.12, 0.08, (200, 160, 175), 1)
        tree(d, W, H, W * (0.82 if W > H else 0.8), False)
        hills(d, W, H, ground - 0.02, 0.05, (125, 175, 120), 3)
        flowers(d, W, H, ground * H, 55, 9)
    elif kind == "night_garden":
        # Honey's cottage porch at night: glowing window, lantern, oak tree, little pond, fireflies
        im = grad(W, H, (28, 30, 85), (120, 85, 150))
        d = ImageDraw.Draw(im)
        land = W > H
        for _ in range(int(120 * W * H / (1920 * 1080))):
            stars.append((rnd.uniform(0, W), rnd.uniform(0, H * (ground - 0.3)), rnd.uniform(1.5, 3.6), rnd.uniform(0, 6.28)))
        hills(d, W, H, ground - 0.13, 0.07, (50, 80, 120), 2)
        tree(d, W, H, W * (0.74 if land else 0.62), True)
        # cottage on the left with a warm window
        hx, hw = W * (0.1 if land else 0.12), min(W, H) * (0.42 if land else 0.36)
        top = H * (ground - (0.40 if land else 0.26))
        d.rectangle([hx - hw / 2, top, hx + hw / 2, H * ground], fill=(150, 120, 140))
        d.polygon([(hx - hw * 0.62, top + 6), (hx, top - hw * 0.45), (hx + hw * 0.62, top + 6)], fill=(150, 70, 95))
        wy = top + (H * ground - top) * 0.22
        ww = hw * 0.26
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([hx + hw * 0.18 - ww * 2, wy - ww * 1.4, hx + hw * 0.18 + ww * 2, wy + ww * 2.6], fill=(255, 210, 120, 90))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
        d = ImageDraw.Draw(im)
        d.rectangle([hx + hw * 0.18 - ww / 2, wy, hx + hw * 0.18 + ww / 2, wy + ww * 1.1], fill=(255, 220, 140), outline=(110, 80, 90), width=6)
        d.line([hx + hw * 0.18, wy, hx + hw * 0.18, wy + ww * 1.1], fill=(110, 80, 90), width=5)
        d.rounded_rectangle([hx - hw * 0.32, H * (ground - 0.2 if land else ground - 0.13), hx - hw * 0.06, H * ground], 20, fill=(110, 75, 70))
        # porch lantern
        lx, ly = hx + hw * 0.5, top + (H * ground - top) * 0.45
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([lx - H * 0.12, ly - H * 0.12, lx + H * 0.12, ly + H * 0.12], fill=(255, 215, 130, 110))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(35)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([lx - H * 0.018, ly - H * 0.03, lx + H * 0.018, ly + H * 0.03], 8, fill=(255, 225, 140), outline=(110, 80, 90), width=4)
        hills(d, W, H, ground - 0.02, 0.04, (45, 110, 95), 3)
        d.rectangle([0, H * ground, W, H], fill=(45, 110, 95))
        # little pond with lily pads
        px0, px1 = (W * 0.80, W * 1.02) if land else (W * 0.55, W * 1.05)
        py = H * (ground + 0.05)
        d.ellipse([px0, py - H * 0.035, px1, py + H * 0.05], fill=(70, 105, 170))
        d.ellipse([px0 + W * 0.02, py - H * 0.02, px1 - W * 0.02, py + H * 0.035], fill=(95, 135, 195))
        for k in range(3):
            lx2 = px0 + (px1 - px0) * (0.25 + k * 0.25)
            d.pieslice([lx2 - H * 0.025, py - H * 0.01, lx2 + H * 0.025, py + H * 0.02], 30, 330, fill=(80, 150, 90))
        flowers(d, W, H, ground * H, 40, 13, night=True)
        # fireflies (twinkle like stars)
        for _ in range(9):
            stars.append((rnd.uniform(W * 0.25, W * 0.95), rnd.uniform(H * (ground - 0.32), H * (ground - 0.05)), rnd.uniform(3, 5), rnd.uniform(0, 6.28)))
    elif kind == "playground":
        im = grad(W, H, (140, 210, 252), (245, 250, 235))
        d = ImageDraw.Draw(im)
        for cx, cy in ((0.30, 0.10), (0.68, 0.06), (0.86, 0.17)):
            cloud(d, W * cx, H * cy, min(W, H) / 1050, (255, 255, 255))
        sx, sy, sr = W * (0.55 if W > H else 0.62), H * (0.20 if W > H else 0.14), min(W, H) * 0.075
        d.ellipse([sx - sr * 1.35, sy - sr * 1.35, sx + sr * 1.35, sy + sr * 1.35], fill=(255, 240, 170))
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 215, 90))
        hills(d, W, H, ground - 0.13, 0.07, (165, 222, 150), 8)
        land = W > H
        tree(d, W, H, W * (0.08 if land else 0.1), False)
        swing_set(d, W, H, W * (0.83 if land else 0.78), ground - 0.02, 1.0 if land else 0.75)
        hills(d, W, H, ground - 0.02, 0.035, (130, 205, 115), 9)
        # checkered picnic blanket at the front
        bx0, bx1 = W * (0.30 if land else 0.12), W * (0.62 if land else 0.75)
        by0, by1 = H * (ground + 0.03), H * (ground + 0.12)
        d.polygon([(bx0 + W * 0.03, by0), (bx1 + W * 0.03, by0), (bx1, by1), (bx0, by1)], fill=(255, 255, 255))
        n = 8
        for i in range(n):
            for j in range(3):
                if (i + j) % 2 == 0:
                    t0, t1 = j / 3, (j + 1) / 3
                    def P(u, t):
                        xl = bx0 + W * 0.03 * (1 - t)
                        xr = bx1 + W * 0.03 * (1 - t)
                        return (xl + (xr - xl) * u, by0 + (by1 - by0) * t)
                    d.polygon([P(i / n, t0), P((i + 1) / n, t0), P((i + 1) / n, t1), P(i / n, t1)], fill=(250, 140, 150))
        flowers(d, W, H, ground * H, 45, 17)
    elif kind == "autumn_porch":
        # Honey's cottage front porch on an autumn afternoon: wooden wall, door with leaf wreath,
        # window, leaf garland, a long low pumpkin shelf, potted yellow flowers, wooden floor, leaves
        land = W > H
        im = grad(W, H, (160, 210, 245), (255, 232, 200))
        d = ImageDraw.Draw(im)
        s = H / 1080
        sx = W * 0.86 if land else W * 0.74
        d.ellipse([sx, H * 0.02, sx + H * 0.1, H * 0.12], fill=(255, 222, 110))
        for cx, cy in ((0.18, 0.03), (0.55, 0.05)) if land else ((0.25, 0.06), (0.62, 0.13)):
            cloud(d, W * cx, H * cy, H / 1300, (255, 255, 255))
        wall_top = H * (ground - (0.62 if land else 0.40))
        d.rectangle([0, wall_top, W, H * ground], fill=(250, 226, 192))
        for k in range(1, 14):
            yy = wall_top + (H * ground - wall_top) * k / 14
            d.line([0, yy, W, yy], fill=(236, 206, 168), width=max(2, int(3 * s)))
        d.rectangle([0, wall_top - 18 * s, W, wall_top + 6 * s], fill=(205, 120, 105))
        # door with a leafy wreath
        dx, dw = W * (0.2 if land else 0.24), W * (0.13 if land else 0.24)
        dtop = H * (ground - (0.48 if land else 0.31))
        d.rounded_rectangle([dx - dw / 2, dtop, dx + dw / 2, H * ground], int(40 * s), fill=(160, 105, 75), outline=(125, 80, 60), width=int(6 * s) + 1)
        d.ellipse([dx + dw * 0.28 - 9 * s, H * (ground - 0.2) - 9 * s, dx + dw * 0.28 + 9 * s, H * (ground - 0.2) + 9 * s], fill=(255, 210, 90))
        wx, wy, wr = dx, dtop + (H * ground - dtop) * 0.25, dw * 0.3
        for k in range(14):
            a = k / 14 * 6.283
            cc = [(240, 110, 70), (255, 175, 60), (210, 80, 70), (250, 200, 80)][k % 4]
            lx, ly = wx + math.cos(a) * wr, wy + math.sin(a) * wr
            d.ellipse([lx - 22 * s, ly - 13 * s, lx + 22 * s, ly + 13 * s], fill=cc)
        d.polygon([(wx - 16 * s, wy + wr + 4 * s), (wx, wy + wr - 12 * s), (wx + 16 * s, wy + wr + 4 * s)], fill=(240, 120, 150))
        # window with flower box
        if land:
            for wx2 in (W * 0.80,):
                ww, wh = W * 0.12, H * 0.17
                wy2 = H * (ground - 0.47)
                d.rounded_rectangle([wx2 - ww / 2, wy2, wx2 + ww / 2, wy2 + wh], int(14 * s), fill=(170, 215, 245), outline=(255, 255, 255), width=int(9 * s))
                d.line([wx2, wy2, wx2, wy2 + wh], fill=(255, 255, 255), width=int(7 * s))
                d.line([wx2 - ww / 2, wy2 + wh / 2, wx2 + ww / 2, wy2 + wh / 2], fill=(255, 255, 255), width=int(7 * s))
        # leaf garland
        gy = wall_top + 30 * s
        for k in range(int(W / (60 * s)) + 1):
            gx = k * 60 * s + 20 * s
            sag = math.sin((k % 6) / 6 * math.pi) * 28 * s
            cc = [(240, 110, 70), (255, 175, 60), (250, 205, 80), (215, 90, 70)][k % 4]
            d.ellipse([gx - 20 * s, gy + sag - 12 * s, gx + 20 * s, gy + sag + 12 * s], fill=cc)
        # long low pumpkin shelf (pumpkins stand on y = ground - 0.055)
        sx0, sx1 = W * (0.33 if land else 0.06), W * (0.97 if land else 0.94)
        st = H * (ground - 0.055)
        d.rounded_rectangle([sx0, st, sx1, st + 22 * s], int(8 * s), fill=(185, 125, 85), outline=(140, 90, 65), width=int(4 * s) + 1)
        for lx in (sx0 + 30 * s, (sx0 + sx1) / 2, sx1 - 30 * s):
            d.rectangle([lx - 12 * s, st + 22 * s, lx + 12 * s, H * ground], fill=(165, 110, 75))
        # potted yellow flowers
        for px in ((W * 0.04, W * 0.98) if land else (W * 0.05,)):
            pw = 70 * s
            d.polygon([(px - pw, H * (ground - 0.075)), (px + pw, H * (ground - 0.075)), (px + pw * 0.75, H * ground), (px - pw * 0.75, H * ground)], fill=(205, 115, 80))
            for k in range(7):
                fx2 = px + (k - 3) * 22 * s
                fy2 = H * (ground - 0.09) - (abs(3 - k) < 2) * 26 * s
                d.ellipse([fx2 - 22 * s, fy2 - 22 * s, fx2 + 22 * s, fy2 + 22 * s], fill=(255, 205, 60))
                d.ellipse([fx2 - 8 * s, fy2 - 8 * s, fx2 + 8 * s, fy2 + 8 * s], fill=(220, 140, 60))
        # wooden porch floor
        d.rectangle([0, H * ground, W, H], fill=(205, 150, 105))
        for k in range(8):
            yy = H * ground + (H - H * ground) * (k / 8) ** 1.3
            d.line([0, yy, W, yy], fill=(185, 130, 90), width=max(2, int(4 * s)))
        for k in range(12):
            lx, ly = rnd.uniform(0, W), rnd.uniform(H * (ground + 0.02), H * 0.99)
            cc = rnd.choice([(240, 110, 70), (255, 175, 60), (250, 205, 80)])
            d.ellipse([lx - 16 * s, ly - 9 * s, lx + 16 * s, ly + 9 * s], fill=cc)
    elif kind == "playroom":
        # Honey's sunny dress-up playroom: peach polka-dot wall, window, bunting, mirror, costume trunk, rug
        L = W > H
        im = grad(W, H, (255, 222, 200), (255, 236, 214))
        d = ImageDraw.Draw(im)
        for yy in range(0, int(H * ground), int(H * 0.09)):
            for xx in range(0, W + 60, int(H * 0.09)):
                off = (H * 0.045) if (yy // int(H * 0.09)) % 2 else 0
                d.ellipse([xx + off - 7, yy + H * 0.05 - 7, xx + off + 7, yy + H * 0.05 + 7], fill=(255, 205, 190))
        # window with afternoon sky and an autumn tree
        wx0, wx1 = W * (0.36 if L else 0.22), W * (0.64 if L else 0.78)
        wy0, wy1 = H * (0.14 if L else 0.08), H * (0.52 if L else 0.27)
        d.rounded_rectangle([wx0 - 16, wy0 - 16, wx1 + 16, wy1 + 16], 18, fill=(255, 250, 240), outline=OUT, width=5)
        sky = grad(int(wx1 - wx0), int(wy1 - wy0), (140, 200, 250), (215, 238, 255))
        sd = ImageDraw.Draw(sky)
        sw_, sh_ = sky.size
        sd.ellipse([-sw_ * 0.2, sh_ * 0.72, sw_ * 1.2, sh_ * 1.6], fill=(150, 205, 120))
        sd.rectangle([sw_ * 0.72, sh_ * 0.4, sw_ * 0.77, sh_ * 0.85], fill=(140, 95, 70))
        for (cx, cy, r, col) in ((0.745, 0.33, 0.2, (255, 160, 60)), (0.66, 0.42, 0.13, (245, 110, 70)), (0.83, 0.42, 0.13, (255, 205, 80))):
            sd.ellipse([sw_ * cx - sh_ * r, sh_ * cy - sh_ * r, sw_ * cx + sh_ * r, sh_ * cy + sh_ * r], fill=col)
        sd.ellipse([sw_ * 0.12, sh_ * 0.12, sw_ * 0.12 + sh_ * 0.2, sh_ * 0.32], fill=(255, 225, 120))
        for (cx, cy) in ((0.38, 0.2), (0.5, 0.16)):
            sd.ellipse([sw_ * cx - sh_ * 0.12, sh_ * cy - sh_ * 0.05, sw_ * cx + sh_ * 0.12, sh_ * cy + sh_ * 0.05], fill=(255, 255, 255))
        im.paste(sky, (int(wx0), int(wy0)))
        d = ImageDraw.Draw(im)
        d.line([(wx0 + wx1) / 2, wy0, (wx0 + wx1) / 2, wy1], fill=(255, 250, 240), width=12)
        d.line([wx0, (wy0 + wy1) / 2, wx1, (wy0 + wy1) / 2], fill=(255, 250, 240), width=12)
        # bunting
        cols = [(255, 120, 150), (255, 200, 80), (120, 200, 240), (150, 215, 130), (200, 160, 240)]
        n = 9 if L else 6
        d.line([0, H * 0.035, W, H * 0.035], fill=(200, 150, 120), width=4)
        for i in range(n):
            x = W * (i + 0.5) / n
            d.polygon([(x - W * 0.03, H * 0.035), (x + W * 0.03, H * 0.035), (x, H * 0.035 + H * 0.07)], fill=cols[i % 5], outline=OUT, width=3)
        # round mirror on the wall
        mx, my, mr = W * (0.86 if L else 0.84), H * (0.36 if L else 0.36), H * (0.11 if L else 0.055)
        d.ellipse([mx - mr - 14, my - mr * 1.3 - 14, mx + mr + 14, my + mr * 1.3 + 14], fill=(255, 190, 210), outline=OUT, width=5)
        d.ellipse([mx - mr, my - mr * 1.3, mx + mr, my + mr * 1.3], fill=(215, 238, 250))
        d.line([mx - mr * 0.4, my - mr * 0.7, mx + mr * 0.1, my - mr * 1.1], fill=(255, 255, 255), width=8)
        # floor + rug
        d.rectangle([0, H * ground, W, H], fill=(214, 160, 110))
        for k in range(1, 6):
            d.line([0, H * ground + k * H * 0.03, W, H * ground + k * H * 0.03], fill=(196, 142, 96), width=2)
        d.rectangle([0, H * ground - 6, W, H * ground + 4], fill=(240, 200, 160))
        d.ellipse([W * 0.2, H * (ground + 0.01), W * 0.8, H * (ground + 0.12)], fill=(180, 210, 245), outline=(150, 180, 230), width=6)
        d.ellipse([W * 0.28, H * (ground + 0.03), W * 0.72, H * (ground + 0.10)], outline=(255, 255, 255), width=5)
        # dress-up trunk with colourful clothes peeking out (left)
        tx0, tx1 = W * (0.0 if L else 0.0), W * (0.13 if L else 0.2)
        ty0 = H * (ground - (0.17 if L else 0.08))
        for (dx, col) in ((0.2, (255, 120, 150)), (0.5, (150, 215, 130)), (0.8, (255, 200, 80))):
            x = tx0 + (tx1 - tx0) * dx
            d.ellipse([x - W * 0.03, ty0 - H * 0.04, x + W * 0.03, ty0 + H * 0.03], fill=col, outline=OUT, width=4)
        d.rounded_rectangle([tx0 - 10, ty0, tx1, H * ground + 6], 14, fill=(200, 120, 80), outline=OUT, width=5)
        d.rectangle([tx0 - 10, ty0 + (H * ground - ty0) * 0.35, tx1, ty0 + (H * ground - ty0) * 0.45], fill=(240, 190, 90))
        d.ellipse([(tx0 + tx1) / 2 - 10, ty0 + (H * ground - ty0) * 0.3, (tx0 + tx1) / 2 + 10, ty0 + (H * ground - ty0) * 0.5], fill=(150, 90, 60))
    elif kind == "rainy_garden":
        # soft, friendly rainy morning: lavender-blue sky, puffy rain clouds, cottage, tulips, puddles, duck pond
        L = W > H
        im = grad(W, H, (176, 190, 226), (222, 230, 246))
        d = ImageDraw.Draw(im)
        for (cx, cy, s_) in ((0.12, 0.10, 1.3), (0.45, 0.06, 1.5), (0.78, 0.12, 1.3), (0.30, 0.22, 0.9), (0.66, 0.26, 0.8)):
            cloud(d, W * cx - min(W, H) * 0.1, H * cy * (1 if L else 0.6), min(W, H) / 900 * s_, (238, 240, 250))
        hills(d, W, H, ground - 0.13, 0.07, (150, 205, 150), 2)
        # Honey's cottage, left (glowing window)
        hx, hw = W * (0.15 if L else 0.2), min(W, H) * (0.40 if L else 0.36)
        top = H * (ground - (0.36 if L else 0.21))
        d.rectangle([hx - hw / 2, top, hx + hw / 2, H * ground], fill=(255, 225, 190))
        d.polygon([(hx - hw * 0.62, top + 4), (hx, top - hw * 0.42), (hx + hw * 0.62, top + 4)], fill=(220, 100, 110))
        d.rounded_rectangle([hx - hw * 0.13, H * ground - (H * ground - top) * 0.55, hx + hw * 0.13, H * ground], 24, fill=(150, 100, 70))
        wx, wy, ws = hx + hw * 0.3, top + (H * ground - top) * 0.3, hw * 0.12
        d.rectangle([wx - ws, wy - ws, wx + ws, wy + ws], fill=(255, 230, 150), outline=(255, 255, 255), width=5)
        hills(d, W, H, ground - 0.02, 0.035, (125, 200, 115), 4)
        # duck pond at the back right
        px0, px1 = W * (0.62 if L else 0.5), W * (0.99 if L else 1.05)
        d.ellipse([px0, H * (ground - 0.06), px1, H * (ground + 0.02)], fill=(110, 165, 225))
        d.ellipse([px0 + W * 0.03, H * (ground - 0.05), px1 - W * 0.03, H * (ground + 0.01)], fill=(140, 190, 240))
        for k in range(3):  # reeds
            rx_ = px1 - W * 0.04 - k * W * 0.02
            d.line([rx_, H * (ground - 0.05), rx_ - 6, H * (ground - 0.14)], fill=(90, 150, 90), width=6)
            E(d, rx_ - 6, H * (ground - 0.14), 9, 22, (150, 100, 70, 255), w=0)
        # ground + tulips
        d.rectangle([0, H * ground, W, H], fill=(120, 196, 112))
        for k in range(14 if L else 8):
            tx = W * (0.03 + k * (0.94 / ((14 if L else 8) - 1)))
            ty = H * (ground + 0.01 + (k % 2) * 0.02)
            d.line([tx, ty, tx, ty - H * 0.05], fill=(80, 150, 80), width=5)
            c = [(255, 120, 150), (255, 200, 80), (200, 150, 240), (255, 160, 90)][k % 4]
            d.polygon([(tx - H * 0.016, ty - H * 0.05), (tx - H * 0.016, ty - H * 0.08), (tx - H * 0.005, ty - H * 0.065),
                       (tx, ty - H * 0.085), (tx + H * 0.005, ty - H * 0.065), (tx + H * 0.016, ty - H * 0.08), (tx + H * 0.016, ty - H * 0.05)], fill=c)
        # shiny puddles in the grass (front)
        for (cx, cw) in (((0.30, 0.13), (0.62, 0.10)) if L else ((0.28, 0.2), (0.72, 0.16))):
            cy = H * (ground + (0.07 if L else 0.05))
            d.ellipse([W * (cx - cw), cy - H * 0.025, W * (cx + cw), cy + H * 0.025], fill=(140, 180, 235))
            d.ellipse([W * (cx - cw * 0.7), cy - H * 0.012, W * (cx + cw * 0.2), cy + H * 0.006], fill=(200, 225, 250))
    elif kind == "stretch_room":
        # Honey's cosy stretch corner at dusk: lavender wall, arched window with stars, fairy lights,
        # floor lamp glow, a potted plant, and three pastel stretch mats on a soft round rug.
        land = W > H
        im = grad(W, H, (196, 170, 222), (226, 200, 226))
        d = ImageDraw.Draw(im)
        for i in range(int(60 * W * H / (1920 * 1080))):  # tiny wallpaper stars
            x, y = rnd.uniform(0, W), rnd.uniform(H * 0.08, H * (ground - 0.05))
            r = H * 0.006
            d.polygon(star_pts(x, y, r, r * 0.45), fill=(240, 226, 248))
        d.rectangle([0, H * ground, W, H], fill=(200, 150, 112))
        for k in range(1, 6):  # floor boards
            y = H * ground + (H - H * ground) * k / 6
            d.line([0, y, W, y], fill=(184, 134, 98), width=3)
        d.rectangle([0, H * ground - 10, W, H * ground + 6], fill=(240, 228, 238))  # skirting board
        # arched window
        wx, ww = W * (0.5 if land else 0.5), W * (0.16 if land else 0.27)
        wt, wb = H * (0.12 if land else 0.11), H * (0.52 if land else 0.40)
        fr = (250, 244, 236)
        d.rounded_rectangle([wx - ww - 16, wt - 16, wx + ww + 16, wb + 16], int(ww), fill=fr)
        win = grad(int(2 * ww), int(wb - wt), (30, 34, 92), (120, 86, 150))
        mask = Image.new("L", win.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, win.size[0] - 1, win.size[1] - 1], int(ww), fill=255)
        wd = ImageDraw.Draw(win)  # distant hills inside the window
        wh = win.size[1]
        wd.ellipse([-ww * 0.4, wh * 0.78, ww * 1.3, wh * 1.4], fill=(60, 90, 120))
        wd.ellipse([ww * 0.8, wh * 0.82, ww * 2.4, wh * 1.4], fill=(50, 105, 110))
        im.paste(win, (int(wx - ww), int(wt)), mask)
        d = ImageDraw.Draw(im)
        for _ in range(18):
            stars.append((rnd.uniform(wx - ww * 0.8, wx + ww * 0.8), rnd.uniform(wt + ww * 0.3, wb - (wb - wt) * 0.28), rnd.uniform(1.5, 3.5), rnd.uniform(0, 6.28)))
        d.rectangle([wx - ww - 30, wb + 10, wx + ww + 30, wb + 34], fill=fr)  # sill
        d.line([wx, wt, wx, wb], fill=fr, width=10)
        d.line([wx - ww, (wt + ww + wb) / 2, wx + ww, (wt + ww + wb) / 2], fill=fr, width=10)
        # curtains
        for s in (-1, 1):
            cx = wx + s * (ww + 40)
            d.polygon([(cx - 40, wt - 40), (cx + 40, wt - 40), (cx + s * 25 + 30, wb + 60), (cx + s * 25 - 30, wb + 60)], fill=(255, 196, 214))
        d.rectangle([wx - ww - 110, wt - 52, wx + ww + 110, wt - 38], fill=(190, 140, 110))
        # fairy lights (twinkle via stars list)
        for i in range(13):
            x = W * (0.02 + i * 0.08)
            y = H * 0.05 + math.sin(i * 1.1) * H * 0.012
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(120, 100, 120))
            stars.append((x, y + 9, 6, i * 0.9))
        d.line([(W * (0.02 + i * 0.08), H * 0.05 + math.sin(i * 1.1) * H * 0.012) for i in range(13)], fill=(120, 100, 120), width=2)
        # floor lamp (right) with warm glow
        lx = W * (0.9 if land else 0.88)
        ly = H * (ground - (0.42 if land else 0.30))
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([lx - H * 0.22, ly - H * 0.18, lx + H * 0.22, ly + H * 0.26], fill=(255, 225, 150, 85))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
        d = ImageDraw.Draw(im)
        d.rectangle([lx - 6, ly, lx + 6, H * ground], fill=(150, 110, 90))
        d.ellipse([lx - 45, H * ground - 14, lx + 45, H * ground + 8], fill=(150, 110, 90))
        d.polygon([(lx - 50, ly + 10), (lx + 50, ly + 10), (lx + 32, ly - H * 0.07), (lx - 32, ly - H * 0.07)], fill=(255, 236, 170), outline=OUT, width=4)
        # potted plant (left)
        px = W * (0.08 if land else 0.1)
        pb = H * ground
        for a, r in ((-0.5, 1.0), (0.0, 1.2), (0.5, 1.0), (-0.9, 0.8), (0.9, 0.8)):
            ex, ey = px + math.sin(a) * H * 0.06 * r, pb - H * 0.1 - math.cos(a) * H * 0.06 * r
            d.ellipse([ex - H * 0.022, ey - H * 0.04, ex + H * 0.022, ey + H * 0.04], fill=(110, 185, 120), outline=(70, 140, 90), width=3)
        d.polygon([(px - H * 0.045, pb - H * 0.09), (px + H * 0.045, pb - H * 0.09), (px + H * 0.033, pb), (px - H * 0.033, pb)], fill=(240, 150, 120), outline=OUT, width=4)
        # round fluffy rug + three stretch mats (pink, mint, sky)
        ry0 = H * (ground - 0.012)
        d.ellipse([W * 0.06, ry0, W * 0.94, ry0 + H * (0.13 if land else 0.09)], fill=(250, 238, 214), outline=(232, 214, 186), width=6)
        mats = ((0.25, (255, 182, 200)), (0.5, (170, 226, 200)), (0.75, (170, 205, 245))) if land else ((0.22, (255, 182, 200)), (0.5, (170, 226, 200)), (0.78, (170, 205, 245)))
        for mx, col in mats:
            mw = W * (0.1 if land else 0.13)
            d.rounded_rectangle([W * mx - mw, ry0 + H * 0.012, W * mx + mw, ry0 + H * 0.045], 18, fill=col, outline=OUT, width=4)
    elif kind in ("living_room", "fort_ship"):
        # Honey's cosy living room on a rainy day: striped cream wall, big rainy window, green sofa,
        # lamp glow, bookshelf, wooden floor. "fort_ship" adds the blanket-fort ship: two chairs, a
        # cardboard-box hull (front edge is a foreground layer, so friends stand IN the boat), a broom
        # mast with a sheet sail and a star flag, and a blue blanket "sea" with soft wave curls.
        L = W > H
        im = grad(W, H, (255, 240, 220), (250, 228, 205))
        d = ImageDraw.Draw(im)
        sw = int(W * (0.05 if L else 0.09))
        for xx in range(0, W, sw * 2):
            d.rectangle([xx, 0, xx + sw, H * ground], fill=(252, 232, 210))
        # big window with a soft rainy sky
        wx0, wx1 = W * (0.33 if L else 0.2), W * (0.67 if L else 0.8)
        wy0, wy1 = H * (0.1 if L else 0.07), H * (0.5 if L else 0.28)
        d.rounded_rectangle([wx0 - 18, wy0 - 18, wx1 + 18, wy1 + 18], 20, fill=(255, 252, 245), outline=OUT, width=5)
        sky = grad(int(wx1 - wx0), int(wy1 - wy0), (170, 180, 225), (215, 220, 240))
        sd = ImageDraw.Draw(sky)
        sw_, sh_ = sky.size
        sd.ellipse([-sw_ * 0.2, sh_ * 0.75, sw_ * 1.2, sh_ * 1.6], fill=(150, 195, 140))
        for (cx, cy, r) in ((0.25, 0.22, 0.2), (0.45, 0.16, 0.24), (0.7, 0.24, 0.2)):
            sd.ellipse([sw_ * cx - sh_ * r * 1.4, sh_ * cy - sh_ * r * 0.7, sw_ * cx + sh_ * r * 1.4, sh_ * cy + sh_ * r * 0.7], fill=(235, 238, 250))
        for i in range(40):
            x, y = rnd.uniform(0, sw_), rnd.uniform(sh_ * 0.3, sh_ * 0.95)
            sd.line([x, y, x - 4, y + sh_ * 0.06], fill=(240, 245, 255), width=3)
        im.paste(sky, (int(wx0), int(wy0)))
        d = ImageDraw.Draw(im)
        for i in range(10):  # shiny drops on the glass
            x, y = rnd.uniform(wx0 + 20, wx1 - 20), rnd.uniform(wy0 + 20, wy1 - 20)
            r = H * 0.007
            d.ellipse([x - r, y - r * 1.3, x + r, y + r * 1.3], fill=(250, 252, 255))
        d.line([(wx0 + wx1) / 2, wy0, (wx0 + wx1) / 2, wy1], fill=(255, 252, 245), width=12)
        d.line([wx0, (wy0 + wy1) / 2, wx1, (wy0 + wy1) / 2], fill=(255, 252, 245), width=12)
        # curtains
        for (x0, x1) in ((wx0 - W * 0.07, wx0 + W * 0.01), (wx1 - W * 0.01, wx1 + W * 0.07)):
            d.rounded_rectangle([x0, wy0 - 34, x1, wy1 + H * 0.04], 30, fill=(255, 175, 160), outline=OUT, width=4)
        d.line([wx0 - W * 0.09, wy0 - 34, wx1 + W * 0.09, wy0 - 34], fill=(180, 120, 90), width=10)
        # lamp glow (left) + bookshelf (right)
        lx, ly = W * (0.07 if L else 0.1), H * (ground - (0.42 if L else 0.3))
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([lx - H * 0.16, ly - H * 0.14, lx + H * 0.16, ly + H * 0.18], fill=(255, 230, 160, 110))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(45)))
        d = ImageDraw.Draw(im)
        d.line([lx, ly, lx, H * ground], fill=(150, 110, 80), width=10)
        d.polygon([(lx - H * 0.05, ly), (lx + H * 0.05, ly), (lx + H * 0.035, ly - H * 0.07), (lx - H * 0.035, ly - H * 0.07)], fill=(255, 220, 140), outline=OUT)
        bx0, bx1 = W * (0.86 if L else 0.84), W * (0.98 if L else 1.0)
        by0 = H * (ground - (0.5 if L else 0.3))
        d.rectangle([bx0, by0, bx1, H * ground], fill=(200, 140, 95), outline=OUT, width=4)
        nshelf = 4
        for k in range(nshelf):
            y = by0 + (H * ground - by0) * (k + 1) / (nshelf + 0.3)
            d.line([bx0, y, bx1, y], fill=(150, 100, 70), width=6)
            x = bx0 + 8
            for j in range(5):
                bwid = (bx1 - bx0) * rnd.uniform(0.1, 0.16)
                bh = (H * ground - by0) / (nshelf + 0.3) * rnd.uniform(0.55, 0.8)
                col = [(255, 120, 150), (120, 200, 240), (255, 200, 80), (150, 215, 130), (200, 160, 240)][(j + k) % 5]
                if x + bwid < bx1 - 6:
                    d.rectangle([x, y - bh, x + bwid, y - 3], fill=col)
                x += bwid + 4
        # floor
        d.rectangle([0, H * ground, W, H], fill=(205, 150, 100))
        for k in range(1, 6):
            d.line([0, H * ground + k * H * 0.03, W, H * ground + k * H * 0.03], fill=(188, 134, 88), width=2)
        d.rectangle([0, H * ground - 6, W, H * ground + 4], fill=(240, 205, 165))
        if kind == "living_room":
            # green sofa (left) and a soft round rug
            sx0, sx1 = W * (0.0 if L else -0.05), W * (0.3 if L else 0.36)
            sy = H * (ground - (0.2 if L else 0.12))
            d.rounded_rectangle([sx0, sy - H * (0.1 if L else 0.06), sx1, sy + H * 0.04], 40, fill=(120, 190, 150), outline=OUT, width=5)
            d.rounded_rectangle([sx0 - 10, sy, sx1 + 20, H * ground + 2], 30, fill=(140, 205, 165), outline=OUT, width=5)
            d.line([(sx0 + sx1) / 2, sy + 10, (sx0 + sx1) / 2, sy + H * 0.06], fill=(110, 175, 135), width=5)
            d.ellipse([W * 0.32, H * (ground + 0.015), W * 0.82, H * (ground + 0.12)], fill=(255, 205, 140), outline=(240, 175, 110), width=6)
            d.ellipse([W * 0.39, H * (ground + 0.035), W * 0.75, H * (ground + 0.1)], outline=(255, 245, 230), width=5)
        else:
            # blue blanket sea with wave curls
            d.rectangle([0, H * (ground + 0.01), W, H], fill=(110, 170, 235))
            for row in range(3):
                y = H * (ground + 0.035 + row * 0.04)
                for k in range(-1, 12):
                    x = W * (k / 10.0) + (row % 2) * W * 0.05
                    d.arc([x, y - H * 0.015, x + W * 0.06, y + H * 0.02], 200, 340, fill=(235, 245, 255), width=5)
            # two little chairs holding up a polka-dot blanket roof
            hx0, hx1 = W * (0.14 if L else 0.03), W * (0.86 if L else 0.97)
            ry = H * (ground - (0.5 if L else 0.34))
            seat = H * (ground - (0.2 if L else 0.13))
            for cx in (hx0 + W * 0.025, hx1 - W * 0.025):
                cw = W * (0.035 if L else 0.05)
                for lx_ in (cx - cw * 0.8, cx + cw * 0.8):
                    d.line([lx_, seat, lx_, H * ground], fill=(170, 105, 65), width=10)
                d.rounded_rectangle([cx - cw, ry, cx + cw, seat], 14, fill=(200, 130, 85), outline=OUT, width=4)
                d.rounded_rectangle([cx - cw * 1.3, seat - H * 0.012, cx + cw * 1.3, seat + H * 0.012], 6, fill=(185, 115, 75), outline=OUT, width=3)
            sag = H * 0.035
            top_pts = [(hx0 - W * 0.01 + (hx1 - hx0 + W * 0.02) * k / 30, ry - H * 0.01 + math.sin(k / 30 * math.pi) * sag) for k in range(31)]
            bot_pts = [(x, y + H * 0.045 + (H * 0.012 if k % 3 == 1 else 0)) for k, (x, y) in enumerate(top_pts)][::-1]
            d.polygon(top_pts + bot_pts, fill=(190, 160, 235), outline=OUT, width=4)
            for k in range(2, 30, 3):
                x, y = top_pts[k]
                d.ellipse([x - 7, y + H * 0.018, x + 7, y + H * 0.018 + 14], fill=(255, 255, 255))
            # sheet sail on a broom mast with a star flag (pokes through the blanket)
            mx = W * 0.5
            top = H * (0.04 if L else 0.06)
            d.line([mx, top, mx, H * ground], fill=(190, 130, 80), width=int(H * 0.012))
            sb = ry - H * 0.03
            d.polygon([(mx + 10, top + H * 0.03), (mx + 10, sb), (mx + W * (0.18 if L else 0.32), sb)], fill=(255, 255, 250), outline=OUT, width=5)
            d.polygon([(mx - 10, top + H * 0.05), (mx - 10, sb), (mx - W * (0.13 if L else 0.24), sb)], fill=(255, 220, 150), outline=OUT, width=5)
            d.polygon([(mx, top), (mx, top + H * 0.035), (mx - W * (0.05 if L else 0.09), top + H * 0.0175)], fill=(255, 120, 150), outline=OUT)
            # back of the cardboard-box hull
            hy = H * (ground - (0.1 if L else 0.07))
            d.rectangle([hx0, hy, hx1, H * ground], fill=(205, 160, 110), outline=OUT, width=4)
            fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fg)
            fy = H * (ground - (0.05 if L else 0.04))
            hull = [(hx0 - W * 0.02, fy), (hx1 + W * 0.02, fy), (hx1 - W * 0.04, H * (ground + 0.03)), (hx0 + W * 0.04, H * (ground + 0.03))]
            fd.polygon(hull, fill=(225, 175, 120), outline=OUT, width=6)
            fd.line([hx0 + W * 0.02, fy + H * 0.025, hx1 - W * 0.02, fy + H * 0.025], fill=(195, 145, 95), width=4)
            for k in range(3):  # painted portholes
                x = hx0 + (hx1 - hx0) * (0.25 + 0.25 * k)
                r = H * 0.016
                fd.ellipse([x - r, fy + H * 0.012 - r, x + r, fy + H * 0.012 + r], fill=(150, 200, 250), outline=OUT, width=4)
    elif kind == "dusk_stage":
        # golden-hour meadow concert: lavender-peach sky, rising moon, lantern string, big tree-stump stage centre
        land = W > H
        im = grad(W, H, (118, 112, 196), (255, 192, 160))
        d = ImageDraw.Draw(im)
        mx, my, mr = W * (0.56 if land else 0.52), H * (0.36 if land else 0.34), min(W, H) * 0.07
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([mx - mr * 2.4, my - mr * 2.4, mx + mr * 2.4, my + mr * 2.4], fill=(255, 245, 200, 90))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
        d = ImageDraw.Draw(im)
        d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(255, 246, 205))
        for _ in range(int(35 * W * H / (1920 * 1080))):
            stars.append((rnd.uniform(0, W), rnd.uniform(H * 0.03, H * 0.3), rnd.uniform(1.2, 2.8), rnd.uniform(0, 6.28)))
        for i in range(3):
            cloud(d, rnd.uniform(0, W * 0.3 if land else W * 0.1), rnd.uniform(H * 0.22, H * 0.38), min(W, H) / 1100, (255, 205, 215))
        hills(d, W, H, ground - 0.13, 0.08, (190, 150, 190), 4)
        tree(d, W, H, W * (0.9 if land else 0.92), False)
        hills(d, W, H, ground - 0.03, 0.05, (130, 185, 125), 6)
        d.rectangle([0, H * ground, W, H], fill=(120, 180, 115))
        # big tree-stump stage
        sx, sw = W * 0.5, W * (0.13 if land else 0.24)
        top, bot = H * (ground - (0.1 if land else 0.065)), H * (ground + 0.01)
        eh = sw * 0.32
        d.rectangle([sx - sw, top, sx + sw, bot], fill=(150, 100, 70))
        for k in range(1, 6):
            xx = sx - sw + k * 2 * sw / 6
            d.line([xx, top + eh * 0.5, xx, bot - 6], fill=(125, 82, 58), width=5)
        d.ellipse([sx - sw - 12, bot - eh * 0.6, sx + sw + 12, bot + eh * 0.5], fill=(150, 100, 70))
        d.ellipse([sx - sw, top - eh / 2, sx + sw, top + eh / 2], fill=(222, 178, 130), outline=(150, 100, 70), width=8)
        for r in (0.7, 0.45, 0.2):
            d.ellipse([sx - sw * r, top - eh / 2 * r, sx + sw * r, top + eh / 2 * r], outline=(190, 140, 100), width=4)
        # lantern string with glowing paper lanterns
        x0, x1 = W * 0.03, W * 0.97
        yA, sag = H * (0.1 if land else 0.13), H * 0.07
        d.line([x0, yA - H * 0.02, x0, H * ground], fill=(130, 90, 70), width=10)
        d.line([x1, yA - H * 0.02, x1, H * ground], fill=(130, 90, 70), width=10)
        pts = [(x0 + (x1 - x0) * t, yA + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 40)]
        d.line(pts, fill=(110, 80, 70), width=4)
        cols = [(255, 150, 170), (255, 215, 110), (150, 210, 255), (180, 235, 150), (210, 170, 255)]
        n = 9 if land else 6
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        lan = []
        for k in range(n):
            t = (k + 0.5) / n
            lx, ly = x0 + (x1 - x0) * t, yA + sag * 4 * t * (1 - t) + H * 0.035
            lr = min(W, H) * 0.028
            gd.ellipse([lx - lr * 2.5, ly - lr * 2.5, lx + lr * 2.5, ly + lr * 2.5], fill=cols[k % 5] + (110,))
            lan.append((lx, ly, lr, cols[k % 5]))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(25)))
        d = ImageDraw.Draw(im)
        for lx, ly, lr, c in lan:
            d.line([lx, ly - lr * 1.6, lx, ly - lr], fill=(110, 80, 70), width=3)
            d.ellipse([lx - lr, ly - lr, lx + lr, ly + lr * 1.1], fill=c, outline=OUT, width=4)
            d.line([lx - lr * 0.5, ly - lr * 0.95, lx + lr * 0.5, ly - lr * 0.95], fill=(110, 80, 70), width=5)
        flowers(d, W, H, ground * H, 55, 21)
        for _ in range(8):
            stars.append((rnd.uniform(W * 0.05, W * 0.95), rnd.uniform(H * (ground - 0.3), H * (ground - 0.08)), rnd.uniform(3, 5), rnd.uniform(0, 6.28)))
    elif kind == "sunny_hill":
        # bright picnic hill: big tree + small sapling (big/small), slide (up/down), stepping-stone path
        land = W > H
        im = grad(W, H, (125, 200, 250), (250, 246, 220))
        d = ImageDraw.Draw(im)
        sx, sy, sr = W * (0.42 if land else 0.5), H * (0.13 if land else 0.1), min(W, H) * 0.07
        d.ellipse([sx - sr * 1.4, sy - sr * 1.4, sx + sr * 1.4, sy + sr * 1.4], fill=(255, 242, 175))
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 216, 95))
        for cx, cy in ((0.12, 0.08), (0.6, 0.05), (0.78, 0.16)):
            cloud(d, W * cx, H * cy, min(W, H) / 1100, (255, 255, 255))
        hills(d, W, H, ground - 0.15, 0.09, (175, 225, 150), 12)
        # big tree (left) and a small sapling beside it
        bx = W * (0.07 if land else 0.12)
        U = H if land else W * 0.7
        tw, tb = U * 0.035, H * (ground - 0.01)
        d.rectangle([bx - tw, H * ground - U * 0.42, bx + tw, tb], fill=(120, 85, 62))
        for dx, dy, r in ((0, -0.5, 0.15), (-0.09, -0.42, 0.11), (0.09, -0.42, 0.11), (0, -0.62, 0.11)):
            d.ellipse([bx + dx * U - r * U, H * ground + dy * U - r * U * 0.85, bx + dx * U + r * U, H * ground + dy * U + r * U * 0.85], fill=(105, 185, 105))
        for (ax, ay) in ((-0.06, -0.5), (0.05, -0.45), (0.01, -0.6), (-0.03, -0.4)):
            d.ellipse([bx + ax * U - 9, H * ground + ay * U - 9, bx + ax * U + 9, H * ground + ay * U + 9], fill=(235, 70, 80))
        nx = W * (0.2 if land else 0.33)
        d.rectangle([nx - U * 0.007, H * ground - U * 0.12, nx + U * 0.007, tb], fill=(120, 85, 62))
        d.ellipse([nx - U * 0.04, H * ground - U * 0.17, nx + U * 0.04, H * ground - U * 0.1], fill=(140, 205, 120))
        hills(d, W, H, ground - 0.02, 0.035, (130, 205, 112), 13)
        d.rectangle([0, H * ground, W, H], fill=(128, 204, 110))
        slide(d, W, H, W * (0.86 if land else 0.8), ground - 0.005, 1.0 if land else 0.8)
        # stepping-stone path across the front
        for k in range(7):
            px = W * (0.08 + k * 0.14)
            py = H * (ground + 0.035 + 0.02 * math.sin(k * 1.3))
            d.ellipse([px - H * 0.04, py - H * 0.014, px + H * 0.04, py + H * 0.014], fill=(225, 215, 195))
        flowers(d, W, H, ground * H, 50, 31)
    elif kind == "autumn_park":
        # sunny autumn park: soft blue sky, three autumn trees, a curvy path, a green park bench (right),
        # scattered fallen leaves on the grass. Add "leaves": true to a scene for gently falling leaves.
        land = W > H
        im = grad(W, H, (140, 200, 245), (255, 236, 205))
        d = ImageDraw.Draw(im)
        sx, sy, sr = W * (0.5 if land else 0.62), H * (0.12 if land else 0.09), min(W, H) * 0.065
        d.ellipse([sx - sr * 1.4, sy - sr * 1.4, sx + sr * 1.4, sy + sr * 1.4], fill=(255, 238, 180))
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 210, 95))
        for cx, cy in ((0.15, 0.07), (0.72, 0.1)):
            cloud(d, W * cx, H * cy, min(W, H) / 1100, (255, 252, 248))
        hills(d, W, H, ground - 0.15, 0.07, (200, 205, 130), 21)
        if land:
            autumn_tree(d, W, H, W * 0.08, ground - 0.06, 1.0)
            autumn_tree(d, W, H, W * 0.33, ground - 0.12, 0.55, ((255, 205, 80), (255, 170, 60), (240, 130, 60)))
            autumn_tree(d, W, H, W * 0.93, ground - 0.07, 0.95, ((245, 110, 70), (255, 185, 70), (200, 120, 70)))
        else:
            autumn_tree(d, W, H, W * 0.1, ground - 0.07, 0.6, sw=1.5)
            autumn_tree(d, W, H, W * 0.9, ground - 0.08, 0.65, ((245, 110, 70), (255, 185, 70), (200, 120, 70)), sw=1.6)
        hills(d, W, H, ground - 0.03, 0.03, (150, 200, 110), 22)
        d.rectangle([0, H * ground, W, H], fill=(140, 195, 100))
        # curvy sandy path
        pts_l, pts_r = [], []
        for k in range(21):
            tt = k / 20
            yy = H * (ground - 0.03 + (1 - ground + 0.03) * tt)
            xx = W * (0.5 + 0.12 * math.sin(tt * 3.0)) 
            wdt = W * (0.03 + 0.11 * tt) if land else W * (0.05 + 0.2 * tt)
            pts_l.append((xx - wdt, yy)); pts_r.append((xx + wdt, yy))
        d.polygon(pts_l + pts_r[::-1], fill=(240, 220, 175))
        # park bench (right, behind characters)
        bx, by, bw = W * (0.78 if land else 0.8), H * (ground - 0.01), min(W, H) * 0.22
        GREEN = (90, 160, 120)
        for k in range(3):
            d.rounded_rectangle([bx - bw / 2, by - bw * (0.55 - k * 0.09), bx + bw / 2, by - bw * (0.49 - k * 0.09)], 6, fill=GREEN)
        d.rounded_rectangle([bx - bw / 2 - 6, by - bw * 0.25, bx + bw / 2 + 6, by - bw * 0.19], 6, fill=GREEN)
        for lx in (bx - bw * 0.42, bx + bw * 0.42):
            d.rectangle([lx - 6, by - bw * 0.25, lx + 6, by], fill=(80, 80, 95))
        # fallen leaves scattered on the grass
        for i in range(70 if land else 55):
            lx = rnd.uniform(0, W)
            ly = H * rnd.uniform(ground - 0.01, 0.995)
            _leaf(d, lx, ly, H * rnd.uniform(0.018, 0.03), ["red", "orange", "yellow", "brown"][i % 4], rnd.uniform(0, 6.28), ol=False)
    elif kind == "autumn_swings":
        # Autumn park playground: soft peach-blue sky, autumn trees left/right, a big wooden A-frame swing set
        # in the middle (frame + beam only; seats are sprites: swing_empty / pip_swing / lulu_swing / honey_swing /
        # dotty_swing, top edge = pivot on the beam at y=BEAM), a little "wait here" leaf line and a sand path.
        land = W > H
        im = grad(W, H, (150, 205, 248), (255, 232, 200))
        d = ImageDraw.Draw(im)
        sx, sy, sr = W * (0.86 if land else 0.82), H * (0.12 if land else 0.08), min(W, H) * 0.06
        d.ellipse([sx - sr * 1.4, sy - sr * 1.4, sx + sr * 1.4, sy + sr * 1.4], fill=(255, 238, 180))
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 210, 95))
        for cx, cy in ((0.2, 0.08), (0.58, 0.05)):
            cloud(d, W * cx, H * cy, min(W, H) / 1150, (255, 252, 248))
        hills(d, W, H, ground - 0.14, 0.06, (205, 200, 135), 31)
        if land:
            autumn_tree(d, W, H, W * 0.07, ground - 0.05, 1.0, ((255, 185, 70), (245, 110, 70), (255, 215, 90)))
            autumn_tree(d, W, H, W * 0.94, ground - 0.06, 0.9)
        else:
            autumn_tree(d, W, H, W * 0.06, ground - 0.08, 0.55, sw=1.4)
            autumn_tree(d, W, H, W * 0.95, ground - 0.09, 0.6, ((245, 110, 70), (255, 185, 70), (200, 120, 70)), sw=1.5)
        hills(d, W, H, ground - 0.03, 0.025, (150, 200, 110), 32)
        d.rectangle([0, H * ground, W, H], fill=(140, 195, 100))
        # soft wood-chip patch under the swings
        cx = W * 0.5
        d.ellipse([cx - W * (0.26 if land else 0.45), H * (ground - 0.03), cx + W * (0.26 if land else 0.45), H * (ground + 0.07)], fill=(225, 180, 130))
        # A-frame swing set
        BEAM = 0.255 if land else 0.29
        bl, br = W * (0.30 if land else 0.06), W * (0.70 if land else 0.94)
        WOOD, DARK = (205, 140, 90), (160, 100, 65)
        spread = W * (0.07 if land else 0.09)
        for px in (bl, br):
            for k in (-1, 1):
                d.line([(px, H * BEAM), (px + k * spread, H * (ground + 0.01))], fill=DARK, width=int(min(W, H) * 0.024))
                d.line([(px, H * BEAM), (px + k * spread, H * (ground + 0.01))], fill=WOOD, width=int(min(W, H) * 0.016))
        bh = min(W, H) * 0.028
        d.rounded_rectangle([bl - spread * 0.6, H * BEAM - bh, br + spread * 0.6, H * BEAM + bh * 0.6], int(bh * 0.6), fill=(230, 120, 110), outline=(150, 80, 80), width=4)
        for px in (bl, br):
            d.ellipse([px - bh, H * BEAM - bh * 0.7, px + bh, H * BEAM + bh * 0.9], fill=(255, 205, 90), outline=(150, 80, 80), width=3)
        # fallen leaves on the grass
        for i in range(60 if land else 48):
            lx = rnd.uniform(0, W)
            ly = H * rnd.uniform(ground + 0.005, 0.995)
            _leaf(d, lx, ly, H * rnd.uniform(0.016, 0.028), ["red", "orange", "yellow", "brown"][i % 4], rnd.uniform(0, 6.28), ol=False)
    elif kind == "mimi_room":
        # Mimi Kitten's cosy cottage bedroom at night: mint wall with cream dots, square window with
        # stars (Moon fits at x=0.74 y=0.36 scale 0.5 landscape / x=0.5 y=0.27 scale 0.55 vertical),
        # a warm mushroom night-light, a yarn basket, a little star picture, and a big round wicker
        # kitten bed with a pink cushion and blanket. The bed's front rim is a foreground layer, so
        # Mimi sits IN it at x=0.36 y=0.80 landscape / x=0.5 y=0.70 vertical (scale 0.9).
        land = W > H
        im = grad(W, H, (150, 196, 186), (186, 222, 206))
        d = ImageDraw.Draw(im)
        for i in range(int(70 * W * H / (1920 * 1080))):
            x, y = rnd.uniform(0, W), rnd.uniform(H * 0.03, H * (ground - 0.04))
            r = H * 0.007
            d.ellipse([x - r, y - r, x + r, y + r], fill=(214, 236, 222))
        d.rectangle([0, H * ground, W, H], fill=(190, 140, 105))
        for k in range(1, 6):
            y = H * ground + (H - H * ground) * k / 6
            d.line([0, y, W, y], fill=(172, 124, 92), width=3)
        d.rectangle([0, H * ground - 10, W, H * ground + 6], fill=(246, 238, 226))
        # square window with night sky
        wx, wy = W * (0.74 if land else 0.5), H * (0.32 if land else 0.24)
        ww, wh = W * (0.11 if land else 0.22), H * (0.2 if land else 0.11)
        fr = (255, 248, 236)
        d.rounded_rectangle([wx - ww - 18, wy - wh - 18, wx + ww + 18, wy + wh + 18], 22, fill=fr)
        win = grad(int(2 * ww), int(2 * wh), (28, 32, 88), (96, 74, 150))
        im.paste(win, (int(wx - ww), int(wy - wh)))
        d = ImageDraw.Draw(im)
        for _ in range(16):
            stars.append((rnd.uniform(wx - ww * 0.9, wx + ww * 0.9), rnd.uniform(wy - wh * 0.9, wy + wh * 0.9), rnd.uniform(1.5, 3.5), rnd.uniform(0, 6.28)))
        d.line([wx, wy - wh, wx, wy + wh], fill=fr, width=10)
        d.line([wx - ww, wy, wx + ww, wy], fill=fr, width=10)
        d.rectangle([wx - ww - 34, wy + wh + 12, wx + ww + 34, wy + wh + 36], fill=fr)
        for s in (-1, 1):  # scalloped pink curtains
            cx = wx + s * (ww + 30)
            d.polygon([(cx - 36, wy - wh - 40), (cx + 36, wy - wh - 40), (cx + s * 20 + 26, wy + wh + 50), (cx + s * 20 - 26, wy + wh + 50)], fill=(255, 190, 210))
        d.rectangle([wx - ww - 100, wy - wh - 52, wx + ww + 100, wy - wh - 38], fill=(200, 150, 120))
        # star picture on the wall
        px, py = W * (0.12 if land else 0.11), H * (0.3 if land else 0.47)
        pr = H * (0.07 if land else 0.045)
        d.rounded_rectangle([px - pr, py - pr, px + pr, py + pr], 12, fill=(255, 236, 200), outline=(200, 150, 120), width=10)
        d.polygon(star_pts(px, py, pr * 0.6), fill=(255, 205, 80), outline=OUT, width=4)
        # mushroom night-light with warm glow (right)
        lx = W * (0.9 if land else 0.86)
        ly = H * (ground - 0.06)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([lx - H * 0.17, ly - H * 0.17, lx + H * 0.17, ly + H * 0.15], fill=(255, 220, 150, 95))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(45)))
        d = ImageDraw.Draw(im)
        sr = H * (0.03 if land else 0.022)
        d.rounded_rectangle([lx - sr * 0.45, ly, lx + sr * 0.45, H * ground], 8, fill=(255, 246, 226), outline=OUT, width=4)
        d.pieslice([lx - sr * 1.4, ly - sr * 1.2, lx + sr * 1.4, ly + sr * 1.2], 180, 360, fill=(255, 150, 140), outline=OUT, width=4)
        for dx, dy in ((-0.6, -0.5), (0.3, -0.8), (0.75, -0.35)):
            d.ellipse([lx + dx * sr - 7, ly + dy * sr - 7, lx + dx * sr + 7, ly + dy * sr + 7], fill=(255, 250, 240))
        # yarn basket (far left)
        yx = W * (0.07 if land else 0.12)
        yr = H * (0.045 if land else 0.03)
        for k, col in enumerate(((150, 190, 250), (255, 170, 200), (255, 215, 110))):
            ex = yx + (k - 1) * yr * 0.9
            d.ellipse([ex - yr * 0.6, H * ground - yr * 2.0, ex + yr * 0.6, H * ground - yr * 0.8], fill=col, outline=OUT, width=4)
        d.rounded_rectangle([yx - yr * 1.7, H * ground - yr * 1.25, yx + yr * 1.7, H * ground], 14, fill=(214, 160, 100), outline=OUT, width=5)
        # soft round rug
        d.ellipse([W * 0.1, H * (ground - 0.01), W * 0.9, H * (ground + (0.11 if land else 0.08))], fill=(255, 226, 232), outline=(240, 200, 210), width=6)
        # round wicker kitten bed: back rim + cushion here, front rim in fg
        bx = W * (0.36 if land else 0.5)
        brx = W * (0.15 if land else 0.3)
        bty = H * (ground - (0.15 if land else 0.09))
        bby = H * (ground + 0.005)
        d.ellipse([bx - brx, bty, bx + brx, bby], fill=(214, 160, 100), outline=OUT, width=6)
        d.ellipse([bx - brx * 0.86, bty + (bby - bty) * 0.12, bx + brx * 0.86, bby - (bby - bty) * 0.2], fill=(255, 180, 205))
        fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fg)
        rim_t = bty + (bby - bty) * 0.5
        fd.chord([bx - brx, rim_t - (bby - rim_t), bx + brx, bby], 0, 180, fill=(214, 160, 100), outline=OUT, width=6)
        for k in range(1, 4):  # wicker weave lines
            yy = rim_t + (bby - rim_t) * k / 4
            hw = brx * math.sqrt(max(0, 1 - ((yy - rim_t) / (bby - rim_t)) ** 2))
            fd.line([bx - hw + 12, yy, bx + hw - 12, yy], fill=(186, 130, 78), width=5)
        # little lavender blanket folded over the rim
        fd.rounded_rectangle([bx - brx * 0.55, rim_t - H * 0.012, bx + brx * 0.25, rim_t + (bby - rim_t) * 0.55], 20, fill=(200, 180, 240), outline=OUT, width=5)
        for k in range(4):
            ex = bx - brx * 0.45 + k * brx * 0.2
            fd.ellipse([ex - 8, rim_t + 4, ex + 8, rim_t + 20], fill=(255, 250, 255))
    elif kind == "twilight_hill":
        # Honey's hilltop garden at twilight: blue-to-peach sky, the big sleepy cloud family up high,
        # little picket fence, a wooden post for Ollie on the right, soft grass
        land = W > H
        im = grad(W, H, (60, 70, 150), (250, 185, 175))
        d = ImageDraw.Draw(im)
        for _ in range(int(70 * W * H / (1920 * 1080))):
            stars.append((rnd.uniform(0, W), rnd.uniform(0, H * 0.32), rnd.uniform(1.5, 3.2), rnd.uniform(0, 6.28)))
        # big sleepy cloud family (soft lavender, sleepy faces)
        fam = [(0.20, 0.13, 1.25), (0.52, 0.09, 1.55), (0.83, 0.15, 1.15)] if land else [(0.22, 0.12, 1.0), (0.58, 0.08, 1.25), (0.86, 0.17, 0.85)]
        for (cx, cy, sc) in fam:
            s = min(W, H) / 900 * sc
            x, y = W * cx - 62 * s, H * cy
            cloud(d, x, y, s, (225, 215, 245))
            cloud(d, x + 8 * s, y + 6 * s, s * 0.93, (240, 234, 252))
            fx = x + 62 * s
            for side in (-1, 1):
                d.arc([fx + side * 24 * s - 11 * s, y - 2 * s, fx + side * 24 * s + 11 * s, y + 10 * s], 20, 160, fill=(130, 110, 150), width=max(2, int(3 * s)))
            d.ellipse([fx - 40 * s, y + 12 * s, fx - 26 * s, y + 20 * s], fill=(250, 190, 205))
            d.ellipse([fx + 26 * s, y + 12 * s, fx + 40 * s, y + 20 * s], fill=(250, 190, 205))
        # low peach sun glow on the horizon
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([W * 0.30, H * (ground - 0.32), W * 0.70, H * (ground - 0.02)], fill=(255, 210, 160, 120))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
        d = ImageDraw.Draw(im)
        hills(d, W, H, ground - 0.14, 0.06, (120, 130, 175), 4)
        hills(d, W, H, ground - 0.05, 0.05, (95, 150, 120), 6)
        d.rectangle([0, H * ground, W, H], fill=(95, 160, 115))
        # small picket fence on the left
        f0, f1 = (0.0, 0.26) if land else (0.0, 0.30)
        fy = H * (ground - (0.12 if land else 0.07))
        d.rectangle([W * f0, fy + H * 0.025, W * f1, fy + H * 0.04], fill=(250, 240, 230))
        for k in range(int((f1 - f0) * (18 if land else 10)) + 1):
            px = W * f0 + k * W * (1 / 18 if land else 1 / 10) + 10
            d.polygon([(px - 14, H * ground), (px - 14, fy + 12), (px, fy - 4), (px + 14, fy + 12), (px + 14, H * ground)], fill=(250, 240, 230), outline=(170, 140, 140))
        # wooden post for Ollie on the right
        px = W * (0.86 if land else 0.84)
        top = H * (ground - (0.24 if land else 0.16))
        pw = min(W, H) * 0.05
        d.rounded_rectangle([px - pw, top, px + pw, H * ground + 6], 14, fill=(150, 105, 80), outline=(110, 75, 65), width=5)
        d.ellipse([px - pw, top - pw * 0.35, px + pw, top + pw * 0.35], fill=(185, 140, 105), outline=(110, 75, 65), width=5)
        flowers(d, W, H, ground * H + H * 0.02, 35, 21)
    elif kind == "bathroom":
        # Honey's sunny morning bathroom: aqua wall with bubble dots above white square tiles, round
        # porthole window with the morning sun (left), towel hooks, and a low kid-height sink on the
        # right with a mirror, a cup of four toothbrushes (pink, blue, yellow, lavender) and a pink step
        # stool. Lavender/white checker floor and a round blue bath mat front-centre.
        L = W > H
        im = grad(W, H, (175, 225, 228), (200, 238, 236))
        d = ImageDraw.Draw(im)
        for i in range(int(46 * W * H / (1920 * 1080))):
            x, y, r = rnd.uniform(0, W), rnd.uniform(H * 0.03, H * 0.42), H * rnd.uniform(0.006, 0.014)
            d.ellipse([x - r, y - r, x + r, y + r], outline=(235, 250, 252), width=3)
        ty = H * (0.47 if L else 0.44)
        d.rectangle([0, ty, W, H * ground], fill=(252, 252, 250))
        ts = H * (0.065 if L else 0.042)
        k = 0
        while ty + k * ts < H * ground:
            d.line([0, ty + k * ts, W, ty + k * ts], fill=(205, 228, 232), width=3); k += 1
        for xx in range(0, W + 1, int(ts)):
            d.line([xx, ty, xx, H * ground], fill=(205, 228, 232), width=3)
        d.rectangle([0, ty - 10, W, ty + 6], fill=(140, 205, 210))
        # porthole window with morning sun
        wx, wy, wr = W * (0.15 if L else 0.2), H * (0.24 if L else 0.15), H * (0.13 if L else 0.065)
        d.ellipse([wx - wr - 20, wy - wr - 20, wx + wr + 20, wy + wr + 20], fill=(255, 250, 240), outline=OUT, width=5)
        win = grad(int(2 * wr), int(2 * wr), (150, 205, 250), (255, 232, 200))
        wd = ImageDraw.Draw(win)
        s = win.size[0]
        wd.ellipse([s * 0.5, s * 0.18, s * 0.82, s * 0.5], fill=(255, 220, 110))
        wd.ellipse([-s * 0.2, s * 0.72, s * 1.2, s * 1.4], fill=(150, 210, 130))
        wd.ellipse([s * 0.1, s * 0.3, s * 0.42, s * 0.42], fill=(255, 255, 255))
        mask = Image.new("L", win.size, 0)
        ImageDraw.Draw(mask).ellipse([0, 0, s, s], fill=255)
        im.paste(win, (int(wx - wr), int(wy - wr)), mask)
        d = ImageDraw.Draw(im)
        d.line([wx - wr, wy, wx + wr, wy], fill=(255, 250, 240), width=10)
        # towel hooks with a pink and a blue towel
        hx = W * (0.36 if L else 0.08)
        for i, col in enumerate(((255, 170, 195), (140, 195, 245))):
            x = hx + i * W * (0.08 if L else 0.13)
            top = H * (0.36 if L else 0.30)
            d.ellipse([x - 12, top - 12, x + 12, top + 12], fill=(230, 190, 120), outline=OUT, width=4)
            tw, th = W * (0.03 if L else 0.05), H * (0.2 if L else 0.12)
            d.rounded_rectangle([x - tw, top + 6, x + tw, top + th], 16, fill=col, outline=OUT, width=5)
            d.rectangle([x - tw + 6, top + th * 0.72, x + tw - 6, top + th * 0.8], fill=(255, 255, 255))
        # sink vanity (right)
        sx0, sx1 = W * (0.66 if L else 0.5), W * (0.95 if L else 0.98)
        cy0 = H * (ground - (0.30 if L else 0.2))
        # mirror
        mx0, mx1 = sx0 + (sx1 - sx0) * 0.18, sx1 - (sx1 - sx0) * 0.18
        my0, my1 = H * (0.08 if L else 0.2), cy0 - H * (0.1 if L else 0.06)
        d.rounded_rectangle([mx0 - 16, my0 - 16, mx1 + 16, my1 + 16], 60, fill=(255, 205, 150), outline=OUT, width=5)
        d.rounded_rectangle([mx0, my0, mx1, my1], 48, fill=(220, 240, 252))
        d.line([mx0 + (mx1 - mx0) * 0.2, my0 + (my1 - my0) * 0.45, mx0 + (mx1 - mx0) * 0.45, my0 + (my1 - my0) * 0.15], fill=(255, 255, 255), width=12)
        d.line([mx0 + (mx1 - mx0) * 0.3, my0 + (my1 - my0) * 0.55, mx0 + (mx1 - mx0) * 0.5, my0 + (my1 - my0) * 0.3], fill=(255, 255, 255), width=7)
        # cabinet + counter
        d.rounded_rectangle([sx0 + 10, cy0, sx1 - 10, H * ground + 4], 12, fill=(255, 238, 205), outline=OUT, width=5)
        midx = (sx0 + sx1) / 2
        d.line([midx, cy0 + H * 0.05, midx, H * ground - 8], fill=OUT, width=4)
        for x in (midx - W * 0.02, midx + W * 0.02):
            d.ellipse([x - 9, cy0 + H * 0.12 - 9, x + 9, cy0 + H * 0.12 + 9], fill=(150, 205, 210), outline=OUT, width=3)
        d.rounded_rectangle([sx0 - 10, cy0 - H * 0.035, sx1 + 10, cy0 + H * 0.01], 14, fill=(255, 255, 255), outline=OUT, width=5)
        # basin + tap
        d.ellipse([midx - (sx1 - sx0) * 0.22, cy0 - H * 0.05, midx + (sx1 - sx0) * 0.22, cy0 - H * 0.01], fill=(215, 240, 245), outline=OUT, width=4)
        d.rounded_rectangle([midx - 10, cy0 - H * 0.1, midx + 10, cy0 - H * 0.04], 8, fill=(200, 210, 220), outline=OUT, width=4)
        d.rounded_rectangle([midx - 10, cy0 - H * 0.1, midx + W * 0.03, cy0 - H * 0.085], 8, fill=(200, 210, 220), outline=OUT, width=4)
        # toothbrush cup with four brushes (left end of counter)
        ux = sx0 + (sx1 - sx0) * 0.1
        uh, uw = H * (0.07 if L else 0.045), W * (0.022 if L else 0.035)
        ut = cy0 - H * 0.035 - uh
        for j, c in enumerate(((255, 140, 180), (100, 170, 245), (255, 205, 70), (190, 155, 245))):
            bx = ux - uw * 0.6 + j * uw * 0.4
            bt = ut - H * (0.05 if L else 0.032) - (j % 2) * H * 0.012
            d.line([bx, ut + uh * 0.5, bx + (j - 1.5) * 6, bt], fill=c, width=int(H * 0.009))
            d.rounded_rectangle([bx + (j - 1.5) * 6 - 7, bt - H * 0.018, bx + (j - 1.5) * 6 + 7, bt], 4, fill=(255, 255, 255), outline=OUT, width=2)
        d.rounded_rectangle([ux - uw, ut, ux + uw, ut + uh], 10, fill=(255, 215, 90), outline=OUT, width=4)
        # little plant (right end of counter)
        px = sx1 - (sx1 - sx0) * 0.1
        for a in (-0.5, 0, 0.5):
            d.ellipse([px + a * 30 - 14, cy0 - H * 0.1 + abs(a) * 20, px + a * 30 + 14, cy0 - H * 0.05], fill=(120, 195, 120))
        d.rounded_rectangle([px - 20, cy0 - H * 0.065, px + 20, cy0 - H * 0.035], 6, fill=(240, 150, 120), outline=OUT, width=3)
        # floor: lavender/white checks + bath mat
        d.rectangle([0, H * ground, W, H], fill=(250, 248, 255))
        cs = H * (0.05 if L else 0.035)
        for r in range(int((H - H * ground) / cs) + 2):
            for c in range(int(W / cs) + 2):
                if (r + c) % 2 == 0:
                    d.rectangle([c * cs, H * ground + r * cs, (c + 1) * cs, H * ground + (r + 1) * cs], fill=(222, 210, 245))
        d.rectangle([0, H * ground - 8, W, H * ground + 4], fill=(140, 205, 210))
        d.ellipse([W * 0.25, H * (ground + 0.015), W * 0.62, H * (ground + 0.11)], fill=(130, 190, 240), outline=(105, 165, 225), width=6)
        d.ellipse([W * 0.31, H * (ground + 0.035), W * 0.56, H * (ground + 0.09)], outline=(255, 255, 255), width=5)
        # pink step stool in front of the sink
        st0, st1 = midx - W * (0.06 if L else 0.1), midx + W * (0.06 if L else 0.1)
        sty = H * (ground - (0.07 if L else 0.045))
        d.rounded_rectangle([st0, sty, st1, sty + H * 0.025], 10, fill=(255, 160, 190), outline=OUT, width=5)
        for x in (st0 + 18, st1 - 30):
            d.rectangle([x, sty + H * 0.02, x + 12, H * ground + H * 0.01], fill=(235, 130, 165), outline=OUT, width=3)
    elif kind in ("nest_tree", "burrow_bank", "owl_tree", "dusk_pond"):
        # ep020 "Where Do Animals Sleep?": golden-hour / dusk woodland walk.
        land = W > H
        sky = {"nest_tree": ((150, 185, 240), (255, 214, 168)), "burrow_bank": ((178, 168, 230), (255, 200, 170)),
               "owl_tree": ((96, 98, 170), (238, 170, 170)), "dusk_pond": ((210, 150, 200), (255, 190, 140))}[kind]
        im = grad(W, H, *sky)
        d = ImageDraw.Draw(im)
        if kind in ("nest_tree", "dusk_pond"):  # low warm sun
            sx, sy, sr = W * (0.8 if land else 0.75), H * (ground - 0.2 if land else ground - 0.22), min(W, H) * 0.07
            glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse([sx - sr * 3, sy - sr * 3, sx + sr * 3, sy + sr * 3], fill=(255, 230, 170, 120))
            im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
            d = ImageDraw.Draw(im)
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 196, 100))
        if kind == "owl_tree":  # rising moon + first stars
            mx, my, mr = W * (0.8 if land else 0.78), H * (0.16 if land else 0.13), min(W, H) * 0.075
            glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse([mx - mr * 2.4, my - mr * 2.4, mx + mr * 2.4, my + mr * 2.4], fill=(255, 250, 210, 90))
            im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30)))
            d = ImageDraw.Draw(im)
            d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(255, 246, 200))
            d.ellipse([mx - mr * 0.45, my - mr * 0.2, mx - mr * 0.15, my + mr * 0.1], fill=(245, 232, 180))
            for _ in range(22):
                stars.append((rnd.uniform(0, W), rnd.uniform(0, H * 0.4), rnd.uniform(1.8, 3.8), rnd.uniform(0, 6.28)))
        if kind == "burrow_bank":
            for cx, cy in ((0.62, 0.1), (0.15, 0.16)):
                cloud(d, W * cx, H * cy, min(W, H) / 1200, (255, 236, 236))
        dusk = kind == "owl_tree"
        hills(d, W, H, ground - 0.12, 0.06, (150, 160, 150) if dusk else (205, 190, 140), 31)
        hills(d, W, H, ground - 0.03, 0.03, (90, 130, 105) if dusk else (150, 195, 110), 32)
        d.rectangle([0, H * ground, W, H], fill=(80, 128, 96) if dusk else (135, 190, 100))
        TRUNK, BARK = (135, 92, 66), (110, 74, 54)
        if kind == "nest_tree":
            tx, tw = W * (0.17 if land else 0.13), W * (0.075 if land else 0.11)
            d.polygon([(tx - tw, H * ground), (tx - tw * 0.7, H * 0.1), (tx + tw * 0.7, H * 0.1), (tx + tw, H * ground)], fill=TRUNK)
            by, bx1 = H * (0.50 if land else 0.40), W * (0.63 if land else 0.80)
            bt = H * (0.03 if land else 0.022)
            d.polygon([(tx, by - bt * 1.6), (bx1, by - bt * 0.5), (bx1 + bt, by), (bx1, by + bt * 0.4), (tx, by + bt * 1.6)], fill=TRUNK)
            for k in range(6):
                d.line([tx - tw * 0.4 + k * tw * 0.15, H * (ground - 0.05), tx - tw * 0.35 + k * tw * 0.14, H * 0.2], fill=BARK, width=4)
            for i, (dx, dy, r) in enumerate(((0.0, 0.10, 0.17), (0.13, 0.06, 0.12), (-0.1, 0.18, 0.12), (0.22, 0.16, 0.10), (0.05, 0.24, 0.11))):
                rr = r * (W if land else W * 1.4)
                cx, cy = tx + dx * W, H * dy * (1 if land else 0.75)
                d.ellipse([cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8], fill=[(245, 150, 70), (255, 196, 80), (235, 110, 70), (250, 170, 60), (255, 210, 110)][i])
            for k in range(3):  # small leaves on the branch
                _leaf(d, tx + (bx1 - tx) * (0.35 + k * 0.25), by - bt * 1.8, H * 0.03, ["orange", "red", "yellow"][k], 0.6 + k)
        if kind == "burrow_bank":
            # big grassy bank with a burrow door; the bunny sits at x=0.42 (landscape) / 0.40 (vertical)
            hx = W * (0.42 if land else 0.40)
            d.ellipse([hx - W * (0.42 if land else 0.6), H * (ground - 0.26), hx + W * (0.42 if land else 0.6), H * (ground + 0.2)], fill=(120, 182, 98))
            hr, hh = W * (0.085 if land else 0.15), H * (0.10 if land else 0.075)
            hy = H * (ground - 0.02)
            d.ellipse([hx - hr - 14, hy - hh - 14, hx + hr + 14, hy + hh + 14], fill=(150, 108, 78))
            d.ellipse([hx - hr, hy - hh, hx + hr, hy + hh], fill=(70, 46, 40))
            d.ellipse([hx - hr * 0.7, hy - hh * 0.6, hx + hr * 0.7, hy + hh], fill=(52, 34, 32))
            for k in (-1, 1):  # roots arching over the door
                d.arc([hx - hr * 1.5 + k * hr * 0.3, hy - hh * 1.9, hx + hr * 1.5 + k * hr * 0.3, hy + hh * 0.6], 200, 340, fill=(130, 90, 62), width=12)
            for (mx, c) in ((0.12, (240, 100, 100)), (0.8, (255, 170, 80))):  # little mushrooms
                x0, y0, s0 = W * mx, H * (ground + 0.03), min(W, H) * 0.03
                d.rectangle([x0 - s0 * 0.35, y0 - s0 * 1.4, x0 + s0 * 0.35, y0], fill=(250, 240, 225))
                d.chord([x0 - s0 * 1.2, y0 - s0 * 2.6, x0 + s0 * 1.2, y0 - s0 * 0.6], 180, 360, fill=c)
                for dx in (-0.5, 0.4):
                    d.ellipse([x0 + s0 * dx - 6, y0 - s0 * 2.0 - 6, x0 + s0 * dx + 6, y0 - s0 * 2.0 + 6], fill=(255, 255, 255))
            flowers(d, W, H, H * (ground + 0.02), 30 if land else 22, 33)
            autumn_tree(d, W, H, W * (0.9 if land else 0.88), ground - 0.04, 0.85 if land else 0.6, sw=None if land else 1.5)
        if kind == "owl_tree":
            # thick trunk with Ollie's round home hole. Ollie: x=0.32 y=0.47 scale 0.55 + hole_rim x=0.32 y=0.505
            # (landscape); vertical: x=0.35, Ollie y=0.405 scale 0.45, hole_rim y=0.44 scale 0.6
            tx, tw = W * (0.32 if land else 0.35), W * (0.12 if land else 0.2)
            d.polygon([(tx - tw * 1.25, H * ground), (tx - tw, 0), (tx + tw, 0), (tx + tw * 1.25, H * ground)], fill=(120, 84, 66))
            for k in range(7):
                x0 = tx - tw * 0.85 + k * tw * 0.28
                d.line([x0, H * 0.02, x0 + tw * 0.05, H * (ground - 0.02)], fill=(98, 68, 54), width=5)
            hx, hy = tx, H * (0.40 if land else 0.37)
            hr, hh = (W * 0.06, H * 0.09) if land else (W * 0.097, H * 0.055)
            d.ellipse([hx - hr - 16, hy - hh - 16, hx + hr + 16, hy + hh + 16], fill=(95, 62, 46))
            d.ellipse([hx - hr, hy - hh, hx + hr, hy + hh], fill=(48, 32, 34))
            for i, (dx, r) in enumerate(((-0.12, 0.13), (0.1, 0.12), (0.0, 0.10))):  # leafy canopy at the top
                rr = r * (W if land else W * 1.6)
                d.ellipse([tx + dx * W - rr, -rr * 0.6, tx + dx * W + rr, rr * 0.9], fill=[(200, 110, 70), (220, 150, 70), (180, 95, 70)][i])
            for i in range(14):  # gentle fireflies
                stars.append((rnd.uniform(W * 0.5, W), rnd.uniform(H * 0.55, H * (ground - 0.02)), rnd.uniform(3, 5), rnd.uniform(0, 6.28)))
        if kind == "dusk_pond":
            # pond at sunset, reeds and lily pads; Dotty stands at the pond's edge x=0.56 (land) / 0.6 (vertical)
            px0, px1 = (W * 0.5, W * 1.15) if land else (W * 0.3, W * 1.3)
            py0, py1 = H * (ground - 0.06), H * (ground + 0.13)
            d.ellipse([px0 - 12, py0 - 10, px1 + 12, py1 + 12], fill=(170, 150, 110))
            d.ellipse([px0, py0, px1, py1], fill=(130, 170, 220))
            for k in range(4):  # sunset shimmer
                yy = py0 + (py1 - py0) * (0.25 + k * 0.15)
                d.line([px0 + W * 0.12, yy, px0 + W * (0.3 - k * 0.03), yy], fill=(255, 210, 170), width=5)
            for (lx, ly) in ((0.78, 0.04), (0.92, 0.09), (0.66, 0.1)):
                cx, cy, rr = W * lx if land else W * (lx * 1.05), H * (ground + ly), min(W, H) * 0.045
                d.pieslice([cx - rr, cy - rr * 0.5, cx + rr, cy + rr * 0.5], 30, 350, fill=(110, 185, 105))
            E(d, W * (0.83 if land else 0.85), H * (ground + 0.035), 14, 14, (255, 190, 210, 255), w=0)
            for k in range(9):  # reeds
                rx = W * (0.47 + k * 0.012) if land else W * (0.22 + k * 0.022)
                top = H * (ground - 0.16 - (k % 3) * 0.03)
                d.line([rx, H * (ground + 0.02), rx + (k % 2) * 6, top], fill=(110, 150, 80), width=6)
                if k % 2 == 0:
                    d.rounded_rectangle([rx - 9, top - 4, rx + 9, top + H * 0.045], 9, fill=(150, 100, 70))
            autumn_tree(d, W, H, W * (0.1 if land else 0.12), ground - 0.04, 0.8 if land else 0.55, sw=None if land else 1.5)
            flowers(d, W, H, H * (ground + 0.03), 16, 34)
    elif kind == "bath_time":
        # Honey's cosy evening bath-time corner (ep021): lilac wall with soft bubble wallpaper and a star
        # bunting, mint tiles below, big arched window with a pink-purple sunset, a wall shelf with plain
        # shampoo bottles and a sponge, a towel rail with a fluffy yellow towel, wooden floor + round pink mat.
        # The bathtub is the "tub" prop (list it AFTER the friend in the bath): landscape x=0.42 y=0.92
        # scale 1.0 (Pip inside at x=0.42 y=0.80), vertical x=0.5 y=0.80 scale 0.85 (Pip x=0.5 y=0.70).
        L = W > H
        im = grad(W, H, (226, 205, 245), (240, 222, 248))
        d = ImageDraw.Draw(im)
        for i in range(int(40 * W * H / (1920 * 1080))):
            x, y, r = rnd.uniform(0, W), rnd.uniform(H * 0.04, H * 0.45), H * rnd.uniform(0.008, 0.016)
            d.ellipse([x - r, y - r, x + r, y + r], outline=(250, 240, 255), width=3)
        ty = H * (0.5 if L else 0.46)
        d.rectangle([0, ty, W, H * ground], fill=(190, 235, 215))
        ts = H * (0.06 if L else 0.04)
        k = 0
        while ty + k * ts < H * ground:
            d.line([0, ty + k * ts, W, ty + k * ts], fill=(160, 215, 195), width=3); k += 1
        for xx in range(0, W + 1, int(ts)):
            d.line([xx, ty, xx, H * ground], fill=(160, 215, 195), width=3)
        d.rectangle([0, ty - 10, W, ty + 6], fill=(150, 200, 185))
        # arched sunset window (centre-left, above the tub)
        wx, wy = W * (0.42 if L else 0.5), H * (0.24 if L else 0.2)
        ww, wh = W * (0.12 if L else 0.2), H * (0.16 if L else 0.1)
        d.rounded_rectangle([wx - ww - 18, wy - wh - 18, wx + ww + 18, wy + wh + 18], int(ww * 0.6), fill=(255, 250, 240), outline=OUT, width=5)
        win = grad(int(2 * ww), int(2 * wh), (150, 120, 200), (255, 180, 170))
        wd = ImageDraw.Draw(win)
        sw, sh = win.size
        wd.ellipse([sw * 0.55, sh * 0.5, sw * 0.85, sh * 0.5 + sw * 0.3], fill=(255, 215, 130))
        wd.ellipse([-sw * 0.2, sh * 0.78, sw * 1.2, sh * 1.5], fill=(140, 120, 170))
        for (cx, cy) in ((0.2, 0.25), (0.75, 0.18)):
            cloud(wd, sw * cx, sh * cy, sh / 500, (255, 225, 235))
        mask = Image.new("L", win.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw, sh], int(ww * 0.55), fill=255)
        im.paste(win, (int(wx - ww), int(wy - wh)), mask)
        d = ImageDraw.Draw(im)
        d.line([wx, wy - wh, wx, wy + wh], fill=(255, 250, 240), width=10)
        d.line([wx - ww, wy + wh * 0.1, wx + ww, wy + wh * 0.1], fill=(255, 250, 240), width=10)
        # star bunting across the top
        for i in range(9):
            sx = W * (0.04 + i * 0.12)
            d.polygon(star_pts(sx, H * 0.06, H * (0.025 if L else 0.016)), fill=[(255, 200, 90), (255, 160, 190), (140, 200, 245)][i % 3])
        d.line([0, H * 0.045, W, H * 0.045], fill=(200, 160, 200), width=3)
        # wall shelf with plain bottles + a sponge (right)
        shx0, shx1, shy = W * (0.72 if L else 0.6), W * (0.94 if L else 0.96), H * (0.33 if L else 0.36)
        d.rounded_rectangle([shx0, shy, shx1, shy + H * 0.018], 6, fill=(220, 170, 120), outline=OUT, width=4)
        bw = (shx1 - shx0) / 6
        for j, c in enumerate(((255, 170, 200), (140, 200, 245), (190, 230, 150))):
            bx = shx0 + bw * (0.6 + j * 1.25)
            bh = H * (0.08 if L else 0.05) * (1 - 0.15 * (j % 2))
            d.rounded_rectangle([bx - bw * 0.42, shy - bh, bx + bw * 0.42, shy], 14, fill=c, outline=OUT, width=4)
            d.rounded_rectangle([bx - bw * 0.18, shy - bh - H * 0.02, bx + bw * 0.18, shy - bh + 4], 5, fill=(255, 255, 255), outline=OUT, width=3)
        sx = shx0 + bw * 4.8
        d.rounded_rectangle([sx - bw * 0.7, shy - H * 0.04, sx + bw * 0.7, shy], 14, fill=(255, 220, 90), outline=OUT, width=4)
        for q in range(4):
            E(d, sx - bw * 0.4 + q * bw * 0.27, shy - H * 0.022, 5, 5, (235, 185, 60, 255), w=0)
        # towel rail with a fluffy yellow towel (far left)
        rx = W * (0.1 if L else 0.13)
        ry = H * (0.4 if L else 0.36)
        d.line([rx - W * 0.06, ry, rx + W * 0.06, ry], fill=(200, 205, 215), width=10)
        d.rounded_rectangle([rx - W * (0.045 if L else 0.08), ry - 6, rx + W * (0.045 if L else 0.08), ry + H * (0.22 if L else 0.14)], 18,
                            fill=(255, 225, 120), outline=OUT, width=5)
        d.rectangle([rx - W * (0.04 if L else 0.07), ry + H * (0.16 if L else 0.1), rx + W * (0.04 if L else 0.07), ry + H * (0.18 if L else 0.112)], fill=(255, 255, 255))
        # wooden floor + round pink bath mat
        d.rectangle([0, H * ground, W, H], fill=(225, 185, 145))
        for k in range(1, 6):
            yy = H * ground + k * (H - H * ground) / 5
            d.line([0, yy, W, yy], fill=(205, 165, 125), width=3)
        d.rectangle([0, H * ground - 8, W, H * ground + 4], fill=(150, 200, 185))
        mx = W * (0.8 if L else 0.82)
        d.ellipse([mx - W * 0.1, H * (ground + 0.02), mx + W * 0.1, H * (ground + 0.1)], fill=(255, 175, 200), outline=(240, 145, 175), width=6)
    elif kind in ("sleepover_room", "sleepover_dark"):
        # Honey's sleepover bedroom (ep022): periwinkle wall with little clouds and moons, a big arched
        # night window right (Moon fits at x=0.72 y=0.47 scale 0.55 landscape / x=0.5 y=0.33 scale 0.45 vertical),
        # star bunting, bookshelf far left, a warm floor lamp, a low round bedside table (night light ON it
        # at x=0.5 y=0.735 landscape / x=0.82 y=0.66 vertical), a soft rug, and an empty wall area for shadows
        # (x≈0.3 landscape / 0.3 vertical). sleepover_dark = the same room with the lamp off: soft moonlit
        # blue, a gentle moonbeam from the window (cosy, never scary).
        land = W > H
        dark = kind == "sleepover_dark"
        im = grad(W, H, (176, 186, 236), (204, 200, 240))
        d = ImageDraw.Draw(im)
        for i in range(int(26 * W * H / (1920 * 1080))):
            x, y = rnd.uniform(0, W), rnd.uniform(H * 0.1, H * (ground - 0.08))
            if rnd.random() < 0.5:
                cloud(d, x, y, H / 2600, (214, 220, 248))
            else:
                r = H * 0.014
                d.ellipse([x - r, y - r, x + r, y + r], fill=(236, 230, 200))
                d.ellipse([x - r * 0.4, y - r * 1.1, x + r * 1.4, y + r * 0.6], fill=(194, 196, 240))
        d.rectangle([0, H * ground, W, H], fill=(196, 150, 120))
        for k in range(1, 6):
            y = H * ground + (H - H * ground) * k / 6
            d.line([0, y, W, y], fill=(176, 132, 104), width=3)
        d.rectangle([0, H * ground - 10, W, H * ground + 6], fill=(246, 240, 232))
        # arched window
        wx = W * (0.72 if land else 0.5)
        wt, wb = H * (0.13 if land else 0.12), H * (0.58 if land else 0.40)
        ww = W * (0.12 if land else 0.27)
        fr = (255, 250, 240)
        d.rounded_rectangle([wx - ww - 20, wt - 20, wx + ww + 20, wb + 20], int(ww + 20), fill=fr)
        win = grad(int(2 * ww), int(wb - wt), (30, 34, 92), (104, 82, 158))
        mask = Image.new("L", win.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, win.size[0] - 1, win.size[1] - 1], int(ww), fill=255)
        hills(ImageDraw.Draw(win), win.size[0], win.size[1], 0.97, 0.05, (60, 92, 125), 2)
        im.paste(win, (int(wx - ww), int(wt)), mask)
        d = ImageDraw.Draw(im)
        for _ in range(22):
            stars.append((rnd.uniform(wx - ww * 0.8, wx + ww * 0.8), rnd.uniform(wt + ww * 0.4, wb - (wb - wt) * 0.08), rnd.uniform(1.5, 3.8), rnd.uniform(0, 6.28)))
        d.line([wx, wt + ww * 0.15, wx, wb], fill=fr, width=10)
        d.line([wx - ww, (wt + wb) / 2 + H * 0.04, wx + ww, (wt + wb) / 2 + H * 0.04], fill=fr, width=10)
        d.rectangle([wx - ww - 40, wb + 12, wx + ww + 40, wb + 38], fill=fr)
        for sdir in (-1, 1):  # soft lilac curtains with tie-backs
            cx = wx + sdir * (ww + 34)
            d.polygon([(cx - 40, wt - 36), (cx + 40, wt - 36), (cx + sdir * 26 + 30, wb + 56), (cx + sdir * 26 - 30, wb + 56)], fill=(214, 170, 230))
            d.ellipse([cx + sdir * 14 - 18, (wt + wb) / 2 - 18, cx + sdir * 14 + 18, (wt + wb) / 2 + 18], fill=(255, 210, 120), outline=OUT, width=3)
        d.rectangle([wx - ww - 110, wt - 50, wx + ww + 110, wt - 34], fill=(200, 150, 120))
        # star bunting across the top
        for i in range(9):
            sx = W * (0.04 + i * 0.12)
            sy = H * 0.05 + math.sin(i * 1.3) * H * 0.006
            d.polygon(star_pts(sx, sy + H * 0.02, H * 0.018), fill=[(255, 215, 110), (255, 175, 200), (160, 210, 250)][i % 3])
        d.line([0, H * 0.05, W, H * 0.05], fill=(200, 160, 130), width=3)
        # bookshelf far left
        bx = W * (0.05 if land else 0.08)
        bw, bt = W * (0.045 if land else 0.07), H * (ground - (0.36 if land else 0.2))
        d.rectangle([bx - bw, bt, bx + bw, H * ground], fill=(180, 125, 90), outline=OUT, width=4)
        nsh = 3
        for k in range(nsh):
            y0 = bt + (H * ground - bt) * k / nsh + 8
            y1 = bt + (H * ground - bt) * (k + 1) / nsh - 8
            x = bx - bw + 10
            for j, col in enumerate(((255, 150, 150), (130, 190, 240), (255, 215, 110), (150, 210, 150), (200, 170, 240))):
                bwid = bw * 0.32
                if x + bwid > bx + bw - 8:
                    break
                d.rectangle([x, y0 + (j % 2) * 8, x + bwid, y1], fill=col, outline=OUT, width=2)
                x += bwid + 4
            d.line([bx - bw, y1 + 6, bx + bw, y1 + 6], fill=(150, 100, 70), width=6)
        # floor lamp (left of centre)
        lx = W * (0.17 if land else 0.2)
        ltop = H * (ground - (0.42 if land else 0.24))
        lr = H * (0.06 if land else 0.035)
        if not dark:
            glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse([lx - H * 0.22, ltop - H * 0.16, lx + H * 0.22, ltop + H * 0.24], fill=(255, 225, 150, 90))
            im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(55)))
            d = ImageDraw.Draw(im)
        d.line([lx, ltop + lr, lx, H * ground - 6], fill=(150, 100, 70), width=10)
        d.ellipse([lx - lr * 0.9, H * ground - 16, lx + lr * 0.9, H * ground + 6], fill=(150, 100, 70))
        shade = (255, 236, 170) if not dark else (220, 200, 210)
        d.polygon([(lx - lr * 0.6, ltop - lr * 0.4), (lx + lr * 0.6, ltop - lr * 0.4), (lx + lr * 1.1, ltop + lr), (lx - lr * 1.1, ltop + lr)], fill=shade, outline=OUT)
        # low round bedside table (right of centre landscape / right vertical)
        tx = W * (0.5 if land else 0.82)
        tt = H * (ground - (0.12 if land else 0.08))
        tr = W * (0.06 if land else 0.11)
        d.rounded_rectangle([tx - tr * 0.18, tt, tx + tr * 0.18, H * ground], 8, fill=(205, 150, 100), outline=OUT, width=4)
        d.ellipse([tx - tr * 0.6, H * ground - 14, tx + tr * 0.6, H * ground + 8], fill=(205, 150, 100), outline=OUT, width=4)
        d.ellipse([tx - tr, tt - H * 0.014, tx + tr, tt + H * 0.014], fill=(225, 172, 112), outline=OUT, width=5)
        # soft rug
        d.ellipse([W * 0.12, H * (ground + 0.01), W * 0.88, H * (ground + (0.12 if land else 0.09))], fill=(255, 220, 232), outline=(240, 196, 210), width=6)
        if dark:
            # cosy moonlit blue: tint everything except the window, add a soft moonbeam
            arr = np.asarray(im).astype(np.float32)
            tint = np.array([0.52, 0.54, 0.80, 1.0])
            lift = np.array([30, 30, 52, 0])
            out = arr * tint + lift
            wm = np.zeros((H, W), np.float32)
            mm = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mm).rounded_rectangle([wx - ww, wt, wx + ww, wb], int(ww), fill=255)
            wm = np.asarray(mm).astype(np.float32)[..., None] / 255.0
            out = out * (1 - wm) + arr * wm
            im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
            beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(beam).polygon([(wx - ww * 0.8, wb), (wx + ww * 0.8, wb), (wx + ww * 1.6, H * (ground + 0.1)), (wx - ww * 1.9, H * (ground + 0.1))], fill=(220, 225, 255, 55))
            im.alpha_composite(beam.filter(ImageFilter.GaussianBlur(30)))
    elif kind == "frosty_garden":
        # ep023: Honey's garden on the first chilly morning: pale winter sky with a soft low sun, frosty
        # white-tipped hills, Honey's cottage (left) with a warm window and chimney smoke, a white picket
        # fence, a nearly bare tree (right) with a few last orange leaves, frost sparkles on the grass and a
        # stepping-stone path. Gentle and cosy (no snow yet). Works with "leaves": true.
        L = W > H
        im = grad(W, H, (172, 210, 242), (252, 240, 228))
        d = ImageDraw.Draw(im)
        sx, sy, sr = W * (0.6 if L else 0.66), H * (0.13 if L else 0.1), min(W, H) * 0.06
        halo = Image.new("RGBA", (W, H), (255, 245, 210, 0))
        ImageDraw.Draw(halo).ellipse([sx - sr * 2.6, sy - sr * 2.6, sx + sr * 2.6, sy + sr * 2.6], fill=(255, 245, 210, 120))
        im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(40)))
        d = ImageDraw.Draw(im)
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 236, 170))
        for cx, cy in ((0.08, 0.08), (0.78, 0.2), (0.4, 0.05)):
            cloud(d, W * cx, H * cy, min(W, H) / 1300, (250, 252, 255))
        hills(d, W, H, ground - 0.165, 0.07, (240, 246, 252), 31)
        hills(d, W, H, ground - 0.15, 0.07, (178, 205, 180), 31)
        hills(d, W, H, ground - 0.055, 0.035, (236, 244, 248), 33)
        hills(d, W, H, ground - 0.045, 0.035, (160, 200, 150), 33)
        # cottage (left)
        cx0, cx1 = (W * 0.015, W * 0.25) if L else (W * -0.04, W * 0.36)
        top = H * (ground - (0.36 if L else 0.21))
        cw = cx1 - cx0
        d.rectangle([cx0 + cw * 0.62, top - H * (0.17 if L else 0.1), cx0 + cw * 0.76, top], fill=(190, 120, 100), outline=OUT, width=5)
        for k, (dx, dy, r) in enumerate(((0.69, 0.21, 0.025), (0.74, 0.25, 0.032), (0.82, 0.29, 0.04))):
            rr = H * r * (1 if L else 0.65)
            yy = top - H * (dy if L else dy * 0.62)
            d.ellipse([cx0 + cw * dx - rr, yy - rr, cx0 + cw * dx + rr, yy + rr], fill=(240, 240, 248))
        d.polygon([(cx0 - cw * 0.08, top + H * 0.01), (cx0 + cw * 0.5, top - H * (0.13 if L else 0.08)), (cx1 + cw * 0.08, top + H * 0.01)],
                  fill=(205, 105, 95), outline=OUT, width=6)
        d.line([(cx0 - cw * 0.06, top + H * 0.004), (cx0 + cw * 0.5, top - H * (0.123 if L else 0.074)), (cx1 + cw * 0.06, top + H * 0.004)], fill=(255, 255, 255), width=8)
        d.rectangle([cx0, top, cx1, H * ground], fill=(255, 238, 212), outline=OUT, width=6)
        dx0, dx1 = cx0 + cw * 0.56, cx0 + cw * 0.86
        d.rounded_rectangle([dx0, H * ground - (H * 0.2 if L else H * 0.12), dx1, H * ground], 30, fill=(110, 160, 220), outline=OUT, width=5)
        d.ellipse([dx1 - cw * 0.08, H * ground - H * (0.1 if L else 0.06), dx1 - cw * 0.04, H * ground - H * (0.1 if L else 0.06) + cw * 0.04], fill=(255, 215, 90))
        wx0, wx1 = cx0 + cw * 0.12, cx0 + cw * 0.44
        wy0 = top + H * (0.06 if L else 0.035)
        wy1 = wy0 + (wx1 - wx0) * 0.9
        g = Image.new("RGBA", (W, H), (255, 220, 130, 0))
        ImageDraw.Draw(g).ellipse([wx0 - cw * 0.15, wy0 - cw * 0.15, wx1 + cw * 0.15, wy1 + cw * 0.15], fill=(255, 220, 130, 80))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(25)))
        d = ImageDraw.Draw(im)
        d.rectangle([wx0, wy0, wx1, wy1], fill=(255, 222, 140), outline=OUT, width=5)
        d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=OUT, width=4)
        d.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], fill=OUT, width=4)
        for k in range(6):  # frost in the window corners
            d.ellipse([wx0 + 4 + k * 6, wy1 - 16 - k * 3, wx0 + 16 + k * 6, wy1 - 4 - k * 3], fill=(255, 255, 255))
        # white picket fence
        fy0, fy1 = H * (ground - (0.12 if L else 0.075)), H * (ground - 0.005)
        fx0 = cx1 + W * 0.01
        fx1 = W * (0.84 if L else 0.8)
        d.rectangle([fx0, fy0 + (fy1 - fy0) * 0.3, fx1, fy0 + (fy1 - fy0) * 0.42], fill=(250, 250, 255), outline=OUT, width=3)
        d.rectangle([fx0, fy0 + (fy1 - fy0) * 0.66, fx1, fy0 + (fy1 - fy0) * 0.78], fill=(250, 250, 255), outline=OUT, width=3)
        step = W * (0.035 if L else 0.06)
        x = fx0
        while x < fx1:
            pw = step * 0.5
            d.polygon([(x, fy1), (x, fy0 + pw * 0.5), (x + pw / 2, fy0), (x + pw, fy0 + pw * 0.5), (x + pw, fy1)], fill=(255, 255, 255), outline=OUT, width=3)
            x += step
        # nearly bare tree (right) with a few last leaves
        tx = W * (0.9 if L else 0.86)
        tb = H * ground
        tt = H * (ground - (0.62 if L else 0.4))
        tw = W * (0.022 if L else 0.04)
        d.polygon([(tx - tw, tb), (tx - tw * 0.6, tt + H * 0.1), (tx + tw * 0.6, tt + H * 0.1), (tx + tw, tb)], fill=(140, 95, 75), outline=OUT)
        for (ax, ay, bx2, by2) in ((0, 0.15, -0.09, 0.0), (0, 0.22, 0.07, 0.08), (0, 0.12, 0.02, -0.02), (-0.05, 0.07, -0.12, 0.02), (0.04, 0.14, 0.1, 0.1)):
            x1, y1 = tx + ax * W * (1 if L else 1.6), tt + H * ay
            x2, y2 = tx + bx2 * W * (1 if L else 1.6), tt + H * by2
            d.line([(tx, y1 + H * 0.06), (x2, y2)], fill=(140, 95, 75), width=int(tw * 0.5))
            d.line([(x2 - 6, y2 + 2), (x2 + 18, y2 - 16)], fill=(255, 255, 255), width=5)
            _leaf(d, x2, y2 + H * 0.012, H * 0.03, ["orange", "red", "yellow"][int(abs(bx2) * 100) % 3], 0.6, ol=True)
        # frosty bushes
        for (bx, sc) in (((0.33 if L else 0.4), 1.0), ((0.72 if L else 0.66), 0.8)):
            bxx, byy = W * bx, H * (ground - 0.005)
            r = H * 0.045 * sc * (1 if L else 0.7)
            for (ox, oy, rr) in ((-1.1, 0, 0.8), (0, -0.4, 1.0), (1.1, 0, 0.8)):
                d.ellipse([bxx + ox * r - rr * r, byy + oy * r - rr * r, bxx + ox * r + rr * r, byy + oy * r + rr * r], fill=(120, 175, 130))
            for (ox, oy) in ((-1.3, -0.6), (-0.3, -1.25), (0.5, -1.2), (1.3, -0.6)):
                d.ellipse([bxx + ox * r - r * 0.35, byy + oy * r - r * 0.18, bxx + ox * r + r * 0.35, byy + oy * r + r * 0.18], fill=(250, 252, 255))
        # grass with frost sparkles + stepping stones
        d.rectangle([0, H * ground, W, H], fill=(165, 208, 158))
        for k in range(5):
            yy = H * (ground + 0.02 + k * (1 - ground) / 5.2)
            xx = W * (0.5 + 0.08 * math.sin(k * 1.3))
            rx = W * (0.05 + k * 0.012) * (1 if L else 1.6)
            d.ellipse([xx - rx, yy - H * 0.012, xx + rx, yy + H * 0.016 + k * 3], fill=(215, 215, 225), outline=(180, 180, 195), width=3)
            d.ellipse([xx - rx * 0.7, yy - H * 0.01, xx + rx * 0.2, yy], fill=(250, 252, 255))
        for i in range(int(160 * W * H / (1920 * 1080))):
            x, y = rnd.uniform(0, W), rnd.uniform(H * ground, H)
            r = rnd.uniform(2, 5)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 253, 255))
            if i % 9 == 0:
                d.line([(x - 12, y), (x + 12, y)], fill=(255, 255, 255), width=3)
                d.line([(x, y - 12), (x, y + 12)], fill=(255, 255, 255), width=3)
    elif kind == "cosy_hall":
        # ep023: Honey's cosy front hall: warm peach wall with a heart garland, a coat rail with Mama's big
        # purple hat, a green scarf and a lilac coat, a wooden bench (left), a front door (right) with a round
        # frosty window, wooden floor and a soft blue striped runner rug front-centre.
        L = W > H
        im = grad(W, H, (255, 224, 202), (255, 236, 218))
        d = ImageDraw.Draw(im)
        for i in range(int(40 * W * H / (1920 * 1080))):
            x, y = rnd.uniform(0, W), rnd.uniform(H * 0.03, H * (ground - 0.25))
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 205, 185))
        wy = H * (ground - (0.22 if L else 0.13))
        d.rectangle([0, wy, W, H * ground], fill=(240, 196, 168))
        for xx in range(0, W, int(W * (0.06 if L else 0.1))):
            d.rounded_rectangle([xx + 14, wy + 18, xx + W * (0.06 if L else 0.1) - 14, H * ground - 18], 10, outline=(225, 175, 145), width=4)
        d.rectangle([0, wy - 8, W, wy + 6], fill=(205, 150, 115))
        # heart garland
        gy = H * (0.07 if L else 0.1)
        d.line([(0, gy), (W, gy)], fill=(200, 150, 120), width=3)
        for i in range(9):
            hx = W * (0.05 + i * 0.112)
            hy = gy + H * 0.012 + (i % 2) * H * 0.008
            hs = H * (0.016 if L else 0.011)
            col = [(255, 130, 160), (255, 200, 90), (130, 190, 245)][i % 3]
            d.polygon([(hx - hs, hy), (hx, hy + hs * 1.3), (hx + hs, hy)], fill=col)
            d.ellipse([hx - hs, hy - hs * 0.6, hx, hy + hs * 0.35], fill=col)
            d.ellipse([hx, hy - hs * 0.6, hx + hs, hy + hs * 0.35], fill=col)
        # front door (right)
        dx0, dx1 = (W * 0.8, W * 0.97) if L else (W * 0.76, W * 1.02)
        dy0 = H * (0.2 if L else 0.4)
        d.rounded_rectangle([dx0 - 16, dy0 - 16, dx1 + 16, H * ground + 4], 30, fill=(205, 150, 115), outline=OUT, width=5)
        d.rounded_rectangle([dx0, dy0, dx1, H * ground], 24, fill=(120, 175, 225), outline=OUT, width=5)
        cxw, cyw, rw = (dx0 + dx1) / 2, dy0 + (dx1 - dx0) * 0.42, (dx1 - dx0) * 0.3
        win = grad(int(2 * rw), int(2 * rw), (180, 215, 245), (245, 248, 255))
        mask = Image.new("L", win.size, 0)
        ImageDraw.Draw(mask).ellipse([0, 0, win.size[0], win.size[1]], fill=255)
        im.paste(win, (int(cxw - rw), int(cyw - rw)), mask)
        d = ImageDraw.Draw(im)
        d.ellipse([cxw - rw, cyw - rw, cxw + rw, cyw + rw], outline=OUT, width=6)
        for (ox, oy) in ((-0.5, 0.5), (0.4, 0.55), (-0.1, 0.7), (0.6, -0.1)):
            d.ellipse([cxw + ox * rw - 8, cyw + oy * rw - 8, cxw + ox * rw + 8, cyw + oy * rw + 8], fill=(255, 255, 255))
        d.ellipse([dx0 + (dx1 - dx0) * 0.12 - 12, H * (ground - 0.18 if L else ground - 0.1) - 12, dx0 + (dx1 - dx0) * 0.12 + 12, H * (ground - 0.18 if L else ground - 0.1) + 12], fill=(255, 215, 90), outline=OUT, width=3)
        # coat rail with pegs
        rx0, rx1 = (W * 0.3, W * 0.7) if L else (W * 0.08, W * 0.68)
        ry = H * (0.27 if L else 0.21)
        d.rounded_rectangle([rx0, ry - H * 0.018, rx1, ry + H * 0.018], 10, fill=(205, 150, 115), outline=OUT, width=4)
        pegs = [rx0 + (rx1 - rx0) * f for f in (0.15, 0.5, 0.85)]
        for px in pegs:
            d.ellipse([px - 12, ry - 12, px + 12, ry + 12], fill=(255, 215, 120), outline=OUT, width=3)
        u = H * (1 if L else 0.62)
        # Mama's big purple hat on peg 1
        px = pegs[0]
        d.chord([px - u * 0.07, ry - u * 0.02, px + u * 0.07, ry + u * 0.16], 180, 360, fill=(170, 120, 215), outline=OUT, width=5)
        d.rounded_rectangle([px - u * 0.09, ry + u * 0.05, px + u * 0.09, ry + u * 0.08], 12, fill=(200, 160, 240), outline=OUT, width=5)
        d.ellipse([px - u * 0.016, ry - u * 0.05, px + u * 0.016, ry - u * 0.018], fill=(255, 255, 255), outline=OUT, width=3)
        # green scarf on peg 2
        px = pegs[1]
        for sgn in (-1, 1):
            d.rounded_rectangle([px + sgn * u * 0.03 - u * 0.022, ry, px + sgn * u * 0.03 + u * 0.022, ry + u * (0.19 if sgn < 0 else 0.15)], 10, fill=(110, 195, 125), outline=OUT, width=4)
            for k in (0.06, 0.11):
                d.rectangle([px + sgn * u * 0.03 - u * 0.02, ry + u * k, px + sgn * u * 0.03 + u * 0.02, ry + u * (k + 0.015)], fill=(255, 255, 255))
        d.chord([px - u * 0.055, ry - u * 0.03, px + u * 0.055, ry + u * 0.05], 180, 360, fill=(110, 195, 125), outline=OUT, width=4)
        # lilac coat on peg 3
        px = pegs[2]
        d.polygon([(px - u * 0.04, ry + u * 0.01), (px + u * 0.04, ry + u * 0.01), (px + u * 0.08, ry + u * 0.24), (px - u * 0.08, ry + u * 0.24)], fill=(205, 180, 240), outline=OUT, width=5)
        d.line([(px, ry + u * 0.03), (px, ry + u * 0.24)], fill=OUT, width=3)
        for k in (0.08, 0.14, 0.2):
            d.ellipse([px + u * 0.012 - 7, ry + u * k - 7, px + u * 0.012 + 7, ry + u * k + 7], fill=(255, 215, 120), outline=OUT, width=2)
        # wooden bench (left) with a cushion
        bx0, bx1 = (W * 0.02, W * 0.22) if L else (W * -0.02, W * 0.28)
        by = H * (ground - (0.1 if L else 0.065))
        d.rounded_rectangle([bx0, by, bx1, by + H * 0.025], 8, fill=(185, 125, 90), outline=OUT, width=4)
        for x in (bx0 + 16, bx1 - 34):
            d.rectangle([x, by + H * 0.02, x + 18, H * ground + 6], fill=(165, 110, 80), outline=OUT, width=3)
        d.rounded_rectangle([bx0 + (bx1 - bx0) * 0.15, by - H * 0.03, bx0 + (bx1 - bx0) * 0.6, by + 4], 18, fill=(255, 165, 190), outline=OUT, width=4)
        # floor + runner rug
        d.rectangle([0, H * ground, W, H], fill=(205, 150, 110))
        for k in range(1, 6):
            yy = H * ground + k * (H - H * ground) / 5
            d.line([(0, yy), (W, yy)], fill=(185, 132, 95), width=3)
        rx0, rx1 = W * (0.24 if L else 0.1), W * (0.76 if L else 0.9)
        d.rounded_rectangle([rx0, H * (ground + 0.02), rx1, H * 0.985], 26, fill=(150, 200, 245), outline=(110, 165, 225), width=6)
        for k in range(1, 5):
            xx = rx0 + k * (rx1 - rx0) / 5
            d.line([(xx, H * (ground + 0.03)), (xx, H * 0.975)], fill=(255, 255, 255), width=10)
    elif kind == "snowy_meadow":
        # ep024: Lulu's first-snow meadow on a soft winter morning: pale blue-lavender sky with puffy
        # clouds, snowy rolling hills, round snow-capped pine trees left and right, a little wooden fence
        # with snow caps, a snowy stump, blue snow shadows and sparkles. Add "snow": true for falling snow.
        L = W > H
        im = grad(W, H, (180, 205, 240), (236, 232, 250))
        d = ImageDraw.Draw(im)
        for cx, cy, s in ((0.1, 0.1, 1.0), (0.55, 0.06, 1.2), (0.82, 0.16, 0.9), (0.32, 0.2, 0.7)):
            cloud(d, W * cx, H * cy * (1 if L else 0.9), min(W, H) / 1100 * s, (248, 248, 255))
        hills(d, W, H, ground - 0.2, 0.06, (214, 226, 246), 11)
        hills(d, W, H, ground - 0.12, 0.06, (232, 240, 252), 17)

        def pine(x, base, s):
            hh, ww = H * 0.26 * s * (1 if L else 0.62), W * 0.06 * s * (1 if L else 1.7)
            d.rectangle([x - ww * 0.12, base - hh * 0.12, x + ww * 0.12, base], fill=(140, 95, 75), outline=OUT, width=4)
            for k in range(3):
                t0 = base - hh * (0.12 + k * 0.27)
                wk = ww * (1 - k * 0.24)
                top = t0 - hh * 0.42
                d.polygon([(x - wk, t0), (x, top), (x + wk, t0)], fill=(90, 160, 120), outline=OUT, width=4)
                d.polygon([(x - wk * 0.55, top + (t0 - top) * 0.45), (x, top), (x + wk * 0.55, top + (t0 - top) * 0.45),
                           (x + wk * 0.25, top + (t0 - top) * 0.52), (x, top + (t0 - top) * 0.42), (x - wk * 0.25, top + (t0 - top) * 0.52)],
                          fill=(255, 255, 255))
                d.ellipse([x - wk * 0.95, t0 - H * 0.012, x + wk * 0.95, t0 + H * 0.008], fill=(255, 255, 255))
        far = H * (ground - 0.1)
        for (x, s) in (((0.2, 0.55), (0.3, 0.45), (0.62, 0.5), (0.7, 0.42)) if L else ((0.25, 0.5), (0.7, 0.45))):
            pine(W * x, far, s)
        # little wooden fence with snow caps (middle)
        fy0, fy1 = H * (ground - (0.1 if L else 0.065)), H * (ground - 0.01)
        fx0, fx1 = W * (0.22 if L else 0.18), W * (0.78 if L else 0.82)
        for yy in (0.35, 0.7):
            d.rectangle([fx0, fy0 + (fy1 - fy0) * yy, fx1, fy0 + (fy1 - fy0) * (yy + 0.12)], fill=(190, 140, 105), outline=OUT, width=3)
        step = W * (0.07 if L else 0.12)
        x = fx0
        while x <= fx1 + 1:
            pw = W * (0.012 if L else 0.02)
            d.rounded_rectangle([x - pw, fy0, x + pw, fy1], 6, fill=(200, 150, 112), outline=OUT, width=3)
            d.ellipse([x - pw * 1.6, fy0 - pw * 1.1, x + pw * 1.6, fy0 + pw * 0.6], fill=(255, 255, 255))
            x += step
        # big front pines
        for (x, s) in (((0.06, 1.15), (0.95, 1.05)) if L else ((0.08, 1.1), (0.93, 1.0))):
            pine(W * x, H * (ground + 0.01), s)
        # snowy ground with soft blue shadows
        d.rectangle([0, H * ground, W, H], fill=(250, 252, 255))
        hills(d, W, H, ground + 0.005, 0.012, (250, 252, 255), 3)
        for k in range(6):
            xx, yy = W * rnd.uniform(0.05, 0.95), H * rnd.uniform(ground + 0.03, 0.97)
            rx = W * rnd.uniform(0.05, 0.12)
            d.ellipse([xx - rx, yy - H * 0.01, xx + rx, yy + H * 0.012], fill=(222, 232, 250))
        # snowy stump (right, low) - a prop can sit on it
        sx = W * (0.83 if L else 0.8)
        sw, sh = W * (0.035 if L else 0.06), H * (0.05 if L else 0.03)
        d.rectangle([sx - sw, H * ground - sh, sx + sw, H * ground + H * 0.01], fill=(170, 120, 90), outline=OUT, width=4)
        d.ellipse([sx - sw * 1.15, H * ground - sh - H * 0.015, sx + sw * 1.15, H * ground - sh + H * 0.012], fill=(255, 255, 255), outline=(170, 195, 230), width=3)
        for i in range(int(140 * W * H / (1920 * 1080))):
            x, y = rnd.uniform(0, W), rnd.uniform(H * ground, H)
            r = rnd.uniform(1.5, 3.5)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(190, 215, 250))
            if i % 10 == 0:
                d.line([(x - 10, y), (x + 10, y)], fill=(200, 225, 255), width=3)
                d.line([(x, y - 10), (x, y + 10)], fill=(200, 225, 255), width=3)
    elif kind in ("star_garden", "star_garden_dusk"):
        # ep025: Honey's back garden for star watching with Mama: cottage left with warm windows and the
        # back door open (home is right there), low hedge + picket fence, apple tree right with a long
        # branch for Ollie, a checked picnic blanket with cushions front-centre and a little lantern.
        # star_garden_dusk = lilac-peach evening sky with NO stars yet (star friends appear as cast props);
        # star_garden = deep blue night full of tiny twinkling stars.
        L = W > H
        night = kind == "star_garden"
        if night:
            im = grad(W, H, (22, 28, 88), (100, 78, 155))
        else:
            im = grad(W, H, (105, 105, 190), (255, 192, 170))
        d = ImageDraw.Draw(im)
        if night:
            for _ in range(int(230 * W * H / (1920 * 1080))):
                stars.append((rnd.uniform(0, W), rnd.uniform(0, H * (ground - 0.28)), rnd.uniform(1.4, 3.8), rnd.uniform(0, 6.28)))
            band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(band).polygon([(0, H * 0.30), (W, H * 0.02), (W, H * 0.14), (0, H * 0.42)], fill=(170, 160, 230, 45))
            im.alpha_composite(band.filter(ImageFilter.GaussianBlur(40)))
            d = ImageDraw.Draw(im)
        else:
            glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse([W * 0.25, H * (ground - 0.3), W * 0.75, H * (ground + 0.05)], fill=(255, 205, 150, 120))
            im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
            d = ImageDraw.Draw(im)
            for cx, cy, s in ((0.62, 0.12, 0.9), (0.2, 0.2, 0.7)):
                cloud(d, W * cx, H * cy, min(W, H) / 1100 * s, (240, 200, 215))
        hill = (70, 80, 140) if night else (150, 140, 190)
        hills(d, W, H, ground - 0.13, 0.05, hill, 5)
        # cottage (left) with warm windows + open back door
        hx, hw = W * (0.1 if L else 0.13), min(W, H) * (0.44 if L else 0.40)
        top = H * (ground - (0.42 if L else 0.27))
        wall = (165, 135, 160) if night else (240, 215, 205)
        d.rectangle([hx - hw / 2, top, hx + hw / 2, H * ground], fill=wall, outline=OUT, width=5)
        d.polygon([(hx - hw * 0.62, top + 6), (hx, top - hw * 0.42), (hx + hw * 0.62, top + 6)], fill=(170, 80, 105), outline=OUT)
        wy, ww = top + (H * ground - top) * 0.18, hw * 0.24
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([hx - hw * 0.5, wy - ww, hx + hw * 0.9, H * ground], fill=(255, 210, 120, 80))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(45)))
        d = ImageDraw.Draw(im)
        for wx in (hx - hw * 0.25, hx + hw * 0.25):
            d.rectangle([wx - ww / 2, wy, wx + ww / 2, wy + ww], fill=(255, 220, 140), outline=OUT, width=5)
            d.line([wx, wy, wx, wy + ww], fill=OUT, width=4)
            d.line([wx - ww / 2, wy + ww / 2, wx + ww / 2, wy + ww / 2], fill=OUT, width=4)
        dx0, dx1 = hx + hw * 0.08, hx + hw * 0.40
        dy0 = H * ground - (H * ground - top) * 0.45
        d.rectangle([dx0, dy0, dx1, H * ground], fill=(255, 215, 135), outline=OUT, width=5)
        d.polygon([(dx1, dy0), (dx1 + hw * 0.14, dy0 + H * 0.02), (dx1 + hw * 0.14, H * ground + H * 0.01), (dx1, H * ground)], fill=(120, 170, 200), outline=OUT)
        # apple tree (right) with a long branch for Ollie
        tx = W * (0.88 if L else 0.86)
        trunk = (110, 80, 70) if night else (140, 98, 75)
        leaf = (55, 105, 100) if night else (110, 165, 115)
        tw = W * (0.03 if L else 0.05)
        by = H * (0.505 if L else 0.445)
        d.rectangle([tx - tw, H * 0.3, tx + tw, H * ground + 4], fill=trunk, outline=OUT, width=4)
        d.polygon([(tx - tw, by - H * 0.03), (W * (0.70 if L else 0.62), by - H * 0.006), (W * (0.70 if L else 0.62), by + H * 0.01), (tx - tw, by + H * 0.025)], fill=trunk, outline=OUT)
        for ddx, ddy, r in ((0, 0.2, 0.13), (-0.09, 0.27, 0.10), (0.07, 0.3, 0.1), (-0.03, 0.11, 0.1)):
            rr = r * min(W, H) * (1.9 if L else 1.6)
            cx, cy = tx + ddx * W, ddy * H * (1 if L else 0.85)
            d.ellipse([cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8], fill=leaf, outline=OUT, width=4)
        for ax, ay in ((-0.05, 0.22), (0.04, 0.27), (-0.1, 0.3), (0.0, 0.13)):
            ar = min(W, H) * 0.017
            d.ellipse([tx + ax * W - ar, ay * H * (1 if L else 0.85) - ar, tx + ax * W + ar, ay * H * (1 if L else 0.85) + ar], fill=(230, 90, 90), outline=OUT, width=3)
        # hedge + picket fence across the middle
        hedge = (45, 95, 85) if night else (95, 160, 110)
        hills(d, W, H, ground - 0.04, 0.02, hedge, 9)
        fy = H * (ground - (0.09 if L else 0.06))
        fx0, fx1 = W * (0.28 if L else 0.30), W * (0.80 if L else 0.80)
        fence = (215, 210, 230) if night else (252, 244, 236)
        d.rectangle([fx0, fy + H * 0.02, fx1, fy + H * 0.032], fill=fence, outline=OUT, width=2)
        step = W * (0.045 if L else 0.08)
        x = fx0
        while x <= fx1 + 1:
            pw = W * (0.008 if L else 0.014)
            d.polygon([(x - pw, H * ground), (x - pw, fy + 8), (x, fy - 6), (x + pw, fy + 8), (x + pw, H * ground)], fill=fence, outline=OUT)
            x += step
        grass = (45, 100, 90) if night else (110, 175, 120)
        d.rectangle([0, H * ground, W, H], fill=grass)
        flowers(d, W, H, ground * H + H * 0.03, 30, 25, night=night)
        # checked picnic blanket (front centre) + cushions
        bx0, bx1 = W * (0.26 if L else 0.10), W * (0.74 if L else 0.90)
        b0, b1 = H * (ground + 0.015), H * (ground + (0.11 if L else 0.08))
        blank = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(blank)
        poly = [(bx0 + W * 0.04, b0), (bx1 - W * 0.04, b0), (bx1, b1), (bx0, b1)]
        bd.polygon(poly, fill=(120, 160, 230, 255))
        n = 8
        for k in range(n):
            for j in range(3):
                if (k + j) % 2 == 0:
                    t0, t1 = k / n, (k + 1) / n
                    y0, y1 = b0 + (b1 - b0) * j / 3, b0 + (b1 - b0) * (j + 1) / 3
                    def xl(y, t):
                        f = (y - b0) / (b1 - b0)
                        a, b = bx0 + W * 0.04 * (1 - f), bx1 - W * 0.04 * (1 - f)
                        return a + (b - a) * t
                    bd.polygon([(xl(y0, t0), y0), (xl(y0, t1), y0), (xl(y1, t1), y1), (xl(y1, t0), y1)], fill=(250, 250, 255, 255))
        bd.polygon(poly, outline=OUT, width=5)
        if night:
            blank = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), blank, 1.0)
        im.alpha_composite(blank)
        d = ImageDraw.Draw(im)
        if night:
            shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(shade).polygon(poly, fill=(30, 30, 90, 90))
            im.alpha_composite(shade)
            d = ImageDraw.Draw(im)
        # little lantern beside the blanket (left)
        lx, ly = W * (0.22 if L else 0.07), H * (ground + 0.05)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([lx - H * 0.1, ly - H * 0.12, lx + H * 0.1, ly + H * 0.06], fill=(255, 215, 130, 120 if night else 70))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30)))
        d = ImageDraw.Draw(im)
        lw = min(W, H) * 0.025
        d.rounded_rectangle([lx - lw, ly - lw * 2.6, lx + lw, ly], 8, fill=(255, 225, 140), outline=OUT, width=4)
        d.arc([lx - lw * 0.7, ly - lw * 3.6, lx + lw * 0.7, ly - lw * 2.2], 180, 360, fill=OUT, width=4)
        # keep the twinkles off the tree canopy and the cottage
        stars[:] = [s for s in stars if not ((s[0] > W * (0.66 if L else 0.58) and s[1] < H * (0.43 if L else 0.34))
                                            or (s[0] < hx + hw * 0.66 and s[1] > top - hw * 0.45))]
    elif kind == "bedroom":
        im = grad(W, H, (120, 82, 92), (160, 112, 98))
        d = ImageDraw.Draw(im)
        d.rectangle([0, H * ground, W, H], fill=(115, 80, 66))
        # round window with night sky
        wx, wy, wr = W * (0.78 if W > H else 0.7), H * 0.28, min(W, H) * 0.17
        d.ellipse([wx - wr - 18, wy - wr - 18, wx + wr + 18, wy + wr + 18], fill=(150, 100, 70))
        win = grad(int(2 * wr), int(2 * wr), (25, 30, 80), (80, 60, 130))
        mask = Image.new("L", win.size, 0)
        ImageDraw.Draw(mask).ellipse([0, 0, win.size[0], win.size[1]], fill=255)
        im.paste(win, (int(wx - wr), int(wy - wr)), mask)
        for _ in range(14):
            a, r = rnd.uniform(0, 6.28), rnd.uniform(0, wr * 0.85)
            stars.append((wx + math.cos(a) * r, wy + math.sin(a) * r, rnd.uniform(1.5, 3.5), rnd.uniform(0, 6.28)))
        d.line([wx - wr, wy, wx + wr, wy], fill=(150, 100, 70), width=10)
        d.line([wx, wy - wr, wx, wy + wr], fill=(150, 100, 70), width=10)
        # night light glow
        lx, ly = W * (0.1 if W > H else 0.15), H * (ground - 0.08)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([lx - H * 0.2, ly - H * 0.2, lx + H * 0.2, ly + H * 0.2], fill=(255, 220, 140, 90))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
        d = ImageDraw.Draw(im)
        d.ellipse([lx - H * 0.035, ly - H * 0.05, lx + H * 0.035, ly + H * 0.02], fill=(255, 225, 150))
        d.rectangle([lx - H * 0.01, ly + H * 0.02, lx + H * 0.01, ly + H * 0.08], fill=(150, 100, 70))
        # bed
        bx0, bx1 = W * (0.22 if W > H else 0.08), W * (0.62 if W > H else 0.92)
        by = H * (ground - 0.06)
        d.rounded_rectangle([bx0 - 20, H * (ground - 0.36), bx0 + 30, H * ground], 15, fill=(170, 110, 75))
        d.rounded_rectangle([bx0, by - H * 0.05, bx1, by + H * 0.08], 20, fill=(185, 125, 85))
        d.rounded_rectangle([bx0 + 20, by - H * 0.2, bx0 + W * 0.15, by - H * 0.06], 60, fill=(255, 250, 240), outline=OUT, width=4)
        for i in range(5):
            sx = W * (0.08 + i * 0.2) if W > H else W * (0.1 + i * 0.2)
            d.polygon([(sx, H * 0.06), (sx + 22, H * 0.06), (sx + 11, H * 0.1)], fill=(255, 210, 120))
        d.line([0, H * 0.06, W, H * 0.06], fill=(200, 160, 120), width=3)
        fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fg)
        fd.rounded_rectangle([bx0 + W * 0.035, by - H * 0.035, bx1 + 10, by + H * 0.07], 40, fill=(140, 180, 240), outline=OUT, width=5)
        for i in range(6):
            x = bx0 + W * 0.08 + i * (bx1 - bx0 - W * 0.08) / 6
            fd.ellipse([x + 20, by + H * 0.005, x + 45, by + H * 0.03], fill=(255, 220, 120))
        fd.rounded_rectangle([bx1 - 10, H * (ground - 0.25), bx1 + 40, H * ground], 15, fill=(170, 110, 75))
    elif kind == "snowy_park":
        im = _snowy_park(W, H, ground, rnd)
    elif kind == "winter_farm":
        im = _winter_farm(W, H, ground, rnd)
    elif kind == "cosy_kitchen":
        im = _cosy_kitchen(W, H, ground, rnd)
    elif kind == "snowy_garden":
        im = _snowy_garden(W, H, ground, rnd)
    elif kind == "pine_clearing":
        im = _pine_clearing(W, H, ground, rnd)
    else:
        raise ValueError(kind)
    return im, fg, stars


# ---------------------------------------------------------------- ep026: Pip Puppy's first snow day
SNOWB, SNOWS = (150, 175, 220, 255), (222, 233, 250, 255)


def footprints(eyes="open", m=0, h=150, kind="paw", loop=False):
    """A trail of footprints pressed into the snow (soft blue-grey). kind = paw (Pip), bunny (hop: two small
    front prints + two long back prints), duck (webbed three-toe triangles). loop=True = Pip's paw prints
    going round in a big circle (funny moment: he follows his own footprints)."""
    W, H = (1400, 520) if loop else (1400, 300)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    C1, C2 = (120, 148, 205, 255), (175, 195, 235, 255)

    def paw(x, y, s=1.0):
        E(d, x, y + 10 * s, 30 * s, 22 * s, C1, ol=C2, w=4)
        for (dx, dy) in ((-30, -22), (-11, -36), (11, -36), (30, -22)):
            E(d, x + dx * s, y + dy * s, 10 * s, 9 * s, C1, w=0)

    def duck(x, y, s=1.0):
        d.polygon([(x, y + 26 * s), (x - 34 * s, y - 24 * s), (x, y - 12 * s), (x + 34 * s, y - 24 * s)], fill=C1, outline=C2, width=3)
        for dx in (-34, 0, 34):
            E(d, x + dx * s, y - (24 if dx else 14) * s, 7 * s, 7 * s, C1, w=0)

    if loop:
        cx, cy, rx, ry = 700, 270, 560, 180
        for k in range(12):
            a = k * 2 * math.pi / 12
            off = 30 if k % 2 else -30
            x = cx + math.cos(a) * (rx + off)
            y = cy + math.sin(a) * (ry + off * 0.4)
            paw(x, y, 1.45)
        return finish(im, (int(h * W / H), h))
    n = 4 if kind != "bunny" else 3
    for k in range(n):
        x = 170 + k * (1060 / (n - 1))
        y = 150 + math.sin(k * 1.3) * 18
        if kind == "paw":
            for side in (-1, 1):
                paw(x + side * 45, y + side * 50, 1.45)
        elif kind == "duck":
            duck(x, y + (45 if k % 2 else -45), 1.75)
        else:  # bunny: small round front feet behind, long back feet in front
            for side in (-1, 1):
                E(d, x - 105, y + side * 34, 24, 22, C1, ol=C2, w=4)
            for side in (-1, 1):
                E(d, x + 55, y + side * 60, 78, 28, C1, ol=C2, w=5)
    return finish(im, (int(h * W / H), h))


def snowball(eyes="open", m=0, h=150):
    """A round, shiny snowball with soft blue shading and two sparkles (use scale 0.8 small / 2.0 big)."""
    W, H = 420, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    E(d, 210, 210, 196, 196, (250, 252, 255, 255), ol=SNOWB, w=9)
    d.chord([28, 28, 392, 392], 20, 160, fill=SNOWS)
    E(d, 150, 140, 54, 40, (255, 255, 255, 255), w=0)
    for (x, y, s) in ((290, 120, 14), (120, 270, 10)):
        d.line([(x - s, y), (x + s, y)], fill=(170, 205, 250, 255), width=4)
        d.line([(x, y - s), (x, y + s)], fill=(170, 205, 250, 255), width=4)
    return finish(im, (int(h * W / H), h))


def snowbunny(eyes="open", m=0, h=150, stage=4):
    """The friends' snow bunny. stage 1 = big ball + small head, 2 = + long ears, 3 = + pebble face and
    twig arms, 4 = + a spare pair of yellow mittens on the twig hands (cute finishing touch). Not alive: no voice."""
    W, H = 820, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    TW = (130, 88, 62, 255)
    if stage >= 3:  # twig arms with little forks
        for side in (-1, 1):
            x0, y0, x1, y1 = 410 + side * 170, 690, 410 + side * 330, 540
            d.line([(x0, y0), (x1, y1)], fill=TW, width=16)
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            d.line([(mx, my), (mx + side * 20, my - 70)], fill=TW, width=11)
            if stage >= 4:
                E(d, x1, y1 - 8, 46, 52, (255, 210, 70, 255), w=7)
                E(d, x1 - side * 40, y1 + 6, 18, 24, (255, 210, 70, 255), w=5)
                d.rounded_rectangle([x1 - 44, y1 + 30, x1 + 44, y1 + 52], 10, fill=(255, 255, 255, 255), outline=OUT, width=4)
    if stage >= 2:  # long snowy ears with soft pink inside
        for side in (-1, 1):
            E(d, 410 + side * 62, 205, 48, 125, (250, 252, 255, 255), ol=SNOWB, w=8)
            E(d, 410 + side * 62, 215, 22, 90, (255, 205, 215, 255), w=0)
    E(d, 410, 765, 225, 222, (250, 252, 255, 255), ol=SNOWB, w=9)       # big bottom ball
    d.chord([194, 552, 626, 980], 25, 155, fill=SNOWS)
    E(d, 410, 440, 148, 142, (250, 252, 255, 255), ol=SNOWB, w=9)       # small head ball
    d.chord([270, 306, 550, 576], 30, 150, fill=SNOWS)
    E(d, 350, 380, 40, 28, (255, 255, 255, 255), w=0)
    if stage >= 3:  # pebble eyes, pink pebble nose, pebble smile
        for side in (-1, 1):
            E(d, 410 + side * 50, 420, 19, 21, (80, 75, 90, 255), w=0)
            E(d, 410 + side * 50 + 6, 413, 6, 6, (255, 255, 255, 255), w=0)
        E(d, 410, 465, 18, 14, (250, 140, 165, 255), w=4)
        for k in range(5):
            a = math.pi * (0.25 + k * 0.125)
            E(d, 410 + math.cos(a) * 60, 455 + math.sin(a) * 50, 8, 8, (80, 75, 90, 255), w=0)
        for y in (720, 820):
            E(d, 410, y, 16, 16, (80, 75, 90, 255), w=0)
    for (x, y, s) in ((560, 680, 12), (270, 860, 10)):
        d.line([(x - s, y), (x + s, y)], fill=(170, 205, 250, 255), width=4)
        d.line([(x, y - s), (x, y + s)], fill=(170, 205, 250, 255), width=4)
    return finish(im, (int(h * W / H), h))


def _bare_tree(d, W, H, x, base, s, L):
    """A leafless winter tree with snow resting on the tops of its branches."""
    th = H * 0.55 * s * (1 if L else 0.62)
    tw = W * 0.022 * s * (1 if L else 1.7)
    TR = (140, 100, 80)
    d.polygon([(x - tw, base), (x - tw * 0.5, base - th), (x + tw * 0.5, base - th), (x + tw, base)], fill=TR, outline=OUT)
    br = []
    for (f, ang, ln) in ((0.45, -0.9, 0.38), (0.55, -2.3, 0.34), (0.72, -0.7, 0.28), (0.8, -2.5, 0.26), (0.95, -1.4, 0.22), (0.9, -1.9, 0.2)):
        y0 = base - th * f
        L2 = th * ln
        x1, y1 = x + math.cos(ang) * L2, y0 + math.sin(ang) * L2
        br.append((x, y0, x1, y1))
        mx, my = (x + x1) / 2, (y0 + y1) / 2
        br.append((mx, my, mx + math.cos(ang + 0.6) * L2 * 0.4, my + math.sin(ang + 0.6) * L2 * 0.4))
    for (x0, y0, x1, y1) in br:
        d.line([(x0, y0), (x1, y1)], fill=TR, width=max(4, int(tw * 0.55)))
    for (x0, y0, x1, y1) in br:
        d.line([(x0, y0 - tw * 0.32), (x1, y1 - tw * 0.32)], fill=(255, 255, 255), width=max(3, int(tw * 0.32)))
    d.ellipse([x - tw * 3, base - H * 0.012, x + tw * 3, base + H * 0.01], fill=(255, 255, 255))


def _snowy_park(W, H, ground, rnd):
    """ep026: a bright, sunny snowy park: clear winter-blue sky with a soft sun, far snowy hills with little
    round bushes, two bare trees with snow on their branches (left), a park lamp post with a red bow, a
    snow-covered green bench (right), soft blue snow shadows and sparkles. Centre front stays clear for
    footprint trails, snowballs and the snow bunny."""
    L = W > H
    im = grad(W, H, (125, 185, 245), (226, 240, 255))
    d = ImageDraw.Draw(im)
    sx, sy = W * (0.86 if L else 0.8), H * (0.13 if L else 0.15)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gr = min(W, H) * 0.16
    ImageDraw.Draw(glow).ellipse([sx - gr, sy - gr, sx + gr, sy + gr], fill=(255, 250, 220, 120))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    sr = min(W, H) * 0.06
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 240, 160), outline=(250, 210, 120), width=5)
    for cx, cy, s in ((0.12, 0.12, 0.9), (0.45, 0.07, 1.1), (0.66, 0.2, 0.7)):
        cloud(d, W * cx, H * cy * (1 if L else 0.85), min(W, H) / 1100 * s, (252, 252, 255))
    hills(d, W, H, ground - 0.17, 0.05, (210, 226, 248), 5)
    for k in range(9 if L else 5):   # little snowy bushes along the far hill
        bx = W * (0.05 + k * (0.11 if L else 0.22))
        by = H * (ground - 0.155) + math.sin(k * 1.7) * H * 0.01
        r = W * (0.03 if L else 0.05)
        d.ellipse([bx - r, by - r * 0.8, bx + r, by + r * 0.5], fill=(120, 175, 140), outline=OUT, width=3)
        d.chord([bx - r, by - r * 0.85, bx + r, by + r * 0.4], 180, 360, fill=(255, 255, 255))
    hills(d, W, H, ground - 0.08, 0.035, (236, 243, 253), 9)
    # bare snowy trees (left)
    for (x, s) in (((0.07, 1.0), (0.2, 0.75)) if L else ((0.1, 1.0), (0.3, 0.7))):
        _bare_tree(d, W, H, W * x, H * (ground - (0.02 if s < 0.9 else -0.005)), s, L)
    # lamp post with a red bow
    lx = W * (0.7 if L else 0.66)
    top = H * (ground - (0.45 if L else 0.3))
    pw = W * (0.006 if L else 0.01)
    d.rectangle([lx - pw, top, lx + pw, H * (ground - 0.01)], fill=(70, 85, 110), outline=OUT, width=3)
    d.rounded_rectangle([lx - pw * 4, top - H * 0.06, lx + pw * 4, top + H * 0.005], 10, fill=(255, 240, 190), outline=(70, 85, 110), width=5)
    d.polygon([(lx - pw * 5.5, top - H * 0.06), (lx, top - H * 0.085), (lx + pw * 5.5, top - H * 0.06)], fill=(70, 85, 110))
    d.ellipse([lx - pw * 5, top - H * 0.095, lx + pw * 5, top - H * 0.07], fill=(255, 255, 255))
    by = top + H * 0.04
    for side in (-1, 1):
        d.polygon([(lx, by), (lx + side * pw * 6, by - pw * 3.5), (lx + side * pw * 6, by + pw * 3.5)], fill=(230, 70, 80), outline=OUT)
        d.line([(lx, by), (lx + side * pw * 3.5, by + pw * 8)], fill=(230, 70, 80), width=int(pw * 1.6))
    d.ellipse([lx - pw * 1.8, by - pw * 1.8, lx + pw * 1.8, by + pw * 1.8], fill=(200, 50, 65))
    # snow-covered green park bench (right)
    bx0, bx1 = W * (0.8 if L else 0.74), W * (0.98 if L else 1.02)
    seat = H * (ground - (0.08 if L else 0.05))
    G = (95, 165, 120)
    for xx in (bx0 + W * 0.02, bx1 - W * 0.03):
        d.rectangle([xx - pw, seat, xx + pw, H * (ground + 0.005)], fill=(70, 85, 110))
    for k in range(2):
        yy = seat - H * (0.03 + k * 0.03) * (1 if L else 0.7)
        d.rounded_rectangle([bx0, yy - H * 0.012, bx1, yy + H * 0.004], 6, fill=G, outline=OUT, width=3)
    d.rounded_rectangle([bx0 - W * 0.01, seat - H * 0.012, bx1 + W * 0.005, seat + H * 0.01], 6, fill=G, outline=OUT, width=3)
    d.rounded_rectangle([bx0 - W * 0.012, seat - H * 0.03, bx1 + W * 0.008, seat - H * 0.008], 14, fill=(255, 255, 255), outline=(170, 195, 230), width=3)
    d.rounded_rectangle([bx0 - W * 0.002, seat - H * (0.075 if L else 0.06), bx1, seat - H * (0.062 if L else 0.05)], 10, fill=(255, 255, 255))
    # snowy ground with soft blue shadows and sparkles
    d.rectangle([0, H * ground, W, H], fill=(250, 252, 255))
    hills(d, W, H, ground + 0.004, 0.01, (250, 252, 255), 4)
    for k in range(7):
        xx, yy = W * rnd.uniform(0.03, 0.97), H * rnd.uniform(ground + 0.03, 0.97)
        rx = W * rnd.uniform(0.05, 0.12)
        d.ellipse([xx - rx, yy - H * 0.01, xx + rx, yy + H * 0.012], fill=(224, 234, 250))
    for i in range(int(150 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * (ground - 0.08), H)
        r = rnd.uniform(1.5, 3.2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(195, 218, 250))
        if i % 9 == 0:
            d.line([(x - 10, y), (x + 10, y)], fill=(205, 228, 255), width=3)
            d.line([(x, y - 10), (x, y + 10)], fill=(205, 228, 255), width=3)
    return im


CHARS.update({
    "dotty_cosy": dict(fn=duckling, kw=dict(costume="cosy"), h=0.28),
    "prints_paw": dict(fn=footprints, kw=dict(kind="paw"), h=0.10),
    "prints_bunny": dict(fn=footprints, kw=dict(kind="bunny"), h=0.10),
    "prints_duck": dict(fn=footprints, kw=dict(kind="duck"), h=0.10),
    "prints_loop": dict(fn=footprints, kw=dict(kind="paw", loop=True), h=0.17),
    "snowball": dict(fn=snowball, kw=dict(), h=0.10),
    "snowbunny1": dict(fn=snowbunny, kw=dict(stage=1), h=0.38),
    "snowbunny2": dict(fn=snowbunny, kw=dict(stage=2), h=0.38),
    "snowbunny3": dict(fn=snowbunny, kw=dict(stage=3), h=0.38),
    "snowbunny": dict(fn=snowbunny, kw=dict(stage=4), h=0.38),
})


def bed_pos(W, H):
    """Where a character lies in bed (head on pillow): x center, feet-y."""
    ground = 0.86 if W > H else 0.74
    bx0 = W * (0.22 if W > H else 0.08)
    return (bx0 + (20 + W * 0.15) / 2) / W, ground - 0.06 + 0.103 + 0.0


CHARS.update({
    "lulu_hat": dict(fn=lamb, kw=dict(costume="hat"), h=0.40),
    "lulu_hs": dict(fn=lamb, kw=dict(costume="hat+scarf"), h=0.40),
    "lulu_mitear": dict(fn=lamb, kw=dict(costume="hat+scarf+mitear"), h=0.40),
    "lulu_hsm1": dict(fn=lamb, kw=dict(costume="hat+scarf+mitt1"), h=0.40),
    "lulu_hsm": dict(fn=lamb, kw=dict(costume="hat+scarf+mitts"), h=0.40),
    "lulu_winter": dict(fn=lamb, kw=dict(costume="hat+scarf+mitts+boots"), h=0.40),
    "boots_green": dict(fn=boots_prop, kw=dict(), h=0.09),
    "mitten_red": dict(fn=mitten_prop, kw=dict(), h=0.07),
    "hat_yellow": dict(fn=hat_prop, kw=dict(), h=0.08),
})


# ---------------------------------------------------------------- ep028: Pip Puppy's warm coat hunt
def _winter_farm(W, H, ground, rnd):
    """ep028: Lulu's snowy farmyard on a peachy winter morning: a red barn with a snowy roof (left), a snowy
    haystack, a wooden fence with snow caps across the middle, and a big bare tree (right) with one long
    low branch where little birds sit (landscape: branch top y=0.405, x 0.60-0.86; vertical y=0.385, x 0.42-0.86).
    Sparkly snow with blue shadows; centre front kept clear."""
    L = W > H
    im = grad(W, H, (250, 214, 196), (226, 236, 252))
    d = ImageDraw.Draw(im)
    sx, sy, sr = W * (0.42 if L else 0.5), H * (0.12 if L else 0.1), min(W, H) * 0.055
    halo = Image.new("RGBA", (W, H), (255, 240, 200, 0))
    ImageDraw.Draw(halo).ellipse([sx - sr * 2.8, sy - sr * 2.8, sx + sr * 2.8, sy + sr * 2.8], fill=(255, 240, 200, 130))
    im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 225, 150), outline=(250, 195, 120), width=5)
    for cx, cy, s in ((0.08, 0.1, 0.9), (0.64, 0.08, 1.0), (0.86, 0.2, 0.7)):
        cloud(d, W * cx, H * cy * (1 if L else 0.85), min(W, H) / 1100 * s, (255, 250, 248))
    hills(d, W, H, ground - 0.16, 0.05, (222, 226, 246), 21)
    hills(d, W, H, ground - 0.09, 0.03, (240, 244, 253), 27)
    # red barn (left)
    bx0, bx1 = W * (0.01 if L else -0.04), W * (0.27 if L else 0.40)
    bt = H * (ground - (0.36 if L else 0.24))
    bb = H * (ground - 0.01)
    RED, RD = (214, 82, 78), (180, 60, 62)
    roof_top = bt - H * (0.13 if L else 0.08)
    mid = (bx0 + bx1) / 2
    d.rectangle([bx0, bt, bx1, bb], fill=RED, outline=OUT, width=5)
    for k in range(1, 8):
        xx = bx0 + (bx1 - bx0) * k / 8
        d.line([(xx, bt + 6), (xx, bb - 4)], fill=RD, width=3)
    d.polygon([(bx0 - W * 0.02, bt + 4), (mid, roof_top), (bx1 + W * 0.02, bt + 4)], fill=(150, 80, 80), outline=OUT, width=5)
    d.polygon([(bx0 - W * 0.025, bt + 6), (mid, roof_top - H * 0.012), (bx1 + W * 0.025, bt + 6),
               (bx1 + W * 0.01, bt + H * 0.018), (mid, roof_top + H * 0.022), (bx0 - W * 0.01, bt + H * 0.018)], fill=(255, 255, 255), outline=(170, 195, 230), width=3)
    dw, dh = (bx1 - bx0) * 0.36, (bb - bt) * 0.58
    d.rectangle([mid - dw / 2, bb - dh, mid + dw / 2, bb], fill=(240, 235, 225), outline=OUT, width=5)
    d.rectangle([mid - dw / 2 + 10, bb - dh + 10, mid + dw / 2 - 10, bb - 4], fill=RD)
    d.line([(mid - dw / 2 + 10, bb - dh + 10), (mid + dw / 2 - 10, bb - 4)], fill=(240, 235, 225), width=9)
    d.line([(mid + dw / 2 - 10, bb - dh + 10), (mid - dw / 2 + 10, bb - 4)], fill=(240, 235, 225), width=9)
    lw = dw * 0.45
    ly = bt + (roof_top - bt) * -0.05 + H * 0.01
    d.rectangle([mid - lw / 2, ly, mid + lw / 2, ly + lw * 0.8], fill=(255, 225, 140), outline=OUT, width=4)
    d.line([(mid, ly), (mid, ly + lw * 0.8)], fill=OUT, width=3)
    # snowy haystack beside the barn
    hx, hy, hr = bx1 + W * (0.06 if L else 0.08), bb, W * (0.05 if L else 0.08)
    d.chord([hx - hr, hy - hr * 1.5, hx + hr, hy + hr * 0.5], 180, 360, fill=(245, 205, 110), outline=OUT, width=4)
    for k in range(7):
        xx = hx - hr * 0.8 + k * hr * 0.27
        d.line([(xx, hy - hr * 0.2), (xx + 6, hy - hr * 0.75)], fill=(220, 170, 80), width=3)
    d.chord([hx - hr * 0.95, hy - hr * 1.55, hx + hr * 0.95, hy - hr * 0.3], 180, 360, fill=(255, 255, 255), outline=(170, 195, 230), width=3)
    # wooden fence across the middle (right part, behind characters)
    fy0, fy1 = H * (ground - 0.075), H * (ground - 0.005)
    fx0 = hx + hr * 1.1
    WD = (190, 145, 105)
    for yy in (fy0 + (fy1 - fy0) * 0.25, fy0 + (fy1 - fy0) * 0.62):
        d.rounded_rectangle([fx0, yy - 6, W, yy + 6], 4, fill=WD, outline=OUT, width=3)
    x = fx0 + 10
    while x < W:
        d.rounded_rectangle([x - 9, fy0, x + 9, fy1], 6, fill=WD, outline=OUT, width=3)
        d.ellipse([x - 12, fy0 - 10, x + 12, fy0 + 6], fill=(255, 255, 255))
        x += W * (0.05 if L else 0.09)
    # big bare tree (right) with one long, low branch for the birds
    tx = W * (0.9 if L else 0.92)
    tb = H * (ground + 0.005)
    tt = H * (0.2 if L else 0.24)
    tw = W * (0.03 if L else 0.05)
    TR = (140, 100, 80)
    d.polygon([(tx - tw * 1.3, tb), (tx - tw * 0.6, tt), (tx + tw * 0.6, tt), (tx + tw * 1.3, tb)], fill=TR, outline=OUT)
    by = H * (0.405 if L else 0.385)
    bxl = W * (0.58 if L else 0.4)
    bw = H * (0.016 if L else 0.009)
    d.polygon([(tx, by - bw * 1.6), (bxl, by - bw * 0.5), (bxl, by + bw * 0.5), (tx, by + bw * 1.8)], fill=TR, outline=OUT)
    d.rounded_rectangle([bxl - 4, by - bw * 1.6 - 6, tx, by - bw * 0.2], 8, fill=(255, 255, 255))
    for (f, ang, ln) in ((0.85, -1.9, 0.12), (0.7, -2.4, 0.16), (0.9, -1.1, 0.14), (0.6, -0.8, 0.12)):
        y0 = tt + (tb - tt) * (1 - f) * 0.3
        L2 = H * ln * (1 if L else 0.55)
        x1, y1 = tx + math.cos(ang) * L2, y0 + math.sin(ang) * L2
        d.line([(tx, y0 + 20), (x1, y1)], fill=TR, width=max(5, int(tw * 0.4)))
        d.line([(tx, y0 + 12), (x1, y1 - 7)], fill=(255, 255, 255), width=max(3, int(tw * 0.18)))
    # snowy ground with blue shadows + sparkles
    d.rectangle([0, H * ground, W, H], fill=(250, 252, 255))
    hills(d, W, H, ground + 0.004, 0.01, (250, 252, 255), 6)
    for k in range(7):
        xx, yy = W * rnd.uniform(0.03, 0.97), H * rnd.uniform(ground + 0.03, 0.97)
        rx = W * rnd.uniform(0.05, 0.12)
        d.ellipse([xx - rx, yy - H * 0.01, xx + rx, yy + H * 0.012], fill=(226, 234, 250))
    for i in range(int(140 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * (ground - 0.06), H)
        r = rnd.uniform(1.5, 3.2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(195, 218, 250))
        if i % 9 == 0:
            d.line([(x - 10, y), (x + 10, y)], fill=(205, 228, 255), width=3)
            d.line([(x, y - 10), (x, y + 10)], fill=(205, 228, 255), width=3)
    return im


CHARS.update({
    "pip_shiver": dict(fn=puppy, kw=dict(costume="shiver"), h=0.40),
    "pip_wrapped": dict(fn=puppy, kw=dict(costume="wrapped"), h=0.40),
    "birdie_puff": dict(fn=birdie, kw=dict(puff=True), h=0.10),
    "birdie_puff_pink": dict(fn=birdie, kw=dict(col=(250, 150, 190), puff=True), h=0.10),
    "birdie_puff_yellow": dict(fn=birdie, kw=dict(col=(255, 210, 80), puff=True), h=0.10),
    "feather_down": dict(fn=feather_down, kw=dict(), h=0.12),
})


# ---------------------------------------------------------------- ep029: Pip Puppy and Mimi's warm socks bedtime
SOCK_COLS = {"red": ((240, 95, 100, 255), "hearts"), "blue": ((100, 160, 240, 255), "stars"),
             "yellow": ((255, 205, 75, 255), "dots"), "green": ((120, 200, 130, 255), "stripes")}


def _sock_img(col="blue", s=1.0):
    """One cosy sock (native 300x420): white ribbed cuff, coloured leg + foot, white heel and toe, a pattern."""
    C, pat = SOCK_COLS[col]
    im = Image.new("RGBA", (330, 430), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    WH = (255, 252, 246, 255)
    # leg + foot as one rounded L-shape
    d.rounded_rectangle([60, 80, 200, 330], 40, fill=C, outline=OUT, width=8)
    d.rounded_rectangle([60, 250, 300, 400], 70, fill=C, outline=OUT, width=8)
    d.rectangle([68, 250, 192, 330], fill=C)
    E(d, 255, 330, 46, 64, WH, w=0)                # toe
    d.arc([209, 258, 301, 402], 270, 90, fill=OUT, width=8)
    E(d, 80, 365, 34, 32, WH, w=0)                 # heel
    d.arc([46, 333, 114, 397], 90, 200, fill=OUT, width=8)
    # cuff
    d.rounded_rectangle([50, 20, 210, 110], 26, fill=WH, outline=OUT, width=8)
    for xx in range(78, 200, 24):
        d.line([(xx, 34), (xx, 98)], fill=(225, 225, 235, 255), width=6)
    pc = (255, 255, 255, 255)
    if pat == "hearts":
        for (x, y) in ((110, 160), (160, 230), (150, 330)):
            d.polygon([(x - 22, y - 4), (x, y + 24), (x + 22, y - 4)], fill=pc)
            E(d, x - 11, y - 8, 12, 12, pc, w=0); E(d, x + 11, y - 8, 12, 12, pc, w=0)
    elif pat == "stars":
        for (x, y) in ((110, 165), (165, 240), (160, 335)):
            d.polygon(star_pts(x, y, 26), fill=(255, 225, 95, 255))
    elif pat == "dots":
        for (x, y) in ((100, 150), (160, 190), (110, 240), (160, 290), (200, 345), (120, 320)):
            E(d, x, y, 14, 14, (255, 150, 60, 255), w=0)
    else:
        for yy in (140, 200, 260):
            d.rectangle([66, yy, 194, yy + 22], fill=pc)
    if s != 1.0:
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return im


def sock(eyes="open", m=0, h=150, col="blue"):
    """ep029 prop: one cosy sock (red hearts, blue stars, yellow dots, green stripes). No voice."""
    im = _sock_img(col)
    return finish(im, (int(h * im.width / im.height), h))


def sock_basket(eyes="open", m=0, h=150):
    """ep029 prop: Mimi's wicker sock basket with sock tips peeking out (red, blue, yellow, green)."""
    W, H = 700, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for k, (col, x, rot) in enumerate((("red", 80, 18), ("yellow", 230, -6), ("green", 360, 10), ("blue", 470, -16))):
        sk = _sock_img(col, 0.7).rotate(rot, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(sk, (x, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 230, 660, 510], 50, fill=(214, 160, 100, 255), outline=OUT, width=9)
    d.rounded_rectangle([20, 210, 680, 270], 30, fill=(196, 140, 84, 255), outline=OUT, width=9)
    for yy in (320, 390, 460):
        d.line([(70, yy), (630, yy)], fill=(186, 130, 78, 255), width=6)
    for xx in range(110, 640, 80):
        d.line([(xx, 280), (xx - 10, 500)], fill=(186, 130, 78, 255), width=5)
    return finish(im, (int(h * W / H), h))


def milk_cup(eyes="open", m=0, h=150):
    """ep029 prop: a cream mug of warm (just warm, not hot) milk with a pink heart and soft steam curls."""
    W, H = 420, 480
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x in (150, 220):
        d.arc([x - 30, 20, x + 30, 110], 100, 260, fill=(255, 255, 255, 200), width=10)
        d.arc([x - 30, 90, x + 30, 180], 280, 80, fill=(255, 255, 255, 200), width=10)
    d.arc([250, 250, 400, 400], 270, 90, fill=OUT, width=40)
    d.arc([256, 256, 394, 394], 270, 90, fill=(255, 246, 230, 255), width=26)
    d.rounded_rectangle([60, 200, 320, 460], 50, fill=(255, 246, 230, 255), outline=OUT, width=9)
    E(d, 190, 210, 128, 26, (255, 255, 252, 255), w=7)
    hx, hy = 190, 330
    d.polygon([(hx - 40, hy - 8), (hx, hy + 44), (hx + 40, hy - 8)], fill=(255, 130, 160, 255))
    E(d, hx - 20, hy - 14, 22, 22, (255, 130, 160, 255), w=0)
    E(d, hx + 20, hy - 14, 22, 22, (255, 130, 160, 255), w=0)
    return finish(im, (int(h * W / H), h))


def _foot_socks(im, feet, col, both=True):
    """Draw cosy socks over a character's two feet (native-res sprite). feet = [(x, y, rx, ry), ...]."""
    C, pat = SOCK_COLS[col]
    d = ImageDraw.Draw(im)
    for i, (x, y, rx, ry) in enumerate(feet):
        if not both and i == 1:
            continue
        E(d, x, y, rx + 6, ry + 6, C, w=7)
        d.rounded_rectangle([x - rx * 0.62, y - ry - 34, x + rx * 0.62, y - ry + 4], 12, fill=(255, 252, 246, 255), outline=OUT, width=6)
        if pat == "stars":
            d.polygon(star_pts(x, y + 2, 18), fill=(255, 225, 95, 255))
        elif pat == "hearts":
            d.polygon([(x - 16, y - 2), (x, y + 18), (x + 16, y - 2)], fill=(255, 255, 255, 255))
            E(d, x - 8, y - 5, 9, 9, (255, 255, 255, 255), w=0); E(d, x + 8, y - 5, 9, 9, (255, 255, 255, 255), w=0)
        elif pat == "dots":
            for dx in (-30, 0, 30):
                E(d, x + dx, y + 4, 9, 9, (255, 150, 60, 255), w=0)
        E(d, x + (rx * 0.6 if i else -rx * 0.6), y + 4, 18, 16, (255, 252, 246, 255), w=0)
    return d


def pup_pj(eyes="open", m=0, h=400, socks=None, ear=False, one=False):
    """ep029: Pip in his mint moon pajamas. socks = colour on both feet ('one' = only one sock on);
    ear=True = a red heart sock flopped over his left ear (funny moment)."""
    im = puppy(eyes=eyes, m=m, h=1000, costume="pajamas")
    im = im.resize((900, 1000), Image.LANCZOS) if im.size != (900, 1000) else im.copy()
    if socks:
        _foot_socks(im, [(350, 950, 85, 44), (550, 950, 85, 44)], socks, both=not one)
    if ear:
        sk = _sock_img("red", 0.95).rotate(-160, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(sk, (40, 140))
    return finish(im, (int(h * 900 / 1000), h))


def kit_socks(eyes="open", m=0, h=420, socks="red", stretch=False):
    """ep029: Mimi Kitten in cosy socks (red hearts). stretch=True = big kitten stretch, paws up high."""
    im = kitten(eyes=eyes, m=m, h=1000)
    im = im.resize((900, 1000), Image.LANCZOS) if im.size != (900, 1000) else im.copy()
    _foot_socks(im, [(355, 950, 80, 42), (545, 950, 80, 42)], socks)
    if stretch:
        d = ImageDraw.Draw(im)
        F = (250, 236, 222, 255)
        for side in (-1, 1):
            d.line([(450 + side * 150, 720), (450 + side * 330, 180)], fill=OUT, width=96)
            d.line([(450 + side * 150, 720), (450 + side * 330, 180)], fill=F, width=80)
            E(d, 450 + side * 335, 160, 52, 52, F, w=7)
        # redraw the head over the arms' base
    return finish(im, (int(h * 900 / 1000), h))


def _cosy_kitchen(W, H, ground, rnd):
    """ep029: Mimi's cottage kitchen at night: butter-yellow wall with little flowers, a blue checked lower
    wall, a round window with gently falling snow + the moon, a shelf with three mugs and a plant, a
    hanging lamp with a warm glow, a little round table (right) with a checked cloth — cups stand ON the
    table at x≈0.80 y=0.66 landscape / x=0.76 y=0.585 vertical (scale 1.0). Wooden floor; centre kept clear."""
    L = W > H
    im = grad(W, H, (255, 236, 175), (255, 222, 160))
    d = ImageDraw.Draw(im)
    for i in range(int(60 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * 0.05, H * (ground - 0.22))
        r = H * 0.006
        for a in range(5):
            ang = a * 2 * math.pi / 5
            d.ellipse([x + math.cos(ang) * r * 1.4 - r, y + math.sin(ang) * r * 1.4 - r, x + math.cos(ang) * r * 1.4 + r, y + math.sin(ang) * r * 1.4 + r], fill=(255, 210, 200))
        d.ellipse([x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8], fill=(255, 245, 210))
    # blue checked lower wall
    wy = H * (ground - 0.2)
    d.rectangle([0, wy, W, H * ground], fill=(200, 225, 250))
    cs = H * 0.035
    for i in range(int(W / cs) + 1):
        for j in range(int((H * ground - wy) / cs) + 1):
            if (i + j) % 2 == 0:
                d.rectangle([i * cs, wy + j * cs, (i + 1) * cs, min(H * ground, wy + (j + 1) * cs)], fill=(170, 205, 245))
    d.rectangle([0, wy - 10, W, wy + 6], fill=(255, 250, 240))
    # round window with snow + moon
    cx, cy = W * (0.42 if L else 0.5), H * (0.3 if L else 0.25)
    r = H * (0.15 if L else 0.1)
    d.ellipse([cx - r - 22, cy - r - 22, cx + r + 22, cy + r + 22], fill=(255, 250, 240), outline=OUT, width=5)
    win = grad(int(2 * r), int(2 * r), (40, 46, 110), (110, 90, 165))
    mask = Image.new("L", win.size, 0)
    ImageDraw.Draw(mask).ellipse([0, 0, win.width - 1, win.height - 1], fill=255)
    im.paste(win, (int(cx - r), int(cy - r)), mask)
    d = ImageDraw.Draw(im)
    mx, my, mr = cx + r * 0.38, cy - r * 0.38, r * 0.22
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(255, 240, 170))
    d.ellipse([mx - mr * 0.4, my - mr * 1.1, mx + mr * 1.4, my + mr * 0.6], fill=(70, 66, 130))
    for _ in range(26):
        a, rr = rnd.uniform(0, 6.28), rnd.uniform(0, r * 0.9)
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        s = rnd.uniform(3, 6)
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 255, 255))
    d.chord([cx - r, cy + r * 0.55, cx + r, cy + r + 2], 0, 180, fill=(245, 248, 255))
    d.line([cx - r, cy, cx + r, cy], fill=(255, 250, 240), width=10)
    d.line([cx, cy - r, cx, cy + r], fill=(255, 250, 240), width=10)
    # shelf with mugs + plant (left)
    sx0, sx1 = W * (0.04 if L else 0.05), W * (0.24 if L else 0.36)
    sy = H * (0.36 if L else 0.45)
    d.rounded_rectangle([sx0, sy, sx1, sy + H * 0.018], 6, fill=(190, 140, 100), outline=OUT, width=4)
    mw = (sx1 - sx0) / 5
    for k, col in enumerate(((255, 150, 170), (130, 190, 245), (150, 215, 150))):
        x = sx0 + mw * (0.6 + k * 1.15)
        d.rounded_rectangle([x, sy - mw * 0.9, x + mw * 0.8, sy], 10, fill=col, outline=OUT, width=4)
        d.arc([x + mw * 0.6, sy - mw * 0.75, x + mw * 1.05, sy - mw * 0.25], 270, 90, fill=OUT, width=6)
    px = sx0 + mw * 4.3
    d.rounded_rectangle([px - mw * 0.35, sy - mw * 0.6, px + mw * 0.35, sy], 8, fill=(230, 140, 100), outline=OUT, width=4)
    for a in (-0.6, 0, 0.6):
        d.ellipse([px + a * mw * 0.6 - mw * 0.2, sy - mw * 1.3, px + a * mw * 0.6 + mw * 0.2, sy - mw * 0.55], fill=(110, 190, 110), outline=OUT, width=3)
    # hanging lamp with warm glow
    lx, ly = W * (0.72 if L else 0.78), H * (0.16 if L else 0.14)
    glow = Image.new("RGBA", (W, H), (255, 244, 200, 0))
    ImageDraw.Draw(glow).ellipse([lx - H * 0.2, ly - H * 0.08, lx + H * 0.2, ly + H * 0.28], fill=(255, 244, 200, 120))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
    d = ImageDraw.Draw(im)
    d.line([lx, 0, lx, ly], fill=OUT, width=4)
    lr = H * (0.06 if L else 0.04)
    d.pieslice([lx - lr, ly - lr * 0.4, lx + lr, ly + lr * 1.4], 180, 360, fill=(255, 140, 150), outline=OUT, width=5)
    d.ellipse([lx - lr * 0.3, ly + lr * 0.3, lx + lr * 0.3, ly + lr * 0.8], fill=(255, 245, 200))
    # wooden floor
    d.rectangle([0, H * ground, W, H], fill=(205, 150, 105))
    for k in range(1, 6):
        y = H * ground + (H - H * ground) * k / 6
        d.line([0, y, W, y], fill=(180, 128, 88), width=3)
    d.rectangle([0, H * ground - 8, W, H * ground + 4], fill=(246, 238, 226))
    # little round table (right) with a checked cloth
    tx = W * (0.80 if L else 0.76)
    ttop = H * (0.66 if L else 0.585)
    tr = W * (0.12 if L else 0.2)
    for s in (-1, 1):
        d.rounded_rectangle([tx + s * tr * 0.55 - 9, ttop, tx + s * tr * 0.55 + 9, H * ground + 4], 6, fill=(170, 115, 80), outline=OUT, width=3)
    clr = [(tx - tr, ttop), (tx + tr, ttop), (tx + tr * 1.05, ttop + H * 0.09), (tx - tr * 1.05, ttop + H * 0.09)]
    d.polygon(clr, fill=(255, 255, 255), outline=OUT)
    cs2 = tr / 5
    for i in range(10):
        for j in range(3):
            if (i + j) % 2 == 0:
                x0 = tx - tr + i * cs2
                d.rectangle([x0, ttop + j * H * 0.03, x0 + cs2, ttop + (j + 1) * H * 0.03], fill=(255, 160, 175))
    d.ellipse([tx - tr, ttop - H * 0.015, tx + tr, ttop + H * 0.015], fill=(255, 240, 235), outline=OUT, width=4)
    return im


CHARS.update({
    "pip_pj_cold": dict(fn=pup_pj, kw=dict(), h=0.40),
    "pip_sockear": dict(fn=pup_pj, kw=dict(ear=True), h=0.40),
    "pip_onesock": dict(fn=pup_pj, kw=dict(socks="blue", one=True), h=0.40),
    "pip_socks": dict(fn=pup_pj, kw=dict(socks="blue"), h=0.40),
    "mimi_socks": dict(fn=kit_socks, kw=dict(), h=0.40),
    "mimi_stretch": dict(fn=kit_socks, kw=dict(stretch=True), h=0.40),
    "sock_red": dict(fn=sock, kw=dict(col="red"), h=0.15),
    "sock_blue": dict(fn=sock, kw=dict(col="blue"), h=0.15),
    "sock_yellow": dict(fn=sock, kw=dict(col="yellow"), h=0.15),
    "sock_green": dict(fn=sock, kw=dict(col="green"), h=0.15),
    "sock_basket": dict(fn=sock_basket, kw=dict(), h=0.17),
    "milk_cup": dict(fn=milk_cup, kw=dict(), h=0.10),
})


# ---------------------------------------------------------------- ep030: Five Little Snowflakes (Honey's snowy garden)
def waterdrop(eyes="open", m=0, h=150):
    """A shiny little water drop (a melted snowflake) with a happy face."""
    W, H = 400, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    BL = (140, 200, 250, 255)
    d.polygon([(200, 20), (60, 300), (340, 300)], fill=OUT)
    E(d, 200, 340, 150, 150, BL, w=10)
    d.polygon([(200, 36), (70, 300), (330, 300)], fill=BL)
    E(d, 140, 300, 26, 40, (235, 248, 255, 255), w=0)
    eye(d, 155, 345, 18, eyes)
    eye(d, 245, 345, 18, eyes)
    mouth(d, 200, 400, 1.0, m)
    return finish(im, (int(h * W / H), h))


def _snowy_garden(W, H, ground, rnd):
    """ep030: Honey's cottage garden covered in fresh snow on a soft, snowy late morning: pale lavender-grey
    sky with big soft clouds, snowy far hills, Honey's cottage (left) with a thick snow roof, a glowing
    window and an icicle-free porch, a snow-capped picket fence, a snowy evergreen bush pair, a little red
    sled leaning on the fence (right of centre), a snowy bird bath (right) and soft blue snow shadows.
    Centre front stays clear. Use with "snow": true for falling flakes."""
    L = W > H
    im = grad(W, H, (196, 200, 232), (244, 240, 250))
    d = ImageDraw.Draw(im)
    for cx, cy, s in ((0.1, 0.07, 1.2), (0.42, 0.04, 1.4), (0.74, 0.1, 1.2), (0.95, 0.03, 0.9)):
        cloud(d, W * cx, H * cy * (1 if L else 0.8), min(W, H) / 1000 * s, (252, 250, 255))
    hills(d, W, H, ground - 0.16, 0.06, (228, 230, 246), 41)
    hills(d, W, H, ground - 0.07, 0.03, (240, 242, 252), 43)
    # cottage (left) with a thick snow roof
    cx0, cx1 = (W * 0.015, W * 0.25) if L else (W * -0.04, W * 0.36)
    top = H * (ground - (0.36 if L else 0.21))
    cw = cx1 - cx0
    d.rectangle([cx0 + cw * 0.62, top - H * (0.17 if L else 0.1), cx0 + cw * 0.76, top], fill=(190, 120, 100), outline=OUT, width=5)
    d.ellipse([cx0 + cw * 0.6, top - H * (0.19 if L else 0.115), cx0 + cw * 0.78, top - H * (0.15 if L else 0.09)], fill=(255, 255, 255), outline=(170, 185, 225), width=3)
    peak = top - H * (0.13 if L else 0.08)
    d.polygon([(cx0 - cw * 0.08, top + H * 0.01), (cx0 + cw * 0.5, peak), (cx1 + cw * 0.08, top + H * 0.01)], fill=(205, 105, 95), outline=OUT, width=6)
    d.polygon([(cx0 - cw * 0.1, top + H * 0.012), (cx0 + cw * 0.5, peak - H * 0.02), (cx1 + cw * 0.1, top + H * 0.012),
               (cx1 + cw * 0.02, top + H * 0.03), (cx0 + cw * 0.5, peak + H * 0.03), (cx0 - cw * 0.02, top + H * 0.03)], fill=(255, 255, 255), outline=(170, 185, 225))
    for k in range(7):
        xx = cx0 - cw * 0.06 + k * (cw * 1.12) / 6
        d.ellipse([xx - 14, top + H * 0.018, xx + 14, top + H * 0.018 + 26], fill=(255, 255, 255))
    d.rectangle([cx0, top + H * 0.03, cx1, H * ground], fill=(255, 238, 212), outline=OUT, width=6)
    dx0, dx1 = cx0 + cw * 0.56, cx0 + cw * 0.86
    d.rounded_rectangle([dx0, H * ground - (H * 0.2 if L else H * 0.12), dx1, H * ground], 30, fill=(110, 160, 220), outline=OUT, width=5)
    d.ellipse([dx1 - cw * 0.08, H * ground - H * (0.1 if L else 0.06), dx1 - cw * 0.04, H * ground - H * (0.1 if L else 0.06) + cw * 0.04], fill=(255, 215, 90))
    wx0, wx1 = cx0 + cw * 0.12, cx0 + cw * 0.44
    wy0 = top + H * (0.07 if L else 0.045)
    wy1 = wy0 + (wx1 - wx0) * 0.9
    g = Image.new("RGBA", (W, H), (255, 220, 130, 0))
    ImageDraw.Draw(g).ellipse([wx0 - cw * 0.15, wy0 - cw * 0.15, wx1 + cw * 0.15, wy1 + cw * 0.15], fill=(255, 220, 130, 90))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(25)))
    d = ImageDraw.Draw(im)
    d.rectangle([wx0, wy0, wx1, wy1], fill=(255, 222, 140), outline=OUT, width=5)
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=OUT, width=4)
    d.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], fill=OUT, width=4)
    d.rounded_rectangle([wx0 - 10, wy1 - 4, wx1 + 10, wy1 + 16], 8, fill=(255, 255, 255), outline=(170, 185, 225), width=3)
    # snow-capped picket fence
    fy0, fy1 = H * (ground - (0.12 if L else 0.075)), H * (ground - 0.005)
    fx0 = cx1 + W * 0.01
    fx1 = W * (0.84 if L else 0.8)
    d.rectangle([fx0, fy0 + (fy1 - fy0) * 0.3, fx1, fy0 + (fy1 - fy0) * 0.42], fill=(250, 250, 255), outline=OUT, width=3)
    d.rectangle([fx0, fy0 + (fy1 - fy0) * 0.66, fx1, fy0 + (fy1 - fy0) * 0.78], fill=(250, 250, 255), outline=OUT, width=3)
    step = W * (0.035 if L else 0.06)
    x = fx0
    while x < fx1:
        pw = step * 0.5
        d.polygon([(x, fy1), (x, fy0 + pw * 0.5), (x + pw / 2, fy0), (x + pw, fy0 + pw * 0.5), (x + pw, fy1)], fill=(255, 250, 240), outline=OUT, width=3)
        d.ellipse([x - 4, fy0 - pw * 0.25, x + pw + 4, fy0 + pw * 0.35], fill=(255, 255, 255), outline=(170, 185, 225), width=2)
        x += step
    # little red sled leaning on the fence
    sx = W * (0.6 if L else 0.62)
    sh, sw = H * (0.1 if L else 0.065), W * (0.03 if L else 0.05)
    d.rounded_rectangle([sx - sw, fy1 - sh, sx + sw, fy1], 16, fill=(230, 80, 80), outline=OUT, width=5)
    for k in (0.3, 0.55, 0.8):
        d.line([(sx - sw + 8, fy1 - sh * k), (sx + sw - 8, fy1 - sh * k)], fill=(250, 150, 150), width=5)
    d.ellipse([sx - sw - 4, fy1 - sh - 14, sx + sw + 4, fy1 - sh + 12], fill=(255, 255, 255), outline=(170, 185, 225), width=2)
    # snowy round evergreen bushes
    for (bx, sc) in (((0.33 if L else 0.4), 1.0), ((0.76 if L else 0.7), 0.85)):
        bxx, byy = W * bx, H * (ground - 0.005)
        r = H * 0.05 * sc * (1 if L else 0.7)
        for (ox, oy, rr) in ((-1.1, 0, 0.8), (0, -0.45, 1.0), (1.1, 0, 0.8)):
            d.ellipse([bxx + ox * r - rr * r, byy + oy * r - rr * r, bxx + ox * r + rr * r, byy + oy * r + rr * r], fill=(95, 160, 125), outline=OUT, width=3)
        for (ox, oy, rr) in ((-1.15, -0.45, 0.55), (0, -1.05, 0.7), (1.15, -0.45, 0.55)):
            d.chord([bxx + ox * r - rr * r, byy + oy * r - rr * r * 0.7, bxx + ox * r + rr * r, byy + oy * r + rr * r * 0.9], 180, 360, fill=(255, 255, 255))
    # snowy bird bath (right)
    bbx = W * (0.92 if L else 0.88)
    bt = H * (ground - (0.17 if L else 0.11))
    pw = W * (0.012 if L else 0.02)
    d.rectangle([bbx - pw, bt, bbx + pw, H * ground], fill=(200, 200, 215), outline=OUT, width=4)
    d.rounded_rectangle([bbx - pw * 3, H * ground - H * 0.02, bbx + pw * 3, H * ground + 4], 8, fill=(200, 200, 215), outline=OUT, width=4)
    d.chord([bbx - pw * 6, bt - H * 0.03, bbx + pw * 6, bt + H * 0.03], 0, 180, fill=(200, 200, 215), outline=OUT, width=4)
    d.ellipse([bbx - pw * 6.4, bt - H * 0.045, bbx + pw * 6.4, bt + H * 0.012], fill=(255, 255, 255), outline=(170, 185, 225), width=3)
    # snowy ground with soft blue shadows and sparkles
    d.rectangle([0, H * ground, W, H], fill=(250, 251, 255))
    hills(d, W, H, ground + 0.004, 0.01, (250, 251, 255), 47)
    for k in range(7):
        xx, yy = W * rnd.uniform(0.03, 0.97), H * rnd.uniform(ground + 0.03, 0.97)
        rx = W * rnd.uniform(0.05, 0.12)
        d.ellipse([xx - rx, yy - H * 0.01, xx + rx, yy + H * 0.012], fill=(226, 230, 248))
    for i in range(int(150 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * (ground - 0.06), H)
        r = rnd.uniform(1.5, 3.2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 212, 245))
        if i % 9 == 0:
            d.line([(x - 10, y), (x + 10, y)], fill=(215, 225, 255), width=3)
            d.line([(x, y - 10), (x, y + 10)], fill=(215, 225, 255), width=3)
    return im


CHARS.update({
    "pip_flakenose": dict(fn=puppy, kw=dict(costume="flakenose"), h=0.40),
    "pip_nosedrip": dict(fn=puppy, kw=dict(costume="drip"), h=0.40),
    "lulu_mittflake": dict(fn=lamb, kw=dict(costume="mittflake"), h=0.40),
    "waterdrop": dict(fn=waterdrop, kw=dict(), h=0.07),
})


# ---------------------------------------------------------------- ep031: Pip and Dotty's Snow Shapes
def _pine_clearing(W, H, ground, rnd):
    """ep031: a sunny snowy clearing among pine trees on a warm peach-pink winter afternoon - a shape-hunt
    setting: big round low sun (circle), triangle pine trees left/right (triangles), a little square wooden
    birdhouse with a round door on a post (square + circle, x=0.86 landscape / 0.84 vertical), round snowy
    bushes on the far hill. Centre front stays clear for snowballs, snow blocks and the snow castle."""
    L = W > H
    im = grad(W, H, (150, 190, 245), (255, 214, 205))
    d = ImageDraw.Draw(im)
    sx, sy = W * (0.62 if L else 0.62), H * (0.2 if L else 0.17)
    glow = Image.new("RGBA", (W, H), (255, 240, 200, 0))
    gr = min(W, H) * 0.2
    ImageDraw.Draw(glow).ellipse([sx - gr, sy - gr, sx + gr, sy + gr], fill=(255, 235, 190, 120))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(45)))
    d = ImageDraw.Draw(im)
    sr = min(W, H) * 0.075
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 222, 140), outline=(250, 180, 110), width=6)
    for cx, cy, s in ((0.08, 0.1, 1.0), (0.3, 0.05, 0.8), (0.78, 0.08, 0.9)):
        cloud(d, W * cx, H * cy * (1 if L else 0.85), min(W, H) / 1100 * s, (255, 246, 250))
    hills(d, W, H, ground - 0.16, 0.05, (232, 222, 245), 21)
    for k in range(8 if L else 4):   # round snowy bushes on the far hill
        bx = W * (0.08 + k * (0.12 if L else 0.25))
        by = H * (ground - 0.14) + math.sin(k * 2.1) * H * 0.008
        r = W * (0.028 if L else 0.05)
        d.ellipse([bx - r, by - r * 0.85, bx + r, by + r * 0.55], fill=(110, 170, 150), outline=OUT, width=3)
        d.ellipse([bx - r * 0.8, by - r * 0.92, bx + r * 0.8, by - r * 0.25], fill=(255, 255, 255))
        for dx in (-0.45, 0.1, 0.5):
            d.ellipse([bx + dx * r - r * 0.1, by + r * 0.05, bx + dx * r + r * 0.1, by + r * 0.25], fill=(235, 110, 120))
    hills(d, W, H, ground - 0.07, 0.03, (246, 244, 252), 13)

    def pine(x, base, s):
        hh, ww = H * 0.30 * s * (1 if L else 0.6), W * 0.065 * s * (1 if L else 1.7)
        d.rectangle([x - ww * 0.13, base - hh * 0.12, x + ww * 0.13, base], fill=(140, 95, 75), outline=OUT, width=4)
        for k in range(3):
            t0 = base - hh * (0.12 + k * 0.27)
            wk = ww * (1 - k * 0.24)
            top = t0 - hh * 0.42
            d.polygon([(x - wk, t0), (x, top), (x + wk, t0)], fill=(70, 150, 120), outline=OUT, width=4)
            d.polygon([(x - wk * 0.5, top + (t0 - top) * 0.45), (x, top), (x + wk * 0.5, top + (t0 - top) * 0.45),
                       (x, top + (t0 - top) * 0.36)], fill=(255, 255, 255))
            d.ellipse([x - wk * 0.95, t0 - H * 0.012, x + wk * 0.95, t0 + H * 0.008], fill=(255, 255, 255))
    for (x, s) in (((0.25, 0.5), (0.36, 0.42), (0.7, 0.45)) if L else ((0.3, 0.45), (0.68, 0.42))):
        pine(W * x, H * (ground - 0.08), s)
    for (x, s) in (((0.05, 1.2), (0.16, 0.9)) if L else ((0.07, 1.1),)):
        pine(W * x, H * (ground + 0.01), s)
    # square birdhouse with a round door on a post (right)
    bx = W * (0.86 if L else 0.84)
    pw = W * (0.008 if L else 0.014)
    top = H * (ground - (0.36 if L else 0.24))
    bs = W * (0.05 if L else 0.085)
    d.rectangle([bx - pw, top + bs, bx + pw, H * (ground + 0.005)], fill=(150, 105, 80), outline=OUT, width=3)
    d.rectangle([bx - bs / 2, top, bx + bs / 2, top + bs], fill=(250, 180, 120), outline=OUT, width=4)
    d.polygon([(bx - bs * 0.7, top + 2), (bx, top - bs * 0.55), (bx + bs * 0.7, top + 2)], fill=(220, 90, 90), outline=OUT, width=4)
    d.polygon([(bx - bs * 0.72, top + 2), (bx, top - bs * 0.57), (bx + bs * 0.72, top + 2), (bx + bs * 0.5, top - bs * 0.1),
               (bx, top - bs * 0.42), (bx - bs * 0.5, top - bs * 0.1)], fill=(255, 255, 255))
    rr = bs * 0.17
    d.ellipse([bx - rr, top + bs * 0.4 - rr, bx + rr, top + bs * 0.4 + rr], fill=(90, 60, 70))
    d.rectangle([bx - bs * 0.3, top + bs * 0.72, bx + bs * 0.3, top + bs * 0.78], fill=(150, 105, 80))
    # snowy ground with soft blue shadows and sparkles
    d.rectangle([0, H * ground, W, H], fill=(252, 251, 255))
    hills(d, W, H, ground + 0.004, 0.01, (252, 251, 255), 31)
    for k in range(7):
        xx, yy = W * rnd.uniform(0.03, 0.97), H * rnd.uniform(ground + 0.03, 0.97)
        rx = W * rnd.uniform(0.05, 0.12)
        d.ellipse([xx - rx, yy - H * 0.01, xx + rx, yy + H * 0.012], fill=(232, 228, 250))
    for i in range(int(150 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * (ground - 0.06), H)
        r = rnd.uniform(1.5, 3.2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(210, 205, 245))
        if i % 9 == 0:
            d.line([(x - 10, y), (x + 10, y)], fill=(220, 215, 255), width=3)
            d.line([(x, y - 10), (x, y + 10)], fill=(220, 215, 255), width=3)
    return im


def _snow_square(d, x0, y0, s, sparkle=True):
    d.rounded_rectangle([x0, y0, x0 + s, y0 + s], int(s * 0.08), fill=(250, 252, 255, 255), outline=SNOWB, width=9)
    d.rectangle([x0 + 8, y0 + s * 0.72, x0 + s - 8, y0 + s - 8], fill=SNOWS)
    E(d, x0 + s * 0.28, y0 + s * 0.22, s * 0.12, s * 0.07, (255, 255, 255, 255), w=0)
    if sparkle:
        x, y, k = x0 + s * 0.72, y0 + s * 0.35, s * 0.05
        d.line([(x - k, y), (x + k, y)], fill=(170, 205, 250, 255), width=4)
        d.line([(x, y - k), (x, y + k)], fill=(170, 205, 250, 255), width=4)


def _snow_tri(d, cx, base, w, h):
    d.polygon([(cx - w / 2, base), (cx, base - h), (cx + w / 2, base)], fill=(250, 252, 255, 255), outline=SNOWB, width=9)
    d.polygon([(cx - w / 2 + 14, base - 6), (cx - w * 0.3, base - h * 0.32), (cx + w * 0.3, base - h * 0.32), (cx + w / 2 - 14, base - 6)], fill=SNOWS)
    d.line([(cx - w * 0.1, base - h * 0.78), (cx - w * 0.22, base - h * 0.5)], fill=(255, 255, 255, 255), width=10)


def snowblock(eyes="open", m=0, h=150):
    """A square snow block (four sides all the same), packed in a square box; scale 1.0-1.4."""
    W, H = 420, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _snow_square(ImageDraw.Draw(im), 20, 20, 380)
    return finish(im, (int(h * W / H), h))


def snowroof(eyes="open", m=0, h=150):
    """A triangle of packed snow (three sides, three pointy corners) - the snow castle's roof."""
    W, H = 520, 440
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _snow_tri(ImageDraw.Draw(im), 260, 425, 490, 405)
    return finish(im, (int(h * W / H), h))


def box_mold(eyes="open", m=0, h=150):
    """A little red square sand-box style mould with a handle (Mama's), for packing square snow blocks."""
    W, H = 460, 440
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.arc([110, 10, 350, 210], 180, 360, fill=OUT, width=26)
    d.arc([110, 10, 350, 210], 180, 360, fill=(255, 210, 90, 255), width=14)
    d.rounded_rectangle([40, 100, 420, 425], 26, fill=(235, 80, 85, 255), outline=OUT, width=9)
    d.rounded_rectangle([40, 100, 420, 150], 20, fill=(250, 120, 120, 255), outline=OUT, width=7)
    E(d, 230, 290, 60, 60, (255, 225, 110, 255), w=6)
    return finish(im, (int(h * W / H), h))


def snowcastle(eyes="open", m=0, h=150, stage=4):
    """The friends' little snow castle, built from shapes. stage 1 = three square blocks in a row,
    2 = + one square block on top (a tower), 3 = + a triangle roof, 4 = + round snowball windows,
    a round door and a star snowflake on the very top. Not alive: no voice."""
    W, H = 1000, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 290
    y1 = H - 20 - s
    for k in range(3):
        _snow_square(d, 65 + k * s, y1, s, sparkle=(k != 1))
    if stage >= 2:
        _snow_square(d, 65 + s, y1 - s, s)
    if stage >= 3:
        _snow_tri(d, 65 + s * 1.5, y1 - s + 6, s * 1.25, s * 0.95)
    if stage >= 4:
        for k in (0, 2):
            cx, cy = 65 + k * s + s / 2, y1 + s * 0.42
            E(d, cx, cy, s * 0.17, s * 0.17, (165, 205, 250, 255), ol=SNOWB, w=7)
            E(d, cx - s * 0.05, cy - s * 0.06, s * 0.05, s * 0.04, (255, 255, 255, 255), w=0)
        d.chord([65 + s * 1.5 - s * 0.24, y1 + s * 0.35, 65 + s * 1.5 + s * 0.24, y1 + s * 1.3], 180, 360, fill=(150, 185, 240, 255), outline=SNOWB, width=7)
        E(d, 65 + s * 1.5, y1 - s * 0.5, s * 0.15, s * 0.15, (165, 205, 250, 255), ol=SNOWB, w=7)
        _flake(d, 65 + s * 1.5, y1 - s * 1.98, 62, col=(255, 255, 255, 255), w=10)
    return finish(im, (int(h * W / H), h))


_puppy_base = puppy


def puppy(eyes="open", m=0, h=400, costume=None):
    """Wraps the ep023-ep030 puppy: costume "snowhead" = Pip's cosy outfit with a big round snowball sitting
    on top of his red hat (ep031 funny moment: 'a circle on my head!')."""
    if costume != "snowhead":
        return _puppy_base(eyes=eyes, m=m, h=h, costume=costume)
    base = _puppy_base(eyes=eyes, m=m, h=1000, costume="cosy")
    W, H = 900, 1250
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.alpha_composite(base, (0, 250))
    d = ImageDraw.Draw(im)
    E(d, 450, 205, 190, 185, (250, 252, 255, 255), ol=SNOWB, w=9)
    d.chord([262, 22, 638, 392], 20, 160, fill=SNOWS)
    E(d, 390, 140, 50, 36, (255, 255, 255, 255), w=0)
    for (x, y, r) in ((240, 330, 26), (660, 340, 22), (300, 400, 16)):
        E(d, x, y, r, r, (255, 255, 255, 255), ol=SNOWB, w=5)
    return finish(im, (int(h * W / H), h))


for _c in CHARS.values():
    if _c["fn"] is _puppy_base:
        _c["fn"] = puppy

CHARS.update({
    "pip_snowhead": dict(fn=puppy, kw=dict(costume="snowhead"), h=0.50),
    "snowblock": dict(fn=snowblock, kw=dict(), h=0.10),
    "snowroof": dict(fn=snowroof, kw=dict(), h=0.10),
    "box_mold": dict(fn=box_mold, kw=dict(), h=0.10),
    "snowcastle1": dict(fn=snowcastle, kw=dict(stage=1), h=0.30),
    "snowcastle2": dict(fn=snowcastle, kw=dict(stage=2), h=0.30),
    "snowcastle3": dict(fn=snowcastle, kw=dict(stage=3), h=0.30),
    "snowcastle": dict(fn=snowcastle, kw=dict(stage=4), h=0.30),
})


# ---------------------------------------------------------------- ep032: Lulu Lamb's Quiet Snowy Night
# Window circles (cx, cy, r) in pixels-as-fractions for the render "winsnow" option (snow falling only
# inside the round attic window): key = (bg, vertical)
WIN_SNOW = {("snow_attic", False): (0.74, 0.37, 0.20 * 1080 / 1920), ("snow_attic", True): (0.5, 0.235, 0.27)}
QUILT, QUILT2 = (205, 190, 245, 255), (226, 216, 252, 255)


def _snow_attic(W, H, ground, rnd):
    """ep032: Honey's cosy attic bedroom on a snowy night (Lulu's sleepover). Soft periwinkle wall under a
    sloped wooden ceiling, a big ROUND attic window with a snowy night outside (snowy roofs + pines, flakes;
    Moon fits at x=0.74 y=0.47 scale 0.5 landscape / x=0.5 y=0.31 scale 0.45 vertical; Ollie stands on the
    sill at x=0.74 y=0.585 scale 0.5 landscape / x=0.5 y=0.425 scale 0.42 vertical), a star garland, a warm
    lantern on a little table, wooden floor and a round rug, and a big cosy bed whose fluffy lavender star quilt
    is a FOREGROUND layer: friends sit IN it at x 0.24/0.42 y=0.88 scale 0.9 landscape, x 0.32/0.68 y=0.76
    scale 0.8 vertical. Standing friends go on the rug at x 0.6-0.95 landscape (vertical: use another bg)."""
    L = W > H
    stars = []
    im = grad(W, H, (118, 128, 196), (172, 168, 226))
    d = ImageDraw.Draw(im)
    for i in range(int(60 * W * H / (1920 * 1080))):  # tiny wallpaper stars
        x, y = rnd.uniform(0, W), rnd.uniform(H * 0.05, H * (ground - 0.03))
        d.polygon(star_pts(x, y, H * 0.008), fill=(196, 196, 240))
    # sloped ceiling (wood) in both top corners
    sl = (0.32, 0.48) if L else (0.42, 0.20)
    for s in (0, 1):
        x0 = 0 if s == 0 else W
        xa = W * sl[0] if s == 0 else W * (1 - sl[0])
        d.polygon([(x0, 0), (xa, 0), (x0, H * sl[1])], fill=(196, 150, 120))
        for k in range(1, 5):
            f = k / 5
            d.line([(x0 + (xa - x0) * f, 0), (x0, H * sl[1] * f)], fill=(176, 130, 100), width=4)
        d.line([(xa, 0), (x0, H * sl[1])], fill=(140, 96, 76), width=max(14, int(W * 0.009)))
    # star garland (landscape only - the round window fills the top in vertical)
    gy = H * (0.07 if L else -1.0)
    pts = [(W * (sl[0] - 0.02) + k * (W * (1 - 2 * sl[0] + 0.04)) / 8, gy + math.sin(k * math.pi / 8 * 2) * 0 + (H * 0.035 if k % 2 else 0)) for k in range(9)]
    d.line(pts, fill=(245, 235, 220), width=4)
    for k, (x, y) in enumerate(pts[1:-1]):
        d.polygon(star_pts(x, y + H * 0.02, H * 0.022), fill=((255, 215, 90), (255, 180, 200), (170, 220, 255))[k % 3], outline=OUT)
    # round window with a snowy night outside
    cx, cy = W * (0.74 if L else 0.5), H * (0.37 if L else 0.235)
    r = H * 0.20 if L else W * 0.27
    win = grad(int(2 * r), int(2 * r), (30, 40, 105), (110, 98, 178))
    wd = ImageDraw.Draw(win)
    R = 2 * r
    hills(wd, int(R), int(R), 0.80, 0.04, (236, 240, 252), 5)
    for (px, s) in ((0.2, 1.0), (0.78, 0.8)):  # snowy pines
        x, base, hh = R * px, R * 0.86, R * 0.36 * s
        for k in range(3):
            t0 = base - hh * k * 0.28
            wk = R * 0.11 * s * (1 - k * 0.22)
            wd.polygon([(x - wk, t0), (x, t0 - hh * 0.42), (x + wk, t0)], fill=(70, 120, 130))
            wd.polygon([(x - wk * 0.45, t0 - hh * 0.22), (x, t0 - hh * 0.42), (x + wk * 0.45, t0 - hh * 0.22)], fill=(250, 252, 255))
    wd.polygon([(R * 0.36, R * 0.84), (R * 0.36, R * 0.68), (R * 0.5, R * 0.56), (R * 0.64, R * 0.68), (R * 0.64, R * 0.84)], fill=(240, 200, 170))
    wd.polygon([(R * 0.31, R * 0.70), (R * 0.5, R * 0.52), (R * 0.69, R * 0.70)], fill=(252, 252, 255))
    wd.rectangle([R * 0.46, R * 0.70, R * 0.54, R * 0.78], fill=(255, 220, 130))
    wd.rectangle([0, R * 0.84, R, R], fill=(244, 246, 255))
    for i in range(40):
        x, y = rnd.uniform(0, R), rnd.uniform(0, R * 0.8)
        rr = rnd.uniform(2, 5)
        wd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255))
    mask = Image.new("L", win.size, 0)
    ImageDraw.Draw(mask).ellipse([0, 0, win.width - 1, win.height - 1], fill=255)
    fr = (255, 246, 232)
    d.ellipse([cx - r - 26, cy - r - 26, cx + r + 26, cy + r + 26], fill=fr, outline=OUT, width=5)
    im.paste(win, (int(cx - r), int(cy - r)), mask)
    d = ImageDraw.Draw(im)
    d.line([cx, cy - r, cx, cy + r], fill=fr, width=12)
    d.line([cx - r, cy, cx + r, cy], fill=fr, width=12)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fr, width=10)
    # sill
    sw = r * 1.35
    d.rounded_rectangle([cx - sw, cy + r + 8, cx + sw, cy + r + H * (0.03 if L else 0.018)], 10, fill=fr, outline=OUT, width=4)
    for _ in range(10):  # twinkles in the night sky of the window
        a, rr = rnd.uniform(0, 6.28), rnd.uniform(0, r * 0.75)
        stars.append((cx + math.cos(a) * rr, cy - abs(math.sin(a)) * rr * 0.9, rnd.uniform(1.5, 3.2), rnd.uniform(0, 6.28)))
    # floor + rug
    d.rectangle([0, H * ground, W, H], fill=(190, 142, 108))
    for k in range(1, 6):
        y = H * ground + (H - H * ground) * k / 6
        d.line([0, y, W, y], fill=(170, 124, 94), width=3)
    d.rectangle([0, H * ground - 10, W, H * ground + 6], fill=(246, 238, 226))
    if L:
        d.ellipse([W * 0.55, H * (ground - 0.005), W * 0.98, H * (ground + 0.1)], fill=(255, 214, 226), outline=(240, 190, 206), width=6)
    # lantern on a little round table
    lx = W * (0.05 if L else 0.08)
    ty = H * (ground - (0.16 if L else 0.08))
    tw = W * (0.035 if L else 0.06)
    d.rectangle([lx - 8, ty, lx + 8, H * ground], fill=(150, 105, 80))
    d.ellipse([lx - tw, ty - 12, lx + tw, ty + 12], fill=(200, 150, 115), outline=OUT, width=4)
    lh = H * (0.08 if L else 0.045)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([lx - lh * 2.2, ty - lh * 2.6, lx + lh * 2.2, ty + lh * 0.8], fill=(255, 215, 140, 110))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([lx - lh * 0.45, ty - lh, lx + lh * 0.45, ty - 6], 10, fill=(255, 226, 150), outline=OUT, width=4)
    d.rectangle([lx - lh * 0.55, ty - lh - 10, lx + lh * 0.55, ty - lh + 4], fill=(120, 90, 110))
    d.arc([lx - lh * 0.3, ty - lh * 1.35, lx + lh * 0.3, ty - lh * 0.95], 180, 360, fill=(120, 90, 110), width=5)
    # the bed: headboard + pillows here, fluffy quilt front in fg
    bx = W * (0.33 if L else 0.5)
    bw = W * (0.21 if L else 0.44)
    htop = H * (ground - (0.32 if L else 0.2))
    d.rounded_rectangle([bx - bw, htop, bx + bw, H * ground], 50, fill=(214, 160, 118), outline=OUT, width=6)
    d.rounded_rectangle([bx - bw * 0.85, htop + H * 0.03, bx + bw * 0.85, H * ground], 40, fill=(228, 180, 138))
    hx, hy, hr = bx, htop + H * (0.07 if L else 0.045), H * (0.03 if L else 0.02)
    d.ellipse([hx - hr * 1.9, hy - hr, hx - hr * 0.1, hy + hr * 0.8], fill=(255, 170, 190))
    d.ellipse([hx + hr * 0.1, hy - hr, hx + hr * 1.9, hy + hr * 0.8], fill=(255, 170, 190))
    d.polygon([(hx - hr * 1.85, hy), (hx, hy + hr * 2.0), (hx + hr * 1.85, hy)], fill=(255, 170, 190))
    for s in (-1, 1):
        px = bx + s * bw * 0.45
        py = H * (ground - (0.16 if L else 0.1))
        d.rounded_rectangle([px - bw * 0.36, py - H * 0.04, px + bw * 0.36, py + H * 0.03], 30, fill=(255, 252, 248), outline=OUT, width=5)
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    qt = H * (ground - (0.10 if L else 0.10))
    qb = H * (ground + (0.05 if L else 0.04))
    fd.rounded_rectangle([bx - bw - 10, qt, bx + bw + 10, qb], 40, fill=QUILT, outline=OUT, width=6)
    n = 7 if L else 6
    for k in range(n + 1):  # fluffy scalloped top edge
        x = bx - bw + k * 2 * bw / n
        rr = bw / n * 1.05
        fd.ellipse([x - rr, qt - rr * 0.55, x + rr, qt + rr * 0.6], fill=QUILT)
    fd.rectangle([bx - bw - 4, qt, bx + bw + 4, qt + H * 0.01], fill=QUILT)
    for k in range(n + 1):
        x = bx - bw + k * 2 * bw / n
        rr = bw / n * 1.05
        fd.arc([x - rr, qt - rr * 0.55, x + rr, qt + rr * 0.6], 190, 350, fill=OUT, width=5)
    fd.rounded_rectangle([bx - bw + 30, qt + H * 0.02, bx + bw - 30, qb - H * 0.02], 30, fill=QUILT2)
    rr2 = random.Random(32)
    for i in range(14 if L else 10):
        x, y = rr2.uniform(bx - bw + 50, bx + bw - 50), rr2.uniform(qt + H * 0.03, qb - H * 0.03)
        fd.polygon(star_pts(x, y, H * (0.014 if L else 0.009)), fill=(255, 255, 255))
    return im, fg, stars


def quilt_lump(eyes="open", m=0, h=150):
    """ep032 funny moment: a big fluffy lavender star-quilt mound. List it AFTER Lulu (placed lower) so she
    hides under the blanket and only her ears + bow peek out ('a blanket mountain!')."""
    W, H = 1100, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([20, 60, 1080, 1060], 180, 360, fill=QUILT, outline=OUT, width=9)
    d.rectangle([28, 545, 1072, 560], fill=QUILT)
    d.chord([90, 140, 1010, 980], 190, 350, fill=QUILT2)
    rnd = random.Random(8)
    for i in range(12):
        a = rnd.uniform(math.pi * 1.12, math.pi * 1.88)
        rr = rnd.uniform(0.35, 0.85)
        x, y = 550 + math.cos(a) * 500 * rr, 560 + math.sin(a) * 470 * rr
        d.polygon(star_pts(x, y, 26), fill=(255, 255, 255, 255))
    return finish(im, (int(h * W / H), h))


def lulu_night(eyes="open", m=0, h=400, flake=False):
    """ep032: Lulu Lamb in a soft blue nightcap with yellow stars and a floppy pompom tip (sleepover)."""
    base = lamb(eyes=eyes, m=m, h=1000)
    W, H = 900, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.alpha_composite(base)
    d = ImageDraw.Draw(im)
    CAP, CAP2 = (120, 160, 235, 255), (150, 185, 245, 255)
    d.polygon([(300, 250), (360, 120), (250, 40), (175, 95), (470, 150), (590, 250)], fill=CAP)
    d.polygon([(300, 255), (300, 200), (360, 110), (200, 60), (175, 100), (250, 90), (480, 140), (600, 250)], fill=CAP, outline=OUT, width=8)
    d.polygon([(330, 230), (380, 150), (470, 160), (560, 235)], fill=CAP2)
    for (x, y, r) in ((360, 200, 22), (470, 205, 20), (290, 110, 16), (420, 165, 14)):
        d.polygon(star_pts(x, y, r), fill=(255, 220, 90, 255), outline=OUT, width=3)
    d.rounded_rectangle([280, 235, 615, 290], 26, fill=(255, 252, 245, 255), outline=OUT, width=7)
    E(d, 180, 100, 48, 48, (255, 252, 245, 255), w=7)
    if flake:
        _flake(d, 450, 470, 46, w=9)
    return finish(im, (int(h * W / H), h))


_background_base = background


def background(kind, W, H):
    if kind == "snow_attic":
        return _snow_attic(W, H, 0.86 if W > H else 0.74, random.Random(7))
    return _background_base(kind, W, H)


CHARS.update({
    "lulu_night": dict(fn=lulu_night, kw=dict(), h=0.40),
    "lulu_night_flake": dict(fn=lulu_night, kw=dict(flake=True), h=0.40),
    "quilt_lump": dict(fn=quilt_lump, kw=dict(), h=0.20),
})


# ---------------------------------------------------------------- ep033: Pip and Honey Make a Bird Feeder
FEED_BRANCH = {False: 0.385, True: 0.355}   # top of the long low branch (landscape / vertical)


def _feeder_garden(W, H, ground, rnd):
    """ep033: Honey's back garden on a bright, crisp winter morning: pale blue sky with a soft sun, puffy
    clouds, snowy far hills, the side of Honey's cottage (left) with a big warm kitchen window, a snowy holly
    bush with red berries half hidden under the snow (x≈0.30 landscape / 0.22 vertical), and a big bare apple
    tree (right) with ONE long low branch where feeders hang and birds sit: branch top y=0.385 landscape
    (x 0.50-0.90) / y=0.355 vertical (x 0.28-0.92). Birds stand ON it (cast y = branch top). A hanging
    feeder (`feeder_hang`, h=0.16) hangs from it at y = branch + 0.16*scale. Snowy ground, centre front clear."""
    L = W > H
    im = grad(W, H, (160, 205, 250), (250, 236, 230))
    d = ImageDraw.Draw(im)
    sx, sy, sr = W * (0.36 if L else 0.62), H * (0.12 if L else 0.09), min(W, H) * 0.06
    halo = Image.new("RGBA", (W, H), (255, 245, 210, 0))
    ImageDraw.Draw(halo).ellipse([sx - sr * 2.6, sy - sr * 2.6, sx + sr * 2.6, sy + sr * 2.6], fill=(255, 245, 210, 140))
    im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 232, 150), outline=(250, 200, 120), width=5)
    for cx, cy, s in ((0.1, 0.08, 1.0), (0.58, 0.06, 0.9), (0.84, 0.15, 0.8)):
        cloud(d, W * cx, H * cy * (1 if L else 0.85), min(W, H) / 1050 * s, (255, 255, 255))
    hills(d, W, H, ground - 0.15, 0.05, (224, 230, 248), 13)
    hills(d, W, H, ground - 0.08, 0.03, (240, 244, 253), 17)
    # cottage side wall with a big warm kitchen window (left)
    cx1 = W * (0.2 if L else 0.2)
    top = H * (ground - (0.42 if L else 0.27))
    d.rectangle([-10, top, cx1, H * ground], fill=(255, 236, 214), outline=OUT, width=6)
    for k in range(1, 9):
        yy = top + (H * ground - top) * k / 9
        d.line([(0, yy), (cx1 - 4, yy)], fill=(245, 222, 196), width=3)
    d.polygon([(-20, top + 6), (cx1 + W * 0.03, top + 6), (cx1 + W * 0.01, top - H * 0.05), (-20, top - H * 0.05)], fill=(205, 105, 95), outline=OUT, width=5)
    d.rounded_rectangle([-20, top - H * 0.07, cx1 + W * 0.035, top - H * 0.035], 18, fill=(255, 255, 255), outline=(170, 185, 225), width=3)
    wx0, wx1 = cx1 * (0.16 if L else 0.1), cx1 * (0.84 if L else 0.9)
    wy0 = top + H * (0.06 if L else 0.035)
    wy1 = wy0 + (wx1 - wx0) * (0.95 if L else 0.9)
    g = Image.new("RGBA", (W, H), (255, 220, 130, 0))
    ImageDraw.Draw(g).rectangle([wx0 - 30, wy0 - 30, wx1 + 30, wy1 + 30], fill=(255, 220, 130, 90))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(25)))
    d = ImageDraw.Draw(im)
    d.rectangle([wx0, wy0, wx1, wy1], fill=(255, 224, 150), outline=OUT, width=6)
    d.rectangle([wx0 + 10, wy0 + 10, wx1 - 10, wy0 + (wy1 - wy0) * 0.28], fill=(250, 150, 160))   # curtain pelmet
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=OUT, width=5)
    d.line([(wx0, (wy0 + wy1) * 0.5 + 20), (wx1, (wy0 + wy1) * 0.5 + 20)], fill=OUT, width=5)
    d.rounded_rectangle([wx0 - 14, wy1 - 4, wx1 + 14, wy1 + 20], 8, fill=(255, 255, 255), outline=(170, 185, 225), width=3)
    # snowy holly bush with red berries peeking out of the snow
    hx, hy = W * (0.30 if L else 0.24), H * (ground + 0.002)
    r = H * (0.045 if L else 0.03)
    for (ox, oy, rr) in ((-1.2, 0, 0.85), (0, -0.5, 1.05), (1.2, 0, 0.85)):
        d.ellipse([hx + ox * r - rr * r, hy + oy * r - rr * r, hx + ox * r + rr * r, hy + oy * r + rr * r], fill=(70, 140, 95), outline=OUT, width=3)
    for (bx, by) in ((-1.3, -0.2), (-0.5, -0.1), (0.4, -0.3), (1.1, -0.05), (1.6, 0.1), (-0.1, 0.25)):
        d.ellipse([hx + bx * r - 9, hy + by * r - 9, hx + bx * r + 9, hy + by * r + 9], fill=(225, 50, 60), outline=OUT, width=2)
    for (ox, oy, rr) in ((-1.25, -0.5, 0.6), (0, -1.1, 0.8), (1.25, -0.5, 0.6)):
        d.chord([hx + ox * r - rr * r, hy + oy * r - rr * r * 0.7, hx + ox * r + rr * r, hy + oy * r + rr * r], 180, 360, fill=(255, 255, 255))
    # big bare apple tree (right) with one long low branch
    tx = W * (0.92 if L else 0.94)
    tb, tt = H * (ground + 0.005), H * (0.16 if L else 0.2)
    tw = W * (0.03 if L else 0.055)
    TR = (140, 100, 80)
    d.polygon([(tx - tw * 1.4, tb), (tx - tw * 0.6, tt), (tx + tw * 0.6, tt), (tx + tw * 1.4, tb)], fill=TR, outline=OUT)
    for (f, ang, ln) in ((0.9, -1.9, 0.13), (0.75, -2.5, 0.16), (0.95, -1.2, 0.12), (0.65, -2.9, 0.12)):
        y0 = tt + (tb - tt) * (1 - f) * 0.3
        L2 = H * ln * (1 if L else 0.6)
        x1, y1 = tx + math.cos(ang) * L2, y0 + math.sin(ang) * L2
        d.line([(tx, y0 + 20), (x1, y1)], fill=TR, width=max(5, int(tw * 0.4)))
        d.line([(tx, y0 + 12), (x1, y1 - 7)], fill=(255, 255, 255), width=max(3, int(tw * 0.18)))
    by = H * FEED_BRANCH[not L]
    bxl = W * (0.48 if L else 0.26)
    bw = H * (0.015 if L else 0.009)
    d.polygon([(tx, by - bw * 0.2), (bxl, by + bw * 0.3), (bxl, by + bw * 1.2), (tx, by + bw * 2.6)], fill=TR, outline=OUT)
    d.rounded_rectangle([bxl - 4, by - bw * 0.9, tx - tw * 0.5, by + bw * 0.4], 8, fill=(255, 255, 255))
    d.line([(bxl + (tx - bxl) * 0.35, by + bw), (bxl + (tx - bxl) * 0.3, by - H * 0.05)], fill=TR, width=max(4, int(bw * 0.8)))
    # snowy ground with blue shadows + sparkles
    d.rectangle([0, H * ground, W, H], fill=(250, 252, 255))
    hills(d, W, H, ground + 0.004, 0.01, (250, 252, 255), 9)
    for k in range(7):
        xx, yy = W * rnd.uniform(0.03, 0.97), H * rnd.uniform(ground + 0.03, 0.97)
        rx = W * rnd.uniform(0.05, 0.12)
        d.ellipse([xx - rx, yy - H * 0.01, xx + rx, yy + H * 0.012], fill=(226, 234, 250))
    for i in range(int(140 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * (ground - 0.06), H)
        rr = rnd.uniform(1.5, 3.2)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(195, 218, 250))
        if i % 9 == 0:
            d.line([(x - 10, y), (x + 10, y)], fill=(205, 228, 255), width=3)
            d.line([(x, y - 10), (x, y + 10)], fill=(205, 228, 255), width=3)
    return im


def _craft_kitchen(W, H, ground, rnd):
    """ep033: Honey's sunny cottage kitchen on a winter morning (craft time): mint wall with little yellow
    hearts, a big window with the snowy garden + bare apple tree outside, a shelf with jars, a hanging plant,
    and a low wooden craft table front-centre; props stand ON the table at y=0.74 landscape (x 0.36-0.64) /
    y=0.64 vertical (x 0.25-0.75). Friends stand behind/beside it on the floor (landscape x≤0.3 or ≥0.7)."""
    L = W > H
    im = grad(W, H, (196, 236, 222), (214, 244, 232))
    d = ImageDraw.Draw(im)
    for yy in range(0, int(H * ground), int(H * 0.09)):
        for xx in range(0, W, int(W * (0.07 if L else 0.13))):
            ox = (yy // int(H * 0.09)) % 2 * W * (0.035 if L else 0.065)
            d.polygon(_heart_pts(xx + ox, yy + H * 0.04, 10), fill=(255, 225, 120))
    # window with snowy garden
    wx0, wx1 = W * (0.3 if L else 0.15), W * (0.7 if L else 0.85)
    wy0, wy1 = H * (0.12 if L else 0.13), H * (0.52 if L else 0.40)
    d.rounded_rectangle([wx0 - 16, wy0 - 16, wx1 + 16, wy1 + 16], 20, fill=(255, 250, 240), outline=OUT, width=6)
    sky = grad(int(wx1 - wx0), int(wy1 - wy0), (165, 210, 250), (240, 245, 255))
    sd = ImageDraw.Draw(sky)
    sw, sh = sky.size
    hills(sd, sw, sh, 0.72, 0.06, (250, 252, 255), 4)
    sd.rectangle([0, sh * 0.78, sw, sh], fill=(250, 252, 255))
    tx = sw * 0.75
    sd.polygon([(tx - 14, sh * 0.8), (tx - 7, sh * 0.25), (tx + 7, sh * 0.25), (tx + 14, sh * 0.8)], fill=(140, 100, 80))
    sd.line([(tx, sh * 0.5), (sw * 0.35, sh * 0.42)], fill=(140, 100, 80), width=8)
    sd.line([(tx, sh * 0.47), (sw * 0.35, sh * 0.39)], fill=(255, 255, 255), width=4)
    sd.line([(tx, sh * 0.35), (sw * 0.95, sh * 0.2)], fill=(140, 100, 80), width=6)
    sd.ellipse([sw * 0.12, sh * 0.1, sw * 0.24, sh * 0.1 + sw * 0.12], fill=(255, 232, 150))
    im.alpha_composite(sky, (int(wx0), int(wy0)))
    d = ImageDraw.Draw(im)
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=(255, 250, 240), width=12)
    d.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], fill=(255, 250, 240), width=12)
    for side in (0, 1):  # pink curtains
        cx = wx0 - W * 0.04 if side == 0 else wx1 + W * 0.04
        d.rounded_rectangle([cx - W * (0.035 if L else 0.05), wy0 - 30, cx + W * (0.035 if L else 0.05), wy1 + 40], 30, fill=(250, 160, 175), outline=OUT, width=5)
    d.rounded_rectangle([wx0 - W * 0.09, wy0 - 46, wx1 + W * 0.09, wy0 - 24], 10, fill=(200, 150, 110), outline=OUT, width=4)
    d.rounded_rectangle([wx0 - 26, wy1 + 4, wx1 + 26, wy1 + 30], 8, fill=(220, 170, 125), outline=OUT, width=4)
    # shelf with jars (left) + hanging plant (right)
    shx0, shx1, shy = W * (0.02 if L else 0.04), W * (0.2 if L else 0.36), H * (0.26 if L else 0.5)
    d.rounded_rectangle([shx0, shy, shx1, shy + 18], 6, fill=(200, 150, 110), outline=OUT, width=4)
    for k, col in enumerate(((255, 200, 90), (240, 140, 120), (150, 200, 240))):
        jx = shx0 + (shx1 - shx0) * (0.2 + k * 0.3)
        jw, jh = W * (0.022 if L else 0.035), H * (0.07 if L else 0.045)
        d.rounded_rectangle([jx - jw, shy - jh, jx + jw, shy], 12, fill=col, outline=OUT, width=4)
        d.rounded_rectangle([jx - jw * 0.8, shy - jh - 14, jx + jw * 0.8, shy - jh + 2], 5, fill=(255, 250, 240), outline=OUT, width=3)
    px, py = W * 0.88, H * 0.24
    if not L:
        px = -999
    d.line([(px, 0), (px, py - 40)], fill=OUT, width=3)
    d.chord([px - 50, py - 60, px + 50, py + 40], 0, 180, fill=(230, 140, 110), outline=OUT, width=4)
    for k in range(5):
        a = math.pi * (0.1 + k * 0.2)
        d.ellipse([px + math.cos(a) * 70 - 22, py - 20 + math.sin(a) * 50 - 12, px + math.cos(a) * 70 + 22, py - 20 + math.sin(a) * 50 + 12], fill=(110, 185, 120), outline=OUT, width=3)
    # wooden floor
    d.rectangle([0, H * ground, W, H], fill=(225, 180, 135))
    for k in range(1, 6):
        d.line([(0, H * ground + (H - H * ground) * k / 6), (W, H * ground + (H - H * ground) * k / 6)], fill=(205, 158, 115), width=3)
    # low craft table front-centre (top at y=0.74 landscape / 0.64 vertical)
    ty = H * (0.74 if L else 0.64)
    tx0, tx1 = W * (0.33 if L else 0.18), W * (0.67 if L else 0.82)
    for lx in (tx0 + 30, tx1 - 30):
        d.rectangle([lx - 14, ty, lx + 14, H * (ground + 0.08)], fill=(185, 130, 90), outline=OUT, width=4)
    d.rounded_rectangle([tx0, ty - 6, tx1, ty + H * 0.03], 14, fill=(210, 160, 110), outline=OUT, width=5)
    d.rounded_rectangle([tx0 + 30, ty - 4, tx1 - 30, ty + 8], 6, fill=(255, 250, 240))
    return im


def _heart_pts(x, y, r):
    return [(x + r * 16 * math.sin(t) ** 3 / 16, y - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16)
            for t in [k * 2 * math.pi / 40 for k in range(40)]]


def robin(eyes="open", m=0, h=150, puff=False, scarf=False):
    """ep033 new friend Robin Redbreast: a round brown robin with a bright orange-red breast and a tiny
    cream eye ring (speaking kid voice). puff=True = feathers fluffed up in the cold."""
    im = birdie(eyes=eyes, m=m, h=1120, col=(170, 120, 85), belly=(245, 115, 70), puff=puff)
    d = ImageDraw.Draw(im)
    W, H = im.size
    if scarf:
        d.rounded_rectangle([W * 0.3, H * 0.62, W * 0.72, H * 0.7], 20, fill=(120, 190, 240, 255), outline=OUT, width=8)
    return finish(im, (int(h * W / H), h))


def pinecone(eyes="open", m=0, h=150, stage=0):
    """ep033 bird-feeder craft stages: 0 = plain pinecone, 1 = spread with sunflower butter (shiny),
    2 = rolled in seeds, 3 = seeds + a red ribbon loop on top (ready to hang)."""
    W, H = 420, 620
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if stage >= 3:
        d.arc([150, 0, 270, 150], 180, 360, fill=(225, 50, 70, 255), width=18)
        d.line([150, 75, 175, 160], fill=(225, 50, 70, 255), width=18)
        d.line([270, 75, 245, 160], fill=(225, 50, 70, 255), width=18)
        d.polygon([(210, 160), (150, 130), (150, 195)], fill=(235, 70, 90, 255), outline=OUT)
        d.polygon([(210, 160), (270, 130), (270, 195)], fill=(235, 70, 90, 255), outline=OUT)
        E(d, 210, 162, 18, 18, (215, 45, 65, 255), w=5)
    BR, BR2 = (160, 105, 65, 255), (125, 80, 50, 255)
    E(d, 210, 400, 150, 205, BR2)
    for row in range(8):   # overlapping scales
        y = 230 + row * 42
        half = 140 * math.sin(math.pi * (0.12 + row / 9.0))
        n = 3 + row % 2
        for k in range(n):
            x = 210 - half + (2 * half) * (k + 0.5) / n
            d.chord([x - 42, y - 30, x + 42, y + 34], 0, 180, fill=BR, outline=OUT, width=5)
    if stage >= 1:
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([70, 210, 350, 600], fill=(245, 200, 120, 70))
        im.alpha_composite(lay)
        d = ImageDraw.Draw(im)
        d.arc([110, 260, 220, 380], 200, 300, fill=(255, 245, 225, 255), width=10)
    if stage >= 2:
        rnd = random.Random(3)
        for i in range(70):
            a, rr = rnd.uniform(0, 2 * math.pi), math.sqrt(rnd.uniform(0, 1))
            x, y = 210 + math.cos(a) * 140 * rr, 405 + math.sin(a) * 190 * rr
            col = rnd.choice([(250, 235, 200, 255), (90, 80, 80, 255), (240, 210, 140, 255), (200, 150, 90, 255)])
            ang = rnd.uniform(0, math.pi)
            dx, dy = math.cos(ang) * 11, math.sin(ang) * 11
            d.line([x - dx, y - dy, x + dx, y + dy], fill=col, width=12)
    return finish(im, (int(h * W / H), h))


def feeder_hang(eyes="open", m=0, h=150):
    """ep033: the finished seedy pinecone feeder hanging from a long red ribbon; the TOP edge is the hook
    point, so place it at y = branch top + 0.16 * scale (cast y = bottom edge)."""
    W, H = 420, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([210, 0, 210, 400], fill=(225, 50, 70, 255), width=14)
    im.alpha_composite(pinecone(stage=3, h=620), (0, 380))
    return finish(im, (int(h * W / H), h))


def seed_bowl(eyes="open", m=0, h=150):
    """ep033: a round blue bowl heaped with bird seeds (sunflower, millet)."""
    W, H = 600, 360
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([60, 20, 540, 230], 180, 360, fill=(240, 205, 140, 255), outline=OUT, width=7)
    rnd = random.Random(4)
    for i in range(60):
        x, y = rnd.uniform(110, 490), rnd.uniform(40, 125)
        if (x - 300) ** 2 / 240 ** 2 + (y - 125) ** 2 / 105 ** 2 > 1:
            continue
        col = rnd.choice([(250, 235, 200, 255), (90, 80, 80, 255), (200, 150, 90, 255)])
        d.line([x - 9, y, x + 9, y + rnd.uniform(-6, 6)], fill=col, width=11)
    d.chord([40, -40, 560, 340], 0, 180, fill=(110, 170, 235, 255), outline=OUT, width=8)
    d.rounded_rectangle([30, 115, 570, 150], 16, fill=(140, 195, 250, 255), outline=OUT, width=7)
    for x in (150, 300, 450):
        E(d, x, 230, 22, 22, (255, 255, 255, 255), w=0)
    return finish(im, (int(h * W / H), h))


def pup_seedy(eyes="open", m=0, h=400):
    """ep033 funny moment: Pip (cosy outfit) with bird seeds stuck all over his nose and muzzle after
    sniffing the sticky pinecone (voice = pip)."""
    im = _puppy_base(eyes=eyes, m=m, h=1000, costume="cosy")
    d = ImageDraw.Draw(im)
    rnd = random.Random(11)
    for i in range(26):
        a, rr = rnd.uniform(0, 2 * math.pi), math.sqrt(rnd.uniform(0.05, 1))
        x, y = 450 + math.cos(a) * 125 * rr, 495 + math.sin(a) * 70 * rr
        col = rnd.choice([(250, 235, 200, 255), (120, 100, 95, 255), (240, 210, 140, 255), (250, 235, 200, 255)])
        ang = rnd.uniform(0, math.pi)
        dx, dy = math.cos(ang) * 13, math.sin(ang) * 13
        d.line([x - dx, y - dy, x + dx, y + dy], fill=col, width=13)
        d.line([x - dx, y - dy, x + dx, y + dy], fill=OUT, width=2)
    W, H = im.size
    return finish(im, (int(h * W / H), h))


_background_base2 = background


def background(kind, W, H):
    if kind == "feeder_garden":
        return _feeder_garden(W, H, 0.86 if W > H else 0.74, random.Random(7)), None, []
    if kind == "craft_kitchen":
        return _craft_kitchen(W, H, 0.86 if W > H else 0.74, random.Random(7)), None, []
    return _background_base2(kind, W, H)


CHARS.update({
    "robin": dict(fn=robin, kw=dict(), h=0.12),
    "robin_puff": dict(fn=robin, kw=dict(puff=True), h=0.12),
    "pinecone": dict(fn=pinecone, kw=dict(stage=0), h=0.10),
    "pinecone_butter": dict(fn=pinecone, kw=dict(stage=1), h=0.10),
    "pinecone_seeds": dict(fn=pinecone, kw=dict(stage=2), h=0.10),
    "pinecone_ribbon": dict(fn=pinecone, kw=dict(stage=3), h=0.10),
    "feeder_hang": dict(fn=feeder_hang, kw=dict(), h=0.16),
    "seed_bowl": dict(fn=seed_bowl, kw=dict(), h=0.07),
    "pip_seedy": dict(fn=pup_seedy, kw=dict(), h=0.40),
})


# ---------------------------------------------------------------- ep034: Pip Puppy's Stomp in Your Boots Song
BOOT_RED, BOOT_RL = (232, 74, 88, 255), (250, 130, 140, 255)


def _boot(d, x, side, toe_dir, s=1.0, y0=870, y1=992):
    """One shiny red snow boot (front view): shaft + rounded toe pointing toe_dir (-1 left / +1 right),
    white fluffy cuff, a shine and a little yellow star."""
    d.rounded_rectangle([x - 56 * s, y0, x + 56 * s, y1 - 10], 26, fill=BOOT_RED, outline=OUT, width=7)
    E(d, x + toe_dir * 34 * s, y1 - 30, 66 * s, 30, BOOT_RED, w=7)
    d.rounded_rectangle([x - 56 * s, y1 - 40, x + 56 * s, y1 - 22], 8, fill=BOOT_RED)
    d.line([(x - 52 * s + toe_dir * 30, y1 - 8), (x + 52 * s + toe_dir * 34, y1 - 8)], fill=(160, 50, 60, 255), width=9)
    d.rounded_rectangle([x - 64 * s, y0 - 14, x + 64 * s, y0 + 26], 18, fill=(255, 255, 255, 255), outline=OUT, width=5)
    for k in range(5):
        E(d, x - 48 * s + k * 24 * s, y0 + 6, 9, 8, (235, 240, 250, 255), w=0)
    E(d, x - 28 * s, y0 + 60, 9, 22, (255, 255, 255, 150), w=0)
    d.polygon(star_pts(x + 12 * s, y0 + 62, 17), fill=(255, 220, 90, 255), outline=OUT)


def _cosy_mittens(d):
    for side in (-1, 1):
        E(d, 450 + side * 128, 892, 58, 66, (255, 210, 70, 255))
        E(d, 450 + side * 128 + side * 50, 868, 22, 30, (255, 210, 70, 255), w=6)
        d.rounded_rectangle([450 + side * 128 - 56, 830, 450 + side * 128 + 56, 856], 12, fill=(255, 255, 255, 255), outline=OUT, width=5)


def pup_boots(eyes="open", m=0, h=440, wrong=False, snowy=False):
    """ep034: Pip's cosy outfit (red hat, blue scarf, yellow mittens) + big shiny red snow boots (the sprite
    is 10% taller: the boots add to his legs). wrong=True: funny - the boots are on the wrong feet, both
    toes point inwards and bump together (little wobble lines). snowy=True: snow has flumped onto his hat."""
    base = _puppy_base(eyes=eyes, m=m, h=1000, costume="snowy" if snowy else "cosy")
    im = Image.new("RGBA", (900, 1100), (0, 0, 0, 0))
    im.alpha_composite(base, (0, 0))
    d = ImageDraw.Draw(im)
    for side in (-1, 1):
        _boot(d, 450 + side * 100, side, -side if wrong else side, s=1.1, y0=935, y1=1094)
    _cosy_mittens(d)
    if wrong:
        for side in (-1, 1):
            for k in range(2):
                xx = 450 + side * (262 + k * 36)
                d.arc([xx - 30, 990, xx + 30, 1070], 300 if side > 0 else 120, 60 if side > 0 else 240, fill=(120, 140, 200, 255), width=8)
    W, H = im.size
    return finish(im, (int(h * W / H), h))


def boots_pair(eyes="open", m=0, h=150):
    """A pair of shiny red snow boots standing side by side (prop, no voice)."""
    W, H = 700, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for side in (-1, 1):
        x = 350 + side * 135
        _boot(d, x, side, side, s=1.6, y0=150, y1=505)
    return finish(im, (int(h * W / H), h))


def _bootprint(d, x, y, s, C1, C2, ang=0.0):
    """One snow-boot print: oval sole + heel, with tread lines."""
    E(d, x, y - 26 * s, 34 * s, 46 * s, C1, ol=C2, w=4)
    E(d, x, y + 44 * s, 26 * s, 24 * s, C1, ol=C2, w=4)
    for k in (-1, 0, 1):
        d.line([(x - 22 * s, y - 26 * s + k * 20 * s), (x + 22 * s, y - 26 * s + k * 20 * s)], fill=C2, width=max(3, int(5 * s)))


def bootprints(eyes="open", m=0, h=150, smile=False):
    """Boot prints stamped into the snow (soft blue-grey). smile=False: a trail of 4 stomp pairs.
    smile=True: ep034 twist - the stomps made a big smiley face in the snow (two eye stomps + a curvy
    smile of prints), seen from a little higher up."""
    C1, C2 = (120, 148, 205, 255), (175, 195, 235, 255)
    if smile:
        W, H = 1400, 620
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for ex in (520, 880):
            for dx in (-34, 34):
                _bootprint(d, ex + dx, 150, 1.25, C1, C2)
        for k in range(9):
            a = math.pi * (0.12 + 0.76 * k / 8)
            x = 700 - math.cos(a) * 470
            y = 330 + math.sin(a) * 200
            _bootprint(d, x, y, 1.15, C1, C2)
        return finish(im, (int(h * W / H), h))
    W, H = 1400, 300
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(4):
        x = 170 + k * 353
        y = 150 + math.sin(k * 1.3) * 14
        for side in (-1, 1):
            _bootprint(d, x + side * 48, y, 1.25, C1, C2)
    return finish(im, (int(h * W / H), h))


def _snowy_lane(W, H, ground, rnd):
    """ep034: Honey's snowy front lane on a bright, peachy winter morning: peach-to-blue sky, soft clouds,
    far snowy hills with a row of little snow-capped pines, a wooden gate + snowy fence (left), a red
    mailbox with a snow cap, a winding blue-grey trodden path across the snow, and a gentle round snowy
    bump (right, x≈0.84 landscape / 0.8 vertical) - the little 'slide hill' Dotty slides down.
    Centre front stays clear for boot prints."""
    L = W > H
    im = grad(W, H, (158, 204, 248), (255, 241, 230))
    d = ImageDraw.Draw(im)
    for cx, cy, s in ((0.15, 0.09, 1.1), (0.5, 0.05, 1.3), (0.8, 0.12, 1.0)):
        cloud(d, W * cx, H * cy * (1 if L else 0.85), min(W, H) / 1050 * s, (255, 252, 250))
    hills(d, W, H, ground - 0.18, 0.05, (222, 232, 250), 61)
    # a row of little snow-capped pines on the far hill
    n = 11 if L else 6
    for k in range(n):
        px = W * (0.03 + k * (0.95 / (n - 1)))
        base = H * (ground - 0.15) + math.sin(k * 2.1) * H * 0.008
        ph = H * (0.09 if L else 0.055) * (0.8 + 0.3 * ((k * 7) % 3) / 2)
        pw = ph * 0.42
        d.polygon([(px - pw, base), (px, base - ph), (px + pw, base)], fill=(95, 160, 130), outline=OUT)
        d.polygon([(px - pw * 0.45, base - ph * 0.55), (px, base - ph), (px + pw * 0.45, base - ph * 0.55)], fill=(255, 255, 255))
    hills(d, W, H, ground - 0.09, 0.03, (238, 244, 253), 63)
    # the little round slide hill (right)
    hx = W * (0.84 if L else 0.8)
    hr = W * (0.17 if L else 0.28)
    htop = H * (ground - (0.1 if L else 0.065))
    d.chord([hx - hr, htop, hx + hr, H * ground + (htop - H * ground) * -1.0], 180, 360, fill=(252, 253, 255), outline=(170, 190, 228), width=5)
    d.arc([hx - hr * 0.75, htop + H * 0.02, hx + hr * 0.6, H * ground + H * 0.05], 200, 300, fill=(205, 220, 245), width=8)
    # wooden gate + snowy fence (left)
    fy = H * (ground - (0.03 if L else 0.02))
    fh = H * (0.12 if L else 0.07)
    x0, x1 = W * -0.01, W * (0.3 if L else 0.36)
    WD = (205, 150, 105)
    d.rectangle([x0, fy - fh * 0.75, x1, fy - fh * 0.62], fill=WD, outline=OUT, width=3)
    d.rectangle([x0, fy - fh * 0.35, x1, fy - fh * 0.22], fill=WD, outline=OUT, width=3)
    step = W * (0.035 if L else 0.06)
    xx = x0 + step * 0.4
    while xx < x1:
        d.rounded_rectangle([xx - step * 0.18, fy - fh, xx + step * 0.18, fy], 6, fill=(225, 175, 125), outline=OUT, width=3)
        d.ellipse([xx - step * 0.24, fy - fh - H * 0.012, xx + step * 0.24, fy - fh + H * 0.01], fill=(255, 255, 255))
        xx += step
    # red mailbox with a snow cap
    mx = W * (0.36 if L else 0.44)
    my = H * (ground - (0.02 if L else 0.012))
    mh = H * (0.15 if L else 0.09)
    mw = W * (0.03 if L else 0.055)
    d.rectangle([mx - mw * 0.12, my - mh * 0.62, mx + mw * 0.12, my], fill=(150, 110, 80), outline=OUT, width=3)
    d.rounded_rectangle([mx - mw, my - mh, mx + mw, my - mh * 0.6], 18, fill=(230, 80, 90), outline=OUT, width=4)
    d.rectangle([mx + mw * 0.75, my - mh * 1.08, mx + mw * 0.9, my - mh * 0.85], fill=(255, 210, 80), outline=OUT, width=2)
    d.ellipse([mx - mw * 1.1, my - mh * 1.08, mx + mw * 1.1, my - mh * 0.9], fill=(255, 255, 255), outline=(170, 190, 228), width=2)
    # snowy ground + winding trodden path
    d.rectangle([0, H * ground, W, H], fill=(250, 252, 255))
    hills(d, W, H, ground + 0.004, 0.01, (250, 252, 255), 4)
    pts_l, pts_r = [], []
    for k in range(21):
        t = k / 20
        y = H * (ground + 0.005 + t * (1 - ground))
        cx = W * (0.5 + 0.18 * math.sin(t * 3.0 + 0.6))
        wdt = W * (0.03 + 0.16 * t) * (1 if L else 1.4)
        pts_l.append((cx - wdt, y)); pts_r.append((cx + wdt, y))
    d.polygon(pts_l + pts_r[::-1], fill=(226, 234, 248))
    for k in range(6):
        xx, yy = W * rnd.uniform(0.03, 0.97), H * rnd.uniform(ground + 0.03, 0.97)
        rx = W * rnd.uniform(0.04, 0.1)
        d.ellipse([xx - rx, yy - H * 0.008, xx + rx, yy + H * 0.01], fill=(232, 238, 252))
    for i in range(int(150 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * (ground - 0.07), H)
        r = rnd.uniform(1.5, 3.2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(195, 218, 250))
        if i % 9 == 0:
            d.line([(x - 10, y), (x + 10, y)], fill=(205, 228, 255), width=3)
            d.line([(x, y - 10), (x, y + 10)], fill=(205, 228, 255), width=3)
    return im


_background_base3 = background


def background(kind, W, H):
    if kind == "snowy_lane":
        return _snowy_lane(W, H, 0.86 if W > H else 0.74, random.Random(9)), None, []
    return _background_base3(kind, W, H)


CHARS.update({
    "pip_boots": dict(fn=pup_boots, kw=dict(), h=0.44),
    "pip_bootswrong": dict(fn=pup_boots, kw=dict(wrong=True), h=0.44),
    "pip_bootsnowy": dict(fn=pup_boots, kw=dict(snowy=True), h=0.44),
    "boots_red": dict(fn=boots_pair, kw=dict(), h=0.10),
    "prints_boot": dict(fn=bootprints, kw=dict(), h=0.10),
    "prints_smile": dict(fn=bootprints, kw=dict(smile=True), h=0.20),
})


# ---------------------------------------------------------------- ep035: Lulu Lamb's Thank-You Goodnight
HEART_COLS = {"pink": ((255, 140, 175, 255), (255, 190, 210, 255)), "yellow": ((255, 205, 70, 255), (255, 232, 150, 255)),
              "blue": ((110, 170, 245, 255), (170, 205, 255, 255)), "purple": ((185, 140, 235, 255), (215, 190, 250, 255))}


def paper_heart(eyes="open", m=0, h=150, col="pink"):
    """ep035: a cut-out paper thank-you heart with a tiny crayon smile (prop, no voice).
    Colours: pink (friends), yellow (food), blue (home), purple (Honey's surprise heart for Lulu)."""
    W, H = 520, 500
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c1, c2 = HEART_COLS[col]
    d.polygon(_heart_pts(260, 270, 230), fill=c1, outline=OUT, width=9)
    d.polygon(_heart_pts(235, 235, 120), fill=c2)
    d.ellipse([190, 230, 214, 254], fill=OUT)
    d.ellipse([306, 230, 330, 254], fill=OUT)
    d.arc([205, 250, 315, 330], 20, 160, fill=OUT, width=9)
    return finish(im, (int(h * W / H), h))


def thank_jar(eyes="open", m=0, h=150, n=0, glow=False):
    """ep035: the Thank-You Jar: a round glass jar with a pink ribbon and a little heart tag; n = how many
    paper hearts are inside (0-4, pink, yellow, blue, purple). glow=True adds a warm golden shine (twist)."""
    W, H = 600, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if glow:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([20, 120, 580, 740], fill=(255, 225, 120, 150))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(45)))
    d = ImageDraw.Draw(im)
    GL = (215, 240, 255, 150)
    d.rounded_rectangle([90, 190, 510, 740], 120, fill=GL, outline=OUT, width=9)
    cols = ["pink", "yellow", "blue", "purple"]
    spots = [(215, 600, -12), (385, 610, 10), (300, 470, 4), (240, 360, -8)]
    for k in range(min(n, 4)):
        x, y, a = spots[k]
        c1, c2 = HEART_COLS[cols[k]]
        d.polygon(_heart_pts(x, y, 95), fill=c1, outline=OUT, width=6)
        d.polygon(_heart_pts(x - 12, y - 14, 45), fill=c2)
    d.rounded_rectangle([130, 220, 165, 640], 18, fill=(255, 255, 255, 140))   # glass shine
    d.rounded_rectangle([140, 120, 460, 200], 26, fill=(255, 245, 235, 255), outline=OUT, width=8)   # lid
    d.rounded_rectangle([120, 190, 480, 236], 20, fill=(255, 150, 180, 255), outline=OUT, width=7)   # ribbon
    E(d, 470, 260, 40, 34, (255, 150, 180, 255), w=6)
    d.polygon(_heart_pts(455, 330, 46), fill=(255, 250, 240, 255), outline=OUT, width=5)
    if glow:
        for (x, y, r) in ((70, 160, 26), (540, 120, 22), (520, 420, 18), (60, 470, 18)):
            d.polygon(star_pts(x, y, r), fill=(255, 225, 100, 255), outline=OUT, width=3)
    return finish(im, (int(h * W / H), h))


def soup_bowl(eyes="open", m=0, h=150):
    """ep035: a bowl of warm orange carrot soup with gentle steam curls and a spoon (prop)."""
    W, H = 640, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, x in enumerate((240, 320, 400)):
        d.arc([x - 40, 20 + k % 2 * 20, x + 40, 140], 100, 260, fill=(255, 255, 255, 200), width=12)
        d.arc([x - 40, 110, x + 40, 230], 280, 80, fill=(255, 255, 255, 200), width=12)
    d.line([(450, 250), (560, 120)], fill=(200, 200, 215, 255), width=26)
    d.line([(450, 250), (560, 120)], fill=OUT, width=4)
    d.chord([60, 120, 580, 500], 0, 180, fill=(120, 190, 240, 255), outline=OUT, width=9)
    E(d, 320, 310, 260, 50, (255, 160, 70, 255), w=8)
    d.ellipse([180, 282, 360, 318], fill=(255, 195, 120, 255))
    for x in (180, 320, 460):
        d.polygon(_heart_pts(x, 420, 24), fill=(255, 255, 255, 255))
    return finish(im, (int(h * W / H), h))


def _thanks_nook(W, H, ground, rnd):
    """ep035: Honey's cosy window-seat nook on a snowy winter evening (Lulu's sleepover): warm apricot wall
    with tiny cream dots, a paper-heart garland, a big ARCHED window with a snowy night + rising moon
    (Moon fits at x=0.5 y=0.42 scale 0.42 landscape / x=0.5 y=0.33 scale 0.4 vertical), a cushioned window
    seat under it, a floor lamp left, a bookshelf far right, a little round side table right (props stand
    ON it at x=0.83 y=0.70 landscape / x=0.80 y=0.60 vertical, e.g. the thank_jar), wooden floor and a big
    round heart rug. Friends stand on the rug at x 0.2-0.7 landscape."""
    L = W > H
    stars = []
    im = grad(W, H, (255, 214, 182), (255, 228, 204))
    d = ImageDraw.Draw(im)
    for yy in range(int(H * 0.04), int(H * ground), int(H * 0.07)):
        for xx in range(0, W, int(W * (0.05 if L else 0.09))):
            ox = (yy // int(H * 0.07)) % 2 * W * (0.025 if L else 0.045)
            d.ellipse([xx + ox - 5, yy - 5, xx + ox + 5, yy + 5], fill=(255, 240, 222))
    # arched window with a snowy night
    cx = W * 0.5
    ww = W * (0.17 if L else 0.33)
    wy0, wy1 = H * (0.12 if L else 0.13), H * (0.60 if L else 0.47)
    win = grad(int(2 * ww), int(wy1 - wy0), (34, 44, 110), (120, 104, 184))
    wd = ImageDraw.Draw(win)
    sw, sh = win.size
    hills(wd, sw, sh, 0.80, 0.05, (236, 240, 252), 5)
    wd.rectangle([0, sh * 0.86, sw, sh], fill=(240, 244, 255))
    for (px, s) in ((0.18, 1.0), (0.84, 0.75)):
        x, base, hh = sw * px, sh * 0.9, sh * 0.3 * s
        for k in range(3):
            t0 = base - hh * k * 0.28
            wk = sw * 0.1 * s * (1 - k * 0.22)
            wd.polygon([(x - wk, t0), (x, t0 - hh * 0.42), (x + wk, t0)], fill=(70, 120, 130))
            wd.polygon([(x - wk * 0.45, t0 - hh * 0.22), (x, t0 - hh * 0.42), (x + wk * 0.45, t0 - hh * 0.22)], fill=(250, 252, 255))
    for i in range(45):
        x, y = rnd.uniform(0, sw), rnd.uniform(0, sh * 0.8)
        rr = rnd.uniform(2, 5)
        wd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255))
    mask = Image.new("L", win.size, 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, ww, sw, sh], fill=255)
    md.ellipse([0, 0, sw - 1, 2 * ww], fill=255)
    fr = (255, 248, 236)
    d.rounded_rectangle([cx - ww - 22, wy0 + ww * 0.9, cx + ww + 22, wy1 + 22], 10, fill=fr, outline=OUT, width=5)
    d.ellipse([cx - ww - 22, wy0 - 22, cx + ww + 22, wy0 + 2 * ww + 22], fill=fr, outline=OUT, width=5)
    d.rectangle([cx - ww - 19, wy0 + ww, cx + ww + 19, wy0 + ww + 40], fill=fr)
    im.paste(win, (int(cx - ww), int(wy0)), mask)
    d = ImageDraw.Draw(im)
    d.line([cx, wy0, cx, wy1], fill=fr, width=12)
    d.line([cx - ww, wy0 + ww * 1.25, cx + ww, wy0 + ww * 1.25], fill=fr, width=12)
    for _ in range(10):
        stars.append((cx + rnd.uniform(-ww * 0.85, ww * 0.85), wy0 + rnd.uniform(ww * 0.25, (wy1 - wy0) * 0.55), rnd.uniform(1.5, 3.2), rnd.uniform(0, 6.28)))
    # curtains
    for s in (-1, 1):
        x = cx + s * (ww + W * (0.045 if L else 0.07))
        cw = W * (0.03 if L else 0.05)
        d.rounded_rectangle([x - cw, wy0 - H * 0.04, x + cw, wy1 + H * 0.03], 30, fill=(170, 200, 150), outline=OUT, width=5)
        for k in range(4):
            yy = wy0 + (wy1 - wy0) * (0.1 + 0.25 * k)
            d.polygon(_heart_pts(x, yy, 12), fill=(255, 250, 240))
    d.rounded_rectangle([cx - ww - W * 0.09, wy0 - H * 0.06, cx + ww + W * 0.09, wy0 - H * 0.04], 8, fill=(200, 150, 110), outline=OUT, width=4)
    # paper heart garland across the top
    n = 11 if L else 7
    gy = H * 0.04
    pts = [(W * k / (n - 1), gy + (H * 0.03 if k % 2 else 0)) for k in range(n)]
    d.line(pts, fill=(200, 150, 110), width=4)
    hc = ((255, 140, 175), (255, 205, 70), (110, 170, 245), (185, 140, 235))
    for k, (x, y) in enumerate(pts[1:-1]):
        d.polygon(_heart_pts(x, y + H * 0.025, H * 0.022), fill=hc[k % 4], outline=OUT)
    # window seat with cushions
    sy = wy1 + 22
    sx0, sx1 = cx - ww - W * 0.07, cx + ww + W * 0.07
    d.rounded_rectangle([sx0, sy, sx1, sy + H * 0.06], 14, fill=(215, 165, 120), outline=OUT, width=5)
    d.rounded_rectangle([sx0 + 10, sy - H * 0.02, sx1 - 10, sy + H * 0.015], 14, fill=(255, 170, 190), outline=OUT, width=4)
    for k, col in enumerate(((255, 215, 90), (130, 190, 245))):
        px = sx0 + (sx1 - sx0) * (0.16 if k == 0 else 0.84)
        d.rounded_rectangle([px - W * (0.035 if L else 0.06), sy - H * 0.075, px + W * (0.035 if L else 0.06), sy - H * 0.012], 26, fill=col, outline=OUT, width=4)
    # floor lamp (left) with a warm glow
    lx = W * (0.08 if L else 0.1)
    lt = H * (0.22 if L else 0.38)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([lx - W * 0.12, lt - H * 0.12, lx + W * 0.12, lt + H * 0.18], fill=(255, 230, 160, 120))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
    d = ImageDraw.Draw(im)
    d.rectangle([lx - 7, lt, lx + 7, H * ground], fill=(150, 110, 90))
    d.ellipse([lx - 50, H * ground - 18, lx + 50, H * ground + 6], fill=(150, 110, 90), outline=OUT, width=3)
    lw = W * (0.045 if L else 0.08)
    d.polygon([(lx - lw * 0.6, lt - H * 0.08), (lx + lw * 0.6, lt - H * 0.08), (lx + lw, lt + 6), (lx - lw, lt + 6)], fill=(255, 236, 170), outline=OUT)
    # bookshelf far right (landscape) + side table with the jar spot
    if L:
        bx0, bx1 = W * 0.91, W * 1.0
        d.rectangle([bx0, H * 0.28, bx1, H * ground], fill=(200, 150, 110), outline=OUT, width=5)
        for k in range(3):
            y = H * (0.28 + 0.13 * (k + 1))
            d.rectangle([bx0, y, bx1, y + 10], fill=(170, 120, 85))
            for j in range(4):
                c = ((240, 120, 120), (120, 180, 230), (250, 210, 90), (150, 200, 140))[(j + k) % 4]
                d.rectangle([bx0 + 14 + j * 34, y - H * 0.09, bx0 + 40 + j * 34, y], fill=c, outline=OUT, width=2)
    tx = W * (0.83 if L else 0.80)
    ty = H * (0.70 if L else 0.60)
    tw = W * (0.06 if L else 0.12)
    d.rectangle([tx - 10, ty, tx + 10, H * ground], fill=(185, 130, 90), outline=OUT, width=3)
    d.ellipse([tx - tw * 0.6, H * ground - 14, tx + tw * 0.6, H * ground + 6], fill=(185, 130, 90), outline=OUT, width=3)
    d.ellipse([tx - tw, ty - 14, tx + tw, ty + 14], fill=(215, 165, 120), outline=OUT, width=5)
    # floor + heart rug
    d.rectangle([0, H * ground, W, H], fill=(205, 150, 112))
    for k in range(1, 6):
        y = H * ground + (H - H * ground) * k / 6
        d.line([0, y, W, y], fill=(185, 132, 98), width=3)
    d.rectangle([0, H * ground - 8, W, H * ground + 4], fill=(255, 246, 232))
    rx, ry = W * (0.45 if L else 0.5), H * (ground + 0.06)
    rw, rh = W * (0.33 if L else 0.46), H * (0.06 if L else 0.05)
    d.ellipse([rx - rw, ry - rh, rx + rw, ry + rh], fill=(255, 200, 215), outline=(240, 170, 190), width=6)
    d.ellipse([rx - rw * 0.8, ry - rh * 0.75, rx + rw * 0.8, ry + rh * 0.75], outline=(255, 235, 240), width=6)
    return im, None, stars


_background_base4 = background


def background(kind, W, H):
    if kind == "thanks_nook":
        return _thanks_nook(W, H, 0.86 if W > H else 0.74, random.Random(35))
    return _background_base4(kind, W, H)


CHARS.update({
    "heart_pink": dict(fn=paper_heart, kw=dict(col="pink"), h=0.08),
    "heart_yellow": dict(fn=paper_heart, kw=dict(col="yellow"), h=0.08),
    "heart_blue": dict(fn=paper_heart, kw=dict(col="blue"), h=0.08),
    "heart_purple": dict(fn=paper_heart, kw=dict(col="purple"), h=0.08),
    "jar0": dict(fn=thank_jar, kw=dict(n=0), h=0.12),
    "jar1": dict(fn=thank_jar, kw=dict(n=1), h=0.12),
    "jar2": dict(fn=thank_jar, kw=dict(n=2), h=0.12),
    "jar3": dict(fn=thank_jar, kw=dict(n=3), h=0.12),
    "jar4": dict(fn=thank_jar, kw=dict(n=4, glow=True), h=0.12),
    "soup_bowl": dict(fn=soup_bowl, kw=dict(), h=0.08),
})


# ---------------------------------------------------------------- ep036: Pip Puppy's Melting Snow Bunny
WATER, WATER2 = (140, 200, 250, 255), (195, 228, 255, 255)


def _drip(d, x, y, r):
    d.polygon([(x, y - r * 2.0), (x - r * 0.85, y - r * 0.2), (x + r * 0.85, y - r * 0.2)], fill=WATER)
    E(d, x, y, r, r, WATER, w=4)
    d.polygon([(x, y - r * 1.95), (x - r * 0.75, y - r * 0.3), (x + r * 0.75, y - r * 0.3)], fill=WATER)
    E(d, x - r * 0.35, y - r * 0.2, r * 0.22, r * 0.35, (240, 250, 255, 255), w=0)


def _pebble_face(d, cx, cy, s, droopy=False):
    for side in (-1, 1):
        E(d, cx + side * 50 * s, cy + (14 if droopy else 0) * s, 19 * s, 21 * s, (80, 75, 90, 255), w=0)
    E(d, cx, cy + 45 * s, 18 * s, 14 * s, (250, 140, 165, 255), w=4)
    for k in range(5):
        a = math.pi * (0.25 + k * 0.125)
        E(d, cx + math.cos(a) * 60 * s, cy + 35 * s + math.sin(a) * 50 * s, 8 * s, 8 * s, (80, 75, 90, 255), w=0)


def snowbunny_melt(eyes="open", m=0, h=150, stage=1):
    """ep036: the friends' snow bunny melting in the warm sun (not alive, no voice).
    stage 1 = a bit smaller, ears flopped sideways, shiny wet edges + drips; stage 2 = a small slumped
    lump (no ears), pebble face sliding down, mittens slipping off the twigs, lots of drips;
    stage 3 = only a shiny puddle with the pebbles, two twigs and the yellow mittens left in it."""
    W, H = 900, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    TW = (130, 88, 62, 255)
    MIT = (255, 210, 70, 255)
    if stage == 3:
        E(d, 450, 900, 420, 90, WATER, w=8)
        E(d, 420, 885, 300, 52, WATER2, w=0)
        E(d, 300, 880, 70, 14, (255, 255, 255, 255), w=0)
        d.line([(150, 900), (330, 860)], fill=TW, width=16)
        d.line([(560, 870), (760, 910)], fill=TW, width=16)
        E(d, 640, 900, 46, 32, MIT, w=6)
        E(d, 210, 905, 46, 32, MIT, w=6)
        for (x, y) in ((400, 880), (470, 875), (440, 915)):
            E(d, x, y, 18, 14, (80, 75, 90, 255), w=0)
        E(d, 520, 905, 16, 12, (250, 140, 165, 255), w=3)
        return finish(im, (int(h * W / H), h))
    E(d, 450, 920, 330, 60, WATER, w=7)    # puddle around the base
    E(d, 420, 912, 220, 32, WATER2, w=0)
    if stage == 1:
        for side in (-1, 1):   # floppy ears falling to the sides
            ex, ey = 450 + side * 150, 330
            im2 = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
            d2 = ImageDraw.Draw(im2)
            E(d2, 150, 150, 45, 115, (250, 252, 255, 255), ol=SNOWB, w=8)
            E(d2, 150, 160, 20, 80, (255, 205, 215, 255), w=0)
            im2 = im2.rotate(-side * 60, resample=Image.BICUBIC)
            im.alpha_composite(im2, (int(ex - 150), int(ey - 150)))
        d = ImageDraw.Draw(im)
        for side in (-1, 1):
            x0, y0, x1, y1 = 450 + side * 160, 720, 450 + side * 300, 640
            d.line([(x0, y0), (x1, y1)], fill=TW, width=16)
            E(d, x1, y1 - 4, 44, 48, MIT, w=7)
        E(d, 450, 760, 210, 175, (250, 252, 255, 255), ol=SNOWB, w=9)
        E(d, 450, 470, 140, 128, (250, 252, 255, 255), ol=SNOWB, w=9)
        _pebble_face(d, 450, 445, 1.0, droopy=True)
        for (x, y) in ((280, 720), (620, 690), (360, 900), (560, 905)):
            _drip(d, x, y, 22)
    else:
        for side in (-1, 1):
            x0, y0, x1, y1 = 450 + side * 170, 820, 450 + side * 330, 860
            d.line([(x0, y0), (x1, y1)], fill=TW, width=16)
        E(d, 450 + 330, 880, 44, 32, MIT, w=6)
        E(d, 450 - 330, 885, 44, 32, MIT, w=6)
        d.chord([210, 610, 690, 1000], 180, 360, fill=(250, 252, 255, 255), outline=SNOWB, width=9)
        d.rectangle([216, 800, 684, 806], fill=(250, 252, 255, 255))
        E(d, 450, 640, 105, 90, (250, 252, 255, 255), ol=SNOWB, w=8)
        _pebble_face(d, 450, 640, 0.8, droopy=True)
        for (x, y) in ((250, 780), (650, 770), (330, 890), (590, 900), (450, 850)):
            _drip(d, x, y, 22)
    return finish(im, (int(h * W / H), h))


def snowdrops(eyes="open", m=0, h=150, awake=False):
    """ep036: a little clump of white snowdrop flowers peeking out of a melting snow patch. awake=False:
    heads droop, sleepy closed eyes, dry soil. awake=True: heads up with happy faces and shiny wet soil
    (they had a drink of melted snow)."""
    W, H = 760, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    E(d, 380, 500, 350, 60, (150, 105, 80, 255) if not awake else (115, 80, 65, 255), w=7)
    if awake:
        E(d, 330, 490, 160, 18, (170, 215, 250, 255), w=0)
    E(d, 140, 500, 120, 40, (250, 252, 255, 255), ol=SNOWB, w=6)
    for k, x in enumerate((250, 380, 510)):
        top = 160 if awake else 220
        d.line([(x, 490), (x, top)], fill=(90, 160, 90, 255), width=14)
        d.polygon([(x, 480), (x - 50, 330), (x - 10, 470)], fill=(110, 185, 110, 255), outline=OUT)
        hx, hy = (x, top + 40) if awake else (x + 55, top + 70)
        d.line([(x, top), (hx, hy - 40)], fill=(90, 160, 90, 255), width=10)
        E(d, hx, hy - 50, 18, 16, (110, 185, 110, 255), w=5)
        d.polygon([(hx - 52, hy - 30), (hx, hy - 50), (hx + 52, hy - 30), (hx + 30, hy + 50), (hx - 30, hy + 50)], fill=(255, 255, 255, 255), outline=OUT, width=6)
        d.arc([hx - 30, hy + 20, hx + 30, hy + 70], 0, 180, fill=(110, 185, 110, 255), width=6)
        if awake:
            eye(d, hx - 15, hy, 9, eyes)
            eye(d, hx + 15, hy, 9, eyes)
            d.arc([hx - 12, hy + 6, hx + 12, hy + 26], 20, 160, fill=OUT, width=5)
        else:
            for s in (-1, 1):
                d.arc([hx + s * 15 - 9, hy - 6, hx + s * 15 + 9, hy + 8], 20, 160, fill=OUT, width=5)
    return finish(im, (int(h * W / H), h))


def snow_cup(eyes="open", m=0, h=150, water=False):
    """ep036 experiment: a clear glass cup full of snow (water=False) or the same cup with water at the
    bottom (water=True) after the snow melted in the warm kitchen."""
    W, H = 420, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if water:
        d.polygon([(90, 330), (330, 330), (310, 495), (110, 495)], fill=WATER)
        E(d, 210, 330, 120, 16, WATER2, w=0)
    else:
        d.polygon([(70, 150), (350, 150), (310, 495), (110, 495)], fill=(250, 252, 255, 255))
        for k in range(5):
            E(d, 100 + k * 55, 140, 50, 40, (250, 252, 255, 255), ol=SNOWB, w=5)
    d.polygon([(60, 90), (360, 90), (315, 500), (105, 500)], outline=OUT, fill=None, width=9)
    d.line([(95, 140), (125, 450)], fill=(255, 255, 255, 230), width=14)
    return finish(im, (int(h * W / H), h))


def _thaw_garden(W, H, ground, rnd):
    """ep036: Honey's back garden at sunny noon on a warm winter day - the snow is starting to melt: bright
    blue sky, a big warm round sun top-right, soft clouds, Honey's cottage left with a snowy roof edge and
    dripping icicles, green grass showing between soft melting snow patches, a little wooden fence across
    the middle, a small soil bed right of centre (snowdrops stand there at x=0.72 y=0.88 scale 1.0 landscape
    / x=0.72 y=0.76 scale 0.9 vertical) and a clear patch front-centre for the snow bunny / puddle."""
    L = W > H
    im = grad(W, H, (110, 185, 250), (215, 238, 255))
    d = ImageDraw.Draw(im)
    sx, sy = W * (0.86 if L else 0.8), H * (0.14 if L else 0.1)
    sr = H * (0.08 if L else 0.05)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([sx - sr * 2.4, sy - sr * 2.4, sx + sr * 2.4, sy + sr * 2.4], fill=(255, 240, 160, 150))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    for k in range(12):
        a = k * math.pi / 6
        d.line([(sx + math.cos(a) * sr * 1.25, sy + math.sin(a) * sr * 1.25), (sx + math.cos(a) * sr * 1.65, sy + math.sin(a) * sr * 1.65)], fill=(255, 215, 80), width=10)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 220, 80), outline=(255, 190, 60), width=6)
    for cx, cy, s in ((0.18, 0.1, 1.1), (0.55, 0.07, 1.2)):
        cloud(d, W * cx, H * cy * (1 if L else 0.8), min(W, H) / 1050 * s, (255, 255, 255))
    hills(d, W, H, ground - 0.18, 0.05, (175, 215, 160), 71)
    for k in range(5):
        x = W * rnd.uniform(0.05, 0.95)
        y = H * (ground - 0.16 + rnd.uniform(-0.01, 0.02))
        d.ellipse([x - W * 0.06, y - H * 0.012, x + W * 0.06, y + H * 0.015], fill=(245, 250, 255))
    hills(d, W, H, ground - 0.08, 0.025, (150, 205, 130), 73)
    # cottage left with snowy roof edge + icicles
    cx0, cx1 = W * (-0.02 if L else -0.05), W * (0.22 if L else 0.38)
    ctop = H * (ground - (0.36 if L else 0.22))
    d.rectangle([cx0, ctop, cx1, H * ground], fill=(255, 226, 196), outline=OUT, width=5)
    d.polygon([(cx0 - W * 0.03, ctop + 10), ((cx0 + cx1) / 2, ctop - H * (0.16 if L else 0.1)), (cx1 + W * 0.03, ctop + 10)], fill=(220, 110, 100), outline=OUT)
    d.polygon([(cx0 - W * 0.03, ctop + 10), ((cx0 + cx1) / 2, ctop - H * (0.16 if L else 0.1)), (cx1 + W * 0.03, ctop + 10), (cx1 + W * 0.03, ctop + 34), (cx0 - W * 0.03, ctop + 34)], fill=None)
    d.rounded_rectangle([cx0 - W * 0.03, ctop - 4, cx1 + W * 0.03, ctop + 28], 14, fill=(250, 252, 255), outline=SNOWB[:3], width=3)
    n = 6 if L else 5
    for k in range(n):
        ix = cx0 + (cx1 - cx0) * (k + 0.5) / n
        ih = H * (0.04 + 0.025 * (k % 3)) * (1 if L else 0.7)
        d.polygon([(ix - 10, ctop + 26), (ix + 10, ctop + 26), (ix, ctop + 26 + ih)], fill=(215, 240, 255), outline=(150, 200, 240))
        _drip(d, ix, ctop + 26 + ih + H * 0.03, 9)
    wx0, wx1 = cx0 + (cx1 - cx0) * 0.2, cx0 + (cx1 - cx0) * 0.6
    wy0, wy1 = ctop + H * 0.08, ctop + H * (0.2 if L else 0.13)
    d.rounded_rectangle([wx0, wy0, wx1, wy1], 10, fill=(255, 236, 160), outline=OUT, width=5)
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=OUT, width=4)
    # little wooden fence across the middle
    fy = H * (ground - (0.05 if L else 0.03))
    fh = H * (0.1 if L else 0.06)
    xx = cx1 + W * 0.04
    d.rectangle([cx1, fy - fh * 0.7, W, fy - fh * 0.58], fill=(205, 150, 105), outline=OUT, width=3)
    while xx < W:
        d.rounded_rectangle([xx - W * 0.007, fy - fh, xx + W * 0.007, fy], 5, fill=(225, 175, 125), outline=OUT, width=3)
        xx += W * (0.04 if L else 0.07)
    # grass + melting snow patches + soil bed
    d.rectangle([0, H * ground, W, H], fill=(140, 200, 120))
    hills(d, W, H, ground + 0.004, 0.01, (140, 200, 120), 5)
    for (px, py, pw) in ((0.08, 0.93, 0.12), (0.92, 0.95, 0.1), (0.3, 0.98, 0.09), (0.88, 0.89, 0.07), (0.15, 0.885, 0.06)):
        x, y = W * px, H * (ground + (py - 0.86) * (1 if L else 1.8))
        rx = W * pw * (1 if L else 1.6)
        d.ellipse([x - rx, y - H * 0.02, x + rx, y + H * 0.025], fill=(250, 252, 255), outline=(190, 215, 245), width=3)
        E(d, x + rx * 0.7, y + H * 0.02, rx * 0.35, H * 0.008, WATER, w=0)
    for i in range(int(60 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * ground, H)
        d.line([(x, y), (x + rnd.uniform(-6, 6), y - 14)], fill=(110, 175, 95), width=3)
    return im


_background_base5 = background


def background(kind, W, H):
    if kind == "thaw_garden":
        return _thaw_garden(W, H, 0.86 if W > H else 0.74, random.Random(36)), None, []
    return _background_base5(kind, W, H)


CHARS.update({
    "snowbunny_melt1": dict(fn=snowbunny_melt, kw=dict(stage=1), h=0.30),
    "snowbunny_melt2": dict(fn=snowbunny_melt, kw=dict(stage=2), h=0.30),
    "snow_puddle": dict(fn=snowbunny_melt, kw=dict(stage=3), h=0.30),
    "snowdrops_sleepy": dict(fn=snowdrops, kw=dict(awake=False), h=0.16),
    "snowdrops_happy": dict(fn=snowdrops, kw=dict(awake=True), h=0.16),
    "snow_cup": dict(fn=snow_cup, kw=dict(water=False), h=0.09),
    "water_cup": dict(fn=snow_cup, kw=dict(water=True), h=0.09),
})


# ---------------------------------------------------------------- ep037: Pip Puppy and Lulu's Snow Slide
SLED_RED, SLED_DARK, SLED_WOOD = (235, 85, 90, 255), (175, 55, 70, 255), (215, 160, 110, 255)
# hill shape per layout: (x where the flat top ends, x where the slope reaches the ground, top y)
SLED_HILL = {False: (0.24, 0.74, 0.60), True: (0.30, 0.90, 0.585)}


def sled_hill_y(x, vertical):
    """Ground height (0-1) of the sled_hill background at x (0-1): flat top, smooth slope, flat bottom."""
    xa, xb, top = SLED_HILL[vertical]
    ground = 0.74 if vertical else 0.86
    if x <= xa:
        return top
    if x >= xb:
        return ground
    t = (x - xa) / (xb - xa)
    return top + (ground - top) * (0.5 - 0.5 * math.cos(math.pi * t))


def _sled_body(d, x0, x1, y, s=1.0, col=SLED_RED):
    """Side view of a little toboggan sled facing right: a deep red side panel (hides a seated rider's
    legs), wooden rim, a curled-up front, two short struts and a grey runner."""
    dk = tuple(max(0, c - 60) for c in col[:3]) + (255,)
    top = y - 95 * s
    # curled front: a thick semicircle rising from the front of the panel, ending in a little curl
    cx, cy, r = x1 - 24 * s, top - 6 * s, 52 * s
    d.arc([cx - r, cy - r, cx + r, cy + r], 270, 90, fill=OUT, width=int(46 * s))
    d.arc([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4], 272, 88, fill=col, width=int(34 * s))
    E(d, cx - 8 * s, cy - r, 24 * s, 22 * s, col, w=6)
    d.rounded_rectangle([x0, top, x1, y - 24 * s], 26 * s, fill=col, outline=OUT, width=8)
    d.rounded_rectangle([x0 - 8 * s, top - 10 * s, x1 + 6 * s, top + 22 * s], 12 * s, fill=SLED_WOOD, outline=OUT, width=6)
    for k in range(4):
        xx = x0 + (x1 - x0) * (0.14 + 0.24 * k)
        d.line([(xx, top + 30 * s), (xx, y - 34 * s)], fill=dk, width=int(5 * s))
    d.polygon(star_pts((x0 + x1) / 2, (top + y) / 2 + 4 * s, 26 * s), fill=(255, 220, 90, 255), outline=OUT)
    d.rounded_rectangle([x0 + 20 * s, top + 34 * s, x0 + 120 * s, top + 46 * s], 5, fill=(255, 255, 255, 110))
    for xx in (x0 + (x1 - x0) * 0.18, x0 + (x1 - x0) * 0.78):
        d.line([(xx, y - 28 * s), (xx, y - 4 * s)], fill=OUT, width=int(9 * s))
    d.rounded_rectangle([x0 - 16 * s, y - 10 * s, x1 + 16 * s, y + 6 * s], 8, fill=(120, 130, 150, 255), outline=OUT, width=5)
    d.arc([x1, y - 52 * s, x1 + 44 * s, y + 6 * s], 270, 90, fill=OUT, width=int(12 * s))


def sled(eyes="open", m=0, h=150, col="red"):
    """Empty little red sled (prop)."""
    W, H = 900, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _sled_body(d, 120, 720, 400, s=1.6, col=SLED_RED if col == "red" else (110, 170, 245, 255))
    return finish(im, (int(h * W / H), h))


def sled_rider(eyes="open", m=0, h=400, riders=("pip_cosy",), speed=False, stuck=False):
    """ep037: friends sitting on Pip's little red sled (side view, facing right / downhill). riders: one or
    two base sprite ids (front rider first). The sled covers their legs, so they look seated. speed=True adds
    whoosh lines + snow spray behind; stuck=True adds a little soft snow bump in front of the sled."""
    S = 1000
    W, Hh = 1500, 1150
    im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    n = len(riders)
    sx0, sx1 = 260, 1180
    if speed:
        for k, yy in enumerate((560, 700, 840)):
            d.line([(30 + k * 25, yy), (200 + k * 10, yy)], fill=(255, 255, 255, 230), width=16)
            d.line([(30 + k * 25, yy), (200 + k * 10, yy)], fill=(170, 200, 240, 200), width=4)
        for k in range(7):
            E(d, 170 + k * 18, 1060 - (k % 3) * 40, 26 - k * 2, 22 - k * 2, (255, 255, 255, 255), ol=(190, 210, 240, 255), w=3)
    # riders (back one first), placed so the deck hides their legs
    xs = [800] if n == 1 else [880, 560]
    order = list(range(n))[::-1]
    for i in order:
        cid = riders[i]
        c = CHARS[cid]
        hh = int(S * (0.92 if i == 0 else 0.86))
        spr = c["fn"](eyes=eyes, m=(m if i == 0 else 0), h=hh, **c["kw"])
        im.alpha_composite(spr, (int(xs[i] - spr.width / 2), int(1070 - spr.height)))
    d = ImageDraw.Draw(im)
    _sled_body(d, sx0, sx1, 1120, s=2.0)
    if stuck:
        E(d, 1330, 1095, 120, 50, (252, 253, 255, 255), ol=(170, 190, 228, 255), w=5)
    return finish(im, (int(h * W / Hh), h))


def sled_rider2(eyes="open", m=0, h=400, speed=False):
    """Lulu in front, Pip behind on one sled; Pip's mouth moves (use who = this id for Pip's lines)."""
    return sled_rider(eyes=eyes, m=0, h=h, riders=("lulu_cosy", "pip_cosy"), speed=speed) if m == 0 else \
        _two_talk(eyes, m, h, speed)


def _two_talk(eyes, m, h, speed):
    S = 1000
    W, Hh = 1500, 1150
    im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if speed:
        for k, yy in enumerate((560, 700, 840)):
            d.line([(30 + k * 25, yy), (200 + k * 10, yy)], fill=(255, 255, 255, 230), width=16)
            d.line([(30 + k * 25, yy), (200 + k * 10, yy)], fill=(170, 200, 240, 200), width=4)
    for cid, x, hh, mm in (("pip_cosy", 470, 860, m), ("lulu_cosy", 900, 900, m)):
        c = CHARS[cid]
        spr = c["fn"](eyes=eyes, m=mm, h=hh, **c["kw"])
        im.alpha_composite(spr, (int(x - spr.width / 2), int(1070 - spr.height)))
    d = ImageDraw.Draw(im)
    _sled_body(d, 260, 1180, 1120, s=2.0)
    return finish(im, (int(h * W / Hh), h))


def cocoa_mug(eyes="open", m=0, h=150, n=3):
    """A mug of warm (just warm) cocoa with n little white marshmallows and soft steam curls."""
    W, H = 420, 480
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x in (150, 220):
        d.arc([x - 30, 20, x + 30, 110], 100, 260, fill=(255, 255, 255, 200), width=10)
        d.arc([x - 30, 90, x + 30, 180], 280, 80, fill=(255, 255, 255, 200), width=10)
    d.arc([250, 250, 400, 400], 270, 90, fill=OUT, width=40)
    d.arc([256, 256, 394, 394], 270, 90, fill=(140, 200, 245, 255), width=26)
    d.rounded_rectangle([60, 200, 320, 460], 50, fill=(140, 200, 245, 255), outline=OUT, width=9)
    E(d, 190, 212, 128, 28, (150, 95, 70, 255), w=7)
    for k in range(n):
        mx = 190 + (k - (n - 1) / 2) * 62
        d.rounded_rectangle([mx - 24, 188, mx + 24, 222], 10, fill=(255, 255, 255, 255), outline=OUT, width=4)
    for k in range(5):
        _flake(d, 120 + k * 35, 330 + (k % 2) * 40, 16, ol=(90, 140, 210, 255), w=4)
    return finish(im, (int(h * W / H), h))


def _sled_hill(W, H, ground, rnd):
    """ep037: a little snowy sledding hill on a sunny pink-and-blue winter afternoon. Left: a gentle hill
    with a flat top (friends stand / sit on the sled there) and one smooth slope with a trodden sled track
    down to the right; snowy pines behind, a soft sun, a wooden rail fence far right with Mama's waiting
    spot at the bottom (x≈0.84 landscape). art.sled_hill_y(x, vertical) gives the ground height."""
    L = W > H
    vertical = not L
    im = grad(W, H, (140, 190, 250), (255, 222, 230))
    d = ImageDraw.Draw(im)
    sx, sy = W * (0.8 if L else 0.78), H * (0.15 if L else 0.12)
    sr = min(W, H) * 0.07
    glow = Image.new("RGBA", (W, H), (255, 240, 200, 0))
    ImageDraw.Draw(glow).ellipse([sx - sr * 2.4, sy - sr * 2.4, sx + sr * 2.4, sy + sr * 2.4], fill=(255, 240, 200, 130))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 228, 150), outline=(250, 190, 120), width=6)
    for cx, cy, s in ((0.12, 0.08, 1.0), (0.45, 0.05, 1.2)):
        cloud(d, W * cx, H * cy * (1 if L else 0.85), min(W, H) / 1050 * s, (255, 250, 252))
    hills(d, W, H, ground - 0.17, 0.05, (228, 232, 250), 37)
    n = 9 if L else 5
    for k in range(n):   # snowy pines on the far hill
        px = W * (0.06 + k * (0.9 / (n - 1)))
        base = H * (ground - 0.15) + math.sin(k * 1.7) * H * 0.01
        ph = H * (0.12 if L else 0.07) * (0.8 + 0.25 * ((k * 5) % 3) / 2)
        pw = ph * 0.4
        for j in range(3):
            yb = base - ph * j * 0.28
            d.polygon([(px - pw * (1 - j * 0.22), yb), (px, yb - ph * 0.5), (px + pw * (1 - j * 0.22), yb)], fill=(90, 155, 125), outline=OUT)
            d.polygon([(px - pw * 0.4 * (1 - j * 0.2), yb - ph * 0.32), (px, yb - ph * 0.5), (px + pw * 0.4 * (1 - j * 0.2), yb - ph * 0.32)], fill=(255, 255, 255))
        d.rectangle([px - pw * 0.12, base, px + pw * 0.12, base + H * 0.015], fill=(150, 105, 80))
    hills(d, W, H, ground - 0.07, 0.02, (240, 244, 254), 39)
    # snowy ground
    d.rectangle([0, H * ground, W, H], fill=(236, 242, 253))
    # the sledding hill (polygon following sled_hill_y) with a soft blue shadow edge
    pts = [(0, H)] + [(W * x / 100, H * sled_hill_y(x / 100, vertical)) for x in range(0, 101)] + [(W, H)]
    d.polygon(pts, fill=(253, 254, 255))
    sh = [(W * x / 100, H * (sled_hill_y(x / 100, vertical) + 0.045)) for x in range(0, 101)]
    d.line(sh, fill=(240, 244, 254), width=int(H * 0.05))
    d.line(pts[1:-1], fill=(160, 182, 228), width=7)
    xa, xb, top = SLED_HILL[vertical]
    # trodden sled track down the slope (two blue-grey grooves just below the surface)
    for off in (0.012, 0.03):
        tr = [(W * x / 100, H * (sled_hill_y(x / 100, vertical) + off)) for x in range(int(xa * 100) - 4, int(xb * 100) + 8)]
        d.line(tr, fill=(200, 215, 242), width=8)
    # little snowy bushes on the hill top + sparkles
    for bx in ((0.05, 0.17) if L else (0.06,)):
        r = W * (0.035 if L else 0.06)
        d.ellipse([W * bx - r, H * top - r * 1.2, W * bx + r, H * top + r * 0.3], fill=(110, 170, 130), outline=OUT, width=4)
        d.ellipse([W * bx - r * 0.9, H * top - r * 1.3, W * bx + r * 0.9, H * top - r * 0.5], fill=(255, 255, 255))
    # wooden rail fence far right (behind the bottom of the slope)
    fy = H * (ground - (0.035 if L else 0.02))
    fh = H * (0.09 if L else 0.055)
    x0 = W * (0.88 if L else 0.93)
    WD = (205, 150, 105)
    d.rectangle([x0, fy - fh * 0.7, W, fy - fh * 0.58], fill=WD, outline=OUT, width=3)
    xx = x0 + W * 0.015
    while xx < W:
        d.rounded_rectangle([xx - W * 0.007, fy - fh, xx + W * 0.007, fy], 5, fill=(225, 175, 125), outline=OUT, width=3)
        d.ellipse([xx - W * 0.012, fy - fh - H * 0.01, xx + W * 0.012, fy - fh + H * 0.008], fill=(255, 255, 255))
        xx += W * (0.04 if L else 0.07)
    for i in range(int(140 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * (top - 0.01), H)
        if y < H * sled_hill_y(x / W, vertical):
            continue
        r = rnd.uniform(1.5, 3.2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(195, 218, 250))
        if i % 9 == 0:
            d.line([(x - 10, y), (x + 10, y)], fill=(205, 228, 255), width=3)
            d.line([(x, y - 10), (x, y + 10)], fill=(205, 228, 255), width=3)
    return im


_background_base6 = background


def background(kind, W, H):
    if kind == "sled_hill":
        return _sled_hill(W, H, 0.86 if W > H else 0.74, random.Random(37)), None, []
    return _background_base6(kind, W, H)


CHARS.update({
    "sled": dict(fn=sled, kw=dict(), h=0.09),
    "pip_sled": dict(fn=sled_rider, kw=dict(riders=("pip_cosy",)), h=0.38),
    "pip_sled_fast": dict(fn=sled_rider, kw=dict(riders=("pip_cosy",), speed=True), h=0.38),
    "lulu_sled": dict(fn=sled_rider, kw=dict(riders=("lulu_cosy",)), h=0.38),
    "lulu_sled_stuck": dict(fn=sled_rider, kw=dict(riders=("lulu_cosy",), stuck=True), h=0.38),
    "pipnlulu_sled": dict(fn=_two_talk, kw=dict(speed=False), h=0.38),
    "pipnlulu_sled_fast": dict(fn=_two_talk, kw=dict(speed=True), h=0.38),
    "cocoa_mug": dict(fn=cocoa_mug, kw=dict(n=3), h=0.10),
})
CHARS["lulunpip_sled"] = dict(fn=_two_talk, kw=dict(speed=False), h=0.38)
CHARS["lulunpip_sled_fast"] = dict(fn=_two_talk, kw=dict(speed=True), h=0.38)


# ---------------------------------------------------------------- ep038: Lulu Lamb's Sharing Gift Song
PAPER_COLS = {"pink": ((255, 150, 185, 255), (255, 215, 230, 255)), "blue": ((110, 170, 245, 255), (200, 225, 255, 255)),
              "green": ((120, 200, 140, 255), (205, 240, 210, 255))}
BOW_YELLOW = (255, 205, 60, 255)


def _dots(d, x0, y0, x1, y1, col, r=12, step=60):
    for j, yy in enumerate(range(int(y0) + step // 2, int(y1), step)):
        for xx in range(int(x0) + step // 2 + (step // 2 if j % 2 else 0), int(x1), step):
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=col)


def wrap_paper(eyes="open", m=0, h=150, col="pink"):
    """A flat sheet of polka-dot wrapping paper with one corner curling up (pink / blue / green)."""
    W, H = 520, 400
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c1, c2 = PAPER_COLS[col]
    d.polygon([(30, 60), (490, 30), (470, 370), (50, 380)], fill=c1, outline=OUT)
    _dots(d, 70, 60, 450, 350, c2, r=14, step=70)
    d.polygon([(30, 60), (490, 30), (470, 370), (50, 380)], outline=OUT, width=8)
    d.polygon([(380, 372), (470, 370), (478, 250)], fill=c2, outline=OUT)
    return finish(im, (int(h * W / H), h))


def _bow(d, cx, cy, s, col=BOW_YELLOW):
    dk = tuple(max(0, c - 50) for c in col[:3]) + (255,)
    for side in (-1, 1):
        d.polygon([(cx, cy), (cx + side * 120 * s, cy - 80 * s), (cx + side * 140 * s, cy + 10 * s), (cx + side * 40 * s, cy + 30 * s)], fill=col, outline=OUT)
        d.line([(cx + side * 30 * s, cy - 5 * s), (cx + side * 95 * s, cy - 40 * s)], fill=dk, width=int(8 * s))
        d.polygon([(cx, cy + 10 * s), (cx + side * 60 * s, cy + 110 * s), (cx + side * 20 * s, cy + 115 * s)], fill=col, outline=OUT)
    E(d, cx, cy + 4 * s, 34 * s, 30 * s, col, w=7)


def toy_bone(eyes="open", m=0, h=150):
    """Pip's present: a soft blue squeaky toy bone with yellow stars and a happy face."""
    W, H = 600, 300
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    BL = (120, 175, 245, 255)
    for x in (90, 510):
        E(d, x, 95, 70, 70, BL, w=8)
        E(d, x, 205, 70, 70, BL, w=8)
    d.rounded_rectangle([90, 95, 510, 205], 40, fill=BL)
    d.line([(90, 95), (510, 95)], fill=OUT, width=8)
    d.line([(90, 205), (510, 205)], fill=OUT, width=8)
    for x in (90, 510):
        E(d, x, 95, 62, 62, BL, w=0)
        E(d, x, 205, 62, 62, BL, w=0)
    for (x, y) in ((70, 150), (530, 150)):
        d.polygon(star_pts(x, y, 30), fill=(255, 220, 90, 255), outline=OUT)
    eye(d, 260, 140, 18, eyes)
    eye(d, 340, 140, 18, eyes)
    d.arc([272, 150, 328, 190], 20, 160, fill=OUT, width=7)
    E(d, 225, 172, 18, 10, (255, 170, 190, 200), w=0)
    E(d, 375, 172, 18, 10, (255, 170, 190, 200), w=0)
    return finish(im, (int(h * W / H), h))


def gift_box(eyes="open", m=0, h=150, stage=3, col="pink", glow=False):
    """Lulu's gift for Pip. stage 0 = open brown box with the toy bone inside (peeking), 1 = closed box,
    2 = wrapped in polka-dot paper, 3 = + yellow ribbon and big bow, 4 = opened: lid tipped off, the toy bone
    pops up with sparkles."""
    W, H = 600, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    BR, BR2 = (215, 170, 120, 255), (190, 140, 95, 255)
    x0, x1, y0, y1 = 110, 490, 330, 630
    if stage in (0, 4):
        if stage == 4:
            for k in range(7):
                a = -math.pi * (0.1 + 0.8 * k / 6)
                sx, sy = 300 + math.cos(a) * 250, 300 + math.sin(a) * 200
                d.polygon(star_pts(sx, sy, 18), fill=(255, 230, 110, 255))
        bone = toy_bone(eyes=eyes, h=150)
        im.alpha_composite(bone, (300 - bone.width // 2, 150 if stage == 4 else 270))
        d = ImageDraw.Draw(im)
    if stage == 0:
        d.rectangle([x0, y0, x1, y1], fill=BR, outline=OUT, width=8)
        d.polygon([(x0, y0), (x0 - 70, y0 - 70), (x0 + 40, y0 - 70), (x0 + 100, y0)], fill=BR2, outline=OUT)
        d.polygon([(x1, y0), (x1 + 70, y0 - 70), (x1 - 40, y0 - 70), (x1 - 100, y0)], fill=BR2, outline=OUT)
        return finish(im, (int(h * W / H), h))
    c1, c2 = PAPER_COLS[col] if stage >= 2 else (BR, BR2)
    d.rectangle([x0, y0, x1, y1], fill=c1, outline=OUT, width=8)
    if stage >= 2:
        _dots(d, x0, y0 + 50, x1, y1, c2, r=13, step=62)
        d.rectangle([x0, y0, x1, y1], outline=OUT, width=8)
    if stage == 4:  # lid tipped off to the left
        lid = Image.new("RGBA", (440, 90), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lid)
        ld.rounded_rectangle([4, 4, 436, 86], 10, fill=c1, outline=OUT, width=8)
        lid = lid.rotate(28, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(lid, (-10, 120))
        d = ImageDraw.Draw(im)
    else:
        d.rounded_rectangle([x0 - 22, y0 - 60, x1 + 22, y0 + 20], 10, fill=c1, outline=OUT, width=8)
        if stage >= 2:
            _dots(d, x0, y0 - 50, x1, y0 + 10, c2, r=11, step=62)
            d.rounded_rectangle([x0 - 22, y0 - 60, x1 + 22, y0 + 20], 10, outline=OUT, width=8)
        if stage == 1:
            d.line([(x0 + 40, y0 + 100), (x0 + 120, y0 + 100)], fill=BR2, width=10)
    if stage == 3:
        d.rectangle([280, y0 - 60, 320, y1], fill=BOW_YELLOW, outline=OUT, width=5)
        d.rectangle([x0, y0 + 130, x1, y0 + 170], fill=BOW_YELLOW, outline=OUT, width=5)
        _bow(d, 300, y0 - 80, 1.0)
        if glow:
            for (sx, sy) in ((80, 200), (520, 180), (70, 470), (540, 450)):
                d.polygon(star_pts(sx, sy, 22), fill=(255, 235, 120, 255))
    return finish(im, (int(h * W / H), h))


def crayon_drawing(eyes="open", m=0, h=150):
    """Pip's surprise gift for Lulu: a crayon drawing of Pip and Lulu on the snowy sled under a big sun,
    on cream paper with a heart in the corner."""
    W, H = 560, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 550, 410], 18, fill=(255, 250, 235, 255), outline=OUT, width=8)
    d.ellipse([420, 40, 500, 120], outline=(255, 190, 50, 255), width=10)
    for k in range(8):
        a = k * math.pi / 4
        d.line([(460 + math.cos(a) * 55, 80 + math.sin(a) * 55), (460 + math.cos(a) * 75, 80 + math.sin(a) * 75)], fill=(255, 190, 50, 255), width=7)
    d.line([(30, 230), (200, 240), (420, 330), (530, 340)], fill=(120, 160, 230, 255), width=9)
    d.rounded_rectangle([170, 290, 380, 320], 10, outline=(230, 70, 80, 255), width=9)
    # Pip (brown) and Lulu (white puff) as crayon doodles
    d.ellipse([200, 190, 270, 260], outline=(170, 110, 70, 255), width=9)
    d.line([(198, 205), (185, 250)], fill=(150, 95, 60, 255), width=12)
    d.line([(272, 205), (285, 250)], fill=(150, 95, 60, 255), width=12)
    d.ellipse([290, 185, 365, 260], outline=(150, 150, 170, 255), width=9)
    for k in range(5):
        d.arc([285 + k * 15, 172, 310 + k * 15, 200], 180, 360, fill=(150, 150, 170, 255), width=7)
    for (x, y) in ((228, 222), (243, 222), (318, 220), (336, 220)):
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=OUT)
    d.arc([222, 230, 250, 248], 20, 160, fill=OUT, width=5)
    d.arc([314, 228, 342, 246], 20, 160, fill=OUT, width=5)
    hx, hy = 70, 350
    d.polygon([(hx - 30, hy - 6), (hx, hy + 32), (hx + 30, hy - 6)], fill=(255, 120, 150, 255))
    E(d, hx - 15, hy - 10, 16, 16, (255, 120, 150, 255), w=0)
    E(d, hx + 15, hy - 10, 16, 16, (255, 120, 150, 255), w=0)
    return finish(im, (int(h * W / H), h))


def small_gift(eyes="open", m=0, h=150):
    """Pip's little flat gift for Lulu: wrapped in blue star paper with a pink ribbon (a drawing inside)."""
    W, H = 520, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 120, 490, 410], 14, fill=(110, 170, 245, 255), outline=OUT, width=8)
    for k in range(9):
        d.polygon(star_pts(80 + (k % 3) * 150 + (k // 3 % 2) * 60, 170 + (k // 3) * 85, 18), fill=(255, 230, 120, 255))
    d.rectangle([235, 120, 285, 410], fill=(255, 140, 175, 255), outline=OUT, width=5)
    _bow(d, 260, 100, 0.9, col=(255, 140, 175, 255))
    return finish(im, (int(h * W / H), h))


CHARS.update({
    "paper_pink": dict(fn=wrap_paper, kw=dict(col="pink"), h=0.09),
    "paper_blue": dict(fn=wrap_paper, kw=dict(col="blue"), h=0.09),
    "paper_green": dict(fn=wrap_paper, kw=dict(col="green"), h=0.09),
    "gift_open": dict(fn=gift_box, kw=dict(stage=0), h=0.10),
    "gift_closed": dict(fn=gift_box, kw=dict(stage=1), h=0.10),
    "gift_wrapped": dict(fn=gift_box, kw=dict(stage=2, col="pink"), h=0.10),
    "gift_bow": dict(fn=gift_box, kw=dict(stage=3, col="pink"), h=0.10),
    "gift_bow_glow": dict(fn=gift_box, kw=dict(stage=3, col="pink", glow=True), h=0.10),
    "gift_opened": dict(fn=gift_box, kw=dict(stage=4, col="pink"), h=0.10),
    "toy_bone": dict(fn=toy_bone, kw=dict(), h=0.07),
    "drawing": dict(fn=crayon_drawing, kw=dict(), h=0.10),
    "small_gift": dict(fn=small_gift, kw=dict(), h=0.08),
})


def lulu_bowhead(eyes="open", m=0, h=400):
    """ep038 funny moment: Lulu with the big yellow gift bow stuck on top of her woolly head."""
    base = CHARS["lulu"]["fn"](eyes=eyes, m=m, h=1000, **CHARS["lulu"]["kw"])
    im = Image.new("RGBA", (base.width, 1080), (0, 0, 0, 0))
    im.alpha_composite(base, (0, 80))
    d = ImageDraw.Draw(im)
    _bow(d, base.width * 0.47, 150, 1.25)
    return finish(im, (int(h * im.width / im.height), h))


CHARS["lulu_bowhead"] = dict(fn=lulu_bowhead, kw=dict(), h=0.432)


# ---------------------------------------------------------------- ep039: Pip Puppy's Hot and Cold
def pup_marshnose(eyes="open", m=0, h=400):
    """ep039 funny moment: Pip (cosy outfit) blew on his cocoa too hard and a soft white marshmallow
    plopped right onto his nose (voice = pip)."""
    im = _puppy_base(eyes=eyes, m=m, h=1000, costume="cosy")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([382, 420, 518, 515], 40, fill=(255, 250, 252, 255), outline=OUT, width=7)
    E(d, 450, 432, 64, 22, (255, 228, 238, 255), ol=OUT, w=6)
    E(d, 425, 470, 14, 22, (255, 255, 255, 255), w=0)
    d.arc([400, 470, 500, 512], 20, 160, fill=(240, 205, 215, 255), width=5)
    for (x, y, r) in ((345, 420, 9), (560, 410, 8), (330, 470, 6), (575, 465, 7)):  # little 'plop' sparkles
        d.line([x - r * 2, y, x + r * 2, y], fill=(255, 220, 90, 255), width=5)
        d.line([x, y - r * 2, x, y + r * 2], fill=(255, 220, 90, 255), width=5)
    W, H = im.size
    return finish(im, (int(h * W / H), h))


def icicle(eyes="open", m=0, h=150):
    """A cute icicle (frozen water) with a tiny shivery smile, sparkles and a soft blue shine."""
    W, H = 300, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(40, 40), (260, 40), (160, 500), (140, 500)], fill=(190, 230, 255, 255), outline=(80, 140, 220, 255))
    d.line([(40, 40), (140, 500)], fill=(80, 140, 220, 255), width=7)
    d.line([(260, 40), (160, 500)], fill=(80, 140, 220, 255), width=7)
    d.rounded_rectangle([20, 20, 280, 70], 22, fill=(245, 250, 255, 255), outline=(80, 140, 220, 255), width=7)
    d.polygon([(90, 80), (120, 80), (145, 380)], fill=(240, 250, 255, 255))
    if eyes == "closed":
        d.arc([100, 140, 136, 170], 200, 340, fill=OUT, width=6); d.arc([164, 140, 200, 170], 200, 340, fill=OUT, width=6)
    else:
        E(d, 118, 160, 11, 13, OUT, w=0); E(d, 182, 160, 11, 13, OUT, w=0)
        E(d, 122, 155, 4, 4, (255, 255, 255, 255), w=0); E(d, 186, 155, 4, 4, (255, 255, 255, 255), w=0)
    # wobbly 'brrr' smile
    pts = [(120 + i * 10, 205 + (4 if i % 2 else -2)) for i in range(7)]
    d.line(pts, fill=OUT, width=5)
    E(d, 96, 190, 13, 8, (255, 170, 200, 200), w=0); E(d, 204, 190, 13, 8, (255, 170, 200, 200), w=0)
    for (x, y, r) in ((268, 140, 14), (30, 230, 12), (250, 330, 10)):
        d.line([x - r, y, x + r, y], fill=(255, 255, 255, 255), width=5)
        d.line([x, y - r, x, y + r], fill=(255, 255, 255, 255), width=5)
    E(d, 150, 505, 9, 11, (150, 205, 250, 255), ol=(80, 140, 220, 255), w=4)  # a tiny drip
    return finish(im, (int(h * W / H), h))


CHARS.update({
    "pip_marshnose": dict(fn=pup_marshnose, kw=dict(), h=0.40),
    "icicle": dict(fn=icicle, kw=dict(), h=0.10),
    "cocoa_mug2": dict(fn=cocoa_mug, kw=dict(n=2), h=0.10),
})
CHARS["snowbunny_small"] = dict(CHARS["snowbunny"])
CHARS["snowbunny_small"]["h"] = CHARS["snowbunny"]["h"] * 0.55


# ---------------------------------------------------------------- ep040: Pip Puppy's Winter Window Lights
LANT_COLS = {"red": ((240, 92, 100, 255), (255, 165, 160, 255)), "yellow": ((255, 200, 55, 255), (255, 238, 150, 255)),
             "blue": ((90, 145, 240, 255), (175, 210, 255, 255)), "green": ((100, 190, 120, 255), (185, 235, 175, 255))}


def star_light(eyes="open", m=0, h=150, col="red", lit=True, hang=True):
    """ep040: a folded paper star window light with a tiny smiley face and fold creases. lit=True = a little
    battery light glows inside (warm halo + bright centre); hang=True adds the hanging thread + loop on top
    (the TOP edge of the sprite is the hook)."""
    W, H = 560, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    c1, c2 = LANT_COLS[col]
    cx, cy, r = 280, 390, 238
    if lit:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([70, 180, 490, 600], fill=(255, 226, 130, 175))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(32)))
    d = ImageDraw.Draw(im)
    if hang:
        d.line([(cx, 0), (cx, cy - r + 20)], fill=OUT, width=6)
        E(d, cx, cy - r + 6, 15, 15, (255, 250, 240, 255), w=5)
    pts = star_pts(cx, cy, r, r * 0.5)
    d.polygon(pts, fill=c1, outline=OUT, width=9)
    if lit:
        inner = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(inner).ellipse([cx - r * 0.34, cy - r * 0.3, cx + r * 0.34, cy + r * 0.38], fill=c2[:3] + (230,))
        im.alpha_composite(inner.filter(ImageFilter.GaussianBlur(22)))
        d = ImageDraw.Draw(im)
        d.polygon(pts, outline=OUT, width=9)
    for k in range(0, 10, 2):  # paper fold creases from the centre to each point
        d.line([(cx, cy), pts[k]], fill=(int(c1[0] * 0.8), int(c1[1] * 0.8), int(c1[2] * 0.8), 200) if not lit else (c1[0], c1[1], c1[2], 150), width=4)
    # little face
    ey = cy - 8
    if eyes == "closed":
        d.arc([cx - 58, ey - 14, cx - 22, ey + 14], 200, 340, fill=OUT, width=7)
        d.arc([cx + 22, ey - 14, cx + 58, ey + 14], 200, 340, fill=OUT, width=7)
    else:
        E(d, cx - 40, ey, 12, 15, OUT, w=0); E(d, cx + 40, ey, 12, 15, OUT, w=0)
        E(d, cx - 36, ey - 6, 4, 4, (255, 255, 255, 255), w=0); E(d, cx + 44, ey - 6, 4, 4, (255, 255, 255, 255), w=0)
    d.arc([cx - 26, ey + 4, cx + 26, ey + 40], 20, 160, fill=OUT, width=7)
    E(d, cx - 70, ey + 28, 16, 9, (255, 140, 170, 170), w=0); E(d, cx + 70, ey + 28, 16, 9, (255, 140, 170, 170), w=0)
    if lit:
        for (x, y, s) in ((60, 200, 16), (500, 210, 14), (470, 600, 12), (80, 590, 12)):
            d.line([x - s, y, x + s, y], fill=(255, 245, 190, 255), width=5)
            d.line([x, y - s, x, y + s], fill=(255, 245, 190, 255), width=5)
    return finish(im, (int(h * W / H), h))


def pup_starhead(eyes="open", m=0, h=400):
    """ep040 funny moment: Pip used a BIG dab of glue and his red paper star stuck right on top of his head."""
    base = _puppy_base(eyes=eyes, m=m, h=1000, costume=None)
    im = Image.new("RGBA", (base.width, 1090), (0, 0, 0, 0))
    im.alpha_composite(base, (0, 90))
    d = ImageDraw.Draw(im)
    c1, c2 = LANT_COLS["red"]
    pts = star_pts(470, 205, 125, 62, rot=-math.pi / 2 + 0.25)
    d.polygon(pts, fill=c1, outline=OUT, width=8)
    for k in range(0, 10, 2):
        d.line([(470, 205), pts[k]], fill=(200, 70, 80, 255), width=4)
    E(d, 470, 205, 26, 18, (240, 248, 255, 230), w=4)    # the glue blob
    for (x, y) in ((330, 120), (615, 140), (600, 300)):     # 'stuck!' sparkles
        d.line([x - 16, y, x + 16, y], fill=(255, 220, 90, 255), width=5)
        d.line([x, y - 16, x, y + 16], fill=(255, 220, 90, 255), width=5)
    W, H = im.size
    return finish(im, (int(h * W / H), h))


def _mini_star(d, x, y, r, col, glow_layer=None):
    if glow_layer is not None:
        ImageDraw.Draw(glow_layer).ellipse([x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2], fill=(255, 225, 130, 170))
    d.polygon(star_pts(x, y, r, r * 0.5), fill=LANT_COLS[col][1], outline=OUT, width=3)


# string of hooks across the light_window window: list of (x, y) of each hook, per orientation (vertical=True/False)
LIGHT_HOOKS = {}


def _light_window(W, H, ground, rnd):
    """ep040: Honey's living-room window seat on a winter late afternoon: cream wall with soft sage stripes,
    a big three-pane window with the snowy garden at blue dusk (Lulu's little lavender cottage outside on the
    right with a dark window, a bare tree, first stars), a ribbon string with 4 wooden-peg hooks across the
    top of the window for star lights (art.LIGHT_HOOKS), pink curtains, a cushioned window seat with pillows
    under it, and a wooden floor. Friends stand in front at landscape x 0.15-0.85."""
    L = W > H
    stars = []
    im = grad(W, H, (255, 244, 226), (250, 236, 214))
    d = ImageDraw.Draw(im)
    sw_ = int(W * (0.06 if L else 0.1))
    for xx in range(0, W, sw_ * 2):
        d.rectangle([xx, 0, xx + sw_, H * ground], fill=(226, 238, 214))
    wx0, wx1 = W * (0.2 if L else 0.07), W * (0.8 if L else 0.93)
    wy0, wy1 = H * (0.10 if L else 0.11), H * (0.62 if L else 0.47)
    ww, wh = int(wx1 - wx0), int(wy1 - wy0)
    sky = grad(ww, wh, (52, 62, 140), (250, 178, 170))
    sd = ImageDraw.Draw(sky)
    hills(sd, ww, wh, 0.80, 0.06, (214, 220, 245), 3)
    sd.rectangle([0, wh * 0.84, ww, wh], fill=(232, 236, 252))
    # Lulu's little cottage outside (right)
    hx, hy, hs = ww * 0.74, wh * 0.86, wh * 0.30
    sd.rectangle([hx - hs * 0.7, hy - hs, hx + hs * 0.7, hy], fill=(200, 180, 235), outline=OUT, width=3)
    sd.polygon([(hx - hs * 0.95, hy - hs), (hx, hy - hs * 1.75), (hx + hs * 0.95, hy - hs)], fill=(150, 110, 170), outline=OUT)
    sd.polygon([(hx - hs * 0.95, hy - hs), (hx, hy - hs * 1.75), (hx + hs * 0.95, hy - hs), (hx + hs * 0.75, hy - hs * 0.9), (hx - hs * 0.75, hy - hs * 0.9)], fill=(250, 252, 255))
    sd.rectangle([hx - hs * 0.38, hy - hs * 0.72, hx + hs * 0.02, hy - hs * 0.36], fill=(60, 70, 120), outline=OUT, width=3)
    sd.rounded_rectangle([hx + hs * 0.18, hy - hs * 0.6, hx + hs * 0.52, hy], 10, fill=(160, 120, 200), outline=OUT, width=3)
    # bare tree (left) + snow bushes
    tx = ww * 0.2
    sd.polygon([(tx - 10, wh * 0.88), (tx - 5, wh * 0.35), (tx + 5, wh * 0.35), (tx + 10, wh * 0.88)], fill=(110, 80, 90))
    for (a, b, c, e) in ((tx, wh * 0.55, ww * 0.08, wh * 0.4), (tx, wh * 0.5, ww * 0.33, wh * 0.36), (tx, wh * 0.45, ww * 0.14, wh * 0.28)):
        sd.line([(a, b), (c, e)], fill=(110, 80, 90), width=6)
    for (x, s) in ((0.45, 1.0), (0.55, 0.7)):
        sd.ellipse([ww * x - wh * 0.08 * s, wh * 0.8, ww * x + wh * 0.08 * s, wh * 0.9], fill=(245, 248, 255))
    for i in range(18):
        x, y = rnd.uniform(0, ww), rnd.uniform(0, wh * 0.4)
        stars.append((wx0 + x, wy0 + y, rnd.uniform(1.6, 3.0), rnd.uniform(0, 6.28)))
    fr = (255, 250, 240)
    d.rounded_rectangle([wx0 - 20, wy0 - 20, wx1 + 20, wy1 + 20], 16, fill=fr, outline=OUT, width=6)
    im.alpha_composite(sky, (int(wx0), int(wy0)))
    d = ImageDraw.Draw(im)
    for k in (1, 2):
        x = wx0 + ww * k / 3
        d.line([(x, wy0), (x, wy1)], fill=fr, width=12)
    d.line([(wx0, wy0 + wh * 0.62), (wx1, wy0 + wh * 0.62)], fill=fr, width=10)
    # curtains + rod
    for s in (-1, 1):
        x = (wx0 if s < 0 else wx1) + s * W * (0.04 if L else 0.0)
        cw = W * (0.035 if L else 0.045)
        if not L:
            x = (wx0 + cw * 0.3) if s < 0 else (wx1 - cw * 0.3)
        d.rounded_rectangle([x - cw, wy0 - H * 0.03, x + cw, wy1 + H * 0.03], 28, fill=(250, 165, 180), outline=OUT, width=5)
        for k in range(4):
            yy = wy0 + wh * (0.12 + 0.25 * k)
            E(d, x, yy, 9, 9, (255, 236, 240), w=0)
    d.rounded_rectangle([wx0 - W * 0.08, wy0 - H * 0.055, wx1 + W * 0.08, wy0 - H * 0.035], 8, fill=(200, 150, 110), outline=OUT, width=4)
    # ribbon string with 4 wooden pegs (hooks) across the window top
    sy = wy0 + H * (0.035 if L else 0.03)
    n = 4
    hooks = []
    xs = [wx0 + ww * (0.16 + 0.68 * k / (n - 1)) for k in range(n)]
    pts = [(wx0 - 10, sy - 6)] + [(x, sy + (8 if k % 2 == 0 else 4)) for k, x in enumerate(xs)] + [(wx1 + 10, sy - 6)]
    d.line(pts, fill=(235, 120, 140), width=6)
    for k, x in enumerate(xs):
        y = sy + (8 if k % 2 == 0 else 4)
        d.rounded_rectangle([x - 7, y - 16, x + 7, y + 10], 4, fill=(225, 180, 130), outline=OUT, width=3)
        hooks.append((x / W, (y + 8) / H))
    LIGHT_HOOKS[not L] = hooks
    # window seat + pillows
    sy0 = wy1 + 20
    d.rounded_rectangle([wx0 - W * 0.04, sy0, wx1 + W * 0.04, sy0 + H * 0.07], 14, fill=(205, 150, 110), outline=OUT, width=5)
    d.rounded_rectangle([wx0 - W * 0.035, sy0 - H * 0.022, wx1 + W * 0.035, sy0 + H * 0.016], 14, fill=(140, 200, 190), outline=OUT, width=4)
    for k, col in enumerate(((255, 210, 90), (250, 160, 180), (150, 190, 245))):
        px = wx0 + ww * (0.1 + 0.4 * k)
        pw = W * (0.04 if L else 0.065)
        d.rounded_rectangle([px - pw, sy0 - H * 0.075, px + pw, sy0 - H * 0.015], 24, fill=col, outline=OUT, width=4)
    # floor + round rug
    d.rectangle([0, H * ground, W, H], fill=(214, 165, 122))
    for k in range(1, 6):
        y = H * ground + (H - H * ground) * k / 6
        d.line([0, y, W, y], fill=(192, 145, 105), width=3)
    d.rectangle([0, H * ground - 8, W, H * ground + 4], fill=(255, 246, 232))
    rx, ry = W * 0.5, H * (ground + 0.06)
    rw, rh = W * (0.36 if L else 0.46), H * (0.06 if L else 0.05)
    d.ellipse([rx - rw, ry - rh, rx + rw, ry + rh], fill=(190, 215, 250), outline=(160, 190, 235), width=6)
    d.ellipse([rx - rw * 0.78, ry - rh * 0.72, rx + rw * 0.78, ry + rh * 0.72], outline=(235, 244, 255), width=6)
    return im, None, stars


LANE_LULU_WIN = {}


def _cottage(d, x, base, w, hgt, wall, roof, door, win_glow, wincol=(60, 70, 120)):
    """simple snowy cottage; returns the window box."""
    d.rectangle([x - w / 2, base - hgt, x + w / 2, base], fill=wall, outline=OUT, width=5)
    d.polygon([(x - w * 0.66, base - hgt), (x, base - hgt - w * 0.55), (x + w * 0.66, base - hgt)], fill=roof, outline=OUT)
    d.polygon([(x - w * 0.66, base - hgt), (x, base - hgt - w * 0.55), (x + w * 0.66, base - hgt), (x + w * 0.5, base - hgt + 18), (x - w * 0.5, base - hgt + 18)], fill=(250, 252, 255), outline=OUT)
    dw = w * 0.2
    d.rounded_rectangle([x + w * 0.12, base - hgt * 0.55, x + w * 0.12 + dw, base], 14, fill=door, outline=OUT, width=4)
    E(d, x + w * 0.12 + dw * 0.75, base - hgt * 0.27, 5, 5, (255, 215, 90, 255), w=0)
    bx0, by0, bx1, by1 = x - w * 0.4, base - hgt * 0.8, x - w * 0.02, base - hgt * 0.25
    d.rectangle([bx0 - 8, by0 - 8, bx1 + 8, by1 + 8], fill=(255, 250, 240), outline=OUT, width=4)
    d.rectangle([bx0, by0, bx1, by1], fill=(255, 214, 140) if win_glow else wincol)
    d.rectangle([x - w * 0.5, base - 10, x + w * 0.5, base + 6], fill=(250, 252, 255))
    return (bx0, by0, bx1, by1)


def _lantern_lane(W, H, ground, rnd):
    """ep040: the snowy lane between Honey's cottage (left: cream walls, red door, big window glowing with 4
    star lights red-yellow-red-yellow) and Lulu's little lavender cottage (right: purple door, a DARK window
    where the blue star goes — art.LANE_LULU_WIN = bottom-centre (x, y) for a `wlight_blue_nohang` prop),
    at blue winter dusk: periwinkle-to-peach sky, first stars, a rising moon, a lamp post with a red bow,
    snow-capped fence, a trodden path. Friends stand at landscape x 0.33-0.72 (Lulu at her door ~0.86)."""
    L = W > H
    stars = []
    im = grad(W, H, (48, 58, 136), (255, 182, 168))
    d = ImageDraw.Draw(im)
    for i in range(40):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * 0.32)
        stars.append((x, y, rnd.uniform(1.6, 3.4), rnd.uniform(0, 6.28)))
    mx, my = W * (0.56 if L else 0.5), H * (0.16 if L else 0.15)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse([mx - 120, my - 120, mx + 120, my + 120], fill=(255, 245, 210, 110))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    E(d, mx, my, 48, 48, (255, 246, 214, 255), w=0)
    hills(d, W, H, ground - 0.16, 0.05, (200, 205, 238), 2)
    hills(d, W, H, ground - 0.08, 0.04, (226, 230, 250), 5)
    d.rectangle([0, H * ground, W, H], fill=(240, 243, 255))
    # fence across the middle
    fy = H * (ground - 0.02)
    d.rectangle([0, fy - H * 0.06, W, fy - H * 0.05], fill=(190, 140, 110))
    for x in range(0, W, int(W * (0.05 if L else 0.09))):
        d.rectangle([x, fy - H * 0.085, x + 14, fy], fill=(205, 155, 120), outline=OUT, width=2)
        E(d, x + 7, fy - H * 0.085, 11, 6, (255, 255, 255, 255), w=0)
    # Honey's cottage left + Lulu's cottage right
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if L:
        hw, hh, hb = W * 0.26, H * 0.36, H * (ground + 0.005)
        bx = _cottage(d, W * 0.13, hb, hw, hh, (255, 240, 215), (230, 120, 120), (230, 90, 90), True)
        lw, lh = W * 0.2, H * 0.30
        lx = W * 0.88
    else:
        hw, hh, hb = W * 0.44, H * 0.17, H * (ground - 0.06)
        bx = _cottage(d, W * 0.22, hb, hw, hh, (255, 240, 215), (230, 120, 120), (230, 90, 90), True)
        lw, lh = W * 0.36, H * 0.14
        lx = W * 0.8
    # 4 glowing star lights in Honey's window
    bx0, by0, bx1, by1 = bx
    for k, col in enumerate(("red", "yellow", "red", "yellow")):
        x = bx0 + (bx1 - bx0) * (0.14 + 0.24 * k)
        y = by0 + (by1 - by0) * (0.3 + 0.12 * (k % 2))
        d.line([(x, by0), (x, y)], fill=OUT, width=2)
        _mini_star(d, x, y + (bx1 - bx0) * 0.08, (bx1 - bx0) * 0.115, col, gl)
    lb = _cottage(d, lx, H * (ground + 0.005) if L else H * (ground - 0.06), lw, lh, (214, 196, 240), (150, 110, 170), (160, 120, 200), False)
    LANE_LULU_WIN[not L] = (((lb[0] + lb[2]) / 2) / W, (lb[3] - (lb[3] - lb[1]) * 0.08) / H)
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    for k, col in enumerate(("red", "yellow", "red", "yellow")):
        x = bx0 + (bx1 - bx0) * (0.14 + 0.24 * k)
        y = by0 + (by1 - by0) * (0.3 + 0.12 * (k % 2))
        _mini_star(d, x, y + (bx1 - bx0) * 0.08, (bx1 - bx0) * 0.115, col)
    # lamp post with a red bow
    px = W * (0.62 if L else 0.56)
    ptop = H * (ground - 0.42 if L else ground - 0.30)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse([px - 90, ptop - 90, px + 90, ptop + 90], fill=(255, 230, 150, 150))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(im)
    d.rectangle([px - 8, ptop, px + 8, H * ground], fill=(80, 80, 110), outline=OUT, width=3)
    d.rounded_rectangle([px - 26, ptop - 50, px + 26, ptop + 4], 10, fill=(255, 236, 160), outline=OUT, width=4)
    d.polygon([(px - 34, ptop - 50), (px, ptop - 74), (px + 34, ptop - 50)], fill=(80, 80, 110), outline=OUT)
    E(d, px, ptop - 72, 12, 7, (255, 255, 255, 255), w=0)
    d.polygon([(px, ptop + 40), (px - 26, ptop + 24), (px - 26, ptop + 56)], fill=(230, 80, 90), outline=OUT)
    d.polygon([(px, ptop + 40), (px + 26, ptop + 24), (px + 26, ptop + 56)], fill=(230, 80, 90), outline=OUT)
    # trodden path + sparkles
    d.ellipse([W * 0.15, H * (ground + 0.03), W * 0.85, H * (ground + 0.11)], fill=(222, 228, 248))
    for i in range(30):
        x, y = rnd.uniform(0, W), rnd.uniform(H * ground, H)
        d.line([x - 5, y, x + 5, y], fill=(255, 255, 255), width=2)
    return im, None, stars


_background_base7 = background


def background(kind, W, H):
    if kind == "light_window":
        return _light_window(W, H, 0.86 if W > H else 0.74, random.Random(40))
    if kind == "lantern_lane":
        return _lantern_lane(W, H, 0.86 if W > H else 0.74, random.Random(41))
    return _background_base7(kind, W, H)


for _c in ("red", "yellow", "blue", "green"):
    CHARS["wlight_" + _c] = dict(fn=star_light, kw=dict(col=_c, lit=True), h=0.10)
    CHARS["wlight_%s_off" % _c] = dict(fn=star_light, kw=dict(col=_c, lit=False), h=0.10)
    CHARS["wlight_%s_nohang" % _c] = dict(fn=star_light, kw=dict(col=_c, lit=True, hang=False), h=0.10)
    CHARS["paperstar_" + _c] = dict(fn=star_light, kw=dict(col=_c, lit=False, hang=False), h=0.10)
CHARS["pip_starhead"] = dict(fn=pup_starhead, kw=dict(), h=0.436)


# ---------------------------------------------------------------- ep041: Lulu Lamb's Jingle Bells Sing-Along
JB_COLS = {"yellow": ((255, 205, 60, 255), (255, 240, 170, 255), (215, 160, 40, 255)),
           "red": ((240, 85, 95, 255), (255, 175, 175, 255), (185, 55, 70, 255)),
           "blue": ((95, 150, 240, 255), (185, 215, 255, 255), (60, 105, 200, 255)),
           "green": ((100, 195, 115, 255), (190, 240, 185, 255), (60, 145, 85, 255)),
           "pink": ((250, 140, 190, 255), (255, 210, 230, 255), (215, 95, 150, 255))}
CARD, CARD_D, CARD_L = (222, 176, 116, 255), (190, 140, 85, 255), (238, 200, 145, 255)


def _jbell(d, cx, cy, r, col="yellow", face=False, eyes="open"):
    """a round jingle (sleigh) bell: shiny ball, loop on top, slot + little ball at the bottom."""
    c1, c2, c3 = JB_COLS[col]
    E(d, cx, cy - r * 1.02, r * 0.26, r * 0.22, (255, 250, 235, 0), ol=OUT, w=max(3, int(r * 0.09)))
    E(d, cx, cy, r, r, c1, w=max(3, int(r * 0.08)))
    d.arc([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72], 200, 260, fill=c2, width=max(3, int(r * 0.13)))
    d.line([cx - r * 0.96, cy + r * 0.08, cx + r * 0.96, cy + r * 0.08], fill=c3, width=max(2, int(r * 0.07)))
    d.line([cx, cy + r * 0.3, cx, cy + r * 0.72], fill=OUT, width=max(2, int(r * 0.09)))
    E(d, cx, cy + r * 0.72, r * 0.13, r * 0.13, OUT, w=0)
    if face:
        ey = cy - r * 0.28
        if eyes == "closed":
            d.arc([cx - r * 0.45, ey - r * 0.1, cx - r * 0.17, ey + r * 0.14], 200, 340, fill=OUT, width=max(2, int(r * 0.07)))
            d.arc([cx + r * 0.17, ey - r * 0.1, cx + r * 0.45, ey + r * 0.14], 200, 340, fill=OUT, width=max(2, int(r * 0.07)))
        else:
            E(d, cx - r * 0.3, ey, r * 0.09, r * 0.12, OUT, w=0); E(d, cx + r * 0.3, ey, r * 0.09, r * 0.12, OUT, w=0)
            E(d, cx - r * 0.27, ey - r * 0.05, r * 0.035, r * 0.035, (255, 255, 255, 255), w=0)
            E(d, cx + r * 0.33, ey - r * 0.05, r * 0.035, r * 0.035, (255, 255, 255, 255), w=0)
        d.arc([cx - r * 0.18, ey + r * 0.02, cx + r * 0.18, ey + r * 0.26], 20, 160, fill=OUT, width=max(2, int(r * 0.07)))
        E(d, cx - r * 0.55, ey + r * 0.16, r * 0.12, r * 0.07, (255, 140, 170, 170), w=0)
        E(d, cx + r * 0.55, ey + r * 0.16, r * 0.12, r * 0.07, (255, 140, 170, 170), w=0)


def jingle_bell(eyes="open", m=0, h=150, col="yellow", ring=False):
    """ep041: one cute jingle bell with a smiley face (counting / colour prop). ring=True adds jingle lines."""
    W, H = 520, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _jbell(d, 260, 320, 200, col, face=True, eyes=eyes)
    if ring:
        for s in (-1, 1):
            for k, (a, b) in enumerate(((40, 26), (70, 40))):
                d.arc([260 - 235 - k * 20 + (0 if s < 0 else 0), 120 - k * 20, 260 + 235 + k * 20, 520 + k * 20],
                      (150 if s < 0 else -30) + 8, (210 if s < 0 else 30) - 8, fill=(255, 215, 90, 255), width=8)
    return finish(im, (int(h * W / H), h))


def bell_stick(eyes="open", m=0, h=150):
    """ep041: a little hand-held bell stick: wooden handle with a red bow and three golden jingle bells."""
    W, H = 360, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([158, 300, 202, 630], 20, fill=(205, 150, 100, 255), outline=OUT, width=7)
    d.rounded_rectangle([110, 230, 250, 320], 30, fill=(240, 90, 100, 255), outline=OUT, width=7)
    for s in (-1, 1):
        d.polygon([(180, 275), (180 + s * 110, 230), (180 + s * 110, 320)], fill=(240, 90, 100, 255), outline=OUT, width=6)
    E(d, 180, 275, 26, 24, (255, 140, 150, 255), w=6)
    for (x, y) in ((95, 140), (265, 140), (180, 80)):
        _jbell(d, x, y, 70, "yellow")
    for (x, y) in ((25, 60), (335, 60), (40, 230), (320, 230)):  # jingle sparkles
        d.line([x - 16, y, x + 16, y], fill=(255, 215, 90, 255), width=6)
        d.line([x, y - 16, x, y + 16], fill=(255, 215, 90, 255), width=6)
    return finish(im, (int(h * W / H), h))


def bell_ribbon(eyes="open", m=0, h=150, n=5):
    """ep041: a long red ribbon with n coloured jingle bells (yellow, red, blue, green, pink) - counting prop."""
    W, H = 1500, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(20 + i * 29, 90 + 40 * math.sin(i / 50 * math.pi * 2)) for i in range(51)]
    d.line(pts, fill=OUT, width=34)
    d.line(pts, fill=(235, 80, 95, 255), width=24)
    for s in (-1, 1):
        d.polygon([(40, 90), (40 + s * 0 - 30, 20), (40 - 30, 160)], fill=(235, 80, 95, 255), outline=OUT)
    cols = ["yellow", "red", "blue", "green", "pink"]
    for k in range(n):
        x = 190 + k * 280
        y0 = 90 + 40 * math.sin((x - 20) / 29 / 50 * math.pi * 2)
        d.line([(x, y0), (x, y0 + 80)], fill=OUT, width=6)
        _jbell(d, x, y0 + 200, 105, cols[k], face=True, eyes=eyes)
    return finish(im, (int(h * W / H), h))


def box_sleigh(eyes="open", m=0, h=150, deco=True, runners=True, rope=True):
    """ep041: Mama's big cardboard box, front view. deco=False = a plain brown box with open flaps
    (list it AFTER a friend to put them IN the box); deco=True = the pretend sleigh: paper stars, a red
    ribbon with 5 jingle bells, wooden runners with a curl, and a pulling rope off to the right that ends in
    a loop handle (Mama holds it). Friends stand IN it: list the box AFTER them. The box front spans
    ~x 6%-62% of the sprite width when rope=True."""
    W, H = (1700 if rope else 1100), 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 90, 1010, 250, 650
    if rope:
        d.line([(x1 + 40, 470), (1300, 520), (1560, 470)], fill=OUT, width=20)
        d.line([(x1 + 40, 470), (1300, 520), (1560, 470)], fill=(240, 220, 170, 255), width=11)
        E(d, 1615, 455, 62, 50, (0, 0, 0, 0), ol=OUT, w=18)
        d.ellipse([1553, 405, 1677, 505], outline=(240, 220, 170, 255), width=9)
    # side face (3D) + front face
    d.polygon([(x1, y0), (x1 + 70, y0 - 50), (x1 + 70, y1 - 50), (x1, y1)], fill=CARD_D, outline=OUT)
    d.line([(x1, y0), (x1 + 70, y0 - 50), (x1 + 70, y1 - 50), (x1, y1)], fill=OUT, width=8)
    # open flaps
    d.polygon([(x0, y0), (x0 - 70, y0 - 120), (x0 + 380, y0 - 140), (x0 + 450, y0)], fill=CARD_L, outline=OUT)
    d.line([(x0, y0), (x0 - 70, y0 - 120), (x0 + 380, y0 - 140), (x0 + 450, y0)], fill=OUT, width=7)
    d.polygon([(x1 - 450, y0), (x1 - 380, y0 - 140), (x1 + 80, y0 - 120), (x1, y0)], fill=CARD_L, outline=OUT)
    d.line([(x1 - 450, y0), (x1 - 380, y0 - 140), (x1 + 80, y0 - 120), (x1, y0)], fill=OUT, width=7)
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=OUT, width=9)
    d.rectangle([x0 + 10, y0 + 10, x1 - 10, y0 + 36], fill=CARD_L)
    for k in range(5):  # cardboard ripples
        d.line([(x0 + 60 + k * 190, y0 + 60), (x0 + 30 + k * 190, y1 - 40)], fill=(208, 160, 102, 255), width=4)
    if not deco:
        d.rectangle([(x0 + x1) / 2 - 70, y0, (x0 + x1) / 2 + 70, y0 + 120], fill=(200, 185, 160, 255))  # tape
        d.line([((x0 + x1) / 2 - 70, y0 + 120), ((x0 + x1) / 2 + 70, y0 + 120)], fill=(170, 150, 120, 255), width=4)
        for (x, y) in ((x0 + 150, y0 + 250), (x1 - 160, y0 + 230)):  # little arrows 'this way up'
            d.polygon([(x, y - 40), (x - 30, y), (x + 30, y)], fill=(150, 110, 70, 255))
            d.rectangle([x - 10, y, x + 10, y + 40], fill=(150, 110, 70, 255))
        return finish(im, (int(h * W / H), h))
    if runners:
        for xx in (x0 + 60, x1 - 120):
            d.rectangle([xx, y1, xx + 60, y1 + 50], fill=(205, 150, 100, 255), outline=OUT, width=6)
        d.rounded_rectangle([x0 - 40, y1 + 45, x1 + 60, y1 + 85], 20, fill=(205, 150, 100, 255), outline=OUT, width=7)
        d.arc([x1 + 10, y1 - 20, x1 + 140, y1 + 85], 270, 450, fill=OUT, width=20)
        d.arc([x1 + 10, y1 - 20, x1 + 140, y1 + 85], 270, 450, fill=(205, 150, 100, 255), width=10)
    # paper stars
    for (x, y, r, c) in ((x0 + 120, y0 + 300, 60, (255, 210, 80, 255)), (x0 + 470, y0 + 330, 55, (150, 200, 250, 255)),
                         (x1 - 130, y0 + 300, 60, (255, 160, 190, 255))):
        d.polygon(star_pts(x, y, r, r * 0.5), fill=c, outline=OUT, width=6)
    # red ribbon with 5 bells
    d.line([(x0 + 10, y0 + 70), ((x0 + x1) / 2, y0 + 120), (x1 - 10, y0 + 70)], fill=OUT, width=30)
    d.line([(x0 + 10, y0 + 70), ((x0 + x1) / 2, y0 + 120), (x1 - 10, y0 + 70)], fill=(235, 80, 95, 255), width=20)
    for k, col in enumerate(("yellow", "red", "blue", "green", "pink")):
        x = x0 + 120 + k * 170
        yy = y0 + 70 + 50 * (1 - abs(x - (x0 + x1) / 2) / ((x1 - x0) / 2)) + 60
        _jbell(d, x, yy, 50, col)
    return finish(im, (int(h * W / H), h))


def lamb_bellhat(eyes="open", m=0, h=400):
    """ep041 funny moment: a golden jingle bell got tied onto Lulu's hat pompom (lulu_winter outfit),
    so every time she nods: jingle! (voice = lulu)."""
    base = lamb(eyes=eyes, m=m, h=1000, costume="hat+scarf+mitts+boots")
    bw = base.width
    im = Image.new("RGBA", (bw, 1120), (0, 0, 0, 0))
    im.alpha_composite(base, (0, 120))
    a = np.array(base)[:, :, 3]
    ys, xs = np.nonzero(a > 40)
    top = ys.min() + 120
    cx = int(xs[ys == ys.min()].mean())
    d = ImageDraw.Draw(im)
    _jbell(d, cx, top - 10, 78, "yellow")
    for (x, y) in ((cx - 130, top - 60), (cx + 130, top - 50), (cx + 150, top + 40)):
        d.line([x - 18, y, x + 18, y], fill=(255, 215, 90, 255), width=6)
        d.line([x, y - 18, x, y + 18], fill=(255, 215, 90, 255), width=6)
    W, H = im.size
    return finish(im, (int(h * W / H), h))


CHARS.update({
    "bell_stick": dict(fn=bell_stick, kw=dict(), h=0.12),
    "bell_ribbon": dict(fn=bell_ribbon, kw=dict(), h=0.10),
    "box_plain": dict(fn=box_sleigh, kw=dict(deco=False, rope=False), h=0.22),
    "box_sleigh": dict(fn=box_sleigh, kw=dict(), h=0.22),
    "lulu_bellhat": dict(fn=lamb_bellhat, kw=dict(), h=0.448),
})
for _c in JB_COLS:
    CHARS["jbell_" + _c] = dict(fn=jingle_bell, kw=dict(col=_c), h=0.08)
    CHARS["jbell_%s_ring" % _c] = dict(fn=jingle_bell, kw=dict(col=_c, ring=True), h=0.08)
for _n in range(1, 6):
    CHARS["bell_ribbon%d" % _n] = dict(fn=bell_ribbon, kw=dict(n=_n), h=0.10)
CHARS["box_sleigh_nr"] = dict(fn=box_sleigh, kw=dict(rope=False), h=0.22)


# ---------------------------------------------------------------- ep042: Pip Puppy's Snuggle Blanket Bedtime
PATCH_COLS = {"red": ((240, 95, 105, 255), (255, 185, 185, 255)), "yellow": ((255, 205, 70, 255), (255, 240, 170, 255)),
              "blue": ((100, 150, 240, 255), (190, 215, 255, 255)), "green": ((110, 195, 120, 255), (195, 240, 190, 255)),
              "pink": ((248, 150, 195, 255), (255, 215, 235, 255)), "orange": ((248, 155, 75, 255), (255, 215, 165, 255))}
PATCH_SYM = {"red": "heart", "yellow": "star", "blue": "moon", "green": "leaf", "pink": "flower", "orange": "paw"}
BLANKET_ORDER = ["red", "yellow", "blue", "green", "pink", "orange"]
BL_TRIM = (255, 250, 240, 255)


def _patch_sym(d, cx, cy, r, sym, col=(255, 255, 255, 255), bg=(0, 0, 0, 0)):
    if sym == "heart":
        d.polygon([(cx, cy + r * 0.85), (cx - r * 0.95, cy - r * 0.05), (cx, cy - r * 0.35), (cx + r * 0.95, cy - r * 0.05)], fill=col)
        E(d, cx - r * 0.45, cy - r * 0.3, r * 0.52, r * 0.5, col, w=0)
        E(d, cx + r * 0.45, cy - r * 0.3, r * 0.52, r * 0.5, col, w=0)
    elif sym == "star":
        d.polygon(star_pts(cx, cy + r * 0.05, r, r * 0.45), fill=col)
    elif sym == "moon":
        E(d, cx, cy, r * 0.9, r * 0.9, col, w=0)
        E(d, cx + r * 0.42, cy - r * 0.28, r * 0.75, r * 0.75, bg, w=0)
    elif sym == "leaf":
        d.polygon([(cx, cy - r), (cx + r * 0.7, cy - r * 0.1), (cx, cy + r * 0.8), (cx - r * 0.7, cy - r * 0.1)], fill=col)
        E(d, cx, cy - r * 0.1, r * 0.62, r * 0.8, col, w=0)
        d.line([(cx, cy - r * 0.7), (cx, cy + r)], fill=(80, 150, 90, 255), width=max(3, int(r * 0.1)))
    elif sym == "flower":
        for k in range(5):
            a = k * 2 * math.pi / 5 - math.pi / 2
            E(d, cx + math.cos(a) * r * 0.5, cy + math.sin(a) * r * 0.5, r * 0.36, r * 0.36, col, w=0)
        E(d, cx, cy, r * 0.3, r * 0.3, (255, 215, 80, 255), w=0)
    elif sym == "paw":
        E(d, cx, cy + r * 0.3, r * 0.5, r * 0.42, col, w=0)
        for (dx, dy) in ((-0.55, -0.25), (-0.2, -0.6), (0.2, -0.6), (0.55, -0.25)):
            E(d, cx + dx * r, cy + dy * r, r * 0.2, r * 0.24, col, w=0)


def _patch(im, d, box, col, sym=None, face=False):
    """One fabric patch: soft square with a dashed white stitch line and a little picture (works on any quad)."""
    x0, y0, x1, y1 = box
    c1, c2 = PATCH_COLS[col]
    d.rectangle([x0, y0, x1, y1], fill=c1, outline=OUT, width=6)
    m = (x1 - x0) * 0.09
    # dashed stitches
    L = [(x0 + m, y0 + m), (x1 - m, y0 + m), (x1 - m, y1 - m), (x0 + m, y1 - m), (x0 + m, y0 + m)]
    for (ax, ay), (bx, by) in zip(L, L[1:]):
        n = 7
        for k in range(n):
            if k % 2 == 0:
                t0, t1 = k / n, (k + 1) / n
                d.line([(ax + (bx - ax) * t0, ay + (by - ay) * t0), (ax + (bx - ax) * t1, ay + (by - ay) * t1)],
                       fill=(255, 255, 255, 220), width=max(3, int((x1 - x0) * 0.025)))
    if sym:
        cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0) * 0.3
        _patch_sym(d, cx, cy, r, sym, c2, c1)
        if face:
            E(d, cx - r * 0.3, cy - r * 0.05, r * 0.08, r * 0.1, OUT, w=0)
            E(d, cx + r * 0.3, cy - r * 0.05, r * 0.08, r * 0.1, OUT, w=0)
            d.arc([cx - r * 0.2, cy, cx + r * 0.2, cy + r * 0.3], 20, 160, fill=OUT, width=max(3, int(r * 0.07)))


def fabric_patch(eyes="open", m=0, h=150, col="red"):
    """ep042: one big patch from Pip's blanket (colour + picture, with a tiny smile) for colour games."""
    W = H = 400
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 380, 380], 40, fill=PATCH_COLS[col][0], outline=OUT, width=9)
    _patch(im, d, (20, 20, 380, 380), col, PATCH_SYM[col], face=True)
    d.rounded_rectangle([20, 20, 380, 380], 40, outline=OUT, width=9)
    return finish(im, (int(h * W / H), h))


def patch_blanket(eyes="open", m=0, h=150, n=6, glow=None):
    """ep042: Pip's new patchwork blanket held up flat: 3 x 2 patches (red heart, yellow star, blue moon /
    green leaf, pink flower, orange paw) inside a cream scalloped trim. n<6 = only the first n patches
    sewn (rest are plain cream). glow = colour name to give a golden highlight ring."""
    W, H = 1000, 720
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(14):                       # scalloped trim
        x = 60 + i * 67
        E(d, x, 50, 36, 36, BL_TRIM, w=6); E(d, x, 670, 36, 36, BL_TRIM, w=6)
    for j in range(10):
        y = 60 + j * 67
        E(d, 50, y, 36, 36, BL_TRIM, w=6); E(d, 950, y, 36, 36, BL_TRIM, w=6)
    d.rectangle([40, 40, 960, 680], fill=BL_TRIM, outline=OUT, width=7)
    cw, ch = 280, 290
    for k, col in enumerate(BLANKET_ORDER):
        r, c = divmod(k, 3)
        box = (80 + c * cw, 70 + r * ch, 80 + (c + 1) * cw, 70 + (r + 1) * ch)
        if k < n:
            _patch(im, d, box, col, PATCH_SYM[col])
        else:
            d.rectangle(box, fill=(250, 240, 225, 255), outline=OUT, width=6)
        if glow == col:
            d.rectangle([box[0] - 8, box[1] - 8, box[2] + 8, box[3] + 8], outline=(255, 215, 60, 255), width=16)
    return finish(im, (int(h * W / H), h))


def blanket_cover(eyes="open", m=0, h=150, cols=3, rows=2):
    """ep042: the patchwork blanket lying over friends in bed (front view with a little perspective: the far
    edge is narrower and the rows are squashed). List it AFTER the friends it covers.
    cols=3 rows=2 = the LONG way across (wide, fits two friends); cols=2 rows=3 = the SHORT way (fits one)."""
    cw = 330
    W = cols * cw + 80
    H = 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top, bot = 40, 380
    inset = 50
    def P(u, v):  # u 0..1 across, v 0..1 from far (top) to near (bottom)
        xl = 40 + inset * (1 - v); xr = W - 40 - inset * (1 - v)
        return (xl + (xr - xl) * u, top + (bot - top) * v)
    # soft cream trim bumps along the near edge
    for i in range(int(W / 60)):
        E(d, 50 + i * 60, bot + 4, 32, 26, BL_TRIM, w=5)
    order = BLANKET_ORDER if cols == 3 else ["red", "yellow", "blue", "green", "pink", "orange"]
    for k, col in enumerate(order):
        r, c = divmod(k, cols)
        v0, v1 = r / rows, (r + 1) / rows
        u0, u1 = c / cols, (c + 1) / cols
        quad = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]
        c1, c2 = PATCH_COLS[col]
        d.polygon(quad, fill=c1, outline=OUT, width=6)
        cx = sum(p[0] for p in quad) / 4; cy = sum(p[1] for p in quad) / 4
        rr = min(quad[1][0] - quad[0][0], quad[3][1] - quad[0][1]) * 0.28
        _patch_sym(d, cx, cy, rr, PATCH_SYM[col], c2, c1)
    d.polygon([P(0, 0), P(1, 0), P(1, 1), P(0, 1)], outline=OUT, width=8)
    # top fold (the turned-down edge under the chins)
    d.rounded_rectangle([P(0, 0)[0] - 10, top - 26, P(1, 0)[0] + 10, top + 16], 18, fill=BL_TRIM, outline=OUT, width=7)
    return finish(im, (int(h * W / H), h))


def blanket_lump(eyes="open", m=0, h=150):
    """ep042 guess/funny: a patchwork blanket mound (a 'walking blanket'). List it AFTER Pip placed lower so only
    his floppy ears peek out; two tiny paws peek out at the bottom."""
    W, H = 1000, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.chord([40, 60, 960, 1180], 180, 360, fill=255)
    md.rectangle([40, 600, 960, 620], fill=255)
    pat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pat)
    cw = 250
    for k in range(12):
        r, c = divmod(k, 4)
        col = BLANKET_ORDER[(k + r) % 6]
        box = (c * cw, 40 + r * 200, (c + 1) * cw, 40 + (r + 1) * 200)
        _patch(pat, pd, box, col, PATCH_SYM[col])
    im.paste(pat, (0, 0), mask)
    d = ImageDraw.Draw(im)
    d.arc([40, 60, 960, 1180], 180, 360, fill=OUT, width=9)
    for i in range(16):
        E(d, 60 + i * 59, 615, 30, 22, BL_TRIM, w=5)
    for x in (380, 620):                      # little paws peeking out
        E(d, x, 628, 52, 12, (240, 205, 150, 255), w=0)
    return finish(im, (int(h * W / H), h))


def pup_burrito(eyes="open", m=0, h=400):
    """ep042 funny moment: Pip rolled up in his patchwork blanket like a cosy 'blanket burrito' - only his
    head pokes out, a little spiral roll at the side (voice = pip)."""
    im = puppy(eyes=eyes, m=m, h=1000, costume="pajamas")
    im = im.resize((900, 1000), Image.LANCZOS) if im.size != (900, 1000) else im.copy()
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([190, 600, 710, 995], 150, fill=255)
    pat = Image.new("RGBA", im.size, (0, 0, 0, 0))
    pd = ImageDraw.Draw(pat)
    for k in range(8):
        r, c = divmod(k, 2)
        col = BLANKET_ORDER[(k + r) % 6]
        _patch(pat, pd, (190 + c * 260, 600 + r * 100 - 20, 190 + (c + 1) * 260, 600 + (r + 1) * 100 - 20 + 40), col, PATCH_SYM[col])
    lay.paste(pat, (0, 0), mask)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([190, 600, 710, 995], 150, outline=OUT, width=8)
    d.rounded_rectangle([200, 585, 700, 650], 30, fill=BL_TRIM, outline=OUT, width=7)   # cosy collar fold
    # spiral roll end on the right
    E(d, 700, 820, 75, 120, PATCH_COLS["blue"][0], w=8)
    for rr in (85, 55, 28):
        d.arc([700 - rr * 0.6, 820 - rr, 700 + rr * 0.6, 820 + rr], 90, 400, fill=BL_TRIM, width=8)
    im.alpha_composite(lay)
    return finish(im, (int(h * 900 / 1000), h))


CHARS.update({
    "patch_blanket": dict(fn=patch_blanket, kw=dict(), h=0.30),
    "blanket_wide": dict(fn=blanket_cover, kw=dict(cols=3, rows=2), h=0.22),
    "blanket_narrow": dict(fn=blanket_cover, kw=dict(cols=2, rows=3), h=0.22),
    "blanket_lump": dict(fn=blanket_lump, kw=dict(), h=0.20),
    "pip_burrito": dict(fn=pup_burrito, kw=dict(), h=0.40),
})
for _n in range(7):
    CHARS["patch_blanket%d" % _n] = dict(fn=patch_blanket, kw=dict(n=_n), h=0.30)
for _c in BLANKET_ORDER:
    CHARS["patch_" + _c] = dict(fn=fabric_patch, kw=dict(col=_c), h=0.10)
    CHARS["patch_blanket_glow_" + _c] = dict(fn=patch_blanket, kw=dict(glow=_c), h=0.30)


# ---------------------------------------------------------------- ep043: Where Did Sammy Hide the Nut?
SQ_FUR, SQ_DARK, SQ_BELLY = (214, 128, 74, 255), (170, 92, 52, 255), (255, 232, 200, 255)


def _sq_tail(d, pts, w):
    """Big bushy squirrel tail: a chain of overlapping fluffy circles along pts (outlined first)."""
    for (x, y, r) in pts:
        E(d, x, y, r * w, r * w, SQ_FUR, w=9)
    for (x, y, r) in pts:
        E(d, x, y, r * w - 9, r * w - 9, SQ_FUR, w=0)
    for (x, y, r) in pts[1:-1:2]:   # soft lighter fluff lines
        d.arc([x - r * w * 0.6, y - r * w * 0.6, x + r * w * 0.6, y + r * w * 0.6], 200, 290, fill=(240, 170, 115, 255), width=10)


def squirrel(eyes="open", m=0, h=400, nut=False, tail="up", scarf=True, snowy=False):
    """ep043 new friend Sammy Squirrel: a round orange-brown squirrel with a cream tummy, tufted ears,
    a mint-green scarf and a HUGE bushy tail. tail = "up" (curls up behind him), "brella" (curled over his
    head like an umbrella), nut=True holds an acorn in both paws. snowy=True = snow on his head + tail tip."""
    W, H = 1000, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if tail == "up":
        pts = [(640, 880, 1.0), (760, 780, 1.1), (820, 640, 1.2), (800, 490, 1.25), (730, 360, 1.2), (640, 280, 1.05), (580, 230, 0.85)]
        _sq_tail(d, [(x, y, 95) for (x, y, _) in pts][:1] + [(x, y, 95 * s) for (x, y, s) in pts[1:]], 1.0)
    elif tail == "brella":
        pts = [(640, 880, 0.9), (780, 760, 1.0), (840, 600, 1.05), (820, 430, 1.1), (740, 280, 1.15), (600, 170, 1.15),
               (440, 120, 1.1), (290, 150, 1.0), (190, 230, 0.85)]
        _sq_tail(d, [(x, y, 90 * s) for (x, y, s) in pts], 1.0)
    # feet + body
    for side in (-1, 1):
        E(d, 430 + side * 95, 955, 85, 38, SQ_FUR)
    E(d, 430, 770, 190, 200, SQ_FUR)
    E(d, 430, 805, 120, 145, SQ_BELLY, w=0)
    # head
    for side in (-1, 1):   # tufted ears
        bx = 430 + side * 150
        d.polygon([(bx - side * 70, 250), (bx + side * 20, 60), (bx + side * 85, 270)], fill=SQ_FUR, outline=OUT, width=7)
        d.polygon([(bx - side * 40, 245), (bx + side * 18, 125), (bx + side * 60, 255)], fill=(255, 185, 175, 255))
        d.polygon([(bx + side * 5, 95), (bx + side * 20, 30), (bx + side * 38, 100)], fill=SQ_DARK)
    E(d, 430, 400, 255, 225, SQ_FUR)
    E(d, 430, 470, 150, 105, SQ_BELLY, w=0)   # cream muzzle
    for side in (-1, 1):
        eye(d, 430 + side * 100, 380, 50, eyes)
    cheeks(im, [(285, 470), (575, 470)], 55, 32)
    d = ImageDraw.Draw(im)
    E(d, 430, 445, 28, 20, (110, 60, 60, 255), w=4)     # little nose
    mouth(d, 430, 480, 0.85, m)
    if m == 0:   # two tiny front teeth
        d.rounded_rectangle([414, 492, 446, 520], 5, fill=(255, 255, 255, 255), outline=OUT, width=4)
        d.line([430, 494, 430, 518], fill=OUT, width=3)
    if scarf:   # mint scarf with a little tail end
        d.arc([255, 520, 605, 680], 15, 165, fill=(110, 205, 175, 255), width=40)
        d.rounded_rectangle([470, 600, 530, 720], 18, fill=(110, 205, 175, 255), outline=OUT, width=6)
        for yy in (630, 670):
            d.line([476, yy, 524, yy], fill=(255, 255, 255, 255), width=8)
    # paws
    if nut:
        im.alpha_composite(acorn(h=200), (350, 600))
        d = ImageDraw.Draw(im)
        for side in (-1, 1):
            E(d, 430 + side * 75, 700, 45, 38, SQ_FUR)
    else:
        for side in (-1, 1):
            E(d, 430 + side * 105, 760, 42, 52, SQ_FUR)
    if snowy:
        for (x, y, rx, ry) in ((430, 185, 120, 45), (380, 170, 60, 35), (480, 175, 60, 35)):
            E(d, x, y, rx, ry, (255, 255, 255, 255), w=5)
    return finish(im, (int(h * W / H), h))


def squirrel_curl(eyes="closed", m=0, h=300):
    """ep043: Sammy curled up asleep in his leafy nest with his bushy tail over him like a blanket."""
    W, H = 1000, 700
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    E(d, 500, 470, 360, 210, SQ_FUR)                       # curled body
    E(d, 330, 420, 170, 150, SQ_FUR)                       # head
    for side in (-1, 1):
        bx = 330 + side * 95
        d.polygon([(bx - side * 45, 310), (bx + side * 10, 200), (bx + side * 60, 320)], fill=SQ_FUR, outline=OUT, width=7)
    E(d, 330, 420, 170, 150, SQ_FUR)
    E(d, 330, 470, 95, 60, SQ_BELLY, w=0)
    for side in (-1, 1):
        eye(d, 330 + side * 62, 410, 34, eyes)
    E(d, 330, 455, 18, 13, (110, 60, 60, 255), w=3)
    mouth(d, 330, 478, 0.55, m)
    _sq_tail(d, [(x, y, r) for (x, y, r) in ((820, 520, 120), (780, 380, 130), (650, 300, 130), (520, 290, 115), (430, 330, 85))], 1.0)
    # a leafy nest rim in front
    for k in range(11):
        x = 130 + k * 75
        col = [(205, 120, 60, 255), (235, 170, 70, 255), (170, 100, 60, 255)][k % 3]
        E(d, x, 620, 70, 50, col, w=6)
    return finish(im, (int(h * W / H), h))


def acorn(eyes="open", m=0, h=150, face=True):
    """A cute acorn with a little scaly hat, a stem and (optionally) a tiny smiley face."""
    W, H = 300, 380
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([40, 70, 260, 370], 0, 360, fill=(225, 160, 85, 255), outline=OUT, width=8)
    d.arc([75, 120, 160, 300], 120, 200, fill=(245, 200, 130, 255), width=14)
    d.chord([25, 40, 275, 210], 180, 360, fill=(150, 100, 60, 255), outline=OUT, width=8)
    d.rounded_rectangle([25, 112, 275, 140], 12, fill=(150, 100, 60, 255), outline=OUT, width=7)
    for k in range(5):
        for j in range(2):
            x, y = 70 + k * 40 + j * 20, 80 + j * 25
            d.arc([x - 16, y - 10, x + 16, y + 14], 20, 160, fill=(115, 75, 45, 255), width=5)
    d.rounded_rectangle([140, 0, 162, 50], 8, fill=(115, 75, 45, 255), outline=OUT, width=5)
    if face:
        for side in (-1, 1):
            eye(d, 150 + side * 45, 225, 16, eyes)
        cheeks(im, [(90, 262), (210, 262)], 18, 11)
        d = ImageDraw.Draw(im)
        d.arc([125, 250, 175, 285], 20, 160, fill=OUT, width=6)
    return finish(im, (int(h * W / H), h))


def acorn_pile(eyes="open", m=0, h=150, n=5):
    """1-5 acorns in a little heap (for counting)."""
    W, H = 900, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    spots = [(330, 400), (570, 400), (450, 410), (210, 410), (690, 410)][:n]
    if n >= 4:
        spots = [(210, 410), (690, 410)][: n - 3] + [(330, 400), (570, 400), (450, 410)]
    for (x, y) in spots:
        a = acorn(h=250)
        im.alpha_composite(a, (int(x - a.width / 2), int(y - a.height)))
    return finish(im, (int(h * W / H), h))


def snow_mound(eyes="open", m=0, h=150, dug=False, sprout=False):
    """A small round snow mound. dug=True: dug open with an acorn peeking out of the hole and snow flicked
    around. sprout=True: a tiny oak sapling (2 lobed leaves) poking up through the snow (the twist)."""
    W, H = 700, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if sprout:
        d.line([350, 330, 350, 60], fill=(140, 100, 70, 255), width=22)
        d.line([350, 330, 350, 60], fill=(140, 100, 70, 255), width=14)
        for side, yy in ((-1, 160), (1, 110), (-1, 70)):
            leaf = [(350, yy)] + [(350 + side * (40 + 70 * math.sin(t / 6 * math.pi)) , yy - 20 - t * 14 + 10 * math.sin(t * 2)) for t in range(7)]
            d.polygon(leaf + [(350, yy - 60)], fill=(120, 195, 95, 255), outline=OUT)
            d.line([350, yy, 350 + side * 70, yy - 40], fill=(90, 160, 75, 255), width=5)
    d.chord([40, 150, 660, 690], 180, 360, fill=(255, 255, 255, 255), outline=(170, 190, 225, 255), width=8)
    d.arc([120, 260, 400, 420], 200, 260, fill=(225, 235, 252, 255), width=12)
    if dug:
        E(d, 350, 335, 120, 45, (150, 120, 110, 255), w=6)
        a = acorn(h=150)
        im.alpha_composite(a, (350 - a.width // 2, 225))
        d = ImageDraw.Draw(im)
        d.chord([220, 300, 480, 400], 0, 180, fill=(255, 255, 255, 255))
        for (x, y, r) in ((150, 230, 22), (560, 220, 26), (110, 300, 16), (600, 290, 18), (250, 190, 14), (470, 180, 16)):
            E(d, x, y, r, r, (255, 255, 255, 255), w=4)
    return finish(im, (int(h * W / H), h))


def snow_rock(eyes="open", m=0, h=150):
    """A big round grey rock wearing a snow cap (hiding spot 1)."""
    W, H = 700, 480
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([40, 80, 660, 700], 180, 360, fill=(170, 172, 190, 255), outline=OUT, width=8)
    d.arc([120, 160, 360, 420], 200, 260, fill=(205, 207, 222, 255), width=16)
    d.chord([110, 70, 590, 300], 180, 360, fill=(255, 255, 255, 255), outline=(170, 190, 225, 255), width=6)
    for x in (200, 330, 470):
        E(d, x, 190, 50, 26, (255, 255, 255, 255), w=0)
    return finish(im, (int(h * W / H), h))


def snow_bush(eyes="open", m=0, h=150):
    """A round green bush with snow on top and three red berries (hiding spot 2)."""
    W, H = 700, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (x, y, r) in ((220, 330, 170), (480, 330, 170), (350, 250, 190)):
        E(d, x, y, r, r * 0.9, (95, 165, 115, 255), w=8)
    for (x, y, r) in ((220, 330, 162), (480, 330, 162), (350, 250, 182)):
        E(d, x, y, r, r * 0.9, (95, 165, 115, 255), w=0)
    d.rectangle([0, 470, W, H], fill=(0, 0, 0, 0))
    for (x, y, rx) in ((350, 110, 150), (200, 200, 100), (500, 200, 100)):
        E(d, x, y, rx, rx * 0.38, (255, 255, 255, 255), w=5)
    for (x, y) in ((260, 330), (300, 360), (460, 300)):
        E(d, x, y, 22, 22, (230, 60, 70, 255), w=5)
    return finish(im, (int(h * W / H), h))


def snow_stump(eyes="open", m=0, h=150):
    """A short tree stump with rings and a snow cap (hiding spot 3)."""
    W, H = 600, 460
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([110, 150, 490, 430], fill=(160, 110, 75, 255), outline=OUT, width=8)
    for x in (180, 300, 420):
        d.line([x, 200, x + 10, 420], fill=(130, 85, 55, 255), width=8)
    E(d, 300, 150, 190, 55, (235, 190, 130, 255))
    for r in (120, 70, 25):
        d.ellipse([300 - r, 150 - r * 0.29, 300 + r, 150 + r * 0.29], outline=(200, 150, 95, 255), width=5)
    d.chord([95, 80, 505, 200], 180, 360, fill=(255, 255, 255, 255), outline=(170, 190, 225, 255), width=5)
    d.polygon([(60, 440), (110, 380), (110, 440)], fill=(160, 110, 75, 255), outline=OUT)
    d.polygon([(540, 440), (490, 380), (490, 440)], fill=(160, 110, 75, 255), outline=OUT)
    d.chord([20, 400, 580, 480], 180, 360, fill=(255, 255, 255, 255))
    return finish(im, (int(h * W / H), h))


def _oak_wood(W, H, ground, rnd):
    """ep043: Sammy's snowy woodland edge on a bright pink-blue winter morning: a BIG old oak on the left
    with a round knot-hole and Sammy's leafy round nest (drey) on a branch, snow on the branches, far
    snowy pines and hills, a few dry brown oak leaves on the snow, sparkles. Centre/right front stays clear
    for the hiding spots (snow_rock, snow_bush, snow_stump props)."""
    L = W > H
    im = grad(W, H, (150, 195, 245), (255, 222, 228))
    d = ImageDraw.Draw(im)
    sx, sy = W * (0.82 if L else 0.78), H * (0.14 if L else 0.12)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gr = min(W, H) * 0.15
    ImageDraw.Draw(glow).ellipse([sx - gr, sy - gr, sx + gr, sy + gr], fill=(255, 250, 235, 70))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(25)))
    d = ImageDraw.Draw(im)
    sr = min(W, H) * 0.055
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 238, 170), outline=(250, 205, 130), width=5)
    for cx, cy, s in ((0.55, 0.08, 1.0), (0.95, 0.27, 0.6)):
        cloud(d, W * cx, H * cy * (1 if L else 0.9), min(W, H) / 1100 * s, (255, 252, 255))
    hills(d, W, H, ground - 0.18, 0.05, (205, 218, 245), 3)
    # far snowy pines
    for k in range(8 if L else 5):
        px = W * (0.42 + k * (0.08 if L else 0.13))
        pb = H * (ground - 0.13) + math.sin(k * 2.1) * H * 0.01
        ph = H * (0.13 if L else 0.08) * (0.8 + 0.3 * math.sin(k * 1.3) ** 2)
        pw = ph * (0.42 if L else 0.6) * (H / W if L else 1) * (W / H if L else 1)
        pw = W * (0.03 if L else 0.055)
        d.polygon([(px, pb - ph), (px - pw, pb), (px + pw, pb)], fill=(95, 150, 130), outline=OUT)
        d.polygon([(px, pb - ph), (px - pw * 0.45, pb - ph * 0.55), (px + pw * 0.45, pb - ph * 0.55)], fill=(255, 255, 255))
    hills(d, W, H, ground - 0.08, 0.03, (236, 242, 253), 6)
    # big old oak (left)
    tx = W * (0.13 if L else 0.17)
    tw = W * (0.07 if L else 0.12)
    top = H * (0.08 if L else 0.2)
    TR, TR2 = (150, 105, 80), (125, 85, 65)
    d.polygon([(tx - tw * 1.5, H * ground + 4), (tx - tw, H * (ground - 0.1)), (tx - tw * 0.8, top), (tx + tw * 0.8, top),
               (tx + tw, H * (ground - 0.1)), (tx + tw * 1.5, H * ground + 4)], fill=TR, outline=OUT)
    for k in range(4):
        xx = tx - tw * 0.6 + k * tw * 0.4
        d.line([(xx, top + H * 0.05), (xx + tw * 0.05, H * (ground - 0.03))], fill=TR2, width=max(3, int(tw * 0.06)))
    # knot hole
    hx, hy = tx + tw * 0.05, H * (ground - (0.36 if L else 0.25))
    E(d, hx, hy, tw * 0.38, tw * 0.48, (95, 60, 50, 255), w=6)
    E(d, hx, hy + tw * 0.08, tw * 0.28, tw * 0.33, (60, 40, 40, 255), w=0)
    # branches (right-going long branch with the leafy drey)
    bw = max(8, int(tw * 0.32))
    by = H * (0.25 if L else 0.3)
    bx1 = W * (0.42 if L else 0.62)
    d.line([(tx, by + H * 0.04), (bx1, by - H * 0.03)], fill=TR, width=bw)
    d.line([(tx, by + H * 0.04 - bw * 0.45), (bx1, by - H * 0.03 - bw * 0.45)], fill=(255, 255, 255), width=max(4, bw // 3))
    d.line([(tx - tw * 0.3, top + H * 0.04), (tx - tw * 1.6, top - H * 0.04)], fill=TR, width=int(bw * 0.8))
    d.line([(tx - tw * 0.3, top + H * 0.04 - bw * 0.35), (tx - tw * 1.6, top - H * 0.04 - bw * 0.35)], fill=(255, 255, 255), width=max(4, bw // 3))
    d.line([(tx + tw * 0.3, top + H * 0.02), (tx + tw * 1.8, top - H * 0.07)], fill=TR, width=int(bw * 0.7))
    # drey: a round ball of leaves and twigs on the branch
    nx, ny = tx + (bx1 - tx) * 0.62, by - H * 0.03 * 0.62 + H * 0.04 * 0.38
    nr = W * (0.045 if L else 0.075)
    cols = [(205, 120, 60), (235, 170, 70), (170, 100, 60), (190, 140, 80)]
    E(d, nx, ny - nr * 0.6, nr, nr * 0.85, (175, 110, 65, 255), w=6)
    for k in range(18):
        a = k * 2.4
        x, y = nx + math.cos(a) * nr * 0.7, ny - nr * 0.6 + math.sin(a) * nr * 0.6
        E(d, x, y, nr * 0.28, nr * 0.2, cols[k % 4] + (255,), w=3)
    d.chord([nx - nr * 0.9, ny - nr * 1.55, nx + nr * 0.9, ny - nr * 0.9], 180, 360, fill=(255, 255, 255))
    # snowy ground with blue shadows, dry oak leaves and sparkles
    d.rectangle([0, H * ground, W, H], fill=(250, 252, 255))
    hills(d, W, H, ground + 0.004, 0.01, (250, 252, 255), 4)
    for k in range(6):
        xx, yy = W * rnd.uniform(0.05, 0.95), H * rnd.uniform(ground + 0.03, 0.97)
        rx = W * rnd.uniform(0.05, 0.12)
        d.ellipse([xx - rx, yy - H * 0.01, xx + rx, yy + H * 0.012], fill=(224, 234, 250))
    for i in range(int(140 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * (ground - 0.06), H)
        r = rnd.uniform(1.5, 3.0)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(195, 218, 250))
        if i % 9 == 0:
            d.line([(x - 9, y), (x + 9, y)], fill=(205, 228, 255), width=3)
            d.line([(x, y - 9), (x, y + 9)], fill=(205, 228, 255), width=3)
    OAK_DREY[not L] = (nx / W, ny / H)
    return im


OAK_DREY = {False: None, True: None}   # [vertical?] -> (x, y) of the drey bottom on the branch
_background_base8 = background


def background(kind, W, H):
    if kind == "oak_wood":
        return _oak_wood(W, H, 0.86 if W > H else 0.74, random.Random(43)), None, []
    return _background_base8(kind, W, H)


CHARS.update({
    "sammy": dict(fn=squirrel, kw=dict(), h=0.30),
    "sammy_nut": dict(fn=squirrel, kw=dict(nut=True), h=0.30),
    "sammy_brella": dict(fn=squirrel, kw=dict(tail="brella"), h=0.30),
    "sammy_snowy": dict(fn=squirrel, kw=dict(snowy=True), h=0.30),
    "sammy_curl": dict(fn=squirrel_curl, kw=dict(), h=0.14),
    "acorn": dict(fn=acorn, kw=dict(), h=0.10),
    "acorn_pile1": dict(fn=acorn_pile, kw=dict(n=1), h=0.11),
    "acorn_pile2": dict(fn=acorn_pile, kw=dict(n=2), h=0.11),
    "acorn_pile3": dict(fn=acorn_pile, kw=dict(n=3), h=0.11),
    "acorn_pile4": dict(fn=acorn_pile, kw=dict(n=4), h=0.11),
    "acorn_pile5": dict(fn=acorn_pile, kw=dict(n=5), h=0.11),
    "snow_mound": dict(fn=snow_mound, kw=dict(), h=0.15),
    "snow_mound_dug": dict(fn=snow_mound, kw=dict(dug=True), h=0.15),
    "sapling": dict(fn=snow_mound, kw=dict(sprout=True), h=0.26),
    "snow_rock": dict(fn=snow_rock, kw=dict(), h=0.22),
    "snow_bush": dict(fn=snow_bush, kw=dict(), h=0.26),
    "snow_stump": dict(fn=snow_stump, kw=dict(), h=0.20),
})


# ---------------------------------------------------------------- ep044 Lulu Lamb's Counting Cookies
DOUGH_C = (252, 232, 196, 255)
BAKED_C = (230, 168, 96, 255)
BAKED_HI = (246, 202, 135, 255)
ICING_C = {"pink": (255, 150, 185, 255), "yellow": (255, 222, 80, 255), "blue": (125, 185, 250, 255),
           "green": (130, 210, 130, 255), "white": (255, 252, 248, 255)}
SPRINK = [(240, 80, 90, 255), (90, 150, 235, 255), (255, 200, 60, 255), (110, 200, 120, 255), (200, 130, 240, 255)]
COOKIE_SHAPES = ("star", "heart", "circle")


def _cookie_poly(shape, cx, cy, r):
    if shape == "star":
        return star_pts(cx, cy, r, r * 0.55)
    if shape == "heart":
        return _heart_pts(cx, cy + r * 0.05, r * 0.95)
    return [(cx + r * 0.88 * math.cos(k * math.pi / 30), cy + r * 0.88 * math.sin(k * math.pi / 30)) for k in range(60)]


def _draw_cookie(d, shape, cx, cy, r, state="baked", col=None, face=False, eyes="open", seed=0):
    """One cookie: state raw (pale dough), baked (golden) or iced (golden edge + coloured icing + sprinkles)."""
    rnd = random.Random(seed)
    w = max(4, int(r * 0.07))
    fill = DOUGH_C if state == "raw" else BAKED_C
    d.polygon(_cookie_poly(shape, cx, cy, r), fill=fill, outline=OUT, width=w)
    if state != "raw":
        d.polygon(_cookie_poly(shape, cx - r * 0.05, cy - r * 0.06, r * 0.8), fill=BAKED_HI)
    if state == "iced":
        d.polygon(_cookie_poly(shape, cx, cy, r * 0.72), fill=ICING_C.get(col or "pink"))
        for k in range(9):
            a, rr = rnd.uniform(0, 6.28), rnd.uniform(0.1, 0.45) * r
            x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.9
            ang = rnd.uniform(0, 3.14)
            dx, dy = math.cos(ang) * r * 0.07, math.sin(ang) * r * 0.07
            d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=SPRINK[k % 5], width=max(3, int(r * 0.06)))
    else:
        for k in range(3):   # little texture dots
            a = k * 2.1 + 0.4
            E(d, cx + math.cos(a) * r * 0.35, cy + math.sin(a) * r * 0.3, r * 0.04, r * 0.04,
              (205, 140, 80, 255) if state != "raw" else (235, 210, 170, 255), w=0)
    if face:
        for side in (-1, 1):
            eye(d, cx + side * r * 0.22, cy - r * 0.02, r * 0.09, eyes)
        d.arc([cx - r * 0.14, cy + r * 0.08, cx + r * 0.14, cy + r * 0.28], 20, 160, fill=OUT, width=max(3, int(r * 0.05)))


def cookie(eyes="open", m=0, h=150, shape="star", state="baked", col=None, face=True):
    W = H = 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _draw_cookie(d, shape, 210, 215, 190, state, col, face, eyes, seed=hash(shape) % 97)
    return finish(im, (int(h * W / H), h))


def cookie_halves(eyes="open", m=0, h=150):
    """ep044 sharing: a pink-iced heart cookie broken into two halves, a little gap and crumbs."""
    W, H = 640, 440
    big = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    _draw_cookie(d, "heart", 320, 220, 200, "iced", "pink", False, seed=5)
    a = np.array(big)
    left, right = a.copy(), a.copy()
    left[:, 320:] = 0
    right[:, :320] = 0
    im = Image.new("RGBA", (W + 60, H), (0, 0, 0, 0))
    im.alpha_composite(Image.fromarray(left).rotate(6, center=(320, 300)), (0, 0))
    im.alpha_composite(Image.fromarray(right).rotate(-6, center=(320, 300)), (60, 0))
    d = ImageDraw.Draw(im)
    for (x, y) in ((340, 410), (370, 425), (395, 405)):
        E(d, x, y, 10, 8, BAKED_C, w=3)
    W, H = im.size
    return finish(im, (int(h * W / H), h))


def cookie_tray(eyes="open", m=0, h=150, n=10, state="raw"):
    """A silver baking tray with n of 10 cookies (2 rows of 5, star/heart/circle) for counting 1-10."""
    W, H = 1100, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 60, 1080, 540], 40, fill=(200, 208, 222, 255), outline=OUT, width=10)
    d.rounded_rectangle([55, 92, 1045, 508], 28, fill=(226, 232, 242, 255))
    d.line([(90, 110), (420, 110)], fill=(250, 252, 255, 255), width=10)
    for k in range(n):
        row, col = divmod(k, 5)
        _draw_cookie(d, COOKIE_SHAPES[k % 3], 150 + col * 200, 200 + row * 205, 82, state,
                     ["pink", "yellow", "blue", "green", "white"][k % 5], face=(state != "raw"), seed=k)
    return finish(im, (int(h * W / H), h))


def cookie_plate(eyes="open", m=0, h=150, n=10, glow=False):
    """A big round party plate piled with n iced cookies (colourful) - for sharing."""
    W, H = 1000, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    E(d, 500, 440, 470, 110, (255, 255, 255, 255), w=10)
    E(d, 500, 430, 380, 78, (235, 242, 252, 255), w=0)
    for k in range(0, 36):
        a = k * math.pi / 18
        E(d, 500 + math.cos(a) * 430, 440 + math.sin(a) * 96, 9, 6, (140, 185, 245, 255), w=0)
    spots = [(260, 400), (400, 420), (550, 425), (700, 405), (330, 330), (480, 345), (630, 335),
             (400, 255), (560, 260), (480, 180)]
    cols = ["pink", "yellow", "blue", "green", "white"]
    for k in range(min(n, 10)):
        x, y = spots[k]
        _draw_cookie(d, COOKIE_SHAPES[k % 3], x, y, 92, "iced", cols[k % 5], face=True, seed=k + 3)
    if glow:
        for (x, y) in ((140, 160), (860, 150), (900, 330), (90, 330)):
            d.line([x - 24, y, x + 24, y], fill=(255, 215, 90, 255), width=8)
            d.line([x, y - 24, x, y + 24], fill=(255, 215, 90, 255), width=8)
    return finish(im, (int(h * W / H), h))


def cookie_cutter(eyes="open", m=0, h=150, shape="star", col=(235, 80, 90, 255)):
    """A shiny coloured cookie cutter (just the outline rim, see-through middle)."""
    W = H = 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lite = tuple(min(255, c + 70) for c in col[:3]) + (255,)
    d.polygon(_cookie_poly(shape, 210, 215, 190), fill=OUT)
    d.polygon(_cookie_poly(shape, 210, 215, 182), fill=col)
    d.polygon(_cookie_poly(shape, 205, 208, 160), fill=lite)
    d.polygon(_cookie_poly(shape, 210, 215, 150), fill=col)
    hole = Image.new("L", im.size, 0)
    ImageDraw.Draw(hole).polygon(_cookie_poly(shape, 210, 215, 128), fill=255)
    ImageDraw.Draw(im).polygon(_cookie_poly(shape, 210, 215, 136), fill=OUT)
    a = np.array(im)
    a[np.array(hole) > 0] = 0
    im = Image.fromarray(a)
    return finish(im, (int(h * W / H), h))


def dough_sheet(eyes="open", m=0, h=150, cut=False, pin=True):
    """Rolled-out cookie dough on a floury board, with a rolling pin; cut=True shows star/heart/circle holes."""
    W, H = 1100, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 200, 1060, 500], 40, fill=(215, 165, 110, 255), outline=OUT, width=10)
    d.rounded_rectangle([100, 230, 1000, 470], 120, fill=DOUGH_C, outline=OUT, width=8)
    rnd = random.Random(44)
    for _ in range(40):
        x, y = rnd.uniform(70, 1030), rnd.uniform(215, 490)
        E(d, x, y, 5, 4, (255, 255, 255, 220), w=0)
    if cut:
        for k, x in enumerate((280, 550, 820)):
            d.polygon(_cookie_poly(COOKIE_SHAPES[k], x, 350, 85), fill=(215, 165, 110, 255), outline=OUT, width=6)
    if pin:
        d.rounded_rectangle([170, 110, 930, 200], 45, fill=(235, 195, 140, 255), outline=OUT, width=9)
        for x in (60, 940):
            d.rounded_rectangle([x, 128, x + 100, 182], 24, fill=(200, 140, 90, 255), outline=OUT, width=8)
        d.line([(230, 135), (870, 135)], fill=(250, 225, 185, 255), width=10)
    return finish(im, (int(h * W / H), h))


def flour_bag(eyes="open", m=0, h=150, poof=False):
    """A plain paper flour bag with a wheat drawing (no brand); poof=True adds a big white flour cloud."""
    W, H = 640, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(180, 250), (460, 250), (480, 620), (160, 620)], fill=(245, 232, 205, 255), outline=OUT, width=9)
    d.polygon([(180, 250), (240, 200), (400, 200), (460, 250)], fill=(250, 245, 230, 255), outline=OUT, width=8)
    d.line([(320, 560), (320, 360)], fill=(200, 150, 70, 255), width=9)
    for k in range(4):
        for side in (-1, 1):
            E(d, 320 + side * 24, 400 + k * 38, 18, 11, (230, 180, 80, 255), w=4)
    if poof:
        for (x, y, r) in ((320, 150, 110), (210, 120, 80), (430, 115, 85), (320, 60, 70), (140, 200, 60), (500, 190, 60)):
            E(d, x, y, r, r * 0.85, (255, 255, 255, 235), ol=(225, 225, 235, 255), w=5)
    return finish(im, (int(h * W / H), h))


def icing_bowl(eyes="open", m=0, h=150, col="pink"):
    """A little bowl of coloured icing with a spoon (colour game)."""
    W, H = 420, 340
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(250, 150), (340, 20)], fill=(205, 205, 220, 255), width=22)
    d.line([(250, 150), (340, 20)], fill=OUT, width=4)
    d.chord([40, 80, 380, 330], 0, 180, fill=(255, 255, 255, 255), outline=OUT, width=9)
    E(d, 210, 205, 168, 36, ICING_C[col], w=8)
    E(d, 170, 198, 50, 12, (255, 255, 255, 140), w=0)
    for k in range(3):
        E(d, 120 + k * 90, 280, 12, 9, ICING_C[col], w=0)
    return finish(im, (int(h * W / H), h))


def oven(eyes="open", m=0, h=150, on=False):
    """A cosy cream kitchen oven with round dials and a window (grown-ups only); on=True = warm glow + tray inside."""
    W, H = 640, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 40, 610, 740], 40, fill=(250, 240, 222, 255), outline=OUT, width=10)
    d.rounded_rectangle([30, 40, 610, 170], 40, fill=(245, 175, 160, 255), outline=OUT, width=10)
    for x in (130, 250, 390, 510):
        E(d, x, 105, 34, 34, (255, 255, 255, 255), w=7)
        d.line([(x, 105), (x + 18, 82)], fill=OUT, width=7)
    d.rounded_rectangle([110, 215, 530, 245], 14, fill=(200, 205, 215, 255), outline=OUT, width=7)
    win = (95, 280, 545, 640)
    d.rounded_rectangle(win, 40, fill=(255, 170, 80, 255) if on else (90, 80, 95, 255), outline=OUT, width=9)
    if on:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.rounded_rectangle([75, 260, 565, 660], 50, fill=(255, 200, 110, 140))
        g = g.filter(ImageFilter.GaussianBlur(25))
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([140, 470, 500, 500], 10, fill=(200, 208, 222, 255), outline=OUT, width=5)
        for k in range(4):
            _draw_cookie(d, COOKIE_SHAPES[k % 3], 185 + k * 90, 440, 38, "baked", seed=k)
    d.line([(130, 310), (230, 310)], fill=(255, 255, 255, 120), width=10)
    for x in (70, 500):
        d.rounded_rectangle([x, 730, x + 70, 755], 8, fill=OUT)
    return finish(im, (int(h * W / H), h))


def _chef_hat(d, cx, top, s=1.0):
    for (dx, dy, r) in ((-70, 70, 70), (0, 40, 85), (70, 70, 70)):
        E(d, cx + dx * s, top + dy * s, r * s, r * s, (255, 255, 255, 255), w=7)
    d.rounded_rectangle([cx - 105 * s, top + 95 * s, cx + 105 * s, top + 175 * s], 18, fill=(255, 255, 255, 255), outline=OUT, width=7)
    for (dx, dy, r) in ((-70, 70, 63), (0, 40, 78), (70, 70, 63)):
        E(d, cx + dx * s, top + dy * s, r * s, r * s, (255, 255, 255, 255), w=0)
    d.line([(cx - 90 * s, top + 120 * s), (cx + 90 * s, top + 120 * s)], fill=(240, 220, 230, 255), width=6)


def lamb_baker(eyes="open", m=0, h=400, floury=False, cookiehead=False):
    """ep044: Lulu Lamb the little baker - pink heart apron + tiny chef hat. floury=True = a POOF of flour
    on her face (funny), cookiehead=True = the 10th cookie stuck in the wool on top of her head (twist)."""
    base = lamb(eyes=eyes, m=m, h=1000)
    im = Image.new("RGBA", (base.width, 1180), (0, 0, 0, 0))
    im.alpha_composite(base, (0, 180))
    d = ImageDraw.Draw(im)
    oy = 180
    PK, PL = (255, 150, 185, 255), (255, 205, 222, 255)
    d.rounded_rectangle([330, 600 + oy, 570, 850 + oy], 50, fill=PK, outline=OUT, width=8)
    d.rounded_rectangle([365, 690 + oy, 535, 780 + oy], 24, fill=PL, outline=OUT, width=6)
    d.polygon(_heart_pts(450, 735 + oy, 26), fill=(240, 80, 120, 255))
    d.line([(330, 615 + oy), (275, 590 + oy)], fill=PK, width=16)
    d.line([(570, 615 + oy), (625, 590 + oy)], fill=PK, width=16)
    for (x, y) in ((360, 640), (540, 640), (360, 820), (540, 820)):
        E(d, x, y + oy, 9, 9, (255, 255, 255, 255), w=0)
    if cookiehead:
        _draw_cookie(d, "star", 470, 150 + 60, 120, "iced", "yellow", True, seed=9)
        for (x, y) in ((310, 120), (640, 130), (650, 300)):
            d.line([x - 18, y, x + 18, y], fill=(255, 215, 90, 255), width=6)
            d.line([x, y - 18, x, y + 18], fill=(255, 215, 90, 255), width=6)
    else:
        _chef_hat(d, 455, 40 + 125, 1.05)
    if floury:
        fl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        fd = ImageDraw.Draw(fl)
        for (x, y, r) in ((450, 480, 60), (330, 520, 55), (580, 520, 55), (450, 380, 40), (390, 600, 40), (520, 610, 35)):
            fd.ellipse([x - r, y + oy - r, x + r, y + oy + r], fill=(255, 255, 255, 210))
        fl = fl.filter(ImageFilter.GaussianBlur(10))
        im.alpha_composite(fl)
        d = ImageDraw.Draw(im)
        for side in (-1, 1):
            eye(d, 450 + side * 95, 420 + oy, 44, eyes)
        mouth(d, 450, 525 + oy, 0.85, m)
        for (x, y, r) in ((220, 260, 45), (690, 250, 50), (260, 160, 35), (650, 140, 38)):
            E(d, x, y, r, r * 0.85, (255, 255, 255, 220), ol=(225, 225, 235, 255), w=4)
    W, H = im.size
    return finish(im, (int(h * W / H), h))


CHARS.update({
    "lulu_baker": dict(fn=lamb_baker, kw=dict(), h=0.47),
    "lulu_floury": dict(fn=lamb_baker, kw=dict(floury=True), h=0.47),
    "lulu_cookiehead": dict(fn=lamb_baker, kw=dict(cookiehead=True), h=0.47),
    "cookie_halves": dict(fn=cookie_halves, kw=dict(), h=0.10),
    "flour_bag": dict(fn=flour_bag, kw=dict(), h=0.14),
    "flour_poof": dict(fn=flour_bag, kw=dict(poof=True), h=0.14),
    "dough": dict(fn=dough_sheet, kw=dict(), h=0.10),
    "dough_cut": dict(fn=dough_sheet, kw=dict(cut=True, pin=False), h=0.10),
    "oven": dict(fn=oven, kw=dict(), h=0.36),
    "oven_on": dict(fn=oven, kw=dict(on=True), h=0.36),
    "cookie_plate": dict(fn=cookie_plate, kw=dict(n=10), h=0.10),
    "cookie_plate9": dict(fn=cookie_plate, kw=dict(n=9), h=0.10),
    "cookie_plate_glow": dict(fn=cookie_plate, kw=dict(n=10, glow=True), h=0.10),
})
for _s in COOKIE_SHAPES:
    CHARS["cookie_%s" % _s] = dict(fn=cookie, kw=dict(shape=_s, state="baked"), h=0.10)
    CHARS["cookie_%s_raw" % _s] = dict(fn=cookie, kw=dict(shape=_s, state="raw", face=False), h=0.10)
    for _c in ("pink", "yellow", "blue", "green"):
        CHARS["cookie_%s_%s" % (_s, _c)] = dict(fn=cookie, kw=dict(shape=_s, state="iced", col=_c), h=0.10)
for _s, _col in (("star", (235, 80, 90, 255)), ("heart", (255, 120, 170, 255)), ("circle", (80, 145, 235, 255))):
    CHARS["cutter_%s" % _s] = dict(fn=cookie_cutter, kw=dict(shape=_s, col=_col), h=0.10)
for _c in ("pink", "yellow", "blue", "green"):
    CHARS["icing_%s" % _c] = dict(fn=icing_bowl, kw=dict(col=_c), h=0.08)
for _n in range(0, 11):
    CHARS["tray%d" % _n] = dict(fn=cookie_tray, kw=dict(n=_n, state="raw"), h=0.10)
    CHARS["tray%d_baked" % _n] = dict(fn=cookie_tray, kw=dict(n=_n, state="baked"), h=0.10)


# ---------------------------------------------------------------- ep045: Pip Puppy's Snowman Dance Song
def snowman(eyes="open", m=0, h=150, stage=5, wave=False):
    """The friends' snowman (not alive, no voice). stage 1 = big bottom ball, 2 = + middle ball,
    3 = + small head ball, 4 = + pebble face, orange carrot nose and 3 pebble buttons,
    5 = + twig arms, green knit hat with a pompom and a blue scarf. wave=True: twig arms up high (dance pose)."""
    W, H = 900, 1300
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    WH = (250, 252, 255, 255)
    TW = (130, 88, 62, 255)
    cx = 450
    if stage >= 5:  # twig arms with little forks (behind the body)
        for side in (-1, 1):
            if wave:
                x0, y0, x1, y1 = cx + side * 130, 640, cx + side * 330, 420
            else:
                x0, y0, x1, y1 = cx + side * 130, 650, cx + side * 360, 610
            d.line([(x0, y0), (x1, y1)], fill=TW, width=18)
            mx, my = (x0 * 0.4 + x1 * 0.6), (y0 * 0.4 + y1 * 0.6)
            d.line([(mx, my), (mx + side * 30, my - 70)], fill=TW, width=12)
            d.line([(x1, y1), (x1 + side * 45, y1 - 30)], fill=TW, width=11)
            d.line([(x1, y1), (x1 + side * 20, y1 - 55)], fill=TW, width=11)
    # bottom ball
    E(d, cx, 1060, 235, 225, WH, ol=SNOWB, w=9)
    d.chord([cx - 220, 860, cx + 220, 1280], 25, 155, fill=SNOWS)
    if stage >= 2:  # middle ball
        E(d, cx, 720, 170, 160, WH, ol=SNOWB, w=9)
        d.chord([cx - 155, 580, cx + 155, 875], 30, 150, fill=SNOWS)
    if stage >= 3:  # head
        E(d, cx, 440, 130, 125, WH, ol=SNOWB, w=9)
        d.chord([cx - 118, 330, cx + 118, 560], 30, 150, fill=SNOWS)
        E(d, cx - 55, 385, 34, 22, (255, 255, 255, 255), w=0)
    if stage >= 4:  # pebble face, carrot nose, buttons
        for side in (-1, 1):
            E(d, cx + side * 45, 410, 17, 19, (80, 75, 90, 255), w=0)
            E(d, cx + side * 45 + 5, 404, 5, 5, (255, 255, 255, 255), w=0)
        d.polygon([(cx - 4, 432), (cx - 4, 470), (cx + 85, 458)], fill=(255, 150, 60, 255), outline=OUT)
        for k in range(5):
            a = math.pi * (0.25 + k * 0.125)
            E(d, cx + math.cos(a) * 55, 470 + math.sin(a) * 42, 7, 7, (80, 75, 90, 255), w=0)
        E(d, cx - 78, 470, 16, 10, (255, 170, 200, 200), w=0)
        E(d, cx + 78, 470, 16, 10, (255, 170, 200, 200), w=0)
        for y in (680, 760, 1010):
            E(d, cx, y, 17, 17, (80, 75, 90, 255), w=0)
    if stage >= 5:  # blue scarf + green knit hat with pompom
        BL, BL2 = (90, 150, 240, 255), (170, 210, 255, 255)
        d.rounded_rectangle([cx - 135, 540, cx + 135, 600], 28, fill=BL, outline=OUT, width=6)
        for k in range(5):
            d.line([(cx - 100 + k * 50, 545), (cx - 100 + k * 50, 595)], fill=BL2, width=10)
        d.polygon([(cx + 60, 580), (cx + 120, 580), (cx + 140, 720), (cx + 80, 720)], fill=BL, outline=OUT)
        d.line([(cx + 90, 610), (cx + 112, 610)], fill=BL2, width=10)
        d.line([(cx + 96, 660), (cx + 122, 660)], fill=BL2, width=10)
        RD = (95, 185, 115, 255)
        d.chord([cx - 112, 220, cx + 112, 420], 180, 360, fill=RD, outline=OUT, width=6)
        d.rounded_rectangle([cx - 122, 300, cx + 122, 345], 18, fill=(230, 250, 230, 255), outline=OUT, width=6)
        for k in range(6):
            d.line([(cx - 95 + k * 38, 305), (cx - 95 + k * 38, 340)], fill=(170, 220, 175, 255), width=6)
        E(d, cx, 212, 42, 40, (255, 250, 252, 255), ol=OUT, w=6)
    for (x, y, s) in ((640, 900, 12), (250, 1150, 10), (300, 700, 9)):
        d.line([(x - s, y), (x + s, y)], fill=(170, 205, 250, 255), width=4)
        d.line([(x, y - s), (x, y + s)], fill=(170, 205, 250, 255), width=4)
    # crop away empty top for early stages so the sprite stands on its bottom edge
    return finish(im, (int(h * W / H), h))


def pup_freeze(eyes="open", m=0, h=400):
    """Pip (cosy outfit) frozen still like a snowman in the freeze dance: big wide eyes, frosty
    sparkles and little blue 'freeze' lines around him (voice = pip)."""
    im = _puppy_base(eyes="open", m=m, h=1000, costume="cosy")
    d = ImageDraw.Draw(im)
    W, H = im.size
    IC = (120, 185, 245, 255)
    for (x, y, r) in ((70, 300, 22), (W - 80, 330, 20), (60, 640, 16), (W - 70, 660, 18), (150, 120, 14), (W - 150, 110, 15)):
        d.line([x - r, y, x + r, y], fill=IC, width=7)
        d.line([x, y - r, x, y + r], fill=IC, width=7)
        d.line([x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7], fill=IC, width=5)
        d.line([x - r * 0.7, y + r * 0.7, x + r * 0.7, y - r * 0.7], fill=IC, width=5)
    for side in (-1, 1):  # 'still' lines
        bx = W / 2 + side * (W * 0.43)
        for k in range(3):
            d.line([(bx, 420 + k * 60), (bx + side * 40, 420 + k * 60)], fill=IC, width=8)
    return finish(im, (int(h * W / H), h))


CHARS.update({
    "snowman1": dict(fn=snowman, kw=dict(stage=1), h=0.46),
    "snowman2": dict(fn=snowman, kw=dict(stage=2), h=0.46),
    "snowman3": dict(fn=snowman, kw=dict(stage=3), h=0.46),
    "snowman4": dict(fn=snowman, kw=dict(stage=4), h=0.46),
    "snowman": dict(fn=snowman, kw=dict(stage=5), h=0.46),
    "snowman_wave": dict(fn=snowman, kw=dict(stage=5, wave=True), h=0.46),
    "pip_freeze": dict(fn=pup_freeze, kw=dict(), h=0.40),
})


# ---------------------------------------------------------------- ep046: long winter night
def _garden_clock(d, x, base, r, hour, L):
    """little round garden clock on a wooden post (hands show `hour` o'clock), with a snow cap."""
    top = base - r * (5.2 if L else 4.6)
    d.rectangle([x - r * 0.16, top + r, x + r * 0.16, base], fill=(170, 120, 90), outline=OUT, width=3)
    E(d, x, top, r * 1.12, r * 1.12, (120, 170, 220, 255), w=4)
    E(d, x, top, r * 0.92, r * 0.92, (255, 250, 236, 255), w=3)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        rr = r * (0.11 if k % 3 == 0 else 0.06)
        cx, cy = x + math.sin(a) * r * 0.72, top - math.cos(a) * r * 0.72
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(95, 62, 72))
    a = (hour % 12) / 12 * 2 * math.pi
    d.line([(x, top), (x + math.sin(a) * r * 0.45, top - math.cos(a) * r * 0.45)], fill=(80, 60, 90), width=max(4, int(r * 0.12)))
    d.line([(x, top), (x, top - r * 0.7)], fill=(80, 60, 90), width=max(3, int(r * 0.08)))
    E(d, x, top, r * 0.09, r * 0.09, (230, 90, 90, 255), w=0)
    E(d, x, top - r * 1.05, r * 0.85, r * 0.3, (255, 255, 255, 255), w=0)


def _winter_evening(W, H, ground, rnd, night=False):
    """ep046: Honey's snowy back garden at the very start of a winter evening. Sunset version: violet-blue
    sky melting into peach, a big orange sun already sinking behind the far snowy hill at x~0.3, pink clouds,
    a little garden clock on a post far left showing FOUR o'clock (only afternoon, but the sun is going down!).
    Night version (`winter_night`): deep blue sky full of tiny twinkles, no sun, snow glowing soft blue under
    the moonlight, clock shows SIX o'clock, warm glowing windows. Honey's cottage right (x~0.86 landscape /
    0.82 vertical), snowy pines far left, picket fence; friends stand at landscape x 0.28-0.72, vertical
    0.28-0.66. Leave the top right sky free for Moon (landscape x=0.72 y=0.40 scale 0.5; vertical x=0.62
    y=0.30 scale 0.45)."""
    L = W > H
    stars = []
    if night:
        im = grad(W, H, (26, 34, 92), (104, 108, 180))
    else:
        im = grad(W, H, (104, 112, 196), (255, 176, 140))
    d = ImageDraw.Draw(im)
    if night:
        for i in range(55):
            x, y = rnd.uniform(0, W), rnd.uniform(0, H * (0.40 if L else 0.34))
            stars.append((x, y, rnd.uniform(1.6, 3.6), rnd.uniform(0, 6.28)))
    else:
        sx, sy = W * (0.30 if L else 0.32), H * (ground - 0.15)
        glow = Image.new("RGBA", (W, H), (255, 190, 120, 0))
        gr = min(W, H) * 0.32
        ImageDraw.Draw(glow).ellipse([sx - gr, sy - gr, sx + gr, sy + gr], fill=(255, 190, 120, 150))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
        d = ImageDraw.Draw(im)
        sr = min(W, H) * 0.10
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 160, 90), outline=(245, 120, 80), width=6)
        for cx, cy, s in ((0.55, 0.10, 1.0), (0.08, 0.16, 0.8), (0.84, 0.06, 0.7)):
            cloud(d, W * cx, H * cy * (1 if L else 0.85), min(W, H) / 1100 * s, (255, 196, 210))
    far = (150, 156, 210) if night else (226, 196, 222)
    near = (190, 200, 240) if night else (246, 230, 240)
    hills(d, W, H, ground - 0.13, 0.04, far, 7)
    # far snowy pines left
    for k, (px, s) in enumerate(((0.05, 1.0), (0.13, 0.8), (0.20, 0.65)) if L else ((0.08, 1.0), (0.22, 0.75))):
        x, base = W * px, H * (ground - 0.09)
        hh, ww = H * 0.22 * s * (1 if L else 0.62), W * 0.05 * s * (1 if L else 1.7)
        green = (60, 110, 120) if night else (80, 140, 120)
        for j in range(3):
            t0 = base - hh * j * 0.28
            wk = ww * (1 - j * 0.25)
            top = t0 - hh * 0.42
            d.polygon([(x - wk, t0), (x, top), (x + wk, t0)], fill=green, outline=OUT, width=3)
            d.polygon([(x - wk * 0.45, top + (t0 - top) * 0.45), (x, top), (x + wk * 0.45, top + (t0 - top) * 0.45),
                       (x, top + (t0 - top) * 0.35)], fill=(255, 255, 255))
    hills(d, W, H, ground - 0.06, 0.025, near, 3)
    snow = (214, 222, 252) if night else (252, 244, 250)
    d.rectangle([0, H * ground, W, H], fill=snow)
    # picket fence across the middle (left half)
    fy = H * (ground - 0.01)
    fx1 = W * (0.66 if L else 0.62)
    d.rectangle([0, fy - H * 0.05, fx1, fy - H * 0.04], fill=(225, 205, 200))
    for x in range(int(W * 0.02), int(fx1), int(W * (0.045 if L else 0.08))):
        d.polygon([(x, fy), (x, fy - H * 0.07), (x + 9, fy - H * 0.08), (x + 18, fy - H * 0.07), (x + 18, fy)],
                  fill=(250, 246, 240), outline=OUT)
        E(d, x + 9, fy - H * 0.078, 12, 6, (255, 255, 255, 255), w=0)
    # Honey's cottage right, warm window
    if L:
        _cottage(d, W * 0.88, H * (ground + 0.005), W * 0.22, H * 0.34, (255, 236, 214), (220, 120, 130), (120, 150, 210), True)
    else:
        _cottage(d, W * 0.86, H * (ground - 0.05), W * 0.36, H * 0.15, (255, 236, 214), (220, 120, 130), (120, 150, 210), True)
    # garden clock far left
    _garden_clock(d, W * (0.10 if L else 0.12), H * (ground + 0.01), min(W, H) * (0.045 if L else 0.05), 6 if night else 4, L)
    # trodden path + sparkles
    d.ellipse([W * 0.2, H * (ground + 0.03), W * 0.8, H * (ground + 0.10)], fill=(200, 210, 245) if night else (240, 228, 242))
    for i in range(36):
        x, y = rnd.uniform(0, W), rnd.uniform(H * ground, H)
        c = (255, 255, 255) if not night else (240, 245, 255)
        d.line([x - 5, y, x + 5, y], fill=c, width=2)
        d.line([x, y - 5, x, y + 5], fill=c, width=2)
    return im, None, stars


_background_base9 = background


def background(kind, W, H):
    g = 0.86 if W > H else 0.74
    if kind == "winter_evening":
        return _winter_evening(W, H, g, random.Random(46), night=False)
    if kind == "winter_night":
        return _winter_evening(W, H, g, random.Random(46), night=True)
    return _background_base9(kind, W, H)


# ---------------------------------------------------------------- ep047: Pip Puppy's Thank-You Card
from PIL import ImageFont as _IF
CRAYON_COLS = {"red": (235, 80, 90, 255), "yellow": (255, 200, 50, 255), "blue": (80, 140, 235, 255),
               "green": (90, 185, 110, 255), "brown": (165, 110, 75, 255), "pink": (255, 130, 170, 255)}
STICKER_COLS = {"star": (255, 205, 60, 255), "heart": (255, 120, 160, 255), "circle": (90, 160, 245, 255)}


def _heart_pts(cx, cy, r):
    pts = []
    for k in range(40):
        t = k / 40 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * r / 16, cy - y * r / 16))
    return pts


def _sticker(d, shape, cx, cy, r, face=True):
    col = STICKER_COLS[shape]
    if shape == "star":
        d.polygon(star_pts(cx, cy, r * 1.25, r * 0.62), fill=(255, 255, 255, 255), outline=OUT)
        d.polygon(star_pts(cx, cy, r * 1.05, r * 0.5), fill=col)
    elif shape == "heart":
        d.polygon(_heart_pts(cx, cy, r * 1.18), fill=(255, 255, 255, 255), outline=OUT)
        d.polygon(_heart_pts(cx, cy, r * 0.98), fill=col)
    else:
        E(d, cx, cy, r * 1.12, r * 1.12, (255, 255, 255, 255), w=max(2, int(r / 12)))
        E(d, cx, cy, r * 0.92, r * 0.92, col, w=0)
    if face:
        er = max(2, r * 0.11)
        for ex in (-0.3, 0.3):
            d.ellipse([cx + ex * r - er, cy - r * 0.12 - er, cx + ex * r + er, cy - r * 0.12 + er], fill=OUT)
        d.arc([cx - r * 0.28, cy - r * 0.05, cx + r * 0.28, cy + r * 0.35], 20, 160, fill=OUT, width=max(2, int(r / 10)))


def sticker(eyes="open", m=0, h=150, shape="star"):
    """A shiny shape sticker with a white edge and a tiny smile (star yellow, heart pink, circle blue)."""
    S = 400
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    _sticker(ImageDraw.Draw(im), shape, S / 2, S / 2 + 10, 150)
    return finish(im, (h, h))


def crayon(eyes="open", m=0, h=150, col="red"):
    """One big chunky crayon standing up, with a paper wrapper and a tiny smiley face."""
    W, H = 220, 620
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = CRAYON_COLS[col]
    dk = tuple(max(0, int(v * 0.8)) for v in c[:3]) + (255,)
    d.polygon([(60, 140), (110, 20), (160, 140)], fill=c, outline=OUT)
    d.rounded_rectangle([50, 130, 170, 600], 24, fill=c, outline=OUT, width=7)
    d.rectangle([56, 250, 164, 500], fill=(255, 250, 240, 255), outline=OUT, width=5)
    for y in (275, 475):
        d.line([60, y, 160, y], fill=dk, width=8)
    E(d, 90, 360, 9, 11, OUT, w=0)
    E(d, 130, 360, 9, 11, OUT, w=0)
    d.arc([92, 360, 128, 400], 20, 160, fill=OUT, width=5)
    E(d, 76, 395, 10, 6, (255, 170, 180, 255), w=0)
    E(d, 144, 395, 10, 6, (255, 170, 180, 255), w=0)
    return finish(im, (int(h * W / H), h))


def crayon_cup(eyes="open", m=0, h=150):
    """A little blue cup full of crayons (red, yellow, blue, green, brown)."""
    W, H = 420, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, col in enumerate(("red", "yellow", "blue", "green", "brown")):
        x = 105 + k * 52
        top = 40 + (k % 2) * 40
        c = CRAYON_COLS[col]
        d.polygon([(x - 20, top + 50), (x, top), (x + 20, top + 50)], fill=c, outline=OUT)
        d.rectangle([x - 22, top + 46, x + 22, 300], fill=c, outline=OUT, width=5)
    d.polygon([(60, 250), (360, 250), (330, 505), (90, 505)], fill=(130, 190, 240, 255), outline=OUT)
    d.line([62, 262, 358, 262], fill=OUT, width=7)
    for k in range(3):
        _sticker(d, ("star", "heart", "circle")[k], 140 + k * 70, 380, 26, face=False)
    return finish(im, (int(h * W / H), h))


def _crayon_text(d, x, y, text, size, cols):
    try:
        f = _IF.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", size)
    except Exception:
        f = _IF.load_default()
    for i, ch in enumerate(text):
        d.text((x, y), ch, font=f, fill=cols[i % len(cols)])
        x += d.textlength(ch, font=f) + 2
    return x


def _crayon_owl(d, cx, cy, s):
    br = (165, 110, 75, 255)
    d.ellipse([cx - 70 * s, cy - 80 * s, cx + 70 * s, cy + 90 * s], outline=br, width=int(9 * s))
    d.line([cx - 55 * s, cy - 70 * s, cx - 70 * s, cy - 110 * s], fill=br, width=int(9 * s))
    d.line([cx + 55 * s, cy - 70 * s, cx + 70 * s, cy - 110 * s], fill=br, width=int(9 * s))
    for ex in (-30, 30):
        d.ellipse([cx + (ex - 22) * s, cy - 45 * s, cx + (ex + 22) * s, cy - 1 * s], outline=(255, 190, 50, 255), width=int(7 * s))
        d.ellipse([cx + (ex - 8) * s, cy - 31 * s, cx + (ex + 8) * s, cy - 15 * s], fill=OUT)
    d.polygon([(cx - 10 * s, cy + 5 * s), (cx + 10 * s, cy + 5 * s), (cx, cy + 22 * s)], fill=(250, 140, 60, 255))
    for k in range(3):
        d.arc([cx - 40 * s + k * 27 * s, cy + 35 * s, cx - 14 * s + k * 27 * s, cy + 60 * s], 20, 160, fill=br, width=int(6 * s))


STICKER_SPOTS = [("star", 470, 95), ("heart", 120, 380), ("circle", 470, 300), ("star", 300, 395), ("heart", 470, 200)]


def thank_card(eyes="open", m=0, h=150, stage=3, n=5, glow=False, tilt=0):
    """Pip's thank-you card for Ollie, front view on cream paper with a pink edge.
    stage 0 = blank; 1 = + crayon drawing of Ollie and a yellow moon; 2 = + n shape stickers (0-5);
    3 = + rainbow 'THANK YOU' and Pip's little paw print. glow = golden sparkles."""
    W, H = 600, 470
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([18, 22, 582, 462], 22, fill=(214, 170, 190, 255))  # folded back page peeking
    d.rounded_rectangle([10, 10, 572, 450], 22, fill=(255, 251, 238, 255), outline=OUT, width=8)
    d.rounded_rectangle([30, 30, 552, 430], 16, outline=(255, 160, 190, 255), width=6)
    if stage >= 1:
        _crayon_owl(d, 250, 255, 1.0)
        d.chord([70, 180, 150, 260], 60, 300, fill=(255, 205, 60, 255))
        d.ellipse([90, 176, 160, 256], fill=(255, 251, 238, 255))
    if stage >= 2:
        for (shape, x, y) in STICKER_SPOTS[:n]:
            _sticker(d, shape, x, y, 36)
    if stage >= 3:
        cols = [CRAYON_COLS[c] for c in ("red", "yellow", "blue", "green", "pink")]
        x = _crayon_text(d, 62, 40, "THANK", 46, cols)
        _crayon_text(d, 62, 92, "YOU!", 46, cols[2:] + cols[:2])
        px, py = 390, 395
        pc = (165, 110, 75, 255)
        E(d, px, py, 20, 16, pc, w=0)
        for (dx, dy) in ((-22, -24), (-7, -33), (9, -33), (24, -24)):
            E(d, px + dx, py + dy, 7, 8, pc, w=0)
    if glow:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for (sx, sy) in ((40, 40), (560, 60), (30, 430), (560, 430), (300, 20)):
            gd.polygon(star_pts(sx, sy, 22), fill=(255, 235, 120, 255))
        im.alpha_composite(g)
    if tilt:
        im = im.rotate(tilt, resample=Image.BICUBIC, expand=True)
        W, H = im.size
    return finish(im, (int(h * W / H), h))


def card_fly(eyes="open", m=0, h=150):
    """The finished card tumbling in the wind: tilted, with soft white whoosh lines (for 'Swoosh!')."""
    c = thank_card(h=470, stage=3, n=5, tilt=18)
    W, H = c.size[0] + 260, c.size[1] + 60
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, y in enumerate((0.3, 0.5, 0.7)):
        d.line([20 + k * 30, H * y, 230, H * y - 10], fill=(255, 255, 255, 230), width=12)
        d.line([20 + k * 30, H * y, 230, H * y - 10], fill=(200, 215, 245, 255), width=4)
    im.alpha_composite(c, (240, 30))
    return finish(im, (int(h * W / H), h))


def pup_sticker(eyes="open", m=0, h=400, cosy=False):
    """ep047 funny moment: a yellow star sticker stuck right on Pip's nose (voice = pip)."""
    im = _puppy_base(eyes=eyes, m=m, h=1000, costume="cosy" if cosy else None)
    d = ImageDraw.Draw(im)
    _sticker(d, "star", 450, 452, 66)
    for (x, y, r) in ((360, 420, 8), (545, 415, 8), (350, 490, 6), (555, 485, 6)):
        d.line([x - r * 2, y, x + r * 2, y], fill=(255, 220, 90, 255), width=5)
        d.line([x, y - r * 2, x, y + r * 2], fill=(255, 220, 90, 255), width=5)
    W, H = im.size
    return finish(im, (int(h * W / H), h))


def _snowy_owl_tree(W, H, ground, rnd):
    """Ollie's big tree in winter at golden dusk: peach-lilac sky, low sun, first stars, snowy hills and pines,
    thick trunk with Ollie's round home hole (same spot as owl_tree: Ollie x=0.32 y=0.47 scale 0.55 + hole_rim
    y=0.505 landscape; vertical x=0.35, Ollie y=0.405 scale 0.45 + hole_rim y=0.44 scale 0.6), bare snowy
    branches, a snowy stump right."""
    L = W > H
    stars = []
    im = grad(W, H, (150, 140, 215), (255, 205, 185))
    sx, sy, sr = W * (0.80 if L else 0.78), H * (ground - 0.17), min(W, H) * 0.06
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([sx - sr * 3, sy - sr * 3, sx + sr * 3, sy + sr * 3], fill=(255, 220, 170, 130))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 180, 110))
    for _ in range(18):
        stars.append((rnd.uniform(W * 0.5, W), rnd.uniform(0, H * 0.3), rnd.uniform(1.8, 3.6), rnd.uniform(0, 6.28)))
    for cx, cy, s in ((0.62, 0.12, 0.9), (0.92, 0.22, 0.6)):
        cloud(d, W * cx, H * cy * (1 if L else 0.8), min(W, H) / 1200 * s, (255, 210, 220))
    hills(d, W, H, ground - 0.12, 0.05, (220, 200, 235), 41)
    for k, px in enumerate((0.58, 0.66, 0.93) if L else (0.62, 0.9)):
        x, base = W * px, H * (ground - 0.07)
        hh, ww = H * 0.16 * (1 if L else 0.6), W * 0.035 * (1 if L else 1.7)
        for j in range(3):
            t0 = base - hh * j * 0.28
            wk = ww * (1 - j * 0.25)
            top = t0 - hh * 0.42
            d.polygon([(x - wk, t0), (x, top), (x + wk, t0)], fill=(90, 140, 130), outline=OUT, width=3)
            d.polygon([(x - wk * 0.45, top + (t0 - top) * 0.45), (x, top), (x + wk * 0.45, top + (t0 - top) * 0.45),
                       (x, top + (t0 - top) * 0.35)], fill=(255, 255, 255))
    hills(d, W, H, ground - 0.04, 0.025, (246, 232, 244), 42)
    d.rectangle([0, H * ground, W, H], fill=(252, 244, 250))
    # trunk
    tx, tw = W * (0.32 if L else 0.35), W * (0.12 if L else 0.2)
    d.polygon([(tx - tw * 1.25, H * ground), (tx - tw, 0), (tx + tw, 0), (tx + tw * 1.25, H * ground)], fill=(120, 84, 66))
    for k in range(7):
        x0 = tx - tw * 0.85 + k * tw * 0.28
        d.line([x0, H * 0.02, x0 + tw * 0.05, H * (ground - 0.02)], fill=(98, 68, 54), width=5)
    # bare branches with snow on top
    bw = max(10, int(min(W, H) * 0.022))
    for (x0, y0, x1, y1) in (((tx + tw * 0.9, H * 0.16, tx + W * (0.30 if L else 0.42), H * 0.07)),
                             ((tx - tw * 0.9, H * 0.22, tx - W * (0.24 if L else 0.34), H * 0.12))):
        d.line([x0, y0, x1, y1], fill=(120, 84, 66), width=bw)
        d.line([x0, y0 - bw * 0.6, x1, y1 - bw * 0.6], fill=(255, 255, 255), width=int(bw * 0.6))
    d.rectangle([tx - tw, 0, tx + tw, H * 0.015], fill=(255, 255, 255))
    hx, hy = tx, H * (0.40 if L else 0.37)
    hr, hh = (W * 0.06, H * 0.09) if L else (W * 0.097, H * 0.055)
    d.ellipse([hx - hr - 16, hy - hh - 16, hx + hr + 16, hy + hh + 16], fill=(95, 62, 46))
    d.ellipse([hx - hr, hy - hh, hx + hr, hy + hh], fill=(48, 32, 34))
    # snow banked around the roots
    d.ellipse([tx - tw * 1.7, H * (ground - 0.03), tx + tw * 1.7, H * (ground + 0.05)], fill=(252, 244, 250))
    # snowy stump right
    stx = W * (0.88 if L else 1.2)  # (off-frame in vertical so friends don't stand on it)
    sw2, sh2 = W * (0.05 if L else 0.08), H * (0.06 if L else 0.035)
    d.rectangle([stx - sw2, H * ground - sh2, stx + sw2, H * (ground + 0.01)], fill=(150, 105, 80), outline=OUT, width=4)
    E(d, stx, H * ground - sh2, sw2 + 8, sh2 * 0.35 + 6, (255, 255, 255, 255), ol=(210, 215, 240, 255), w=3)
    # blue snow shadows + sparkles
    for i in range(30):
        x, y = rnd.uniform(0, W), rnd.uniform(H * ground, H)
        d.line([x - 5, y, x + 5, y], fill=(255, 255, 255), width=2)
        d.line([x, y - 5, x, y + 5], fill=(255, 255, 255), width=2)
    for k in range(3):
        y = H * (ground + 0.04 + k * 0.035)
        d.ellipse([W * (0.45 + k * 0.1), y, W * (0.7 + k * 0.1), y + H * 0.012], fill=(228, 230, 250))
    return im, None, stars


_background_base10 = background


def background(kind, W, H):
    g = 0.86 if W > H else 0.74
    if kind == "snowy_owl_tree":
        return _snowy_owl_tree(W, H, g, random.Random(47))
    return _background_base10(kind, W, H)


CHARS.update({
    "pip_sticker": dict(fn=pup_sticker, kw=dict(), h=0.40),
    "pip_cosy_sticker": dict(fn=pup_sticker, kw=dict(cosy=True), h=0.40),
    "card_fly": dict(fn=card_fly, kw=dict(), h=0.11),
    "crayon_cup": dict(fn=crayon_cup, kw=dict(), h=0.10),
})
for _c in CRAYON_COLS:
    CHARS["crayon_" + _c] = dict(fn=crayon, kw=dict(col=_c), h=0.10)
for _s in STICKER_COLS:
    CHARS["sticker_" + _s] = dict(fn=sticker, kw=dict(shape=_s), h=0.07)
for _st in range(4):
    CHARS["tcard%d" % _st] = dict(fn=thank_card, kw=dict(stage=_st, n=0 if _st < 2 else 5), h=0.10)
for _n in range(1, 6):
    CHARS["tcard_s%d" % _n] = dict(fn=thank_card, kw=dict(stage=2, n=_n), h=0.10)
CHARS["tcard_glow"] = dict(fn=thank_card, kw=dict(stage=3, n=5, glow=True), h=0.10)


# ---------------------------------------------------------------- ep048: Hello Winter Morning Song
MORN_CURT, MORN_CURT2 = (255, 160, 180, 255), (255, 196, 210, 255)
MORN_QUILT, MORN_QUILT2 = (255, 196, 150, 255), (255, 218, 184, 255)


def _morning_room(W, H, ground, rnd, open_=True, frac=0.0):
    """ep048: Honey's sunny guest bedroom on a winter morning (Pip + Lulu's sleepover). Butter-yellow dotted
    wall over a mint panel, a big square window onto the snowy garden at sunrise (gold sun over snowy hills,
    pines, Lulu's lavender cottage far away), pink polka-dot curtains: `morning_dark` = curtains CLOSED (dim
    blue-grey room, one thin golden sunbeam through the gap), `morning_room` = curtains OPEN and tied back,
    bright. Landscape: window x 0.56-0.90 (sill top y=0.585 - Robin stands ON it at x=0.73 y=0.585 scale 0.9),
    bed left with a peach snowflake quilt FOREGROUND layer: friends sit IN it at x 0.19/0.37 y=0.88 scale 0.9;
    standing friends on the rug x 0.55-0.95. Vertical: window top centre (sill top y=0.445, Robin x=0.5
    y=0.445 scale 0.7), bed across the bottom: friends in it at x 0.32/0.68 y=0.76 scale 0.8."""
    L = W > H
    im = grad(W, H, (255, 240, 196), (255, 228, 186))
    d = ImageDraw.Draw(im)
    for i in range(int(90 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * (ground - 0.2))
        r = H * 0.004
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 252, 236))
    wy = H * (ground - (0.20 if L else 0.13))
    d.rectangle([0, wy, W, H * ground], fill=(186, 228, 206))
    d.rectangle([0, wy - 10, W, wy + 6], fill=(255, 252, 244), outline=OUT, width=3)
    for x in range(0, W, int(W * (0.06 if L else 0.1))):
        d.line([x, wy + 14, x, H * ground - 6], fill=(168, 212, 190), width=4)
    # window
    if L:
        x0, x1, y0, y1 = W * 0.56, W * 0.90, H * 0.12, H * 0.56
    else:
        x0, x1, y0, y1 = W * 0.16, W * 0.84, H * 0.10, H * 0.42
    ww, wh = int(x1 - x0), int(y1 - y0)
    win = grad(ww, wh, (130, 190, 250), (255, 214, 170))
    wd = ImageDraw.Draw(win)
    sx, sy, sr = ww * 0.32, wh * 0.62, min(ww, wh) * 0.13
    gl = Image.new("RGBA", (ww, wh), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse([sx - sr * 2.6, sy - sr * 2.6, sx + sr * 2.6, sy + sr * 2.6], fill=(255, 236, 160, 150))
    win.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
    wd = ImageDraw.Draw(win)
    wd.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 210, 90), outline=(250, 170, 70), width=5)
    for k in range(10):
        a = k / 10 * 2 * math.pi
        wd.line([sx + math.cos(a) * sr * 1.3, sy + math.sin(a) * sr * 1.3, sx + math.cos(a) * sr * 1.75,
                 sy + math.sin(a) * sr * 1.75], fill=(255, 205, 90), width=6)
    cloud(wd, ww * 0.75, wh * 0.18, min(ww, wh) / 900, (255, 255, 255))
    hills(wd, ww, wh, 0.70, 0.05, (236, 236, 252), 48)
    # Lulu's lavender cottage far right
    cx, base = ww * 0.78, wh * 0.74
    wd.rectangle([cx - ww * 0.07, base - wh * 0.13, cx + ww * 0.07, base], fill=(205, 185, 240), outline=OUT, width=3)
    wd.polygon([(cx - ww * 0.09, base - wh * 0.13), (cx, base - wh * 0.24), (cx + ww * 0.09, base - wh * 0.13)], fill=(255, 255, 255), outline=OUT)
    wd.rectangle([cx - ww * 0.02, base - wh * 0.09, cx + ww * 0.02, base - wh * 0.04], fill=(255, 220, 130))
    for (px, s) in ((0.10, 1.0), (0.55, 0.7)):
        x, b, hh = ww * px, wh * 0.80, wh * 0.30 * s
        for k in range(3):
            t0 = b - hh * k * 0.28
            wk = ww * 0.06 * s * (1 - k * 0.22) * (1 if L else 0.9)
            wd.polygon([(x - wk, t0), (x, t0 - hh * 0.42), (x + wk, t0)], fill=(80, 140, 120))
            wd.polygon([(x - wk * 0.45, t0 - hh * 0.22), (x, t0 - hh * 0.42), (x + wk * 0.45, t0 - hh * 0.22)], fill=(255, 255, 255))
    wd.rectangle([0, wh * 0.80, ww, wh], fill=(250, 248, 255))
    for i in range(25):
        x, y = rnd.uniform(0, ww), rnd.uniform(wh * 0.8, wh)
        wd.line([x - 4, y, x + 4, y], fill=(200, 215, 250), width=2)
    fr = (255, 252, 244)
    d.rectangle([x0 - 22, y0 - 22, x1 + 22, y1 + 22], fill=fr, outline=OUT, width=5)
    im.paste(win, (int(x0), int(y0)))
    d = ImageDraw.Draw(im)
    d.line([(x0 + x1) / 2, y0, (x0 + x1) / 2, y1], fill=fr, width=14)
    d.line([x0, (y0 + y1) / 2, x1, (y0 + y1) / 2], fill=fr, width=14)
    d.rectangle([x0, y0, x1, y1], outline=fr, width=8)
    sill = y1 + 22
    d.rounded_rectangle([x0 - 50, sill, x1 + 50, sill + H * (0.03 if L else 0.018)], 10, fill=fr, outline=OUT, width=4)
    # curtain rod
    d.rounded_rectangle([x0 - 80, y0 - 52, x1 + 80, y0 - 36], 8, fill=(200, 150, 110), outline=OUT, width=3)
    for xx in (x0 - 86, x1 + 86):
        E(d, xx, y0 - 44, 16, 16, (255, 210, 110, 255), w=3)

    def curtain(cx0, cx1, top, bot, tied):
        if tied:  # gathered to the side with a tie-back bow
            mid = top + (bot - top) * 0.55
            cw = cx1 - cx0
            d.polygon([(cx0, top), (cx1, top), (cx1 - cw * 0.25, mid), (cx1, bot), (cx0, bot), (cx0 + cw * 0.15, mid)],
                      fill=MORN_CURT, outline=OUT)
            d.rounded_rectangle([cx0 + cw * 0.05, mid - 12, cx1 - cw * 0.15, mid + 12], 8, fill=(255, 226, 120), outline=OUT, width=3)
        else:
            d.rectangle([cx0, top, cx1, bot], fill=MORN_CURT, outline=OUT, width=4)
            for k in range(1, 4):
                xx = cx0 + (cx1 - cx0) * k / 4
                d.line([xx, top + 10, xx, bot - 6], fill=(240, 140, 162), width=4)
        r2 = random.Random(int(cx0))
        for i in range(int((cx1 - cx0) * (bot - top) / 5000)):
            x, y = r2.uniform(cx0 + 12, cx1 - 12), r2.uniform(top + 12, bot - 12)
            if tied:
                cw = cx1 - cx0
                mid = top + (bot - top) * 0.55
                if abs(y - mid) < 30:
                    continue
            rr = H * 0.006
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 250, 250))
    ctop, cbot = y0 - 40, sill + H * 0.03
    if open_:
        cw = (x1 - x0) * 0.16
        curtain(x0 - 70, x0 - 70 + cw, ctop, cbot, True)
        d2 = ImageDraw.Draw(im)
        # mirror the right one
        tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = d
        curtain(x1 + 70 - cw, x1 + 70, ctop, cbot, True)
    else:
        half = ((x1 - x0) / 2 + 70) * (1 - 0.62 * frac)  # ep071: frac 0..1 = curtains pulled partly open
        curtain(x0 - 70, x0 - 70 + half - 4, ctop, cbot, False)
        curtain(x1 + 70 - half + 4, x1 + 70, ctop, cbot, False)
    # little sun picture on the wall
    px, py = (W * 0.08, H * 0.16) if L else (W * 0.12, H * 0.47)
    pr = H * (0.06 if L else 0.03)
    d.rounded_rectangle([px - pr, py - pr, px + pr, py + pr], 10, fill=(255, 255, 250), outline=(200, 150, 110), width=8)
    E(d, px, py, pr * 0.42, pr * 0.42, (255, 205, 80, 255), w=3)
    # floor + rug
    d.rectangle([0, H * ground, W, H], fill=(214, 168, 128))
    for k in range(1, 6):
        y = H * ground + (H - H * ground) * k / 6
        d.line([0, y, W, y], fill=(194, 148, 110), width=3)
    d.rectangle([0, H * ground - 10, W, H * ground + 6], fill=(255, 252, 244))
    if L:
        d.ellipse([W * 0.55, H * (ground - 0.005), W * 0.98, H * (ground + 0.1)], fill=(170, 210, 250), outline=(140, 186, 236), width=6)
    # bed
    bx = W * (0.28 if L else 0.5)
    bw = W * (0.22 if L else 0.44)
    htop = H * (ground - (0.32 if L else 0.2))
    d.rounded_rectangle([bx - bw, htop, bx + bw, H * ground], 50, fill=(255, 255, 250), outline=OUT, width=6)
    d.rounded_rectangle([bx - bw * 0.85, htop + H * 0.03, bx + bw * 0.85, H * ground], 40, fill=(186, 220, 250))
    hx, hy = bx, htop + H * (0.065 if L else 0.042)
    d.polygon(star_pts(hx, hy, H * (0.035 if L else 0.022)), fill=(255, 210, 80), outline=OUT, width=3)
    for s in (-1, 1):
        ppx = bx + s * bw * 0.45
        ppy = H * (ground - (0.16 if L else 0.1))
        d.rounded_rectangle([ppx - bw * 0.36, ppy - H * 0.04, ppx + bw * 0.36, ppy + H * 0.03], 30, fill=(255, 252, 248), outline=OUT, width=5)
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    qt = H * (ground - 0.10)
    qb = H * (ground + (0.05 if L else 0.04))
    fd.rounded_rectangle([bx - bw - 10, qt, bx + bw + 10, qb], 40, fill=MORN_QUILT, outline=OUT, width=6)
    n = 7 if L else 6
    for k in range(n + 1):
        x = bx - bw + k * 2 * bw / n
        rr = bw / n * 1.05
        fd.ellipse([x - rr, qt - rr * 0.55, x + rr, qt + rr * 0.6], fill=MORN_QUILT)
    fd.rectangle([bx - bw - 4, qt, bx + bw + 4, qt + H * 0.01], fill=MORN_QUILT)
    for k in range(n + 1):
        x = bx - bw + k * 2 * bw / n
        rr = bw / n * 1.05
        fd.arc([x - rr, qt - rr * 0.55, x + rr, qt + rr * 0.6], 190, 350, fill=OUT, width=5)
    fd.rounded_rectangle([bx - bw + 30, qt + H * 0.02, bx + bw - 30, qb - H * 0.02], 30, fill=MORN_QUILT2)
    rr2 = random.Random(48)
    for i in range(12 if L else 9):
        x, y = rr2.uniform(bx - bw + 50, bx + bw - 50), rr2.uniform(qt + H * 0.035, qb - H * 0.03)
        _flake(fd, x, y, H * (0.016 if L else 0.010), col=(255, 255, 255, 255), ol=(240, 170, 130, 255), w=4)
    if not open_:
        dal = int(105 * (1 - 0.8 * frac))
        dim = Image.new("RGBA", (W, H), (40, 50, 110, dal))
        im.alpha_composite(dim)
        a0 = fg.split()[3]
        fg.alpha_composite(Image.new("RGBA", (W, H), (40, 50, 110, dal)))
        fg.putalpha(a0)
        # thin golden sunbeam through the curtain gap
        bm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        mx = (x0 + x1) / 2
        gw = 6 + frac * (x1 - x0) * 0.5
        ImageDraw.Draw(bm).polygon([(mx - gw, y0 - 30), (mx + gw, y0 - 30), (mx + gw + W * (0.10 if L else 0.16), H * ground + 40),
                                    (mx - gw - W * (0.02 if L else 0.04), H * ground + 40)], fill=(255, 220, 130, 120))
        im.alpha_composite(bm.filter(ImageFilter.GaussianBlur(8)))
        d = ImageDraw.Draw(im)
        d.rectangle([mx - 3, y0 - 34, mx + 3, cbot], fill=(255, 236, 160))
    return im, fg, []


def _fix_fg_alpha(fg, orig):
    return fg


def pup_morning(eyes="open", m=0, h=400, bedhead=False, stretch=False):
    """ep048: Pip in his mint moon pajamas. bedhead=True = a big messy fur tuft sticking up (funny 'just woke
    up' moment); stretch=True = big good-morning stretch, both paws up high."""
    im = puppy(eyes=eyes, m=m, h=1000, costume="pajamas")
    im = im.resize((900, 1000), Image.LANCZOS) if im.size != (900, 1000) else im.copy()
    big = Image.new("RGBA", (900, 1200), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    FUR = (236, 182, 110, 255)
    PJ = (178, 232, 206, 255)
    if stretch:
        for side in (-1, 1):
            d.line([(450 + side * 120, 930), (450 + side * 330, 330)], fill=OUT, width=110)
            d.line([(450 + side * 120, 930), (450 + side * 330, 330)], fill=PJ, width=94)
            E(d, 450 + side * 335, 300, 62, 62, FUR, w=7)
    if bedhead:
        for (ang, ln, w) in ((-40, 170, 70), (-12, 220, 80), (15, 190, 75), (45, 140, 60), (-65, 120, 55)):
            a = math.radians(ang - 90)
            bx, by = 450 + math.cos(a) * 30, 420
            tx, ty = bx + math.cos(a) * ln, by + math.sin(a) * ln
            d.polygon([(bx - w * 0.5, by + 10), (bx + w * 0.5, by + 10), (tx, ty)], fill=FUR, outline=OUT, width=7)
    big.alpha_composite(im, (0, 200))
    if bedhead:
        d = ImageDraw.Draw(big)
        E(d, 450, 410, 120, 40, FUR, w=0)
    W, H = big.size
    return finish(big, (int(h * W / H), h))


def lamb_stretch(eyes="open", m=0, h=400, cap=True):
    """ep048: Lulu Lamb (blue star nightcap) doing a big morning stretch, woolly arms up high."""
    base = lulu_night(eyes=eyes, m=m, h=1000) if cap else lamb(eyes=eyes, m=m, h=1000)
    base = base.resize((900, 1000), Image.LANCZOS) if base.size != (900, 1000) else base
    big = Image.new("RGBA", (900, 1200), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    for side in (-1, 1):
        for k in range(7):
            t = k / 6
            x = 450 + side * (160 + 170 * t)
            y = 980 - 650 * t
            E(d, x, y, 62, 62, (255, 255, 252, 255), w=7)
        E(d, 450 + side * 335, 300, 44, 50, (120, 96, 100, 255), w=6)
    big.alpha_composite(base, (0, 200))
    W, H = big.size
    return finish(big, (int(h * W / H), h))


def porridge(eyes="open", m=0, h=150, n=5, banana=True):
    """ep048: warm breakfast porridge in a pink heart bowl with a spoon, `n` blueberries (0-5) on top in a
    row (counting) and two banana slices; soft steam."""
    W, H = 1000, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(3):
        x = 380 + k * 120
        d.arc([x - 40, 40, x + 40, 160], 100, 260, fill=(255, 255, 255, 230), width=12)
        d.arc([x - 40, 140, x + 40, 260], 280, 80, fill=(255, 255, 255, 230), width=12)
    d.chord([60, 160, 940, 760], 0, 180, fill=(255, 150, 175, 255), outline=OUT, width=10)
    E(d, 500, 440, 440, 90, (255, 236, 200, 255), w=10)
    E(d, 500, 448, 400, 66, (250, 228, 186, 255), w=0)
    for i in range(5):
        hx = 250 + i * 125
        d.polygon([(hx, 640), (hx - 30, 600), (hx - 15, 585), (hx, 598), (hx + 15, 585), (hx + 30, 600)], fill=(255, 255, 255, 255))
    if banana:
        for x in (300, 700):
            E(d, x, 440, 52, 24, (255, 240, 160, 255), ol=(220, 190, 90, 255), w=4)
            E(d, x, 440, 12, 6, (230, 200, 110, 255), w=0)
    for k in range(n):
        x = 380 + k * 60
        y = 448 + (12 if k % 2 else -12)
        E(d, x, y, 30, 28, (80, 90, 190, 255), ol=(40, 40, 110, 255), w=4)
        E(d, x - 8, y - 9, 8, 6, (190, 200, 255, 255), w=0)
    d.line([(800, 120), (700, 420)], fill=(200, 205, 220, 255), width=24)
    d.line([(800, 120), (700, 420)], fill=OUT, width=4)
    return finish(im, (int(h * W / H), h))


def blueberry(eyes="open", m=0, h=150):
    """ep048: one big smiley blueberry (counting close-ups)."""
    W, H = 400, 400
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    E(d, 200, 210, 170, 165, (90, 100, 205, 255), w=9)
    d.polygon(star_pts(200, 75, 40), fill=(60, 60, 130, 255))
    E(d, 140, 150, 34, 26, (190, 200, 255, 255), w=0)
    E(d, 155, 225, 16, 20, (40, 30, 60, 255), w=0)
    E(d, 245, 225, 16, 20, (40, 30, 60, 255), w=0)
    d.arc([170, 240, 230, 290], 20, 160, fill=(40, 30, 60, 255), width=8)
    E(d, 120, 265, 20, 12, (255, 160, 190, 200), w=0)
    E(d, 280, 265, 20, 12, (255, 160, 190, 200), w=0)
    return finish(im, (int(h * W / H), h))


_background_base11 = background


def background(kind, W, H):
    g = 0.86 if W > H else 0.74
    if kind == "morning_room":
        return _morning_room(W, H, g, random.Random(48), open_=True)
    if kind == "morning_dark":
        return _morning_room(W, H, g, random.Random(48), open_=False)
    return _background_base11(kind, W, H)


CHARS.update({
    "pip_bedhead": dict(fn=pup_morning, kw=dict(bedhead=True), h=0.48),
    "pip_stretch": dict(fn=pup_morning, kw=dict(stretch=True), h=0.48),
    "pip_morning": dict(fn=pup_morning, kw=dict(), h=0.48),
    "lulu_stretch": dict(fn=lamb_stretch, kw=dict(), h=0.48),
    "blueberry": dict(fn=blueberry, kw=dict(), h=0.08),
    "porridge": dict(fn=porridge, kw=dict(n=5), h=0.08),
})
for _n in range(6):
    CHARS["porridge%d" % _n] = dict(fn=porridge, kw=dict(n=_n), h=0.08)


def morning_lump(eyes="open", m=0, h=150):
    """ep048: fluffy peach snowflake-quilt mound for the morning_room bed. List it AFTER Pip (placed lower,
    landscape Pip x=0.37 y=0.93 + lump x=0.37 y=0.83 scale 1.0; vertical Pip x=0.68 y=0.83 + lump y=0.72
    scale 0.9) so only his ear tips peek out ('who is still asleep?')."""
    W, H = 1100, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([20, 60, 1080, 1060], 180, 360, fill=MORN_QUILT, outline=OUT, width=9)
    d.rectangle([28, 545, 1072, 560], fill=MORN_QUILT)
    d.chord([90, 140, 1010, 980], 190, 350, fill=MORN_QUILT2)
    rnd = random.Random(9)
    for i in range(9):
        a = rnd.uniform(math.pi * 1.15, math.pi * 1.85)
        rr = rnd.uniform(0.35, 0.8)
        x, y = 550 + math.cos(a) * 500 * rr, 560 + math.sin(a) * 470 * rr
        _flake(d, x, y, 26, col=(255, 255, 255, 255), ol=(240, 170, 130, 255), w=5)
    return finish(im, (int(h * W / H), h))


CHARS["morning_lump"] = dict(fn=morning_lump, kw=dict(), h=0.20)


# ---------------------------------------------------------------- ep051: Pip Puppy and Lulu's Rainbow Scarf
RAINBOW = ["red", "orange", "yellow", "green", "blue", "purple"]
YARN_COLS = {"red": ((236, 78, 86, 255), (200, 50, 62, 255)), "orange": ((255, 156, 60, 255), (225, 120, 30, 255)),
             "yellow": ((255, 214, 70, 255), (225, 178, 30, 255)), "green": ((100, 196, 110, 255), (60, 155, 75, 255)),
             "blue": ((88, 150, 238, 255), (55, 110, 205, 255)), "purple": ((170, 120, 230, 255), (130, 85, 195, 255))}


def _stripe_band(d, pts, width, seg, start=0, cols=None, ol=True):
    """Thick polyline whose colour changes every `seg` px along its length (rainbow knit stripes)."""
    cols = cols or RAINBOW
    if ol:
        d.line(pts, fill=OUT, width=int(width + 14), joint="curve")
        for (x, y) in (pts[0], pts[-1]):
            E(d, x, y, (width + 14) / 2, (width + 14) / 2, OUT, w=0)
    dist = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(L / 6))
        for k in range(steps):
            t0, t1 = k / steps, (k + 1) / steps
            dd = dist + L * (t0 + t1) / 2
            c = YARN_COLS[cols[(int(dd // seg) + start) % len(cols)]][0]
            d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1 + (x1 - x0) / L * 1.5,
                    y0 + (y1 - y0) * t1 + (y1 - y0) / L * 1.5)], fill=c, width=int(width))
        dist += L
    for (x, y), c in ((pts[0], cols[start % len(cols)]),):
        E(d, x, y, width / 2, width / 2, YARN_COLS[c][0], w=0)
    last = cols[(int(dist // seg) + start) % len(cols)]
    E(d, pts[-1][0], pts[-1][1], width / 2, width / 2, YARN_COLS[last][0], w=0)


def _fringe(d, x, y, dx, dy, n, span, col):
    """little yarn tassels: n strands starting along a short edge, pointing (dx, dy)."""
    for k in range(n):
        t = (k - (n - 1) / 2) / max(1, n - 1)
        bx, by = x + (-dy) * span * t, y + dx * span * t
        d.line([(bx, by), (bx + dx * 46, by + dy * 46)], fill=OUT, width=15)
        d.line([(bx, by), (bx + dx * 44, by + dy * 44)], fill=col, width=9)


def yarn_ball(eyes="open", m=0, h=150, col="red", face=True):
    """ep051: a round ball of knitting yarn with wound strands, a loose tail and a tiny smile."""
    W = H = 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, dk = YARN_COLS[col]
    d.line([(300, 330), (350, 380), (410, 372)], fill=OUT, width=16, joint="curve")
    d.line([(300, 330), (350, 380), (410, 372)], fill=c, width=9, joint="curve")
    E(d, 200, 210, 165, 160, c, w=9)
    for k in range(-3, 4):
        d.arc([70 + k * 12, 70 - k * 22, 330 + k * 12, 350 + k * 22], 200, 330, fill=dk, width=8)
    for k in range(-2, 3):
        d.arc([60 - k * 20, 90 + k * 14, 340 - k * 20, 330 + k * 14], 20, 150, fill=dk, width=7)
    if face:
        E(d, 160, 215, 14, 18, (45, 32, 40, 255), w=0)
        E(d, 240, 215, 14, 18, (45, 32, 40, 255), w=0)
        E(d, 165, 209, 5, 5, (255, 255, 255, 255), w=0)
        E(d, 245, 209, 5, 5, (255, 255, 255, 255), w=0)
        d.arc([175, 230, 225, 270], 20, 160, fill=(45, 32, 40, 255), width=7)
        E(d, 125, 250, 18, 10, (255, 160, 190, 190), w=0)
        E(d, 275, 250, 18, 10, (255, 160, 190, 190), w=0)
    return finish(im, (h, h))


def yarn_basket(eyes="open", m=0, h=150):
    """ep051: a round wicker basket full of six yarn balls (rainbow colours)."""
    W, H = 760, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for (col, x, y, s) in (("purple", 200, 120, 210), ("green", 380, 90, 220), ("blue", 560, 125, 210),
                           ("red", 260, 200, 220), ("yellow", 480, 200, 220), ("orange", 380, 230, 200)):
        b = yarn_ball(col=col, h=s, face=False)
        im.alpha_composite(b, (int(x - s / 2), int(y - s / 2 + 60)))
    d = ImageDraw.Draw(im)
    d.polygon([(70, 290), (690, 290), (620, 545), (140, 545)], fill=(214, 160, 100, 255), outline=OUT, width=8)
    for k in range(1, 4):
        y = 290 + k * 64
        d.line([(70 + k * 18, y), (690 - k * 18, y)], fill=(180, 125, 75, 255), width=6)
    for x in range(120, 680, 60):
        d.line([(x, 296), (x + (380 - x) * 0.12, 540)], fill=(190, 135, 85, 255), width=5)
    d.rounded_rectangle([50, 270, 710, 310], 20, fill=(230, 180, 120, 255), outline=OUT, width=8)
    return finish(im, (int(h * W / H), h))


def scarf_knit(eyes="open", m=0, h=150, n=6, needles=True, fringe=False, total=12):
    """ep051: the rainbow scarf lying flat (horizontal). n stripes in rainbow order (red, orange, yellow, green,
    blue, purple, then again) drawn from the LEFT on a fixed canvas, so the scarf 'grows' to the right as
    n goes up. needles=True: two wooden knitting needles with round pink knobs at the growing end.
    fringe=True: yarn tassels at both ends (finished scarf)."""
    SW = 96
    W, H = SW * total + 260, 330
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, y1 = 70, 95, 275
    if n > 0:
        x1 = x0 + SW * n
        d.rounded_rectangle([x0 - 7, y0 - 7, x1 + 7, y1 + 7], 18, fill=OUT)
        for k in range(n):
            c, dk = YARN_COLS[RAINBOW[k % 6]]
            d.rectangle([x0 + k * SW, y0, x0 + (k + 1) * SW, y1], fill=c)
            for yy in range(y0 + 14, y1 - 6, 30):   # little knit 'v' stitches
                for xx in range(x0 + k * SW + 14, x0 + (k + 1) * SW - 10, 34):
                    d.line([(xx, yy), (xx + 9, yy + 14), (xx + 18, yy)], fill=dk, width=5)
        if fringe:
            col0 = YARN_COLS[RAINBOW[0]][0]
            _fringe(d, x0 - 4, (y0 + y1) / 2, -1, 0, 6, (y1 - y0) * 0.86, col0)
            colN = YARN_COLS[RAINBOW[(n - 1) % 6]][0]
            _fringe(d, x1 + 4, (y0 + y1) / 2, 1, 0, 6, (y1 - y0) * 0.86, colN)
    else:
        x1 = x0
    if needles:
        nx = x1 + 10
        for (dx, a) in ((-10, 12), (12, -12)):
            r = math.radians(a)
            top = (nx + dx + math.sin(r) * 150, 40)
            bot = (nx + dx - math.sin(r) * 140, 318)
            d.line([top, bot], fill=OUT, width=24)
            d.line([top, bot], fill=(222, 178, 120, 255), width=13)
            E(d, top[0], top[1], 24, 24, (255, 150, 185, 255), w=6)
        if n > 0:
            c = YARN_COLS[RAINBOW[(n - 1) % 6]][0]
            d.line([(x1, (y0 + y1) / 2), (nx + 70, 300), (nx + 140, 320)], fill=OUT, width=15, joint="curve")
            d.line([(x1, (y0 + y1) / 2), (nx + 70, 300), (nx + 140, 320)], fill=c, width=8, joint="curve")
    return finish(im, (int(h * W / H), h))


def scarf_short(eyes="open", m=0, h=150):
    """ep051: Pip's little old scarf (too short now): blue with two white stripes, lying flat."""
    W, H = 560, 330
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    BLUE = (95, 155, 235, 255)
    d.rounded_rectangle([63, 88, 497, 282], 18, fill=OUT)
    d.rectangle([70, 95, 490, 275], fill=BLUE)
    for xx in (190, 370):
        d.rectangle([xx - 16, 95, xx + 16, 275], fill=(255, 255, 255, 255))
    _fringe(d, 66, 185, -1, 0, 5, 150, BLUE)
    _fringe(d, 494, 185, 1, 0, 5, 150, BLUE)
    return finish(im, (int(h * W / H), h))


def pup_tangle(eyes="open", m=0, h=400):
    """ep051 funny cold open: Pip all tangled up in red and blue yarn (strands round his ears, tummy and legs),
    a red yarn ball by his foot."""
    im = puppy(eyes=eyes, m=m, h=1000)
    im = im.resize((900, 1000), Image.LANCZOS) if im.size != (900, 1000) else im.copy()
    d = ImageDraw.Draw(im)
    R, B = YARN_COLS["red"][0], YARN_COLS["blue"][0]
    strands = [
        (R, [(120, 240), (260, 270), (420, 255), (600, 280), (780, 250)]),
        (B, [(150, 440), (260, 600), (450, 650), (640, 610), (760, 480)]),
        (R, [(250, 700), (400, 760), (560, 690), (700, 760)]),
        (B, [(260, 640), (380, 860), (520, 900), (650, 820)]),
        (R, [(330, 900), (420, 990), (560, 960)]),
        (B, [(110, 250), (170, 470), (300, 640)]),
    ]
    for col, pts in strands:
        d.line(pts, fill=OUT, width=20, joint="curve")
        d.line(pts, fill=col, width=11, joint="curve")
    big = Image.new("RGBA", (1100, 1000), (0, 0, 0, 0))
    big.alpha_composite(im, (0, 0))
    ball = yarn_ball(col="red", h=210, face=False)
    big.alpha_composite(ball, (820, 780))
    d = ImageDraw.Draw(big)
    d.line([(560, 960), (700, 940), (840, 900)], fill=OUT, width=20, joint="curve")
    d.line([(560, 960), (700, 940), (840, 900)], fill=R, width=11, joint="curve")
    W, H = big.size
    return finish(big, (int(h * W / H), h))


def pup_short(eyes="open", m=0, h=400):
    """ep051: Pip trying on his little old blue scarf - it is too short: it only reaches across the front
    of his neck and the two ends stick out, they can't tie (with little 'too short!' motion marks)."""
    im = puppy(eyes=eyes, m=m, h=1000)
    im = im.resize((900, 1000), Image.LANCZOS) if im.size != (900, 1000) else im.copy()
    d = ImageDraw.Draw(im)
    BLUE = (95, 155, 235, 255)
    d.rounded_rectangle([330, 600, 570, 676], 30, fill=BLUE, outline=OUT, width=8)
    for xx in (400, 500):
        d.line([(xx, 606), (xx, 670)], fill=(255, 255, 255, 255), width=18)
    for side in (-1, 1):
        x = 450 + side * 118
        d.polygon([(x, 610), (x + side * 70, 590), (x + side * 80, 650), (x, 668)], fill=BLUE, outline=OUT, width=7)
        for k in range(3):   # little 'can't reach' motion marks
            d.arc([x + side * 95 - 30, 590 + k * 26, x + side * 95 + 30, 620 + k * 26],
                  -60 if side > 0 else 120, 60 if side > 0 else 240, fill=OUT, width=6)
    return finish(im, (int(h * 0.9), h))


def lamb_scarf(eyes="open", m=0, h=400, wrap=False):
    """ep051: Lulu wearing the new long rainbow scarf. wrap=False: wound once round her neck with two very
    long stripy ends hanging down to the floor and curling along it (it's SO long!). wrap=True: funny - the
    scarf wound round and round up over her mouth and nose, only her eyes peek out."""
    base = lamb(eyes=eyes, m=m, h=1000)
    base = base.resize((900, 1000), Image.LANCZOS) if base.size != (900, 1000) else base
    W, H = 1200, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.alpha_composite(base, (150, 0))
    d = ImageDraw.Draw(im)
    cx = 600
    if not wrap:
        _stripe_band(d, [(cx - 200, 640), (cx + 200, 640)], 92, 70)
        _stripe_band(d, [(cx + 60, 650), (cx + 90, 800), (cx + 70, 940), (cx + 150, 975), (cx + 420, 975)], 80, 70, start=2)
        _fringe(d, cx + 460, 975, 1, 0, 5, 70, YARN_COLS["purple"][0])
        _stripe_band(d, [(cx - 70, 650), (cx - 110, 800), (cx - 80, 940), (cx - 160, 975), (cx - 430, 975)], 80, 70, start=4)
        _fringe(d, cx - 470, 975, -1, 0, 5, 70, YARN_COLS["red"][0])
    else:
        _stripe_band(d, [(cx + 60, 650), (cx + 100, 820), (cx + 160, 930), (cx + 330, 975)], 78, 70, start=3)
        _fringe(d, cx + 370, 975, 1, 0, 5, 70, YARN_COLS["blue"][0])
        for k, (yy, ww) in enumerate(((660, 215), (600, 235), (545, 235), (490, 222))):
            _stripe_band(d, [(cx - ww, yy), (cx + ww, yy)], 74, 64, start=k * 2)
    return finish(im, (int(h * W / H), h))


def scarf_pair(eyes="open", m=0, h=400):
    """ep051 twist: Lulu (left) and Pip (right) sharing ONE long rainbow scarf: round Lulu's neck, a cosy swag
    across, round Pip's neck, ends hanging. Same sprite for both voices (pipnlulu_scarf = Pip talks,
    lulunpip_scarf = Lulu talks)."""
    W, H = 1720, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lam = lamb(eyes=eyes, m=m, h=1000)
    pup = puppy(eyes=eyes, m=m, h=1000)
    im.alpha_composite(lam, (40, 0))
    im.alpha_composite(pup, (W - pup.width - 40, 0))
    d = ImageDraw.Draw(im)
    lx = 40 + 450
    px = W - pup.width - 40 + 450
    _stripe_band(d, [(lx - 70, 655), (lx - 100, 820), (lx - 60, 930)], 74, 70, start=4)
    _fringe(d, lx - 60, 965, 0, 1, 5, 60, YARN_COLS["green"][0])
    _stripe_band(d, [(lx - 200, 640), (lx + 190, 640), (lx + 260, 690), ((lx + px) / 2, 735),
                     (px - 260, 690), (px - 190, 636), (px + 190, 636)], 88, 70)
    _stripe_band(d, [(px + 70, 650), (px + 110, 800), (px + 80, 900)], 74, 70, start=1)
    _fringe(d, px + 80, 935, 0, 1, 5, 60, YARN_COLS["blue"][0])
    for (x, y) in ((lx - 210, 560), (px + 220, 560)):   # little warm hearts
        d.polygon(_heart_pts(x, y, 30), fill=(255, 130, 160, 255), outline=OUT, width=4)
    return finish(im, (int(h * W / H), h))


def _knit_nook(W, H, ground, rnd):
    """ep051: Mama's cosy knitting corner on a snowy afternoon: rose-peach wall with a soft knit-stitch
    pattern, a big window onto the snowy garden (pines, snowy hill, falling-snow dots), soft lilac curtains,
    a cubby shelf of yarn balls left, a string of little knitted bunting flags, Mama's teal armchair far
    right with a yarn basket, a floor lamp left, wooden floor and a low round-edged wooden table
    front-centre: props stand ON it at y=0.74 landscape (x 0.36-0.64) / y=0.64 vertical (x 0.22-0.78).
    Friends stand beside it (landscape x<=0.2 / >=0.72; vertical 0.17 / 0.83 scale 0.64)."""
    L = W > H
    im = grad(W, H, (255, 222, 214), (255, 236, 222))
    d = ImageDraw.Draw(im)
    sx, sy = int(W * (0.045 if L else 0.08)), int(H * 0.05)
    for yy in range(sy // 2, int(H * ground), sy):
        for xx in range((yy // sy) % 2 * sx // 2, W, sx):
            d.line([(xx - 9, yy - 6), (xx, yy + 6), (xx + 9, yy - 6)], fill=(250, 200, 196), width=4)
    # wainscot
    wy = H * (ground - (0.16 if L else 0.10))
    d.rectangle([0, wy, W, H * ground], fill=(200, 226, 214))
    d.rectangle([0, wy - 8, W, wy + 6], fill=(255, 250, 244), outline=OUT, width=3)
    # window with snowy garden
    wx0, wx1 = W * (0.30 if L else 0.15), W * (0.70 if L else 0.85)
    wy0, wy1 = H * (0.13 if L else 0.15), H * (0.52 if L else 0.40)
    d.rounded_rectangle([wx0 - 16, wy0 - 16, wx1 + 16, wy1 + 16], 24, fill=(255, 250, 240), outline=OUT, width=6)
    sw, sh = int(wx1 - wx0), int(wy1 - wy0)
    sky = grad(sw, sh, (176, 196, 246), (236, 228, 250))
    sd = ImageDraw.Draw(sky)
    hills(sd, sw, sh, 0.70, 0.07, (246, 248, 255), 7)
    sd.rectangle([0, sh * 0.80, sw, sh], fill=(250, 252, 255))
    for k, px in enumerate((0.12, 0.26, 0.82)):
        bx, base, s = sw * px, sh * (0.78 + 0.02 * k), sh * (0.30 if k != 1 else 0.24)
        for j in range(3):
            yy = base - s * (0.25 + j * 0.28)
            ww = s * (0.36 - j * 0.09)
            sd.polygon([(bx - ww, yy + s * 0.18), (bx + ww, yy + s * 0.18), (bx, yy - s * 0.2)], fill=(110, 170, 140))
            sd.polygon([(bx - ww * 0.6, yy - s * 0.02), (bx + ww * 0.6, yy - s * 0.02), (bx, yy - s * 0.2)], fill=(255, 255, 255))
    for i in range(int(40 * sw * sh / (770 * 420))):
        x, y = rnd.uniform(0, sw), rnd.uniform(0, sh * 0.9)
        r = rnd.uniform(3, 6)
        sd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    im.alpha_composite(sky, (int(wx0), int(wy0)))
    d = ImageDraw.Draw(im)
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=(255, 250, 240), width=12)
    d.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], fill=(255, 250, 240), width=12)
    d.rounded_rectangle([wx0 - 26, wy1 + 4, wx1 + 26, wy1 + 30], 8, fill=(220, 170, 125), outline=OUT, width=4)
    for side in (0, 1):   # lilac curtains
        cx = wx0 - W * 0.04 if side == 0 else wx1 + W * 0.04
        cw = W * (0.035 if L else 0.05)
        d.rounded_rectangle([cx - cw, wy0 - 30, cx + cw, wy1 + 50], 30, fill=(200, 175, 240), outline=OUT, width=5)
        for k in range(1, 3):
            d.line([(cx - cw + k * cw * 2 / 3, wy0 - 20), (cx - cw + k * cw * 2 / 3, wy1 + 40)], fill=(180, 152, 225), width=4)
    d.rounded_rectangle([wx0 - W * 0.09, wy0 - 46, wx1 + W * 0.09, wy0 - 24], 10, fill=(200, 150, 110), outline=OUT, width=4)
    # knitted bunting across the top
    by0 = H * (0.045 if L else 0.06)
    pts = [(x, by0 + math.sin(x / W * math.pi) * H * 0.03) for x in range(0, W + 1, 20)]
    d.line(pts, fill=(150, 110, 90), width=4)
    nflag = 11 if L else 6
    for k in range(nflag):
        fx = W * (k + 0.5) / nflag
        fy = by0 + math.sin(fx / W * math.pi) * H * 0.03
        fw, fh = W * (0.022 if L else 0.04), H * (0.05 if L else 0.035)
        c, dk = YARN_COLS[RAINBOW[k % 6]]
        d.polygon([(fx - fw, fy), (fx + fw, fy), (fx, fy + fh)], fill=c, outline=OUT, width=3)
        d.line([(fx - fw * 0.4, fy + fh * 0.25), (fx, fy + fh * 0.5), (fx + fw * 0.4, fy + fh * 0.25)], fill=dk, width=3)
    # cubby shelf with yarn balls (left wall)
    shx0, shx1 = W * (0.03 if L else 0.03), W * (0.20 if L else 0.13)
    shy0, shy1 = H * (0.16 if L else 0.47), H * (0.46 if L else 0.62)
    if L:
        d.rounded_rectangle([shx0, shy0, shx1, shy1], 10, fill=(214, 166, 118), outline=OUT, width=5)
        cols = [["red", "yellow"], ["blue", "green"], ["purple", "orange"]]
        rh = (shy1 - shy0) / 3
        for r in range(3):
            y0c = shy0 + r * rh
            d.rounded_rectangle([shx0 + 12, y0c + 10, shx1 - 12, y0c + rh - 6], 8, fill=(240, 205, 160))
            for c in range(2):
                bx = shx0 + (shx1 - shx0) * (0.3 + 0.4 * c)
                bs = int(min(rh * 0.78, (shx1 - shx0) * 0.38))
                b = yarn_ball(col=cols[r][c], h=bs, face=False)
                im.alpha_composite(b, (int(bx - bs / 2), int(y0c + rh - 6 - bs)))
        d = ImageDraw.Draw(im)
    # floor
    d.rectangle([0, H * ground, W, H], fill=(225, 180, 135))
    for k in range(1, 6):
        yy = H * ground + (H - H * ground) * k / 6
        d.line([(0, yy), (W, yy)], fill=(205, 158, 115), width=3)
    # Mama's teal armchair + yarn basket (far right, landscape only)
    if L:
        ax = W * 0.90
        d.rounded_rectangle([ax - W * 0.075, H * 0.50, ax + W * 0.075, H * 0.74], 50, fill=(90, 180, 175), outline=OUT, width=6)
        d.rounded_rectangle([ax - W * 0.10, H * 0.62, ax + W * 0.10, H * 0.84], 40, fill=(110, 196, 190), outline=OUT, width=6)
        for s in (-1, 1):
            d.rounded_rectangle([ax + s * W * 0.10 - W * 0.022, H * 0.60, ax + s * W * 0.10 + W * 0.022, H * 0.84], 30,
                                fill=(90, 180, 175), outline=OUT, width=6)
        d.rounded_rectangle([ax - W * 0.07, H * 0.64, ax + W * 0.07, H * 0.70], 20, fill=(255, 205, 160), outline=OUT, width=4)
        for s in (-1, 1):
            d.rectangle([ax + s * W * 0.085 - 8, H * 0.84, ax + s * W * 0.085 + 8, H * ground + 6], fill=(150, 100, 70), outline=OUT, width=3)
    # floor lamp (left)
    lx = W * (0.24 if L else 0.08)
    if L:
        d.line([(lx, H * 0.30), (lx, H * ground)], fill=(150, 110, 90), width=10)
        d.ellipse([lx - 40, H * ground - 14, lx + 40, H * ground + 10], fill=(150, 110, 90), outline=OUT, width=3)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([lx - 110, H * 0.22, lx + 110, H * 0.40], fill=(255, 240, 170, 110))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30)))
        d = ImageDraw.Draw(im)
        d.polygon([(lx - 70, H * 0.32), (lx + 70, H * 0.32), (lx + 45, H * 0.22), (lx - 45, H * 0.22)], fill=(255, 226, 140), outline=OUT, width=5)
    # low table front-centre (top at y=0.74 landscape / 0.64 vertical)
    ty = H * (0.74 if L else 0.64)
    tx0, tx1 = W * (0.33 if L else 0.18), W * (0.67 if L else 0.82)
    for lgx in (tx0 + 30, tx1 - 30):
        d.rectangle([lgx - 14, ty, lgx + 14, H * (ground + 0.08)], fill=(185, 130, 90), outline=OUT, width=4)
    d.rounded_rectangle([tx0, ty - 6, tx1, ty + H * 0.03], 14, fill=(210, 160, 110), outline=OUT, width=5)
    d.rounded_rectangle([tx0 + 30, ty - 4, tx1 - 30, ty + 8], 6, fill=(255, 236, 240))
    return im


_background_base12 = background


def background(kind, W, H):
    if kind == "knit_nook":
        return _knit_nook(W, H, 0.86 if W > H else 0.74, random.Random(51)), None, []
    return _background_base12(kind, W, H)


CHARS.update({
    "yarn_basket": dict(fn=yarn_basket, kw=dict(), h=0.12),
    "scarf_short": dict(fn=scarf_short, kw=dict(), h=0.06),
    "scarf_rainbow": dict(fn=scarf_knit, kw=dict(n=12, needles=False, fringe=True), h=0.06),
    "pip_tangle": dict(fn=pup_tangle, kw=dict(), h=0.40),
    "pip_short": dict(fn=pup_short, kw=dict(), h=0.40),
    "lulu_long": dict(fn=lamb_scarf, kw=dict(), h=0.40),
    "lulu_wrap": dict(fn=lamb_scarf, kw=dict(wrap=True), h=0.40),
    "pipnlulu_scarf": dict(fn=scarf_pair, kw=dict(), h=0.40),
    "lulunpip_scarf": dict(fn=scarf_pair, kw=dict(), h=0.40),
})
for _c in RAINBOW:
    CHARS["yarn_" + _c] = dict(fn=yarn_ball, kw=dict(col=_c), h=0.08)
for _n in range(13):
    CHARS["scarf_k%d" % _n] = dict(fn=scarf_knit, kw=dict(n=_n), h=0.06)


def scarf_quiz(eyes="open", m=0, h=150, n=3):
    """ep051 thumbnail/quiz prop: n rainbow stripes then one empty dashed stripe with a big '?' (what's next?)."""
    base = scarf_knit(n=n, needles=False, total=n + 1, h=330)
    W, H = base.size
    d = ImageDraw.Draw(base)
    x0 = 70 + 96 * n + 14
    x1 = x0 + 96
    for yy in range(95, 275, 26):
        d.line([(x0, yy), (x0, yy + 14)], fill=OUT, width=6)
        d.line([(x1, yy), (x1, yy + 14)], fill=OUT, width=6)
    for xx in range(int(x0), int(x1), 26):
        d.line([(xx, 95), (xx + 14, 95)], fill=OUT, width=6)
        d.line([(xx, 275), (xx + 14, 275)], fill=OUT, width=6)
    from PIL import ImageFont
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 150)
    except Exception:
        f = ImageFont.load_default()
    d.text(((x0 + x1) / 2, 185), "?", font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=OUT)
    return finish(base, (int(h * W / H), h))


CHARS["scarf_q3"] = dict(fn=scarf_quiz, kw=dict(n=3), h=0.06)


# ---------------------------------------------------------------- ep052: Pip Puppy's Jingle Bell Band
def _note(d, x, y, s, col, double=False):
    """a little music note (or a double quaver) drawn with an outline."""
    w = max(3, int(s * 0.12))
    if double:
        E(d, x, y, s * 0.32, s * 0.24, col, w=max(2, w // 2))
        E(d, x + s * 0.75, y - s * 0.12, s * 0.32, s * 0.24, col, w=max(2, w // 2))
        d.line([(x + s * 0.28, y), (x + s * 0.28, y - s)], fill=OUT, width=w)
        d.line([(x + s * 1.03, y - s * 0.12), (x + s * 1.03, y - s * 1.12)], fill=OUT, width=w)
        d.polygon([(x + s * 0.28, y - s), (x + s * 1.03, y - s * 1.12), (x + s * 1.03, y - s * 0.92), (x + s * 0.28, y - s * 0.8)], fill=OUT)
    else:
        E(d, x, y, s * 0.34, s * 0.25, col, w=max(2, w // 2))
        d.line([(x + s * 0.3, y), (x + s * 0.3, y - s)], fill=OUT, width=w)
        d.line([(x + s * 0.3, y - s), (x + s * 0.65, y - s * 0.62)], fill=OUT, width=w)


NOTE_COLS = [(255, 150, 170), (255, 205, 90), (130, 200, 240), (150, 215, 150), (200, 165, 240)]


def _band_room(W, H, ground, rnd):
    """ep052: Pip's cosy music corner on a snowy afternoon: sky-blue wall with soft music notes, big window
    onto the snowy garden, rainbow music-note bunting, a toy shelf with a xylophone left, a tall plant right,
    wooden floor and a round red-and-yellow 'stage' rug front-centre (friends stand on it)."""
    L = W > H
    im = grad(W, H, (196, 226, 246), (222, 238, 250))
    d = ImageDraw.Draw(im)
    for k in range(int(26 if L else 20)):
        x, y = rnd.uniform(0, W), rnd.uniform(H * 0.05, H * (ground - 0.12))
        c = NOTE_COLS[k % 5]
        _note(d, x, y, H * (0.025 if L else 0.016), tuple(int(v * 0.35 + 230 * 0.65) for v in c) + (255,), double=k % 3 == 0)
    # window
    wx0, wx1 = W * (0.33 if L else 0.16), W * (0.67 if L else 0.84)
    wy0, wy1 = H * (0.14 if L else 0.16), H * (0.50 if L else 0.40)
    d.rounded_rectangle([wx0 - 18, wy0 - 18, wx1 + 18, wy1 + 18], 26, fill=(255, 250, 240), outline=OUT, width=6)
    sw, sh = int(wx1 - wx0), int(wy1 - wy0)
    sky = grad(sw, sh, (170, 200, 250), (250, 222, 236))
    sd = ImageDraw.Draw(sky)
    E(sd, sw * 0.78, sh * 0.28, sh * 0.11, sh * 0.11, (255, 236, 170), ol=None, w=0)
    hills(sd, sw, sh, 0.66, 0.07, (240, 244, 255), 3)
    sd.rectangle([0, sh * 0.80, sw, sh], fill=(250, 252, 255))
    for k, px in enumerate((0.1, 0.24, 0.86)):
        bx, base, s = sw * px, sh * (0.80 + 0.02 * k), sh * (0.32 if k != 1 else 0.25)
        for j in range(3):
            yy = base - s * (0.25 + j * 0.28)
            ww = s * (0.36 - j * 0.09)
            sd.polygon([(bx - ww, yy + s * 0.18), (bx + ww, yy + s * 0.18), (bx, yy - s * 0.2)], fill=(110, 170, 140))
            sd.polygon([(bx - ww * 0.6, yy - s * 0.02), (bx + ww * 0.6, yy - s * 0.02), (bx, yy - s * 0.2)], fill=(255, 255, 255))
    # little snowman far away in the garden
    sxm, sym = sw * 0.55, sh * 0.86
    E(sd, sxm, sym, sh * 0.06, sh * 0.05, (255, 255, 255), w=3)
    E(sd, sxm, sym - sh * 0.08, sh * 0.04, sh * 0.04, (255, 255, 255), w=3)
    sd.polygon([(sxm - sh * 0.04, sym - sh * 0.11), (sxm + sh * 0.04, sym - sh * 0.11), (sxm, sym - sh * 0.17)], fill=(240, 90, 100))
    for i in range(int(36 * sw * sh / (770 * 420))):
        x, y = rnd.uniform(0, sw), rnd.uniform(0, sh * 0.92)
        r = rnd.uniform(3, 6)
        sd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    im.paste(sky, (int(wx0), int(wy0)))
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=(255, 250, 240), width=14)
    d.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], fill=(255, 250, 240), width=14)
    d.rectangle([wx0, wy0, wx1, wy1], outline=OUT, width=5)
    d.rounded_rectangle([wx0 - 40, wy1 + 10, wx1 + 40, wy1 + 40], 12, fill=(255, 250, 240), outline=OUT, width=5)
    # curtains
    for s in (-1, 1):
        cx = wx0 - 30 if s < 0 else wx1 + 30
        cw = W * (0.06 if L else 0.08)
        pts = [(cx - cw / 2, wy0 - 40), (cx + cw / 2, wy0 - 40), (cx + cw * 0.35, wy1 + 30), (cx - cw * 0.35, wy1 + 30)]
        d.polygon(pts, fill=(255, 196, 120), outline=OUT, width=5)
        for k in range(1, 3):
            d.line([(cx - cw / 2 + cw * k / 3, wy0 - 40), (cx - cw * 0.35 + cw * 0.7 * k / 3, wy1 + 30)], fill=(240, 170, 100), width=4)
    d.rounded_rectangle([wx0 - 90, wy0 - 52, wx1 + 90, wy0 - 34], 8, fill=(205, 150, 100), outline=OUT, width=4)
    # rainbow note bunting across the top
    by = H * (0.06 if L else 0.08)
    pts = [(x, by + math.sin(x / W * math.pi) * H * 0.035) for x in np.linspace(0, W, 40)]
    d.line(pts, fill=OUT, width=4)
    nflag = 12 if L else 7
    for k in range(nflag):
        x = W * (k + 0.5) / nflag
        y = by + math.sin(x / W * math.pi) * H * 0.035
        fw = W * (0.028 if L else 0.05)
        d.polygon([(x - fw, y), (x + fw, y), (x, y + fw * 1.6)], fill=NOTE_COLS[k % 5], outline=OUT, width=3)
        _note(d, x - fw * 0.15, y + fw * 0.85, fw * 0.7, (255, 255, 255, 255))
    # floor
    gy = H * ground
    d.rectangle([0, gy - H * 0.06, W, gy], fill=(255, 246, 236))
    d.line([(0, gy - H * 0.06), (W, gy - H * 0.06)], fill=OUT, width=4)
    d.rectangle([0, gy, W, H], fill=(226, 180, 132))
    for k in range(1, 8):
        yy = gy + (H - gy) * k / 8
        d.line([(0, yy), (W, yy)], fill=(206, 160, 114), width=3)
    d.line([(0, gy), (W, gy)], fill=OUT, width=5)
    # round stage rug
    rx, ry = W * 0.5, gy + (H - gy) * 0.42
    E(d, rx, ry, W * (0.36 if L else 0.48), (H - gy) * 0.36, (240, 100, 110), w=5)
    E(d, rx, ry, W * (0.30 if L else 0.40), (H - gy) * 0.27, (255, 210, 100), w=0)
    E(d, rx, ry, W * (0.22 if L else 0.30), (H - gy) * 0.18, (240, 100, 110), w=0)
    for k in range(10):
        a = 2 * math.pi * k / 10
        _star = [(rx + math.cos(a) * W * (0.26 if L else 0.35), ry + math.sin(a) * (H - gy) * 0.225)]
        x0, y0 = _star[0]
        E(d, x0, y0, H * 0.008, H * 0.008, (255, 255, 255), w=0)
    # toy shelf with a xylophone, left
    if L:
        sx0, sx1, sy0 = W * 0.03, W * 0.22, gy - H * 0.30
    else:
        sx0, sx1, sy0 = -W * 0.06, W * 0.14, gy - H * 0.20
    d.rectangle([sx0, sy0, sx1, gy], fill=(205, 150, 100), outline=OUT, width=5)
    d.rectangle([sx0 + 14, sy0 + 14, sx1 - 14, (sy0 + gy) / 2 - 6], fill=(170, 115, 75))
    d.rectangle([sx0 + 14, (sy0 + gy) / 2 + 6, sx1 - 14, gy - 14], fill=(170, 115, 75))
    # xylophone on top
    xw = (sx1 - sx0) * 0.8
    xs = sx0 + (sx1 - sx0) * 0.1
    nb = 6
    for k in range(nb):
        bw = xw / nb * 0.78
        bh = H * (0.07 - 0.007 * k) if L else H * (0.045 - 0.004 * k)
        x = xs + xw * k / nb
        d.rounded_rectangle([x, sy0 - bh, x + bw, sy0], 6, fill=[(240, 90, 100), (255, 160, 70), (255, 215, 80), (120, 200, 120), (100, 170, 240), (180, 130, 230)][k], outline=OUT, width=3)
    # shelf toys: a ball and blocks
    E(d, sx0 + (sx1 - sx0) * 0.3, (sy0 + gy) / 2 - H * 0.04, H * 0.03, H * 0.03, (100, 170, 240), w=4)
    d.rectangle([sx0 + (sx1 - sx0) * 0.55, (sy0 + gy) / 2 - H * 0.075, sx0 + (sx1 - sx0) * 0.8, (sy0 + gy) / 2 - 8], fill=(255, 215, 80), outline=OUT, width=4)
    E(d, sx0 + (sx1 - sx0) * 0.5, gy - H * 0.045, H * 0.03, H * 0.025, (240, 100, 110), w=4)
    # tall plant right
    px = W * (0.92 if L else 0.9)
    U = H if L else W * 0.9
    d.polygon([(px - U * 0.06, gy - U * 0.11), (px + U * 0.06, gy - U * 0.11), (px + U * 0.045, gy), (px - U * 0.045, gy)], fill=(240, 140, 110), outline=OUT, width=5)
    for ang, ln in ((-60, 0.20), (-90, 0.27), (-120, 0.21), (-75, 0.14), (-105, 0.15)):
        a = math.radians(ang)
        tx, ty = px + math.cos(a) * U * ln * 0.8, gy - U * 0.11 + math.sin(a) * U * ln
        E(d, (px + tx) / 2, (gy - U * 0.11 + ty) / 2, U * 0.03, U * ln * 0.5, (110, 190, 120), w=4)
    return im


_background_base13 = background


def background(kind, W, H):
    if kind == "band_room":
        return _band_room(W, H, 0.86 if W > H else 0.74, random.Random(52)), None, []
    return _background_base13(kind, W, H)


def _pot(d, cx, top, w, h, face=False, eyes="open"):
    """an upside-down silver cooking pot = a pretend drum (flat bottom on top, two side handles)."""
    SIL, LT, DK = (200, 210, 222, 255), (232, 238, 246, 255), (160, 172, 188, 255)
    for s in (-1, 1):
        hx = cx + s * w * 0.56
        d.rounded_rectangle([hx - w * 0.08, top + h * 0.40, hx + w * 0.08, top + h * 0.58], int(w * 0.05), fill=(60, 60, 70, 255), outline=OUT, width=6)
    d.rounded_rectangle([cx - w / 2, top + h * 0.1, cx + w / 2, top + h], int(w * 0.08), fill=SIL, outline=OUT, width=7)
    d.rectangle([cx - w * 0.42, top + h * 0.2, cx - w * 0.32, top + h * 0.92], fill=LT)
    d.rectangle([cx + w * 0.3, top + h * 0.2, cx + w * 0.4, top + h * 0.92], fill=DK)
    d.rounded_rectangle([cx - w * 0.54, top + h * 0.86, cx + w * 0.54, top + h], int(h * 0.06), fill=SIL, outline=OUT, width=7)
    E(d, cx, top + h * 0.1, w / 2, h * 0.11, LT, w=7)
    if face:
        ey = top + h * 0.48
        E(d, cx - w * 0.15, ey, w * 0.04, w * 0.05, OUT, w=0); E(d, cx + w * 0.15, ey, w * 0.04, w * 0.05, OUT, w=0)
        d.arc([cx - w * 0.09, ey + w * 0.02, cx + w * 0.09, ey + w * 0.13], 20, 160, fill=OUT, width=max(3, int(w * 0.025)))


def _spoon(d, x0, y0, x1, y1, wdt):
    """wooden spoon from handle end (x0,y0) to bowl (x1,y1)."""
    WOOD = (214, 160, 104, 255)
    d.line([(x0, y0), (x1, y1)], fill=OUT, width=int(wdt + 12))
    d.line([(x0, y0), (x1, y1)], fill=WOOD, width=int(wdt))
    a = math.atan2(y1 - y0, x1 - x0)
    bx, by = x1 + math.cos(a) * wdt * 1.2, y1 + math.sin(a) * wdt * 1.2
    E(d, bx, by, wdt * 1.5, wdt * 1.5, WOOD, w=6)


def pot_drum(eyes="open", m=0, h=150, face=True):
    """ep052: an upside-down cooking pot pretend drum with a wooden-spoon drumstick lying in front."""
    W, H = 640, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _pot(d, 320, 60, 440, 400, face=face, eyes=eyes)
    _spoon(d, 120, 500, 470, 430, 26)
    return finish(im, (int(h * W / H), h))


def shaker_jar(eyes="open", m=0, h=150):
    """ep052: Dotty's home-made shaker: a little clear jar with colourful dry beans inside, a GREEN lid and a
    green ribbon bow, tiny smiley face."""
    W, H = 360, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    GR = (110, 200, 120, 255)
    d.rounded_rectangle([50, 120, 310, 500], 50, fill=(200, 240, 210, 255), outline=OUT, width=7)
    rnd = random.Random(7)
    for k in range(70):
        x, y = rnd.uniform(80, 280), rnd.uniform(330, 470)
        c = [(240, 90, 100), (255, 200, 80), (120, 90, 60), (255, 255, 240), (240, 140, 60)][k % 5]
        E(d, x, y, 14, 10, c + (255,), w=2)
    d.rounded_rectangle([40, 60, 320, 140], 18, fill=GR, outline=OUT, width=7)
    for s in (-1, 1):
        d.polygon([(180, 100), (180 + s * 90, 40), (180 + s * 95, 140)], fill=(90, 180, 100, 255), outline=OUT, width=5)
    E(d, 180, 100, 24, 22, (90, 180, 100, 255), w=5)
    E(d, 130, 230, 11, 14, OUT, w=0); E(d, 230, 230, 11, 14, OUT, w=0)
    d.arc([150, 230, 210, 280], 20, 160, fill=OUT, width=6)
    return finish(im, (int(h * W / H), h))


def _shake_lines(d, cx, cy, r, col=(255, 200, 90, 255)):
    for s in (-1, 1):
        for k in range(2):
            d.arc([cx - r - k * 26, cy - r - k * 26, cx + r + k * 26, cy + r + k * 26],
                  (150 if s < 0 else -30) + 10, (210 if s < 0 else 30) - 10, fill=col, width=9)


def pup_drum(eyes="open", m=0, h=400, fast=False):
    """ep052: Pip with his pot drum in front of his tummy, a wooden-spoon drumstick raised in his right paw."""
    im = puppy(eyes=eyes, m=m, h=1000)
    im = im.resize((900, 1000), Image.LANCZOS) if im.size != (900, 1000) else im.copy()
    big = Image.new("RGBA", (1100, 1050), (0, 0, 0, 0))
    big.alpha_composite(im, (60, 50))
    d = ImageDraw.Draw(big)
    _pot(d, 510, 690, 470, 360, face=False)
    _spoon(d, 720, 720, 900, 450, 26)
    E(d, 720, 730, 62, 58, (236, 182, 110, 255), w=7)
    if fast:
        _shake_lines(d, 900, 420, 80, (255, 255, 255, 255))
    for (x, y) in ((300, 650), (740, 640)):
        d.line([x - 20, y, x + 20, y], fill=(255, 215, 90, 255), width=7)
        d.line([x, y - 20, x, y + 20], fill=(255, 215, 90, 255), width=7)
    W, H = big.size
    return finish(big, (int(h * W / H), h))


def pup_pothat(eyes="open", m=0, h=400):
    """ep052 funny: Pip with the upside-down pot on his head, slipped down over his eyes; ears stick out."""
    im = puppy(eyes=eyes, m=m, h=1000)
    im = im.resize((900, 1000), Image.LANCZOS) if im.size != (900, 1000) else im.copy()
    big = Image.new("RGBA", (900, 1200), (0, 0, 0, 0))
    big.alpha_composite(im, (0, 200))
    d = ImageDraw.Draw(big)
    _pot(d, 440, 200, 470, 420)
    for (x, y) in ((120, 260), (780, 250)):
        d.line([x - 26, y, x + 26, y], fill=(255, 215, 90, 255), width=8)
        d.line([x, y - 26, x, y + 26], fill=(255, 215, 90, 255), width=8)
    d.arc([60, 140, 230, 330], 200, 260, fill=OUT, width=8)
    d.arc([660, 140, 830, 330], 280, 340, fill=OUT, width=8)
    W, H = big.size
    return finish(big, (int(h * W / H), h))


def lamb_bells(eyes="open", m=0, h=400, shake=False):
    """ep052: Lulu holding her jingle bell stick up in her woolly paw (shake=True adds jingle lines)."""
    im = lamb(eyes=eyes, m=m, h=1000)
    im = im.resize((900, 1000), Image.LANCZOS) if im.size != (900, 1000) else im.copy()
    big = Image.new("RGBA", (1100, 1000), (0, 0, 0, 0))
    big.alpha_composite(im, (0, 0))
    stick = bell_stick(h=520).rotate(-18, expand=True, resample=Image.BICUBIC)
    big.alpha_composite(stick, (700, 250))
    d = ImageDraw.Draw(big)
    E(d, 765, 690, 60, 56, (255, 252, 246, 255), w=7)
    if shake:
        _shake_lines(d, 870, 360, 150)
    W, H = big.size
    return finish(big, (int(h * W / H), h))


def duck_shaker(eyes="open", m=0, h=330):
    """ep052: Dotty holding her green shaker jar up by her wing."""
    im = duckling(eyes=eyes, m=m, h=1000)
    big = Image.new("RGBA", (1200, 1000), (0, 0, 0, 0))
    big.alpha_composite(im, (0, 0))
    jar = shaker_jar(h=380).rotate(-15, expand=True, resample=Image.BICUBIC)
    big.alpha_composite(jar, (820, 380))
    d = ImageDraw.Draw(big)
    E(d, 840, 700, 80, 55, (250, 200, 70, 255), w=7)
    _shake_lines(d, 960, 560, 170)
    W, H = big.size
    return finish(big, (int(h * W / H), h))


CHARS.update({
    "pot_drum": dict(fn=pot_drum, kw=dict(), h=0.10),
    "shaker_jar": dict(fn=shaker_jar, kw=dict(), h=0.10),
    "pip_drum": dict(fn=pup_drum, kw=dict(), h=0.42),
    "pip_drumfast": dict(fn=pup_drum, kw=dict(fast=True), h=0.42),
    "pip_pothat": dict(fn=pup_pothat, kw=dict(), h=0.48),
    "lulu_bells": dict(fn=lamb_bells, kw=dict(), h=0.40),
    "lulu_jingle": dict(fn=lamb_bells, kw=dict(shake=True), h=0.40),
    "dotty_shaker": dict(fn=duck_shaker, kw=dict(), h=0.28),
})


# ---------------------------------------------------------------- ep053 Sleepy Snow Globe
def _globe_scene(d, cx, cy, r):
    """tiny snowy cottage (cream walls, pink roof, warm window, red door) + a little pine inside the globe."""
    # snowy ground inside
    gy = cy + r * 0.38
    d.chord([cx - r, cy - r, cx + r, cy + r], 18, 162, fill=(240, 246, 255, 255))
    E(d, cx, gy, r * 0.86, r * 0.16, (250, 252, 255, 255), w=0)
    # pine left
    px, pb = cx - r * 0.46, gy - r * 0.02
    for k, (yy, ww) in enumerate(((0.62, 0.22), (0.44, 0.18), (0.27, 0.13))):
        d.polygon([(px, pb - r * (yy + 0.2)), (px - r * ww, pb - r * (yy - 0.12)), (px + r * ww, pb - r * (yy - 0.12))],
                  fill=(90, 170, 120, 255), outline=OUT, width=5)
        d.polygon([(px, pb - r * (yy + 0.2)), (px - r * ww * 0.5, pb - r * (yy + 0.04)), (px + r * ww * 0.5, pb - r * (yy + 0.04))],
                  fill=(255, 255, 255, 255))
    d.rectangle([px - r * 0.04, pb - r * 0.16, px + r * 0.04, pb], fill=(150, 100, 70, 255), outline=OUT, width=4)
    # cottage
    hx, hb, hw, hh = cx + r * 0.12, gy + r * 0.02, r * 0.52, r * 0.36
    d.rectangle([hx - hw / 2, hb - hh, hx + hw / 2, hb], fill=(255, 240, 220, 255), outline=OUT, width=6)
    d.polygon([(hx - hw * 0.62, hb - hh), (hx, hb - hh - r * 0.30), (hx + hw * 0.62, hb - hh)], fill=(240, 140, 170, 255), outline=OUT, width=6)
    d.polygon([(hx - hw * 0.62, hb - hh), (hx, hb - hh - r * 0.30), (hx + hw * 0.62, hb - hh), (hx + hw * 0.5, hb - hh - r * 0.04), (hx, hb - hh - r * 0.24), (hx - hw * 0.5, hb - hh - r * 0.04)], fill=(255, 255, 255, 255))
    d.rounded_rectangle([hx + hw * 0.06, hb - hh * 0.62, hx + hw * 0.36, hb], 8, fill=(220, 70, 80, 255), outline=OUT, width=5)
    d.rectangle([hx - hw * 0.38, hb - hh * 0.75, hx - hw * 0.08, hb - hh * 0.38], fill=(255, 215, 110, 255), outline=OUT, width=5)
    d.line([hx - hw * 0.23, hb - hh * 0.75, hx - hw * 0.23, hb - hh * 0.38], fill=OUT, width=3)


def snow_globe(eyes="open", m=0, h=150, state="calm", big=0, glow=False):
    """ep053: Mama's soft plastic snow globe on a round wooden base with a little heart.
    state: calm (snow settled in a soft layer at the bottom, a few flakes left), mid (flakes floating down),
    swirl (flakes whirling everywhere + swirl lines), shake (= swirl + motion lines around the globe).
    big = number of BIG snowflakes floating inside (counting game, 0-5). glow = golden sparkles."""
    W, H = 640, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy, r = 320, 330, 245
    if glow:
        for k in range(6, 0, -1):
            E(d, cx, cy, r + k * 14, r + k * 14, (255, 225, 120, 18 + k * 4), w=0)
    # glass
    E(d, cx, cy, r, r, (205, 228, 255, 255), w=9)
    E(d, cx, cy - r * 0.15, r * 0.92, r * 0.8, (220, 238, 255, 255), w=0)
    _globe_scene(d, cx, cy, r)
    rnd = random.Random(53)
    def inside(x, y, rr=0.9):
        return (x - cx) ** 2 + (y - cy) ** 2 < (r * rr) ** 2
    # settled snow layer
    settle = {"calm": 1.0, "mid": 0.5, "swirl": 0.0, "shake": 0.0}[state]
    if settle > 0:
        d.chord([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], 25, 155, fill=(255, 255, 255, 255))
        for k in range(int(14 * settle)):
            x = rnd.uniform(cx - r * 0.7, cx + r * 0.7)
            E(d, x, cy + r * 0.62 + rnd.uniform(-6, 6), rnd.uniform(18, 34), rnd.uniform(9, 14), (255, 255, 255, 255), w=0)
    # small flakes / dots
    n = {"calm": 6, "mid": 34, "swirl": 70, "shake": 70}[state]
    ylo = {"calm": -0.7, "mid": -0.2, "swirl": -0.85, "shake": -0.85}[state]
    k = 0
    while k < n:
        x, y = rnd.uniform(cx - r, cx + r), cy + r * rnd.uniform(ylo, 0.55)
        if not inside(x, y, 0.88):
            continue
        rr = rnd.uniform(5, 10)
        E(d, x, y, rr, rr, (255, 255, 255, 255), ol=(150, 185, 235, 255), w=2)
        k += 1
    if state in ("swirl", "shake"):
        for (a0, a1, rr) in ((200, 300, 0.55), (20, 120, 0.62), (120, 200, 0.35)):
            d.arc([cx - r * rr, cy - r * rr - 30, cx + r * rr, cy + r * rr - 30], a0, a1, fill=(255, 255, 255, 220), width=7)
    for (bx, by) in [(-0.45, -0.25), (0.42, -0.42), (-0.05, -0.62), (0.5, 0.05), (-0.55, 0.15)][:big]:
        _flake(d, cx + r * bx, cy + r * by, r * 0.13, w=6)
    # shine
    d.arc([cx - r * 0.8, cy - r * 0.8, cx + r * 0.4, cy + r * 0.4], 200, 250, fill=(255, 255, 255, 235), width=16)
    E(d, cx + r * 0.45, cy - r * 0.55, 14, 22, (255, 255, 255, 230), w=0)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=OUT, width=9)
    # base
    by0 = cy + r * 0.86
    d.polygon([(cx - r * 0.72, by0), (cx + r * 0.72, by0), (cx + r * 0.92, H - 40), (cx - r * 0.92, H - 40)], fill=(196, 130, 88, 255), outline=OUT, width=8)
    d.rounded_rectangle([cx - r * 0.98, H - 70, cx + r * 0.98, H - 12], 22, fill=(170, 106, 70, 255), outline=OUT, width=8)
    d.polygon(star_pts(cx, by0 + 62, 30), fill=(255, 215, 90, 255), outline=OUT)
    if state == "shake":
        for s in (-1, 1):
            for j in range(3):
                x = cx + s * (r + 30 + j * 26)
                d.arc([x - 40, cy - 90 + j * 10, x + 40, cy + 90 - j * 10], 300 if s > 0 else 120, 60 if s > 0 else 240, fill=(255, 210, 110, 255), width=9)
    if glow:
        for (sx, sy) in ((cx - r - 10, cy - r * 0.6), (cx + r + 6, cy - r * 0.2), (cx + r * 0.3, cy - r - 20), (cx - r * 0.5, cy - r - 10)):
            d.polygon(star_pts(sx, sy, 24, 9), fill=(255, 230, 120, 255), outline=OUT)
    return finish(im, (int(h * W / H), h))


def pup_swirly(eyes="open", m=0, h=400):
    """ep053 funny: Pip in pajamas pretending to BE a snow globe: wiggling, ears flying, little flakes and
    swirl lines all around him."""
    im = puppy(eyes=eyes, m=m, h=1000, costume="pajamas")
    im = im.resize((900, 1000), Image.LANCZOS) if im.size != (900, 1000) else im.copy()
    big = Image.new("RGBA", (1200, 1150), (0, 0, 0, 0))
    big.alpha_composite(im.rotate(8, expand=False, resample=Image.BICUBIC), (150, 150))
    d = ImageDraw.Draw(big)
    for (a0, a1, rr) in ((190, 290, 470), (330, 60, 500), (100, 170, 420)):
        d.arc([600 - rr, 640 - rr, 600 + rr, 640 + rr], a0, a1, fill=(140, 190, 250, 255), width=12)
    for (x, y, rr) in ((120, 200, 34), (1060, 260, 30), (180, 820, 26), (1080, 760, 34), (620, 70, 28)):
        _flake(d, x, y, rr, w=5)
    W, H = big.size
    return finish(big, (int(h * W / H), h))


CHARS.update({
    "globe_calm": dict(fn=snow_globe, kw=dict(state="calm"), h=0.10),
    "globe_mid": dict(fn=snow_globe, kw=dict(state="mid"), h=0.10),
    "globe_swirl": dict(fn=snow_globe, kw=dict(state="swirl"), h=0.10),
    "globe_shake": dict(fn=snow_globe, kw=dict(state="shake"), h=0.10),
    "globe_glow": dict(fn=snow_globe, kw=dict(state="calm", glow=True), h=0.10),
    "pip_swirly": dict(fn=pup_swirly, kw=dict(), h=0.46),
})
for _n in range(1, 6):
    CHARS["globe_big%d" % _n] = dict(fn=snow_globe, kw=dict(state="mid", big=_n), h=0.10)


# ---------------------------------------------------------------- ep054 Snowy Post Office
ENV_COLS = {"red": (240, 96, 104), "yellow": (255, 214, 90), "purple": (180, 140, 230), "blue": (110, 170, 245),
            "green": (120, 200, 130), "gold": (255, 200, 80)}


def _envelope(d, cx, cy, w, col, face=True, seal="heart", eyes="open"):
    """cute envelope: coloured body, lighter flap with a seal (heart / paw / star) and a tiny smile."""
    c = ENV_COLS[col]
    lt = tuple(min(255, int(v * 0.55 + 255 * 0.45)) for v in c)
    h = w * 0.66
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    lw = max(3, int(w * 0.03))
    d.rounded_rectangle([x0, y0, x1, y1], int(w * 0.06), fill=c + (255,), outline=OUT, width=lw)
    d.line([(x0 + lw, y1 - lw), (cx, cy + h * 0.08), (x1 - lw, y1 - lw)], fill=OUT, width=max(2, lw - 2))
    d.polygon([(x0 + lw, y0 + lw), (x1 - lw, y0 + lw), (cx, cy + h * 0.12)], fill=lt + (255,), outline=OUT)
    d.line([(x0 + lw, y0 + lw), (cx, cy + h * 0.12), (x1 - lw, y0 + lw)], fill=OUT, width=lw)
    sx, sy, sr = cx, cy + h * 0.1, w * 0.1
    if seal == "heart":
        d.polygon(_heart_pts(sx, sy, sr), fill=(255, 120, 150, 255), outline=OUT)
    elif seal == "paw":
        E(d, sx, sy, sr * 1.05, sr * 1.05, (240, 90, 100, 255), w=max(2, lw - 2))
        E(d, sx, sy + sr * 0.25, sr * 0.42, sr * 0.34, (255, 255, 255, 255), w=0)
        for dx, dy in ((-0.45, -0.3), (-0.15, -0.55), (0.15, -0.55), (0.45, -0.3)):
            E(d, sx + sr * dx, sy + sr * dy, sr * 0.15, sr * 0.17, (255, 255, 255, 255), w=0)
    else:
        d.polygon(star_pts(sx, sy, sr * 1.1), fill=(255, 225, 100, 255), outline=OUT)
    if face:
        ey = cy + h * 0.30
        for s in (-1, 1):
            if eyes == "closed":
                d.arc([cx + s * w * 0.2 - w * 0.03, ey - w * 0.03, cx + s * w * 0.2 + w * 0.03, ey + w * 0.02], 200, 340, fill=OUT, width=lw)
            else:
                E(d, cx + s * w * 0.2, ey, w * 0.025, w * 0.03, (45, 32, 40, 255), w=0)
        d.arc([cx - w * 0.06, ey - w * 0.02, cx + w * 0.06, ey + w * 0.06], 20, 160, fill=OUT, width=max(2, lw - 1))
        E(d, cx - w * 0.3, ey + w * 0.03, w * 0.04, w * 0.025, (255, 140, 160, 150), w=0)
        E(d, cx + w * 0.3, ey + w * 0.03, w * 0.04, w * 0.025, (255, 140, 160, 150), w=0)


def envelope(eyes="open", m=0, h=150, col="red", glow=False):
    """ep054: smiley winter-card envelope (red/yellow/purple/blue/green; gold = Pip's surprise letter with a
    paw-print seal). glow adds a soft golden halo + sparkles (bigger canvas so the halo fades out)."""
    W, H = (980, 780) if glow else (700, 520)
    ox, oy = (W - 700) // 2, (H - 520) // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if glow:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle([ox + 70, oy + 70, ox + 630, oy + 460], 140, fill=(255, 220, 110, 170))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(45)))
    d = ImageDraw.Draw(im)
    _envelope(d, ox + 350, oy + 265, 500, col, seal="paw" if col == "gold" else "heart", eyes=eyes)
    if glow:
        for (sx, sy) in ((70, 80), (640, 120), (620, 450), (90, 440), (350, 30)):
            d.polygon(star_pts(ox + sx, oy + sy, 30, 11), fill=(255, 230, 120, 255), outline=OUT)
    return finish(im, (int(h * W / H), h))


def _mailbag(d, cx, top, w, cols=("red", "yellow", "purple", "blue", "green"), strap=True):
    """blue canvas satchel; envelopes peek out of the top."""
    h = w * 0.78
    n = len(cols)
    for i, c in enumerate(cols):
        x = cx - w * 0.3 + (w * 0.6) * (i / max(1, n - 1)) if n > 1 else cx
        _envelope(d, x, top + h * 0.05 - (i % 2) * w * 0.06, w * 0.34, c, face=False)
    if strap:
        d.arc([cx - w * 0.45, top - w * 0.55, cx + w * 0.45, top + w * 0.35], 190, 350, fill=(70, 120, 200, 255), width=int(w * 0.07))
    d.rounded_rectangle([cx - w / 2, top + h * 0.12, cx + w / 2, top + h], int(w * 0.12), fill=(100, 150, 230, 255), outline=OUT, width=int(w * 0.025))
    # flap
    d.rounded_rectangle([cx - w / 2, top + h * 0.12, cx + w / 2, top + h * 0.5], int(w * 0.12), fill=(80, 130, 215, 255), outline=OUT, width=int(w * 0.025))
    _envelope(d, cx, top + h * 0.62, w * 0.26, "yellow", face=False, seal="star")
    E(d, cx, top + h * 0.48, w * 0.04, w * 0.04, (255, 215, 90, 255), w=4)


def mailbag(eyes="open", m=0, h=150, empty=False):
    W, H = 640, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _mailbag(d, 320, 170, 520, cols=() if empty else ("red", "yellow", "purple", "blue", "green"), strap=False)
    return finish(im, (int(h * W / H), h))


def sled_mail(eyes="open", m=0, h=150):
    """Pip's red sled carrying the full mailbag (side view, rope to the right)."""
    W, H = 900, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _mailbag(d, 420, 150, 420, strap=False)
    s = sled(h=420)
    im.alpha_composite(s, (0, H - 420))
    return finish(im, (int(h * W / H), h))


def _post_cap(d, cx, top, w, down=False):
    """blue postal cap with a peak and a yellow envelope badge."""
    if down:
        # cap slid over the eyes: crown lower, peak tipped down over the face
        d.chord([cx - w * 0.5, top - w * 0.05, cx + w * 0.5, top + w * 0.75], 180, 360, fill=(80, 130, 215, 255), outline=OUT, width=9)
        d.rounded_rectangle([cx - w * 0.52, top + w * 0.30, cx + w * 0.52, top + w * 0.44], 22, fill=(60, 100, 180, 255), outline=OUT, width=9)
        d.chord([cx - w * 0.42, top + w * 0.34, cx + w * 0.42, top + w * 0.62], 0, 180, fill=(50, 70, 120, 255), outline=OUT, width=8)
        _envelope(d, cx, top + w * 0.17, w * 0.24, "yellow", face=False, seal="star")
        return
    d.chord([cx - w * 0.44, top, cx + w * 0.44, top + w * 0.62], 180, 360, fill=(80, 130, 215, 255), outline=OUT, width=9)
    d.rounded_rectangle([cx - w * 0.46, top + w * 0.26, cx + w * 0.46, top + w * 0.38], 22, fill=(60, 100, 180, 255), outline=OUT, width=9)
    d.chord([cx - w * 0.38, top + w * 0.30, cx + w * 0.38, top + w * 0.48], 0, 180, fill=(50, 70, 120, 255), outline=OUT, width=8)
    _envelope(d, cx, top + w * 0.13, w * 0.22, "yellow", face=False, seal="star")


def pup_post(eyes="open", m=0, h=400, down=False, bag=True):
    """ep054: Pip the post puppy: cosy outfit (no knit hat) + blue postal cap with an envelope badge + mailbag
    at his side. down=True: the big cap has slid over his eyes (funny)."""
    base = _puppy_base(eyes=eyes if not down else "closed", m=m, h=1000, costume="cosy")
    # wipe the red knit hat: redraw head top area using a plain puppy head from the non-costume sprite
    plain = _puppy_base(eyes=eyes if not down else "closed", m=m, h=1000, costume=None)
    pw, ph = plain.size
    big = Image.new("RGBA", (1100, 1000), (0, 0, 0, 0))
    big.alpha_composite(base, (100, 0))
    # paste the plain head top (above the brim line y<300) over the knit hat
    top = plain.crop((0, 0, pw, 300))
    clear = Image.new("RGBA", (pw, 300), (0, 0, 0, 0))
    big.paste(clear, (100, 0))
    big.alpha_composite(top, (100, 0))
    d = ImageDraw.Draw(big)
    _post_cap(d, 550, 95 if not down else 150, 470, down=down)
    if bag:
        _mailbag(d, 900, 650, 300, cols=("red", "purple", "blue"), strap=False)
        d.line([(640, 640), (880, 760)], fill=(70, 120, 200, 255), width=22)
    W, H = big.size
    return finish(big, (int(h * W / H), h))


def thank_you_card_pip(eyes="open", m=0, h=150):
    """ep054 twist: open golden card for Pip: crayon Pip with a postal cap, hearts, paw prints, rainbow THANK YOU."""
    W, H = 900, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(5, 0, -1):
        d.rounded_rectangle([60 - k * 14, 40 - k * 12, 840 + k * 14, 600 + k * 12], 50, fill=(255, 225, 120, 18 + k * 5))
    d.rounded_rectangle([60, 40, 450, 600], 24, fill=(255, 246, 225, 255), outline=OUT, width=8)
    d.rounded_rectangle([450, 40, 840, 600], 24, fill=(255, 250, 235, 255), outline=OUT, width=8)
    # crayon Pip face left
    cx, cy = 255, 330
    E(d, cx - 95, cy + 10, 45, 85, (180, 120, 80, 255), w=5)
    E(d, cx + 95, cy + 10, 45, 85, (180, 120, 80, 255), w=5)
    E(d, cx, cy, 110, 100, (240, 190, 120, 255), w=6)
    E(d, cx, cy + 35, 55, 40, (255, 245, 225, 255), w=4)
    E(d, cx, cy + 18, 16, 11, (70, 45, 50, 255), w=0)
    E(d, cx - 40, cy - 15, 11, 14, (45, 32, 40, 255), w=0)
    E(d, cx + 40, cy - 15, 11, 14, (45, 32, 40, 255), w=0)
    d.arc([cx - 22, cy + 22, cx + 22, cy + 52], 20, 160, fill=OUT, width=5)
    _post_cap(d, cx, cy - 190, 240)
    for (x, y) in ((120, 120), (390, 110), (110, 530), (400, 540)):
        d.polygon(_heart_pts(x, y, 26), fill=(255, 120, 150, 255), outline=OUT)
    _crayon_text(d, 490, 110, "THANK", 92, [(240, 96, 104), (255, 160, 70), (240, 190, 60), (110, 190, 110), (100, 150, 240)])
    _crayon_text(d, 540, 230, "YOU", 96, [(150, 110, 220), (240, 96, 104), (100, 150, 240)])
    _crayon_text(d, 560, 360, "PIP!", 96, [(255, 160, 70), (110, 190, 110), (240, 96, 104), (100, 150, 240)])
    for k, (x, y) in enumerate(((520, 520), (600, 490), (680, 525), (760, 495))):
        E(d, x, y, 16, 14, (180, 120, 80, 255), w=0)
        for dx, dy in ((-14, -18), (-4, -24), (8, -24), (17, -17)):
            E(d, x + dx, y + dy, 5, 6, (180, 120, 80, 255), w=0)
    return finish(im, (int(h * W / H), h))


def _village_house(d, cx, base, w, wall, roof, door, L):
    hh = w * 0.62
    x0, x1 = cx - w / 2, cx + w / 2
    d.rectangle([x0, base - hh, x1, base], fill=wall, outline=OUT, width=5)
    d.polygon([(x0 - w * 0.1, base - hh), (cx, base - hh - w * 0.5), (x1 + w * 0.1, base - hh)], fill=roof, outline=OUT, width=5)
    # snow on the roof
    d.polygon([(x0 - w * 0.1, base - hh), (cx, base - hh - w * 0.5), (x1 + w * 0.1, base - hh), (x1, base - hh + w * 0.06),
               (x1 - w * 0.12, base - hh + w * 0.02), (cx + w * 0.1, base - hh - w * 0.36), (cx, base - hh - w * 0.40),
               (cx - w * 0.2, base - hh - w * 0.22), (x0 + w * 0.06, base - hh + w * 0.05), (x0 - w * 0.06, base - hh + w * 0.02)],
              fill=(255, 255, 255), outline=OUT)
    d.rounded_rectangle([cx + w * 0.05, base - hh * 0.62, cx + w * 0.32, base], 14, fill=door, outline=OUT, width=5)
    E(d, cx + w * 0.27, base - hh * 0.3, w * 0.018, w * 0.018, (255, 215, 90), w=2)
    d.rounded_rectangle([cx - w * 0.36, base - hh * 0.72, cx - w * 0.06, base - hh * 0.36], 10, fill=(255, 225, 140), outline=OUT, width=5)
    d.line([(cx - w * 0.21, base - hh * 0.72), (cx - w * 0.21, base - hh * 0.36)], fill=OUT, width=4)
    d.line([(cx - w * 0.36, base - hh * 0.54), (cx - w * 0.06, base - hh * 0.54)], fill=OUT, width=4)
    # snow on window ledge
    E(d, cx - w * 0.21, base - hh * 0.36, w * 0.17, w * 0.025, (255, 255, 255), w=3)


def _village_mailbox(d, x, base, s, col):
    d.rectangle([x - s * 0.06, base - s * 0.7, x + s * 0.06, base], fill=(150, 100, 70), outline=OUT, width=4)
    d.rounded_rectangle([x - s * 0.36, base - s * 1.05, x + s * 0.36, base - s * 0.66], int(s * 0.16), fill=col, outline=OUT, width=5)
    d.chord([x - s * 0.36, base - s * 1.22, x + s * 0.36, base - s * 0.88], 180, 360, fill=col, outline=OUT, width=5)
    E(d, x, base - s * 1.08, s * 0.38, s * 0.07, (255, 255, 255), w=3)
    d.rectangle([x - s * 0.2, base - s * 0.92, x + s * 0.2, base - s * 0.86], fill=OUT)
    d.rectangle([x + s * 0.33, base - s * 1.1, x + s * 0.39, base - s * 0.8], fill=(255, 215, 90), outline=OUT, width=2)


VILLAGE_BOX = {}


def _snowy_village(W, H, ground, rnd):
    """ep054: Honey's snowy village lane on a bright winter morning: soft blue sky, far snowy hills and pines,
    three little friends' cottages along the back - Mimi's cream cottage with a red roof + RED mailbox,
    Lulu's lavender cottage + PURPLE mailbox, Dotty's butter-yellow cottage + YELLOW mailbox - each with a
    snowy path; front kept clear for friends and the sled. VILLAGE_BOX[(L)] = mailbox (x, top-y) per colour."""
    L = W > H
    im = grad(W, H, (165, 205, 250), (236, 242, 255))
    d = ImageDraw.Draw(im)
    E(d, W * (0.86 if L else 0.82), H * (0.12 if L else 0.10), H * (0.06 if L else 0.035), H * (0.06 if L else 0.035), (255, 240, 180), ol=None, w=0)
    for (x, y, s) in ((0.12, 0.10, 1.2), (0.48, 0.07, 1.5), (0.72, 0.16, 1.0)):
        cloud(d, W * x, H * y * (1 if L else 0.9), s * (H / 1080 if L else W / 1500), (255, 252, 250))
    hb = 0.50 if L else 0.44
    hills(d, W, H, hb, 0.05, (225, 234, 252), 1.3)
    hills(d, W, H, hb + 0.06, 0.04, (240, 245, 255), 2.1)
    for k in range(9 if L else 6):
        px = W * (0.05 + k / (9 if L else 6))
        b = H * (hb + 0.06 + 0.015 * (k % 2))
        s = H * (0.07 if L else 0.045)
        d.polygon([(px - s * 0.4, b), (px + s * 0.4, b), (px, b - s)], fill=(100, 165, 135), outline=OUT)
        d.polygon([(px - s * 0.17, b - s * 0.58), (px + s * 0.17, b - s * 0.58), (px, b - s)], fill=(255, 255, 255))
    base = H * (0.62 if L else 0.555)
    w = W * (0.19 if L else 0.29)
    houses = (("red", 0.17, (255, 240, 215), (232, 100, 100), (240, 96, 104)),
              ("purple", 0.5, (215, 200, 245), (160, 120, 210), (180, 140, 230)),
              ("yellow", 0.83, (255, 236, 160), (240, 160, 90), (255, 200, 70)))
    # snow ground
    d.rectangle([0, base - H * 0.01, W, H], fill=(246, 249, 255))
    d.line([(0, base - H * 0.01), (W, base - H * 0.01)], fill=(205, 220, 245), width=4)
    for col, fx, wall, roof, door in houses:
        cx = W * fx
        _village_house(d, cx, base, w, wall, roof, door, L)
        # path
        dx = cx + w * 0.185
        d.polygon([(dx - w * 0.12, base), (dx + w * 0.12, base), (dx + w * 0.3, H * ground), (dx - w * 0.3, H * ground)], fill=(225, 233, 250))
        mx = cx - w * 0.42
        mb = base + H * (0.10 if L else 0.06)
        s = H * (0.13 if L else 0.08)
        _village_mailbox(d, mx, mb, s, ENV_COLS[col])
        VILLAGE_BOX[(col, L)] = (mx / W, (mb - s * 1.22) / H)
    # front snow sparkles + shadows
    for k in range(40):
        x, y = rnd.uniform(0, W), rnd.uniform(base + H * 0.05, H)
        r = rnd.uniform(2, 4)
        d.line([x - r * 2, y, x + r * 2, y], fill=(190, 210, 245), width=2)
        d.line([x, y - r * 2, x, y + r * 2], fill=(190, 210, 245), width=2)
    for (x, y, rx) in ((0.3, 0.93, 0.12), (0.72, 0.96, 0.16)):
        E(d, W * x, H * y * (1 if L else 0.82), W * rx, H * 0.018, (228, 236, 252), ol=None, w=0)
    return im


_background_base14 = background


def background(kind, W, H):
    if kind == "snowy_village":
        return _snowy_village(W, H, 0.86 if W > H else 0.74, random.Random(54)), None, []
    return _background_base14(kind, W, H)


CHARS.update({
    "mailbag": dict(fn=mailbag, kw=dict(), h=0.10),
    "mailbag_empty": dict(fn=mailbag, kw=dict(empty=True), h=0.10),
    "sled_mail": dict(fn=sled_mail, kw=dict(), h=0.12),
    "pip_post": dict(fn=pup_post, kw=dict(), h=0.42),
    "pip_post_capdown": dict(fn=pup_post, kw=dict(down=True), h=0.42),
    "card_pip": dict(fn=thank_you_card_pip, kw=dict(), h=0.10),
    "env_gold_glow": dict(fn=envelope, kw=dict(col="gold", glow=True), h=0.15),
})
for _c in ENV_COLS:
    CHARS["env_" + _c] = dict(fn=envelope, kw=dict(col=_c), h=0.10)


# ---------------------------------------------------------------- ep055: Pip Puppy's Hot Cocoa Song
MUG_COLS = {"red": ((240, 110, 110), (200, 80, 85)), "yellow": ((255, 214, 90), (225, 170, 50)),
            "blue": ((120, 175, 245), (80, 135, 215)), "green": ((130, 205, 140), (90, 165, 105)),
            "pink": ((255, 160, 195), (225, 120, 160))}


def _marsh(d, cx, cy, r, face=True, tilt=0):
    """one soft white marshmallow (rounded square, pink shadow), optional tiny smile."""
    d.rounded_rectangle([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], int(r * 0.45), fill=(255, 255, 255, 255), outline=OUT, width=max(3, int(r * 0.12)))
    d.rounded_rectangle([cx - r * 0.8, cy + r * 0.25, cx + r * 0.8, cy + r * 0.62], int(r * 0.3), fill=(255, 228, 236, 255))
    if face:
        E(d, cx - r * 0.32, cy - r * 0.12, r * 0.09, r * 0.11, OUT, w=0)
        E(d, cx + r * 0.32, cy - r * 0.12, r * 0.09, r * 0.11, OUT, w=0)
        d.arc([cx - r * 0.2, cy - r * 0.08, cx + r * 0.2, cy + r * 0.22], 20, 160, fill=OUT, width=max(2, int(r * 0.08)))


def cafe_mug(eyes="open", m=0, h=150, col="red", n=0, steam="small"):
    """ep055: Cocoa Cafe mug (red/yellow/blue/green/pink) with a smiley face, warm cocoa and 0-5 marshmallows
    on top. steam: 'big' = too hot, wait and blow; 'small' = just warm; 'none'."""
    W, H = 460, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, dk = MUG_COLS[col]
    if steam != "none":
        big = steam == "big"
        xs = (150, 230, 310) if big else (190, 270)
        for x in xs:
            top = 10 if big else 70
            d.arc([x - 32, top, x + 32, top + 90], 100, 260, fill=(255, 255, 255, 210), width=12 if big else 9)
            d.arc([x - 32, top + 75, x + 32, top + 165], 280, 80, fill=(255, 255, 255, 210), width=12 if big else 9)
    d.arc([300, 280, 450, 450], 270, 90, fill=OUT, width=40)
    d.arc([306, 286, 444, 444], 270, 90, fill=c, width=26)
    d.rounded_rectangle([60, 230, 340, 540], 56, fill=c, outline=OUT, width=9)
    d.rounded_rectangle([80, 470, 320, 520], 24, fill=dk)
    E(d, 200, 243, 136, 30, (150, 95, 70, 255), w=7)
    E(d, 200, 238, 100, 14, (175, 120, 90, 255), w=0)
    pos = [(200, 222), (150, 228), (250, 228), (115, 238), (285, 238)]
    for k in range(n):
        x, y = pos[k] if n != 2 else ((165, 226), (235, 226))[k]
        _marsh(d, x, y, 26, face=False)
    # face on the mug
    if eyes == "closed":
        d.arc([140, 340, 176, 368], 200, 340, fill=OUT, width=7); d.arc([224, 340, 260, 368], 200, 340, fill=OUT, width=7)
    else:
        E(d, 158, 355, 13, 16, OUT, w=0); E(d, 242, 355, 13, 16, OUT, w=0)
        E(d, 162, 349, 5, 5, (255, 255, 255, 255), w=0); E(d, 246, 349, 5, 5, (255, 255, 255, 255), w=0)
    d.arc([178, 368, 222, 404], 20, 160, fill=OUT, width=7)
    E(d, 125, 388, 18, 11, (255, 150, 170, 170), w=0); E(d, 275, 388, 18, 11, (255, 150, 170, 170), w=0)
    return finish(im, (int(h * W / H), h))


def marshmallow(eyes="open", m=0, h=150):
    """ep055: one big smiley marshmallow (counting prop)."""
    W, H = 300, 260
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _marsh(d, 150, 135, 120)
    return finish(im, (int(h * W / H), h))


def marsh_jar(eyes="open", m=0, h=150, n=7):
    """ep055: a plain glass jar of marshmallows with a red-checked cloth lid (no label)."""
    W, H = 420, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 120, 360, 500], 60, fill=(225, 240, 250, 200), outline=OUT, width=9)
    spots = [(130, 440), (210, 445), (290, 440), (165, 375), (250, 378), (125, 310), (210, 305), (295, 312), (170, 245), (255, 248)]
    for (x, y) in spots[:n]:
        _marsh(d, x, y, 34, face=False)
    d.line([(95, 170), (95, 440)], fill=(255, 255, 255, 220), width=14)
    d.rounded_rectangle([40, 70, 380, 140], 24, fill=(240, 110, 110, 255), outline=OUT, width=8)
    for k in range(6):
        d.rectangle([52 + k * 56, 78, 80 + k * 56, 132], fill=(255, 255, 255, 255))
    d.line([(60, 140), (360, 140)], fill=OUT, width=6)
    return finish(im, (int(h * W / H), h))


def cocoa_pot(eyes="open", m=0, h=150):
    """ep055: Mama's little cocoa pot (grown-ups only) with a long handle and soft steam."""
    W, H = 640, 460
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x in (170, 250, 330):
        d.arc([x - 30, 10, x + 30, 95], 100, 260, fill=(255, 255, 255, 210), width=11)
        d.arc([x - 30, 80, x + 30, 165], 280, 80, fill=(255, 255, 255, 210), width=11)
    d.rounded_rectangle([420, 250, 630, 300], 22, fill=(150, 100, 70, 255), outline=OUT, width=8)
    d.rounded_rectangle([70, 200, 440, 440], 50, fill=(200, 210, 225, 255), outline=OUT, width=9)
    E(d, 255, 205, 190, 30, (150, 95, 70, 255), w=8)
    d.line([(110, 260), (110, 400)], fill=(245, 248, 255, 255), width=14)
    d.polygon(_heart_pts(255, 330, 34), fill=(255, 140, 160, 255), outline=OUT)
    return finish(im, (int(h * W / H), h))


def _cafe_hat(d, cx, top, w):
    """white folded paper cafe hat with a red stripe and a little brown mug badge."""
    d.polygon([(cx - w * 0.5, top + w * 0.36), (cx - w * 0.36, top), (cx + w * 0.36, top), (cx + w * 0.5, top + w * 0.36)],
              fill=(255, 255, 255, 255), outline=OUT, width=9)
    d.rectangle([cx - w * 0.47, top + w * 0.2, cx + w * 0.47, top + w * 0.28], fill=(240, 110, 110, 255))
    d.line([(cx - w * 0.5, top + w * 0.36), (cx + w * 0.5, top + w * 0.36)], fill=OUT, width=9)
    d.rounded_rectangle([cx - w * 0.07, top + w * 0.05, cx + w * 0.07, top + w * 0.17], 8, fill=(170, 110, 80, 255), outline=OUT, width=4)
    d.arc([cx + w * 0.04, top + w * 0.07, cx + w * 0.11, top + w * 0.15], 270, 90, fill=OUT, width=4)


def _cafe_apron(d):
    """striped cafe apron on the 900x1000 puppy body (between the paws)."""
    d.line([(395, 650), (380, 700)], fill=(240, 110, 110, 255), width=14)
    d.line([(505, 650), (520, 700)], fill=(240, 110, 110, 255), width=14)
    d.rounded_rectangle([362, 690, 538, 940], 40, fill=(255, 250, 245, 255), outline=OUT, width=8)
    for k in range(4):
        x = 392 + k * 39
        d.line([(x, 700), (x, 930)], fill=(255, 200, 205, 255), width=12)
    d.rounded_rectangle([400, 820, 500, 890], 16, fill=(240, 110, 110, 255), outline=OUT, width=6)
    d.polygon(_heart_pts(450, 848, 16), fill=(255, 255, 255, 255))


def pup_cafe(eyes="open", m=0, h=400, tache=False, stir=False):
    """ep055: Pip the cocoa-cafe puppy: paper cafe hat + striped apron. tache=True: a cocoa moustache (funny);
    stir=True: holding a wooden spoon up with stir-swirl lines (song action)."""
    base = _puppy_base(eyes=eyes, m=m, h=1000, costume=None)
    W, H = 1000, 1150
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.alpha_composite(base, (50, 150))
    d = ImageDraw.Draw(im)
    def X(x): return x + 50
    def Y(y): return y + 150
    # apron (shifted)
    sub = Image.new("RGBA", (900, 1000), (0, 0, 0, 0))
    _cafe_apron(ImageDraw.Draw(sub))
    im.alpha_composite(sub, (50, 150))
    d = ImageDraw.Draw(im)
    _cafe_hat(d, X(450), Y(72), 330)
    if tache:
        col = (125, 75, 55, 255)
        E(d, X(398), Y(514), 66, 30, col, w=6)
        E(d, X(502), Y(514), 66, 30, col, w=6)
        E(d, X(342), Y(500), 20, 17, col, w=4)
        E(d, X(558), Y(500), 20, 17, col, w=4)
        E(d, X(450), Y(470), 26, 18, (70, 45, 50, 255), w=0)   # nose on top
        E(d, X(442), Y(465), 8, 5, (255, 255, 255, 255), w=0)
        E(d, X(430), Y(545), 8, 12, col, w=0)                 # one little drip
        for (x, y, r) in ((300, 440, 10), (600, 430, 9)):
            d.line([X(x) - r * 2, Y(y), X(x) + r * 2, Y(y)], fill=(255, 220, 90, 255), width=5)
            d.line([X(x), Y(y) - r * 2, X(x), Y(y) + r * 2], fill=(255, 220, 90, 255), width=5)
    if stir:
        d.line([(X(640), Y(860)), (X(780), Y(560))], fill=(205, 150, 95, 255), width=22)
        E(d, X(795), Y(525), 34, 50, (215, 160, 105, 255), w=7)
        for k, r in enumerate((70, 110)):
            d.arc([X(795) - r, Y(525) - r * 0.6, X(795) + r, Y(525) + r * 0.6], 200, 340 + k * 10, fill=(255, 200, 90, 255), width=8)
    return finish(im, (int(h * W / H), h))


def _cocoa_cafe(W, H, ground, rnd):
    """ep055: Pip's pretend Cocoa Cafe in Honey's kitchen on a snowy afternoon: mint/cream striped wall,
    big window onto the snowy garden under a red-and-white scalloped awning, paper-snowflake garland, a little
    chalkboard menu (mug + five marshmallow dots, landscape only), mug shelf right (landscape), wooden floor
    and a low cafe table with a red-checked cloth front-centre: props stand ON it at y=0.74 landscape
    (x 0.36-0.64) / y=0.64 vertical. Friends beside it (landscape x<=0.2 / >=0.72; vertical 0.17/0.83 scale 0.62)."""
    L = W > H
    im = grad(W, H, (215, 245, 232), (240, 250, 240))
    d = ImageDraw.Draw(im)
    sw = int(W * (0.04 if L else 0.07))
    for k in range(0, W, sw * 2):
        d.rectangle([k, 0, k + sw, H * ground], fill=(250, 248, 236))
    wy = H * (ground - (0.15 if L else 0.10))
    d.rectangle([0, wy, W, H * ground], fill=(250, 200, 185))
    d.rectangle([0, wy - 8, W, wy + 6], fill=(255, 250, 244), outline=OUT, width=3)
    # window with snowy garden
    wx0, wx1 = W * (0.32 if L else 0.16), W * (0.68 if L else 0.84)
    wy0, wy1 = H * (0.18 if L else 0.17), H * (0.52 if L else 0.40)
    d.rounded_rectangle([wx0 - 16, wy0 - 16, wx1 + 16, wy1 + 16], 20, fill=(255, 250, 240), outline=OUT, width=6)
    sw2, sh = int(wx1 - wx0), int(wy1 - wy0)
    sky = grad(sw2, sh, (170, 195, 245), (240, 225, 245))
    sd = ImageDraw.Draw(sky)
    hills(sd, sw2, sh, 0.68, 0.08, (246, 248, 255), 5)
    sd.rectangle([0, sh * 0.80, sw2, sh], fill=(250, 252, 255))
    # a little snowman outside + pines
    for (px, s) in ((0.15, 0.30), (0.88, 0.26)):
        bx, base = sw2 * px, sh * 0.80
        for j in range(3):
            yy = base - sh * s * (0.25 + j * 0.28)
            ww = sh * s * (0.36 - j * 0.09)
            sd.polygon([(bx - ww, yy + sh * s * 0.18), (bx + ww, yy + sh * s * 0.18), (bx, yy - sh * s * 0.2)], fill=(110, 170, 140))
            sd.polygon([(bx - ww * 0.6, yy - sh * s * 0.02), (bx + ww * 0.6, yy - sh * s * 0.02), (bx, yy - sh * s * 0.2)], fill=(255, 255, 255))
    smx, smb = sw2 * 0.62, sh * 0.86
    for (r, dy) in ((sh * 0.12, 0), (sh * 0.085, sh * 0.17), (sh * 0.06, sh * 0.30)):
        sd.ellipse([smx - r, smb - dy - r * 2, smx + r, smb - dy], fill=(255, 255, 255), outline=(150, 170, 210), width=3)
    sd.polygon([(smx, smb - sh * 0.37), (smx + sh * 0.07, smb - sh * 0.355), (smx, smb - sh * 0.34)], fill=(255, 150, 60))
    sd.rectangle([smx - sh * 0.07, smb - sh * 0.48, smx + sh * 0.07, smb - sh * 0.44], fill=(240, 110, 110))
    for i in range(int(45 * sw2 * sh / (690 * 370))):
        x, y = rnd.uniform(0, sw2), rnd.uniform(0, sh * 0.9)
        r = rnd.uniform(3, 6)
        sd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    im.alpha_composite(sky, (int(wx0), int(wy0)))
    d = ImageDraw.Draw(im)
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=(255, 250, 240), width=12)
    d.rounded_rectangle([wx0 - 26, wy1 + 4, wx1 + 26, wy1 + 30], 8, fill=(220, 170, 125), outline=OUT, width=4)
    # red/white scalloped awning over the window
    ax0, ax1 = wx0 - W * 0.05, wx1 + W * 0.05
    ay0, ay1 = wy0 - H * (0.10 if L else 0.06), wy0 + H * (0.01 if L else 0.005)
    nst = 9 if L else 7
    stw = (ax1 - ax0) / nst
    for k in range(nst):
        x0 = ax0 + k * stw
        d.polygon([(x0 + stw * 0.15, ay0), (x0 + stw * 0.85, ay0), (x0 + stw, ay1), (x0, ay1)],
                  fill=(240, 110, 110) if k % 2 == 0 else (255, 252, 245))
        d.chord([x0, ay1 - stw * 0.5, x0 + stw, ay1 + stw * 0.5], 0, 180, fill=(240, 110, 110) if k % 2 == 0 else (255, 252, 245), outline=OUT, width=4)
    d.line([(ax0 + stw * 0.15, ay0), (ax1 - stw * 0.15, ay0)], fill=OUT, width=5)
    d.line([(ax0 + stw * 0.15, ay0), (ax0, ay1)], fill=OUT, width=5)
    d.line([(ax1 - stw * 0.15, ay0), (ax1, ay1)], fill=OUT, width=5)
    # paper snowflake garland across the top
    gy = H * (0.04 if L else 0.05)
    pts = [(x, gy + math.sin(x / W * math.pi) * H * 0.025) for x in range(0, W + 1, 20)]
    d.line(pts, fill=(150, 110, 90), width=4)
    nf = 9 if L else 5
    for k in range(nf):
        fx = W * (k + 0.5) / nf
        fy = gy + math.sin(fx / W * math.pi) * H * 0.025 + H * 0.02
        _flake(d, fx, fy, H * (0.018 if L else 0.012), ol=(120, 170, 230, 255), w=5)
    if L:
        # chalkboard menu (left): a mug drawing and five marshmallow dots
        cx0, cy0, cx1, cy1 = W * 0.05, H * 0.20, W * 0.21, H * 0.50
        d.rounded_rectangle([cx0, cy0, cx1, cy1], 12, fill=(70, 95, 85), outline=(180, 130, 90), width=12)
        mx, my = (cx0 + cx1) / 2 - W * 0.01, cy0 + (cy1 - cy0) * 0.45
        d.rounded_rectangle([mx - W * 0.035, my - H * 0.05, mx + W * 0.035, my + H * 0.06], 18, outline=(255, 255, 255), width=5)
        d.arc([mx + W * 0.02, my - H * 0.02, mx + W * 0.06, my + H * 0.04], 270, 90, fill=(255, 255, 255), width=5)
        for j in range(2):
            d.arc([mx - W * 0.02 + j * W * 0.03, my - H * 0.13, mx + W * 0.0 + j * W * 0.03, my - H * 0.07], 100, 260, fill=(255, 255, 255), width=4)
        for j in range(5):
            dx = cx0 + (cx1 - cx0) * (0.18 + j * 0.16)
            d.rounded_rectangle([dx - 12, cy1 - H * 0.07, dx + 12, cy1 - H * 0.07 + 20], 6, fill=(255, 235, 240))
        # mug shelf (right)
        sx0, sx1, sy = W * 0.78, W * 0.96, H * 0.36
        d.rounded_rectangle([sx0, sy, sx1, sy + 18], 6, fill=(205, 150, 105), outline=OUT, width=4)
        for j, col in enumerate(("blue", "yellow", "pink", "green")):
            mg = cafe_mug(col=col, n=0, steam="none", h=int(H * 0.09))
            im.alpha_composite(mg, (int(sx0 + 10 + j * (sx1 - sx0 - 20) / 4), int(sy - mg.size[1] + 6)))
        d = ImageDraw.Draw(im)
    # floor
    d.rectangle([0, H * ground, W, H], fill=(225, 180, 135))
    for k in range(1, 6):
        yy = H * ground + (H - H * ground) * k / 6
        d.line([(0, yy), (W, yy)], fill=(205, 158, 115), width=3)
    # cafe table with a red-checked cloth (top at y=0.74 landscape / 0.64 vertical)
    ty = H * (0.74 if L else 0.64)
    tx0, tx1 = W * (0.33 if L else 0.18), W * (0.67 if L else 0.82)
    for lgx in (tx0 + 40, tx1 - 40):
        d.rectangle([lgx - 14, ty, lgx + 14, H * (ground + 0.08)], fill=(185, 130, 90), outline=OUT, width=4)
    cl = H * (0.075 if L else 0.05)
    d.rounded_rectangle([tx0, ty - 6, tx1, ty + cl], 10, fill=(255, 250, 245), outline=OUT, width=5)
    cs = (tx1 - tx0) / 16
    for k in range(16):
        if k % 2 == 0:
            d.rectangle([tx0 + k * cs + 3, ty - 2, tx0 + (k + 1) * cs, ty + cl - 3], fill=(245, 140, 140))
    d.rectangle([tx0 + 3, ty + cl * 0.35, tx1 - 3, ty + cl * 0.65], fill=(250, 170, 170))
    for k in range(16):
        d.chord([tx0 + k * cs, ty + cl - cs * 0.4, tx0 + (k + 1) * cs, ty + cl + cs * 0.4], 0, 180,
                fill=(245, 140, 140) if k % 2 == 0 else (255, 250, 245), outline=OUT, width=3)
    return im


_background_base15 = background


def background(kind, W, H):
    if kind == "cocoa_cafe":
        return _cocoa_cafe(W, H, 0.86 if W > H else 0.74, random.Random(55)), None, []
    return _background_base15(kind, W, H)


CHARS.update({
    "marshmallow": dict(fn=marshmallow, kw=dict(), h=0.06),
    "marsh_jar": dict(fn=marsh_jar, kw=dict(), h=0.10),
    "marsh_jar_empty": dict(fn=marsh_jar, kw=dict(n=0), h=0.10),
    "cocoa_pot": dict(fn=cocoa_pot, kw=dict(), h=0.08),
    "pip_cafe": dict(fn=pup_cafe, kw=dict(), h=0.46),
    "pip_cafe_tache": dict(fn=pup_cafe, kw=dict(tache=True), h=0.46),
    "pip_cafe_stir": dict(fn=pup_cafe, kw=dict(stir=True), h=0.46),
})
for _c in MUG_COLS:
    for _n in range(6):
        CHARS["cmug_%s_%d" % (_c, _n)] = dict(fn=cafe_mug, kw=dict(col=_c, n=_n), h=0.10)
    CHARS["cmug_%s_hot" % _c] = dict(fn=cafe_mug, kw=dict(col=_c, n=0, steam="big"), h=0.10)


# ---------------------------------------------------------------- ep056: Pip and Lulu's Twinkle Lights Goodnight
TWINKLE_COLS = [("red", (255, 110, 115)), ("yellow", (255, 214, 80)), ("green", (120, 215, 130)),
                ("blue", (110, 175, 255)), ("pink", (255, 150, 205))]
# the lights go to sleep from the END of the string: pink first, then blue, green, yellow, red last.


def _bulb(d, cx, cy, r, col, lit=True, face=True, eyes="open"):
    """one cute fairy-light bulb hanging from its cap (cy = bulb centre). Off = pale grey-lilac + sleeping eyes."""
    c = col if lit else (196, 192, 214)
    d.rounded_rectangle([cx - r * 0.42, cy - r * 1.55, cx + r * 0.42, cy - r * 0.85], int(r * 0.15), fill=(120, 140, 120, 255), outline=OUT, width=max(3, int(r * 0.1)))
    d.ellipse([cx - r, cy - r * 1.05, cx + r, cy + r * 1.15], fill=c + (255,), outline=OUT, width=max(3, int(r * 0.12)))
    if lit:
        E(d, cx - r * 0.38, cy - r * 0.45, r * 0.18, r * 0.28, (255, 255, 255, 230), w=0)
    if face:
        ew = max(3, int(r * 0.1))
        if lit and eyes != "closed":
            E(d, cx - r * 0.34, cy + r * 0.05, r * 0.12, r * 0.15, OUT, w=0)
            E(d, cx + r * 0.34, cy + r * 0.05, r * 0.12, r * 0.15, OUT, w=0)
            d.arc([cx - r * 0.25, cy + r * 0.1, cx + r * 0.25, cy + r * 0.5], 20, 160, fill=OUT, width=ew)
        else:
            d.arc([cx - r * 0.5, cy - r * 0.05, cx - r * 0.18, cy + r * 0.2], 200, 340, fill=OUT, width=ew)
            d.arc([cx + r * 0.18, cy - r * 0.05, cx + r * 0.5, cy + r * 0.2], 200, 340, fill=OUT, width=ew)
            d.arc([cx - r * 0.13, cy + r * 0.3, cx + r * 0.13, cy + r * 0.48], 20, 160, fill=OUT, width=ew)
        E(d, cx - r * 0.62, cy + r * 0.35, r * 0.15, r * 0.09, (255, 160, 180, 170), w=0)
        E(d, cx + r * 0.62, cy + r * 0.35, r * 0.15, r * 0.09, (255, 160, 180, 170), w=0)


def twinkle_string(eyes="open", m=0, h=150, n=5):
    """ep056: a string of 5 smiley twinkle lights (red, yellow, green, blue, pink) on a gently sagging green
    cord with little end hooks. The first n are lit (soft glow halo); the others are asleep (grey, closed
    eyes). The sprite's BOTTOM edge is ~the lowest bulb; place it across a window top."""
    W, H = 1800, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    xs = [W * (0.1 + 0.2 * k) for k in range(5)]
    def cord_y(x): return 60 + math.sin(math.pi * x / W) * 150
    for k, x in enumerate(xs):
        if k < n:
            col = TWINKLE_COLS[k][1]
            cy = cord_y(x) + 150
            gd.ellipse([x - 150, cy - 150, x + 150, cy + 150], fill=col + (120,))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(38)))
    d = ImageDraw.Draw(im)
    pts = [(x, cord_y(x)) for x in range(0, W + 1, 20)]
    d.line(pts, fill=OUT, width=20)
    d.line(pts, fill=(110, 170, 110, 255), width=10)
    for x0 in (6, W - 6):
        E(d, x0, 60, 16, 16, (230, 210, 170, 255), w=6)
    for k, x in enumerate(xs):
        _bulb(d, x, cord_y(x) + 150, 85, TWINKLE_COLS[k][1], lit=k < n, eyes=eyes)
        if k < n:   # tiny twinkle sparkles
            for (dx, dy) in ((-120, 60), (115, 10)):
                sx, sy = x + dx, cord_y(x) + 150 + dy
                d.line([sx - 16, sy, sx + 16, sy], fill=(255, 250, 220, 255), width=6)
                d.line([sx, sy - 16, sx, sy + 16], fill=(255, 250, 220, 255), width=6)
    return finish(im, (int(h * W / H), h))


def _twinkle_room(W, H, ground, rnd, lit=5, bed=True):
    """ep056: Pip's cosy bedroom on a snowy night (Lulu's sleepover): soft teal wall with tiny moon + paw-print
    wallpaper, a WIDE window onto a snowy night (snowy hill, pines, Honey's cottage far away with a warm window)
    with blue curtains tied back, a twinkle-light string hangs across the window top (prop `tlights<n>`),
    a little bookshelf + plant (landscape), wooden floor with a round rug, and a big bed LEFT (landscape) /
    across the bottom (vertical) whose soft mint quilt with yellow moons is a FOREGROUND layer.
    lit = how many twinkle lights are on (0-5): the room gets dimmer and more moonlit-blue as lights go to sleep."""
    L = W > H
    stars = []
    im = grad(W, H, (120, 190, 196), (160, 214, 210))
    d = ImageDraw.Draw(im)
    for i in range(int(46 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * 0.04, H * (ground - 0.04))
        r = H * 0.009
        if i % 2:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(196, 232, 226))
            d.ellipse([x - r * 0.4, y - r * 1.1, x + r * 1.3, y + r * 0.6], fill=(160, 214, 210) if y > H * 0.5 else (140, 202, 203))
        else:
            for (dx, dy, rr) in ((0, 0.5, 0.55), (-0.7, -0.35, 0.28), (-0.22, -0.8, 0.28), (0.3, -0.8, 0.28), (0.75, -0.35, 0.28)):
                d.ellipse([x + dx * r - rr * r, y + dy * r - rr * r, x + dx * r + rr * r, y + dy * r + rr * r], fill=(186, 226, 220))
    # window
    wx0, wx1 = W * (0.46 if L else 0.08), W * (0.94 if L else 0.92)
    wy0, wy1 = H * (0.17 if L else 0.13), H * (0.56 if L else 0.40)
    sw2, sh = int(wx1 - wx0), int(wy1 - wy0)
    sky = grad(sw2, sh, (34, 44, 112), (112, 100, 180))
    sd = ImageDraw.Draw(sky)
    hills(sd, sw2, sh, 0.72, 0.06, (232, 238, 252), 5)
    sd.rectangle([0, sh * 0.84, sw2, sh], fill=(240, 244, 255))
    # far cottage with a warm window
    hx, hb = sw2 * 0.70, sh * 0.80
    hw = sh * 0.16
    sd.rectangle([hx - hw, hb - hw * 1.1, hx + hw, hb], fill=(236, 196, 170))
    sd.polygon([(hx - hw * 1.3, hb - hw * 1.05), (hx, hb - hw * 2.0), (hx + hw * 1.3, hb - hw * 1.05)], fill=(250, 252, 255))
    sd.rectangle([hx - hw * 0.3, hb - hw * 0.75, hx + hw * 0.3, hb - hw * 0.3], fill=(255, 222, 130))
    for (px, s) in ((0.12, 1.0), (0.30, 0.75), (0.92, 0.85)):
        x, base, hh = sw2 * px, sh * 0.86, sh * 0.42 * s
        for k in range(3):
            t0 = base - hh * k * 0.28
            wk = sh * 0.13 * s * (1 - k * 0.22)
            sd.polygon([(x - wk, t0), (x, t0 - hh * 0.42), (x + wk, t0)], fill=(60, 110, 125))
            sd.polygon([(x - wk * 0.45, t0 - hh * 0.22), (x, t0 - hh * 0.42), (x + wk * 0.45, t0 - hh * 0.22)], fill=(250, 252, 255))
    for i in range(30):
        x, y = rnd.uniform(0, sw2), rnd.uniform(0, sh * 0.8)
        rr = rnd.uniform(2, 4.5)
        sd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255))
    fr = (255, 248, 236)
    d.rounded_rectangle([wx0 - 22, wy0 - 22, wx1 + 22, wy1 + 22], 18, fill=fr, outline=OUT, width=6)
    im.alpha_composite(sky, (int(wx0), int(wy0)))
    d = ImageDraw.Draw(im)
    for f in (1 / 3, 2 / 3):
        d.line([(wx0 + (wx1 - wx0) * f, wy0), (wx0 + (wx1 - wx0) * f, wy1)], fill=fr, width=12)
    d.rounded_rectangle([wx0 - 40, wy1 + 8, wx1 + 40, wy1 + H * (0.035 if L else 0.02)], 8, fill=fr, outline=OUT, width=4)
    for _ in range(16):  # twinkly stars in the window sky
        stars.append((rnd.uniform(wx0 + 20, wx1 - 20), rnd.uniform(wy0 + sh * 0.25, wy0 + sh * 0.55), rnd.uniform(1.6, 3.2), rnd.uniform(0, 6.28)))
    # curtains tied back
    cw = W * (0.05 if L else 0.07)
    for s in (0, 1):
        x0 = wx0 - 30 - cw if s == 0 else wx1 + 30
        d.polygon([(x0, wy0 - 40), (x0 + cw, wy0 - 40), (x0 + cw * (0.7 if s == 0 else 0.3), wy1 * 0.75 + wy0 * 0.25), (x0 + cw, wy1 + 30), (x0, wy1 + 30)],
                  fill=(120, 150, 225), outline=OUT)
        d.ellipse([x0 + cw * 0.2, wy1 * 0.75 + wy0 * 0.25 - 14, x0 + cw * 0.8, wy1 * 0.75 + wy0 * 0.25 + 14], fill=(255, 214, 90), outline=OUT, width=3)
    d.rectangle([wx0 - 60 - cw, wy0 - 52, wx1 + 60 + cw, wy0 - 40], fill=(190, 140, 100), outline=OUT, width=3)
    if L:  # little bookshelf + plant between bed and window
        bx0, bx1, by0 = W * 0.37, W * 0.43, H * (ground - 0.22)
        d.rounded_rectangle([bx0, by0, bx1, H * ground], 8, fill=(205, 150, 105), outline=OUT, width=4)
        for j, yy in enumerate((by0 + H * 0.02, by0 + H * 0.11)):
            for b in range(4):
                bc = ((240, 110, 110), (255, 214, 90), (120, 175, 245), (150, 210, 140))[(b + j) % 4]
                d.rectangle([bx0 + 12 + b * (bx1 - bx0 - 24) / 4, yy, bx0 + 8 + (b + 1) * (bx1 - bx0 - 24) / 4, yy + H * 0.075], fill=bc, outline=OUT, width=2)
        px = (bx0 + bx1) / 2
        d.polygon([(px - 30, by0 - 50), (px + 30, by0 - 50), (px + 22, by0), (px - 22, by0)], fill=(240, 150, 120), outline=OUT)
        for a in (-50, -15, 20, 55):
            ax = px + math.sin(math.radians(a)) * 70
            ay = by0 - 50 - math.cos(math.radians(a)) * 70
            d.ellipse([ax - 22, ay - 34, ax + 22, ay + 34], fill=(110, 190, 120), outline=OUT, width=3)
    # floor + rug
    d.rectangle([0, H * ground, W, H], fill=(196, 148, 112))
    for k in range(1, 6):
        y = H * ground + (H - H * ground) * k / 6
        d.line([0, y, W, y], fill=(176, 130, 98), width=3)
    d.rectangle([0, H * ground - 10, W, H * ground + 6], fill=(246, 238, 226))
    if L:
        d.ellipse([W * 0.50, H * (ground - 0.005), W * 0.97, H * (ground + 0.1)], fill=(255, 226, 150), outline=(240, 200, 120), width=6)
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # bed
    bx = W * (0.19 if L else 0.5)
    if not bed:
        bx = -W * 5  # 'twinkle_floor': same room without the bed (standing scenes in vertical Shorts)
    bw = W * (0.17 if L else 0.44)
    htop = H * (ground - (0.32 if L else 0.2))
    d.rounded_rectangle([bx - bw, htop, bx + bw, H * ground], 50, fill=(150, 170, 230), outline=OUT, width=6)
    d.rounded_rectangle([bx - bw * 0.85, htop + H * 0.03, bx + bw * 0.85, H * ground], 40, fill=(172, 190, 240))
    d.polygon(star_pts(bx, htop + H * (0.07 if L else 0.045), H * (0.03 if L else 0.02)), fill=(255, 220, 90), outline=OUT)
    for s in (-1, 1):
        px = bx + s * bw * 0.45
        py = H * (ground - (0.16 if L else 0.1))
        d.rounded_rectangle([px - bw * 0.36, py - H * 0.04, px + bw * 0.36, py + H * 0.03], 30, fill=(255, 252, 248), outline=OUT, width=5)
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    Q, Q2 = (150, 220, 190, 255), (176, 232, 206, 255)
    qt = H * (ground - 0.10)
    qb = H * (ground + (0.05 if L else 0.04))
    fd.rounded_rectangle([bx - bw - 10, qt, bx + bw + 10, qb], 40, fill=Q, outline=OUT, width=6)
    n = 6
    for k in range(n + 1):
        x = bx - bw + k * 2 * bw / n
        rr = bw / n * 1.05
        fd.ellipse([x - rr, qt - rr * 0.55, x + rr, qt + rr * 0.6], fill=Q)
    fd.rectangle([bx - bw - 4, qt, bx + bw + 4, qt + H * 0.01], fill=Q)
    for k in range(n + 1):
        x = bx - bw + k * 2 * bw / n
        rr = bw / n * 1.05
        fd.arc([x - rr, qt - rr * 0.55, x + rr, qt + rr * 0.6], 190, 350, fill=OUT, width=5)
    fd.rounded_rectangle([bx - bw + 30, qt + H * 0.02, bx + bw - 30, qb - H * 0.02], 30, fill=Q2)
    rr2 = random.Random(56)
    for i in range(12 if L else 9):
        x, y = rr2.uniform(bx - bw + 50, bx + bw - 50), rr2.uniform(qt + H * 0.03, qb - H * 0.03)
        r = H * (0.013 if L else 0.009)
        fd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 222, 100))
        fd.ellipse([x - r * 0.35, y - r * 1.05, x + r * 1.35, y + r * 0.65], fill=Q2)
    # dim the room as the twinkle lights go to sleep (moonlit blue), keeping it cosy, never scary
    dim = (5 - lit) / 5.0
    if dim > 0:
        ov = Image.new("RGBA", (W, H), (40, 50, 120, int(105 * dim)))
        im.alpha_composite(ov)
        tint = Image.new("RGBA", (W, H), (40, 50, 120, 0))
        tint.putalpha(fg.getchannel("A").point(lambda v: int(v * 0.41 * dim)))
        fg.alpha_composite(tint)
        # soft moonbeam through the window
        mb = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(mb).polygon([(wx0, wy1), (wx1, wy1), (wx1 - W * 0.05, H), (wx0 - W * 0.25, H)], fill=(200, 215, 255, int(40 * dim)))
        im.alpha_composite(mb.filter(ImageFilter.GaussianBlur(30)))
    return im, fg, stars


_background_base16 = background


def background(kind, W, H):
    if kind.startswith("twinkle_room") or kind.startswith("twinkle_floor"):
        lit = int(kind[-1]) if kind[-1].isdigit() else 5
        return _twinkle_room(W, H, 0.86 if W > H else 0.74, random.Random(56), lit=lit, bed=kind.startswith("twinkle_room"))
    return _background_base16(kind, W, H)


def storybook(eyes="open", m=0, h=150):
    """ep056: an open picture book: a little sleepy star on the left page, a moon + 3 dots of text on the right."""
    W, H = 900, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 60, 880, 540], 30, fill=(120, 150, 225, 255), outline=OUT, width=9)
    for s in (0, 1):
        x0 = 50 if s == 0 else 455
        d.polygon([(x0, 70), (x0 + 395, 90 if s == 0 else 70), (x0 + 395, 520), (x0, 510 if s == 0 else 520)] if s == 0 else
                  [(x0, 90), (x0 + 395, 70), (x0 + 395, 510), (x0, 520)], fill=(255, 252, 240, 255), outline=OUT)
    d.line([(450, 85), (450, 525)], fill=OUT, width=7)
    d.polygon(star_pts(250, 280, 120), fill=(255, 214, 80, 255), outline=OUT, width=7)
    d.arc([195, 265, 235, 295], 200, 340, fill=OUT, width=7); d.arc([265, 265, 305, 295], 200, 340, fill=OUT, width=7)
    d.arc([230, 305, 270, 335], 20, 160, fill=OUT, width=6)
    E(d, 640, 230, 85, 85, (255, 236, 150, 255), w=7)
    E(d, 675, 205, 70, 70, (255, 252, 240, 255), w=0)
    for k in range(3):
        d.rounded_rectangle([540, 380 + k * 40, 820 - k * 50, 396 + k * 40], 8, fill=(200, 200, 220, 255))
    return finish(im, (int(h * W / H), h))


def pup_static(eyes="open", m=0, h=400):
    """ep056 funny moment: Pip in his mint moon pajamas just after pulling off his snow hat: his fur is all
    fluffy and sticking up (three spiky tufts), with little yellow static sparkles. voice = pip."""
    im = puppy(eyes=eyes, m=m, h=1000, costume="pajamas")
    im = im.resize((900, 1000), Image.LANCZOS) if im.size != (900, 1000) else im.copy()
    W, H = 900, 1000
    big = Image.new("RGBA", (W, H + 120), (0, 0, 0, 0))
    big.alpha_composite(im, (0, 120))
    d = ImageDraw.Draw(big)
    F, F2 = (236, 190, 120, 255), (224, 170, 100, 255)
    tufts = [(330, 330, -25), (450, 300, 0), (570, 330, 25)]
    for (x, y, a) in tufts:
        pts = []
        for k in range(7):
            ang = math.radians(a - 60 + k * 20)
            rr = 150 if k % 2 else 70
            pts.append((x + math.sin(ang) * rr, y + 20 - math.cos(ang) * rr))
        pts = [(x - 70, y + 40)] + pts + [(x + 70, y + 40)]
        d.polygon(pts, fill=F, outline=OUT, width=7)
    d.ellipse([300, 300, 600, 420], fill=F)
    for (x, y) in ((140, 330), (760, 330), (230, 180), (680, 190), (450, 120)):
        d.line([(x - 20, y - 26), (x + 6, y), (x - 8, y + 6), (x + 20, y + 30)], fill=(255, 200, 40, 255), width=10)
    return finish(big, (int(h * W / (H + 120)), h))


CHARS.update({
    "storybook": dict(fn=storybook, kw=dict(), h=0.10),
    "pip_pj_static": dict(fn=pup_static, kw=dict(), h=0.452),
})
for _n in range(6):
    CHARS["tlights%d" % _n] = dict(fn=twinkle_string, kw=dict(n=_n), h=0.133)


# ---------------------------------------------------------------- ep057: Why Is Robin So Puffy?
FENCE_RAIL = {True: 0.50, False: 0.40}   # landscape / vertical: y of the fence's top rail (birds stand ON it, cast y = this)


def _frosty_fence(W, H, ground, rnd):
    """ep057: Honey's side garden on a frosty pink-gold sunrise: low peachy sun left, frosty lilac hills,
    a snowy hedge with red berries along the back left, and a long wooden fence across the back whose
    TOP RAIL (y = art.FENCE_RAIL: 0.50 landscape / 0.40 vertical) is a perch for birds (x 0.45-0.95
    landscape / 0.08-0.92 vertical). Frosty white grass with sparkles; front kept clear for friends."""
    L = W > H
    im = grad(W, H, (175, 190, 245), (255, 214, 196))
    d = ImageDraw.Draw(im)
    sx, sy, sr = W * (0.16 if L else 0.2), H * (0.30 if L else 0.22), min(W, H) * 0.075
    halo = Image.new("RGBA", (W, H), (255, 230, 190, 0))
    ImageDraw.Draw(halo).ellipse([sx - sr * 3, sy - sr * 3, sx + sr * 3, sy + sr * 3], fill=(255, 225, 180, 150))
    im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(45)))
    d = ImageDraw.Draw(im)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 200, 140), outline=(250, 170, 120), width=5)
    for cx, cy, s in ((0.42, 0.10, 0.9), (0.72, 0.06, 1.0), (0.93, 0.17, 0.7)):
        cloud(d, W * cx, H * cy * (1 if L else 0.8), min(W, H) / 1050 * s, (255, 236, 240))
    hills(d, W, H, ground - (0.26 if L else 0.27), 0.05, (215, 200, 240), 5)
    hills(d, W, H, ground - (0.20 if L else 0.22), 0.04, (232, 226, 250), 9)
    rail = FENCE_RAIL[L] * H
    # snowy hedge along the back-left with red berries
    hr = H * (0.06 if L else 0.04)
    hx1 = W * (0.42 if L else 1.05)
    x = -hr
    while x < hx1:
        cy = rail + hr * 0.9
        d.ellipse([x - hr, cy - hr, x + hr, cy + hr], fill=(80, 150, 105), outline=OUT, width=4)
        d.ellipse([x - hr * 0.8, cy - hr * 1.15, x + hr * 0.8, cy - hr * 0.35], fill=(255, 255, 255), outline=(170, 185, 225), width=3)
        for k in range(3):
            bx, by = x + rnd.uniform(-0.6, 0.6) * hr, cy + rnd.uniform(-0.1, 0.6) * hr
            d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=(225, 50, 60), outline=OUT, width=2)
        x += hr * 1.3
    # ground: frosty grass
    d.rectangle([0, H * ground - H * 0.16 * (1 if L else 0.55), W, H], fill=(236, 240, 252))
    gy = H * ground - H * 0.16 * (1 if L else 0.55)
    for k in range(0, W, 14):
        d.line([(k, gy + 4), (k + 5, gy - 10)], fill=(200, 215, 240), width=3)
    # fence: posts + two rails (top rail = perch)
    x0 = W * (0.40 if L else 0.0)
    th = H * (0.022 if L else 0.014)
    wood, wood2 = (196, 140, 98), (176, 120, 82)
    post_w = W * (0.022 if L else 0.035)
    n = 6 if L else 4
    for k in range(n + 1):
        px = x0 + (W - x0) * k / n + (post_w if k == 0 else 0) - (post_w * 0.5 if k == n else 0)
        d.rounded_rectangle([px - post_w / 2, rail - th * 1.8, px + post_w / 2, gy + H * 0.02], 6, fill=wood2, outline=OUT, width=5)
        d.ellipse([px - post_w / 2 - 2, rail - th * 2.4, px + post_w / 2 + 2, rail - th * 1.3], fill=(255, 255, 255), outline=(170, 185, 225), width=2)
    d.rounded_rectangle([x0, rail + th * 2.2, W + 10, rail + th * 3.4], 6, fill=wood2, outline=OUT, width=5)
    d.rounded_rectangle([x0, rail, W + 10, rail + th], 6, fill=wood, outline=OUT, width=5)
    # frost on the rail
    d.rounded_rectangle([x0 - 4, rail - th * 0.45, W + 10, rail + th * 0.3], 8, fill=(255, 255, 255), outline=(170, 185, 225), width=3)
    # sparkles in the frost
    for _ in range(60):
        fx, fy = rnd.uniform(0, W), rnd.uniform(gy + 10, H)
        s = rnd.uniform(4, 9)
        d.line([(fx - s, fy), (fx + s, fy)], fill=(255, 255, 255), width=3)
        d.line([(fx, fy - s), (fx, fy + s)], fill=(255, 255, 255), width=3)
    for _ in range(25):
        fx, fy = rnd.uniform(0, W), rnd.uniform(gy + 10, H)
        d.ellipse([fx - 10, fy - 4, fx + 10, fy + 4], fill=(210, 222, 245))
    return im


_background_base17 = background


def background(kind, W, H):
    if kind == "frosty_fence":
        return _frosty_fence(W, H, 0.86 if W > H else 0.74, random.Random(57)), None, []
    return _background_base17(kind, W, H)


def feather_top(eyes="open", m=0, h=150):
    """ep057: one smooth, sleek robin top feather (brown with an orange-red tip). No voice. Compare with
    `feather_down` (the soft fluffy under-feather)."""
    W, H = 360, 700
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for t in range(21):
        y = 640 - t * 30
        w = 120 * math.sin(min(1, t / 20) * math.pi) ** 0.7 + 8
        pts.append((180 + 30 * math.sin(t / 20 * 2) - w, y))
    pts2 = []
    for t in range(20, -1, -1):
        y = 640 - t * 30
        w = 120 * math.sin(min(1, t / 20) * math.pi) ** 0.7 + 8
        pts2.append((180 + 30 * math.sin(t / 20 * 2) + w, y))
    d.polygon(pts + pts2, fill=(170, 120, 85, 255), outline=OUT, width=8)
    # orange-red tip
    tip = [p for p in pts if p[1] < 260] + [p for p in pts2 if p[1] < 260]
    if len(tip) > 2:
        d.polygon(tip, fill=(245, 115, 70, 255), outline=OUT, width=6)
    spine = [(180 + 30 * math.sin(t / 20 * 2), 690 - t * 33) for t in range(21)]
    d.line(spine, fill=(240, 220, 190, 255), width=10, joint="curve")
    for t in range(3, 18, 2):
        x, y = 180 + 30 * math.sin(t / 20 * 2), 640 - t * 30
        d.line([(x, y), (x - 70, y - 30)], fill=(150, 100, 70, 255), width=5)
        d.line([(x, y), (x + 70, y - 30)], fill=(150, 100, 70, 255), width=5)
    return finish(im, (int(h * W / H), h))


def birdbath(eyes="open", m=0, h=150, frozen=False):
    """ep057: a stone bird bath. frozen=True = the water is a pale blue ice disc with white cracks;
    False = fresh blue water with a sparkle and ripples. No face, no voice."""
    W, H = 600, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    stone, stone2 = (200, 196, 214, 255), (178, 172, 196, 255)
    d.polygon([(220, 600), (380, 600), (340, 260), (260, 260)], fill=stone2, outline=OUT)
    d.line([(220, 600), (260, 260)], fill=OUT, width=8); d.line([(380, 600), (340, 260)], fill=OUT, width=8)
    d.rounded_rectangle([150, 585, 450, 635], 18, fill=stone, outline=OUT, width=8)
    d.ellipse([40, 150, 560, 290], fill=stone, outline=OUT, width=9)
    d.ellipse([70, 160, 530, 250], fill=(225, 240, 255, 255) if frozen else (110, 175, 245, 255), outline=OUT, width=6)
    if frozen:
        for (a, b) in (((300, 205), (230, 180)), ((300, 205), (380, 175)), ((300, 205), (400, 230)), ((300, 205), (200, 228)), ((230, 180), (170, 195))):
            d.line([a, b], fill=(255, 255, 255, 255), width=7)
        d.ellipse([110, 172, 200, 196], fill=(255, 255, 255, 255))
    else:
        d.arc([200, 185, 400, 230], 200, 340, fill=(200, 230, 255, 255), width=6)
        d.arc([240, 195, 360, 222], 200, 340, fill=(200, 230, 255, 255), width=5)
        d.polygon(star_pts(150, 195, 22), fill=(255, 255, 255, 255))
    return finish(im, (int(h * W / H), h))


def pup_fluffy(eyes="open", m=0, h=400):
    """ep057 funny moment: Pip (cosy outfit) tried to 'puff up like Robin' and his fur went POOF: a big
    round fluffy fur halo all around him + little poof puffs. voice = pip."""
    base = puppy(eyes=eyes, m=m, h=1000, costume="cosy")
    bw, bh = base.size
    pad = 130
    big = Image.new("RGBA", (bw + pad * 2, bh + pad), (0, 0, 0, 0))
    a = base.split()[3].point(lambda v: 255 if v > 30 else 0)
    mask = Image.new("L", big.size, 0)
    mask.paste(a, (pad, pad))
    sm = mask.resize((mask.size[0] // 6, mask.size[1] // 6), Image.BILINEAR).point(lambda v: 255 if v > 60 else 0)
    halo = sm.filter(ImageFilter.MaxFilter(15)).resize(mask.size, Image.BILINEAR).filter(ImageFilter.GaussianBlur(4))
    # scalloped fur edge: blobs around the dilated outline
    edge = Image.new("L", big.size, 0)
    ed = ImageDraw.Draw(edge)
    hp = halo.load()
    rnd = random.Random(5)
    for _ in range(900):
        x, y = rnd.randrange(0, big.size[0]), rnd.randrange(0, big.size[1] - 40)
        if hp[x, y] > 128:
            r = rnd.uniform(30, 55)
            ed.ellipse([x - r, y - r, x + r, y + r], fill=255)
    fur = Image.composite(Image.new("RGBA", big.size, (236, 190, 120, 255)), Image.new("RGBA", big.size, (0, 0, 0, 0)), edge)
    ol = edge.resize((edge.size[0] // 2, edge.size[1] // 2), Image.BILINEAR).filter(ImageFilter.MaxFilter(7)).resize(edge.size, Image.BILINEAR)
    outl = Image.composite(Image.new("RGBA", big.size, OUT), Image.new("RGBA", big.size, (0, 0, 0, 0)), ol)
    # keep the feet on the ground: cut halo below the base bottom
    cut = Image.new("L", big.size, 255)
    ImageDraw.Draw(cut).rectangle([0, pad + bh - 60, big.size[0], big.size[1]], fill=0)
    outl.putalpha(Image.fromarray(np.minimum(np.array(outl.split()[3]), np.array(cut))))
    fur.putalpha(Image.fromarray(np.minimum(np.array(fur.split()[3]), np.array(cut))))
    big.alpha_composite(outl)
    big.alpha_composite(fur)
    d = ImageDraw.Draw(big)
    for (x, y) in ((60, 200), (big.size[0] - 70, 230), (40, 520), (big.size[0] - 50, 560)):
        E(d, x, y, 28, 28, (255, 255, 255, 255), ol=(170, 185, 225, 255), w=4)
    big.alpha_composite(base, (pad, pad))
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


CHARS.update({
    "feather_top": dict(fn=feather_top, kw=dict(), h=0.12),
    "birdbath_ice": dict(fn=birdbath, kw=dict(frozen=True), h=0.16),
    "birdbath": dict(fn=birdbath, kw=dict(), h=0.16),
    "pip_fluffy": dict(fn=pup_fluffy, kw=dict(), h=0.50),
})


# ---------------------------------------------------------------- ep058: Pip Puppy and Lulu's Get-Dressed-for-Snow Song
MITT_COLS = {"red": ((232, 72, 80, 255), "heart"), "yellow": ((255, 205, 60, 255), "plain"),
             "blue": ((90, 150, 235, 255), "star"), "green": ((95, 190, 120, 255), "stripes"),
             "pink": ((255, 150, 190, 255), "dots"), "purple": ((165, 120, 220, 255), "flake")}


def _mitten(d, cx, cy, side, s=1.0, col="yellow", face=False):
    """One knitted mitten (front view): rounded hand + thumb on `side`, white ribbed cuff, and the colour's
    pattern (red heart, yellow plain, blue star, green stripes, pink dots, purple snowflake). face=True adds
    a tiny happy face (for prop close-ups)."""
    C, pat = MITT_COLS[col]
    E(d, cx, cy, 62 * s, 70 * s, C)
    E(d, cx + side * 52 * s, cy - 30 * s, 22 * s, 30 * s, C, w=6)
    E(d, cx, cy, 58 * s, 66 * s, C, w=0)
    light = tuple(min(255, v + 60) for v in C[:3]) + (255,)
    if pat == "heart":
        hx, hy = cx, cy - 8 * s
        d.polygon([(hx - 22 * s, hy - 4 * s), (hx, hy + 22 * s), (hx + 22 * s, hy - 4 * s)], fill=(255, 200, 215, 255))
        E(d, hx - 11 * s, hy - 7 * s, 12 * s, 11 * s, (255, 200, 215, 255), w=0)
        E(d, hx + 11 * s, hy - 7 * s, 12 * s, 11 * s, (255, 200, 215, 255), w=0)
    elif pat == "star":
        d.polygon(star_pts(cx, cy - 8 * s, 26 * s), fill=(255, 225, 90, 255))
    elif pat == "stripes":
        for yy in (-36, 0):
            d.rounded_rectangle([cx - 54 * s, cy + (yy - 7) * s, cx + 54 * s, cy + (yy + 7) * s], int(6 * s), fill=(255, 255, 255, 255))
    elif pat == "dots":
        for (x, y) in ((-28, -30), (22, -36), (0, -2), (-30, 22), (28, 18)):
            E(d, cx + x * s, cy + y * s, 9 * s, 9 * s, (255, 255, 255, 255), w=0)
    elif pat == "flake":
        _flake(d, cx, cy - 8 * s, 26 * s, w=max(3, int(6 * s)))
    else:
        E(d, cx - 22 * s, cy - 30 * s, 14 * s, 18 * s, light, w=0)
    if face:
        for k in (-1, 1):
            E(d, cx + k * 20 * s, cy + 22 * s, 6 * s, 8 * s, (45, 32, 40, 255), w=0)
        d.arc([cx - 12 * s, cy + 26 * s, cx + 12 * s, cy + 42 * s], 20, 160, fill=(45, 32, 40, 255), width=max(3, int(4 * s)))
    d.rounded_rectangle([cx - 58 * s, cy + 48 * s, cx + 58 * s, cy + 78 * s], int(12 * s), fill=(255, 255, 255, 255), outline=OUT, width=5)
    for k in range(-2, 3):
        d.line([(cx + k * 20 * s, cy + 52 * s), (cx + k * 20 * s, cy + 74 * s)], fill=(225, 228, 240, 255), width=max(2, int(4 * s)))


def mitt_single(eyes="open", m=0, h=150, col="yellow"):
    W, H = 300, 340
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _mitten(ImageDraw.Draw(im), 150, 170, 1, 1.9, col, face=True)
    return finish(im, (int(h * W / H), h))


def mitt_pair(eyes="open", m=0, h=150, col="yellow", odd=None):
    """Two mittens side by side (thumbs inward). odd = colour of the right one (a 'not a pair' example)."""
    W, H = 560, 340
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _mitten(d, 150, 170, 1, 1.8, col, face=True)
    _mitten(d, 410, 170, -1, 1.8, odd or col, face=True)
    return finish(im, (int(h * W / H), h))


def mitt_basket(eyes="open", m=0, h=150, tipped=False, n=6):
    """A round wicker basket full of colourful mittens. tipped=True: the basket lies on its side and the
    mittens have tumbled out across the floor (the ep058 'flop!' mess)."""
    W, H = 1000, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    WK, WK2 = (214, 160, 95, 255), (186, 130, 72, 255)
    cols = ["red", "blue", "green", "pink", "purple", "yellow", "red", "blue", "green", "pink", "purple"]
    if not tipped:
        bx, top, bot = 500, 230, 500
        for k, c in enumerate(cols[:n]):
            _mitten(d, 330 + k * 68, 200 + (k % 2) * 30, 1 if k % 2 else -1, 1.15, c)
        d.polygon([(bx - 260, top), (bx + 260, top), (bx + 210, bot), (bx - 210, bot)], fill=WK, outline=OUT)
        d.line([(bx - 260, top), (bx - 210, bot)], fill=OUT, width=8); d.line([(bx + 260, top), (bx + 210, bot)], fill=OUT, width=8)
        d.line([(bx - 210, bot), (bx + 210, bot)], fill=OUT, width=8)
        for yy in range(top + 50, bot, 50):
            d.line([(bx - 250 + (yy - top) * 0.2, yy), (bx + 250 - (yy - top) * 0.2, yy)], fill=WK2, width=7)
        for xx in range(bx - 200, bx + 220, 50):
            d.line([(xx, top + 20), (xx * 0.96 + bx * 0.04, bot - 10)], fill=WK2, width=5)
        d.rounded_rectangle([bx - 275, top - 22, bx + 275, top + 22], 20, fill=WK2, outline=OUT, width=7)
    else:
        # basket on its side, opening facing right
        bx, by = 260, 330
        d.polygon([(bx - 200, by - 120), (bx + 140, by - 175), (bx + 140, by + 175), (bx - 200, by + 120)], fill=WK, outline=OUT)
        for k in range(1, 6):
            t = k / 6
            d.line([(bx - 200 + 340 * t, by - 120 - 55 * t), (bx - 200 + 340 * t, by + 120 + 55 * t)], fill=WK2, width=6)
        E(d, bx + 140, by, 60, 180, (150, 100, 55, 255), w=8)
        E(d, bx + 140, by, 40, 160, (120, 80, 45, 255), w=0)
        spots = [(470, 420, 1), (560, 360, -1), (650, 440, 1), (740, 380, -1), (830, 450, 1), (900, 370, -1),
                 (520, 470, -1), (700, 480, 1), (610, 300, 1), (860, 300, -1), (400, 440, 1)]
        for k, (x, y, sd) in enumerate(spots[:n + 5]):
            _mitten(d, x, y, sd, 0.95, cols[k % len(cols)])
    return finish(im, (int(h * W / H), h))


def _pip_hat(d):
    RED, RL = (236, 78, 82, 255), (250, 130, 130, 255)
    d.chord([238, 70, 662, 440], 180, 360, fill=RED, outline=OUT, width=8)
    for xx in (320, 385, 450, 515, 580):
        d.line([(xx, 110 + abs(xx - 450) * 0.35), (xx, 250)], fill=RL, width=10)
    d.rounded_rectangle([220, 222, 680, 292], 30, fill=(255, 245, 240, 255), outline=OUT, width=8)
    for xx in range(250, 660, 34):
        d.line([(xx, 232), (xx, 282)], fill=(240, 215, 215, 255), width=6)
    E(d, 450, 72, 62, 58, (255, 255, 255, 255), w=7)
    E(d, 432, 56, 18, 14, (235, 240, 250, 255), w=0)


def _pip_scarf(d):
    BLUE, BL2 = (95, 155, 235, 255), (150, 195, 250, 255)
    d.polygon([(372, 640), (452, 640), (440, 860), (360, 860)], fill=BLUE, outline=OUT, width=7)
    for yy in (700, 770):
        d.line([(368, yy), (446, yy)], fill=(255, 255, 255, 255), width=12)
    for k in range(4):
        d.line([(370 + k * 22, 860), (366 + k * 22, 900)], fill=BLUE, width=10)
    d.rounded_rectangle([270, 585, 630, 680], 44, fill=BLUE, outline=OUT, width=8)
    for xx in (340, 450, 560):
        d.line([(xx, 592), (xx, 673)], fill=BL2, width=16)


def pup_dress(eyes="open", m=0, h=400, parts=""):
    """ep058 getting-dressed stages for Pip, any '+'-joined parts: hat (red pompom knit hat), scarf (blue
    striped), mitts (yellow mittens on his paws), boots (shiny red snow boots; sprite 10% taller - use
    h=0.44), mitears (funny: his yellow mittens flopped over the ends of his floppy ears), hatmitt (twist:
    the missing purple snowflake mitten pokes out from under his hat). voice = pip."""
    P = set(parts.split("+")) if parts else set()
    base = _puppy_base(eyes=eyes, m=m, h=1000)
    tall = "boots" in P
    im = Image.new("RGBA", (900, 1100 if tall else 1000), (0, 0, 0, 0))
    im.alpha_composite(base, (0, 0))
    d = ImageDraw.Draw(im)
    if tall:
        for side in (-1, 1):
            _boot(d, 450 + side * 100, side, side, s=1.1, y0=935, y1=1094)
    if "scarf" in P:
        _pip_scarf(d)
    if "mitts" in P:
        for side in (-1, 1):
            _mitten(d, 450 + side * 128, 880, side, 0.95, "yellow")
    if "hatmitt" in P:   # drawn BEFORE the hat so the hat brim covers its cuff
        mi = Image.new("RGBA", (400, 400), (0, 0, 0, 0))
        _mitten(ImageDraw.Draw(mi), 200, 200, 1, 1.5, "purple")
        mi = mi.rotate(-28, resample=Image.BICUBIC)
        im.alpha_composite(mi, (480, -40))
        d = ImageDraw.Draw(im)
    if "hat" in P:
        _pip_hat(d)
    if "mitears" in P:
        for side in (-1, 1):
            _mitten(d, 450 + side * 290, 540, -side, 1.05, "yellow")
        for side in (-1, 1):   # little 'flop' wobble lines
            x = 450 + side * 380
            d.arc([x - 30, 470, x + 30, 560], 300 if side > 0 else 120, 60 if side > 0 else 240, fill=(120, 140, 200, 255), width=8)
    W, H = im.size
    return finish(im, (int(h * W / H), h))


def _boot_room(W, H, ground, rnd):
    """ep058: Pip's cosy boot room (the little hall by the back door) on a snowy morning: sky-blue wall with
    white snowflake stencils over a mint wooden wainscot, a row of wooden coat pegs with a striped hat, a
    pink scarf and a little backpack, a big arched window onto the snowy garden (pine + snowman far away),
    a wooden bench with a yellow cushion far left, a low cubby shelf with a pair of blue boots + a plant far
    right, a warm wooden floor and a round braided rainbow rug front-centre. Centre front kept clear."""
    L = W > H
    im = grad(W, H, (196, 224, 250), (222, 238, 252))
    d = ImageDraw.Draw(im)
    for i in range(int(36 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * 0.03, H * (ground - 0.25))
        _flake(d, x, y, 9, col=(255, 255, 255, 255), ol=(255, 255, 255, 255), w=3)
    wy = H * (ground - (0.2 if L else 0.12))
    d.rectangle([0, wy, W, H * ground], fill=(170, 220, 196))
    step = W * (0.05 if L else 0.09)
    xx = 0
    while xx < W:
        d.line([(xx, wy), (xx, H * ground)], fill=(145, 198, 172), width=4)
        xx += step
    d.rectangle([0, wy - 10, W, wy + 6], fill=(205, 150, 115))
    # floor
    d.rectangle([0, H * ground, W, H], fill=(214, 160, 112))
    for k in range(1, 7):
        yy = H * ground + (H - H * ground) * (k / 7) ** 1.2
        d.line([(0, yy), (W, yy)], fill=(196, 140, 96), width=3)
    d.line([(0, H * ground), (W, H * ground)], fill=OUT, width=4)
    # arched window (centre-left)
    if L:
        wx0, wx1, wy0, wy1 = W * 0.36, W * 0.62, H * 0.13, H * (ground - 0.24)
    else:
        wx0, wx1, wy0, wy1 = W * 0.2, W * 0.8, H * 0.16, H * 0.40
    ww, wh = int(wx1 - wx0), int(wy1 - wy0)
    win = grad(ww, wh, (175, 205, 245), (240, 244, 255))
    wd = ImageDraw.Draw(win)
    hills(wd, ww, wh, 0.80, 0.07, (250, 252, 255), 3)
    for (px, ps) in ((0.18, 1.0), (0.82, 0.8)):
        cx, base, s = ww * px, wh * 0.86, wh * 0.30 * ps
        wd.polygon([(cx - s * 0.45, base), (cx + s * 0.45, base), (cx, base - s * 1.2)], fill=(90, 160, 120))
        wd.polygon([(cx - s * 0.25, base - s * 0.62), (cx + s * 0.25, base - s * 0.62), (cx, base - s * 1.2)], fill=(255, 255, 255))
    # tiny snowman far away
    sx, sb, sr = ww * 0.55, wh * 0.90, wh * 0.06
    wd.ellipse([sx - sr, sb - 2 * sr, sx + sr, sb], fill=(255, 255, 255), outline=(170, 185, 225), width=3)
    wd.ellipse([sx - sr * 0.7, sb - 3.3 * sr, sx + sr * 0.7, sb - 1.9 * sr], fill=(255, 255, 255), outline=(170, 185, 225), width=3)
    wd.rectangle([sx - sr * 0.7, sb - 3.0 * sr, sx + sr * 0.7, sb - 2.75 * sr], fill=(230, 80, 90))
    for _ in range(40):
        fx, fy = rnd.uniform(0, ww), rnd.uniform(0, wh * 0.8)
        wd.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=(255, 255, 255))
    mask = Image.new("L", (ww, wh), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, ww * 0.5, ww, wh], fill=255)
    md.ellipse([0, 0, ww, ww], fill=255)
    frame = int(min(W, H) * 0.018)
    fr = Image.new("L", (ww + 2 * frame, wh + 2 * frame), 0)
    fd = ImageDraw.Draw(fr)
    fd.rectangle([0, (ww + 2 * frame) * 0.5, ww + 2 * frame, wh + 2 * frame], fill=255)
    fd.ellipse([0, 0, ww + 2 * frame, ww + 2 * frame], fill=255)
    im.paste(Image.new("RGBA", fr.size, (255, 250, 240, 255)), (int(wx0 - frame), int(wy0 - frame)), fr)
    im.paste(win, (int(wx0), int(wy0)), mask)
    d = ImageDraw.Draw(im)
    d.line([(wx0 + ww / 2, wy0), (wx0 + ww / 2, wy1)], fill=(255, 250, 240), width=frame)
    d.line([(wx0, wy0 + ww * 0.5 + (wh - ww * 0.5) * 0.45), (wx1, wy0 + ww * 0.5 + (wh - ww * 0.5) * 0.45)], fill=(255, 250, 240), width=frame)
    d.rounded_rectangle([wx0 - frame * 2, wy1, wx1 + frame * 2, wy1 + frame * 1.8], 8, fill=(205, 150, 115), outline=OUT, width=4)
    # peg rail with things hanging (top right in landscape, top in vertical)
    if L:
        rx0, rx1, ry = W * 0.67, W * 0.97, H * 0.22
    else:
        rx0, rx1, ry = W * 0.06, W * 0.94, H * 0.085
    d.rounded_rectangle([rx0, ry - H * 0.014, rx1, ry + H * 0.014], 10, fill=(205, 150, 115), outline=OUT, width=4)
    pegs = [rx0 + (rx1 - rx0) * f for f in (0.17, 0.5, 0.83)]
    for px in pegs:
        d.ellipse([px - 12, ry - 12, px + 12, ry + 12], fill=(255, 215, 120), outline=OUT, width=3)
    u = H * (0.9 if L else 0.45)
    px = pegs[0]   # green and white striped beanie
    d.chord([px - u * 0.06, ry, px + u * 0.06, ry + u * 0.13], 180, 360, fill=(110, 195, 125), outline=OUT, width=5)
    for k in (0.025, 0.045):
        d.line([(px - u * 0.055 + k * u * 0.4, ry + u * k), (px + u * 0.055 - k * u * 0.4, ry + u * k)], fill=(255, 255, 255), width=6)
    d.rounded_rectangle([px - u * 0.068, ry + u * 0.055, px + u * 0.068, ry + u * 0.078], 8, fill=(255, 255, 255), outline=OUT, width=4)
    E(d, px, ry - u * 0.004, u * 0.016, u * 0.016, (255, 215, 90, 255), w=3)
    px = pegs[1]   # pink scarf
    for sgn in (-1, 1):
        d.rounded_rectangle([px + sgn * u * 0.026 - u * 0.02, ry, px + sgn * u * 0.026 + u * 0.02, ry + u * (0.17 if sgn < 0 else 0.13)], 10, fill=(255, 150, 190), outline=OUT, width=4)
        for k in (0.05, 0.1):
            d.ellipse([px + sgn * u * 0.026 - 6, ry + u * k - 6, px + sgn * u * 0.026 + 6, ry + u * k + 6], fill=(255, 255, 255))
    d.chord([px - u * 0.05, ry - u * 0.025, px + u * 0.05, ry + u * 0.045], 180, 360, fill=(255, 150, 190), outline=OUT, width=4)
    px = pegs[2]   # little orange backpack
    d.rounded_rectangle([px - u * 0.05, ry + u * 0.02, px + u * 0.05, ry + u * 0.15], 18, fill=(255, 170, 80), outline=OUT, width=5)
    d.rounded_rectangle([px - u * 0.035, ry + u * 0.08, px + u * 0.035, ry + u * 0.13], 10, fill=(255, 205, 130), outline=OUT, width=4)
    d.arc([px - u * 0.03, ry - u * 0.01, px + u * 0.03, ry + u * 0.05], 180, 360, fill=OUT, width=5)
    # bench (far left) with a yellow cushion
    bx0, bx1 = (W * 0.0, W * 0.2) if L else (W * -0.05, W * 0.22)
    by = H * (ground - (0.1 if L else 0.065))
    d.rounded_rectangle([bx0, by, bx1, by + H * 0.025], 8, fill=(196, 140, 98), outline=OUT, width=5)
    for lx in (bx0 + (bx1 - bx0) * 0.12, bx1 - (bx1 - bx0) * 0.12):
        d.rectangle([lx - 10, by + H * 0.025, lx + 10, H * ground], fill=(176, 120, 82), outline=OUT, width=3)
    d.rounded_rectangle([bx0 + 10, by - H * 0.03, bx1 - 10, by + 4], 18, fill=(255, 215, 100), outline=OUT, width=5)
    # cubby shelf (far right) with blue boots + plant
    cx0, cx1 = (W * 0.84, W * 1.0) if L else (W * 0.80, W * 1.03)
    cy0 = H * (ground - (0.16 if L else 0.1))
    d.rectangle([cx0, cy0, cx1, H * ground], fill=(205, 150, 115), outline=OUT, width=5)
    d.line([(cx0, (cy0 + H * ground) / 2), (cx1, (cy0 + H * ground) / 2)], fill=OUT, width=4)
    d.rectangle([cx0 + 10, cy0 + 10, cx1 - 10, (cy0 + H * ground) / 2 - 6], fill=(176, 120, 82))
    bs = (H * ground - cy0) * 0.4
    for k in (0, 1):
        x = cx0 + (cx1 - cx0) * (0.3 + 0.35 * k)
        d.rounded_rectangle([x - bs * 0.25, (cy0 + H * ground) / 2 + bs * 0.15, x + bs * 0.2, H * ground - 6], 10, fill=(90, 150, 235), outline=OUT, width=4)
        E(d, x + bs * 0.12, H * ground - 14, bs * 0.3, bs * 0.12, (90, 150, 235, 255), w=4)
    px = (cx0 + cx1) / 2
    d.polygon([(px - bs * 0.3, cy0), (px + bs * 0.3, cy0), (px + bs * 0.22, cy0 - bs * 0.5), (px - bs * 0.22, cy0 - bs * 0.5)], fill=(235, 120, 90), outline=OUT)
    for a in (-0.6, -0.2, 0.2, 0.6):
        E(d, px + a * bs * 0.7, cy0 - bs * 0.75 - abs(a) * -bs * 0.2, bs * 0.16, bs * 0.3, (90, 175, 110, 255), w=4)
    # round braided rainbow rug, front-centre
    rcx, rcy = W * 0.5, H * (ground + (0.075 if L else 0.1))
    rrx, rry = W * (0.27 if L else 0.42), H * (0.06 if L else 0.07)
    for k, c in enumerate([(255, 140, 140), (255, 200, 110), (140, 210, 150), (130, 180, 240), (200, 160, 235)]):
        f = 1 - k * 0.18
        d.ellipse([rcx - rrx * f, rcy - rry * f, rcx + rrx * f, rcy + rry * f], fill=c, outline=(150, 110, 90) if k == 0 else None, width=3)
    return im


_background_base18 = background


def background(kind, W, H):
    if kind == "boot_room":
        return _boot_room(W, H, 0.86 if W > H else 0.74, random.Random(58)), None, []
    return _background_base18(kind, W, H)


CHARS.update({
    "pip_d0": dict(fn=pup_dress, kw=dict(parts=""), h=0.40),
    "pip_mitears": dict(fn=pup_dress, kw=dict(parts="mitears"), h=0.40),
    "pip_d_hat": dict(fn=pup_dress, kw=dict(parts="hat"), h=0.40),
    "pip_d_hatmitt": dict(fn=pup_dress, kw=dict(parts="hatmitt+hat"), h=0.40),
    "pip_d_hs": dict(fn=pup_dress, kw=dict(parts="hat+scarf"), h=0.40),
    "pip_d_hsm": dict(fn=pup_dress, kw=dict(parts="hat+scarf+mitts"), h=0.40),
    "pip_d_all": dict(fn=pup_dress, kw=dict(parts="hat+scarf+mitts+boots"), h=0.44),
    "mitt_basket": dict(fn=mitt_basket, kw=dict(), h=0.13),
    "mitt_basket_tipped": dict(fn=mitt_basket, kw=dict(tipped=True), h=0.13),
})
for _c in MITT_COLS:
    CHARS["mitt_" + _c] = dict(fn=mitt_single, kw=dict(col=_c), h=0.08)
    CHARS["mittpair_" + _c] = dict(fn=mitt_pair, kw=dict(col=_c), h=0.08)
CHARS["mittpair_odd"] = dict(fn=mitt_pair, kw=dict(col="blue", odd="green"), h=0.08)


# ---------------------------------------------------------------- ep059: Lulu Lamb and Pip's Winter Wiggle Parade
PFLAG_COLS = {"red": (235, 80, 90, 255), "yellow": (255, 205, 60, 255), "blue": (90, 150, 235, 255),
              "green": (95, 190, 120, 255), "pink": (255, 150, 190, 255)}


def _pennant(d, x0, y0, x1, y1, col, s=1.0):
    """A small triangle pennant hanging below the string segment (x0,y0)-(x1,y1)."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    d.polygon([(x0, y0), (x1, y1), (mx, my + 46 * s)], fill=col, outline=OUT)


def _parade_lane(W, H, ground, rnd):
    """ep059: Honey's snowy garden lane dressed up for a parade on a bright winter afternoon: lilac-blue sky,
    far snowy hills with a row of little pines, two bare snowy trees at the left and right edges with a
    rainbow pennant bunting AND a string of paper snowflakes swinging between them (the strings dip in the
    middle but stay below the '?' bubble spot), little snowy bushes, and a trodden lavender parade path
    winding across the front. Centre front kept clear for marching friends."""
    L = W > H
    im = grad(W, H, (150, 180, 245), (255, 222, 214))
    d = ImageDraw.Draw(im)
    for cx, cy, s in ((0.16, 0.09, 0.9), (0.55, 0.05, 1.0), (0.82, 0.13, 0.8)):
        cloud(d, W * cx, H * cy * (1 if L else 0.8), min(W, H) / 1050 * s, (255, 250, 252))
    hills(d, W, H, ground - (0.19 if L else 0.2), 0.05, (214, 208, 244), 3)
    # row of little snowy pines on the far hill
    for k in range(12 if L else 6):
        px = W * (0.04 + k * (0.085 if L else 0.18)) + rnd.uniform(-10, 10)
        base = H * (ground - (0.15 if L else 0.165)) + math.sin(k * 1.3) * H * 0.008
        ph = H * (0.07 if L else 0.045) * rnd.uniform(0.85, 1.15)
        pw = ph * 0.45
        d.polygon([(px - pw, base), (px, base - ph), (px + pw, base)], fill=(95, 160, 130), outline=OUT)
        d.polygon([(px - pw * 0.45, base - ph * 0.55), (px, base - ph), (px + pw * 0.45, base - ph * 0.55)], fill=(255, 255, 255))
    hills(d, W, H, ground - (0.10 if L else 0.11), 0.03, (238, 240, 253), 8)
    # bare snowy trees at both edges
    for x in ((0.045, 0.955) if L else (0.04, 0.96)):
        _bare_tree(d, W, H, W * x, H * (ground - 0.01), 1.05, L)
    # bunting strings between the trees
    def string(y_end, y_mid, kind):
        xa, xb = W * (0.06 if L else 0.05), W * (0.94 if L else 0.95)
        pts = []
        n = 15 if L else 9
        for i in range(n + 1):
            t = i / n
            x = xa + (xb - xa) * t
            y = H * (y_end + (y_mid - y_end) * (1 - (2 * t - 1) ** 2))
            pts.append((x, y))
        d.line(pts, fill=(130, 100, 110), width=5)
        cols = list(PFLAG_COLS.values()) + [(255, 160, 80, 255), (170, 130, 225, 255)]
        s = min(W, H) / 1080 * (1.25 if L else 1.15)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            if kind == "flags":
                _pennant(d, x0 + 6, y0, x1 - 6, y1, cols[i % len(cols)], s)
            else:
                mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + 28 * s
                d.line([(mx, my - 28 * s), (mx, my - 14 * s)], fill=(130, 100, 110), width=3)
                _flake(d, mx, my, 16 * s, w=4)
    if L:
        string(0.10, 0.25, "flags")
        string(0.05, 0.12, "flakes")
    else:
        string(0.25, 0.33, "flags")
        string(0.22, 0.26, "flakes")
    # snowy ground + winding parade path
    gy = H * (ground - (0.06 if L else 0.05))
    d.rectangle([0, gy, W, H], fill=(250, 251, 255))
    hills(d, W, H, ground - (0.065 if L else 0.055), 0.008, (250, 251, 255), 2)
    pts_top, pts_bot = [], []
    for i in range(41):
        t = i / 40
        x = W * t
        yc = H * (ground + 0.03 * math.sin(t * math.pi * 2 + 0.6) + (0.02 if L else 0.0))
        hw = H * (0.05 if L else 0.035)
        pts_top.append((x, yc - hw))
        pts_bot.append((x, yc + hw))
    d.polygon(pts_top + pts_bot[::-1], fill=(226, 222, 248))
    d.line(pts_top, fill=(205, 200, 238), width=4)
    d.line(pts_bot, fill=(205, 200, 238), width=4)
    # little snowy bushes with red berries along the sides
    for (bx, s) in (((0.16, 1.0), (0.84, 0.9)) if L else ((0.14, 0.9), (0.86, 0.85))):
        r = W * (0.035 if L else 0.06) * s
        cy = gy + H * 0.005
        d.ellipse([W * bx - r, cy - r * 0.9, W * bx + r, cy + r * 0.4], fill=(95, 160, 125), outline=OUT, width=4)
        d.chord([W * bx - r, cy - r * 0.95, W * bx + r, cy + r * 0.2], 180, 360, fill=(255, 255, 255))
        for k in range(3):
            ex, ey = W * bx + (k - 1) * r * 0.45, cy - r * 0.05
            d.ellipse([ex - 8, ey - 8, ex + 8, ey + 8], fill=(225, 50, 60), outline=OUT, width=2)
    # sparkles in the snow
    for _ in range(int(120 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(gy + 8, H)
        r = rnd.uniform(1.5, 3.2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 215, 248))
    return im


_background_base_ep059 = background


def background(kind, W, H):
    if kind == "parade_lane":
        return _parade_lane(W, H, 0.86 if W > H else 0.74, random.Random(59)), None, []
    return _background_base_ep059(kind, W, H)


def parade_flag(eyes="open", m=0, h=150, col="red"):
    """ep059: a paper parade flag on a wooden stick: a triangle pennant with a tiny smiley face."""
    W, H = 420, 620
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 40, 92, 600], 12, fill=(200, 150, 100, 255), outline=OUT, width=6)
    E(d, 76, 40, 26, 26, (255, 210, 80, 255), w=6)
    c = PFLAG_COLS[col]
    d.polygon([(92, 70), (400, 170), (92, 290)], fill=c, outline=OUT, width=7)
    E(d, 175, 160, 10, 13, OUT, w=0)
    E(d, 235, 168, 10, 13, OUT, w=0)
    d.arc([175, 170, 235, 220], 20, 160, fill=OUT, width=6)
    return finish(im, (int(h * W / H), h))


def pup_parade(eyes="open", m=0, h=400, fast=False):
    """ep059: Pip in his cosy outfit (red hat, blue scarf, yellow mittens) with the pot drum in front and the
    wooden-spoon drumstick raised (fast=True adds whoosh lines). voice = pip."""
    im = puppy(eyes=eyes, m=m, h=1000, costume="cosy")
    big = Image.new("RGBA", (1100, 1050), (0, 0, 0, 0))
    big.alpha_composite(im, (60, 50))
    d = ImageDraw.Draw(big)
    _pot(d, 510, 690, 470, 360, face=False)
    _spoon(d, 720, 720, 900, 450, 26)
    E(d, 720, 730, 62, 58, (255, 205, 60, 255), w=7)
    if fast:
        _shake_lines(d, 900, 420, 80, (255, 255, 255, 255))
    W, H = big.size
    return finish(big, (int(h * W / H), h))


def lamb_parade(eyes="open", m=0, h=400, shake=False):
    """ep059: Lulu in her winter outfit (yellow hat, blue scarf, red mittens, green boots) holding her jingle
    bell stick up high (shake=True adds jingle lines) - the parade leader. voice = lulu."""
    im = lamb(eyes=eyes, m=m, h=1000, costume="hat+scarf+mitts+boots")
    big = Image.new("RGBA", (1100, 1000), (0, 0, 0, 0))
    big.alpha_composite(im, (0, 0))
    stick = bell_stick(h=520).rotate(-18, expand=True, resample=Image.BICUBIC)
    big.alpha_composite(stick, (700, 250))
    d = ImageDraw.Draw(big)
    E(d, 765, 690, 62, 56, (232, 72, 80, 255), w=7)
    if shake:
        _shake_lines(d, 870, 360, 150)
    W, H = big.size
    return finish(big, (int(h * W / H), h))


def pup_dizzy(eyes="open", m=0, h=400):
    """ep059 funny moment: Pip (cosy outfit) after twirling too fast: eyes squeezed shut, a wobbly swirl and
    three little stars circling above his hat, wobble lines at his sides. voice = pip."""
    im = puppy(eyes="closed", m=m, h=1000, costume="cosy").rotate(6, resample=Image.BICUBIC)
    big = Image.new("RGBA", (1100, 1250), (0, 0, 0, 0))
    big.alpha_composite(im, (100, 250))
    d = ImageDraw.Draw(big)
    cx, cy = 560, 190
    d.ellipse([cx - 260, cy - 70, cx + 260, cy + 70], outline=(150, 130, 220, 255), width=10)
    for k, (a, col) in enumerate(((200, (255, 205, 60, 255)), (320, (255, 150, 190, 255)), (80, (90, 190, 235, 255)))):
        x, y = cx + math.cos(math.radians(a)) * 260, cy + math.sin(math.radians(a)) * 70
        d.polygon(star_pts(x, y, 46, 20), fill=col, outline=OUT)
    for s in (-1, 1):
        for k in range(2):
            x = 560 + s * (430 + k * 45)
            d.arc([x - 40, 650 + k * 60, x + 40, 760 + k * 60], 100 if s < 0 else -80, 260 if s < 0 else 80, fill=OUT, width=7)
    W, H = big.size
    return finish(big, (int(h * W / H), h))


CHARS.update({
    "pip_parade": dict(fn=pup_parade, kw=dict(), h=0.42),
    "pip_parade_fast": dict(fn=pup_parade, kw=dict(fast=True), h=0.42),
    "lulu_parade": dict(fn=lamb_parade, kw=dict(), h=0.40),
    "lulu_parade_jingle": dict(fn=lamb_parade, kw=dict(shake=True), h=0.40),
    "pip_dizzy": dict(fn=pup_dizzy, kw=dict(), h=0.50),
})
for _c in PFLAG_COLS:
    CHARS["pflag_" + _c] = dict(fn=parade_flag, kw=dict(col=_c), h=0.12)


# ---------------------------------------------------------------- ep060: Pip Puppy's Sleepy Sleigh Bed
SKY_HOUSES = ("dotty", "mimi", "lulu", "honey")          # left -> right; windows go to sleep in this order
SKY_WIN = {}                                               # (name, L) -> (x, y) of the window sill centre (0-1)
SKY_HOLE = {}                                              # L -> (x, y) of Ollie's glowing tree hole bottom


def _sky_house(d, cx, base, w, wall, roof, door, lit, L):
    """A snowy cottage seen at night with one round window (lit = warm glow, else sleepy dark blue + moon)."""
    hh = w * 0.70
    x0, x1 = cx - w / 2, cx + w / 2
    d.rectangle([x0, base - hh, x1, base], fill=wall, outline=OUT, width=5)
    d.polygon([(x0 - w * 0.1, base - hh), (cx, base - hh - w * 0.5), (x1 + w * 0.1, base - hh)], fill=roof, outline=OUT, width=5)
    d.polygon([(x0 - w * 0.1, base - hh), (cx, base - hh - w * 0.5), (x1 + w * 0.1, base - hh), (x1, base - hh + w * 0.06),
               (x1 - w * 0.12, base - hh + w * 0.02), (cx + w * 0.1, base - hh - w * 0.36), (cx, base - hh - w * 0.40),
               (cx - w * 0.2, base - hh - w * 0.22), (x0 + w * 0.06, base - hh + w * 0.05), (x0 - w * 0.06, base - hh + w * 0.02)],
              fill=(235, 240, 255), outline=OUT)
    d.rectangle([x1 - w * 0.28, base - hh - w * 0.38, x1 - w * 0.16, base - hh - w * 0.12], fill=roof, outline=OUT, width=4)
    E(d, x1 - w * 0.22, base - hh - w * 0.39, w * 0.08, w * 0.03, (235, 240, 255), w=3)
    wr = w * 0.21
    wx = cx - w * 0.08
    wy = base - hh * 0.56
    if lit:
        E(d, wx, wy, wr * 1.3, wr * 1.3, (255, 215, 140), ol=None, w=0)
    E(d, wx, wy, wr, wr, (255, 226, 150) if lit else (70, 85, 150), w=6)
    if not lit:
        E(d, wx + wr * 0.2, wy - wr * 0.3, wr * 0.32, wr * 0.32, (255, 240, 180), ol=None, w=0)
        E(d, wx + wr * 0.34, wy - wr * 0.4, wr * 0.30, wr * 0.30, (70, 85, 150), ol=None, w=0)
    sill = wy + wr * 0.55
    d.rounded_rectangle([wx - wr * 1.1, sill, wx + wr * 1.1, sill + w * 0.035], 6, fill=(235, 240, 255), outline=OUT, width=4)
    d.rounded_rectangle([x1 - w * 0.25, base - hh * 0.36, x1 - w * 0.07, base], 10, fill=door, outline=OUT, width=4)
    return wx, sill


def _sleigh_sky(W, H, ground, rnd, lit=4):
    """ep060: Pip's PRETEND sleigh-bed ride over the snowy village on the longest night: deep blue starry sky
    (Moon goes top-right: x=0.84 y=0.36 scale 0.55 landscape / x=0.78 y=0.27 scale 0.45 vertical), soft snowy
    hills, and four friends' cottages in a row (Dotty yellow, Mimi red roof, Lulu lavender, Honey pink) each
    with one BIG round window; `lit` = how many windows still glow (they go to sleep left to right). The wall
    below each window is a FOREGROUND layer, so a friend placed in the window (cast y = art.SKY_WIN sill)
    looks out of it. Ollie's tree with a glowing hole on the right (art.SKY_HOLE)."""
    L = W > H
    im = grad(W, H, (40, 52, 120), (120, 120, 190))
    d = ImageDraw.Draw(im)
    stars = []
    for _ in range(int(70 * (1 if L else 0.8))):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * (0.55 if L else 0.45))
        r = rnd.uniform(1.5, 3.5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220))
        stars.append((x, y, r * 1.3, rnd.uniform(0, 6.28)))
    for (x, y) in (((0.12, 0.15), (0.33, 0.08), (0.62, 0.12)) if L else ((0.15, 0.12), (0.45, 0.08), (0.2, 0.3))):
        d.polygon(star_pts(W * x, H * y, H * 0.018, H * 0.008), fill=(255, 235, 150))
    base = H * (0.80 if L else 0.66)
    hills(d, W, H, base / H - 0.10, 0.04, (90, 100, 170), 2)
    hills(d, W, H, base / H - 0.05, 0.03, (150, 160, 215), 5)
    # Ollie's tree (right)
    tx = W * (0.95 if L else 0.9)
    tw = W * (0.035 if L else 0.06)
    ttop = H * (0.30 if L else 0.36)
    d.polygon([(tx - tw, base + 10), (tx - tw * 0.7, ttop), (tx + tw * 0.7, ttop), (tx + tw, base + 10)], fill=(120, 90, 80), outline=OUT)
    for (ang, ln, f) in ((-2.4, 0.16, 0.05), (-0.8, 0.12, 0.1), (-2.0, 0.1, 0.25)):
        y0 = ttop + (base - ttop) * f
        d.line([(tx, y0), (tx + math.cos(ang) * H * ln, y0 + math.sin(ang) * H * ln)], fill=(120, 90, 80), width=int(tw * 0.5))
        d.line([(tx, y0 - 6), (tx + math.cos(ang) * H * ln, y0 + math.sin(ang) * H * ln - 6)], fill=(235, 240, 255), width=int(tw * 0.25))
    hy = H * (0.52 if L else 0.47)
    hr = tw * 0.55
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([tx - hr * 3, hy - hr * 3, tx + hr * 3, hy + hr * 3], fill=(255, 220, 140, 110))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(25)))
    d = ImageDraw.Draw(im)
    E(d, tx, hy, hr, hr * 1.25, (255, 215, 130), w=5)
    SKY_HOLE[L] = (tx / W, (hy + hr * 1.1) / H)
    # snow ground
    d.rectangle([0, base - H * 0.01, W, H], fill=(205, 212, 245))
    hills(d, W, H, base / H + 0.005, 0.008, (205, 212, 245), 7)
    w = W * (0.17 if L else 0.235)
    xs = (0.12, 0.33, 0.54, 0.75) if L else (0.125, 0.375, 0.625, 0.875)
    cols = {"dotty": ((255, 236, 160), (240, 160, 90), (255, 200, 70)),
            "mimi": ((255, 240, 215), (232, 100, 100), (240, 96, 104)),
            "lulu": ((215, 200, 245), (160, 120, 210), (180, 140, 230)),
            "honey": ((255, 228, 236), (240, 140, 180), (120, 170, 235))}
    night = lambda c: tuple(int(v * 0.72 + 20) for v in c)
    sills = []
    for i, name in enumerate(SKY_HOUSES):
        wall, roof, door = cols[name]
        on = i >= len(SKY_HOUSES) - lit
        wx, sy = _sky_house(d, W * xs[i], base, w, night(wall), night(roof), night(door), on, L)
        SKY_WIN[(name, L)] = (wx / W, sy / H)
        sills.append((W * xs[i], sy, w))
    # snow sparkles
    for _ in range(40):
        x, y = rnd.uniform(0, W), rnd.uniform(base + 6, H)
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(240, 244, 255))
    # foreground: the wall + sill below each window, so friends look out of the windows
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for (cx, sy, ww) in sills:
        box = (int(cx - ww / 2 - 8), int(sy), int(cx + ww / 2 + 8), H)
        fg.paste(im.crop(box), box[:2])
    return im, fg, stars


_background_base_ep060 = background


def background(kind, W, H):
    if kind.startswith("sleigh_sky"):
        lit = int(kind[-1]) if kind[-1].isdigit() else 4
        return _sleigh_sky(W, H, 0.86 if W > H else 0.74, random.Random(60), lit=lit)
    return _background_base_ep060(kind, W, H)


def sleigh_bed(eyes="open", m=0, h=400, rider="pip_pj", fly=False):
    """ep060: Pip's PRETEND sleigh bed (side view, facing right): Pip in his mint moon pajamas sits up in his
    wooden bed, a mint quilt with yellow moons over his legs, a tall rounded headboard with a star behind him,
    and a big curly sleigh curl at the front with a jingle bell. fly=True adds soft whoosh lines + twinkle
    sparkles behind (pretend flying). Rider eyes follow `eyes` (closed = sleepy)."""
    W, Hh = 1600, 1150
    im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    WOOD, WOOD2 = (200, 140, 95, 255), (170, 110, 75, 255)
    if fly:
        for k, yy in enumerate((620, 760, 900)):
            d.line([(20 + k * 30, yy), (210 + k * 10, yy)], fill=(255, 255, 255, 230), width=14)
        for k in range(6):
            x, y = 120 + k * 40, 520 + (k % 3) * 160
            d.polygon(star_pts(x, y, 26, 11), fill=(255, 225, 120, 255), outline=OUT)
    # headboard (behind)
    d.rounded_rectangle([260, 330, 420, 1040], 70, fill=WOOD, outline=OUT, width=8)
    d.polygon(star_pts(340, 470, 50, 22), fill=(255, 220, 90, 255), outline=OUT)
    # pillow
    E(d, 470, 760, 120, 70, (255, 255, 255, 255), w=7)
    # rider
    c = CHARS[rider]
    spr = c["fn"](eyes=eyes, m=m, h=820, **c["kw"])
    im.alpha_composite(spr, (int(780 - spr.width / 2), int(1030 - spr.height)))
    d = ImageDraw.Draw(im)
    # bed side panel + quilt over legs
    d.rounded_rectangle([300, 860, 1270, 1060], 40, fill=WOOD, outline=OUT, width=8)
    for k in range(5):
        xx = 380 + k * 190
        d.line([(xx, 900), (xx, 1030)], fill=WOOD2, width=6)
    d.rounded_rectangle([420, 800, 1230, 930], 50, fill=(150, 220, 200, 255), outline=OUT, width=8)
    for k in range(6):
        mx, my = 500 + k * 125, 845 + (k % 2) * 40
        E(d, mx, my, 20, 20, (255, 222, 100, 255), w=0)
        E(d, mx + 8, my - 6, 17, 17, (150, 220, 200, 255), w=0)
    # sleigh curl at the front
    cx, cy, r = 1290, 760, 160
    d.arc([cx - r, cy - r, cx + r, cy + r], 270, 100, fill=OUT, width=70)
    d.arc([cx - r + 6, cy - r + 6, cx + r - 6, cy + r - 6], 272, 98, fill=(225, 80, 90, 255), width=56)
    E(d, cx - 10, cy - r, 46, 42, (225, 80, 90, 255), w=7)
    E(d, cx + 120, cy + 90, 34, 32, (255, 210, 70, 255), w=6)
    d.line([(cx + 100, cy + 100), (cx + 140, cy + 100)], fill=OUT, width=5)
    # runner
    d.rounded_rectangle([280, 1080, 1340, 1110], 12, fill=(255, 205, 80, 255), outline=OUT, width=6)
    d.arc([1300, 960, 1460, 1110], 270, 90, fill=OUT, width=18)
    for xx in (420, 1150):
        d.line([(xx, 1060), (xx, 1085)], fill=OUT, width=12)
    return finish(im, (int(h * W / Hh), h))


CHARS.update({
    "sleighbed": dict(fn=sleigh_bed, kw=dict(), h=0.36),
    "sleighbed_fly": dict(fn=sleigh_bed, kw=dict(fly=True), h=0.36),
})


# ---------------------------------------------------------------- ep061: Toy Tidy Song

TOY_COLS = {"red": (238, 84, 92, 255), "yellow": (255, 205, 60, 255), "blue": (95, 155, 235, 255),
            "green": (110, 200, 120, 255), "pink": (255, 150, 190, 255), "purple": (175, 135, 230, 255)}


def _face(d, cx, cy, r, eyes="open", smile=True):
    """tiny smiley face for toys (sleeping when eyes='closed')."""
    for sx in (-1, 1):
        if eyes == "closed":
            d.arc([cx + sx * r * 0.38 - r * 0.16, cy - r * 0.12, cx + sx * r * 0.38 + r * 0.16, cy + r * 0.12], 20, 160, fill=OUT, width=max(3, int(r * 0.08)))
        else:
            E(d, cx + sx * r * 0.36, cy - r * 0.05, r * 0.1, r * 0.13, OUT, w=0)
            E(d, cx + sx * r * 0.33, cy - r * 0.1, r * 0.035, r * 0.035, (255, 255, 255, 255), w=0)
    if smile:
        d.arc([cx - r * 0.22, cy - r * 0.02, cx + r * 0.22, cy + r * 0.3], 20, 160, fill=OUT, width=max(3, int(r * 0.08)))
    for sx in (-1, 1):
        E(d, cx + sx * r * 0.58, cy + r * 0.15, r * 0.11, r * 0.07, (255, 150, 170, 200), w=0)


def _teddy(d, cx, base, s, eyes="open"):
    BR, BL = (196, 140, 96, 255), (236, 196, 150, 255)
    # legs + arms
    for sx in (-1, 1):
        E(d, cx + sx * 70 * s, base - 50 * s, 55 * s, 50 * s, BR, w=max(3, int(7 * s)))
        E(d, cx + sx * 70 * s, base - 45 * s, 28 * s, 25 * s, BL, w=0)
    E(d, cx, base - 160 * s, 105 * s, 110 * s, BR, w=max(3, int(7 * s)))
    E(d, cx, base - 140 * s, 60 * s, 65 * s, BL, w=0)
    for sx in (-1, 1):
        E(d, cx + sx * 105 * s, base - 175 * s, 38 * s, 55 * s, BR, w=max(3, int(7 * s)))
    # head
    for sx in (-1, 1):
        E(d, cx + sx * 80 * s, base - 360 * s, 42 * s, 42 * s, BR, w=max(3, int(7 * s)))
        E(d, cx + sx * 80 * s, base - 360 * s, 22 * s, 22 * s, BL, w=0)
    E(d, cx, base - 300 * s, 105 * s, 95 * s, BR, w=max(3, int(7 * s)))
    E(d, cx, base - 272 * s, 46 * s, 34 * s, BL, w=0)
    E(d, cx, base - 285 * s, 14 * s, 10 * s, OUT, w=0)
    _face(d, cx, base - 300 * s, 105 * s, eyes=eyes, smile=False)
    d.arc([cx - 18 * s, base - 285 * s, cx + 18 * s, base - 260 * s], 20, 160, fill=OUT, width=max(3, int(6 * s)))
    # blue bow
    B = (95, 155, 235, 255)
    d.polygon([(cx, base - 205 * s), (cx - 55 * s, base - 230 * s), (cx - 55 * s, base - 180 * s)], fill=B, outline=OUT)
    d.polygon([(cx, base - 205 * s), (cx + 55 * s, base - 230 * s), (cx + 55 * s, base - 180 * s)], fill=B, outline=OUT)
    E(d, cx, base - 205 * s, 15 * s, 15 * s, B, w=max(2, int(5 * s)))


def teddy(eyes="open", m=0, h=150):
    """Pip's little brown teddy bear with a blue bow (big/small: use scale)."""
    W, H = 360, 440
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _teddy(ImageDraw.Draw(im), 180, 430, 1.0, eyes=eyes)
    return finish(im, (int(h * W / H), h))


def _car(d, cx, base, s, col=(238, 84, 92, 255)):
    d.rounded_rectangle([cx - 170 * s, base - 120 * s, cx + 170 * s, base - 30 * s], int(40 * s), fill=col, outline=OUT, width=max(3, int(8 * s)))
    d.rounded_rectangle([cx - 95 * s, base - 200 * s, cx + 80 * s, base - 110 * s], int(36 * s), fill=col, outline=OUT, width=max(3, int(8 * s)))
    d.rounded_rectangle([cx - 75 * s, base - 185 * s, cx + 60 * s, base - 120 * s], int(22 * s), fill=(190, 230, 255, 255), outline=OUT, width=max(2, int(5 * s)))
    _face(d, cx - 8 * s, base - 150 * s, 70 * s)
    E(d, cx + 160 * s, base - 85 * s, 16 * s, 14 * s, (255, 235, 120, 255), w=max(2, int(4 * s)))
    for sx in (-1, 1):
        E(d, cx + sx * 100 * s, base - 30 * s, 42 * s, 42 * s, (70, 60, 75, 255), w=max(3, int(6 * s)))
        E(d, cx + sx * 100 * s, base - 30 * s, 16 * s, 16 * s, (220, 220, 230, 255), w=0)


def toy_car(eyes="open", m=0, h=150):
    """Pip's little red toy car 'Zoom-Zoom' with a smiley face in the window."""
    W, H = 420, 260
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _car(ImageDraw.Draw(im), 210, 250, 1.0)
    return finish(im, (int(h * W / H), h))


def _tblock(d, cx, cy, r, col, sym="star"):
    c = TOY_COLS[col]
    d.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], int(r * 0.15), fill=c, outline=OUT, width=max(3, int(r * 0.07)))
    d.rounded_rectangle([cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78], int(r * 0.1), outline=(255, 255, 255, 150), width=max(2, int(r * 0.06)))
    _face(d, cx, cy, r * 0.9)


def toy_block(eyes="open", m=0, h=150, col="red"):
    """One smiley toy block (red/yellow/blue/green/pink/purple)."""
    W = H = 300
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _tblock(ImageDraw.Draw(im), 150, 150, 130, col)
    return finish(im, (h, h))


TOWER_ORDER = ("red", "yellow", "blue", "green")


def block_tower(eyes="open", m=0, h=150, n=4):
    """A tower of n smiley blocks stacked bottom-up: red, yellow, blue, green (fixed canvas, grows upward)."""
    W, H = 300, 1100
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(n):
        _tblock(d, 150, H - 140 - k * 265, 130, TOWER_ORDER[k])
    return finish(im, (int(h * W / H), h))


def _chest(d, cx, base, s, shut=False, eyes="open", toys=False):
    WOOD, WOOD2, LIDC = (214, 160, 108, 255), (190, 134, 86, 255), (236, 120, 120, 255)
    x0, x1, top = cx - 300 * s, cx + 300 * s, base - 330 * s
    if toys and not shut:   # toys peeking over the rim
        _teddy(d, cx - 150 * s, top + 120 * s, 0.6 * s)
        E(d, cx + 30 * s, top + 10 * s, 70 * s, 70 * s, (240, 80, 80, 255), w=max(3, int(7 * s)))
        d.arc([cx - 40 * s, top - 40 * s, cx + 100 * s, top + 60 * s], 200, 340, fill=(255, 255, 255, 255), width=int(12 * s))
        _tblock(d, cx + 175 * s, top + 5 * s, 55 * s, "yellow")
        d.polygon([(cx + 240 * s, top + 40 * s), (cx + 300 * s, top - 90 * s), (cx + 320 * s, top - 80 * s), (cx + 270 * s, top + 40 * s)], fill=(110, 200, 120, 255), outline=OUT)
    d.rounded_rectangle([x0, top, x1, base], int(30 * s), fill=WOOD, outline=OUT, width=max(4, int(9 * s)))
    for k in (1, 2):
        yy = top + (base - top) * k / 3
        d.line([(x0 + 14 * s, yy), (x1 - 14 * s, yy)], fill=WOOD2, width=max(3, int(7 * s)))
    # painted stars + a heart
    for (fx, fy, col) in ((0.18, 0.3, (255, 215, 90, 255)), (0.84, 0.72, (255, 215, 90, 255)), (0.15, 0.78, (130, 190, 250, 255))):
        d.polygon(star_pts(x0 + (x1 - x0) * fx, top + (base - top) * fy, 34 * s, 15 * s), fill=col, outline=OUT)
    if shut:
        d.rounded_rectangle([x0 - 18 * s, top - 70 * s, x1 + 18 * s, top + 10 * s], int(36 * s), fill=LIDC, outline=OUT, width=max(4, int(9 * s)))
        # sleepy face on the box front
        fx, fy, r = cx, top + (base - top) * 0.52, 120 * s
        for sx in (-1, 1):
            d.arc([fx + sx * r * 0.5 - r * 0.22, fy - r * 0.2, fx + sx * r * 0.5 + r * 0.22, fy + r * 0.15], 20, 160, fill=OUT, width=max(3, int(9 * s)))
        d.arc([fx - r * 0.25, fy + r * 0.05, fx + r * 0.25, fy + r * 0.4], 20, 160, fill=OUT, width=max(3, int(9 * s)))
        for sx in (-1, 1):
            E(d, fx + sx * r * 0.85, fy + r * 0.2, r * 0.16, r * 0.1, (255, 140, 160, 200), w=0)
        for k, (zx, zy, zs) in enumerate(((x1 - 10 * s, top - 120 * s, 40), (x1 + 50 * s, top - 190 * s, 30))):
            zz = zs * s
            d.line([(zx, zy), (zx + zz, zy), (zx, zy + zz), (zx + zz, zy + zz)], fill=(130, 150, 220, 255), width=max(3, int(8 * s)))
    else:
        # dark inside rim (front edge of the opening)
        d.rounded_rectangle([x0 + 10 * s, top - 4 * s, x1 - 10 * s, top + 26 * s], int(12 * s), fill=WOOD2, outline=OUT, width=max(3, int(6 * s)))
        fx, fy, r = cx, top + (base - top) * 0.52, 120 * s
        _face(d, fx, fy, r)


def toy_chest(eyes="open", m=0, h=150, shut=False, toys=False):
    """ep061 Pip's wooden toy box with painted stars and a smiley face. Open (no lid shown; list
    `toybox_lid` BEFORE it for the open lid) or shut (pink lid, sleepy face, little zz = toys asleep).
    Hide a friend IN it: list the friend first, placed lower, then the box."""
    W, H = 720, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _chest(ImageDraw.Draw(im), 360, 550, 1.0, shut=shut, toys=toys)
    return finish(im, (int(h * W / H), h))


def toy_lid(eyes="open", m=0, h=150):
    """The toy box's open pink lid, standing up behind the box (same canvas as toy_chest: list it BEFORE the
    friend/box with the SAME x, y, scale)."""
    W, H = 720, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top = 550 - 330
    d.polygon([(60, top + 6), (660, top + 6), (640, top - 200), (80, top - 200)], fill=(236, 120, 120, 255), outline=OUT)
    d.line([(60, top + 6), (80, top - 200)], fill=OUT, width=9)
    d.line([(660, top + 6), (640, top - 200)], fill=OUT, width=9)
    d.line([(80, top - 200), (640, top - 200)], fill=OUT, width=9)
    d.rounded_rectangle([90, top - 180, 630, top - 10], 20, fill=(200, 90, 100, 255))
    for k, x in enumerate((180, 360, 540)):
        E(d, x, top - 95, 30, 30, (255, 220, 120, 255) if k != 1 else (255, 255, 255, 255), w=6)
    return finish(im, (int(h * W / H), h))


def toy_mess(eyes="open", m=0, h=150, n=6):
    """Toys scattered across the floor (flat-ish wide prop). n = how many toys are still out (6 -> 0):
    order they get tidied: teddy, ball, duck, blue block, boat, yellow block."""
    W, H = 1400, 300
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    items = ["yblock", "boat", "bblock", "duck", "ball", "teddy"][:n]
    if "yblock" in items:
        _tblock(d, 1270, 220, 60, "yellow")
    if "boat" in items:
        d.polygon([(960, 200), (1140, 200), (1110, 270), (990, 270)], fill=(95, 155, 235, 255), outline=OUT)
        d.line([(1050, 200), (1050, 90)], fill=OUT, width=8)
        d.polygon([(1055, 95), (1055, 190), (1130, 190)], fill=(255, 255, 255, 255), outline=OUT)
    if "bblock" in items:
        _tblock(d, 860, 225, 55, "blue")
    if "duck" in items:
        E(d, 640, 230, 85, 50, (255, 210, 70, 255), w=7)
        E(d, 700, 160, 50, 48, (255, 210, 70, 255), w=7)
        d.polygon([(745, 160), (790, 172), (745, 182)], fill=(255, 150, 70, 255), outline=OUT)
        E(d, 712, 150, 8, 10, OUT, w=0)
    if "ball" in items:
        E(d, 420, 210, 80, 80, (240, 80, 80, 255), w=8)
        d.arc([350, 160, 490, 270], 200, 340, fill=(255, 255, 255, 255), width=14)
    if "teddy" in items:
        _teddy(d, 160, 295, 0.62)
    return finish(im, (int(h * W / H), h))


def rug_lumpy(eyes="open", m=0, h=150):
    """Funny: the round rug with bumpy lumps where Pip pushed the toys under it (a car wheel, a teddy ear
    and a block corner peeking out)."""
    W, H = 1300, 360
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cols = [(255, 140, 140, 255), (255, 200, 110, 255), (140, 210, 150, 255), (130, 180, 240, 255), (200, 160, 235, 255)]
    cx, cy, rx, ry = 650, 250, 620, 105
    for k, c in enumerate(cols):
        f = 1 - k * 0.18
        d.ellipse([cx - rx * f, cy - ry * f, cx + rx * f, cy + ry * f], fill=c, outline=OUT if k == 0 else None, width=6)
    # lumps
    for (lx, lw, lh) in ((330, 150, 120), (650, 190, 170), (950, 140, 110)):
        d.chord([lx - lw, cy - lh, lx + lw, cy + lh * 0.6], 180, 360, fill=(255, 190, 140, 255), outline=OUT, width=7)
        d.arc([lx - lw * 0.8, cy - lh * 0.85, lx + lw * 0.8, cy + lh * 0.5], 200, 340, fill=(200, 160, 235, 255), width=12)
    # peeking things
    E(d, 175, 255, 32, 32, (70, 60, 75, 255), w=5)          # car wheel
    E(d, 175, 255, 12, 12, (220, 220, 230, 255), w=0)
    E(d, 700, 85, 30, 30, (196, 140, 96, 255), w=6)          # teddy ear
    E(d, 700, 85, 15, 15, (236, 196, 150, 255), w=0)
    d.polygon([(1080, 240), (1130, 190), (1170, 240)], fill=TOY_COLS["green"], outline=OUT)   # block corner
    for (x, y) in ((330, 110), (650, 60), (950, 120)):       # wobble lines
        d.arc([x - 60, y - 40, x - 20, y + 10], 200, 300, fill=(120, 140, 200, 255), width=6)
        d.arc([x + 20, y - 40, x + 60, y + 10], 240, 340, fill=(120, 140, 200, 255), width=6)
    return finish(im, (int(h * W / H), h))


def pup_armful(eyes="open", m=0, h=400):
    """ep061 funny: Pip trying to carry ALL the toys at once - a wobbly tower of teddy, ball, blocks and the
    duck balanced up over his head, wobble lines on both sides. voice = pip."""
    base = puppy(eyes=eyes, m=m, h=1000)
    base = base.resize((900, 1000), Image.LANCZOS) if base.size != (900, 1000) else base
    big = Image.new("RGBA", (1100, 1700), (0, 0, 0, 0))
    big.alpha_composite(base, (100, 700))
    d = ImageDraw.Draw(big)
    cx = 550
    # stack balanced on his head, wobbling
    _tblock(d, cx - 10, 828, 95, "blue")
    E(d, cx + 20, 622, 120, 120, (240, 80, 80, 255), w=9)
    d.arc([cx - 80, 540, cx + 120, 720], 200, 340, fill=(255, 255, 255, 255), width=18)
    _tblock(d, cx + 45, 422, 88, "yellow")
    _teddy(d, cx + 70, 345, 0.74)
    for sx in (-1, 1):
        x = cx + sx * 300
        for k in range(3):
            d.arc([x - 40, 280 + k * 150, x + 40, 400 + k * 150], 300 if sx > 0 else 120, 60 if sx > 0 else 240, fill=(120, 140, 200, 255), width=9)
    W, H = big.size
    return finish(big, (int(h * W / H), h))


def _toy_room(W, H, ground, rnd, tidy=False):
    """ep061: Pip's cosy playroom on a winter late afternoon (just before dinner): peach wall with little
    yellow stars over a lilac wainscot, a big window onto the snowy garden at sunset (pink sky, low sun,
    snowy pines), toy-car bunting, a soft green armchair far left (a toy hides UNDER it at x=0.12 y=0.93
    landscape / x=0.14 y=0.78 vertical), a two-shelf toy shelf on the right (EMPTY shelves, or tidy=True:
    big teddy + big ball on the top shelf, books + stacking rings below), wooden floor and a round rainbow
    rug front-centre."""
    L = W > H
    im = grad(W, H, (255, 218, 196), (255, 232, 214))
    d = ImageDraw.Draw(im)
    for i in range(int(40 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * 0.03, H * (ground - 0.22))
        d.polygon(star_pts(x, y, 10, 4), fill=(255, 236, 150))
    wy = H * (ground - (0.18 if L else 0.11))
    d.rectangle([0, wy, W, H * ground], fill=(205, 185, 235))
    step = W * (0.05 if L else 0.09)
    xx = 0
    while xx < W:
        d.line([(xx, wy), (xx, H * ground)], fill=(185, 165, 220), width=4)
        xx += step
    d.rectangle([0, wy - 10, W, wy + 6], fill=(205, 150, 115))
    d.rectangle([0, H * ground, W, H], fill=(214, 160, 112))
    for k in range(1, 7):
        yy = H * ground + (H - H * ground) * (k / 7) ** 1.2
        d.line([(0, yy), (W, yy)], fill=(196, 140, 96), width=3)
    d.line([(0, H * ground), (W, H * ground)], fill=OUT, width=4)
    # window (sunset over the snowy garden)
    if L:
        wx0, wx1, wy0, wy1 = W * 0.33, W * 0.63, H * 0.14, H * (ground - 0.26)
    else:
        wx0, wx1, wy0, wy1 = W * 0.18, W * 0.82, H * 0.17, H * 0.40
    ww, wh = int(wx1 - wx0), int(wy1 - wy0)
    win = grad(ww, wh, (250, 170, 190), (255, 215, 170))
    wd = ImageDraw.Draw(win)
    wd.ellipse([ww * 0.62, wh * 0.48, ww * 0.82, wh * 0.48 + ww * 0.2], fill=(255, 190, 110))
    hills(wd, ww, wh, 0.78, 0.06, (240, 236, 250), 4)
    for (px, ps) in ((0.15, 1.0), (0.32, 0.7), (0.9, 0.85)):
        cx, base, s = ww * px, wh * 0.84, wh * 0.30 * ps
        wd.polygon([(cx - s * 0.45, base), (cx + s * 0.45, base), (cx, base - s * 1.2)], fill=(90, 150, 130))
        wd.polygon([(cx - s * 0.25, base - s * 0.62), (cx + s * 0.25, base - s * 0.62), (cx, base - s * 1.2)], fill=(255, 255, 255))
    frame = int(min(W, H) * 0.018)
    d.rounded_rectangle([wx0 - frame, wy0 - frame, wx1 + frame, wy1 + frame], frame, fill=(255, 250, 240), outline=OUT, width=4)
    im.paste(win, (int(wx0), int(wy0)))
    d = ImageDraw.Draw(im)
    d.line([(wx0 + ww / 2, wy0), (wx0 + ww / 2, wy1)], fill=(255, 250, 240), width=frame)
    d.line([(wx0, wy0 + wh / 2), (wx1, wy0 + wh / 2)], fill=(255, 250, 240), width=frame)
    d.rounded_rectangle([wx0 - frame * 2, wy1, wx1 + frame * 2, wy1 + frame * 1.8], 8, fill=(205, 150, 115), outline=OUT, width=4)
    # curtains
    for sx, x in ((-1, wx0 - frame), (1, wx1 + frame)):
        cw = W * (0.035 if L else 0.06)
        x0, x1 = (x - cw, x) if sx < 0 else (x, x + cw)
        d.rounded_rectangle([x0, wy0 - frame * 2, x1, wy1 + frame * 2], 14, fill=(120, 200, 190), outline=OUT, width=4)
        for k in range(1, 3):
            xx = x0 + (x1 - x0) * k / 3
            d.line([(xx, wy0), (xx, wy1)], fill=(100, 180, 170), width=4)
    # bunting with little car + star flags
    by0 = H * (0.06 if L else 0.10)
    d.line([(0, by0), (W * 0.5, by0 + H * 0.04), (W, by0)], fill=OUT, width=3)
    nflag = 12 if L else 7
    for k in range(nflag):
        t = (k + 0.5) / nflag
        x = W * t
        y = by0 + H * 0.04 * (1 - abs(2 * t - 1))
        c = list(TOY_COLS.values())[k % 6]
        f = H * 0.035
        d.polygon([(x - f * 0.6, y), (x + f * 0.6, y), (x, y + f * 1.1)], fill=c, outline=OUT)
    # armchair far left
    ax, aw = (W * 0.10, W * 0.17) if L else (W * 0.12, W * 0.28)
    ag = H * ground
    ah = H * (0.30 if L else 0.17)
    GRN, GRN2 = (130, 200, 150), (105, 175, 125)
    d.rounded_rectangle([ax - aw / 2, ag - ah, ax + aw / 2, ag - ah * 0.35], int(aw * 0.18), fill=GRN, outline=OUT, width=5)
    d.rounded_rectangle([ax - aw / 2 - aw * 0.08, ag - ah * 0.55, ax + aw / 2 + aw * 0.08, ag - ah * 0.2], int(aw * 0.12), fill=GRN2, outline=OUT, width=5)
    for sx in (-1, 1):
        d.rectangle([ax + sx * aw * 0.4 - 7, ag - ah * 0.2, ax + sx * aw * 0.4 + 7, ag], fill=(176, 120, 82), outline=OUT, width=3)
    E(d, ax, ag - ah * 0.7, aw * 0.16, aw * 0.12, (255, 215, 100, 255), w=4)
    # toy shelf on the right
    sx0, sx1 = (W * 0.80, W * 0.985) if L else (W * 0.66, W * 1.02)
    sy0 = H * (ground - (0.40 if L else 0.22))
    mid = (sy0 + H * ground) / 2
    d.rectangle([sx0, sy0, sx1, H * ground], fill=(205, 150, 115), outline=OUT, width=5)
    d.rectangle([sx0 + 12, sy0 + 12, sx1 - 12, mid - 6], fill=(176, 120, 82))
    d.rectangle([sx0 + 12, mid + 6, sx1 - 12, H * ground - 8], fill=(176, 120, 82))
    d.line([(sx0, mid), (sx1, mid)], fill=OUT, width=5)
    TOY_SHELF[L] = ((sx0 + sx1) / 2 / W, (mid - 6) / H, (H * ground - 8) / H)
    if tidy:
        sh = mid - 6 - sy0 - 12
        s = sh / 440 * 0.95
        _teddy(d, sx0 + (sx1 - sx0) * 0.3, mid - 6, s)
        br = sh * 0.33
        bx = sx0 + (sx1 - sx0) * 0.72
        E(d, bx, mid - 6 - br, br, br, (240, 80, 80, 255), w=5)
        d.arc([bx - br * 0.9, mid - 6 - br * 1.7, bx + br * 0.9, mid - 6 - br * 0.3], 200, 340, fill=(255, 255, 255, 255), width=max(4, int(br * 0.15)))
        bot = H * ground - 8
        bh = (bot - mid) * 0.75
        for k, c in enumerate(((238, 84, 92), (95, 155, 235), (255, 205, 60), (110, 200, 120))):
            x = sx0 + (sx1 - sx0) * (0.12 + k * 0.09)
            d.rounded_rectangle([x, bot - bh, x + (sx1 - sx0) * 0.075, bot], 4, fill=c, outline=OUT, width=3)
        rx = sx0 + (sx1 - sx0) * 0.75
        for k, c in enumerate(((238, 84, 92), (255, 205, 60), (110, 200, 120), (95, 155, 235))):
            rw = (sx1 - sx0) * (0.2 - k * 0.035)
            yy = bot - k * bh * 0.22
            E(d, rx, yy - bh * 0.1, rw, bh * 0.11, c + (255,), w=3)
    # round rainbow rug front-centre
    rcx, rcy = W * 0.5, H * (ground + (0.075 if L else 0.1))
    rrx, rry = W * (0.27 if L else 0.42), H * (0.06 if L else 0.07)
    for k, c in enumerate([(255, 140, 140), (255, 200, 110), (140, 210, 150), (130, 180, 240), (200, 160, 235)]):
        f = 1 - k * 0.18
        d.ellipse([rcx - rrx * f, rcy - rry * f, rcx + rrx * f, rcy + rry * f], fill=c, outline=(150, 110, 90) if k == 0 else None, width=3)
    return im


TOY_SHELF = {}   # L -> (x centre, top-shelf y, bottom-shelf y) as 0-1


_background_base_ep061 = background


def background(kind, W, H):
    if kind in ("toy_room", "toy_room_tidy"):
        return _toy_room(W, H, 0.86 if W > H else 0.74, random.Random(61), tidy=kind.endswith("tidy")), None, []
    return _background_base_ep061(kind, W, H)


CHARS.update({
    "teddy": dict(fn=teddy, kw=dict(), h=0.10),
    "toy_car": dict(fn=toy_car, kw=dict(), h=0.06),
    "toybox": dict(fn=toy_chest, kw=dict(), h=0.20),
    "toybox_toys": dict(fn=toy_chest, kw=dict(toys=True), h=0.20),
    "toybox_shut": dict(fn=toy_chest, kw=dict(shut=True), h=0.20),
    "toybox_lid": dict(fn=toy_lid, kw=dict(), h=0.20),
    "rug_lumpy": dict(fn=rug_lumpy, kw=dict(), h=0.10),
    "pip_armful": dict(fn=pup_armful, kw=dict(), h=0.68),
})
for _c in TOY_COLS:
    CHARS["tblock_" + _c] = dict(fn=toy_block, kw=dict(col=_c), h=0.07)
for _n in range(0, 5):
    CHARS["tower%d" % _n] = dict(fn=block_tower, kw=dict(n=_n), h=0.26)
for _n in range(0, 7):
    CHARS["toymess%d" % _n] = dict(fn=toy_mess, kw=dict(n=_n), h=0.10)


def kid_table(eyes="open", m=0, h=150):
    """ep061: a little round pink play table with two chunky yellow legs (table top at the top ~15%)."""
    W, H = 600, 400
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x in (150, 450):
        d.rounded_rectangle([x - 28, 60, x + 28, 395], 14, fill=(255, 205, 80, 255), outline=OUT, width=7)
    E(d, 300, 60, 290, 52, (255, 150, 180, 255), w=8)
    E(d, 300, 50, 250, 34, (255, 185, 205, 255), w=0)
    return finish(im, (int(h * W / H), h))


CHARS["kid_table"] = dict(fn=kid_table, kw=dict(), h=0.10)


# ---------------------------------------------------------------------------------------------
# ep062: Pip Puppy and Honey's Birdie Tree (Honey's snowy back garden + a little pine decorated
# with bird-friendly treats: apple rings, seed stars, berry garlands)
# ---------------------------------------------------------------------------------------------
TREAT_RED, TREAT_CREAM = (232, 70, 75, 255), (255, 240, 200, 255)


def _tiny_face(d, cx, cy, r, eyes="open"):
    """small smiley (two dot eyes + smile) used on the treats."""
    er = max(2, r * 0.13)
    for sx in (-1, 1):
        ex = cx + sx * r * 0.32
        if eyes == "open":
            d.ellipse([ex - er, cy - r * 0.15 - er, ex + er, cy - r * 0.15 + er], fill=OUT)
        else:
            d.arc([ex - er * 1.6, cy - r * 0.2 - er, ex + er * 1.6, cy - r * 0.2 + er * 1.4], 200, 340, fill=OUT, width=max(2, int(er * 0.7)))
    d.arc([cx - r * 0.3, cy - r * 0.05, cx + r * 0.3, cy + r * 0.35], 20, 160, fill=OUT, width=max(2, int(r * 0.09)))


def _apple_ring(d, cx, cy, r, face=True, string=True):
    if string:
        d.line([cx, cy - r * 1.7, cx, cy - r * 0.9], fill=(225, 50, 70, 255), width=max(3, int(r * 0.12)))
        d.arc([cx - r * 0.35, cy - r * 2.1, cx + r * 0.35, cy - r * 1.5], 0, 360, fill=(225, 50, 70, 255), width=max(3, int(r * 0.1)))
    E(d, cx, cy, r, r, TREAT_RED, w=max(3, int(r * 0.1)))
    E(d, cx, cy, r * 0.8, r * 0.8, TREAT_CREAM, w=0)
    # little seeds around the core star
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        sx, sy = cx + math.cos(a) * r * 0.42, cy + math.sin(a) * r * 0.42
        d.ellipse([sx - r * 0.07, sy - r * 0.11, sx + r * 0.07, sy + r * 0.11], fill=(120, 80, 60, 255))
    E(d, cx, cy, r * 0.2, r * 0.2, (255, 255, 255, 0), w=max(3, int(r * 0.08)))
    if face:
        _tiny_face(d, cx, cy + r * 0.48, r * 0.45)


def _seed_star(d, cx, cy, r, face=True, string=True, eyes="open"):
    if string:
        d.line([cx, cy - r * 1.6, cx, cy - r * 0.9], fill=(225, 50, 70, 255), width=max(3, int(r * 0.12)))
        d.arc([cx - r * 0.35, cy - r * 2.0, cx + r * 0.35, cy - r * 1.4], 0, 360, fill=(225, 50, 70, 255), width=max(3, int(r * 0.1)))
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.48
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=(250, 200, 80, 255), outline=OUT, width=max(3, int(r * 0.09)))
    rnd = random.Random(int(cx * 7 + cy))
    for _ in range(int(14 + r * 0.1)):
        a, rr = rnd.uniform(0, 2 * math.pi), r * 0.55 * math.sqrt(rnd.uniform(0, 1))
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        col = rnd.choice([(255, 245, 220, 255), (120, 100, 95, 255), (215, 160, 80, 255)])
        d.ellipse([x - r * 0.06, y - r * 0.04, x + r * 0.06, y + r * 0.04], fill=col)
    if face:
        _tiny_face(d, cx, cy + r * 0.08, r * 0.5, eyes)


def _berry_garland(d, pts, r, n=None):
    """beads alternating red / blue along a polyline (pts); n = how many beads (None = fill)."""
    d.line(pts, fill=(250, 245, 235, 255), width=max(3, int(r * 0.25)), joint="curve")
    # resample along the path
    segs, total = [], 0
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); segs.append((a, b, L)); total += L
    step = r * 2.3
    k, dist = 0, r
    while dist < total and (n is None or k < n):
        acc = 0
        for a, b, L in segs:
            if acc + L >= dist:
                t = (dist - acc) / max(L, 1e-6)
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                break
            acc += L
        col = (225, 55, 70, 255) if k % 2 == 0 else (80, 110, 205, 255)
        E(d, x, y, r, r, col, w=max(2, int(r * 0.18)))
        d.ellipse([x - r * 0.5, y - r * 0.55, x - r * 0.1, y - r * 0.2], fill=(255, 255, 255, 200))
        k += 1
        dist += step


def _swag(x0, y0, x1, y1, sag, n=24):
    return [(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n + sag * math.sin(math.pi * t / n)) for t in range(n + 1)]


def birdie_pine(eyes="open", m=0, h=150, apples=0, stars=0, garland=0, top=False, glow=False):
    """ep062: Honey's little garden pine on a snowy mound with snow on its branches. Treats appear in
    order: apples (0-3 red apple rings), stars (0-3 seed stars), garland (0-2 red/blue berry swags),
    top (a big seed star on the tip), glow (golden sparkles). Sprite bottom = ground."""
    W, H = 800, 1100
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if glow:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([60, 120, 740, 1000], fill=(255, 225, 130, 120))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(50)))
        d = ImageDraw.Draw(im)
    # trunk + snowy mound
    d.rounded_rectangle([355, 900, 445, 1050], 12, fill=(150, 100, 70, 255), outline=OUT, width=7)
    d.chord([150, 1000, 650, 1140], 180, 360, fill=(255, 255, 255, 255), outline=(170, 185, 225, 255), width=5)
    GR, GR2 = (70, 150, 110, 255), (55, 125, 92, 255)
    tiers = ((480, 960, 350), (270, 690, 265), (70, 420, 170))
    for apex, base, hw in tiers:
        pts = [(400, apex)]
        nsc = 6
        for k in range(nsc + 1):
            x = 400 + hw - 2 * hw * k / nsc
            pts.append((x, base + (18 if k % 2 == 0 else 0)))
        d.polygon(pts, fill=GR, outline=OUT, width=7)
        d.line([(400, apex + 40), (400 - hw * 0.45, base - 30)], fill=GR2, width=6)
        d.line([(400, apex + 40), (400 + hw * 0.45, base - 30)], fill=GR2, width=6)
        # snow on the tier edge
        for k in range(nsc + 1):
            x = 400 + hw - 2 * hw * k / nsc
            d.ellipse([x - 34, base - 14, x + 34, base + 16], fill=(255, 255, 255, 255), outline=(170, 185, 225, 255), width=3)
        d.ellipse([400 - 40, apex - 10, 400 + 40, apex + 40], fill=(255, 255, 255, 255), outline=(170, 185, 225, 255), width=3)
    if garland >= 1:
        _berry_garland(d, _swag(235, 600, 575, 620, 80), 15)
    if garland >= 2:
        _berry_garland(d, _swag(130, 850, 680, 870, 95), 16)
    for (x, y) in ((330, 545), (560, 770), (250, 880))[:apples]:
        _apple_ring(d, x, y, 44)
    for (x, y) in ((470, 440), (275, 735), (590, 905))[:stars]:
        _seed_star(d, x, y, 46, eyes=eyes)
    if top:
        _seed_star(d, 400, 75, 70, string=False, eyes=eyes)
    if glow:
        rnd = random.Random(62)
        for _ in range(16):
            x, y = rnd.uniform(120, 680), rnd.uniform(120, 950)
            s = rnd.uniform(10, 20)
            d.line([(x - s, y), (x + s, y)], fill=(255, 240, 150, 255), width=5)
            d.line([(x, y - s), (x, y + s)], fill=(255, 240, 150, 255), width=5)
    return finish(im, (int(h * W / H), h))


def apple_whole(eyes="open", m=0, h=150):
    """ep062: a shiny red apple with a leaf and a smile (before Mama slices it)."""
    W, H = 500, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([250, 150, 265, 40], fill=(120, 80, 55, 255), width=16)
    d.ellipse([270, 40, 400, 110], fill=(110, 190, 110, 255), outline=OUT, width=6)
    d.ellipse([40, 120, 270, 500], fill=TREAT_RED, outline=OUT, width=8)
    d.ellipse([230, 120, 460, 500], fill=TREAT_RED, outline=OUT, width=8)
    d.rectangle([170, 140, 330, 480], fill=TREAT_RED)
    d.ellipse([110, 180, 170, 260], fill=(255, 170, 170, 255))
    _tiny_face(d, 250, 330, 120, eyes)
    return finish(im, (int(h * W / H), h))


def apple_ring_prop(eyes="open", m=0, h=150):
    W, H = 400, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _apple_ring(ImageDraw.Draw(im), 200, 340, 160)
    return finish(im, (int(h * W / H), h))


def seed_star_prop(eyes="open", m=0, h=150):
    W, H = 420, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _seed_star(ImageDraw.Draw(im), 210, 220, 190, string=False, eyes=eyes)
    return finish(im, (int(h * W / H), h))


def garland_prop(eyes="open", m=0, h=150, n=6, q=False):
    """ep062: a straight-ish berry garland with n beads (red, blue, red, blue...); q=True adds a dashed
    '?' circle where the next bead goes (pattern game)."""
    W, H = 1000, 260
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = _swag(30, 90, 970, 90, 70)
    _berry_garland(d, pts, 42, n=n)
    if q:
        # position of bead n
        dist = 42 + n * 42 * 2.3
        acc, x, y = 0, pts[-1][0], pts[-1][1]
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if acc + L >= dist:
                t = (dist - acc) / L; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; break
            acc += L
        for k in range(12):
            a0 = k * 30
            d.arc([x - 44, y - 44, x + 44, y + 44], a0, a0 + 18, fill=OUT, width=7)
        try:
            from PIL import ImageFont as _F62
            f = _F62.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
        except Exception:
            f = None
        if f is not None:
            d.text((x, y), "?", fill=OUT, font=f, anchor="mm")
        else:
            d.arc([x - 16, y - 30, x + 16, y + 2], 180, 30, fill=OUT, width=8)
            d.line([x + 8, y - 6, x, y + 8], fill=OUT, width=8)
            d.ellipse([x - 5, y + 18, x + 5, y + 28], fill=OUT)
    return finish(im, (int(h * W / H), h))


def treat_plate(eyes="open", m=0, h=150, kind="apples", n=3):
    """ep062: a round blue plate on the craft table holding n treats (apple rings or seed stars)."""
    W, H = 900, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    E(d, 450, 330, 420, 80, (150, 200, 245, 255), w=7)
    E(d, 450, 318, 340, 55, (200, 230, 255, 255), w=0)
    xs = {1: [450], 2: [330, 570], 3: [220, 450, 680]}[max(1, min(3, n))] if n else []
    for x in xs:
        if kind == "apples":
            _apple_ring(d, x, 220, 100, string=False)
        else:
            _seed_star(d, x, 215, 110, string=False, eyes=eyes)
    return finish(im, (int(h * W / H), h))


def _wing_img(span, col, col2):
    """one feathery play-wing pointing right (leaf shape with 3 rows of scalloped feathers)."""
    w, h = int(span), int(span * 0.55)
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for k in range(31):
        t = k / 30
        pts.append((10 + t * w, 10 + h * 0.5 - h * 0.48 * math.sin(math.pi * t) ** 0.8))
    for k in range(30, -1, -1):
        t = k / 30
        pts.append((10 + t * w, 10 + h * 0.5 + h * 0.3 * math.sin(math.pi * t) ** 0.9 * (1 - 0.6 * t)))
    d.polygon(pts, fill=col, outline=OUT, width=8)
    for row, (yy, n) in enumerate(((0.62, 5), (0.74, 4))):
        for k in range(n):
            x = 10 + w * (0.12 + k * 0.17 + row * 0.06)
            r = h * (0.13 - row * 0.02)
            d.chord([x - r, 10 + h * yy - r, x + r, 10 + h * yy + r], 0, 180, fill=col2, outline=OUT, width=5)
    return im


def _paper_wings(im, cx, cy, span, col=(255, 250, 240, 255), col2=(255, 200, 120, 255), ang=40):
    """two play-wings raised at `ang` degrees from the shoulders (cx, cy), drawn behind a friend, + motion arcs."""
    wing = _wing_img(span, col, col2)
    for sx in (-1, 1):
        wi = wing if sx > 0 else wing.transpose(Image.FLIP_LEFT_RIGHT)
        rot = wi.rotate(ang * sx, expand=True, resample=Image.BICUBIC)
        px = cx - (0 if sx > 0 else rot.width) - sx * span * 0.05
        py = cy - rot.height * 0.62
        im.alpha_composite(rot, (int(px), int(py)))
    d = ImageDraw.Draw(im)
    for sx in (-1, 1):
        ax, ay = cx + sx * span * 0.95, cy - span * 0.55
        for k in range(2):
            rr = 50 + k * 35
            if sx < 0:
                d.arc([ax - rr, ay - rr, ax + rr, ay + rr], 200, 250, fill=(130, 150, 200, 255), width=8)
            else:
                d.arc([ax - rr, ay - rr, ax + rr, ay + rr], 290, 340, fill=(130, 150, 200, 255), width=8)


def pup_flap(eyes="open", m=0, h=400):
    """ep062 song action: Pip (cosy outfit) wearing cardboard play-wings, flapping like Robin (voice = pip)."""
    base = _puppy_base(eyes=eyes, m=m, h=1000, costume="cosy")
    bw, bh = base.size
    pad = 260
    big = Image.new("RGBA", (bw + pad * 2, bh + 60), (0, 0, 0, 0))
    _paper_wings(big, pad + bw / 2, 60 + 640, 560, col=(170, 215, 250, 255), col2=(255, 255, 255, 255))
    big.alpha_composite(base, (pad, 60))
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def bun_flap(eyes="open", m=0, h=400):
    """ep062 song action: Honey (cosy outfit) with cardboard play-wings, flapping (voice = honey)."""
    base = bunny(eyes=eyes, m=m, h=1000, costume="cosy")
    bw, bh = base.size
    pad = 260
    big = Image.new("RGBA", (bw + pad * 2, bh + 60), (0, 0, 0, 0))
    _paper_wings(big, pad + bw / 2, 60 + 680, 520, col=(255, 190, 210, 255), col2=(255, 255, 255, 255))
    big.alpha_composite(base, (pad, 60))
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def pup_garland(eyes="open", m=0, h=400):
    """ep062 funny moment: Pip (cosy outfit) all tangled up in the red/blue berry garland - looped over
    his ear, round his tummy and across his hat (voice = pip)."""
    im = _puppy_base(eyes=eyes, m=m, h=1000, costume="cosy")
    d = ImageDraw.Draw(im)
    _berry_garland(d, _swag(170, 330, 760, 360, -60, 20), 18)                 # across the hat brim / ears
    _berry_garland(d, [(120, 470), (200, 640), (330, 760), (480, 820), (640, 760), (730, 600)], 19)
    _berry_garland(d, [(280, 900), (420, 860), (560, 900), (640, 960)], 18)
    d.arc([700, 280, 820, 560], 300, 120, fill=(250, 245, 235, 255), width=5)
    # wobble lines
    for x, y in ((60, 700), (840, 700)):
        d.arc([x - 30, y - 60, x + 30, y + 60], 100 if x < 400 else 280, 260 if x < 400 else 80, fill=OUT, width=6)
    W, H = im.size
    return finish(im, (int(h * W / H), h))


def _birdie_garden(W, H, ground, rnd):
    """ep062: Honey's back garden on a bright snowy afternoon: soft sky-blue to peach sky, puffy clouds,
    snowy hills with far pines, Honey's cottage corner far left with a warm kitchen window, a wooden
    fence with snow caps across the back, a snowy holly bush (red berries) and a SNOWY STUMP right
    (landscape x=0.90 / vertical x=0.88: a little treat can sit ON it at y = art.STUMP_TOP[L]).
    Centre front is clear for the little pine (birdie_pine)."""
    L = W > H
    im = grad(W, H, (170, 205, 245), (255, 225, 205))
    d = ImageDraw.Draw(im)
    sx, sy, sr = W * (0.86 if L else 0.82), H * (0.14 if L else 0.12), min(W, H) * 0.06
    halo = Image.new("RGBA", (W, H), (255, 240, 200, 0))
    ImageDraw.Draw(halo).ellipse([sx - sr * 3, sy - sr * 3, sx + sr * 3, sy + sr * 3], fill=(255, 240, 200, 140))
    im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 235, 160), outline=(250, 205, 120), width=5)
    for cx, cy, s in ((0.18, 0.08, 1.1), (0.5, 0.05, 1.3), (0.68, 0.16, 0.8)):
        cloud(d, W * cx, H * cy * (1 if L else 0.85), min(W, H) / 1050 * s, (255, 255, 255))
    hills(d, W, H, ground - (0.30 if L else 0.28), 0.05, (215, 225, 248), 3)
    # far little pines on the hill
    for k in range(9):
        px = W * (0.08 + k * 0.11 + rnd.uniform(-0.02, 0.02))
        pb = H * (ground - (0.27 if L else 0.255)) + rnd.uniform(-8, 8)
        ph = H * (0.07 if L else 0.04) * rnd.uniform(0.8, 1.2)
        pw = ph * 0.45 * (1 if L else 1.6)
        d.polygon([(px, pb - ph), (px - pw, pb), (px + pw, pb)], fill=(120, 170, 150), outline=(95, 140, 125))
        d.polygon([(px, pb - ph), (px - pw * 0.35, pb - ph * 0.6), (px + pw * 0.35, pb - ph * 0.6)], fill=(255, 255, 255))
    hills(d, W, H, ground - (0.22 if L else 0.21), 0.035, (238, 242, 252), 8)
    # wooden fence with snow caps
    fy0, fy1 = H * (ground - (0.20 if L else 0.13)), H * (ground - (0.10 if L else 0.06))
    th = (fy1 - fy0) * 0.16
    d.rounded_rectangle([-10, fy0 + th, W + 10, fy0 + th * 2.2], 5, fill=(200, 150, 105), outline=OUT, width=4)
    d.rounded_rectangle([-10, fy1 - th * 2.5, W + 10, fy1 - th * 1.3], 5, fill=(200, 150, 105), outline=OUT, width=4)
    step = W * (0.06 if L else 0.1)
    x = step * 0.3
    while x < W:
        pw = step * 0.22
        d.rounded_rectangle([x - pw, fy0, x + pw, fy1 + H * 0.02], 5, fill=(185, 135, 95), outline=OUT, width=4)
        d.ellipse([x - pw - 5, fy0 - pw * 0.7, x + pw + 5, fy0 + pw * 0.5], fill=(255, 255, 255), outline=(170, 185, 225), width=2)
        x += step
    d.rounded_rectangle([-10, fy0 + th * 0.2, W + 10, fy0 + th * 0.9], 8, fill=(255, 255, 255), outline=(170, 185, 225), width=2)
    # cottage corner far left
    cw = W * (0.13 if L else 0.2)
    top = H * (ground - (0.48 if L else 0.33))
    d.rectangle([-10, top, cw, H * ground], fill=(255, 225, 205), outline=OUT, width=6)
    d.polygon([(-20, top + 10), (cw + W * 0.03, top + 10), (cw * 0.2, top - H * 0.12)], fill=(215, 110, 110), outline=OUT, width=6)
    d.polygon([(-20, top + 12), (cw + W * 0.035, top + 12), (cw + W * 0.02, top + 32), (-20, top + 32)], fill=(255, 255, 255), outline=(170, 185, 225))
    wx0, wx1 = cw * 0.18, cw * 0.82
    wy0 = top + H * (0.08 if L else 0.06)
    wy1 = wy0 + (wx1 - wx0) * 0.85
    gl = Image.new("RGBA", (W, H), (255, 220, 130, 0))
    ImageDraw.Draw(gl).ellipse([wx0 - 60, wy0 - 60, wx1 + 60, wy1 + 60], fill=(255, 220, 130, 90))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(25)))
    d = ImageDraw.Draw(im)
    d.rectangle([wx0, wy0, wx1, wy1], fill=(255, 225, 150), outline=OUT, width=5)
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=OUT, width=4)
    d.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], fill=OUT, width=4)
    for k in range(3):   # pink checked curtain hint
        d.rectangle([wx0 + 6 + k * 14, wy0 + 6, wx0 + 12 + k * 14, wy1 - 6], fill=(255, 175, 190))
    d.rounded_rectangle([wx0 - 10, wy1 - 4, wx1 + 10, wy1 + 16], 8, fill=(255, 255, 255), outline=(170, 185, 225), width=3)
    # holly bush (right of centre, behind)
    bx, by = W * (0.74 if L else 0.62), H * (ground - (0.09 if L else 0.055))
    r = H * (0.05 if L else 0.03)
    for (ox, oy, rr) in ((-1.1, 0, 0.85), (0, -0.5, 1.0), (1.1, 0, 0.85)):
        d.ellipse([bx + ox * r - rr * r, by + oy * r - rr * r, bx + ox * r + rr * r, by + oy * r + rr * r], fill=(70, 140, 100), outline=OUT, width=3)
    for (ox, oy, rr) in ((-1.1, -0.5, 0.55), (0, -1.1, 0.7), (1.1, -0.5, 0.55)):
        d.chord([bx + ox * r - rr * r, by + oy * r - rr * r * 0.7, bx + ox * r + rr * r, by + oy * r + rr * r * 0.9], 180, 360, fill=(255, 255, 255))
    for k in range(9):
        ex, ey = bx + rnd.uniform(-1.8, 1.8) * r, by + rnd.uniform(-0.6, 0.5) * r
        d.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], fill=(225, 50, 60), outline=OUT, width=2)
    # snowy ground
    d.rectangle([0, H * (ground - (0.08 if L else 0.05)), W, H], fill=(250, 251, 255))
    hills(d, W, H, ground - (0.085 if L else 0.055), 0.012, (250, 251, 255), 21)
    for k in range(8):
        xx, yy = W * rnd.uniform(0.03, 0.97), H * rnd.uniform(ground - 0.02, 0.98)
        rx = W * rnd.uniform(0.05, 0.12)
        d.ellipse([xx - rx, yy - H * 0.01, xx + rx, yy + H * 0.012], fill=(226, 230, 248))
    # snowy stump right
    stx = W * (0.90 if L else 0.88)
    stw, sth = W * (0.045 if L else 0.08), H * (0.07 if L else 0.045)
    sbase = H * (ground + (0.02 if L else 0.015))
    d.rectangle([stx - stw, sbase - sth, stx + stw, sbase], fill=(170, 115, 80), outline=OUT, width=5)
    d.ellipse([stx - stw, sbase - stw * 0.3 * (W / H if L else 1) * 0.6, stx + stw, sbase + stw * 0.2], fill=(170, 115, 80), outline=OUT, width=5)
    d.ellipse([stx - stw - 6, sbase - sth - H * 0.015, stx + stw + 6, sbase - sth + H * 0.015], fill=(255, 255, 255), outline=(170, 185, 225), width=3)
    STUMP_TOP[L] = (stx / W, (sbase - sth) / H)
    for i in range(int(140 * W * H / (1920 * 1080))):
        x, y = rnd.uniform(0, W), rnd.uniform(H * (ground - 0.05), H)
        s = rnd.uniform(3, 7)
        d.line([(x - s, y), (x + s, y)], fill=(215, 225, 250), width=2)
        d.line([(x, y - s), (x, y + s)], fill=(215, 225, 250), width=2)
    return im


STUMP_TOP = {}

_background_base_ep062 = background


def background(kind, W, H):
    if kind == "birdie_garden":
        return _birdie_garden(W, H, 0.86 if W > H else 0.74, random.Random(62)), None, []
    return _background_base_ep062(kind, W, H)


CHARS.update({
    "apple_whole": dict(fn=apple_whole, kw=dict(), h=0.08),
    "apple_ring": dict(fn=apple_ring_prop, kw=dict(), h=0.08),
    "seed_star": dict(fn=seed_star_prop, kw=dict(), h=0.07),
    "pip_flap": dict(fn=pup_flap, kw=dict(), h=0.42),
    "honey_flap": dict(fn=bun_flap, kw=dict(), h=0.46),
    "pip_garland": dict(fn=pup_garland, kw=dict(), h=0.40),
    "bpine_top": dict(fn=birdie_pine, kw=dict(apples=3, stars=3, garland=2, top=True), h=0.55),
    "bpine_glow": dict(fn=birdie_pine, kw=dict(apples=3, stars=3, garland=2, top=True, glow=True), h=0.55),
})
for _a in range(4):
    CHARS["bpine_a%d" % _a] = dict(fn=birdie_pine, kw=dict(apples=_a), h=0.55)
for _s in range(1, 4):
    CHARS["bpine_s%d" % _s] = dict(fn=birdie_pine, kw=dict(apples=3, stars=_s), h=0.55)
for _g in range(1, 3):
    CHARS["bpine_g%d" % _g] = dict(fn=birdie_pine, kw=dict(apples=3, stars=3, garland=_g), h=0.55)
for _n in range(0, 7):
    CHARS["garland%d" % _n] = dict(fn=garland_prop, kw=dict(n=_n), h=0.06)
CHARS["garland_q4"] = dict(fn=garland_prop, kw=dict(n=4, q=True), h=0.06)
CHARS["garland_q5"] = dict(fn=garland_prop, kw=dict(n=5, q=True), h=0.06)
for _n in range(0, 4):
    CHARS["aplate%d" % _n] = dict(fn=treat_plate, kw=dict(kind="apples", n=_n), h=0.09)
    CHARS["splate%d" % _n] = dict(fn=treat_plate, kw=dict(kind="stars", n=_n), h=0.09)


# ---------------------------------------------------------------- ep063: Too-Excited-to-Sleep Night
def _wag_lines(d, cx, cy, s=1.0, col=OUT):
    """Three curved 'wag' motion arcs around a tail tip at (cx, cy)."""
    for k in range(3):
        r = (55 + k * 38) * s
        d.arc([cx - r, cy - r, cx + r, cy + r], 285, 335, fill=col, width=int(9 * s))
        d.arc([cx - r, cy - r, cx + r, cy + r], 15, 65, fill=col, width=int(9 * s))


def _sparkle(d, x, y, r, col=(255, 214, 80, 255)):
    d.polygon([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y), (x + r * 0.28, y + r * 0.28),
               (x, y + r), (x - r * 0.28, y + r * 0.28), (x - r, y), (x - r * 0.28, y - r * 0.28)], fill=col, outline=OUT)


def pup_wag(eyes="open", m=0, h=400, mode="wag"):
    """ep063: Pip in mint moon pajamas, too excited to sleep (voice = pip).
    mode 'wag' = tail wagging super fast (motion arcs + little sparkles),
    'wiggle' = wiggling his whole body (wobble lines both sides),
    'tailsleep' = his tail has curled up and fallen asleep first (tiny z z by the tail tip)."""
    base = puppy(eyes=eyes, m=m, h=1000, costume="pajamas")
    bw, bh = base.size
    pad = 170
    big = Image.new("RGBA", (bw + pad * 2, bh + 140), (0, 0, 0, 0))
    big.alpha_composite(base, (pad, 140))
    d = ImageDraw.Draw(big)
    tx, ty = pad + 800, 140 + 590          # tail tip
    if mode == "wag":
        _wag_lines(d, tx, ty, 1.0)
        for x, y, r in ((pad + 870, 140 + 420, 30), (pad + 960, 140 + 560, 22), (pad + 900, 140 + 760, 26)):
            _sparkle(d, x, y, r)
    elif mode == "wiggle":
        for x in (pad - 40, pad + bw + 40):
            for k in range(3):
                y = 140 + 380 + k * 170
                pts = [(x + 26 * math.sin(i / 3.0), y + i * 12) for i in range(10)]
                d.line(pts, fill=OUT, width=9)
        _wag_lines(d, tx, ty, 0.8)
    elif mode == "tailsleep":
        zx, zy = pad + 860, 140 + 470
        for k, (sz, ox, oy) in enumerate(((34, 0, 0), (44, 50, -70), (56, 110, -160))):
            x, y = zx + ox, zy + oy
            d.line([(x, y), (x + sz, y), (x, y + sz), (x + sz, y + sz)], fill=(120, 140, 210, 255), width=9)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


_RCARD = {"pj": (150, 215, 190), "teeth": (140, 190, 245), "story": (255, 190, 120), "sleep": (190, 165, 240)}


def routine_card(eyes="open", m=0, h=150, kind="pj", glow=False):
    """ep063 bedtime-routine picture cards (Pajamas, Teeth, Story, Sleep): a rounded cream card with a
    coloured border and a little smiley picture. glow=True adds golden sparkles (card done)."""
    W, H = 600, 720
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = _RCARD[kind] + (255,)
    if glow:
        halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(halo).rounded_rectangle([10, 10, W - 10, H - 10], 70, fill=(255, 230, 120, 170))
        im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(18)))
    d.rounded_rectangle([40, 40, W - 40, H - 40], 60, fill=col, outline=OUT, width=10)
    d.rounded_rectangle([85, 85, W - 85, H - 85], 40, fill=(255, 251, 240, 255), outline=OUT, width=6)
    cx, cy = W / 2, H / 2 - 20
    if kind == "pj":            # little pajama top with moons + a smile
        d.polygon([(cx - 150, cy - 110), (cx - 60, cy - 140), (cx + 60, cy - 140), (cx + 150, cy - 110),
                   (cx + 190, cy - 10), (cx + 120, cy + 15), (cx + 105, cy - 40), (cx + 105, cy + 150),
                   (cx - 105, cy + 150), (cx - 105, cy - 40), (cx - 120, cy + 15), (cx - 190, cy - 10)],
                  fill=(165, 225, 200, 255), outline=OUT)
        for bx, by in ((cx, cy - 60), (cx, cy + 10), (cx, cy + 80)):
            E(d, bx, by, 12, 12, (255, 255, 255, 255), w=4)
        for mx, my in ((cx - 60, cy + 40), (cx + 60, cy - 50)):
            d.arc([mx - 22, my - 22, mx + 22, my + 22], 60, 300, fill=(255, 214, 80, 255), width=9)
    elif kind == "teeth":       # toothbrush with a pea of paste + a smiley tooth
        d.rounded_rectangle([cx - 170, cy + 40, cx + 120, cy + 80], 20, fill=(120, 170, 240, 255), outline=OUT, width=7)
        d.rounded_rectangle([cx + 80, cy - 10, cx + 175, cy + 50], 14, fill=(255, 255, 255, 255), outline=OUT, width=6)
        for k in range(5):
            d.line([(cx + 92 + k * 18, cy - 10), (cx + 92 + k * 18, cy - 40)], fill=(170, 210, 250, 255), width=8)
        E(d, cx + 130, cy - 55, 26, 18, (255, 255, 255, 255), w=5)
        d.polygon([(cx - 140, cy - 160), (cx - 30, cy - 160), (cx - 20, cy - 70), (cx - 45, cy - 10), (cx - 70, cy - 60),
                   (cx - 100, cy - 10), (cx - 125, cy - 70)], fill=(255, 255, 255, 255), outline=OUT)
        d.arc([cx - 100, cy - 120, cx - 60, cy - 90], 20, 160, fill=OUT, width=6)
        E(d, cx - 105, cy - 125, 6, 7, OUT, w=0); E(d, cx - 55, cy - 125, 6, 7, OUT, w=0)
    elif kind == "story":       # open book with a star
        d.polygon([(cx - 190, cy - 110), (cx, cy - 80), (cx, cy + 130), (cx - 190, cy + 100)], fill=(255, 255, 255, 255), outline=OUT)
        d.polygon([(cx + 190, cy - 110), (cx, cy - 80), (cx, cy + 130), (cx + 190, cy + 100)], fill=(255, 255, 255, 255), outline=OUT)
        d.line([(cx, cy - 80), (cx, cy + 130)], fill=OUT, width=7)
        d.polygon(star_pts(cx - 95, cy + 5, 55), fill=(255, 214, 80, 255), outline=OUT)
        for k in range(3):
            d.line([(cx + 40, cy - 30 + k * 45), (cx + 150 - k * 20, cy - 25 + k * 45)], fill=(200, 200, 220, 255), width=10)
    else:                       # sleep: crescent moon with closed eyes + z z
        E(d, cx - 20, cy + 10, 130, 130, (255, 230, 130, 255), w=8)
        E(d, cx + 45, cy - 30, 110, 110, (255, 251, 240, 255), w=0)
        d.arc([cx - 125, cy + 20, cx - 85, cy + 50], 20, 160, fill=OUT, width=7)
        for k, sz in enumerate((30, 40, 52)):
            x, y = cx + 60 + k * 40, cy - 40 - k * 60
            d.line([(x, y), (x + sz, y), (x, y + sz), (x + sz, y + sz)], fill=(120, 140, 210, 255), width=9)
    # tiny smile on the card bottom
    d.arc([cx - 30, H - 170, cx + 30, H - 135], 20, 160, fill=OUT, width=6)
    return finish(im, (int(h * W / H), h))


def family_calendar(eyes="open", m=0, h=150, sleeps=1, glow=False):
    """ep063: a picture calendar page for the week: today's square has a sleepy moon, TOMORROW's square
    has a big pink heart + a little sun (the big family day). sleeps=0 = today's square crossed off with a
    smiley tick (morning). glow = sparkles around tomorrow's square."""
    W, H = 1100, 600
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 70, W - 20, H - 20], 40, fill=(255, 251, 240, 255), outline=OUT, width=10)
    d.rounded_rectangle([20, 70, W - 20, 200], 40, fill=(240, 120, 130, 255), outline=OUT, width=10)
    d.rectangle([30, 150, W - 30, 195], fill=(240, 120, 130, 255))
    for x in (200, 450, 650, 900):
        d.rounded_rectangle([x - 18, 30, x + 18, 120], 16, fill=(200, 200, 215, 255), outline=OUT, width=6)
    sq = 128
    xs = [62 + i * (sq + 12) for i in range(7)]
    for i, x in enumerate(xs):
        y0 = 260
        fill = (255, 255, 255, 255)
        if i == 3:
            fill = (210, 225, 255, 255)
        if i == 4:
            fill = (255, 225, 235, 255)
        d.rounded_rectangle([x, y0, x + sq, y0 + sq + 120], 18, fill=fill, outline=OUT, width=6)
        cx, cy = x + sq / 2, y0 + (sq + 120) / 2
        if i < 3 or (i == 3 and sleeps == 0):
            d.line([(cx - 35, cy), (cx - 8, cy + 30), (cx + 40, cy - 35)], fill=(110, 190, 130, 255), width=12)
        elif i == 3:
            E(d, cx, cy, 45, 45, (255, 230, 130, 255), w=6)
            E(d, cx + 20, cy - 15, 38, 38, (210, 225, 255, 255), w=0)
        elif i == 4:
            hx, hy, r = cx, cy + 15, 42
            d.ellipse([hx - r * 1.05, hy - r * 1.2, hx + r * 0.05, hy - r * 0.1], fill=(240, 100, 140, 255))
            d.ellipse([hx - r * 0.05, hy - r * 1.2, hx + r * 1.05, hy - r * 0.1], fill=(240, 100, 140, 255))
            d.polygon([(hx - r * 1.0, hy - r * 0.55), (hx + r * 1.0, hy - r * 0.55), (hx, hy + r * 0.85)], fill=(240, 100, 140, 255))
            E(d, cx + 40, cy - 70, 22, 22, (255, 210, 80, 255), w=4)
            d.arc([hx - 18, hy - 40, hx + 18, hy - 15], 20, 160, fill=(255, 255, 255, 255), width=6)
    if glow:
        x = xs[4]
        for sx, sy, r in ((x - 15, 250, 28), (x + sq + 15, 260, 24), (x + sq / 2, 245, 20), (x + sq + 5, 520, 26)):
            _sparkle(d, sx, sy, r)
    return finish(im, (int(h * W / H), h))


def sheep_hop(eyes="open", m=0, h=400):
    """ep063 funny moment: Lulu (star nightcap) mid-hop over a pillow fence while Pip counts sheep -
    hop arcs under her feet (voice = lulu)."""
    base = lulu_night(eyes=eyes, m=m, h=1000)
    bw, bh = base.size
    big = Image.new("RGBA", (bw + 200, bh + 120), (0, 0, 0, 0))
    big.alpha_composite(base, (100, 0))
    d = ImageDraw.Draw(big)
    for k in range(3):
        r = 120 + k * 50
        d.arc([100 + bw / 2 - r, bh - 40 - r * 0.3, 100 + bw / 2 + r, bh + 60 + r * 0.3], 20, 160, fill=OUT, width=8)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


CHARS.update({
    "pip_wag": dict(fn=pup_wag, kw=dict(mode="wag"), h=0.40 * 1140 / 1000),
    "pip_wiggle": dict(fn=pup_wag, kw=dict(mode="wiggle"), h=0.40 * 1140 / 1000),
    "pip_tailsleep": dict(fn=pup_wag, kw=dict(mode="tailsleep"), h=0.40 * 1140 / 1000),
    "lulu_hop": dict(fn=sheep_hop, kw=dict(), h=0.40 * 1120 / 1000),
    "fam_cal": dict(fn=family_calendar, kw=dict(), h=0.12),
    "fam_cal_glow": dict(fn=family_calendar, kw=dict(glow=True), h=0.12),
    "fam_cal_done": dict(fn=family_calendar, kw=dict(sleeps=0, glow=True), h=0.12),
})
for _k in _RCARD:
    CHARS["rcard_" + _k] = dict(fn=routine_card, kw=dict(kind=_k), h=0.10)
    CHARS["rcard_%s_glow" % _k] = dict(fn=routine_card, kw=dict(kind=_k, glow=True), h=0.10)


# ---------------------------------------------------------------- ep064: Wash Your Paws Song
def _gold_sparkles(d, pts, k=1.0):
    for x, y, r in pts:
        _sparkle(d, x, y, r * k, col=(255, 214, 80, 255))


def pup_sparkle(eyes="open", m=0, h=400):
    """ep064: Pip with pretend golden 'sparkle dirt' on both front paws (Mama's sparkle game; voice = pip)."""
    base = puppy(eyes=eyes, m=m, h=1000)
    bw, bh = base.size
    big = Image.new("RGBA", (bw + 120, bh + 60), (0, 0, 0, 0))
    big.alpha_composite(base, (60, 60))
    d = ImageDraw.Draw(big)
    for px in (60 + bw * 0.30, 60 + bw * 0.70):
        py = 60 + bh * 0.83
        _gold_sparkles(d, [(px - 55, py - 30, 30), (px + 45, py - 55, 24), (px + 10, py + 35, 28), (px - 20, py - 95, 18), (px + 70, py + 10, 16)], k=1.7)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def lamb_sparkle(eyes="open", m=0, h=400):
    """ep064: Lulu after a high-five with sparkly Pip: golden sparkles on her front hoof (voice = lulu)."""
    base = lamb(eyes=eyes, m=m, h=1000)
    bw, bh = base.size
    big = Image.new("RGBA", (bw + 120, bh + 60), (0, 0, 0, 0))
    big.alpha_composite(base, (60, 60))
    d = ImageDraw.Draw(big)
    px, py = 60 + bw * 0.30, 60 + bh * 0.70
    _gold_sparkles(d, [(px - 50, py - 20, 28), (px + 35, py - 45, 22), (px, py + 40, 26), (px - 75, py + 50, 16)], k=1.7)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def sparkles_prop(eyes="open", m=0, h=150):
    """ep064: a little cluster of golden pretend 'sparkle dirt' to lay over anything Pip touched."""
    W, H = 400, 400
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _gold_sparkles(d, [(200, 200, 70), (95, 120, 42), (310, 110, 46), (110, 300, 38), (305, 300, 40), (200, 60, 26), (200, 345, 24)])
    return finish(im, (int(h * W / H), h))


def sparkle_jar(eyes="open", m=0, h=150):
    """ep064: Mama's little jar of pretend golden sparkles (craft glitter, a grown-up holds it)."""
    W, H = 420, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 140, W - 60, H - 20], 70, fill=(225, 240, 255, 200), outline=OUT, width=9)
    for x, y, r in ((150, 330, 30), (260, 380, 36), (190, 450, 28), (290, 470, 24), (130, 420, 20), (230, 280, 22)):
        _sparkle(d, x, y, r)
    d.rounded_rectangle([80, 80, W - 80, 160], 24, fill=(150, 120, 230, 255), outline=OUT, width=9)
    E(d, 150, 250, 10, 12, OUT, w=0); E(d, 270, 250, 10, 12, OUT, w=0)
    d.arc([180, 250, 240, 290], 20, 160, fill=OUT, width=7)
    return finish(im, (int(h * W / H), h))


def soap_bar(eyes="open", m=0, h=150, bubbles=True):
    """ep064: a pink smiley bar of soap (plain, no brand) with a few bubbles."""
    W, H = 600, 440
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([70, 170, W - 70, H - 30], 90, fill=(250, 160, 190, 255), outline=OUT, width=10)
    d.rounded_rectangle([110, 190, W - 200, 230], 20, fill=(255, 210, 225, 255))
    cx, cy = W / 2, 300
    if eyes == "closed":
        d.arc([cx - 90, cy - 30, cx - 50, cy], 200, 340, fill=OUT, width=7)
        d.arc([cx + 50, cy - 30, cx + 90, cy], 200, 340, fill=OUT, width=7)
    else:
        E(d, cx - 70, cy - 15, 13, 16, OUT, w=0); E(d, cx + 70, cy - 15, 13, 16, OUT, w=0)
    d.arc([cx - 35, cy - 5, cx + 35, cy + 40], 20, 160, fill=OUT, width=8)
    E(d, cx - 110, cy + 15, 22, 13, (255, 130, 160, 180), w=0); E(d, cx + 110, cy + 15, 22, 13, (255, 130, 160, 180), w=0)
    if bubbles:
        for x, y, r in ((150, 120, 45), (240, 70, 34), (330, 120, 52), (430, 80, 30), (470, 150, 26)):
            E(d, x, y, r, r, (235, 248, 255, 230), ol=(140, 170, 210, 255), w=5)
            d.arc([x - r * 0.6, y - r * 0.6, x + r * 0.1, y + r * 0.1], 190, 260, fill=(255, 255, 255, 255), width=5)
    return finish(im, (int(h * W / H), h))


_WCARD = {"wet": (130, 200, 245), "soap": (250, 160, 190), "scrub": (190, 165, 240), "rinse": (120, 215, 210), "dry": (255, 200, 110)}


def wash_card(eyes="open", m=0, h=150, kind="wet", glow=False):
    """ep064 paw-washing step cards (Wet, Soap, Scrub, Rinse, Dry): rounded cream card, coloured border,
    a simple picture of two little paws + the step. glow = golden sparkles (step done)."""
    W, H = 600, 720
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = _WCARD[kind] + (255,)
    if glow:
        halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(halo).rounded_rectangle([10, 10, W - 10, H - 10], 70, fill=(255, 230, 120, 170))
        im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(18)))
    d.rounded_rectangle([40, 40, W - 40, H - 40], 60, fill=col, outline=OUT, width=10)
    d.rounded_rectangle([85, 85, W - 85, H - 85], 40, fill=(255, 251, 240, 255), outline=OUT, width=6)
    cx, cy = W / 2, H / 2 + 30
    fur = (240, 196, 120, 255)

    def paw(x, y, s=1.0):
        E(d, x, y, 62 * s, 54 * s, fur, w=7)
        for dx, dy in ((-48, -62), (-16, -80), (16, -80), (48, -62)):
            E(d, x + dx * s, y + dy * s, 17 * s, 19 * s, fur, w=6)
        E(d, x, y + 6 * s, 24 * s, 19 * s, (230, 140, 150, 255), w=0)

    def drop(x, y, r):
        d.polygon([(x, y - r * 1.6), (x + r * 0.85, y - r * 0.2), (x - r * 0.85, y - r * 0.2)], fill=(120, 190, 245, 255))
        E(d, x, y, r, r, (120, 190, 245, 255), w=5)

    def bubble(x, y, r):
        E(d, x, y, r, r, (235, 248, 255, 235), ol=(140, 170, 210, 255), w=5)
        d.arc([x - r * 0.6, y - r * 0.6, x + r * 0.1, y + r * 0.1], 190, 260, fill=(255, 255, 255, 255), width=5)

    if kind == "wet":          # tap pouring water on two paws
        d.rounded_rectangle([cx - 30, 120, cx + 110, 160], 16, fill=(190, 195, 210, 255), outline=OUT, width=6)
        d.rectangle([cx - 30, 150, cx + 5, 190], fill=(190, 195, 210, 255), outline=OUT, width=6)
        d.rectangle([cx - 22, 190, cx - 3, cy - 40], fill=(150, 205, 250, 255))
        paw(cx - 75, cy + 40); paw(cx + 75, cy + 40)
        for x, y in ((cx - 140, cy - 60), (cx + 130, cy - 70), (cx + 30, cy - 30)):
            drop(x, y, 18)
    elif kind == "soap":       # small soap bar + paws
        paw(cx - 75, cy + 60); paw(cx + 75, cy + 60)
        d.rounded_rectangle([cx - 90, cy - 170, cx + 90, cy - 70], 40, fill=(250, 160, 190, 255), outline=OUT, width=7)
        E(d, cx - 30, cy - 125, 6, 7, OUT, w=0); E(d, cx + 30, cy - 125, 6, 7, OUT, w=0)
        d.arc([cx - 14, cy - 120, cx + 14, cy - 100], 20, 160, fill=OUT, width=5)
    elif kind == "scrub":      # paws covered in bubbles + motion arcs
        paw(cx - 75, cy + 30); paw(cx + 75, cy + 30)
        for x, y, r in ((cx - 110, cy - 40, 34), (cx - 40, cy + 10, 30), (cx + 50, cy - 50, 38), (cx + 120, cy + 20, 28),
                        (cx, cy - 120, 26), (cx - 90, cy + 90, 24), (cx + 90, cy + 95, 26), (cx + 140, cy - 120, 20)):
            bubble(x, y, r)
        d.arc([cx - 200, cy - 150, cx - 120, cy - 70], 200, 330, fill=OUT, width=7)
        d.arc([cx + 120, cy - 150, cx + 200, cy - 70], 210, 340, fill=OUT, width=7)
    elif kind == "rinse":      # water streams washing bubbles away
        for x in (cx - 75, cx + 75):
            d.rectangle([x - 10, 120, x + 10, cy - 60], fill=(150, 205, 250, 255))
        paw(cx - 75, cy + 30); paw(cx + 75, cy + 30)
        for x, y in ((cx - 150, cy + 120), (cx + 150, cy + 120), (cx, cy + 150), (cx - 60, cy + 170), (cx + 60, cy + 175)):
            drop(x, y, 15)
        bubble(cx + 170, cy - 110, 20); bubble(cx - 170, cy - 140, 16)
    else:                      # dry: fluffy towel wrapped round the paws
        paw(cx - 60, cy - 40, 0.8); paw(cx + 60, cy - 40, 0.8)
        d.rounded_rectangle([cx - 170, cy - 10, cx + 170, cy + 150], 50, fill=(255, 205, 120, 255), outline=OUT, width=8)
        for k in range(4):
            d.line([(cx - 140 + k * 90, cy + 10), (cx - 120 + k * 90, cy + 130)], fill=(255, 230, 170, 255), width=10)
        _sparkle(d, cx + 160, cy - 130, 26); _sparkle(d, cx - 160, cy - 120, 20)
    d.arc([cx - 30, H - 170, cx + 30, H - 135], 20, 160, fill=OUT, width=6)
    return finish(im, (int(h * W / H), h))


CHARS.update({
    "pip_sparkle": dict(fn=pup_sparkle, kw=dict(), h=0.40 * 1060 / 1000 * 1.0),
    "lulu_sparkle": dict(fn=lamb_sparkle, kw=dict(), h=0.40 * 1060 / 1000),
    "sparkles": dict(fn=sparkles_prop, kw=dict(), h=0.08),
    "sparkle_jar": dict(fn=sparkle_jar, kw=dict(), h=0.08),
    "soap_bar": dict(fn=soap_bar, kw=dict(), h=0.07),
})
for _k in _WCARD:
    CHARS["wcard_" + _k] = dict(fn=wash_card, kw=dict(kind=_k), h=0.10)
    CHARS["wcard_%s_glow" % _k] = dict(fn=wash_card, kw=dict(kind=_k, glow=True), h=0.10)


# ---------------------------------------------------------------- ep065: Pip Puppy and Lulu's Snack Time Manners
FRUIT_RED, FRUIT_YEL, FRUIT_ORA = (235, 80, 85, 255), (255, 220, 90, 255), (255, 160, 60, 255)
FRUIT_GRN, FRUIT_GRN2 = (150, 210, 95, 255), (190, 235, 140, 255)


def _banana(d, cx, cy, s, face=True, eyes="open"):
    """a curved yellow banana (smile shape) centred at cx, cy; s = half length."""
    pts_top, pts_bot = [], []
    for k in range(21):
        t = -1 + 2 * k / 20
        x = cx + t * s
        yc = cy + (t * t) * (-s * 0.32) + s * 0.10
        th = s * 0.26 * (1 - 0.55 * t * t)
        pts_top.append((x, yc - th)); pts_bot.append((x, yc + th))
    d.polygon(pts_top + pts_bot[::-1], fill=FRUIT_YEL, outline=OUT)
    d.line(pts_top, fill=OUT, width=max(4, int(s * 0.04))); d.line(pts_bot, fill=OUT, width=max(4, int(s * 0.04)))
    for p in (pts_top[0], pts_top[-1]):
        E(d, p[0], p[1] + s * 0.06, s * 0.06, s * 0.06, (120, 85, 60, 255), w=0)
    d.line([(cx - s * 0.6, cy - s * 0.02), (cx + s * 0.6, cy - s * 0.02)], fill=(255, 240, 160, 255), width=max(3, int(s * 0.05)))
    if face:
        _face(d, cx, cy + s * 0.08, s * 0.42, eyes)


def _orange(d, cx, cy, r, face=True, eyes="open"):
    E(d, cx, cy, r, r, FRUIT_ORA, w=max(5, int(r * 0.06)))
    for k in range(9):
        a = k * 0.7
        E(d, cx + math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.62, r * 0.03, r * 0.03, (230, 130, 40, 255), w=0)
    E(d, cx - r * 0.42, cy - r * 0.45, r * 0.16, r * 0.1, (255, 205, 140, 255), w=0)
    d.ellipse([cx + r * 0.02, cy - r * 1.18, cx + r * 0.55, cy - r * 0.86], fill=(110, 190, 110, 255), outline=OUT, width=5)
    d.line([cx, cy - r * 0.98, cx + r * 0.02, cy - r * 0.85], fill=(120, 80, 55, 255), width=8)
    if face:
        _face(d, cx, cy + r * 0.1, r * 0.85, eyes)


def _grape(d, x, y, r, col=FRUIT_GRN, half=False):
    if half:   # a grape cut in half by a grown-up: flat side up, pale inside
        d.chord([x - r, y - r * 0.9, x + r, y + r * 1.1], 0, 180, fill=col, outline=OUT, width=4)
        E(d, x, y + r * 0.08, r * 0.86, r * 0.32, (215, 245, 175, 255), ol=OUT, w=3)
    else:
        E(d, x, y, r, r, col, w=4)
        E(d, x - r * 0.35, y - r * 0.35, r * 0.25, r * 0.18, (235, 255, 220, 255), w=0)


def _grape_bunch(d, cx, cy, r, face=True, eyes="open"):
    d.line([cx, cy - r * 3.1, cx + r * 0.3, cy - r * 3.9], fill=(120, 80, 55, 255), width=max(6, int(r * 0.25)))
    d.ellipse([cx + r * 0.3, cy - r * 4.1, cx + r * 1.7, cy - r * 3.3], fill=(110, 190, 110, 255), outline=OUT, width=5)
    rows = [(-2.4, [-1.5, -0.5, 0.5, 1.5]), (-0.9, [-1.0, 0.0, 1.0]), (0.6, [-0.5, 0.5]), (1.9, [0.0])]
    for (ry, xs) in rows:
        for rx in xs:
            _grape(d, cx + rx * r * 1.75, cy + ry * r * 0.95, r)
    if face:
        _face(d, cx, cy - r * 0.9, r * 1.6, eyes)


def _apple_half(d, cx, cy, r, star=True):
    """an apple cut ACROSS: red rim, cream flesh, a five-point seed star in the middle."""
    E(d, cx, cy, r, r * 0.95, FRUIT_RED, w=max(5, int(r * 0.05)))
    E(d, cx, cy, r * 0.86, r * 0.82, (255, 246, 214, 255), ol=(235, 200, 150, 255), w=3)
    if star:
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            rr = r * (0.36 if k % 2 == 0 else 0.15)
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        d.polygon(pts, fill=(245, 225, 170, 255), outline=(200, 160, 100, 255))
        for k in range(5):
            a = -math.pi / 2 + k * 2 * math.pi / 5
            E(d, cx + math.cos(a) * r * 0.24, cy + math.sin(a) * r * 0.24, r * 0.05, r * 0.08, (120, 80, 55, 255), w=0)


def _apple_wedge(d, cx, cy, r, face=True):
    """an apple quarter lying down: red skin curve on the bottom, cream flesh on top (seeds removed)."""
    d.pieslice([cx - r, cy - r * 0.9, cx + r, cy + r * 0.9], 0, 180, fill=FRUIT_RED, outline=OUT, width=max(4, int(r * 0.06)))
    d.pieslice([cx - r * 0.86, cy - r * 0.75, cx + r * 0.86, cy + r * 0.75], 0, 180, fill=(255, 246, 214, 255))
    d.line([cx - r, cy, cx + r, cy], fill=OUT, width=max(4, int(r * 0.06)))
    if face:
        _tiny_face(d, cx, cy + r * 0.32, r * 0.42)


def _board(d, cx, cy, w, h):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], h * 0.3, fill=(225, 175, 120, 255), outline=OUT, width=7)
    d.rounded_rectangle([cx + w / 2 - 6, cy - h * 0.14, cx + w / 2 + h * 0.5, cy + h * 0.14], h * 0.12, fill=(225, 175, 120, 255), outline=OUT, width=7)
    E(d, cx + w / 2 + h * 0.36, cy, h * 0.06, h * 0.06, (160, 115, 80, 255), w=0)
    d.line([cx - w * 0.4, cy - h * 0.2, cx + w * 0.3, cy - h * 0.2], fill=(240, 200, 150, 255), width=5)


def fruit_prop(eyes="open", m=0, h=150, kind="banana"):
    W, H = 520, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == "banana":
        _banana(d, 260, 250, 230, eyes=eyes)
    elif kind == "orange":
        _orange(d, 260, 300, 190, eyes=eyes)
    elif kind == "grapes":
        _grape_bunch(d, 250, 330, 52, eyes=eyes)
    elif kind == "applepiece":
        _apple_wedge(d, 260, 230, 220, face=True)
    return finish(im, (int(h * W / H), h))


def fruit_bowl(eyes="open", m=0, h=150):
    """ep065: a wooden fruit bowl: red apple, yellow banana, orange, green grapes and two blueberries."""
    W, H = 900, 600
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _grape_bunch(d, 640, 330, 38, face=False)
    E(d, 290, 330, 120, 112, FRUIT_RED, w=8)
    d.line([290, 225, 300, 175], fill=(120, 80, 55, 255), width=12)
    d.ellipse([300, 170, 390, 215], fill=(110, 190, 110, 255), outline=OUT, width=5)
    _orange(d, 470, 350, 105, face=False)
    _banana(d, 450, 250, 230, face=False)
    for x in (380, 560):
        E(d, x, 420, 34, 34, (80, 110, 210, 255), w=5)
    d.chord([90, 250, 810, 590], 0, 180, fill=(215, 160, 110, 255), outline=OUT, width=9)
    d.line([110, 420, 790, 420], fill=OUT, width=9)
    for k in range(5):
        d.arc([150 + k * 125, 440, 260 + k * 125, 520], 20, 160, fill=(185, 130, 85, 255), width=6)
    _face(d, 450, 500, 120, eyes)
    return finish(im, (int(h * W / H), h))


def apple_board(eyes="open", m=0, h=150, stage="whole"):
    """ep065: Mama's wooden cutting board (grown-up job). stage whole / halves (cut across: a star inside!) /
    quarters (four pieces, seeds out)."""
    W, H = 1000, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _board(d, 460, 380, 820, 220)
    if stage == "whole":
        d.ellipse([310, 120, 520, 420], fill=FRUIT_RED, outline=OUT, width=8)
        d.ellipse([400, 120, 610, 420], fill=FRUIT_RED, outline=OUT, width=8)
        d.rectangle([380, 140, 540, 400], fill=FRUIT_RED)
        d.line([460, 140, 470, 50], fill=(120, 80, 55, 255), width=14)
        d.ellipse([475, 45, 590, 105], fill=(110, 190, 110, 255), outline=OUT, width=6)
        E(d, 360, 200, 28, 36, (255, 170, 170, 255), w=0)
        _tiny_face(d, 460, 300, 100, eyes)
    elif stage == "halves":
        _apple_half(d, 300, 300, 150)
        _apple_half(d, 640, 300, 150)
        for x, y in ((470, 120), (130, 150), (800, 140)):
            _sparkle(d, x, y, 26)
    else:
        for (x, y) in ((200, 300), (400, 270), (600, 300), (800, 270)):
            _apple_wedge(d, x, y - 60, 120)
    return finish(im, (int(h * W / H), h))


def grape_plate(eyes="open", m=0, h=150, n=6, half=True):
    """ep065: a round blue plate with n grapes (cut in halves by a grown-up = safe for little mouths)."""
    W, H = 900, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    E(d, 450, 300, 420, 95, (150, 200, 245, 255), w=7)
    E(d, 450, 288, 340, 65, (200, 230, 255, 255), w=0)
    slots = [(270, 240), (390, 240), (510, 240), (630, 240), (330, 305), (570, 305)]
    order = [0, 1, 2, 3, 4, 5]
    for k in order[:n]:
        x, y = slots[k]
        _grape(d, x, y - 10, 52, half=half)
    return finish(im, (int(h * W / H), h))


def _pip_canvas(eyes, m, pad_top=150, pad_side=80):
    base = puppy(eyes=eyes, m=m, h=1000)
    bw, bh = base.size
    big = Image.new("RGBA", (bw + pad_side * 2, bh + pad_top), (0, 0, 0, 0))
    big.alpha_composite(base, (pad_side, pad_top))
    return big, ImageDraw.Draw(big), (lambda x: x + pad_side), (lambda y: y + pad_top)


def pup_bananahat(eyes="open", m=0, h=400):
    """ep065: funny - Pip grabbed too fast and the banana flopped onto his head like a hat (voice = pip)."""
    big, d, X, Y = _pip_canvas(eyes, m)
    _banana(d, X(450), Y(120), 250, face=False)
    for (x, y) in ((170, 110), (730, 110)):
        d.arc([X(x) - 40, Y(y) - 40, X(x) + 40, Y(y) + 40], 200, 340, fill=OUT, width=7)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def pup_cheeks(eyes="open", m=0, h=400):
    """ep065: funny - Pip talking with his mouth full: big round puffy cheeks + a few crumbs (voice = pip)."""
    big, d, X, Y = _pip_canvas(eyes, 0)
    fur = (240, 200, 140, 255)
    for sx in (-1, 1):
        E(d, X(450 + sx * 150), Y(530), 120, 100, fur, w=7)
        E(d, X(450 + sx * 165), Y(540), 45, 26, (255, 160, 170, 210), w=0)
    E(d, X(450), Y(540), 120, 90, (253, 242, 225, 255), w=7)
    E(d, X(450), Y(478), 42, 28, (70, 45, 50, 255), w=0)
    E(d, X(440), Y(470), 12, 7, (255, 255, 255, 255), w=0)
    d.line([X(420), Y(565), X(480), Y(565)], fill=OUT, width=8)
    for (x, y) in ((380, 640), (520, 650), (455, 660)):
        E(d, X(x), Y(y), 9, 7, (245, 225, 170, 255), w=3)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def pup_munch(eyes="open", m=0, h=400):
    """ep065: Pip munching an apple piece: paw up with a wedge, 'crunch' zigzags (song action; voice = pip)."""
    big, d, X, Y = _pip_canvas(eyes, m)
    E(d, X(655), Y(650), 62, 72, (236, 190, 125, 255), w=7)
    _apple_wedge(d, X(640), Y(560), 110, face=False)
    for (x, y, s) in ((800, 450, 1), (820, 560, -1)):
        pts = [(X(x) + k * 22, Y(y) + (18 if k % 2 else -18) * s) for k in range(5)]
        d.line(pts, fill=OUT, width=7)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def _snack_nook(W, H, ground, rnd):
    """ep065: Lulu's cosy cottage kitchen snack nook on a snowy afternoon: lemon wall with tiny fruit dots,
    lilac wainscot, round window onto the snowy garden with green gingham curtains, paper-heart garland,
    plate rack with three coloured plates (landscape right), wooden floor and a low snack table with a
    mint gingham cloth front-centre: props stand ON it at y=0.74 landscape (x 0.36-0.64) / y=0.64 vertical.
    Friends beside it (landscape x<=0.24 / >=0.74; vertical 0.17/0.83 scale 0.62)."""
    L = W > H
    im = grad(W, H, (255, 243, 200), (255, 248, 225))
    d = ImageDraw.Draw(im)
    cols = [(240, 120, 120), (255, 175, 90), (150, 210, 110), (140, 170, 240)]
    step = int(W * (0.06 if L else 0.1))
    for j, y in enumerate(range(int(step * 0.6), int(H * ground), step)):
        for i, x in enumerate(range((step // 2) * (j % 2), W + step, step)):
            c = cols[(i + j) % 4]
            E(d, x, y, step * 0.08, step * 0.08, c + (255,), w=0)
            d.line([x, y - step * 0.08, x + step * 0.04, y - step * 0.15], fill=(120, 170, 90), width=3)
    wy = H * (ground - (0.17 if L else 0.11))
    d.rectangle([0, wy, W, H * ground], fill=(215, 200, 240))
    for k in range(0, W, int(W * (0.035 if L else 0.06))):
        d.line([k, wy, k, H * ground], fill=(195, 180, 225), width=3)
    d.rectangle([0, wy - 8, W, wy + 6], fill=(255, 252, 244), outline=OUT, width=3)
    # round window with the snowy garden
    cx, cy = W * 0.5, H * (0.32 if L else 0.27)
    r = H * (0.19 if L else 0.13) if L else W * 0.24
    sw2 = int(r * 2)
    sky = grad(sw2, sw2, (165, 200, 245), (240, 228, 245))
    sd = ImageDraw.Draw(sky)
    hills(sd, sw2, sw2, 0.66, 0.08, (246, 248, 255), 6)
    sd.rectangle([0, sw2 * 0.78, sw2, sw2], fill=(250, 252, 255))
    for (px, s) in ((0.22, 0.34), (0.80, 0.28)):
        bx, base = sw2 * px, sw2 * 0.80
        for j in range(3):
            yy = base - sw2 * s * (0.25 + j * 0.28)
            ww = sw2 * s * (0.36 - j * 0.09)
            sd.polygon([(bx - ww, yy + sw2 * s * 0.18), (bx + ww, yy + sw2 * s * 0.18), (bx, yy - sw2 * s * 0.2)], fill=(110, 170, 140))
            sd.polygon([(bx - ww * 0.6, yy - sw2 * s * 0.02), (bx + ww * 0.6, yy - sw2 * s * 0.02), (bx, yy - sw2 * s * 0.2)], fill=(255, 255, 255))
    for i in range(40):
        x, y = rnd.uniform(0, sw2), rnd.uniform(0, sw2 * 0.9)
        rr = rnd.uniform(3, 6)
        sd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255))
    mask = Image.new("L", (sw2, sw2), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, sw2 - 1, sw2 - 1], fill=255)
    d.ellipse([cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18], fill=(255, 250, 240), outline=OUT, width=6)
    im.paste(sky, (int(cx - r), int(cy - r)), mask)
    d = ImageDraw.Draw(im)
    d.line([(cx, cy - r), (cx, cy + r)], fill=(255, 250, 240), width=12)
    d.line([(cx - r, cy), (cx + r, cy)], fill=(255, 250, 240), width=12)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=OUT, width=4)
    # gingham curtains
    for sx in (-1, 1):
        x0 = cx + sx * (r + 10)
        x1 = cx + sx * (r + W * (0.07 if L else 0.10))
        xa, xb = min(x0, x1), max(x0, x1)
        ytop, ybot = cy - r - H * 0.04, cy + r + H * 0.03
        d.rectangle([xa, ytop, xb, ybot], fill=(200, 235, 190), outline=OUT, width=4)
        gs = (xb - xa) / 4
        for k in range(4):
            d.rectangle([xa + k * gs + gs * 0.3, ytop + 4, xa + k * gs + gs * 0.7, ybot - 4], fill=(165, 215, 150))
        for k in range(int((ybot - ytop) / gs)):
            d.rectangle([xa + 4, ytop + k * gs + gs * 0.3, xb - 4, ytop + k * gs + gs * 0.7], fill=(175, 222, 160))
        d.ellipse([xa + (xb - xa) * 0.2, cy + r * 0.2, xb - (xb - xa) * 0.2, cy + r * 0.35], fill=(240, 120, 140), outline=OUT, width=3)
    d.rounded_rectangle([cx - W * (0.2 if L else 0.36), cy - r - H * 0.06, cx + W * (0.2 if L else 0.36), cy - r - H * 0.04], 6,
                        fill=(205, 150, 105), outline=OUT, width=3)
    # paper-heart garland across the top
    gy = H * (0.035 if L else 0.05)
    pts = [(x, gy + math.sin(x / W * math.pi) * H * 0.02) for x in range(0, W + 1, 20)]
    d.line(pts, fill=(150, 110, 90), width=4)
    nf = 11 if L else 6
    hc = [(255, 140, 160), (255, 200, 90), (160, 210, 120), (150, 180, 245)]
    for k in range(nf):
        fx = W * (k + 0.5) / nf
        fy = gy + math.sin(fx / W * math.pi) * H * 0.02 + H * 0.02
        s = H * (0.016 if L else 0.011)
        d.polygon([(fx - s * 1.1, fy - s * 0.3), (fx, fy + s * 1.2), (fx + s * 1.1, fy - s * 0.3)], fill=hc[k % 4], outline=OUT)
        E(d, fx - s * 0.55, fy - s * 0.35, s * 0.6, s * 0.55, hc[k % 4] + (255,), w=0)
        E(d, fx + s * 0.55, fy - s * 0.35, s * 0.6, s * 0.55, hc[k % 4] + (255,), w=0)
    if L:
        # plate rack (right) and a jar shelf (left)
        sx0, sx1, sy = W * 0.80, W * 0.97, H * 0.42
        d.rounded_rectangle([sx0, sy, sx1, sy + 18], 6, fill=(205, 150, 105), outline=OUT, width=4)
        for j, c in enumerate(((240, 130, 150), (255, 200, 90), (140, 190, 240))):
            px = sx0 + (sx1 - sx0) * (0.2 + j * 0.3)
            E(d, px, sy - H * 0.065, H * 0.065, H * 0.065, c + (255,), w=5)
            E(d, px, sy - H * 0.065, H * 0.04, H * 0.04, (255, 252, 244, 255), w=0)
        jx0, jx1, jy = W * 0.03, W * 0.20, H * 0.40
        d.rounded_rectangle([jx0, jy, jx1, jy + 18], 6, fill=(205, 150, 105), outline=OUT, width=4)
        for j, c in enumerate(((255, 200, 120), (240, 140, 140), (200, 170, 235))):
            jx = jx0 + (jx1 - jx0) * (0.2 + j * 0.3)
            d.rounded_rectangle([jx - W * 0.022, jy - H * 0.10, jx + W * 0.022, jy], 14, fill=(235, 245, 255), outline=OUT, width=4)
            d.rounded_rectangle([jx - W * 0.018, jy - H * 0.06, jx + W * 0.018, jy - 6], 10, fill=c)
            d.rectangle([jx - W * 0.024, jy - H * 0.115, jx + W * 0.024, jy - H * 0.095], fill=(240, 120, 140), outline=OUT, width=3)
    # floor
    d.rectangle([0, H * ground, W, H], fill=(230, 190, 145))
    for k in range(1, 6):
        yy = H * ground + (H - H * ground) * k / 6
        d.line([(0, yy), (W, yy)], fill=(210, 168, 125), width=3)
    # snack table with a mint gingham cloth
    ty = H * (0.74 if L else 0.64)
    tx0, tx1 = W * (0.33 if L else 0.18), W * (0.67 if L else 0.82)
    for lgx in (tx0 + 40, tx1 - 40):
        d.rectangle([lgx - 14, ty, lgx + 14, H * (ground + 0.08)], fill=(185, 130, 90), outline=OUT, width=4)
    cl = H * (0.075 if L else 0.05)
    d.rounded_rectangle([tx0, ty - 6, tx1, ty + cl], 10, fill=(240, 252, 245), outline=OUT, width=5)
    cs = (tx1 - tx0) / 16
    for k in range(16):
        if k % 2 == 0:
            d.rectangle([tx0 + k * cs + 3, ty - 2, tx0 + (k + 1) * cs, ty + cl - 3], fill=(170, 225, 200))
    d.rectangle([tx0 + 3, ty + cl * 0.35, tx1 - 3, ty + cl * 0.65], fill=(190, 235, 215))
    for k in range(16):
        d.chord([tx0 + k * cs, ty + cl - cs * 0.4, tx0 + (k + 1) * cs, ty + cl + cs * 0.4], 0, 180,
                fill=(170, 225, 200) if k % 2 == 0 else (240, 252, 245), outline=OUT, width=3)
    return im


_background_base_ep065 = background


def background(kind, W, H):
    if kind == "snack_nook":
        return _snack_nook(W, H, 0.86 if W > H else 0.74, random.Random(65)), None, []
    return _background_base_ep065(kind, W, H)


CHARS.update({
    "banana": dict(fn=fruit_prop, kw=dict(kind="banana"), h=0.07),
    "orange_fruit": dict(fn=fruit_prop, kw=dict(kind="orange"), h=0.07),
    "apple_piece": dict(fn=fruit_prop, kw=dict(kind="applepiece"), h=0.07),
    "grapes": dict(fn=fruit_prop, kw=dict(kind="grapes"), h=0.08),
    "fruit_bowl": dict(fn=fruit_bowl, kw=dict(), h=0.09),
    "apple_board": dict(fn=apple_board, kw=dict(stage="whole"), h=0.09),
    "apple_halves": dict(fn=apple_board, kw=dict(stage="halves"), h=0.09),
    "apple_quarters": dict(fn=apple_board, kw=dict(stage="quarters"), h=0.09),
    "pip_bananahat": dict(fn=pup_bananahat, kw=dict(), h=0.40 * 1150 / 1000),
    "pip_cheeks": dict(fn=pup_cheeks, kw=dict(), h=0.40 * 1150 / 1000),
    "pip_munch": dict(fn=pup_munch, kw=dict(), h=0.40 * 1150 / 1000),
})
for _n in range(7):
    CHARS["gplate%d" % _n] = dict(fn=grape_plate, kw=dict(n=_n), h=0.09)


# ---------------------------------------------------------------- ep066: Penny Penguin (new friend)
PG_BLACK = (52, 60, 92, 255)      # soft navy-black (cartoon, not harsh)
PG_WHITE = (255, 253, 248, 255)
PG_ORANGE = (255, 170, 60, 255)
PG_PINK = (255, 150, 185, 255)


def _pg_motion(d, cx, cy, s=1.0, sides=(-1, 1)):
    for sx in sides:
        for k in range(2):
            r = (70 + k * 40) * s
            x = cx + sx * (330 + k * 40) * s
            d.arc([x - r, cy - r, x + r, cy + r], (300 if sx > 0 else 120), (60 if sx > 0 else 240), fill=OUT, width=7)


def penguin(eyes="open", m=0, h=400, pose="down", wiggle=False, snowy=False):
    """ep066 NEW FRIEND Penny Penguin: a round little penguin with a soft navy back, a big white heart-shaped
    face + tummy, orange beak and feet, pink cheeks and a pink bow. pose: "down" (flippers at her sides),
    "out" (flippers out wide = waddle), "up" (flippers up = flap). wiggle=True adds wiggle lines (twist)."""
    W, H = 1000, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = 500
    # feet
    for sx in (-1, 1):
        fx = cx + sx * 95
        d.polygon([(fx - 75, 975), (fx + 75, 975), (fx + 55, 925), (fx, 905), (fx - 55, 925)], fill=PG_ORANGE, outline=OUT)
        d.line([(fx - 75, 975), (fx + 75, 975), (fx + 55, 925), (fx, 905), (fx - 55, 925), (fx - 75, 975)], fill=OUT, width=7, joint="curve")
    # flippers (behind the body when down)
    def flipper(side, ang):
        fl = Image.new("RGBA", (260, 420), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fl)
        fd.ellipse([40, 20, 220, 400], fill=PG_BLACK, outline=OUT, width=7)
        fd.ellipse([95, 300, 170, 385], fill=(80, 90, 130, 255))
        fl = fl.rotate(ang * side, resample=Image.BICUBIC, expand=True)
        return fl
    if pose == "down":
        for sx in (-1, 1):
            f = flipper(sx, 18)
            im.alpha_composite(f, (int(cx + sx * 240 - f.width / 2), 520))
    d = ImageDraw.Draw(im)
    E(d, cx, 640, 265, 300, PG_BLACK)            # body
    E(d, cx, 690, 190, 240, PG_WHITE, w=0)       # tummy
    E(d, cx, 330, 225, 205, PG_BLACK)            # head
    # white heart-shaped face
    E(d, cx - 75, 350, 115, 125, PG_WHITE, w=0)
    E(d, cx + 75, 350, 115, 125, PG_WHITE, w=0)
    d.polygon([(cx - 175, 400), (cx + 175, 400), (cx, 520)], fill=PG_WHITE)
    if pose in ("out", "up"):
        for sx in (-1, 1):
            f = flipper(sx, 75 if pose == "out" else 150)
            im.alpha_composite(f, (int(cx + sx * 300 - f.width / 2), 430 if pose == "out" else 300))
        d = ImageDraw.Draw(im)
    for sx in (-1, 1):
        eye(d, cx + sx * 75, 340, 40, eyes)
    cheeks(im, [(cx - 130, 420), (cx + 130, 420)], 45, 26)
    d = ImageDraw.Draw(im)
    # beak (opens when talking)
    op = [0, 18, 34][min(m, 2)]
    d.polygon([(cx - 48, 410), (cx + 48, 410), (cx, 455)], fill=PG_ORANGE, outline=OUT)
    d.line([(cx - 48, 410), (cx + 48, 410), (cx, 455), (cx - 48, 410)], fill=OUT, width=6)
    if op:
        d.polygon([(cx - 40, 418 + op), (cx + 40, 418 + op), (cx, 455 + op)], fill=(240, 140, 40, 255), outline=OUT)
        E(d, cx, 432 + op / 2, 20, op / 2 + 4, (160, 60, 80, 255), w=0)
    # pink bow on her head
    for sx in (-1, 1):
        d.polygon([(cx + 120, 150), (cx + 120 + sx * 95, 95), (cx + 120 + sx * 95, 205)], fill=PG_PINK, outline=OUT)
        d.line([(cx + 120, 150), (cx + 120 + sx * 95, 95), (cx + 120 + sx * 95, 205), (cx + 120, 150)], fill=OUT, width=6)
    E(d, cx + 120, 150, 30, 30, (255, 120, 165, 255), w=6)
    if wiggle:
        _pg_motion(d, cx, 650, 1.0)
        for (x, y) in ((cx - 380, 330), (cx + 380, 330)):
            for k in range(4):
                d.line([(x + (k % 2) * 24 - 12, y + k * 40), (x - (k % 2) * 24 + 12, y + k * 40 + 40)], fill=OUT, width=7)
    if pose == "up":
        for sx in (-1, 1):
            for k in range(3):
                x0 = cx + sx * (420 + k * 10)
                d.line([(x0, 200 + k * 60), (x0 + sx * 60, 180 + k * 60)], fill=OUT, width=7)
    if snowy:
        for (x, y, rx, ry) in ((cx - 40, 135, 110, 40), (cx - 90, 120, 55, 32), (cx + 10, 125, 55, 30)):
            E(d, x, y, rx, ry, (255, 255, 255, 255), w=5)
    return finish(im, (int(h * W / H), h))


def penguin_slide(eyes="open", m=0, h=300, spray=True):
    """ep066: Penny tobogganing - lying on her white tummy, flippers swept back, sliding RIGHT (downhill),
    whoosh lines + snow spray behind. Wide canvas (2:1)."""
    W, H = 1600, 800
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if spray:
        for (x, y, r) in ((150, 640, 40), (220, 580, 28), (110, 560, 22), (260, 660, 30), (60, 650, 26)):
            E(d, x, y, r, r, (255, 255, 255, 255), w=5)
        for k in range(3):
            y = 470 + k * 70
            d.line([(170 - k * 30, y), (400 - k * 30, y)], fill=OUT, width=8)
    # feet trailing at the back
    for dy in (-30, 40):
        d.polygon([(330, 600 + dy), (420, 560 + dy), (420, 640 + dy)], fill=PG_ORANGE, outline=OUT)
    E(d, 820, 600, 420, 170, PG_BLACK)          # body (horizontal)
    E(d, 840, 655, 360, 105, PG_WHITE, w=0)     # tummy underneath
    # flipper swept back
    d.polygon([(760, 520), (480, 470), (500, 540), (740, 590)], fill=PG_BLACK, outline=OUT)
    d.line([(760, 520), (480, 470), (500, 540), (740, 590)], fill=OUT, width=7)
    cx, cy = 1260, 470                           # head, looking forward
    E(d, cx, cy, 200, 185, PG_BLACK)
    E(d, cx + 30, cy + 20, 150, 145, PG_WHITE, w=0)
    eye(d, cx + 10, cy - 10, 36, eyes)
    eye(d, cx + 110, cy - 10, 36, eyes)
    cheeks(im, [(cx - 40, cy + 60), (cx + 160, cy + 60)], 40, 22)
    d = ImageDraw.Draw(im)
    op = [0, 16, 30][min(m, 2)]
    d.polygon([(cx + 150, cy + 40), (cx + 250, cy + 70 + op / 2), (cx + 150, cy + 100 + op)], fill=PG_ORANGE, outline=OUT)
    d.line([(cx + 150, cy + 40), (cx + 250, cy + 70 + op / 2), (cx + 150, cy + 100 + op), (cx + 150, cy + 40)], fill=OUT, width=6)
    # pink bow
    for sx in (-1, 1):
        d.polygon([(cx - 40, cy - 170), (cx - 40 + sx * 85, cy - 220), (cx - 40 + sx * 85, cy - 120)], fill=PG_PINK)
        d.line([(cx - 40, cy - 170), (cx - 40 + sx * 85, cy - 220), (cx - 40 + sx * 85, cy - 120), (cx - 40, cy - 170)], fill=OUT, width=6)
    E(d, cx - 40, cy - 170, 26, 26, (255, 120, 165, 255), w=6)
    return finish(im, (int(h * W / H), h))


def _pip_cosy_canvas(eyes, m, pad_top=150, pad_side=200):
    base = puppy(eyes=eyes, m=m, h=1000, costume="cosy")
    bw, bh = base.size
    big = Image.new("RGBA", (bw + pad_side * 2, bh + pad_top), (0, 0, 0, 0))
    big.alpha_composite(base, (pad_side, pad_top))
    return big, ImageDraw.Draw(big), (lambda x: x + pad_side), (lambda y: y + pad_top)


def _pup_arm(d, x0, y0, x1, y1, mitt=(255, 215, 90, 255)):
    fur = (236, 190, 125, 255)
    d.line([(x0, y0), (x1, y1)], fill=OUT, width=84)
    d.line([(x0, y0), (x1, y1)], fill=fur, width=68)
    E(d, x1, y1, 50, 46, mitt, w=7)


def pup_waddle(eyes="open", m=0, h=400):
    """ep066: Pip (cosy outfit) trying to waddle like a penguin: arms stuck out stiff to the sides + sway arcs (voice = pip)."""
    big, d, X, Y = _pip_cosy_canvas(eyes, m)
    for sx in (-1, 1):
        _pup_arm(d, X(450 + sx * 170), Y(700), X(450 + sx * 340), Y(760))
    _pg_motion(d, X(450), Y(860), 0.9)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def pup_flipper(eyes="open", m=0, h=400):
    """ep066: Pip flapping his arms like penguin flippers: arms up + flap lines (song action; voice = pip)."""
    big, d, X, Y = _pip_cosy_canvas(eyes, m)
    for sx in (-1, 1):
        x1, y1 = X(450 + sx * 360), Y(500)
        _pup_arm(d, X(450 + sx * 170), Y(700), x1, y1)
        for k in range(3):
            d.line([(x1 + sx * 70, y1 - 60 + k * 50), (x1 + sx * 130, y1 - 80 + k * 50)], fill=OUT, width=7)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def pup_penguinhat(eyes="open", m=0, h=400):
    """ep066 funny: Pip after his waddle-wobble flop - a big lump of snow on his hat AND his scarf twisted round
    like a penguin bib (voice = pip)."""
    big, d, X, Y = _pip_cosy_canvas(eyes, m)
    for (x, y, rx, ry) in ((450, 95, 210, 80), (360, 70, 100, 60), (540, 75, 100, 55), (450, 40, 80, 45)):
        E(d, X(x), Y(y), rx, ry, (255, 255, 255, 255), w=6)
    for (x, y) in ((250, 160), (660, 150)):
        E(d, X(x), Y(y), 22, 22, (255, 255, 255, 255), w=4)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


_background_base_ep066 = background


def background(kind, W, H):
    return _background_base_ep066(kind, W, H)


CHARS.update({
    "penny": dict(fn=penguin, kw=dict(), h=0.30),
    "penny_waddle": dict(fn=penguin, kw=dict(pose="out"), h=0.30),
    "penny_flap": dict(fn=penguin, kw=dict(pose="up"), h=0.30),
    "penny_wiggle": dict(fn=penguin, kw=dict(pose="out", wiggle=True), h=0.30),
    "penny_snowy": dict(fn=penguin, kw=dict(snowy=True), h=0.30),
    "penny_slide": dict(fn=penguin_slide, kw=dict(), h=0.16),
    "penny_lie": dict(fn=penguin_slide, kw=dict(spray=False), h=0.16),
    "pip_waddle": dict(fn=pup_waddle, kw=dict(), h=0.40 * 1150 / 1000),
    "pip_flipper": dict(fn=pup_flipper, kw=dict(), h=0.40 * 1150 / 1000),
    "pip_penguinhat": dict(fn=pup_penguinhat, kw=dict(), h=0.40 * 1150 / 1000),
})


# ---------------------------------------------------------------- ep067: Pajama Muddle Bedtime
PJ_MINT = (170, 225, 200, 255)
PJ_MOON = (255, 225, 110, 255)
PJ_BTN = [(240, 95, 100, 255), (255, 205, 75, 255), (100, 160, 240, 255), (120, 200, 130, 255), (255, 150, 190, 255)]


def _pj_moons(d, pts, r=20, bg=PJ_MINT):
    for (x, y) in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=PJ_MOON)
        d.ellipse([x - r * 0.4, y - r * 1.3, x + r * 1.4, y + r * 0.5], fill=bg)


def _pj_shirt(d, cx, top, s=1.0, buttons=5, flat=True):
    """Pip's mint moon pajama top laid flat: body, two sleeves, round collar, 5 coloured buttons down the front.
    buttons = how many are done up (the rest show an empty buttonhole and the front flap open a little)."""
    w = max(3, int(8 * s))
    bw, bh = 190 * s, 330 * s
    # sleeves (slanting out and down)
    for sx in (-1, 1):
        pts = [(cx + sx * bw * 0.85, top + 20 * s), (cx + sx * (bw + 190 * s), top + 170 * s),
               (cx + sx * (bw + 120 * s), top + 250 * s), (cx + sx * bw * 0.95, top + 150 * s)]
        d.polygon(pts, fill=PJ_MINT, outline=OUT, width=w)
        d.line([pts[1], pts[2]], fill=(255, 255, 255, 255), width=int(18 * s))
        d.line([pts[1], pts[2]], fill=OUT, width=w)
    d.rounded_rectangle([cx - bw, top, cx + bw, top + bh], int(50 * s), fill=PJ_MINT, outline=OUT, width=w)
    _pj_moons(d, [(cx - 110 * s, top + 110 * s), (cx + 115 * s, top + 190 * s), (cx - 120 * s, top + 260 * s), (cx + 105 * s, top + 80 * s)], 20 * s)
    # collar
    d.chord([cx - 85 * s, top - 45 * s, cx + 85 * s, top + 60 * s], 0, 180, fill=(255, 255, 255, 255), outline=OUT, width=w)
    d.chord([cx - 60 * s, top - 40 * s, cx + 60 * s, top + 35 * s], 0, 180, fill=(205, 240, 225, 255))
    # front opening + buttons
    if buttons < 5:
        y0 = top + 60 * s + buttons * 54 * s
        d.polygon([(cx, y0 - 10 * s), (cx - 18 * s, top + bh), (cx + 18 * s, top + bh)], fill=(240, 200, 140, 255), outline=OUT)
    d.line([(cx, top + 50 * s), (cx, top + bh - 10 * s)], fill=OUT, width=max(2, int(5 * s)))
    for k in range(5):
        y = top + 80 * s + k * 54 * s
        if k < buttons:
            E(d, cx, y, 22 * s, 22 * s, PJ_BTN[k], w=max(2, int(5 * s)))
            for ox in (-7, 7):
                E(d, cx + ox * s, y, 4 * s, 4 * s, OUT, w=0)
        else:
            d.line([(cx - 14 * s, y), (cx + 14 * s, y)], fill=OUT, width=max(2, int(6 * s)))


def pj_top(eyes="open", m=0, h=150, buttons=5, glow=False, loose=False):
    """ep067 prop: Pip's pajama top laid flat with 0-5 coloured buttons done up (red, yellow, blue, green, pink
    from the top). glow = golden sparkles (all done). loose = the five buttons float beside it (counting)."""
    W, H = 900, 500
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _pj_shirt(d, 450, 70, 1.0, buttons)
    if glow:
        for (x, y, r) in ((110, 60, 34), (800, 70, 30), (90, 430, 26), (820, 420, 32), (640, 470, 24)):
            _sparkle(d, x, y, r)
    return finish(im, (int(h * W / H), h))


def pj_bottoms(eyes="open", m=0, h=150):
    """ep067 prop: Pip's mint moon pajama bottoms (two legs, white cuffs, a soft waistband)."""
    W, H = 520, 620
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(110, 90), (410, 90), (450, 560), (290, 560), (260, 250), (230, 560), (70, 560)], fill=PJ_MINT, outline=OUT, width=8)
    d.rounded_rectangle([100, 50, 420, 110], 24, fill=(205, 240, 225, 255), outline=OUT, width=8)
    for x0, x1 in ((70, 230), (290, 450)):
        d.rounded_rectangle([x0 - 4, 540, x1 + 4, 590], 18, fill=(255, 255, 255, 255), outline=OUT, width=8)
    _pj_moons(d, [(160, 220), (360, 260), (150, 420), (380, 450)], 22)
    return finish(im, (int(h * W / H), h))


def pup_pjhead(eyes="open", m=0, h=400):
    """ep067 funny/hook: Pip (no pajamas yet) has pulled his pajama top on over his HEAD like a floppy hat -
    the empty sleeves dangle down beside his face like extra-long ears (voice = pip)."""
    big, d, X, Y = _pip_canvas(eyes, m, pad_top=220, pad_side=120)
    # sleeves hanging down over the ears like extra-long floppy ears
    for sx in (-1, 1):
        x0, x1 = X(450 + sx * 220), X(450 + sx * 285)
        d.line([(x0, Y(170)), (x1, Y(640))], fill=OUT, width=176)
        d.line([(x0, Y(170)), (x1, Y(640))], fill=PJ_MINT, width=160)
        d.rounded_rectangle([x1 - 84, Y(620), x1 + 84, Y(690)], 24, fill=(255, 255, 255, 255), outline=OUT, width=8)
        _pj_moons(d, [(int((x0 + x1) / 2), Y(420))], 22)
    # shirt body sits on top of the head
    d.rounded_rectangle([X(200), Y(-150), X(700), Y(250)], 120, fill=PJ_MINT, outline=OUT, width=8)
    _pj_moons(d, [(X(300), Y(-40)), (X(600), Y(20)), (X(430), Y(150))], 22)
    d.line([(X(450), Y(-120)), (X(450), Y(230))], fill=OUT, width=5)
    for k in range(3):
        E(d, X(450), Y(-60 + k * 90), 18, 18, PJ_BTN[k], w=5)
    d.arc([X(320), Y(190), X(580), Y(290)], 0, 180, fill=(255, 255, 255, 255), width=18)
    # little 'huh?' wobble lines
    for (x, y) in ((140, 80), (760, 80)):
        d.arc([X(x) - 40, Y(y) - 40, X(x) + 40, Y(y) + 40], 200, 340, fill=OUT, width=7)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def pup_pjarms(eyes="open", m=0, h=400):
    """ep067 funny: Pip in his pajama top with the pajama BOTTOMS pulled onto his arms - two long mint legs
    sticking out sideways with floppy empty ends (voice = pip)."""
    base = puppy(eyes=eyes, m=m, h=1000, costume="pajamas")
    bw, bh = base.size
    ps = 300
    big = Image.new("RGBA", (bw + ps * 2, bh + 60), (0, 0, 0, 0))
    big.alpha_composite(base, (ps, 60))
    d = ImageDraw.Draw(big)
    X = lambda x: x + ps
    Y = lambda y: y + 60
    for sx in (-1, 1):
        x0, y0 = X(450 + sx * 160), Y(720)
        x1, y1 = X(450 + sx * 520), Y(640)
        d.line([(x0, y0), (x1, y1)], fill=OUT, width=124)
        d.line([(x0, y0), (x1, y1)], fill=PJ_MINT, width=108)
        # floppy empty end
        E(d, x1 + sx * 30, y1 + 60, 58, 80, PJ_MINT, w=8)
        d.rounded_rectangle([x1 + sx * 30 - 62, y1 + 120, x1 + sx * 30 + 62, y1 + 160], 16, fill=(255, 255, 255, 255), outline=OUT, width=7)
        _pj_moons(d, [(int((x0 + x1) / 2), int((y0 + y1) / 2))], 20)
        for k in range(2):
            d.arc([x1 + sx * 110 - 50, y1 - 30 + k * 60 - 50, x1 + sx * 110 + 50, y1 - 30 + k * 60 + 50],
                  (300 if sx > 0 else 120), (60 if sx > 0 else 240), fill=OUT, width=7)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def teddy_sock(eyes="closed", m=0, h=150):
    """ep067 twist: Teddy fast asleep INSIDE Pip's missing blue star sock, like a little sleeping bag (z z)."""
    W, H = 520, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _teddy(d, 250, 520, 0.95, eyes="closed")
    C = (100, 160, 240, 255)
    # the sock as a sleeping bag: blue sack from the shoulders down, white ribbed cuff, star pattern, white toe
    d.rounded_rectangle([105, 310, 400, 550], 90, fill=C, outline=OUT, width=8)
    E(d, 330, 470, 75, 70, (255, 252, 246, 255), w=0)
    d.arc([250, 395, 405, 545], 300, 90, fill=OUT, width=8)
    d.rounded_rectangle([95, 280, 410, 350], 26, fill=(255, 252, 246, 255), outline=OUT, width=8)
    for xx in range(125, 400, 28):
        d.line([(xx, 292), (xx, 338)], fill=(225, 225, 235, 255), width=6)
    for (x, y) in ((170, 410), (250, 470), (200, 510)):
        d.polygon(star_pts(x, y, 28), fill=(255, 225, 95, 255))
    for sx in (-1, 1):
        E(d, 250 + sx * 60, 300, 32, 26, (196, 140, 96, 255), w=6)
    for k, (sz, ox, oy) in enumerate(((26, 0, 0), (34, 40, -55), (44, 90, -125))):
        x, y = 390 + ox, 170 + oy
        d.line([(x, y), (x + sz, y), (x, y + sz), (x + sz, y + sz)], fill=(120, 140, 210, 255), width=8)
    return finish(im, (int(h * W / H), h))


CHARS.update({
    "pip_pjhead": dict(fn=pup_pjhead, kw=dict(), h=0.40 * 1220 / 1000),
    "pip_pjarms": dict(fn=pup_pjarms, kw=dict(), h=0.40 * 1060 / 1000),
    "pj_bottoms": dict(fn=pj_bottoms, kw=dict(), h=0.12),
    "teddy_sock": dict(fn=teddy_sock, kw=dict(), h=0.12),
    "pj_top_glow": dict(fn=pj_top, kw=dict(buttons=5, glow=True), h=0.12),
})
for _n in range(6):
    CHARS["pj_top%d" % _n] = dict(fn=pj_top, kw=dict(buttons=_n), h=0.12)


# ---------------------------------------------------------------- ep068: Pip Puppy and Lulu's Breakfast Song
OAT_COL = (250, 228, 186, 255)


def oat_bowl(eyes="open", m=0, h=150, n=5, steam="warm", smile=False):
    """ep068: Pip's sky-blue breakfast bowl of porridge with `n` (0-5) banana slices in a row on top; each
    spoonful takes one slice and the porridge gets lower. n=0 = empty bowl showing the smiley sun painted
    inside (twist / countdown payoff). steam: 'hot' (big wavy steam = too hot, wait and blow), 'warm' (one
    tiny wisp = just warm) or 'none'."""
    W, H = 1000, 780
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if steam == "hot" and n > 0:
        for k in range(4):
            x = 320 + k * 120
            d.arc([x - 45, 20, x + 45, 150], 100, 260, fill=(255, 255, 255, 235), width=16)
            d.arc([x - 45, 130, x + 45, 260], 280, 80, fill=(255, 255, 255, 235), width=16)
    elif steam == "warm" and n > 0:
        x = 500
        d.arc([x - 30, 160, x + 30, 240], 100, 260, fill=(255, 255, 255, 200), width=9)
        d.arc([x - 30, 225, x + 30, 300], 280, 80, fill=(255, 255, 255, 200), width=9)
    d.chord([60, 180, 940, 780], 0, 180, fill=(140, 200, 245, 255), outline=OUT, width=10)
    for i in range(5):
        hx = 250 + i * 125
        E(d, hx, 640, 22, 22, (255, 255, 255, 255), w=0)
    E(d, 500, 470, 440, 92, (200, 230, 252, 255), w=10)
    if n > 0:
        f = 0.55 + 0.09 * n
        E(d, 500, 478, 410 * f, 74 * f, OAT_COL, ol=(225, 195, 150, 255), w=4)
        for k in range(n):
            x = 500 + (k - (n - 1) / 2) * 105 * f
            E(d, x, 470, 40, 20, (255, 240, 160, 255), ol=(220, 190, 90, 255), w=4)
            E(d, x, 470, 9, 5, (230, 200, 110, 255), w=0)
    else:
        E(d, 500, 476, 70, 40, (255, 214, 80, 255), ol=(230, 160, 60, 255), w=4)
        for a in range(0, 360, 40):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.line([500 + ca * 85, 476 + sa * 50, 500 + ca * 120, 476 + sa * 70], fill=(255, 190, 70, 255), width=8)
        E(d, 478, 468, 7, 8, (90, 60, 60, 255), w=0)
        E(d, 522, 468, 7, 8, (90, 60, 60, 255), w=0)
        d.arc([480, 470, 520, 498], 20, 160, fill=(90, 60, 60, 255), width=5)
        if smile:
            for (x, y) in ((250, 380), (760, 360), (380, 300), (640, 300)):
                _sparkle(d, x, y, 34)
    d.line([(820, 150), (720, 450)], fill=(255, 180, 90, 255), width=26)
    d.line([(820, 150), (720, 450)], fill=OUT, width=4)
    E(d, 825, 140, 30, 22, (255, 180, 90, 255), w=4)
    return finish(im, (int(h * W / H), h))


def _toast_slice(d, cx, cy, s, face=True, bite=False, tri=None):
    """Golden toast slice centred at (cx, cy), size s (half width). tri = 'l'/'r' for a triangle half."""
    crust, inner = (200, 130, 60, 255), (250, 205, 120, 255)
    if tri is None:
        pts = [(cx - s, cy + s), (cx - s, cy - s * 0.6), (cx - s * 0.75, cy - s * 1.05), (cx, cy - s * 1.15),
               (cx + s * 0.75, cy - s * 1.05), (cx + s, cy - s * 0.6), (cx + s, cy + s)]
        d.polygon(pts, fill=crust, outline=OUT)
        d.line(pts + [pts[0]], fill=OUT, width=max(3, int(s * 0.05)))
        k = 0.82
        ip = [(cx + (x - cx) * k, cy + (y - cy) * k) for (x, y) in pts]
        d.polygon(ip, fill=inner)
        d.rounded_rectangle([cx - s * 0.32, cy - s * 0.2, cx + s * 0.02, cy + s * 0.05], int(s * 0.06), fill=(255, 240, 170, 255))
        if bite:
            for (bx, by) in ((cx + s * 0.95, cy - s * 0.75), (cx + s * 1.05, cy - s * 0.35)):
                E(d, bx, by, s * 0.24, s * 0.24, (0, 0, 0, 0), w=0)
            for (x, y) in ((cx + s * 0.75, cy - s * 0.95), (cx + s * 0.8, cy - s * 0.2)):
                E(d, x, y, s * 0.05, s * 0.04, (210, 150, 80, 255), w=2)
    else:
        sx = -1 if tri == "l" else 1
        pts = [(cx - s * sx, cy + s), (cx + s * sx, cy + s), (cx + s * sx, cy - s)]
        d.polygon(pts, fill=crust)
        d.line(pts + [pts[0]], fill=OUT, width=max(3, int(s * 0.06)))
        c = ((pts[0][0] + pts[1][0] + pts[2][0]) / 3, (pts[0][1] + pts[1][1] + pts[2][1]) / 3)
        ip = [(c[0] + (x - c[0]) * 0.78, c[1] + (y - c[1]) * 0.78) for (x, y) in pts]
        d.polygon(ip, fill=inner)
        cx, cy = c[0], c[1] + s * 0.1
        s = s * 0.55
    if face:
        E(d, cx - s * 0.3, cy + s * 0.25, s * 0.08, s * 0.1, (70, 45, 50, 255), w=0)
        E(d, cx + s * 0.3, cy + s * 0.25, s * 0.08, s * 0.1, (70, 45, 50, 255), w=0)
        d.arc([cx - s * 0.2, cy + s * 0.3, cx + s * 0.2, cy + s * 0.6], 20, 160, fill=(70, 45, 50, 255), width=max(3, int(s * 0.06)))
        E(d, cx - s * 0.5, cy + s * 0.48, s * 0.1, s * 0.06, (255, 150, 160, 200), w=0)
        E(d, cx + s * 0.5, cy + s * 0.48, s * 0.1, s * 0.06, (255, 150, 160, 200), w=0)


def toast_prop(eyes="open", m=0, h=150, kind="whole"):
    """ep068: toast on a little yellow plate. kind: whole / bite / halves (two triangles, cut by a grown-up) /
    quarters (four small triangles) / crumbs (empty plate with crumbs)."""
    W, H = 1000, 800
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    E(d, 500, 690, 450, 95, (255, 220, 110, 255), w=9)
    E(d, 500, 680, 360, 62, (255, 236, 160, 255), w=0)
    if kind in ("whole", "bite"):
        _toast_slice(d, 500, 420, 260, bite=(kind == "bite"))
    elif kind == "halves":
        _toast_slice(d, 330, 450, 210, tri="l")
        _toast_slice(d, 670, 450, 210, tri="r")
    elif kind == "quarters":
        for (x, t) in ((190, "l"), (400, "r"), (600, "l"), (810, "r")):
            _toast_slice(d, x, 540, 120, tri=t)
    else:
        for (x, y) in ((380, 670), (470, 690), (560, 668), (620, 695), (430, 700)):
            E(d, x, y, 12, 9, (210, 150, 80, 255), w=2)
    return finish(im, (int(h * W / H), h))


def toaster_prop(eyes="open", m=0, h=150, pop=False):
    """ep068: Mama's mint toaster with a smiley face (grown-ups only). pop=True: two toast slices jump up with
    bounce lines."""
    W, H = 900, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ty = 280 if pop else 470
    for x in (330, 570):
        _toast_slice(d, x, ty, 105, face=False)
    if pop:
        for x in (330, 570):
            d.arc([x - 70, 80, x + 70, 170], 200, 340, fill=OUT, width=7)
    d.rounded_rectangle([130, 420, 770, 900], 120, fill=(160, 225, 200, 255), outline=OUT, width=10)
    d.rounded_rectangle([250, 410, 410, 450], 18, fill=(90, 70, 80, 255))
    d.rounded_rectangle([490, 410, 650, 450], 18, fill=(90, 70, 80, 255))
    E(d, 340, 650, 22, 26, (70, 45, 50, 255), w=0)
    E(d, 560, 650, 22, 26, (70, 45, 50, 255), w=0)
    d.arc([400, 660, 500, 740], 20, 160, fill=(70, 45, 50, 255), width=9)
    E(d, 260, 720, 32, 18, (255, 160, 170, 210), w=0)
    E(d, 640, 720, 32, 18, (255, 160, 170, 210), w=0)
    d.rounded_rectangle([770, 560, 820, 620], 12, fill=(240, 120, 140, 255), outline=OUT, width=6)
    for x in (230, 670):
        d.rounded_rectangle([x - 40, 890, x + 40, 950], 14, fill=(120, 180, 160, 255), outline=OUT, width=6)
    return finish(im, (int(h * W / H), h))


def milk_jug(eyes="open", m=0, h=150):
    """ep068: white milk jug with blue dots and a smile (a grown-up pours)."""
    W, H = 700, 800
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.arc([440, 260, 660, 560], 270, 90, fill=OUT, width=40)
    d.arc([440, 260, 660, 560], 270, 90, fill=(255, 255, 255, 255), width=24)
    d.polygon([(150, 160), (560, 160), (600, 760), (110, 760)], fill=(255, 255, 255, 255), outline=OUT)
    d.line([(150, 160), (110, 760), (600, 760), (560, 160), (150, 160)], fill=OUT, width=10)
    d.polygon([(150, 160), (60, 110), (200, 160)], fill=(255, 255, 255, 255), outline=OUT)
    for (x, y) in ((220, 300), (420, 280), (320, 420), (200, 560), (470, 560), (340, 680)):
        E(d, x, y, 22, 22, (140, 180, 240, 255), w=0)
    E(d, 290, 450, 14, 17, (70, 45, 50, 255), w=0)
    E(d, 410, 450, 14, 17, (70, 45, 50, 255), w=0)
    d.arc([320, 460, 380, 510], 20, 160, fill=(70, 45, 50, 255), width=7)
    return finish(im, (int(h * W / H), h))


def napkin_prop(eyes="open", m=0, h=150, col=(255, 215, 90, 255)):
    """ep068: folded napkin (triangle) with a little red heart."""
    W, H = 800, 600
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(80, 540), (720, 540), (400, 80)]
    d.polygon(pts, fill=col)
    d.line(pts + [pts[0]], fill=OUT, width=10)
    d.line([(400, 80), (400, 540)], fill=(230, 180, 60, 255), width=6)
    hx, hy, s = 400, 380, 60
    d.polygon([(hx - s, hy - s * 0.2), (hx, hy + s), (hx + s, hy - s * 0.2)], fill=(240, 90, 110, 255))
    E(d, hx - s * 0.5, hy - s * 0.3, s * 0.55, s * 0.5, (240, 90, 110, 255), w=0)
    E(d, hx + s * 0.5, hy - s * 0.3, s * 0.55, s * 0.5, (240, 90, 110, 255), w=0)
    return finish(im, (int(h * W / H), h))


def _spoon(d, x0, y0, x1, y1, full=False):
    d.line([(x0, y0), (x1, y1)], fill=OUT, width=26)
    d.line([(x0, y0), (x1, y1)], fill=(255, 180, 90, 255), width=16)
    E(d, x1, y1, 46, 34, (255, 180, 90, 255), w=6)
    if full:
        E(d, x1, y1 - 12, 40, 24, OAT_COL, ol=(225, 195, 150, 255), w=4)


def pup_oatnose(eyes="open", m=0, h=400):
    """ep068: funny - Pip stirred too fast and a blob of porridge landed on his nose (voice = pip)."""
    big, d, X, Y = _pip_canvas(eyes, m)
    E(d, X(450), Y(455), 70, 52, OAT_COL, ol=(215, 185, 140, 255), w=5)
    E(d, X(430), Y(440), 18, 10, (255, 248, 230, 255), w=0)
    E(d, X(475), Y(520), 16, 22, OAT_COL, ol=(215, 185, 140, 255), w=3)
    for (x, y) in ((330, 400), (570, 400)):
        d.line([X(x), Y(y) - 30, X(x), Y(y) + 10], fill=OUT, width=6)
    E(d, X(655), Y(650), 62, 72, (236, 190, 125, 255), w=7)
    _spoon(d, X(660), Y(660), X(760), Y(470))
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def pup_spoon(eyes="open", m=0, h=400, blow=False):
    """ep068: Pip holding a spoonful of porridge; blow=True: round 'whoo' lips and three wind lines (cooling
    it down; song action). voice = pip."""
    big, d, X, Y = _pip_canvas(eyes, m)
    E(d, X(655), Y(650), 62, 72, (236, 190, 125, 255), w=7)
    _spoon(d, X(660), Y(660), X(720), Y(520), full=True)
    if blow:
        E(d, X(500), Y(560), 26, 24, (200, 90, 100, 255), w=5)
        for k in range(3):
            y = Y(500) + k * 40
            d.arc([X(560), y - 20, X(680), y + 20], 200, 340, fill=(140, 190, 240, 255), width=8)
    else:
        d.arc([X(650), Y(380), X(790), Y(470)], 200, 340, fill=OUT, width=6)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def pup_toast(eyes="open", m=0, h=400, crumbs=False):
    """ep068: Pip munching a slice of toast with crunch zigzags (song action). crumbs=True: funny toast-crumb
    beard all over his muzzle and tummy (voice = pip)."""
    big, d, X, Y = _pip_canvas(eyes, m)
    E(d, X(655), Y(650), 62, 72, (236, 190, 125, 255), w=7)
    _toast_slice(d, X(700), Y(600), 85, face=False)
    for (x, y, s) in ((820, 420, 1), (840, 560, -1)):
        pts = [(X(x) + k * 22, Y(y) + (18 if k % 2 else -18) * s) for k in range(5)]
        d.line(pts, fill=OUT, width=7)
    if crumbs:
        rnd = random.Random(68)
        for _ in range(26):
            x, y = rnd.uniform(330, 580), rnd.uniform(520, 820)
            E(d, X(x), Y(y), 11, 8, (215, 150, 75, 255), w=3)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def pup_napkin(eyes="open", m=0, h=400):
    """ep068: Pip wiping his mouth with a yellow napkin, wipe arcs (song action; voice = pip)."""
    big, d, X, Y = _pip_canvas(eyes, 1)
    pts = [(X(360), Y(600)), (X(560), Y(600)), (X(460), Y(500))]
    d.polygon(pts, fill=(255, 215, 90, 255))
    d.line(pts + [pts[0]], fill=OUT, width=7)
    E(d, X(560), Y(620), 55, 60, (236, 190, 125, 255), w=7)
    for x in (300, 620):
        d.arc([X(x) - 50, Y(520), X(x) + 50, Y(620)], 120, 240 if x < 450 else 60, fill=OUT, width=6)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def _breakfast_kitchen(W, H, ground, rnd):
    """ep068: Pip's sunny breakfast kitchen on a snowy winter morning: sky-blue wall with tiny yellow suns,
    cream wainscot, a big window with a pink sunrise over the snowy garden (sun peeking up), red polka-dot
    curtains, a little wall clock showing 8 o'clock, a counter far left (landscape) with Mama's mint toaster
    spot, wooden floor, low breakfast table with a yellow checked cloth front-centre: props stand ON it at
    y=0.74 landscape (x 0.36-0.64) / y=0.64 vertical. Friends beside it (landscape x<=0.25 / >=0.75;
    vertical 0.17/0.83 scale 0.62)."""
    L = W > H
    im = grad(W, H, (190, 225, 250), (225, 242, 255))
    d = ImageDraw.Draw(im)
    step = int(W * (0.07 if L else 0.12))
    for j, y in enumerate(range(int(step * 0.6), int(H * ground), step)):
        for i, x in enumerate(range((step // 2) * (j % 2), W + step, step)):
            r = step * 0.06
            E(d, x, y, r, r, (255, 225, 120, 255), w=0)
    wy = H * (ground - (0.17 if L else 0.11))
    d.rectangle([0, wy, W, H * ground], fill=(255, 245, 225))
    for k in range(0, W, int(W * (0.035 if L else 0.06))):
        d.line([k, wy, k, H * ground], fill=(240, 225, 200), width=3)
    d.rectangle([0, wy - 8, W, wy + 6], fill=(255, 190, 170), outline=OUT, width=3)
    # window with a sunrise over the snowy garden
    cx, cy = W * 0.5, H * (0.30 if L else 0.25)
    ww, wh = W * (0.20 if L else 0.36), H * (0.17 if L else 0.11)
    sky = grad(int(ww * 2), int(wh * 2), (255, 190, 200), (255, 230, 190))
    sd = ImageDraw.Draw(sky)
    sw, sh = sky.size
    E(sd, sw * 0.62, sh * 0.70, sh * 0.22, sh * 0.22, (255, 200, 90, 255), w=0)
    for a in range(200, 345, 25):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        sd.line([sw * 0.62 + ca * sh * 0.28, sh * 0.70 + sa * sh * 0.28, sw * 0.62 + ca * sh * 0.40, sh * 0.70 + sa * sh * 0.40], fill=(255, 210, 110), width=6)
    hills(sd, sw, sh, 0.70, 0.07, (250, 250, 255), 68)
    sd.rectangle([0, sh * 0.80, sw, sh], fill=(250, 252, 255))
    for (px, s) in ((0.15, 0.40), (0.86, 0.32)):
        bx, base = sw * px, sh * 0.82
        for j in range(3):
            yy = base - sh * s * (0.25 + j * 0.28)
            w2 = sh * s * (0.36 - j * 0.09)
            sd.polygon([(bx - w2, yy + sh * s * 0.18), (bx + w2, yy + sh * s * 0.18), (bx, yy - sh * s * 0.2)], fill=(110, 170, 140))
            sd.polygon([(bx - w2 * 0.6, yy - sh * s * 0.02), (bx + w2 * 0.6, yy - sh * s * 0.02), (bx, yy - sh * s * 0.2)], fill=(255, 255, 255))
    d.rounded_rectangle([cx - ww - 18, cy - wh - 18, cx + ww + 18, cy + wh + 18], 20, fill=(255, 252, 244), outline=OUT, width=6)
    im.paste(sky, (int(cx - ww), int(cy - wh)))
    d = ImageDraw.Draw(im)
    d.line([(cx, cy - wh), (cx, cy + wh)], fill=(255, 252, 244), width=14)
    d.line([(cx - ww, cy), (cx + ww, cy)], fill=(255, 252, 244), width=14)
    d.rectangle([cx - ww, cy - wh, cx + ww, cy + wh], outline=OUT, width=4)
    d.rounded_rectangle([cx - ww - 30, cy + wh + 12, cx + ww + 30, cy + wh + 34], 8, fill=(255, 252, 244), outline=OUT, width=4)
    for sx in (-1, 1):
        x0 = cx + sx * (ww + 12)
        x1 = cx + sx * (ww + W * (0.07 if L else 0.10))
        xa, xb = min(x0, x1), max(x0, x1)
        ytop, ybot = cy - wh - H * 0.04, cy + wh + H * 0.04
        d.rectangle([xa, ytop, xb, ybot], fill=(240, 110, 120), outline=OUT, width=4)
        for yy in range(int(ytop + 20), int(ybot), 40):
            for xx in range(int(xa + 14), int(xb), 34):
                E(d, xx + (17 if (yy // 40) % 2 else 0), yy, 6, 6, (255, 240, 240, 255), w=0)
        E(d, (xa + xb) / 2, cy + wh * 0.4, (xb - xa) * 0.42, 14, (255, 214, 80, 255), w=3)
    d.rounded_rectangle([cx - ww - W * 0.09, cy - wh - H * 0.06, cx + ww + W * 0.09, cy - wh - H * 0.04], 6, fill=(205, 150, 105), outline=OUT, width=3)
    # little wall clock at 8 o'clock
    kx, ky, kr = (W * 0.86, H * 0.20, H * 0.06) if L else (-999, -999, 1)
    E(d, kx, ky, kr, kr, (255, 252, 244, 255), ol=OUT, w=6)
    d.ellipse([kx - kr * 1.12, ky - kr * 1.12, kx + kr * 1.12, ky + kr * 1.12], outline=(240, 120, 140), width=8)
    for hh in range(12):
        a = math.radians(hh * 30 - 90)
        E(d, kx + math.cos(a) * kr * 0.8, ky + math.sin(a) * kr * 0.8, 3, 3, OUT, w=0)
    a8 = math.radians(8 * 30 - 90)
    d.line([kx, ky, kx + math.cos(a8) * kr * 0.5, ky + math.sin(a8) * kr * 0.5], fill=OUT, width=6)
    d.line([kx, ky, kx, ky - kr * 0.72], fill=OUT, width=4)
    if L:
        # counter on the left
        c0, c1, cyt = W * 0.0, W * 0.17, H * 0.56
        d.rectangle([c0, cyt, c1, H * ground], fill=(250, 235, 210), outline=OUT, width=4)
        d.rectangle([c0, cyt - 16, c1 + 10, cyt + 6], fill=(205, 150, 105), outline=OUT, width=4)
        for k in range(2):
            d.rounded_rectangle([c0 + 15 + k * W * 0.08, cyt + 30, c0 + W * 0.075 + k * W * 0.08, H * ground - 20], 8, outline=OUT, width=3)
        # mug shelf right
        sx0, sx1, sy = W * 0.80, W * 0.97, H * 0.44
        d.rounded_rectangle([sx0, sy, sx1, sy + 18], 6, fill=(205, 150, 105), outline=OUT, width=4)
        for j, c in enumerate(((240, 130, 150), (255, 200, 90), (140, 190, 240))):
            px = sx0 + (sx1 - sx0) * (0.2 + j * 0.3)
            d.rounded_rectangle([px - 22, sy - 52, px + 22, sy], 8, fill=c, outline=OUT, width=4)
            d.arc([px + 12, sy - 44, px + 40, sy - 14], 270, 90, fill=OUT, width=5)
    d.rectangle([0, H * ground, W, H], fill=(230, 190, 145))
    for k in range(1, 6):
        yy = H * ground + (H - H * ground) * k / 6
        d.line([(0, yy), (W, yy)], fill=(210, 168, 125), width=3)
    ty = H * (0.74 if L else 0.64)
    tx0, tx1 = W * (0.33 if L else 0.18), W * (0.67 if L else 0.82)
    for lgx in (tx0 + 40, tx1 - 40):
        d.rectangle([lgx - 14, ty, lgx + 14, H * (ground + 0.08)], fill=(185, 130, 90), outline=OUT, width=4)
    cl = H * (0.075 if L else 0.05)
    d.rounded_rectangle([tx0, ty - 6, tx1, ty + cl], 10, fill=(255, 250, 230), outline=OUT, width=5)
    cs = (tx1 - tx0) / 16
    for k in range(16):
        if k % 2 == 0:
            d.rectangle([tx0 + k * cs + 3, ty - 2, tx0 + (k + 1) * cs, ty + cl - 3], fill=(255, 220, 110))
    d.rectangle([tx0 + 3, ty + cl * 0.35, tx1 - 3, ty + cl * 0.65], fill=(255, 232, 150))
    for k in range(16):
        d.chord([tx0 + k * cs, ty + cl - cs * 0.4, tx0 + (k + 1) * cs, ty + cl + cs * 0.4], 0, 180,
                fill=(255, 220, 110) if k % 2 == 0 else (255, 250, 230), outline=OUT, width=3)
    return im


_background_base_ep068 = background


def background(kind, W, H):
    if kind == "breakfast_kitchen":
        return _breakfast_kitchen(W, H, 0.86 if W > H else 0.74, random.Random(68)), None, []
    return _background_base_ep068(kind, W, H)


CHARS.update({
    "toast": dict(fn=toast_prop, kw=dict(kind="whole"), h=0.09),
    "toast_bite": dict(fn=toast_prop, kw=dict(kind="bite"), h=0.09),
    "toast_halves": dict(fn=toast_prop, kw=dict(kind="halves"), h=0.09),
    "toast_quarters": dict(fn=toast_prop, kw=dict(kind="quarters"), h=0.09),
    "toast_crumbs": dict(fn=toast_prop, kw=dict(kind="crumbs"), h=0.09),
    "toaster": dict(fn=toaster_prop, kw=dict(), h=0.10),
    "toaster_pop": dict(fn=toaster_prop, kw=dict(pop=True), h=0.10),
    "milk_jug": dict(fn=milk_jug, kw=dict(), h=0.08),
    "napkin": dict(fn=napkin_prop, kw=dict(), h=0.06),
    "oatbowl_hot": dict(fn=oat_bowl, kw=dict(n=5, steam="hot"), h=0.08),
    "oatbowl_smile": dict(fn=oat_bowl, kw=dict(n=0, smile=True), h=0.08),
    "pip_oatnose": dict(fn=pup_oatnose, kw=dict(), h=0.40 * 1150 / 1000),
    "pip_spoon": dict(fn=pup_spoon, kw=dict(), h=0.40 * 1150 / 1000),
    "pip_blow": dict(fn=pup_spoon, kw=dict(blow=True), h=0.40 * 1150 / 1000),
    "pip_toast": dict(fn=pup_toast, kw=dict(), h=0.40 * 1150 / 1000),
    "pip_crumbs": dict(fn=pup_toast, kw=dict(crumbs=True), h=0.40 * 1150 / 1000),
    "pip_napkin": dict(fn=pup_napkin, kw=dict(), h=0.40 * 1150 / 1000),
})
for _n in range(6):
    CHARS["oatbowl%d" % _n] = dict(fn=oat_bowl, kw=dict(n=_n), h=0.08)


def spoon_prop(eyes="open", m=0, h=150, col=(140, 190, 240, 255)):
    """ep068: a little coloured spoon with a smiley face (table-setting count)."""
    W, H = 300, 800
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([125, 300, 175, 780], 24, fill=col, outline=OUT, width=8)
    E(d, 150, 170, 110, 150, col, w=8)
    E(d, 112, 160, 12, 15, (70, 45, 50, 255), w=0)
    E(d, 188, 160, 12, 15, (70, 45, 50, 255), w=0)
    d.arc([125, 170, 175, 215], 20, 160, fill=(70, 45, 50, 255), width=6)
    return finish(im, (int(h * W / H), h))


for _c, _v in (("pink", (255, 150, 180, 255)), ("blue", (140, 190, 240, 255)), ("yellow", (255, 210, 80, 255))):
    CHARS["spoon_" + _c] = dict(fn=spoon_prop, kw=dict(col=_v), h=0.08)
    CHARS["napkin_" + _c] = dict(fn=napkin_prop, kw=dict(col=_v), h=0.06)


# ---------------------------------------------------------------- ep069: Big Snow Fort
def _bucket_shape(d, cx, top, s, col=(110, 175, 240, 255), upside=False, face=True):
    """A square-ish snow bucket (wider at the open end). s = height."""
    wt, wb = s * 1.05, s * 0.82          # open end / closed end widths
    if upside:
        y0, y1, w0, w1 = top, top + s, wb, wt
    else:
        y0, y1, w0, w1 = top, top + s, wt, wb
    d.polygon([(cx - w0 / 2, y0), (cx + w0 / 2, y0), (cx + w1 / 2, y1), (cx - w1 / 2, y1)], fill=col, outline=OUT, width=9)
    rim_y = y0 if not upside else y1
    rw = (w0 if not upside else w1) + 24
    d.rounded_rectangle([cx - rw / 2, rim_y - 22, cx + rw / 2, rim_y + 22], 14,
                        fill=(150, 205, 250, 255), outline=OUT, width=8)
    if face:
        fy = (y0 + y1) / 2 + (s * 0.05 if not upside else -s * 0.02)
        E(d, cx - s * 0.17, fy, s * 0.045, s * 0.055, (70, 45, 50, 255), w=0)
        E(d, cx + s * 0.17, fy, s * 0.045, s * 0.055, (70, 45, 50, 255), w=0)
        d.arc([cx - s * 0.12, fy, cx + s * 0.12, fy + s * 0.16], 20, 160, fill=(70, 45, 50, 255), width=7)
        E(d, cx - s * 0.30, fy + s * 0.09, s * 0.06, s * 0.035, (255, 160, 180, 200), w=0)
        E(d, cx + s * 0.30, fy + s * 0.09, s * 0.06, s * 0.035, (255, 160, 180, 200), w=0)


def snow_bucket(eyes="open", m=0, h=150, full=False):
    """ep069: Pip's blue square snow bucket with a yellow handle and a smiley face; full = heaped with packed snow."""
    W, H = 600, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.arc([110, 60, 490, 420], 200, 340, fill=OUT, width=24)
    d.arc([110, 60, 490, 420], 200, 340, fill=(255, 210, 90, 255), width=12)
    if full:
        d.chord([90, 70, 510, 330], 180, 360, fill=(250, 252, 255, 255), outline=SNOWB, width=9)
        E(d, 230, 150, 50, 22, (255, 255, 255, 255), w=0)
    _bucket_shape(d, 300, 210, 400)
    return finish(im, (int(h * W / H), h))


def pup_buckethead(eyes="open", m=0, h=400):
    """ep069 funny: Pip (cosy outfit) with his blue snow bucket upside down over his head and eyes; ears poke out (voice = pip)."""
    big, d, X, Y = _pip_cosy_canvas(eyes, m, pad_top=160)
    # bucket covers hat + eyes (bucket mouth at the eye line)
    _bucket_shape(d, X(450), Y(-130), 560, upside=True, face=False)
    # a few snow crumbs + wobble lines
    for x, y in ((X(250), Y(470)), (X(660), Y(455)), (X(330), Y(500))):
        E(d, x, y, 16, 13, (255, 255, 255, 255), ol=SNOWB, w=4)
    for sx in (-1, 1):
        for k in range(2):
            d.arc([X(450) + sx * (330 + k * 45) - 60, Y(-40) - 60, X(450) + sx * (330 + k * 45) + 60, Y(-40) + 60],
                  -60 if sx > 0 else 120, 60 if sx > 0 else 240, fill=(120, 160, 230, 255), width=8)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def pup_pat(eyes="open", m=0, h=400):
    """ep069: Pip (cosy outfit) patting the snow flat with both mittens: arms down, snow puffs + pat lines (voice = pip)."""
    big, d, X, Y = _pip_cosy_canvas(eyes, m, pad_top=150, pad_side=260)
    for sx in (-1, 1):
        _pup_arm(d, X(450 + sx * 150), Y(700), X(450 + sx * 330), Y(930))
        for k in (-1, 0, 1):
            d.line([(X(450 + sx * 330) + k * 40, Y(840)), (X(450 + sx * 330) + k * 52, Y(800))], fill=(120, 160, 230, 255), width=8)
        for dx in (-70, 0, 70):
            E(d, X(450 + sx * 330) + dx, Y(1000) - (10 if dx == 0 else 0), 34, 22, (255, 255, 255, 255), ol=SNOWB, w=5)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


FORT_FLAGS = ((255, 95, 95, 255), (255, 210, 70, 255), (100, 165, 240, 255))


def snow_fort(eyes="open", m=0, h=150, stage=4, glow=False, part="all"):
    """ep069: the friends' snow fort, FIXED canvas 1600x1000 (bottom = ground).
    stage 0 = a big circle drawn in the snow; 1 = one row of 8 square snow bricks; 2 = + row of 7;
    3 = + row of 6 and a round-topped door (cut by Mama); 4 = + two round windows and three flags (red, yellow, blue)."""
    W, H = 1600, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if part == "flags":
        top = 985 - 3 * 170 - 20
        for cx, col in zip((530, 800, 1070), FORT_FLAGS):
            d.line([(cx, top + 30), (cx, top - 250)], fill=OUT, width=16)
            d.line([(cx, top + 30), (cx, top - 250)], fill=(190, 140, 95, 255), width=9)
            d.polygon([(cx + 6, top - 250), (cx + 170, top - 205), (cx + 6, top - 160)], fill=col, outline=OUT, width=8)
            E(d, cx, top - 254, 14, 14, (255, 220, 110, 255), w=5)
        return finish(im, (int(h * W / H), h))
    # the circle line drawn in the snow (floor plan)
    for a in range(0, 360, 10):
        a0, a1 = math.radians(a), math.radians(a + 6)
        d.line([(800 + 720 * math.cos(a0), 930 + 60 * math.sin(a0)), (800 + 720 * math.cos(a1), 930 + 60 * math.sin(a1))],
               fill=(140, 170, 225, 255), width=12)
    s = 170
    rows = ((8, 120), (7, 205), (6, 290))
    for r in range(min(stage, 3)):
        n, x0 = rows[r]
        for k in range(n):
            _snow_square(d, x0 + k * s, 985 - (r + 1) * s, s, sparkle=((k + r) % 3 == 0))
        # snow cap on the top row
    if stage >= 1:
        top = 985 - min(stage, 3) * s
        n, x0 = rows[min(stage, 3) - 1]
        d.rounded_rectangle([x0 - 10, top - 22, x0 + n * s + 10, top + 18], 20, fill=(255, 255, 255, 255), outline=SNOWB, width=8)
    if stage >= 3:
        d.chord([800 - 150, 985 - 2.3 * s, 800 + 150, 985 - 2.3 * s + 300], 180, 360, fill=(125, 150, 215, 255), outline=SNOWB, width=9)
        d.rectangle([800 - 150, 985 - 2.3 * s + 150, 800 + 150, 985], fill=(125, 150, 215, 255), outline=SNOWB, width=9)
        d.rectangle([800 - 140, 985 - 2.3 * s + 152, 800 + 140, 980], fill=(125, 150, 215, 255))
        E(d, 800, 960, 135, 22, (150, 175, 230, 255), w=0)
    if stage >= 4:
        for cx in (460, 1140):
            E(d, cx, 985 - 1.5 * s, 58, 58, (150, 180, 235, 255), ol=SNOWB, w=8)
            E(d, cx - 18, 985 - 1.5 * s - 20, 16, 12, (230, 240, 255, 255), w=0)
        top = 985 - 3 * s - 20
        for cx, col in zip((530, 800, 1070) if part == "all" else (), FORT_FLAGS):
            d.line([(cx, top), (cx, top - 250)], fill=OUT, width=16)
            d.line([(cx, top), (cx, top - 250)], fill=(190, 140, 95, 255), width=9)
            d.polygon([(cx + 6, top - 250), (cx + 170, top - 205), (cx + 6, top - 160)], fill=col, outline=OUT, width=8)
            E(d, cx, top - 254, 14, 14, (255, 220, 110, 255), w=5)
    if glow:
        rnd = random.Random(69)
        for _ in range(16):
            x, y, k = rnd.uniform(120, 1480), rnd.uniform(220, 900), rnd.uniform(18, 34)
            d.polygon([(x, y - k), (x + k * 0.3, y - k * 0.3), (x + k, y), (x + k * 0.3, y + k * 0.3),
                       (x, y + k), (x - k * 0.3, y + k * 0.3), (x - k, y), (x - k * 0.3, y - k * 0.3)],
                      fill=(255, 225, 110, 255), outline=(240, 170, 60, 255))
    return finish(im, (int(h * W / H), h))


CHARS.update({
    "snow_bucket": dict(fn=snow_bucket, kw=dict(), h=0.09),
    "snow_bucket_full": dict(fn=snow_bucket, kw=dict(full=True), h=0.09),
    "pip_buckethead": dict(fn=pup_buckethead, kw=dict(), h=0.40 * 1160 / 1000),
    "pip_pat": dict(fn=pup_pat, kw=dict(), h=0.40 * 1150 / 1000),
    "snowfort_glow": dict(fn=snow_fort, kw=dict(stage=4, glow=True), h=0.40),
    "snowfort4_front": dict(fn=snow_fort, kw=dict(stage=4, part="front"), h=0.40),
    "snowfort_glow_front": dict(fn=snow_fort, kw=dict(stage=4, glow=True, part="front"), h=0.40),
    "fortflags": dict(fn=snow_fort, kw=dict(stage=4, part="flags"), h=0.40),
})
for _n in range(5):
    CHARS["snowfort%d" % _n] = dict(fn=snow_fort, kw=dict(stage=_n), h=0.40)


# ---------------------------------------------------------------- ep070: Pip Puppy's Goodbye Year Goodnight
YBOOK_PAGES = ("leaves", "snow", "songs", "friends", "sunny")   # page order; ribbons left = 5, 4, 3, 2, 1


def _paste(im, sp, cx, bottom):
    sw, sh = sp.size
    im.alpha_composite(sp, (int(cx - sw / 2), int(bottom - sh)))


def _ybook_picture(im, d, page, x0, x1, top, bot, side):
    """draw one picture on one page (side 0 = left, 1 = right)."""
    cx, cy = (x0 + x1) / 2, (top + bot) / 2
    if page == "leaves":
        if side == 0:
            for k, col in enumerate(("red", "orange", "yellow")):
                _paste(im, leaf(h=150, col=col), x0 + 85 + k * 115, cy + 40 + (k % 2) * 40)
        else:
            _paste(im, leafpile(h=190), cx, bot - 50)
    elif page == "snow":
        if side == 0:
            _paste(im, snowman(h=440, stage=5), cx, bot - 20)
        else:
            _flake(d, cx, cy, 120)
    elif page == "songs":
        if side == 0:
            _note(d, cx - 90, cy + 60, 150, (255, 120, 150, 255))
            _note(d, cx + 40, cy + 10, 130, (110, 170, 240, 255), double=True)
        else:
            _paste(im, jingle_bell(h=230, col="yellow", ring=True), cx, bot - 50)
    elif page == "friends":
        cols = ((255, 140, 170, 255), (255, 210, 80, 255), (120, 180, 245, 255), (150, 215, 130, 255))
        pos = ((cx - 70, cy - 60), (cx + 70, cy - 60), (cx - 70, cy + 80), (cx + 70, cy + 80)) if side == 0 else \
              ((cx, cy - 10),)
        for k, (hx, hy) in enumerate(pos):
            r = 62 if side == 0 else 125
            col = cols[k] if side == 0 else (255, 120, 150, 255)
            d.polygon(_heart_pts(hx, hy, r), fill=col, outline=OUT, width=6)
            E(d, hx - r * 0.3, hy - r * 0.15, r * 0.08, r * 0.1, OUT, w=0)
            E(d, hx + r * 0.3, hy - r * 0.15, r * 0.08, r * 0.1, OUT, w=0)
            d.arc([hx - r * 0.25, hy - r * 0.1, hx + r * 0.25, hy + r * 0.3], 20, 160, fill=OUT, width=max(4, int(r * 0.08)))
    elif page == "sunny":
        if side == 0:
            for k, col in enumerate(((255, 120, 120, 255), (255, 190, 90, 255), (255, 230, 110, 255), (130, 210, 130, 255), (120, 170, 240, 255))):
                rr = 150 - k * 22
                d.arc([cx - rr, cy + 40 - rr, cx + rr, cy + 40 + rr], 180, 360, fill=col, width=22)
            for sx in (-1, 1):
                E(d, cx + sx * 140, cy + 50, 55, 32, (255, 255, 255, 255), w=5)
        else:
            E(d, cx, cy, 95, 95, (255, 214, 80, 255), w=7)
            for a in range(0, 360, 45):
                ra = math.radians(a)
                d.line([(cx + 120 * math.cos(ra), cy + 120 * math.sin(ra)), (cx + 160 * math.cos(ra), cy + 160 * math.sin(ra))],
                       fill=(255, 180, 60, 255), width=14)
            E(d, cx - 30, cy - 15, 9, 12, OUT, w=0); E(d, cx + 30, cy - 15, 9, 12, OUT, w=0)
            d.arc([cx - 35, cy - 5, cx + 35, cy + 45], 20, 160, fill=OUT, width=7)


def year_book(eyes="open", m=0, h=150, page="leaves", shut=False, glow=False):
    """ep070: Pip's 'Goodbye Year' picture book (FIXED canvas 1000x760, bottom = book bottom).
    Open: two cream pages with a picture of something from the year (page in YBOOK_PAGES) and coloured ribbon
    bookmarks along the top = how many pages are LEFT (leaves 5 ... sunny 1). shut=True: the closed book, lavender cover
    with a sleepy moon + stars; glow adds golden sparkles (the countdown payoff)."""
    W, H = 1000, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rib = ((255, 110, 110, 255), (255, 200, 70, 255), (130, 200, 120, 255), (110, 165, 240, 255), (200, 140, 230, 255))
    if shut:
        d.rounded_rectangle([210, 150, 790, 740], 40, fill=(250, 245, 235, 255), outline=OUT, width=9)
        d.rounded_rectangle([190, 130, 770, 720], 40, fill=(175, 150, 230, 255), outline=OUT, width=10)
        d.rectangle([190, 160, 250, 690], fill=(150, 120, 210, 255))
        d.line([(250, 140), (250, 712)], fill=OUT, width=7)
        E(d, 510, 400, 150, 150, (255, 230, 140, 255), w=8)
        E(d, 575, 350, 125, 125, (175, 150, 230, 255), w=0)
        d.arc([400, 380, 450, 420], 200, 340, fill=OUT, width=8)
        d.arc([400, 440, 470, 480], 20, 160, fill=OUT, width=8)
        for (x, y, r) in ((640, 230, 34), (690, 560, 28), (330, 600, 30), (700, 400, 22)):
            d.polygon(star_pts(x, y, r), fill=(255, 225, 110, 255), outline=OUT, width=5)
        for k in range(3):
            d.text((660 + k * 30, 250 - k * 40), "z", fill=(255, 255, 255, 255))
        if glow:
            rnd = random.Random(70)
            for _ in range(14):
                x, y, k = rnd.uniform(60, 940), rnd.uniform(40, 720), rnd.uniform(18, 34)
                if 170 < x < 800 and 110 < y < 740:
                    continue
                d.polygon([(x, y - k), (x + k * 0.3, y - k * 0.3), (x + k, y), (x + k * 0.3, y + k * 0.3),
                           (x, y + k), (x - k * 0.3, y + k * 0.3), (x - k, y), (x - k * 0.3, y - k * 0.3)],
                          fill=(255, 225, 110, 255), outline=(240, 170, 60, 255))
        return finish(im, (int(h * W / H), h))
    left = 5 - YBOOK_PAGES.index(page)
    for k in range(left):
        x = 330 + k * 85
        d.polygon([(x, 120), (x + 50, 120), (x + 50, 60), (x + 25, 80), (x, 60)], fill=rib[k], outline=OUT, width=6)
        d.polygon([(x, 120), (x + 50, 120), (x + 50, 15), (x + 25, 40), (x, 15)], fill=rib[k], outline=OUT, width=6)
    d.rounded_rectangle([20, 140, 980, 740], 34, fill=(240, 130, 150, 255), outline=OUT, width=9)
    d.polygon([(50, 150), (495, 170), (495, 715), (50, 705)], fill=(255, 252, 240, 255), outline=OUT, width=6)
    d.polygon([(505, 170), (950, 150), (950, 705), (505, 715)], fill=(255, 252, 240, 255), outline=OUT, width=6)
    d.line([(500, 165), (500, 718)], fill=OUT, width=8)
    _ybook_picture(im, d, page, 60, 490, 180, 700, 0)
    d = ImageDraw.Draw(im)
    _ybook_picture(im, d, page, 510, 940, 180, 700, 1)
    return finish(im, (int(h * W / H), h))


def day_calendar(eyes="open", m=0, h=150, day=31, glow=False):
    """ep070: a little tear-off day calendar on a stand. day=31: lavender top with a sleepy moon (tonight);
    day=1: peach top with a smiley sun + sparkles = the first day of the new year (morning payoff). Digits only."""
    from PIL import ImageFont as _IFc
    W, H = 700, 820
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(140, 800), (560, 800), (520, 700), (180, 700)], fill=(200, 150, 110, 255), outline=OUT, width=8)
    d.rounded_rectangle([110, 120, 590, 720], 40, fill=(255, 252, 242, 255), outline=OUT, width=9)
    top = (175, 150, 230, 255) if day != 1 else (255, 170, 120, 255)
    d.rounded_rectangle([110, 120, 590, 290], 40, fill=top, outline=OUT, width=9)
    d.rectangle([118, 240, 582, 286], fill=top)
    for x in (220, 350, 480):
        E(d, x, 125, 22, 22, (220, 220, 230, 255), w=6)
    if day == 1:
        E(d, 350, 205, 55, 55, (255, 220, 90, 255), w=6)
        E(d, 332, 195, 6, 8, OUT, w=0); E(d, 368, 195, 6, 8, OUT, w=0)
        d.arc([325, 200, 375, 235], 20, 160, fill=OUT, width=6)
    else:
        E(d, 350, 205, 52, 52, (255, 236, 150, 255), w=6)
        E(d, 380, 185, 44, 44, top, w=0)
        d.arc([318, 195, 348, 215], 200, 340, fill=OUT, width=6)
    f = _IFc.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", 330)
    txt = str(day)
    bb = d.textbbox((0, 0), txt, font=f)
    d.text((350 - (bb[0] + bb[2]) / 2, 505 - (bb[1] + bb[3]) / 2), txt, font=f,
           fill=(240, 110, 130, 255) if day == 1 else (120, 100, 190, 255))
    if glow:
        for (x, y, k) in ((70, 200, 30), (640, 160, 34), (655, 520, 26), (55, 560, 24), (350, 40, 28)):
            d.polygon([(x, y - k), (x + k * 0.3, y - k * 0.3), (x + k, y), (x + k * 0.3, y + k * 0.3),
                       (x, y + k), (x - k * 0.3, y + k * 0.3), (x - k, y), (x - k * 0.3, y - k * 0.3)],
                      fill=(255, 225, 110, 255), outline=(240, 170, 60, 255))
    return finish(im, (int(h * W / H), h))


def _pip_pj_canvas(eyes, m, pad_top=150, pad_side=120):
    base = puppy(eyes=eyes, m=m, h=1000, costume="pajamas")
    bw, bh = base.size
    big = Image.new("RGBA", (bw + pad_side * 2, bh + pad_top), (0, 0, 0, 0))
    big.alpha_composite(base, (pad_side, pad_top))
    return big, ImageDraw.Draw(big), (lambda x: x + pad_side), (lambda y: y + pad_top)


def pup_yawn(eyes="open", m=0, h=400):
    """ep070 funny/hook: Pip in his mint moon pajamas doing a HUGE yawn: eyes squeezed shut, big round open mouth
    with a pink tongue, one paw by his mouth and sleepy yawn swirls (voice = pip; always yawning)."""
    big, d, X, Y = _pip_pj_canvas("closed", 0)
    E(d, X(450), Y(568), 66, 80, (140, 50, 70, 255), w=8)
    E(d, X(450), Y(608), 42, 30, (245, 120, 150, 255), w=0)
    d.line([(X(330), Y(760)), (X(395), Y(610))], fill=OUT, width=84)
    d.line([(X(330), Y(760)), (X(395), Y(610))], fill=(170, 225, 200, 255), width=68)
    E(d, X(395), Y(605), 46, 42, (236, 190, 125, 255), w=7)
    for (x, y, s) in ((790, 260, 1), (860, 180, 0.8)):
        d.arc([X(x) - 50 * s, Y(y) - 30 * s, X(x) + 50 * s, Y(y) + 30 * s], 180, 360, fill=(140, 150, 220, 255), width=9)
        d.arc([X(x) - 10 * s, Y(y) - 30 * s, X(x) + 90 * s, Y(y) + 30 * s], 0, 180, fill=(140, 150, 220, 255), width=9)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


def pup_bookhead(eyes="open", m=0, h=400):
    """ep070 funny: Pip (pajamas) dozed off while reading - the open year book flopped onto his head like a little
    tent roof; his ears poke out underneath (voice = pip)."""
    big, d, X, Y = _pip_pj_canvas(eyes, m, pad_top=260, pad_side=160)
    cx, ty = X(450), Y(-10)
    for sx in (-1, 1):
        d.polygon([(cx, ty), (cx + sx * 400, ty + 250), (cx + sx * 380, ty + 300), (cx, ty + 70)],
                  fill=(240, 130, 150, 255), outline=OUT, width=9)
        d.polygon([(cx, ty + 40), (cx + sx * 350, ty + 262), (cx + sx * 342, ty + 282), (cx, ty + 66)],
                  fill=(255, 252, 240, 255))
        for k in range(3):
            d.line([(cx + sx * (60 + k * 90), ty + 50 + k * 58), (cx + sx * (110 + k * 90), ty + 80 + k * 58)], fill=(200, 200, 220, 255), width=10)
    d.line([(cx, ty - 10), (cx, ty + 70)], fill=OUT, width=9)
    for (x, y) in ((110, 120), (820, 120)):
        d.arc([X(x) - 40, Y(y) - 40, X(x) + 40, Y(y) + 40], 200, 340, fill=OUT, width=7)
    W2, H2 = big.size
    return finish(big, (int(h * W2 / H2), h))


CHARS.update({
    "ybook_shut": dict(fn=year_book, kw=dict(shut=True), h=0.10),
    "ybook_shut_glow": dict(fn=year_book, kw=dict(shut=True, glow=True), h=0.10),
    "daycal31": dict(fn=day_calendar, kw=dict(day=31), h=0.10),
    "daycal1": dict(fn=day_calendar, kw=dict(day=1), h=0.10),
    "daycal1_glow": dict(fn=day_calendar, kw=dict(day=1, glow=True), h=0.10),
    "pip_yawn": dict(fn=pup_yawn, kw=dict(), h=0.40 * 1150 / 1000),
    "pip_bookhead": dict(fn=pup_bookhead, kw=dict(), h=0.40 * 1260 / 1000),
})
for _p in YBOOK_PAGES:
    CHARS["ybook_" + _p] = dict(fn=year_book, kw=dict(page=_p), h=0.10)


# ---- ep071 Hello New Year Song ----
_background_base_ny = background


def background(kind, W, H):
    """ep071: `morning_gap1` / `morning_gap2` = the morning_room curtains pulled one / two pulls open (3-2-1 curtain
    countdown: morning_dark -> gap1 -> gap2 -> morning_room); the room gets brighter and the sunbeam wider."""
    g = 0.86 if W > H else 0.74
    if kind in ("morning_gap1", "morning_gap2"):
        return _morning_room(W, H, g, random.Random(48), open_=False, frac=0.33 if kind.endswith("1") else 0.66)
    return _background_base_ny(kind, W, H)


def prints_one(eyes="open", m=0, h=300, glow=False):
    """ep071 twist: Pip's jump prints in the fresh snow, pairs of paw prints that make a big number ONE (a slanted
    flag stroke + a tall line + a base) - 'the new year wrote hello: number one!'. glow = golden sparkles."""
    W, H = 900, 1200
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    C1, C2 = (120, 148, 205, 255), (175, 195, 235, 255)

    def paw(x, y, s=1.0):
        E(d, x, y + 10 * s, 30 * s, 22 * s, C1, ol=C2, w=4)
        for (dx, dy) in ((-30, -22), (-11, -36), (11, -36), (30, -22)):
            E(d, x + dx * s, y + dy * s, 10 * s, 9 * s, C1, w=0)
    pts = [(250, 330), (360, 200)]                       # the little flag stroke
    pts += [(470, 130 + k * 190) for k in range(6)]      # the tall line
    pts += [(280, 1080), (660, 1080)]                    # the base
    if glow:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        for (x, y) in pts:
            gd.ellipse([x - 110, y - 110, x + 110, y + 110], fill=(255, 236, 150, 170))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)))
        d = ImageDraw.Draw(im)
    for (x, y) in pts:
        paw(x - 36, y, 1.25)
        paw(x + 36, y + 20, 1.25)
    if glow:
        for (x, y) in ((140, 180), (760, 420), (150, 760), (780, 900), (600, 250)):
            d.polygon(star_pts(x, y, 34), fill=(255, 215, 90, 255), outline=OUT, width=4)
    return finish(im, (int(h * W / H), h))


CHARS.update({
    "prints_one": dict(fn=prints_one, kw=dict(), h=0.34),
    "prints_one_glow": dict(fn=prints_one, kw=dict(glow=True), h=0.34),
})


# ---- ep072 Days of the Week Song ----
WEEK_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WEEK_COLS = [(240, 100, 100, 255), (250, 160, 80, 255), (250, 210, 80, 255), (120, 200, 120, 255),
             (110, 160, 235, 255), (165, 125, 215, 255), (240, 140, 190, 255)]


def _week_icon(d, i, cx, cy, s):
    """Little picture for each day of Pip's week: Mon red ball (park jump), Tue bath bubbles, Wed star cookie,
    Thu music note (drum day), Fri heart (friends), Sat snowflake (snow day), Sun moon (cosy story day)."""
    if i == 0:
        E(d, cx, cy, 44 * s, 44 * s, (235, 80, 80, 255), w=7)
        d.arc([cx - 30 * s, cy - 30 * s, cx + 10 * s, cy + 10 * s], 180, 260, fill=(255, 200, 200, 255), width=int(8 * s))
    elif i == 1:
        for (dx, dy, r) in ((-18, 10, 26), (20, 14, 20), (2, -22, 22)):
            E(d, cx + dx * s, cy + dy * s, r * s, r * s, (200, 235, 255, 255), ol=(90, 150, 220, 255), w=5)
            E(d, cx + (dx - r * 0.35) * s, cy + (dy - r * 0.35) * s, r * 0.22 * s, r * 0.22 * s, (255, 255, 255, 255), w=0)
    elif i == 2:
        d.polygon(star_pts(cx, cy, 46 * s, 22 * s), fill=(235, 180, 100, 255), outline=OUT, width=6)
        for (dx, dy) in ((-10, -6), (12, 4), (0, 14)):
            E(d, cx + dx * s, cy + dy * s, 4 * s, 4 * s, (240, 110, 150, 255), w=0)
    elif i == 3:
        d.line([(cx + 14 * s, cy + 24 * s), (cx + 14 * s, cy - 40 * s)], fill=OUT, width=int(9 * s))
        d.polygon([(cx + 14 * s, cy - 40 * s), (cx + 44 * s, cy - 26 * s), (cx + 44 * s, cy - 10 * s), (cx + 14 * s, cy - 22 * s)], fill=OUT)
        E(d, cx - 4 * s, cy + 28 * s, 22 * s, 16 * s, (60, 160, 90, 255), w=6)
    elif i == 4:
        hx, hy, r = cx, cy + 8 * s, 34 * s
        d.ellipse([hx - r * 1.05, hy - r * 1.2, hx + r * 0.05, hy - r * 0.1], fill=(240, 90, 130, 255))
        d.ellipse([hx - r * 0.05, hy - r * 1.2, hx + r * 1.05, hy - r * 0.1], fill=(240, 90, 130, 255))
        d.polygon([(hx - r * 1.0, hy - r * 0.55), (hx + r * 1.0, hy - r * 0.55), (hx, hy + r * 0.85)], fill=(240, 90, 130, 255))
    elif i == 5:
        _flake(d, cx, cy, 44 * s, w=max(4, int(8 * s)))
    else:
        E(d, cx, cy, 40 * s, 40 * s, (255, 225, 120, 255), w=6)
        E(d, cx + 20 * s, cy - 14 * s, 34 * s, 34 * s, (255, 250, 235, 255), w=0)


def week_chart(eyes="open", m=0, h=200, today=-1, ticks=0, glow=False):
    """ep072: Mama's picture week chart on a cream board: seven tall day cards in rainbow colours (MON..SUN),
    each with its little picture. today=i puts a golden ring + star on that day; ticks=n puts a green smiley
    tick on the first n days (count the days up); glow = sparkles all around (payoff)."""
    from PIL import ImageFont as _IFw
    W, H = 1500, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if glow:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).rounded_rectangle([10, 60, W - 10, H - 10], 60, fill=(255, 236, 150, 200))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
        d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 70, W - 30, H - 30], 46, fill=(255, 251, 240, 255), outline=OUT, width=10)
    for x in (300, 750, 1200):
        d.rounded_rectangle([x - 18, 30, x + 18, 110], 16, fill=(200, 200, 215, 255), outline=OUT, width=6)
    f = _IFw.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", 62)
    cw, gap = 184, 17
    x0 = (W - (7 * cw + 6 * gap)) / 2
    for i in range(7):
        x = x0 + i * (cw + gap)
        y0, y1 = 120, H - 70
        if i == today:
            d.rounded_rectangle([x - 14, y0 - 14, x + cw + 14, y1 + 14], 34, fill=(255, 215, 90, 255), outline=OUT, width=6)
        d.rounded_rectangle([x, y0, x + cw, y1], 26, fill=(255, 255, 255, 255), outline=OUT, width=7)
        d.rounded_rectangle([x, y0, x + cw, y0 + 110], 26, fill=WEEK_COLS[i], outline=OUT, width=7)
        d.rectangle([x + 7, y0 + 70, x + cw - 7, y0 + 104], fill=WEEK_COLS[i])
        t = WEEK_DAYS[i][:3].upper()
        bb = d.textbbox((0, 0), t, font=f)
        d.text((x + cw / 2 - (bb[0] + bb[2]) / 2, y0 + 55 - (bb[1] + bb[3]) / 2), t, font=f, fill=(255, 255, 255, 255),
               stroke_width=4, stroke_fill=OUT)
        cx, cy = x + cw / 2, (y0 + 110 + y1) / 2
        _week_icon(d, i, cx, cy - 20, 1.25)
        if i < ticks:
            d.line([(cx - 42, cy + 95), (cx - 12, cy + 122), (cx + 44, cy + 62)], fill=OUT, width=22)
            d.line([(cx - 42, cy + 95), (cx - 12, cy + 122), (cx + 44, cy + 62)], fill=(110, 200, 130, 255), width=13)
        if i == today:
            d.polygon(star_pts(x + cw - 10, y0 - 4, 40), fill=(255, 215, 90, 255), outline=OUT, width=5)
    if glow:
        for (sx, sy, r) in ((60, 60, 34), (W - 60, 70, 30), (W / 2, 30, 26), (50, H - 50, 28), (W - 50, H - 40, 32)):
            _sparkle(d, sx, sy, r)
    return finish(im, (int(h * W / H), h))


def week_wheel(eyes="open", m=0, h=400, glow=False, face=True):
    """ep072 twist: the seven days as a round wheel (like a clock) of rainbow slices with their pictures and
    MON..SUN, a smiley sun in the middle and little arrows going round = 'the week goes round and round, and
    Saturday comes again'. glow = golden sparkles."""
    from PIL import ImageFont as _IFw
    W = H = 1100
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy, R = W / 2, H / 2, 470
    if glow:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).ellipse([cx - R - 40, cy - R - 40, cx + R + 40, cy + R + 40], fill=(255, 236, 150, 200))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
        d = ImageDraw.Draw(im)
    for i in range(7):
        a0 = -90 + i * 360 / 7 - 180 / 7
        d.pieslice([cx - R, cy - R, cx + R, cy + R], a0, a0 + 360 / 7, fill=WEEK_COLS[i], outline=OUT, width=9)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=OUT, width=10)
    f = _IFw.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", 60)
    for i in range(7):
        a = math.radians(-90 + i * 360 / 7)
        ix, iy = cx + math.cos(a) * R * 0.72, cy + math.sin(a) * R * 0.72
        E(d, ix, iy, 74, 74, (255, 255, 255, 235), w=5)
        _week_icon(d, i, ix, iy, 1.05)
        tx, ty = cx + math.cos(a) * R * 0.40, cy + math.sin(a) * R * 0.40
        t = WEEK_DAYS[i][:3].upper()
        bb = d.textbbox((0, 0), t, font=f)
        d.text((tx - (bb[0] + bb[2]) / 2, ty - (bb[1] + bb[3]) / 2), t, font=f, fill=(255, 255, 255, 255),
               stroke_width=4, stroke_fill=OUT)
    E(d, cx, cy, 105, 105, (255, 220, 90, 255), w=8)
    if face:
        E(d, cx - 34, cy - 14, 10, 14, OUT, w=0); E(d, cx + 34, cy - 14, 10, 14, OUT, w=0)
        d.arc([cx - 40, cy - 10, cx + 40, cy + 50], 20, 160, fill=OUT, width=9)
    for k in range(7):  # little 'round and round' arrows on the rim
        a = math.radians(-90 + k * 360 / 7 + 180 / 7)
        px, py = cx + math.cos(a) * (R + 12), cy + math.sin(a) * (R + 12)
        t = a + math.pi / 2
        d.polygon([(px + math.cos(t) * 34, py + math.sin(t) * 34),
                   (px - math.cos(t) * 10 + math.cos(a) * 24, py - math.sin(t) * 10 + math.sin(a) * 24),
                   (px - math.cos(t) * 10 - math.cos(a) * 24, py - math.sin(t) * 10 - math.sin(a) * 24)],
                  fill=(255, 255, 255, 255), outline=OUT, width=5)
    if glow:
        for (sx, sy, r) in ((90, 110, 40), (W - 90, 120, 36), (100, H - 110, 34), (W - 100, H - 100, 40)):
            _sparkle(d, sx, sy, r)
    return finish(im, (int(h * W / H), h))


CHARS.update({
    "week_chart": dict(fn=week_chart, kw=dict(), h=0.16),
    "week_chart_glow": dict(fn=week_chart, kw=dict(glow=True, ticks=7), h=0.16),
    "week_wheel": dict(fn=week_wheel, kw=dict(), h=0.30),
    "week_wheel_glow": dict(fn=week_wheel, kw=dict(glow=True), h=0.30),
})
for _i in range(7):
    CHARS["week_chart_%s" % WEEK_DAYS[_i][:3].lower()] = dict(fn=week_chart, kw=dict(today=_i), h=0.16)
for _n in range(8):
    CHARS["week_chart_t%d" % _n] = dict(fn=week_chart, kw=dict(ticks=_n, today=_n if _n < 7 else -1), h=0.16)
