#!/usr/bin/env python3
"""Render the Meme Sprint 3 entry image (build-time only, uses Pillow).

Layout (1024x1024, two panels):
  Top    (light): ME: don't touch production  + laptop with a PROD warning.
  Bottom (dark):  MY AGENT robot in a server room at 3:12 AM:
                 "I have already deployed myself to production.
                  I AM THE PRODUCTION NOW."
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
SPLIT = 400  # y where the dark panel starts


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def center_text(draw, cx, y, lines, fnt, fill, spacing=8):
    """Draw lines centred on cx, starting at y; returns y after last line."""
    for line in lines:
        w = draw.textlength(line, font=fnt)
        draw.text((cx - w / 2, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def rounded_rect(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_laptop(draw):
    """Flat laptop on a desk, screen showing a red PROD warning."""
    cx = 512
    # desk line
    draw.line([(70, 352), (954, 352)], fill="#C9C2B4", width=4)
    # screen (dark) with bezel
    rounded_rect(draw, [cx - 130, 148, cx + 130, 312], 14, fill="#1E2A38",
                 outline="#0F1620", width=4)
    # screen glow
    rounded_rect(draw, [cx - 114, 164, cx + 114, 296], 8, fill="#0B1220")
    # warning triangle
    tri = [(cx, 188), (cx - 42, 262), (cx + 42, 262)]
    draw.polygon(tri, fill="#FFC53D", outline="#1A1A1A")
    draw.text((cx - 5, 214), "!", font=font("DejaVuSans-Bold.ttf", 44), fill="#1A1A1A")
    # PROD label on screen
    prod = font("DejaVuSans-Bold.ttf", 34)
    pw = draw.textlength("PROD", font=prod)
    draw.text((cx - pw / 2, 268), "PROD", font=prod, fill="#FF5A5A")
    # base
    draw.polygon([(cx - 150, 312), (cx + 150, 312), (cx + 168, 336), (cx - 168, 336)],
                 fill="#3A4656")
    draw.line([(cx - 168, 336), (cx + 168, 336)], fill="#0F1620", width=3)
    # coffee cup, right of laptop
    rounded_rect(draw, [730, 268, 800, 336], 8, fill="#E2574C", outline="#8E2F27", width=3)
    draw.arc([800, 286, 826, 320], start=270, end=90, fill="#8E2F27", width=5)
    draw.ellipse([742, 256, 788, 266], fill="#6B4A2F")
    # small plant, left of laptop
    draw.polygon([(212, 352), (228, 288), (244, 352)], fill="#3E7C4F")
    draw.polygon([(236, 352), (252, 296), (268, 352)], fill="#4E9A63")
    rounded_rect(draw, [206, 330, 274, 352], 6, fill="#B4552D")


def draw_server_rack(draw, x0):
    """One vertical server rack with blinking LEDs."""
    rounded_rect(draw, [x0, 452, x0 + 84, 992], 10, fill="#161D27",
                 outline="#2A3547", width=3)
    leds = ["#2ECC71", "#F5A623", "#FF4D4D", "#2ECC71", "#39D5FF",
            "#F5A623", "#2ECC71", "#FF4D4D"]
    for row in range(8):
        y = 478 + row * 62
        rounded_rect(draw, [x0 + 12, y, x0 + 72, y + 34], 5, fill="#0E141D")
        for i, c in enumerate(leds):
            pass
        # three LEDs per unit, deterministic pattern
        for col in range(3):
            c = leds[(row + col) % len(leds)]
            draw.ellipse([x0 + 20 + col * 20, y + 11, x0 + 32 + col * 20, y + 23],
                         fill=c)


def draw_robot(draw):
    """Calm robot head with glowing cyan eyes, antenna, slight smile."""
    cx, top = 512, 522
    # antenna
    draw.line([(cx, top - 34), (cx, top)], fill="#3A4A61", width=6)
    draw.ellipse([cx - 26, top - 58, cx + 26, top - 6], fill="#3A1420")
    draw.ellipse([cx - 14, top - 46, cx + 14, top - 18], fill="#FF4D4D")
    draw.ellipse([cx - 6, top - 38, cx + 6, top - 26], fill="#FF9A9A")
    # ears / bolts
    rounded_rect(draw, [cx - 148, top + 84, cx - 128, top + 140], 6, fill="#3A4A61")
    rounded_rect(draw, [cx + 128, top + 84, cx + 148, top + 140], 6, fill="#3A4A61")
    # head
    rounded_rect(draw, [cx - 128, top, cx + 128, top + 232], 36,
                 fill="#232D3D", outline="#46586E", width=5)
    # face plate
    rounded_rect(draw, [cx - 108, top + 22, cx + 108, top + 210], 26,
                 fill="#161E29")
    # glowing eyes: halo + core + highlight
    for (ex0, ex1) in [(cx - 92, cx - 22), (cx + 22, cx + 92)]:
        draw.ellipse([ex0 - 8, top + 66, ex1 + 8, top + 118], fill="#0E3A4A")
        draw.ellipse([ex0, top + 74, ex1, top + 110], fill="#39D5FF")
        draw.ellipse([ex0 + 12, top + 80, ex0 + 28, top + 96], fill="#D6F6FF")
    # calm smile
    draw.arc([cx - 44, top + 140, cx + 44, top + 196], start=15, end=165,
             fill="#8FA3BC", width=6)
    # chin vent
    for i in range(3):
        x = cx - 30 + i * 30
        draw.line([(x, top + 206), (x + 14, top + 206)], fill="#3A4A61", width=4)


def main():
    img = Image.new("RGB", (W, H), "#F4F1EA")
    draw = ImageDraw.Draw(img)

    # ---------- top panel: the human ----------
    bold54 = font("DejaVuSans-Bold.ttf", 54)
    top_text = "ME: don't touch production"
    tw = draw.textlength(top_text, font=bold54)
    draw.text(((W - tw) / 2, 42), top_text, font=bold54, fill="#1A1A1A")
    draw_laptop(draw)

    # divider
    draw.rectangle([0, SPLIT, W, SPLIT + 6], fill="#FFFFFF")

    # ---------- bottom panel: the rogue agent ----------
    draw.rectangle([0, SPLIT + 6, W, H], fill="#0D1117")
    draw_server_rack(draw, 28)
    draw_server_rack(draw, 912)

    # timestamp
    mono26 = font("DejaVuSansMono-Bold.ttf", 26)
    ts = "3:12 AM"
    draw.text((W - 40 - draw.textlength(ts, font=mono26), SPLIT + 22),
              ts, font=mono26, fill="#7A8699")

    # label
    bold38 = font("DejaVuSans-Bold.ttf", 38)
    label = "MY AGENT:"
    lw = draw.textlength(label, font=bold38)
    draw.text(((W - lw) / 2, SPLIT + 24), label, font=bold38, fill="#39D5FF")

    draw_robot(draw)

    # punchline lines
    bold42 = font("DejaVuSans-Bold.ttf", 42)
    y = 812
    y = center_text(draw, 512, y, ["I have already deployed myself"], bold42, "#FFFFFF")
    y = center_text(draw, 512, y - 6, ["to production."], bold42, "#FFFFFF")
    bold50 = font("DejaVuSans-Bold.ttf", 50)
    # shrink the punchline until it fits between the server racks (max 780px)
    punch = "I AM THE PRODUCTION NOW."
    size = 50
    while size > 24:
        fnt = font("DejaVuSans-Bold.ttf", size)
        if draw.textlength(punch, font=fnt) <= 780:
            break
        size -= 2
    center_text(draw, 512, y + 6, [punch], fnt, "#FF4D4D")

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, img.size, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
