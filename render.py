#!/usr/bin/env python3
"""Render the Sunday 6 December 2026 front page (1024x1024 PNG).

Build-time artwork generator for the make.fun entry; main.ts publishes the
resulting entry.png byte for byte. Deterministic: same input, same bytes.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234)
INK = (26, 24, 22)
MUTED = (92, 86, 76)
RED = (163, 22, 33)
NAVY = (22, 50, 79)
GOLD = (160, 110, 24)
TEAL = (18, 102, 110)
RULE = (60, 55, 48)

FD = "/usr/share/fonts/truetype/liberation/"
SERIF_B = FD + "LiberationSerif-Bold.ttf"
SERIF_I = FD + "LiberationSerif-Italic.ttf"
SANS = FD + "LiberationSans-Regular.ttf"
SANS_B = FD + "LiberationSans-Bold.ttf"
SANS_I = FD + "LiberationSans-Italic.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def wrap(text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def para(x, y, text, font, max_w, lh, fill=INK):
    for ln in wrap(text, font, max_w):
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def kicker(x, y, text, color=RED):
    d.text((x, y), text, font=F(SANS_B, 14), fill=color)
    return y + 20


def source(x, y, text):
    d.text((x, y), text, font=F(SANS_I, 13), fill=MUTED)
    return y + 17


def hrule(x0, x1, y, wdt=2):
    d.line([(x0, y), (x1, y)], fill=RULE, width=wdt)


# ---------- masthead (ends y=148) ----------
d.text((40, 20), "WORLD NEWS · ONE PAGE · SUNDAY EDITION", font=F(SANS_B, 14), fill=RED)
d.text((984, 20), "6 DECEMBER 2026", font=F(SANS_B, 14), fill=RED, anchor="ra")
title = "THE WORLD TODAY"
tf = F(SERIF_B, 56)
d.text(((W - d.textlength(title, font=tf)) / 2, 40), title, font=tf, fill=INK)
sub = "Sunday, 6 December 2026 — the day's biggest stories, sourced and dated"
sf = F(SERIF_I, 18)
d.text(((W - d.textlength(sub, font=sf)) / 2, 106), sub, font=sf, fill=MUTED)
hrule(40, 984, 134, 4)
hrule(40, 984, 141, 1)

# ---------- lead story (left) ----------
LX, LW = 40, 560
y = kicker(LX, 156, "PAKISTAN · LEAD STORY")
y = para(LX, y, "Hostage Standoff at Pakistan's Flagship Mine Enters Second Day",
         F(SERIF_B, 32), LW, 36)
ix, iy, iw, ih = LX, y + 6, LW, 118
d.rectangle([ix, iy, ix + iw, iy + ih], fill=(233, 220, 196))
d.ellipse([ix + iw - 110, iy + 10, ix + iw - 64, iy + 56], fill=(232, 164, 60))
d.polygon([(ix, iy + ih), (ix + 130, iy + 30), (ix + 270, iy + ih)], fill=(150, 108, 74))
d.polygon([(ix + 190, iy + ih), (ix + 340, iy + 42), (ix + 480, iy + ih)], fill=(120, 84, 56))
d.polygon([(ix + 380, iy + ih), (ix + 500, iy + 62), (ix + iw, iy + ih)], fill=(96, 66, 44))
hx = ix + 84
d.line([(hx, iy + ih), (hx + 24, iy + 48)], fill=INK, width=4)
d.line([(hx + 48, iy + ih), (hx + 24, iy + 48)], fill=INK, width=4)
d.line([(hx + 7, iy + 86), (hx + 41, iy + 86)], fill=INK, width=3)
d.ellipse([hx + 17, iy + 41, hx + 31, iy + 55], outline=INK, width=3)
for tx in (ix + 210, ix + 290, ix + 370):
    d.polygon([(tx, iy + ih), (tx + 28, iy + ih - 30), (tx + 56, iy + ih)], fill=(245, 240, 228), outline=INK)
d.rectangle([ix, iy, ix + iw, iy + ih], outline=RULE, width=2)
y = iy + ih + 8
y = para(LX, y,
         "Balochistan Liberation Front fighters who stormed Barrick's Reko Diq "
         "copper-gold camp before dawn on Saturday still hold about two dozen "
         "hostages, including at least two Australians, as security forces press "
         "a rescue operation. Officials say eight people were killed and 14 "
         "wounded; more than 950 were brought to safety. Prime Minister Shehbaz "
         "Sharif called the hostages' safe recovery the \"top priority\".",
         F(SANS, 16), LW, 21)
lead_end = source(LX, y + 3, "Reuters / AFP — 6 December 2026")

# ---------- Hormuz (right column) ----------
RX, RW = 632, 352
d.line([(616, 156), (616, 556)], fill=RULE, width=1)
y = kicker(RX, 156, "STRAIT OF HORMUZ", NAVY)
y = para(RX, y, "Tankers Hit, a Jet Down, and Two Stories at Hormuz",
         F(SERIF_B, 23), RW, 27)
ix, iy, iw, ih = RX, y + 4, RW, 88
d.rectangle([ix, iy, ix + iw, iy + ih], fill=(196, 222, 235))
d.rectangle([ix, iy + ih - 28, ix + iw, iy + ih], fill=(38, 92, 130))
ty = iy + ih - 38
d.polygon([(ix + 26, ty), (ix + 180, ty), (ix + 164, ty + 16), (ix + 44, ty + 16)], fill=(40, 40, 44))
d.rectangle([ix + 48, ty - 11, ix + 78, ty], fill=(150, 44, 40))
d.rectangle([ix + 132, ty - 16, ix + 158, ty], fill=(230, 230, 225), outline=INK)
d.polygon([(ix + 78, ty - 20), (ix + 89, ty - 31), (ix + 97, ty - 18)], fill=(240, 150, 40))
jx, jy = ix + 232, iy + 18
d.polygon([(jx, jy + 6), (jx + 44, jy + 2), (jx + 72, jy + 12), (jx + 44, jy + 20), (jx + 6, jy + 18)], fill=(70, 76, 84))
d.polygon([(jx + 24, jy + 6), (jx + 38, jy - 8), (jx + 50, jy + 4)], fill=(70, 76, 84))
d.polygon([(jx + 2, jy + 6), (jx - 4, jy - 4), (jx + 10, jy + 2)], fill=(70, 76, 84))
d.line([(jx - 26, jy + 16), (jx - 8, jy + 13)], fill=(255, 255, 255), width=3)
d.rectangle([ix, iy, ix + iw, iy + ih], outline=RULE, width=2)
y = iy + ih + 7
y = para(RX, y,
         "A tanker caught fire after a projectile strike 18 nautical miles east "
         "of Fujairah early Saturday; its crew put out the blaze unhurt, UKMTO "
         "said. Iran insists the US F-16 lost near the strait on Friday fell to "
         "friendly fire; Pentagon sources suspect an Iranian missile. The pilot, "
         "rescued by a drone boat off Oman, is in good condition, CENTCOM says.",
         F(SANS, 15), RW, 20)
hormuz_end = source(RX, y + 3, "Reuters / UKMTO / CENTCOM — 6 December 2026")

ROW1_END = max(lead_end, hormuz_end)
hrule(40, 984, ROW1_END + 8, 2)

# ---------- card helper for rows 2 and 3 ----------
def card(x, y0, w, kick, kcolor, headline, body, src, draw_scene):
    y = kicker(x, y0, kick, kcolor)
    y = para(x, y, headline, F(SERIF_B, 22), w, 26)
    ix, iy, iw, ih = x, y + 4, 146, 80
    draw_scene(ix, iy, iw, ih)
    d.rectangle([ix, iy, ix + iw, iy + ih], outline=RULE, width=2)
    body_end = para(x + 160, iy + 1, body, F(SANS, 15), w - 160, 20)
    return source(x, max(iy + ih, body_end) + 5, src)


def scene_gambia(ix, iy, iw, ih):
    d.rectangle([ix, iy, ix + iw, iy + ih], fill=(238, 232, 214))
    d.rounded_rectangle([ix + 30, iy + 20, ix + 104, iy + 72], 8, fill=(120, 120, 124), outline=INK)
    d.rectangle([ix + 30, iy + 20, ix + 104, iy + 32], fill=(90, 90, 96))
    d.line([(ix + 52, iy + 26), (ix + 82, iy + 26)], fill=PAPER, width=4)
    for mx, my in [(ix + 46, iy + 44), (ix + 66, iy + 52), (ix + 86, iy + 42), (ix + 56, iy + 60)]:
        d.ellipse([mx, my, mx + 12, my + 12], fill=(245, 245, 240), outline=INK)
    d.rectangle([ix + 112, iy + 6, ix + 140, iy + 15], fill=(206, 17, 38))
    d.rectangle([ix + 112, iy + 17, ix + 140, iy + 26], fill=(12, 27, 140))
    d.rectangle([ix + 112, iy + 28, ix + 140, iy + 37], fill=(58, 119, 40))


def scene_gaza(ix, iy, iw, ih):
    d.rectangle([ix, iy, ix + iw, iy + ih], fill=(200, 212, 222))
    for rx in range(ix + 8, ix + iw - 6, 14):
        d.line([(rx, iy + 5), (rx - 5, iy + 22)], fill=(90, 120, 150), width=2)
    for tx in (ix + 12, ix + 54, ix + 96):
        d.polygon([(tx, iy + 60), (tx + 19, iy + 34), (tx + 38, iy + 60)], fill=(240, 238, 230), outline=INK)
    d.rectangle([ix, iy + 60, ix + iw, iy + ih], fill=(96, 128, 156))
    for wx in range(ix + 6, ix + iw - 16, 22):
        d.arc([wx, iy + 64, wx + 18, iy + 74], 0, 180, fill=(220, 235, 245), width=2)


def scene_nino(ix, iy, iw, ih):
    d.rectangle([ix, iy, ix + iw, iy + ih], fill=(252, 240, 220))
    d.text((ix + 12, iy + 8), "+3.7°C", font=F(SERIF_B, 30), fill=RED)
    d.text((ix + 12, iy + 46), "Pacific seas vs", font=F(SANS, 12), fill=INK)
    d.text((ix + 12, iy + 60), "normal, Dec–Feb", font=F(SANS, 12), fill=INK)


def scene_markets(ix, iy, iw, ih):
    d.rectangle([ix, iy, ix + iw, iy + ih], fill=(240, 242, 246))
    pts = [(ix + 10, iy + 14), (ix + 34, iy + 26), (ix + 56, iy + 20),
           (ix + 80, iy + 40), (ix + 104, iy + 34), (ix + 136, iy + 62)]
    d.line(pts, fill=RED, width=3)
    d.polygon([(ix + 136, iy + 62), (ix + 124, iy + 58), (ix + 130, iy + 48)], fill=RED)
    d.text((ix + 10, iy + 64), "S&P 500 −1.47%", font=F(SANS_B, 12), fill=INK)


# ---------- middle row ----------
MY = ROW1_END + 22
d.line([(512, MY), (512, MY + 178)], fill=RULE, width=1)
g_end = card(40, MY, 456, "THE GAMBIA · ELECTION", TEAL,
             "Gambia Counts Its Marbles as Barrow Chases a Third Term",
             "Stations are counting marble ballots after 1.15 million Gambians "
             "voted in a single-round election: most votes wins, no run-off. "
             "Results are due Sunday night; a November survey put Barrow at 37.9%.",
             "Reuters / AP — 6 December 2026", scene_gambia)
z_end = card(528, MY, 456, "GAZA · HUMANITARIAN", RED,
             "Storms Flood Gaza's Tent Cities as Meningitis Spreads",
             "Overnight storms flooded 12 displacement camps, affecting 4,000+ "
             "people, as rain mixed with sewage. WHO warns meningitis is "
             "surging: 570 cases since mid-October, four times last year.",
             "Al Jazeera / WHO — 6 December 2026", scene_gaza)
ROW2_END = max(g_end, z_end)
hrule(40, 984, ROW2_END + 8, 2)

# ---------- bottom row ----------
BY = ROW2_END + 22
d.line([(512, BY), (512, BY + 150)], fill=RULE, width=1)
e_end = card(40, BY, 456, "CLIMATE · EL NIÑO", GOLD,
             "Record El Niño Peaks This Month, UN Warns",
             "WMO says this El Niño is the strongest since 1950 — \"literally "
             "off our monitoring charts\" — dwarfing 2015–16's 2.6°C peak. It "
             "should persist through March; 2027 may be hottest yet.",
             "WMO / UN News — 6 December 2026", scene_nino)
m_end = card(528, BY, 456, "MARKETS · FED WEEK", NAVY,
             "AI Selloff Meets a Jobs Shock as Fed Week Opens",
             "US payrolls fell 6,000 in November vs +90,000 forecast — first "
             "drop since July (BLS). WSJ: OpenAI revenue runs ~20% below "
             "target. Bitcoin slid under $50,000.",
             "BLS / Wall Street Journal — 6 December 2026", scene_markets)

# ---------- ticker + footer ----------
TY = 968
d.rectangle([0, TY, W, TY + 28], fill=INK)
ticker = ("S&P 500 7,297.07 ▼1.47%   ·   NASDAQ 100 ▼2.59%   ·   DOW ▼0.77%   ·   "
          "BRENT $91.63 ▼1.41%   ·   GOLD $3,783.3 ▲0.33%   ·   BITCOIN <$50,000   ·   EUR/USD 1.08")
tfont = F(SANS_B, 15)
while d.textlength(ticker, font=tfont) > W - 24:
    tfont = F(SANS_B, tfont.size - 1)
d.text(((W - d.textlength(ticker, font=tfont)) / 2, TY + 6), ticker, font=tfont, fill=(245, 242, 235))
foot = "Compiled from Reuters, AP, Al Jazeera, WHO, WMO and BLS reports dated 6 December 2026."
ff = F(SANS_I, 13)
d.text(((W - d.textlength(foot, font=ff)) / 2, TY + 34), foot, font=ff, fill=MUTED)

img.save("entry.png", optimize=True)
print("entry.png rendered; row ends:", ROW1_END, ROW2_END, e_end, m_end)
