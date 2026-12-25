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
# ---- الهوية (قرار ٢٨٣ · ٣١٧ · ٣٢١ · ٢٢٠ · ٢٣٨) — نفس أرقام Library/templates/visual-identity-v2.md §٠ ----
LOGO_SIZE, LOGO_TOP = 150, 59      # ١٥٠px مركزه y=134 → حده السفلي ٢٠٩
NAME_CARD_Y = 229                  # logoBottom (٢٠٩) + ٢٠ (قرار ٢٣٦-تعديل · ٣١٧)
ENDCARD_BG = (0x27, 0x27, 0x27)    # #272727 — خلفية كارت النهاية (قرار ٢٢٠ · ٢٣٨)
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
def assert_no_quran_cards(cards):
    """حارس الكابشن — قرار ١٥٥ · ٤٠٩ · G-08 · بند النص ١٩. مفيش استثناء ومفيش باب خلفي:
    · علم كارت آية (q=1) = ممنوع نهائياً.
    · أي قوس قرآني ﴿ ﴾ في كابشن عادي = ممنوع (خارج قالب T3-AYAH).
    · ذكر ربنا في جملة عادية مسموح — «قال سبحانه وتعالى» كلام مش كارت آية.
    ملاحظة G-08: اقتباس آية على لسان الراوي خارج T3-AYAH ممنوع حتى من غير أقواس.
    سطر «يعني إيه فلا تظلموا فيهن أنفسكم؟» في CARDS_ALL سطر اختبار بصري بس
    (قرار ٤١٩: بيلد «رجب» مش هيتعاد نشره) — وده مش استثناء في الحارس.
    """
    bad = []
    for c in cards:
        txt = c[2] if len(c) > 2 else ""
        flag = c[4] if len(c) > 4 else 0
        if flag == QURAN_CARD_FLAG:
            bad.append((txt, "علم كارت آية (q=1)"))
        elif any(m in txt for m in QURAN_MARKS):
            bad.append((txt, "قوس قرآني ﴿﴾ خارج T3-AYAH — G-08/بند النص ١٩"))
    if bad:
        for txt, why in bad:
            print("FAIL  كارت آية/قوس قرآني ممنوع: «%s» (%s)" % (txt, why), file=sys.stderr)
        raise SystemExit("كارت آية أو قوس قرآني ممنوع — قرار ١٥٥ · ٤٠٩ · G-08 (الآيات في T3-AYAH بس)")


CARDS_ALL = [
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
 (37.75, 40.10, "يعني في الأشهر الحرم في قول بعض المفسرين", "المفسرين", 0),
 (40.15, 42.30, "يعني إيه فلا تظلموا فيهن أنفسكم؟", "يعني", 0),
 (42.40, 43.70, "يعني بالذنوب والمعاصي", "المعاصي", 0),
 (44.25, 45.60, "في الأشهر دي بالذات", "بالذات", 0),
 (46.65, 47.95, "الذنب بيضاعف", "بيضاعف", 0),
 (48.00, 49.65, "في الأشهر الحرم", "الحرم", 0),
 (49.80, 51.90, "زي ما الذنب كده بيضاعف فين؟", "فين", 0),
 (51.95, 53.60, "في الحرم", "الحرم", 0),
]

def is_quran_card(c):
    """كارت آية = علم ١ أو قوس قرآني ﴿﴾. ذكر ربنا في جملة عادية مش كارت آية."""
    txt = c[2] if len(c) > 2 else ""
    flag = c[4] if len(c) > 4 else 0
    return flag == QURAN_CARD_FLAG or any(m in txt for m in QURAN_MARKS)


# قرار ١٥٥/٤٠٩: كروت الآية ممنوعة في البيلد — مكانها قالب T3-AYAH (شات زجاجي).
# البيانات محفوظة في CARDS_ALL للمرجع، والبيلد بيمشي على CARDS بس.
LEGACY_QURAN_CARDS = [c for c in CARDS_ALL if is_quran_card(c)]
CARDS = [c for c in CARDS_ALL if not is_quran_card(c)]
if LEGACY_QURAN_CARDS:
    print(f"[استبعاد] {len(LEGACY_QURAN_CARDS)} كارت آية مش داخل البيلد (قرار ١٥٥/٤٠٩ — مكانها T3-AYAH):")
    for _c in LEGACY_QURAN_CARDS:
        print(f"   · «{_c[2]}»")
