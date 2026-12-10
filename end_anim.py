# -*- coding: utf-8 -*-
"""End-card follow animation frames for زاد في دقيقة."""
import importlib.util, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("b", os.path.join(HERE, "build_name.py"))
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)

W, H, GOLD, CREAM, WHITE = b.W, b.H, b.GOLD, b.CREAM, b.WHITE
KUFI = b.KUFI
DARK = (14, 16, 20, 235)
PILL_Y0, PILL_H, PILL_W = 1728, 96, 460

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def lerp(a, b, t): return a + (b - a) * t

def pill_art(followed, scale=1.0):
    """RGBA pill: 'متابعة' outline, or filled gold with a check."""
    w, h = int(PILL_W * scale), int(PILL_H * scale)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fs = int(40 * scale)
    f = ImageFont.truetype(KUFI, fs)
    b.assert_coverage("متابعة تمت المتابعة", KUFI)
    if not followed:
        d.rounded_rectangle((2, 2, w - 3, h - 3), radius=h // 2, fill=(0, 0, 0, 120),
                            outline=GOLD, width=max(2, int(3 * scale)))
        d.text((w / 2, h / 2), "متابعة", font=f, fill=WHITE, anchor="mm")
    else:
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=GOLD)
        txt = "تمت المتابعة"
        tw = d.textlength(txt, font=f)
        ck = int(26 * scale)
        gap = int(16 * scale)
        total = ck + gap + tw
        x0 = (w - total) / 2
        cy = h / 2
        # RTL: check sits at the start of the sentence, i.e. on the RIGHT of the text
        d.text((x0, cy), txt, font=f, fill=(10, 12, 14), anchor="lm")
        cx = x0 + tw + gap
        d.line([(cx, cy), (cx + ck * 0.38, cy + ck * 0.42), (cx + ck, cy - ck * 0.42)],
               fill=(10, 12, 14), width=max(3, int(6 * scale)), joint="curve")
    return img

def frame(t):
    im = b._base_card.copy()
    d = ImageDraw.Draw(im)
    # 0.00-0.35 logo pop: base already has logo; cover with backdrop then draw scaled
    # pill
    p_in = ease((t - 0.60) / 0.35)
    press = 0.0
    if 1.05 <= t < 1.20: press = ease((t - 1.05) / 0.15)
    elif 1.20 <= t < 1.35: press = 1 - ease((t - 1.20) / 0.15)
    followed = t >= 1.40
    if p_in > 0:
        sc = lerp(0.90, 1.0, p_in) * (1 - 0.04 * press)
        art = pill_art(followed, sc)
        art.putalpha(art.getchannel("A").point(lambda v: int(v * p_in)))
        im.alpha_composite(art, (int((W - art.width) / 2), int(PILL_Y0 + (PILL_H - art.height) / 2)))
    # pointer: small soft ring travelling down onto the pill, 0.80-1.20
    if 0.80 <= t < 1.30:
        u = ease((t - 0.80) / 0.40)
        px = lerp(W * 0.72, W * 0.5 + 70, u)
        py = lerp(1560, PILL_Y0 + PILL_H * 0.52, u)
        r = 30
        ring = Image.new("RGBA", (2 * r + 8, 2 * r + 8), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring)
        rd.ellipse((4, 4, 4 + 2 * r, 4 + 2 * r), outline=(255, 255, 255, 210), width=5)
        rd.ellipse((r - 5, r - 5, r + 13, r + 13), fill=(255, 255, 255, 230))
        ring.putalpha(ring.getchannel("A").point(lambda v: int(v * min(1.0, (1.30 - t) / 0.12))))
        im.alpha_composite(ring, (int(px - r - 4), int(py - r - 4)))
    return im.convert("RGB")

# build the static end card once (name included, question moved down already)
logo = b.make_logo(); bd = b.make_backdrop()
b._base_card = b.end_card(bd, logo, b.NAME).convert("RGBA")

if __name__ == "__main__":
    for t in [0.0, 0.5, 0.9, 1.15, 1.45, 2.0]:
        f = frame(t)
        f.save(f"/downloads/anim_{t:.2f}.png")
        print("saved", t)
