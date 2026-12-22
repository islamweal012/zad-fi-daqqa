#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys, re, json, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
SRC = "video-c6ed5440.mp4"
CROP = (104, 0, 664, 450)         # 560x450 from source (burned caption removed)
CARD_Y = 380
CARD_W, CARD_H = 1080, 868
GOLD = (201, 162, 39)       # #C9A227 — قرار ٣١٨/٣٢١ (ذهبي الهوية الوحيد)
CREAM = (233, 223, 199)
WHITE = (255, 255, 255)
_HERE = os.path.dirname(os.path.abspath(__file__))
def _font(name, sys_path):
    p = os.path.join(_HERE, "fonts", name)
    return p if os.path.exists(p) else sys_path
KUFI = _font("NotoKufiArabic-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf")
NASKH = _font("NotoNaskhArabic-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf")
TITLE = "ليه الذنب في رجب أعظم؟"
CONTENT_DUR = 54.0
END_DUR = 3.6
FPS = 30
TOTAL = CONTENT_DUR + END_DUR

# ---- حارس كارت الآية (قرار ١٥٥ · أمر main ٢١ ديسمبر ٢٠٢٦) ----
# القوائم اللي تحت بتفضل زي ما هي عشان إعادة إنتاج «رجب v4» القديم،
# بس الباني ممنوع يطلّع كارت آية جديد. العلم الخامس في كل صف: 1 = كارت آية.
QURAN_CARD_FLAG = 1
QURAN_MARKS = ("﴿", "﴾", "\u06dd")
QURAN_ATTRIB = ("قال سبحانه", "قال الله", "قال تعالى", "يقول الله", "عز وجل")
LEGACY_OK = os.environ.get("ALLOW_LEGACY_QURAN_CARD") == "1"


def assert_no_quran_cards(cards, allow=None):
    """أي كارت آية = توقف. الاستثناء الوحيد: ALLOW_LEGACY_QURAN_CARD=1 لإعادة إنتاج القديم."""
    allow = LEGACY_OK if allow is None else allow
    bad = []
    for c in cards:
        txt = c[2] if len(c) > 2 else ""
        flag = c[4] if len(c) > 4 else 0
        if flag == QURAN_CARD_FLAG:
            bad.append((txt, "علم كارت آية"))
        elif any(m in txt for m in QURAN_MARKS):
            bad.append((txt, "علامة قرآنية"))
        elif any(a in txt for a in QURAN_ATTRIB):
            bad.append((txt, "منسوب لربنا — آية"))
    if bad and not allow:
        for txt, why in bad:
            print("FAIL  كارت آية ممنوع — قرار ١٥٥: «%s» (%s)" % (txt, why), file=sys.stderr)
        raise SystemExit("كارت آية ممنوع — قرار ١٥٥ (لإعادة إنتاج نسخة قديمة: ALLOW_LEGACY_QURAN_CARD=1)")


CARDS = [
 (0.30, 1.85, "يا واحد رجب تترعب", "رجب", 0),
 (1.95, 3.55, "تترعب ليه؟", "ليه", 0),
 (3.60, 5.90, "لأن الذنب بيضاعف في الأشهر الحرم", "بيضاعف", 0),
 (6.10, 7.95, "انتم عارفين كده ولا لا؟", "عارفين", 0),
 (8.00, 9.85, "هي ليه اتسمّت الأشهر الحرم أصلاً؟", "اتسمّت", 0),
 (10.60, 12.40, "قالوا أشهر حُرُم", "حُرُم", 0),
 (12.45, 14.85, "شهر حرام يعني شهر عظيم", "عظيم", 0),
 (15.80, 16.80, "بتتسمّى أشهر حُرُم", "حُرُم", 0),
 (17.35, 18.90, "لعظم هذه الأشهر", "لعظم", 0),
 (18.95, 20.65, "ولعظم الذنب فيها", "الذنب", 0),
 (21.55, 23.60, "ولذلك ربنا خصّها بالذكر", "خصّها", 0),
 (23.65, 25.65, "في موضوع الذنب ده", "الذنب", 0),
 (26.50, 28.30, "قال سبحانه وتعالى", "سبحانه", 0),
 (28.35, 29.60, "إِنَّ عِدَّةَ الشُّهُورِ عِندَ اللَّهِ اثْنَا عَشَرَ شَهْرًا", None, 1),
 (29.65, 31.65, "فِي كِتَابِ اللَّهِ يَوْمَ خَلَقَ", None, 1),
 (31.80, 33.40, "السَّمَاوَاتِ وَالْأَرْضَ مِنْهَا أَرْبَعَةٌ حُرُمٌ", None, 1),
 (33.45, 35.10, "ذَٰلِكَ الدِّينُ الْقَيِّمُ", None, 1),
 (35.90, 37.70, "فَلَا تَظْلِمُوا فِيهِنَّ أَنفُسَكُمْ", None, 1),
 (37.75, 40.10, "يعني في الأشهر الحرم، في قول بعض المفسرين", "المفسرين", 0),
 (40.15, 42.30, "يعني إيه ﴿فلا تظلموا فيهن أنفسكم﴾؟", "يعني", 0),
 (42.40, 43.70, "يعني بالذنوب والمعاصي", "المعاصي", 0),
 (44.25, 45.60, "في الأشهر دي بالذات", "بالذات", 0),
 (46.65, 47.95, "الذنب بيضاعف", "بيضاعف", 0),
 (48.00, 49.65, "في الأشهر الحرم", "الحرم", 0),
 (49.80, 51.90, "زي ما الذنب كده بيضاعف فين؟", "فين", 0),
 (51.95, 53.60, "في الحرم", "الحرم", 0),
]

