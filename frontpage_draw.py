#!/usr/bin/env python3
"""Draws the broadsheet front page for Sunday 6 December 2026.

Everything on the page is drawn from code with PIL: flat editorial
illustrations, serif headlines, sourced captions. Rendered at 2x and
downscaled to 1024x1024 for clean anti-aliased type.
"""
from PIL import Image, ImageDraw, ImageFont

SS = 2
W = H = 1024
PAPER = (247, 243, 234)
INK = (22, 22, 22)
SOFT = (84, 80, 72)
RULE = (22, 22, 22)
ACCENT = (163, 22, 33)
NAVY = (29, 53, 87)
GOLD = (176, 132, 32)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(size * SS))


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w * SS or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, max_w, leading, fill=INK, align="left"):
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        lx = x
        if align == "center":
            lx = x + (max_w - draw.textlength(line, font=fnt) / SS) / 2
        draw.text((lx * SS, y * SS), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, x1, y, width=2, fill=RULE):
    draw.line([(x0 * SS, y * SS), (x1 * SS, y * SS)], fill=fill, width=int(width * SS))


def frame(draw, box, width=2):
    x0, y0, x1, y1 = [v * SS for v in box]
    draw.rectangle([x0, y0, x1, y1], outline=INK, width=int(width * SS))


def clip_rect(draw, box):
    return box


# ---------------- illustrations (flat editorial scenes) ----------------

