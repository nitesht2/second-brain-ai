"""Generate TikTok-ready (1080x1920) bubble-wrap images. Run: python3 make_bubblewrap.py"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
SS = 2  # supersampling factor for smooth edges
OUT = Path(__file__).parent
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"

RAINBOW = [(255, 59, 92), (255, 140, 40), (255, 214, 10), (60, 200, 90),
           (40, 170, 255), (120, 90, 255), (225, 80, 220)]
PASTEL = [(255, 179, 186), (255, 223, 186), (255, 255, 186), (186, 255, 201),
          (186, 225, 255), (215, 190, 255)]


def mix(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def bubble_sheet(bg, color_fn, r=58, gap=14, popped=0.0, seed=1):
    """Hex grid of glossy bubbles. color_fn(col,row,x,y) -> (rgb, alpha)."""
    rnd = random.Random(seed)
    w, h = W * SS, H * SS
    R, G = r * SS, gap * SS
    base = Image.new("RGB", (w, h), bg)

    shadow = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(shadow)
    bodies = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bodies)
    shine = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hd = ImageDraw.Draw(shine)

    step_x = 2 * R + G
    step_y = int(step_x * math.sqrt(3) / 2)
    row = 0
    y = -R
    while y < h + R:
        off = step_x // 2 if row % 2 else 0
        col = 0
        x = -R + off
        while x < w + R:
            rgb, a = color_fn(col, row, x / SS, y / SS)
            is_popped = rnd.random() < popped
            if is_popped:
                # flattened, crinkled bubble
                pts = []
                for k in range(14):
                    ang = k / 14 * 2 * math.pi
                    rr = R * rnd.uniform(0.78, 0.98)
                    pts.append((x + rr * math.cos(ang), y + rr * 0.9 * math.sin(ang)))
                bd.polygon(pts, fill=rgb + (int(a * 0.45),), outline=mix(rgb, (255, 255, 255), 0.5) + (140,))
                for _ in range(3):
                    ang = rnd.uniform(0, math.pi)
                    dx, dy = R * 0.6 * math.cos(ang), R * 0.6 * math.sin(ang)
                    hd.line([(x - dx, y - dy), (x + dx, y + dy)], fill=(255, 255, 255, 110), width=2 * SS)
            else:
                sd.ellipse([x - R + 6 * SS, y - R + 10 * SS, x + R + 6 * SS, y + R + 10 * SS], fill=90)
                # body: concentric rings dark->light for a domed look
                steps = 18
                for i in range(steps):
                    t = i / (steps - 1)
                    rr = R * (1 - 0.55 * t)
                    c = mix(mix(rgb, (0, 0, 0), 0.18), mix(rgb, (255, 255, 255), 0.35), t)
                    cx, cy = x - R * 0.12 * t, y - R * 0.12 * t
                    bd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=c + (a,))
                bd.ellipse([x - R, y - R, x + R, y + R], outline=mix(rgb, (255, 255, 255), 0.6) + (200,), width=3 * SS)
                # glossy highlights
                hd.ellipse([x - R * 0.62, y - R * 0.72, x - R * 0.05, y - R * 0.28], fill=(255, 255, 255, 200))
                hd.ellipse([x + R * 0.30, y + R * 0.38, x + R * 0.52, y + R * 0.58], fill=(255, 255, 255, 120))
                hd.arc([x - R * 0.85, y - R * 0.85, x + R * 0.85, y + R * 0.85], 200, 260,
                       fill=(255, 255, 255, 170), width=5 * SS)
            x += step_x
            col += 1
        y += step_y
        row += 1

    shadow = shadow.filter(ImageFilter.GaussianBlur(9 * SS))
    base.paste((0, 0, 0), mask=shadow.point(lambda v: v // 3))
    base = base.convert("RGBA")
    base.alpha_composite(bodies)
    base.alpha_composite(shine.filter(ImageFilter.GaussianBlur(2 * SS)))
    return base


def starburst(draw, cx, cy, size, seed=0):
    rnd = random.Random(seed)
    def burst(scale, color, spikes=12):
        pts = []
        for k in range(spikes * 2):
            ang = k / (spikes * 2) * 2 * math.pi + 0.2
            rr = size * scale * (1.0 if k % 2 == 0 else rnd.uniform(0.42, 0.55))
            if k % 2 == 0:
                rr *= rnd.uniform(0.8, 1.05)
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        draw.polygon(pts, fill=color)
    burst(1.0, (230, 40, 30))
    burst(0.78, (255, 140, 20))
    burst(0.55, (255, 225, 60))
    draw.ellipse([cx - size * 0.18, cy - size * 0.18, cx + size * 0.18, cy + size * 0.18], fill=(255, 255, 235))


def outlined_text(img, xy, text, size, anchor="la", fill=(255, 255, 255), stroke=(0, 0, 0)):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, size * SS)
    x, y = xy[0] * SS, xy[1] * SS
    # soft drop shadow
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 6 * SS, y + 8 * SS), text, font=f, anchor=anchor, fill=(0, 0, 0, 150),
                            stroke_width=int(size * 0.11) * SS, stroke_fill=(0, 0, 0, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * SS)))
    d.text((x, y), text, font=f, anchor=anchor, fill=fill, stroke_width=int(size * 0.11) * SS, stroke_fill=stroke)
    return d.textbbox((x, y), text, font=f, anchor=anchor, stroke_width=int(size * 0.11) * SS)


def save(img, name):
    img.convert("RGB").resize((W, H), Image.LANCZOS).save(OUT / name, quality=95)
    print("wrote", OUT / name)


# 1) Rainbow bubble wrap + hook text
def rainbow_color(col, row, x, y):
    band = int(((x + y * 0.55) / 150)) % len(RAINBOW)
    return RAINBOW[band], 235

img = bubble_sheet((246, 246, 250), rainbow_color, r=56, gap=12, seed=3)
outlined_text(img, (W / 2, H * 0.47), "Perfect if you", 108, anchor="mm")
outlined_text(img, (W / 2, H * 0.47 + 135), "have ADHD", 128, anchor="mm")
save(img, "01_rainbow_adhd.jpg")


# 2) Blue bubble wrap + engagement "menu"
def blue_color(col, row, x, y):
    return (178, 210, 238), 255

def engagement_slide(bg_fn, bg, name, lines, seed):
    img = bubble_sheet(bg, bg_fn, r=60, gap=16, seed=seed)
    d = ImageDraw.Draw(img)
    safe_right = 880  # keep clear of TikTok's like/comment buttons
    size = 96
    while True:  # shrink until the widest line + its bursts fits
        f = ImageFont.truetype(FONT, size)
        widest = max(f.getlength(t) + 40 + n * size * 0.95 for t, n in lines)
        if 70 + widest <= safe_right:
            break
        size -= 2
    y = 520
    for i, (label, n) in enumerate(lines):
        box = outlined_text(img, (70, y), label, size, anchor="lm")
        x = box[2] / SS + 20
        for k in range(n):
            starburst(d, (x + size * 0.45 + k * size * 0.95) * SS, y * SS, size * 0.48 * SS,
                      seed=seed * 10 + i * 3 + k)
        y += 230
    save(img, name)

engagement_slide(blue_color, (190, 215, 238), "02_blue_pop_menu.jpg",
                 [("Like: Pop", 1), ("Comment: Weird Pop", 1), ("Share: Big Pop", 2),
                  ("Follow: LOUD POP", 3), ("Save: Whole Sheet", 3)], seed=7)


# 3) Variant: pastel sheet, some bubbles already popped
def pastel_color(col, row, x, y):
    return PASTEL[(row // 2) % len(PASTEL)], 230

img = bubble_sheet((252, 250, 255), pastel_color, r=54, gap=12, popped=0.18, seed=11)
outlined_text(img, (W / 2, H * 0.42), "Pop one", 140, anchor="mm")
outlined_text(img, (W / 2, H * 0.42 + 160), "before you scroll", 92, anchor="mm")
save(img, "03_pastel_pop_one.jpg")


# 4) Variant: rainbow engagement menu
def rainbow_rows(col, row, x, y):
    return RAINBOW[(row // 2) % len(RAINBOW)], 225

engagement_slide(rainbow_rows, (248, 248, 252), "04_rainbow_pop_menu.jpg",
                 [("Like: Tiny Pop", 1), ("Comment: Squeak Pop", 1), ("Share: Double Pop", 2),
                  ("Follow: LOUD POP", 3), ("Save: Whole Roll", 3)], seed=5)