assert_no_quran_cards(CARDS)

DIAC = re.compile(r'[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]')
def norm(s):
    return DIAC.sub('', s).strip('«»؟!،.:؛"\' ')


from fontTools.ttLib import TTFont as _TTFont
_CMAP = {}
def _cmap(p):
    if p not in _CMAP:
        f = _TTFont(p, lazy=True)
        s = set()
        for t in f['cmap'].tables:
            s |= set(t.cmap.keys())
        _CMAP[p] = s
    return _CMAP[p]

def assert_coverage(text, fontpath):
    miss = [c for c in text if c != ' ' and ord(c) not in _cmap(fontpath)]
    if miss:
        raise SystemExit("MISSING GLYPH in %r: %s" % (text, [hex(ord(c)) for c in miss]))

# ---------------- assets ----------------
def make_logo(size=200):
    im = Image.open("ref42_1080.png").convert("RGB")
    box = (44, 45, 265, 266)          # 221x221 ring bbox
    logo = im.crop(box).resize((size, size), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((2, 2, size * 4 - 3, size * 4 - 3), fill=255)
    logo.putalpha(mask.resize((size, size), Image.LANCZOS))
    return logo

def make_backdrop():
    subprocess.run(["ffmpeg", "-v", "error", "-ss", "20", "-i", SRC, "-frames:v", "1", "/tmp/bd.png", "-y"], check=True)
    im = Image.open("/tmp/bd.png").convert("RGB")
    im = im.crop(CROP)
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = (im.width - W) // 2
    y = (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))
    im = im.filter(ImageFilter.GaussianBlur(48))
    im = Image.eval(im, lambda v: int(v * 0.42))
    return im.convert("RGB")

# ---------------- text helpers ----------------
def layout(words, font, maxw, space_w):
    lines, cur, curw = [], [], 0.0
    for w in words:
        ww = font.getlength(w)
        add = ww if not cur else ww + space_w
        if cur and curw + add > maxw:
            lines.append(cur); cur = [w]; curw = ww
        else:
            cur.append(w); curw += add
    if cur:
        lines.append(cur)
    return lines

# ---- كابشن الكلام: قرار ٣٢٧ + ٢٩١ (أمر main ٢٢ ديسمبر ٢٠٢٦) ----
# Cairo Black بـRAQM · بدون بوكس أسود (الستروك هو اللي بيعزل) · ستروك أسود ٥px
# أبيض #FFFFFF · ذهبي #E8C15A · أرضية مقاس ٥٨px.
# GOLD اللي فوق بتاع الكروت وكارت النهاية — متلمسش، ففيه ثابت منفصل للكابشن.
CAP_GOLD = (232, 193, 90)      # #E8C15A — قرار ٣٢٧
CAP_WHITE = (255, 255, 255)
CAP_STROKE = 5                 # قرار ٣٢٧: ٤–٥px
CAP_MAXW = 900
# أرضية المقاس = قرار ٢٩١ (ارتفاع حبر الكابشن ≥ ٥٥px).
# قياس فعلي بخط Cairo Black + RAQM (٢٢ ديسمبر ٢٠٢٦): ٧٨→٧٥px · ٦٤→٦١px · ٦٠→٥٨px ·
# ٥٨→٥٦px (آخر مقاس آمن) · ٥٦→٥٤px ❌ · ٤٨→٤٦px ❌. متترجعش لـ٤٨ تاني.
CAP_MIN_SIZE = 58
CAP_FONT_CANDIDATES = [
    os.environ.get("CAPTION_FONT", ""),
    "/workspace/fonts/Cairo-Black.ttf",
    os.path.expanduser("~/.local/share/fonts/Cairo-Black.ttf"),
    os.path.join(_HERE, "fonts", "Cairo-Black.ttf"),
    os.path.expanduser("~/.fonts/Cairo-Black.ttf"),
]