def ill_lead(d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    # dawn sky bands
    bands = [(38, 48, 74), (62, 76, 106), (110, 116, 140), (168, 150, 128), (216, 178, 128)]
    for i, c in enumerate(bands):
        d.rectangle([x0 * SS, (y0 + h * i / 5) * SS, x1 * SS, (y0 + h * (i + 1) / 5 + 1) * SS], fill=c)
    # sun low on horizon
    sx, sy = x0 + w * 0.72, y0 + h * 0.62
    d.ellipse([(sx - 26) * SS, (sy - 26) * SS, (sx + 26) * SS, (sy + 26) * SS], fill=(238, 198, 110))
    # ground
    gy = y0 + h * 0.78
    d.rectangle([x0 * SS, gy * SS, x1 * SS, y1 * SS], fill=(30, 32, 40))
    # base buildings silhouette
    for bx, bw, bh in [(0.06, 0.16, 0.16), (0.24, 0.10, 0.22), (0.82, 0.13, 0.18)]:
        d.rectangle([(x0 + w * bx) * SS, (gy - h * bh) * SS, (x0 + w * (bx + bw)) * SS, gy * SS], fill=(24, 26, 34))
    # flagpole with flag at half-mast
    fx = x0 + w * 0.5
    d.line([(fx * SS, (y0 + h * 0.16) * SS), (fx * SS, gy * SS)], fill=(235, 230, 218), width=int(3 * SS))
    fw, fh = w * 0.17, h * 0.11
    fy = y0 + h * 0.30
    d.rectangle([fx * SS, fy * SS, (fx + fw) * SS, (fy + fh) * SS], fill=(238, 234, 224))
    for i in range(3):
        d.rectangle([fx * SS, (fy + fh * (2 * i + 1) / 7) * SS, (fx + fw) * SS, (fy + fh * (2 * i + 2) / 7) * SS], fill=ACCENT)
    d.rectangle([fx * SS, fy * SS, (fx + fw * 0.42) * SS, (fy + fh * 0.55) * SS], fill=NAVY)
    # thirteen candles along the ground
    for i in range(13):
        cx = x0 + w * (0.10 + 0.066 * i)
        cy = gy + h * 0.07
        d.ellipse([(cx - 3) * SS, (cy - 9) * SS, (cx + 3) * SS, (cy + 1) * SS], fill=(250, 206, 96))
        d.rectangle([(cx - 2) * SS, cy * SS, (cx + 2) * SS, (cy + 8) * SS], fill=(240, 236, 224))
    frame(d, box)


def ill_f16(d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0 * SS, y0 * SS, x1 * SS, (y0 + h * 0.55) * SS], fill=(150, 178, 198))
    d.rectangle([x0 * SS, (y0 + h * 0.55) * SS, x1 * SS, y1 * SS], fill=(46, 96, 128))
    # waves
    for i in range(6):
        wy = y0 + h * (0.62 + 0.06 * i)
        for j in range(5):
            wx = x0 + w * (0.06 + 0.19 * j + (0.05 if i % 2 else 0))
            d.arc([(wx) * SS, wy * SS, (wx + w * 0.09) * SS, (wy + 8) * SS], 180, 360, fill=(190, 216, 232), width=int(2 * SS))
    # coast of Oman (right headland)
    d.polygon([(x1 * SS, (y0 + h * 0.55) * SS), ((x0 + w * 0.78) * SS, (y0 + h * 0.55) * SS),
               ((x0 + w * 0.88) * SS, (y0 + h * 0.38) * SS), (x1 * SS, (y0 + h * 0.30) * SS)], fill=(196, 168, 120))
    # jet silhouette upper left
    jx, jy = x0 + w * 0.20, y0 + h * 0.20
    d.polygon([((jx - 40) * SS, (jy + 2) * SS), ((jx - 26) * SS, (jy - 3) * SS), ((jx - 12) * SS, (jy - 12) * SS),
               ((jx - 4) * SS, (jy - 4) * SS), ((jx + 34) * SS, (jy - 2) * SS), ((jx + 44) * SS, (jy + 1) * SS),
               ((jx + 32) * SS, (jy + 4) * SS), ((jx - 2) * SS, (jy + 5) * SS), ((jx - 14) * SS, (jy + 13) * SS),
               ((jx - 24) * SS, (jy + 5) * SS)], fill=(40, 48, 60))
    # parachute + pilot descending centre
    px, py = x0 + w * 0.47, y0 + h * 0.30
    d.pieslice([(px - 26) * SS, (py - 16) * SS, (px + 26) * SS, (py + 18) * SS], 180, 360, fill=(238, 120, 40))
    d.line([((px - 24) * SS, (py + 2) * SS), (px * SS, (py + 26) * SS)], fill=INK, width=int(1.6 * SS))
    d.line([((px + 24) * SS, (py + 2) * SS), (px * SS, (py + 26) * SS)], fill=INK, width=int(1.6 * SS))
    d.ellipse([(px - 4) * SS, (py + 26) * SS, (px + 4) * SS, (py + 34) * SS], fill=INK)
    d.line([(px * SS, (py + 34) * SS), (px * SS, (py + 46) * SS)], fill=INK, width=int(3 * SS))
    # drone boat below
    bx, by = x0 + w * 0.47, y0 + h * 0.80
    d.polygon([((bx - 34) * SS, by * SS), ((bx + 34) * SS, by * SS), ((bx + 24) * SS, (by + 12) * SS), ((bx - 24) * SS, (by + 12) * SS)], fill=(230, 232, 236))
    d.rectangle([(bx - 12) * SS, (by - 9) * SS, (bx + 12) * SS, by * SS], fill=(120, 132, 146))
    d.line([(bx * SS, (by - 9) * SS), (bx * SS, (by - 22) * SS)], fill=(230, 232, 236), width=int(2 * SS))
    d.ellipse([(bx - 3) * SS, (by - 27) * SS, (bx + 3) * SS, (by - 21) * SS], fill=ACCENT)
    frame(d, box)