assert_no_quran_cards(CARDS)

# ---- تقسيم الكيو الطويل (قرار ٣٢٧: ٢–٤ كلمات للكيو) ----
CAP_MAX_WORDS = 4


def split_cue(start, end, text, key, word_times=None, allow_estimated=False):
    """يقسّم كيو أطول من ٤ كلمات لكيوبات ٢–٤ كلمات (قرار ٣٢٧).

    word_times: [(بداية الكلمة, نهايتها), ...] بنفس ترتيب كلمات النص — من Groq.
    من غيرها: ValueError، مفيش تقدير (G-10 · ٤٠٣ · ٤٢٤).
    allow_estimated معامل صريح افتراضيًا False، وممنوع يعدّي من build() في الإنتاج.
    مفيش فلاج عام ولا متغير بيئة يفتح التقدير.
    """
    words = text.split()
    if len(words) <= CAP_MAX_WORDS:
        return [(start, end, text, key)]

    n = -(-len(words) // CAP_MAX_WORDS)          # عدد الكيوبات
    base, extra = divmod(len(words), n)
    groups, idx, i = [], [], 0
    for g in range(n):
        size = base + (1 if g < extra else 0)
        groups.append(words[i:i + size])
        idx.append((i, i + size))
        i += size

    if word_times is not None:
        if len(word_times) != len(words):
            raise ValueError(
                f"word_timestamps مش مطابقة للنص: {len(word_times)} توقيت مقابل {len(words)} كلمة "
                f"— «{text}»")
        cues = []
        for g, (a, b) in zip(groups, idx):
            cues.append((round(float(word_times[a][0]), 3),
                         round(float(word_times[b - 1][1]), 3),
                         " ".join(g), key))
        return cues

    if not allow_estimated:
        raise ValueError(
            f"تقسيم الكيو محتاج word_timestamps من Groq (G-10 · قرار ٤٠٣/٤٢٤) — "
            f"مفيش تقدير في الإنتاج: «{text}»")

    # اختبار بصري بس: توزيع تقديري بنسبة عدد حروف كل كيو، متصل من غير فراغ.
    weights = [sum(len(w) for w in g) for g in groups]
    total_w = sum(weights) or 1
    span = end - start
    cues, t = [], start
    for g, w in zip(groups, weights):
        d = span * w / total_w
        cues.append([round(t, 3), round(t + d, 3), " ".join(g), key])
        t += d
    cues[-1][1] = end
    return [tuple(c) for c in cues]


def split_all(cards, word_times=None, allow_estimated=False):
    out = []
    for (s0, e0, txt, key, *_rest) in cards:
        out.extend(split_cue(s0, e0, txt, key,
                             word_times=(word_times or {}).get(txt),
                             allow_estimated=allow_estimated))
    return out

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
def make_logo(size=LOGO_SIZE):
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
CAP_MAXW = 1000   # ١٠٠٠ = نفس MAX_W في Video_Automation/textlayer_pil.py — مصدر الرقم: Library/templates/visual-identity-v2.md §٠ (كان ٩٠٠: تعارض الأرقام اللي اتشخص ٢٥ ديسمبر ٢٠٢٦)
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



# ---- موضع الكابشن: قرار اسلام ٢٥ ديسمبر ٢٠٢٦ — الحبر كله جوه ١٣٤٤–١٤٧٤ (١٣٠px) ----
CAP_BAND_TOP, CAP_BAND_BOTTOM = 1344, 1474     # ١٣٠px (قرار ٢٥ ديسمبر ٢٠٢٦ — كان ١٣٤٤–١٤٤٠ = ٩٦px وملغي) · المركز ١٤٠٩
CAP_BAND_CENTER = (CAP_BAND_TOP + CAP_BAND_BOTTOM) // 2   # ١٤٠٩
CAP_PAD_Y = 24                                  # نفس pady في render_caption
CAP_BAND_H = CAP_BAND_BOTTOM - CAP_BAND_TOP     # ١٣٠px — ارتفاع الحبر المسموح

def caption_paste_y(img):
    """y اللي يخلي حبر الكابشن جوه ١٣٤٤–١٤٧٤ ومركزه على ١٤٠٩.
    بيقيس الـbbox الفعلي للصورة (مش الحشو) عشان المركز يطلع مضبوط."""
    bb = img.getbbox() or (0, 0, img.width, img.height)
    ink_top_in, ink_bottom_in = bb[1], bb[3]
    ink_h = max(1, ink_bottom_in - ink_top_in)
    y = CAP_BAND_CENTER - (ink_top_in + ink_bottom_in) // 2      # توسيط على الحبر
    if ink_h <= CAP_BAND_H:
        if y + ink_top_in < CAP_BAND_TOP:
            y = CAP_BAND_TOP - ink_top_in
        elif y + ink_bottom_in > CAP_BAND_BOTTOM:
            y = CAP_BAND_BOTTOM - ink_bottom_in
    else:
        print(f"[تحذير] حبر الكابشن {ink_h}px أطول من نطاق {CAP_BAND_H}px (١٣٤٤–١٤٧٤) — اتوسّط على {CAP_BAND_CENTER}")
    return y


def _caption_render(text, key):
    """يرجّع (الصورة، المقاس، ارتفاع الحبر). بيرفض لو الكيو محتاج أصغر من ٥٨px.
    كابشن الكلام (قرار ٣٢٧/٢٩١): كيوب واحد = سطر واحد، حبره جوه ١٣٠px.
    كروت الآية مش هنا — قرار ٤٠٩ بيحصرها في قالب T3-AYAH."""
    if "،" in text:                      # بند النص ١١: مفيش فاصلة في الكابشن
        print(f"[نص ١١] شلت الفاصلة «،» من الكابشن: «{text}»")
        text = text.replace("،", " ")
    font_path = cap_font_path()
    assert_coverage(text, font_path)
    words = text.split()

    def _draw(size):
        font = ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.RAQM)
        sp = font.getlength(" ")
        lines = layout(words, font, CAP_MAXW, sp)
        widths = [sum(font.getlength(w) for w in ln) + sp * (len(ln) - 1) for ln in lines]
        asc, desc = font.getmetrics()
        th = asc + desc
        lh = int(th * 1.14)
        tw = int(max(widths))
        padx, pady = 42, 24
        w = tw + padx * 2
        h = lh * (len(lines) - 1) + th + pady * 2
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for i, ln in enumerate(lines):
            y = pady + asc + i * lh
            xr = (w + widths[i]) / 2
            for word in ln:
                ww = font.getlength(word)
                col = CAP_GOLD if key and norm(word) == norm(key) else CAP_WHITE
                d.text((xr, y), word, font=font, fill=col, anchor="rs",
                       stroke_width=CAP_STROKE, stroke_fill=(0, 0, 0, 190))
                xr -= ww + sp
        bb = img.getbbox() or (0, 0, w, h)
        return img, len(lines), bb[3] - bb[1], max(widths)

    # أكبر مقاس بين ٦٤ و٥٨ بيدي سطر واحد وحبره ≤ ٩٦px. مفيش نزول تحت ٥٨px.
    for size in range(64, CAP_MIN_SIZE - 1, -2):
        img, nlines, ink, widest = _draw(size)
        if widest > CAP_MAXW:
            continue
        if nlines == 1 and ink <= CAP_BAND_H:
            return img, size, ink
    raise ValueError(
        f"الكابشن مش داخل النطاق عند أرضية {CAP_MIN_SIZE}px: «{text}» — "
        f"قسّمه لكيوبات ٢–{CAP_MAX_WORDS} كلمات (قرار ٣٢٧). "
        f"النطاق {CAP_BAND_H}px والمقاس ممنوع ينزل تحت {CAP_MIN_SIZE}px."
    )