def cap_font_path():
    """أول ملف Cairo-Black موجود فعلاً. مفيش ولا واحد → فشل واضح، مفيش رسم بالحظ."""
    for c in CAP_FONT_CANDIDATES:
        if c and os.path.exists(c):
            return os.path.abspath(c)
    raise RuntimeError(
        "خط الكابشن Cairo-Black.ttf مش موجود في أي مسار معروف:\n  "
        + "\n  ".join(x for x in CAP_FONT_CANDIDATES if x)
        + "\nشغّل: bash /workspace/setup_env.sh — أو حدد CAPTION_FONT."
    )



# ---- موضع الكابشن: قرار اسلام ٢٢ ديسمبر ٢٠٢٦ — الحبر كله جوه ٧٠–٧٥٪ من ١٩٢٠ ----
CAP_BAND_TOP, CAP_BAND_BOTTOM = 1344, 1440     # ٧٠٪ → ٧٥٪ من ١٩٢٠ (نطاق الحبر ٩٦px · المركز ١٣٩٢)
CAP_BAND_CENTER = (CAP_BAND_TOP + CAP_BAND_BOTTOM) // 2   # ١٣٩٢
CAP_PAD_Y = 24                                  # نفس pady في render_caption

def caption_paste_y(img, pad_y=CAP_PAD_Y):
    """y اللي يخلي حبر الكابشن (أعلى وأوطى) جوه النطاق ٧٠–٧٥٪ ومركزه على ١٣٩٢.
    بيقيس الـbbox الفعلي للصورة (مش الـpadding) عشان المركز يطلع مضبوط.
    لو الكابشن أطول من النطاق نفسه، بيتوسّط على ١٣٩٢ وبيرجّع تحذير."""
    if isinstance(img, int):
        img_h, bb = img, (0, 0, 0, img)
    else:
        img_h = img.height
        bb = img.getbbox() or (0, 0, img.width, img.height)
    ink_top_in, ink_bottom_in = bb[1], bb[3]
    ink_h = max(1, ink_bottom_in - ink_top_in)
    band_h = CAP_BAND_BOTTOM - CAP_BAND_TOP
    y = CAP_BAND_CENTER - (ink_top_in + ink_bottom_in) // 2      # توسيط على الحبر
    if ink_h <= band_h:
        if y + ink_top_in < CAP_BAND_TOP:
            y = CAP_BAND_TOP - ink_top_in
        elif y + ink_bottom_in > CAP_BAND_BOTTOM:
            y = CAP_BAND_BOTTOM - ink_bottom_in
    else:
        print(f"[تحذير] حبر الكابشن {ink_h}px أطول من نطاق {band_h}px (٧٠–٧٥٪) — اتوسّط على {CAP_BAND_CENTER}")
    return y