def ill_tunnel(d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(58, 56, 54))
    # tunnel bore
    cx, cy = x0 + w * 0.5, y0 + h * 0.52
    d.ellipse([(cx - w * 0.34) * SS, (cy - h * 0.42) * SS, (cx + w * 0.34) * SS, (cy + h * 0.46) * SS], fill=(24, 22, 20))
    d.ellipse([(cx - w * 0.27) * SS, (cy - h * 0.34) * SS, (cx + w * 0.27) * SS, (cy + h * 0.38) * SS], fill=(38, 34, 30))
    # road
    ry = cy + h * 0.30
    d.rectangle([(cx - w * 0.27) * SS, ry * SS, (cx + w * 0.27) * SS, (cy + h * 0.38) * SS], fill=(70, 68, 64))
    # truck with flame (left inside bore)
    tx, ty = cx - w * 0.16, ry - 16
    d.rectangle([tx * SS, (ty - 16) * SS, (tx + 52) * SS, ty * SS], fill=(150, 146, 138))
    d.rectangle([(tx + 52) * SS, (ty - 11) * SS, (tx + 66) * SS, ty * SS], fill=(120, 118, 112))
    for wx in (tx + 10, tx + 42, tx + 58):
        d.ellipse([(wx - 4) * SS, ty * SS, (wx + 4) * SS, (ty + 8) * SS], fill=(16, 16, 16))
    for fx, fh, fc in [(tx + 14, 26, (238, 120, 40)), (tx + 26, 34, (246, 160, 48)), (tx + 38, 22, (250, 206, 96))]:
        d.polygon([(fx * SS, (ty - 16) * SS), ((fx + 5) * SS, (ty - 16 - fh) * SS), ((fx + 10) * SS, (ty - 16) * SS)], fill=fc)
    # smoke curls
    for i in range(4):
        sx = tx + 8 + i * 14
        d.ellipse([(sx - 7) * SS, (ty - 44 - i * 3) * SS, (sx + 7) * SS, (ty - 32 - i * 3) * SS], fill=(96, 92, 86))
    # bus behind (right)
    bx, by = cx + w * 0.10, ry - 15
    d.rounded_rectangle([bx * SS, (by - 15) * SS, (bx + 58) * SS, by * SS], radius=int(5 * SS), fill=(196, 178, 110))
    for i in range(4):
        d.rectangle([(bx + 5 + i * 13) * SS, (by - 12) * SS, (bx + 14 + i * 13) * SS, (by - 5) * SS], fill=(52, 62, 74))
    for wx in (bx + 11, bx + 46):
        d.ellipse([(wx - 4) * SS, by * SS, (wx + 4) * SS, (by + 8) * SS], fill=(16, 16, 16))
    frame(d, box)


def ill_riyadh(d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(206, 172, 120))
    d.rectangle([x0 * SS, y0 * SS, x1 * SS, (y0 + h * 0.45) * SS], fill=(238, 206, 150))
    gy = y0 + h * 0.86
    d.rectangle([x0 * SS, gy * SS, x1 * SS, y1 * SS], fill=(150, 116, 76))
    # skyline
    for bx, bw, bh in [(0.04, 0.10, 0.30), (0.16, 0.08, 0.20), (0.66, 0.09, 0.26), (0.78, 0.11, 0.34), (0.90, 0.07, 0.22)]:
        d.rectangle([(x0 + w * bx) * SS, (gy - h * bh) * SS, (x0 + w * (bx + bw)) * SS, gy * SS], fill=(120, 92, 60))
    # Al Faisaliah pyramid tower centre
    tx = x0 + w * 0.47
    d.polygon([((tx - w * 0.09) * SS, gy * SS), ((tx + w * 0.09) * SS, gy * SS), (tx * SS, (gy - h * 0.52) * SS)], fill=(104, 78, 50))
    d.ellipse([(tx - 6) * SS, (gy - h * 0.34) * SS, (tx + 6) * SS, (gy - h * 0.34 + 12) * SS], fill=(250, 220, 140))
    # missile arc + intercept burst
    pts = []
    for i in range(21):
        t = i / 20
        mx = x0 + w * (0.06 + 0.52 * t)
        my = y0 + h * (0.16 + 0.34 * t - 0.30 * t * t)
        pts.append((mx * SS, my * SS))
    d.line(pts, fill=ACCENT, width=int(3.2 * SS))
    ex, ey = pts[-1][0] / SS, pts[-1][1] / SS
    for ang in range(0, 360, 45):
        import math
        d.line([(ex * SS, ey * SS), ((ex + 16 * math.cos(math.radians(ang))) * SS, (ey + 16 * math.sin(math.radians(ang))) * SS)], fill=(250, 180, 60), width=int(3 * SS))
    d.ellipse([(ex - 6) * SS, (ey - 6) * SS, (ex + 6) * SS, (ey + 6) * SS], fill=(255, 230, 160))
    # incoming missile small
    d.polygon([((x0 + w * 0.04) * SS, (y0 + h * 0.13) * SS), ((x0 + w * 0.10) * SS, (y0 + h * 0.17) * SS), ((x0 + w * 0.05) * SS, (y0 + h * 0.19) * SS)], fill=(70, 64, 58))
    frame(d, box)


