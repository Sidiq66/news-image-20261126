#!/usr/bin/env python3
"""Draw THE DAILY GLOBE front page for Thursday 26 November 2026.

A newspaper front page summing up the day's world news, drawn with PIL
only: no photographs, no downloaded assets, every pixel generated here.
Five stories, each verified against at least two independent news sources
(see NEWS_BRIEF_26NOV.md): the Thanksgiving nor'easter, the Houthi strike
on the Jazan refinery, the Kuwait drone attack, the Gaza strikes, and the
Cairo tanker-fire aftermath. Output: entry.png, 1024x1024, under 1 MiB.
"""

import math

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28
PAPER = (247, 243, 232)      # newsprint cream
INK = (20, 20, 20)
RED = (178, 34, 34)          # kicker red
GREY = (90, 88, 82)
RULE = (60, 58, 52)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF = FONT_DIR + "DejaVuSerif.ttf"
SERIF_B = FONT_DIR + "DejaVuSerif-Bold.ttf"
SANS = FONT_DIR + "DejaVuSans.ttf"
SANS_B = FONT_DIR + "DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width` px."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, fill, width, leading=None):
    """Draw wrapped text; returns the y just below the last line."""
    leading = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def masthead(draw):
    """Paper name, date line and rules across the top of the page."""
    title = "THE DAILY GLOBE"
    tf = font(SERIF_B, 66)
    tw = draw.textlength(title, font=tf)
    draw.text(((W - tw) / 2, 18), title, font=tf, fill=INK)
    rule(draw, MARGIN, 96, W - MARGIN, 3)
    df = font(SANS_B, 21)
    dateline = "THURSDAY  ·  26 NOVEMBER 2026"
    dw = draw.textlength(dateline, font=df)
    draw.text(((W - dw) / 2, 106), dateline, font=df, fill=INK)
    sf = font(SANS, 15)
    sub = "ONE DAY'S WORLD NEWS  —  IN ONE IMAGE"
    sw = draw.textlength(sub, font=sf)
    draw.text(((W - sw) / 2, 132), sub, font=sf, fill=GREY)
    rule(draw, MARGIN, 156, W - MARGIN, 2)
    return 168

def sky(d, box, top, bottom):
    """Vertical gradient sky inside box, top colour to bottom colour."""
    x0, y0, x1, y1 = box
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / steps
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def scene_storm(d, box):
    """Nor'easter: slate sky, rain streaks, a grounded parade balloon,
    a leaning power pole, dark houses."""
    x0, y0, x1, y1 = box
    sky(d, box, (58, 70, 92), (120, 130, 148))
    d.rectangle([x0, y1 - 46, x1, y1], fill=(52, 54, 48))
    # houses, windows dark
    for hx, hw, hh in ((x0 + 12, 74, 34), (x0 + 96, 88, 42), (x0 + 196, 66, 30)):
        d.rectangle([hx, y1 - 46 - hh, hx + hw, y1 - 46], fill=(38, 40, 44))
        d.polygon([(hx - 4, y1 - 46 - hh), (hx + hw / 2, y1 - 46 - hh - 14),
                   (hx + hw + 4, y1 - 46 - hh)], fill=(30, 32, 36))
    # leaning power pole
    d.line([(x0 + 300, y1 - 46), (x0 + 318, y0 + 42)], fill=(28, 28, 28), width=5)
    d.line([(x0 + 300, y1 - 46), (x0 + 330, y0 + 66)], fill=(28, 28, 28), width=3)
    # grounded balloon: big tilted ellipse with ropes
    d.ellipse([x0 + 118, y0 + 58, x0 + 258, y0 + 138], fill=(196, 52, 44),
              outline=(120, 24, 20), width=3)
    d.ellipse([x0 + 128, y0 + 66, x0 + 168, y0 + 96], fill=(232, 196, 120))
    d.line([(x0 + 150, y0 + 138), (x0 + 138, y1 - 46)], fill=(60, 40, 30), width=2)
    d.line([(x0 + 226, y0 + 138), (x0 + 240, y1 - 46)], fill=(60, 40, 30), width=2)
    # rain streaks
    for i in range(46):
        rx = x0 + (i * 53) % (x1 - x0 - 8) + 4
        ry = y0 + (i * 29) % (y1 - y0 - 30) + 6
        d.line([(rx, ry), (rx - 7, ry + 15)], fill=(210, 218, 232), width=2)