def render_caption(text, key, is_quran):
    """كابشن الكلام (قرار ٣٢٧/٢٩١) أو كارت آية (تصميمه القديم — متغيّرش)."""
    if is_quran:
        # كارت الآية عنصر مختلف مش كابشن كلام: سايب بالحرف زي ما كان (NASKH · CREAM · خطين ذهب)
        assert_coverage(text, NASKH)
        font = None
        words = text.split()
        for fs in [60, 56, 52, 48]:
            font = ImageFont.truetype(NASKH, fs)
            sp = font.getlength(" ")
            lines = layout(words, font, CAP_MAXW, sp)
            if len(lines) <= 3:
                break
        asc, desc = font.getmetrics()
        th = asc + desc
        lh = int(th * 1.14)
        widths = [sum(font.getlength(w) for w in ln) + sp * (len(ln) - 1) for ln in lines]
        tw = int(max(widths))
        w = tw + 120
        h = lh * (len(lines) - 1) + th + 52
        top = 26
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for yy in (6, h - 10):
            d.rectangle((14, yy, w - 14, yy + 2), fill=(GOLD[0], GOLD[1], GOLD[2], 235))
        for i, ln in enumerate(lines):
            y = top + asc + i * lh
            xr = (w + widths[i]) / 2
            for word in ln:
                ww = font.getlength(word)
                d.text((xr, y), word, font=font, fill=CREAM, anchor="rs",
                       stroke_width=3, stroke_fill=(0, 0, 0, 190))
                xr -= ww + sp
        return img

    # كابشن الكلام — Cairo Black + RAQM، بدون بوكس، ستروك أسود ٥px
    font_path = cap_font_path()
    assert_coverage(text, font_path)
    words = text.split()
    size = 64
    lines = widths = None
    while size >= CAP_MIN_SIZE:
        font = ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.RAQM)
        sp = font.getlength(" ")
        lines = layout(words, font, CAP_MAXW, sp)
        widths = [sum(font.getlength(w) for w in ln) + sp * (len(ln) - 1) for ln in lines]
        if len(lines) <= 2 and max(widths) <= CAP_MAXW:
            break
        size -= 2
    if size < CAP_MIN_SIZE:
        # مفيش تصغير تحت أرضية قرار ٢٩١: نرفض ونقول السطر وعرضه والحد
        raise ValueError(
            f"سطر الكابشن مش داخل: {len(lines)} سطر وأعرض سطر {max(widths):.0f}px "
            f"(الحد سطرين و{CAP_MAXW}px) عند أرضية {CAP_MIN_SIZE}px — السطر: «{text}» · "
            f"الحل: قسّم السطر ٢–٤ كلمات (قرار ٣٢٧)، متصغّرش تحت {CAP_MIN_SIZE}px"
        )
    asc, desc = font.getmetrics()
    th = asc + desc
    lh = int(th * 1.14)
    tw = int(max(widths))
    padx, pady = 42, 24
    w = tw + padx * 2
    h = lh * (len(lines) - 1) + th + pady * 2
    top = pady
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # مفيش بوكس أسود — الستروك هو اللي بيعزل (قرار ٣٢٧)
    for i, ln in enumerate(lines):
        y = top + asc + i * lh
        xr = (w + widths[i]) / 2
        for word in ln:
            ww = font.getlength(word)
            col = CAP_GOLD if key and norm(word) == norm(key) else CAP_WHITE
            d.text((xr, y), word, font=font, fill=col, anchor="rs",
                   stroke_width=CAP_STROKE, stroke_fill=(0, 0, 0, 190))
            xr -= ww + sp
    return img


def text_box(text, fs, maxw=960, pad=34, fill=(6, 7, 9, 214)):
    assert_coverage(text, KUFI)
    words = text.split()
    for f in [fs, fs - 4, fs - 8, fs - 12]:
        font = ImageFont.truetype(KUFI, f)
        sp = font.getlength(" ")
        lines = layout(words, font, maxw, sp)
        if len(lines) <= 2:
            break
    asc, desc = font.getmetrics()
    th = asc + desc
    lh = int(th * 1.14)
    widths = [sum(font.getlength(w) for w in ln) + sp * (len(ln) - 1) for ln in lines]
    w = int(max(widths)) + pad * 2
    h = lh * (len(lines) - 1) + th + pad * 2
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=24, fill=fill)
    for i, ln in enumerate(lines):
        d.text((w / 2, pad + asc + i * lh), " ".join(ln), font=font, fill=WHITE, anchor="ms")
    return img