def ill_f1(d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0 * SS, y0 * SS, x1 * SS, (y0 + h * 0.5) * SS], fill=(240, 170, 100))
    d.rectangle([x0 * SS, (y0 + h * 0.5) * SS, x1 * SS, y1 * SS], fill=(70, 66, 78))
    d.ellipse([(x0 + w * 0.78) * SS, (y0 + h * 0.10) * SS, (x0 + w * 0.90) * SS, (y0 + h * 0.34) * SS], fill=(252, 214, 130))
    # track ribbon
    d.polygon([(x0 * SS, (y0 + h * 0.78) * SS), (x1 * SS, (y0 + h * 0.62) * SS), (x1 * SS, (y0 + h * 0.80) * SS), (x0 * SS, (y0 + h * 0.96) * SS)], fill=(44, 42, 52))
    d.line([(x0 * SS, (y0 + h * 0.87) * SS), (x1 * SS, (y0 + h * 0.71) * SS)], fill=(240, 238, 230), width=int(2 * SS))
    # F1 car silhouette
    cx, cy = x0 + w * 0.42, y0 + h * 0.74
    d.polygon([((cx - 52) * SS, cy * SS), ((cx - 30) * SS, (cy - 8) * SS), ((cx - 6) * SS, (cy - 9) * SS),
               ((cx + 6) * SS, (cy - 16) * SS), ((cx + 16) * SS, (cy - 9) * SS), ((cx + 44) * SS, (cy - 6) * SS),
               ((cx + 54) * SS, cy * SS)], fill=(18, 18, 22))
    d.rectangle([(cx - 58) * SS, (cy - 16) * SS, (cx - 49) * SS, (cy - 5) * SS], fill=(18, 18, 22))
    d.rectangle([(cx + 46) * SS, (cy - 3) * SS, (cx + 58) * SS, cy * SS], fill=(18, 18, 22))
    d.polygon([((cx - 30) * SS, (cy - 8) * SS), ((cx + 30) * SS, (cy - 6) * SS), ((cx + 34) * SS, (cy - 2) * SS), ((cx - 26) * SS, (cy - 4) * SS)], fill=(196, 40, 44))
    d.ellipse([(cx + 4) * SS, (cy - 20) * SS, (cx + 14) * SS, (cy - 11) * SS], fill=(240, 200, 60))
    for wx in (cx - 34, cx + 34):
        d.ellipse([(wx - 9) * SS, (cy - 4) * SS, (wx + 9) * SS, (cy + 14) * SS], fill=(10, 10, 12))
        d.ellipse([(wx - 3) * SS, (cy + 2) * SS, (wx + 3) * SS, (cy + 8) * SS], fill=(200, 200, 204))
    # floodlight pylons
    for px in (0.10, 0.88):
        lx = x0 + w * px
        d.line([(lx * SS, (y0 + h * 0.62) * SS), (lx * SS, (y0 + h * 0.30) * SS)], fill=(52, 50, 60), width=int(3 * SS))
        d.rectangle([(lx - 9) * SS, (y0 + h * 0.22) * SS, (lx + 9) * SS, (y0 + h * 0.30) * SS], fill=(52, 50, 60))
        for i in range(3):
            d.ellipse([(lx - 7 + i * 6) * SS, (y0 + h * 0.24) * SS, (lx - 3 + i * 6) * SS, (y0 + h * 0.28) * SS], fill=(255, 244, 190))
    # chequered flag corner
    fx, fy = x0 + w * 0.06, y0 + h * 0.08
    for r in range(3):
        for c in range(4):
            col = (20, 20, 20) if (r + c) % 2 == 0 else (245, 245, 245)
            d.rectangle([(fx + c * 7) * SS, (fy + r * 7) * SS, (fx + c * 7 + 7) * SS, (fy + r * 7 + 7) * SS], fill=col)
    frame(d, box)