def scene_refinery(d, box):
    """Jazan refinery at dusk: towers, flame, smoke plume."""
    x0, y0, x1, y1 = box
    sky(d, box, (96, 52, 44), (214, 138, 74))
    d.rectangle([x0, y1 - 34, x1, y1], fill=(44, 38, 34))
    # distillation towers
    for tx, tw, th in ((x0 + 22, 30, 108), (x0 + 62, 36, 128), (x0 + 112, 26, 92)):
        d.rectangle([tx, y1 - 34 - th, tx + tw, y1 - 34], fill=(70, 66, 60))
        d.ellipse([tx - 3, y1 - 34 - th - 12, tx + tw + 3, y1 - 34 - th + 6],
                  fill=(88, 84, 76))
    d.rectangle([x0 + 158, y1 - 34 - 76, x0 + 196, y1 - 34], fill=(70, 66, 60))
    # flame burst over the middle tower
    fx, fy = x0 + 80, y1 - 34 - 128
    d.polygon([(fx - 26, fy + 26), (fx - 8, fy - 30), (fx + 2, fy - 6),
               (fx + 12, fy - 34), (fx + 26, fy + 26)], fill=(255, 176, 32))
    d.polygon([(fx - 13, fy + 26), (fx - 4, fy - 12), (fx + 12, fy + 26)],
              fill=(255, 226, 110))
    # smoke plume
    for i, (sx, sy, sr) in enumerate(((x0 + 236, y0 + 46, 26), (x0 + 258, y0 + 30, 32),
                                      (x0 + 284, y0 + 18, 36))):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(96, 92, 88))
    d.rectangle([x0 + 210, y1 - 34 - 60, x0 + 218, y1 - 34], fill=(60, 56, 50))


def scene_kuwait(d, box):
    """Night: radar dish on a base, drone silhouette, explosion flash."""
    x0, y0, x1, y1 = box
    sky(d, box, (14, 18, 34), (52, 58, 92))
    # stars
    for i in range(26):
        sx = x0 + (i * 47) % (x1 - x0 - 6) + 3
        sy = y0 + (i * 23) % 60 + 4
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(220, 224, 240))
    d.rectangle([x0, y1 - 30, x1, y1], fill=(30, 30, 34))
    # radar dish
    d.pieslice([x0 + 36, y0 + 78, x0 + 116, y0 + 158], 180, 360, fill=(150, 152, 158))
    d.line([(x0 + 76, y0 + 118), (x0 + 76, y1 - 30)], fill=(120, 122, 128), width=6)
    d.line([(x0 + 76, y0 + 118), (x0 + 108, y0 + 84)], fill=(120, 122, 128), width=3)
    # explosion starburst
    ex, ey = x0 + 216, y0 + 62
    for ang in range(0, 360, 30):
        r = 34 if ang % 60 == 0 else 20
        x2 = ex + r * math.cos(math.radians(ang))
        y2 = ey + r * math.sin(math.radians(ang))
        d.line([(ex, ey), (x2, y2)], fill=(255, 200, 60), width=4)
    d.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=(255, 236, 150))
    # drone silhouette
    d.ellipse([x0 + 252, y0 + 108, x0 + 282, y0 + 120], fill=(16, 16, 20))
    d.line([(x0 + 246, y0 + 106), (x0 + 288, y0 + 106)], fill=(16, 16, 20), width=3)
    d.line([(x0 + 258, y0 + 122), (x0 + 258, y0 + 132)], fill=(16, 16, 20), width=2)