def static_overlay(logo):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rectangle((0, 0, W - 1, H - 1), outline=GOLD + (255,), width=4)
    d.rectangle((0, CARD_Y, W - 1, CARD_Y + CARD_H - 1), outline=GOLD + (255,), width=3)
    ov.alpha_composite(logo, (40, 44))
    t = text_box(TITLE, 56, pad=26)
    ov.alpha_composite(t, ((W - t.width) // 2, 232))
    return ov

NAME = "المهندس أمجد سمير"

def end_card(backdrop, logo, name=None):
    im = backdrop.copy()
    im = Image.eval(im, lambda v: int(v * 0.85))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=GOLD, width=4)
    big = logo.resize((300, 300), Image.LANCZOS)
    im.paste(big, ((W - 300) // 2, 430), big)
    for yy in (830, 1330):
        d.rectangle((180, yy, W - 180, yy + 2), fill=GOLD)
    t1 = text_box("تابعنا ليصلك ذكر كل يوم", 64)
    im.paste(t1, ((W - t1.width) // 2, 880), t1)
    t2 = text_box("زاد في دقيقة", 60)
    im.paste(t2, ((W - t2.width) // 2, 1090), t2)
    if name:
        assert_coverage(name, KUFI)
        nf = ImageFont.truetype(KUFI, 36)
        bb = nf.getbbox(name)
        asc2, _d2 = nf.getmetrics()
        baseline = 1330 + 18 + asc2 - bb[1]
        d.text((W / 2, baseline), name, font=nf, fill=GOLD,
               anchor="ms", stroke_width=2, stroke_fill=(0, 0, 0, 170))
    t3 = text_box("إيه أكتر حاجة بتقرّبك من ربنا في رجب؟", 48, maxw=860)
    im.paste(t3, ((W - t3.width) // 2, 1420), t3)
    return im.convert("RGB")

# ---------------- render ----------------
def build(mode="test"):
    logo = make_logo()
    backdrop = make_backdrop()
    ov = static_overlay(logo)
    plates = []
    for (s, e, txt, key, q) in CARDS:
        p = render_caption(txt, key, bool(q))
        plates.append(p)
    ec = end_card(backdrop, logo, NAME if mode == "name" else None)

    if mode == "test":
        for t in (1.0, 20.0, 39.0, 52.5):
            subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", SRC, "-frames:v", "1",
                            "-vf", f"crop=600:450:84:0,scale=1080:810:flags=lanczos", "/tmp/c.png", "-y"], check=True)
            card = Image.open("/tmp/c.png").convert("RGB")
            f = backdrop.copy()
            f.paste(card, (0, CARD_Y))
            f = Image.alpha_composite(f.convert("RGBA"), ov).convert("RGB")
            cur = None
            for i, (s, e, txt, key, q) in enumerate(CARDS):
                if s <= t <= e:
                    cur = plates[i]
            if cur is not None:
                py = caption_paste_y(cur)
                f.paste(cur, ((W - cur.width) // 2, py), cur)
            d = ImageDraw.Draw(f)
            d.rectangle((0, 1900, W - 1, 1907), fill=(58, 50, 34))
            d.rectangle((0, 1900, int(W * t / TOTAL), 1907), fill=CREAM)
            f.save(f"test_{t}.png")
        ec.save("test_end.png")
        print("test frames written")
        return

    vf = f"crop=560:450:104:0,scale=1120:900:flags=lanczos,fps={FPS}"
    base = backdrop.copy()
    base.paste(ov, (0, 0), ov)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", "0", "-t", f"{CONTENT_DUR}", "-i", SRC,
                            "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", "audio_final.m4a",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                            "-profile:v", "high", "-g", "60", "-threads", "4",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                            "-t", f"{TOTAL}", "-movflags", "+faststart", "rajab_v2_name.mp4"],
                           stdin=subprocess.PIPE)
    nbytes = 1120 * 900 * 3
    n = int(CONTENT_DUR * FPS)
    for i in range(n):
        buf = dec.stdout.read(nbytes)
        if len(buf) < nbytes:
            print("short read at", i); break
        card = Image.frombytes("RGB", (1120, 900), buf)
        z = 1.0 + 0.055 * (i / max(n - 1, 1))
        cw, ch = 1120 / z, 900 / z
        cx, cy = (1120 - cw) / 2, (900 - ch) / 2
        card = card.crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((CARD_W, CARD_H), Image.BILINEAR)
        f = base.copy()
        f.paste(card, (0, CARD_Y))
        d = ImageDraw.Draw(f)
        d.rectangle((0, CARD_Y, W - 1, CARD_Y + 3), fill=GOLD)
        d.rectangle((0, CARD_Y + CARD_H - 4, W - 1, CARD_Y + CARD_H - 1), fill=GOLD)
        t = i / FPS
        for j, (cs, ce, txt, key, q) in enumerate(CARDS):
            if cs <= t <= ce:
                p = plates[j]
                f.paste(p, ((W - p.width) // 2, caption_paste_y(p)), p)
                break
        d.rectangle((0, 1900, W - 1, 1907), fill=(58, 50, 34))
        d.rectangle((0, 1900, int(W * t / TOTAL), 1907), fill=CREAM)
        enc.stdin.write(f.tobytes())
        if i % 400 == 0:
            print("frame", i, "/", n, flush=True)
    dec.stdout.close(); dec.wait()
    for _ in range(int(END_DUR * FPS)):
        enc.stdin.write(ec.tobytes())
    enc.stdin.close(); enc.wait()
    print("done")

if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "test")