def ill_nvidia(d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(24, 30, 26))
    # chart grid
    for i in range(1, 5):
        gy = y0 + h * i / 5
        d.line([(x0 * SS, gy * SS), (x1 * SS, gy * SS)], fill=(52, 64, 56), width=int(1 * SS))
    # falling line
    pts = [(0.06, 0.24), (0.22, 0.30), (0.38, 0.26), (0.52, 0.44), (0.66, 0.52), (0.80, 0.74), (0.94, 0.80)]
    d.line([((x0 + w * px) * SS, (y0 + h * py) * SS) for px, py in pts], fill=(240, 90, 80), width=int(3 * SS))
    for px, py in pts:
        d.ellipse([(x0 + w * px - 3) * SS, (y0 + h * py - 3) * SS, (x0 + w * px + 3) * SS, (y0 + h * py + 3) * SS], fill=(250, 200, 190))
    # chip
    cx, cy = x0 + w * 0.30, y0 + h * 0.62
    s = min(w, h) * 0.20
    for i in range(5):
        off = -s + i * (2 * s / 4)
        d.line([((cx + off) * SS, (cy - s - 8) * SS), ((cx + off) * SS, (cy - s) * SS)], fill=(180, 190, 180), width=int(2.4 * SS))
        d.line([((cx + off) * SS, (cy + s) * SS), ((cx + off) * SS, (cy + s + 8) * SS)], fill=(180, 190, 180), width=int(2.4 * SS))
        d.line([((cx - s - 8) * SS, (cy + off) * SS), ((cx - s) * SS, (cy + off) * SS)], fill=(180, 190, 180), width=int(2.4 * SS))
        d.line([((cx + s) * SS, (cy + off) * SS), ((cx + s + 8) * SS, (cy + off) * SS)], fill=(180, 190, 180), width=int(2.4 * SS))
    d.rectangle([(cx - s) * SS, (cy - s) * SS, (cx + s) * SS, (cy + s) * SS], fill=(110, 190, 90), outline=(16, 20, 16), width=int(2 * SS))
    d.rectangle([(cx - s * 0.55) * SS, (cy - s * 0.55) * SS, (cx + s * 0.55) * SS, (cy + s * 0.55) * SS], fill=(70, 140, 60))
    # -7.8% tag
    fnt = font(SANS_B, 17)
    d.text(((x0 + w * 0.68) * SS, (y0 + h * 0.30) * SS), "-7.8%", font=fnt, fill=(250, 120, 110))
    frame(d, box)


# ---------------- page layout ----------------

LEAD = {
    "kicker": "THE LEAD STORY",
    "dateline": "FORT HOOD, TEXAS",
    "headline": "\u2018Justice finally came\u2019: first US military execution since 1961",
    "caption": ("Former Army Maj. Nidal Hasan, who killed 13 soldiers here in 2009, was executed by a "
                "volunteer firing squad on Saturday and pronounced dead at 1:17 p.m. CST. About 55 "
                "relatives and survivors watched. Kimberly Munley, shot in the attack, said: \u2018Today, "
                "my faith in the justice system has been restored.\u2019"),
    "chips": ["13 killed in 2009", "First since 1961", "17 years on"],
    "source": "AP \u00b7 6 December 2026",
}

PANELS_ROW2 = [
    {
        "dateline": "WASHINGTON",
        "headline": "Friendly fire now leading theory in F-16 loss over Hormuz",
        "caption": ("The pilot ejected on Friday and was picked up by a Saronic Corsair drone boat off "
                    "Oman. People familiar with the first US review say another US F-16\u2019s missile likely "
                    "downed the jet; the Air Force chief called any verdict \u2018premature\u2019."),
        "source": "Air & Space Forces Magazine \u00b7 CENTCOM \u00b7 6 December 2026",
        "ill": ill_f16,
    },
    {
        "dateline": "FUDING, CHINA",
        "headline": "26 dead as truck fire fills Fujian tunnel with smoke",
        "caption": ("A semi-trailer\u2019s tyre caught fire 600 metres from the Jikeng Tunnel exit late on "
                    "Friday, igniting plastic goods. Most victims were on a bus trapped behind it: 22 died "
                    "at the scene, four in hospital. The driver is detained; Beijing oversees the probe."),
        "source": "CCTV via Reuters \u00b7 6 December 2026",
        "ill": ill_tunnel,
    },
]