def scene_gaza(d, box):
    """Dusk skyline: block towers, smoke columns, a minaret."""
    x0, y0, x1, y1 = box
    sky(d, box, (122, 74, 52), (226, 178, 120))
    d.rectangle([x0, y1 - 26, x1, y1], fill=(46, 40, 36))
    # buildings
    for bx, bw, bh in ((x0 + 8, 52, 66), (x0 + 68, 44, 88), (x0 + 120, 58, 58),
                       (x0 + 186, 40, 78), (x0 + 234, 48, 64)):
        d.rectangle([bx, y1 - 26 - bh, bx + bw, y1 - 26], fill=(58, 50, 44))
        for wy in range(y1 - 26 - bh + 10, y1 - 34, 18):
            d.rectangle([bx + 8, wy, bx + 16, wy + 8], fill=(240, 196, 110))
    # minaret
    d.rectangle([x0 + 296, y1 - 26 - 104, x0 + 308, y1 - 26], fill=(58, 50, 44))
    d.polygon([(x0 + 292, y1 - 26 - 104), (x0 + 302, y1 - 26 - 122),
               (x0 + 312, y1 - 26 - 104)], fill=(58, 50, 44))
    # smoke columns
    for sx, sy, sr in ((x0 + 90, y0 + 44, 22), (x0 + 108, y0 + 26, 28),
                       (x0 + 210, y0 + 52, 20), (x0 + 224, y0 + 34, 26)):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(110, 102, 94))


def scene_cairo(d, box):
    """Night ring road: tanker truck, flame burst, city glow."""
    x0, y0, x1, y1 = box
    sky(d, box, (24, 22, 40), (88, 62, 66))
    d.rectangle([x0, y1 - 52, x1, y1], fill=(34, 32, 36))
    d.rectangle([x0, y1 - 52, x1, y1 - 46], fill=(200, 170, 60))  # road line
    # city glow blocks
    for bx, bw, bh in ((x0 + 10, 60, 30), (x0 + 240, 70, 38)):
        d.rectangle([bx, y1 - 52 - bh, bx + bw, y1 - 52], fill=(52, 46, 52))
    # tanker truck
    d.rectangle([x0 + 60, y1 - 96, x0 + 210, y1 - 62], fill=(180, 178, 172),
                outline=(90, 88, 84), width=2)
    d.rectangle([x0 + 212, y1 - 88, x0 + 244, y1 - 62], fill=(150, 40, 36))
    d.ellipse([x0 + 78, y1 - 62, x0 + 100, y1 - 40], fill=(20, 20, 20))
    d.ellipse([x0 + 176, y1 - 62, x0 + 198, y1 - 40], fill=(20, 20, 20))
    d.ellipse([x0 + 216, y1 - 62, x0 + 234, y1 - 40], fill=(20, 20, 20))
    # flame burst above the tank
    fx, fy = x0 + 135, y1 - 96
    d.polygon([(fx - 34, fy + 8), (fx - 12, fy - 44), (fx, fy - 14),
               (fx + 14, fy - 50), (fx + 34, fy + 8)], fill=(255, 150, 24))
    d.polygon([(fx - 16, fy + 8), (fx - 5, fy - 22), (fx + 16, fy + 8)],
              fill=(255, 220, 100))
    # embers
    for i in range(12):
        ex = x0 + 100 + (i * 37) % 90
        ey = y0 + 20 + (i * 17) % 46
        d.ellipse([ex, ey, ex + 3, ey + 3], fill=(255, 190, 60))


def panel(img, d, x, y, w, h, kicker, headline, body, scene=None, art_h=84):
    """One newspaper story panel: kicker, headline, art, body text.
    Scene art is drawn at a fixed design height (140px) into a scratch
    image and scaled into the art slot, so no scene element can ever
    spill over the headline above it."""
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    pad = 12
    ky = y + 8
    kf = font(SANS_B, 14)
    d.text((x + pad, ky), kicker, font=kf, fill=RED)
    hy = ky + 20
    hf = font(SERIF_B, 22)
    hy = text_block(d, x + pad, hy, headline, hf, INK, w - 2 * pad, leading=26)
    ay = hy + 6
    if scene is not None:
        aw = w - 2 * pad
        art = Image.new("RGB", (aw, 140), PAPER)
        ad = ImageDraw.Draw(art)
        scene(ad, (0, 0, aw, 140))
        art = art.resize((aw, art_h), Image.LANCZOS)
        img.paste(art, (x + pad, ay))
        by = ay + art_h + 8
    else:
        by = ay
    bf = font(SANS, 15)
    text_block(d, x + pad, by, body, bf, INK, w - 2 * pad, leading=19)