def render_caption(text, key, is_quran=False):
    """كابشن جاهز للّصق (سطر واحد، مقاس ≥ ٥٨px، حبره جوه النطاق).

    is_quran موجودة للتوافق مع المنادين القدامى (build_final.py بيمرّر bool(q))،
    وأي True بيوقف فوراً: كارت الآية مكانه قالب T3-AYAH (قرار ١٥٥ · ٤٠٩).
    """
    if is_quran:
        raise SystemExit("كارت آية ممنوع — قرار ١٥٥/٤٠٩: مكانه قالب T3-AYAH")
    return _caption_render(text, key)[0]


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
    # قرار ٢٨٣ · ٣١٧ · ٣٢١: اللوجو ١٥٠px في نص العرض، مركزه y=134 — مش ٢٠٠px في الركن (40,44)
    ov.alpha_composite(logo, ((W - logo.width) // 2, LOGO_TOP))
    t = text_box(TITLE, 56, pad=26)
    ov.alpha_composite(t, ((W - t.width) // 2, NAME_CARD_Y))   # ٢٢٩ = حافة اللوجو ٢٠٩ + ٢٠
    return ov

NAME = "المهندس أمجد سمير"

def end_card(name=None):
    # قرار ٢٢٠ عنصر ٥ · ٢٣٨: كارت النهاية **بدون لوجو**، وخلفيته داكنة محايدة #272727
    # (مش فريم الفيديو المغبّش، ومش لوجو ٣٠٠px). المواصفة: Library/endcard-spec.md.
    im = Image.new("RGB", (W, H), ENDCARD_BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=GOLD, width=4)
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
def build(mode="prod", word_times=None, allow_estimated=False):
    """mode="test" = معاينة بصرية بس · أي وضع تاني = إنتاج.

    في الإنتاج: مفيش توقيت تقديري بأي شكل — allow_estimated=True بيوقف البيلد،
    والتقسيم بياخد word_times من Groq أو يرمي ValueError (G-10 · ٤٠٣ · ٤٢٤).
    """
    if mode != "test" and allow_estimated:
        raise SystemExit("ممنوع: توقيت تقديري في بيلد إنتاجي (G-10 · قرار ٤٠٣/٤٢٤) — "
                         "هات word_timestamps من Groq.")
    if mode == "test":
        print("=== وضع اختبار بصري (TEST-ONLY): المخرج ده مش إنتاجي ===")
        cues = split_all(CARDS, word_times=word_times, allow_estimated=True)
    else:
        cues = split_all(CARDS, word_times=word_times)   # ValueError لو مفيش توقيت كلمات
    logo = make_logo()
    backdrop = make_backdrop()
    ov = static_overlay(logo)
    plates = []
    for (s, e, txt, key) in cues:
        p = render_caption(txt, key)
        plates.append(p)
    ec = end_card(NAME if mode == "name" else None)

    if mode == "test":
        for t in (1.0, 20.0, 39.0, 52.5):
            subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", SRC, "-frames:v", "1",
                            "-vf", f"crop=600:450:84:0,scale=1080:810:flags=lanczos", "/tmp/c.png", "-y"], check=True)
            card = Image.open("/tmp/c.png").convert("RGB")
            f = backdrop.copy()
            f.paste(card, (0, CARD_Y))
            f = Image.alpha_composite(f.convert("RGBA"), ov).convert("RGB")
            cur = None
            for i, (s, e, txt, key) in enumerate(cues):
                if s <= t <= e:
                    cur = plates[i]
            if cur is not None:
                py = caption_paste_y(cur)
                f.paste(cur, ((W - cur.width) // 2, py), cur)
            d = ImageDraw.Draw(f)
            d.rectangle((0, 1900, W - 1, 1907), fill=(58, 50, 34))
            d.rectangle((0, 1900, int(W * t / TOTAL), 1907), fill=CREAM)
            f.save(f"TEST-ONLY_frame_{t}.png")
        ec.save("TEST-ONLY_end.png")
        print("test frames written — TEST-ONLY_*.png (مش مخرج إنتاجي)")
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
        for j, (cs, ce, txt, key) in enumerate(cues):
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
    # الافتراضي إنتاج. المعاينة البصرية بتتطلب صراحة: python3 build_name.py test
    build(sys.argv[1] if len(sys.argv) > 1 else "prod")