PANELS_ROW3 = [
    {
        "dateline": "RIYADH",
        "headline": "Coalition bombs Sanaa as Houthis threaten Riyadh towers",
        "caption": ("After intercepting a ballistic missile aimed at Riyadh early on Saturday, the "
                    "Saudi-led coalition launched a \u2018decisive response\u2019; explosions rocked Sanaa overnight. "
                    "The Houthis warned airlines off Saudi airspace and threatened two Riyadh landmarks."),
        "source": "Reuters \u00b7 AFP \u00b7 6 December 2026",
        "ill": ill_riyadh,
    },
    {
        "dateline": "ABU DHABI",
        "headline": "One last race: Yas Marina settles F1\u2019s final fights today",
        "caption": ("Lights out at 17:00 local over 58 laps. Champion Kimi Antonelli (427 pts) starts "
                    "behind Isack Hadjar\u2019s pole; Russell, Hamilton and Norris fight for third, and Red "
                    "Bull and McLaren begin level on 456."),
        "source": "Formula 1 \u00b7 FIA \u00b7 6 December 2026",
        "ill": ill_f1,
    },
    {
        "dateline": "NEW YORK",
        "headline": "Nvidia races Wednesday deadline after admitting controls failed",
        "caption": ("The AI chip giant told the SEC on Friday it had found \u2018material weaknesses\u2019 in "
                    "its financial controls; past assurances \u2018should no longer be relied upon\u2019. Shares "
                    "fell 7.8% to $138.81; the 10-Q is due by 9 December."),
        "source": "SEC filing \u00b7 MarketWatch \u00b7 6 December 2026",
        "ill": ill_nvidia,
    },
]

BRIEFS = [
    ("ATLANTA", "No. 1 Georgia beat Texas 34\u201317 for a third straight SEC title; the playoff bracket is set today.", "AP"),
    ("BALI", "New Asia Forum closes with a $194bn pipeline, 30+ MoUs and PLN\u2019s 100GW solar plan.", "Caixin"),
    ("GAZA CITY", "Winter floods hit 12 displacement camps; WHO counts 570 meningitis cases since mid-October.", "WHO"),
]


def panel(d, x, y, w, story, ill_h, head_size, cap_size, head_lead, cap_lead):
    story["ill"](d, (x, y, x + w, y + ill_h))
    yy = y + ill_h + 7
    yy = text_block(d, (x, yy), story["dateline"] + " \u2014", font(SANS_B, 11), w, 13.5, fill=ACCENT)
    yy = text_block(d, (x, yy + 1), story["headline"], font(SERIF_B, head_size), w, head_lead)
    yy = text_block(d, (x, yy + 3), story["caption"], font(SANS, cap_size), w, cap_lead, fill=(38, 36, 32))
    yy = text_block(d, (x, yy + 3), story["source"], font(SANS_B, 10), w, 12.5, fill=SOFT)
    return yy