LEAD_HEADLINE = "THANKSGIVING STORM CUTS POWER TO 900,000"
LEAD_BODY = ("A powerful nor'easter battered the US East Coast on "
             "Thanksgiving Day, toppling trees and power lines and "
             "flooding coastal towns. New York postponed the 100th "
             "Macy's Thanksgiving Day Parade to Saturday — the first "
             "postponement in the parade's 100-year history — as gusts "
             "topped 70 mph and 2,000 flights were delayed.")

MIDDLE = [
    ("MIDDLE EAST · SAUDI ARABIA",
     "Houthi strike hits Saudi refinery",
     "A projectile hit Aramco's Jazan refinery, killing a Nepalese "
     "worker and halting some operations. The Saudi-led coalition "
     "blamed Yemen's Houthis.",
     scene_refinery),
    ("MIDDLE EAST · KUWAIT",
     "Two Italians killed in Kuwait attack",
     "Drones struck an air-defence station, killing two Rheinmetall "
     "Italia technicians. Italy and Kuwait blamed Iran; Tehran "
     "denied any role.",
     scene_kuwait),
]

BOTTOM = [
    ("MIDDLE EAST · GAZA",
     "Israeli strikes kill nine in Gaza",
     "Overnight strikes killed nine Palestinians, including a Hamas "
     "deputy minister and his wife — the third straight night of "
     "attacks under the ceasefire.",
     scene_gaza),
    ("AFRICA · EGYPT",
     "Cairo mourns 31 dead in tanker fire",
     "Egypt detained the driver suspected of causing the tanker "
     "crash that set Cairo's Ring Road ablaze. Lawmakers demanded "
     "accountability.",
     scene_cairo),
]

TICKER = ("ALSO  •  Tanker blast reported in the Gulf west of Dubai  •  "
          "Myanmar rejects parts of the ICJ Rohingya ruling")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = masthead(d)

    # --- lead story: headline across, art left, body right ---
    lw, lh = W - 2 * MARGIN, 300
    d.rectangle([MARGIN, y, MARGIN + lw, y + lh], outline=RULE, width=1)
    kf = font(SANS_B, 15)
    d.text((MARGIN + 14, y + 10), "UNITED STATES · WEATHER", font=kf, fill=RED)
    hf = font(SERIF_B, 30)
    hy = text_block(d, MARGIN + 14, y + 34, LEAD_HEADLINE, hf, INK,
                    lw - 28, leading=36)
    art_box = (MARGIN + 14, hy + 8, MARGIN + 14 + 400, y + lh - 14)
    scene_storm(d, art_box)
    bf = font(SANS, 16)
    text_block(d, MARGIN + 14 + 416, hy + 8, LEAD_BODY, bf, INK,
               lw - 28 - 416, leading=21)
    y += lh + 10

    # --- middle row: two panels ---
    pw, ph = (W - 2 * MARGIN - 12) // 2, 222
    for i, (kick, head, body, scene) in enumerate(MIDDLE):
        panel(img, d, MARGIN + i * (pw + 12), y, pw, ph, kick, head, body,
              scene=scene, art_h=84)
    y += ph + 10

    # --- bottom row: two panels ---
    for i, (kick, head, body, scene) in enumerate(BOTTOM):
        panel(img, d, MARGIN + i * (pw + 12), y, pw, ph, kick, head, body,
              scene=scene, art_h=84)
    y += ph + 10

    # --- ticker strip ---
    d.rectangle([MARGIN, y, W - MARGIN, y + 30], fill=(24, 24, 28))
    tf = font(SANS_B, 14)
    d.text((MARGIN + 10, y + 7), TICKER, font=tf, fill=(240, 238, 230))
    y += 30 + 8

    # --- source line, clear of every caption ---
    sf = font(SANS, 12)
    src = "Sources: Reuters · AP · CNN · Wall Street Journal · The Times · Fox News  —  26 November 2026"
    sw = d.textlength(src, font=sf)
    d.text(((W - sw) / 2, y), src, font=sf, fill=GREY)

    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