def build(out_path):
    img = Image.new("RGB", (W * SS, H * SS), PAPER)
    d = ImageDraw.Draw(img)
    M = 28
    CW = W - 2 * M

    # masthead
    rule(d, M, W - M, 20, 3)
    text_block(d, (M, 27), "SUNDAY, DECEMBER 6, 2026 \u00b7 WORLD NEWS \u00b7 ONE PAGE", font(SANS_B, 12.5), CW, 15, fill=SOFT, align="center")
    text_block(d, (M, 44), "THE WORLD IN ONE PAGE", font(SERIF_B, 48), CW, 54, align="center")
    rule(d, M, W - M, 104, 4)
    rule(d, M, W - M, 111, 1.5)

    # lead story
    y = 119
    text_block(d, (M, y), LEAD["kicker"], font(SANS_B, 11.5), CW, 14, fill=ACCENT)
    y = text_block(d, (M, y + 14), LEAD["headline"], font(SERIF_B, 32), CW, 37.5)
    y += 4
    ill_w = 540
    ill_h = 172
    ill_lead(d, (M, y, M + ill_w, y + ill_h))
    tx = M + ill_w + 20
    tw = W - M - tx
    ty = y
    ty = text_block(d, (tx, ty), LEAD["dateline"] + " \u2014", font(SANS_B, 12.5), tw, 15.5, fill=ACCENT)
    ty = text_block(d, (tx, ty + 2), LEAD["caption"], font(SANS, 14.5), tw, 18.5, fill=(38, 36, 32))
    ty += 6
    cx = tx
    for chip in LEAD["chips"]:
        fnt = font(SANS_B, 11.5)
        cw = d.textlength(chip, font=fnt) / SS + 16
        d.rounded_rectangle([cx * SS, ty * SS, (cx + cw) * SS, (ty + 20) * SS], radius=int(10 * SS), outline=NAVY, width=int(1.6 * SS))
        d.text(((cx + 8) * SS, (ty + 3.5) * SS), chip, font=fnt, fill=NAVY)
        cx += cw + 8
    text_block(d, (tx, ty + 25), LEAD["source"], font(SANS_B, 11), tw, 13.5, fill=SOFT)
    y = max(y + ill_h, ty + 42) + 8
    rule(d, M, W - M, y, 2)
    y += 9

    # row 2: two panels
    gap = 20
    pw2 = (CW - gap) / 2
    b1 = panel(d, M, y, pw2, PANELS_ROW2[0], 76, 19.5, 13.5, 23.5, 17.5)
    b2 = panel(d, M + pw2 + gap, y, pw2, PANELS_ROW2[1], 76, 19.5, 13.5, 23.5, 17.5)
    d.line([((M + pw2 + gap / 2) * SS, y * SS), ((M + pw2 + gap / 2) * SS, max(b1, b2) * SS)], fill=(190, 184, 168), width=int(1.4 * SS))
    y = max(b1, b2) + 8
    rule(d, M, W - M, y, 2)
    y += 9

    # row 3: three panels
    pw3 = (CW - 2 * gap) / 3
    bottoms = []
    for i, story in enumerate(PANELS_ROW3):
        bottoms.append(panel(d, M + i * (pw3 + gap), y, pw3, story, 62, 16.5, 12.8, 20.5, 16.5))
    for i in (1, 2):
        vx = M + i * pw3 + (i - 0.5) * gap
        d.line([(vx * SS, y * SS), (vx * SS, max(bottoms) * SS)], fill=(190, 184, 168), width=int(1.4 * SS))
    y = max(bottoms) + 8
    rule(d, M, W - M, y, 2)
    y += 8

    # in-brief strip
    text_block(d, (M, y), "IN BRIEF", font(SANS_B, 11.5), CW, 14, fill=ACCENT)
    y += 16
    bb = []
    for i, (city, txt, src) in enumerate(BRIEFS):
        bx = M + i * (pw3 + gap)
        yy = text_block(d, (bx, y), city + " \u2014 " + txt, font(SANS, 11.5), pw3, 14.5, fill=(38, 36, 32))
        bb.append(text_block(d, (bx, yy + 1), src + " \u00b7 6 Dec 2026", font(SANS_B, 9.5), pw3, 11.5, fill=SOFT))
    y = max(bb) + 6
    rule(d, M, W - M, y, 1.5)
    text_block(d, (M, y + 5), "All the day\u2019s news, one page.", font(SERIF_B, 15), CW, 19, align="center")
    text_block(d, (M, y + 24), "Every story above names its source and is dated Sunday 6 December 2026 (UTC).", font(SANS, 10), CW, 12.5, fill=SOFT, align="center")

    img = img.resize((W, H), Image.LANCZOS)
    img.save(out_path, "PNG", optimize=True)


if __name__ == "__main__":
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
