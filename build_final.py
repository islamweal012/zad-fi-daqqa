# -*- coding: utf-8 -*-
"""Full «شهر رجب» build: narrator intro + sheikh clip + animated end card."""
import importlib.util, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

HERE = os.path.dirname(os.path.abspath(__file__))
b = load(os.path.join(HERE, "build_name.py"), "b")
INTRO_WAV = "speech-20261209-234522-5c8f6de5.wav"
Q_WAV = "speech-20261209-234526-b454481a.wav"
TAP_WAV = "tap.wav"
NASHEED = None            # set to a file name once chosen
OUT = "rajab_v4.mp4"

# حارس كارت الآية (قرار ١٥٥ · أمر main ٢١ ديسمبر ٢٠٢٦): الباني ده هو اللي طلّع «رجب v4» المنشور.
# الكروت نفسها لسه في build_name.py (عشان إعادة إنتاج القديم)، بس أي بناء جديد بيتوقف لو فيها كارت آية.
b.assert_no_quran_cards(b.CARDS)

W, H, GOLD, CREAM, WHITE = b.W, b.H, b.GOLD, b.CREAM, b.WHITE
FPS = b.FPS
INTRO_DUR = 6.68
CONTENT_DUR = 54.0
END_DUR = 7.9
ANIM_AT = 3.9             # follow animation starts this far into the end card
TAP_AT = ANIM_AT + 1.15   # press moment
TOTAL = INTRO_DUR + CONTENT_DUR + END_DUR

# ---------- audio ----------
AUDIO_MASTER = os.environ.get(
    "AUDIO_MASTER",
    os.path.join(HERE, "..", "Content-Creation-Infrastructure", "Video_Automation", "audio_master.py"),
)


def master_audio(src, dst):
    """تسوية بالقياس: loudnorm مرورين + True Peak → −١٤٫٠ LUFS ±٠٫٣ (قرار ٣٠٥).
    ممنوع أي ميكس بالسمع، وممنوع مخرج ما يعديش التحقق."""
    if not os.path.exists(AUDIO_MASTER):
        raise SystemExit(f"سكربت التسوية مش موجود: {AUDIO_MASTER} — ممنوع رندر بصوت غير مقيس")
    r = subprocess.run([sys.executable, AUDIO_MASTER, "--in", src, "--out", dst])
    if r.returncode != 0:
        raise SystemExit("التسوية فشلت — الجهارة أو True Peak بره المعيار (قرار ٣٠٥)")
    return dst


def mix_audio(path="mix_v3.m4a"):
    i_ms = 0
    c_ms = int(INTRO_DUR * 1000)
    q_ms = int((INTRO_DUR + CONTENT_DUR) * 1000)
    t_ms = int((INTRO_DUR + CONTENT_DUR + TAP_AT) * 1000)
    args = ["ffmpeg", "-y", "-v", "error",
            "-i", INTRO_WAV, "-i", "audio_final.m4a", "-i", Q_WAV, "-i", TAP_WAV]
    fc = (f"[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];"
          f"[1:a]atrim=0:{CONTENT_DUR},asetpts=N/SR/TB,aresample=48000,"
          f"aformat=channel_layouts=stereo,adelay={c_ms}|{c_ms}[a1];"
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay={q_ms}|{q_ms}[a2];"
          f"[3:a]aresample=48000,aformat=channel_layouts=stereo,volume=18dB,adelay={t_ms}|{t_ms}[a3];")
    ins = "[a0][a1][a2][a3]"
    n = 4
    if NASHEED:
        # bed: starts at intro end, silent through the recitation, runs to the end
        rec_a = int((INTRO_DUR + 28.3) * 1000)
        rec_b = int((INTRO_DUR + 37.7) * 1000)
        args += ["-stream_loop", "-1", "-i", NASHEED]
        fc += (f"[4:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.16,"
               f"atrim=0:{TOTAL},asetpts=N/SR/TB,"
               f"volume=enable='between(t,{INTRO_DUR+28.3:.2f},{INTRO_DUR+37.7:.2f})':volume=0[n0];")
        ins += "[n0]"; n = 5
    fc += f"{ins}amix=inputs={n}:normalize=0:duration=longest[aout]"
    raw = path + ".raw.m4a"
    args += ["-filter_complex", fc, "-map", "[aout]", "-t", f"{TOTAL}",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", raw]
    subprocess.run(args, check=True)
    master_audio(raw, path)
    try:
        os.remove(raw)
    except OSError:
        pass
    return path

# ---------- visuals ----------
_INTRO_BASE = None

def intro_base():
    """Clean dark gradient title backdrop in channel colours, no footage."""
    global _INTRO_BASE
    if _INTRO_BASE is not None:
        return _INTRO_BASE
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(11 + 6 * (1 - t)), int(21 + 11 * (1 - t)), int(17 + 7 * (1 - t))))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((W / 2 - 340, 300, W / 2 + 340, 980), fill=GOLD + (30,))
    glow = glow.filter(ImageFilter.GaussianBlur(130))
    im = Image.alpha_composite(im.convert("RGBA"), glow)
    ImageDraw.Draw(im).rectangle((0, 0, W - 1, H - 1), outline=GOLD, width=4)
    _INTRO_BASE = im.convert("RGB")
    return _INTRO_BASE

_INTRO_TXT = None

def intro_text():
    """Title laid out big, one RGBA strip per line, plus per-word reveal widths."""
    global _INTRO_TXT
    if _INTRO_TXT is not None:
        return _INTRO_TXT
    b.assert_coverage(b.TITLE, b.KUFI)
    fs = 124
    font = ImageFont.truetype(b.KUFI, fs)
    sp = font.getlength(" ")
    words = b.TITLE.split()
    lines = b.layout(words, font, 880, sp)
    asc, desc = font.getmetrics()
    th = asc + desc
    lh = int(th * 1.08)
    widths = [int(sum(font.getlength(w) for w in ln) + sp * (len(ln) - 1)) for ln in lines]
    bw = max(widths)
    imgs, reveals = [], []
    for ln in lines:
        im = Image.new("RGBA", (bw + 40, lh + 30), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text(((bw + 40) / 2, 15 + asc), " ".join(ln), font=font, fill=WHITE + (255,),
               anchor="ms", stroke_width=4, stroke_fill=(0, 0, 0, 150))
        imgs.append(im)
        cum, acc = [], 0.0
        for w in ln:
            acc += font.getlength(w) + sp
            cum.append(acc)
        reveals.append(cum)
    _INTRO_TXT = (font, lines, imgs, lh, bw, reveals)
    return _INTRO_TXT


def _ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def _feather(w, h, px=34):
    m = Image.new("L", (w, h), 255)
    if w > px:
        g = Image.linear_gradient("L").rotate(90, expand=True).resize((px, h), Image.BILINEAR)
        m.paste(g, (0, 0))
    return m


def intro_frames(n):
    logo = b.make_logo(170)
    base = intro_base().convert("RGBA")
    font, lines, imgs, lh, bw, reveals = intro_text()
    R0, R1 = 0.20, 2.95
    total_px = sum(r[-1] for r in reveals)
    block_h = lh * len(lines)
    sweep = Image.new("RGBA", (620, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sweep)
    for x in range(620):
        a = int(30 * (1 - abs(x - 310) / 310))
        d.line([(x, 0), (x, H)], fill=GOLD + (a,))
    sweep = sweep.filter(ImageFilter.GaussianBlur(46))
    for i in range(n):
        t = i / FPS
        f = base.copy()
        lp = _ease(t / 0.45)
        if lp > 0:
            sz = int(170 * (0.84 + 0.16 * lp))
            lg = logo.resize((sz, sz), Image.LANCZOS)
            lg.putalpha(lg.getchannel("A").point(lambda v: int(v * lp)))
            f.alpha_composite(lg, ((W - sz) // 2, 92))
        shown = _ease((t - R0) / (R1 - R0)) * total_px
        drift = -18 * (t / INTRO_DUR)
        y = 930 - block_h / 2 + drift
        left_px = shown
        for li, ln in enumerate(lines):
            r = max(0.0, min(left_px, reveals[li][-1]))
            left_px -= reveals[li][-1]
            if r > 2:
                im = imgs[li]
                r = im.width if r >= reveals[li][-1] - 0.5 else min(r + 20, im.width - 1)
                piece = im.crop((im.width - int(r), 0, im.width, im.height))
                if r < im.width - 2:
                    piece.putalpha(ImageChops.multiply(piece.getchannel("A"),
                                                       _feather(piece.width, piece.height)))
                right = (W + im.width) // 2
                f.alpha_composite(piece, (int(right - r), int(y + li * lh)))
        rp = _ease((t - 2.85) / 0.75)
        if rp > 0:
            half = int(170 * rp)
            dy = int(y + block_h + 26)
            d = ImageDraw.Draw(f)
            d.rectangle((W // 2 - half, dy, W // 2 + half, dy + 3), fill=GOLD)
        sp_ = (t - 3.55) / 1.9
        if 0 <= sp_ <= 1:
            x = int(-620 + sp_ * (W + 620))
            band = Image.new("RGBA", (620, int(block_h) + 120), (0, 0, 0, 0))
            band.paste(sweep.crop((0, 0, 620, band.height)), (0, 0))
            f.alpha_composite(band, (x, int(y - 60)))
        d = ImageDraw.Draw(f)
        d.rectangle((0, 1900, W - 1, 1907), fill=(58, 50, 34))
        d.rectangle((0, 1900, int(W * (t / TOTAL)) + 1, 1907), fill=CREAM)
        yield f.convert("RGB")


WORD_TIMES_FILE = os.path.join(HERE, "caption_word_times.json")


def load_word_times():
    """توقيت كل كلمة من Groq — إلزامي للكيوات الأطول من ٤ كلمات (G-10 · قرار ٤٠٣/٤٢٤).

    الشكل: {"نص الكيو": [[بداية, نهاية], ...]} لكل كلمة بنفس الترتيب.
    بيتولّد من تفريغ Groq للصوت (word timestamps) — مفيش تقدير.
    """
    if not os.path.exists(WORD_TIMES_FILE):
        raise SystemExit(
            f"مفيش {os.path.basename(WORD_TIMES_FILE)} — الكيوات الأطول من ٤ كلمات محتاجة "
            f"توقيت كلمات من Groq (G-10 · قرار ٤٠٣/٤٢٤). الشكل: "
            f'{{"نص الكيو": [[بداية, نهاية], ...]}} لكل كلمة.')
    return json.load(open(WORD_TIMES_FILE, encoding="utf-8"))


def main():
    audio = mix_audio()
    logo = b.make_logo(); bd = b.make_backdrop(); ov = b.static_overlay(logo)
    cues = b.split_all(b.CARDS, word_times=load_word_times())   # ValueError لو التوقيت ناقص
    plates = [b.render_caption(t, k) for (s, e, t, k) in cues]
    ec = b.end_card(intro_base(), logo, b.NAME).convert("RGBA")
    b._base_card = ec
    anim = load("/downloads/end_anim.py", "anim")
    anim.b._base_card = ec

    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", audio,
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                            "-profile:v", "high", "-g", "60", "-threads", "4",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                            "-t", f"{TOTAL}", "-movflags", "+faststart", OUT],
                           stdin=subprocess.PIPE)

    def bar(d, t):
        d.rectangle((0, 1900, W - 1, 1907), fill=(58, 50, 34))
        d.rectangle((0, 1900, int(W * min(t / TOTAL, 1.0)), 1907), fill=CREAM)

    n_intro = int(INTRO_DUR * FPS)
    for i, f in enumerate(intro_frames(n_intro)):
        enc.stdin.write(f.tobytes())

    vf = f"crop=560:450:104:0,scale=1120:900:flags=lanczos,fps={FPS}"
    base = bd.copy(); base.paste(ov, (0, 0), ov)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", "0", "-t", f"{CONTENT_DUR}", "-i", b.SRC,
                            "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    nbytes = 1120 * 900 * 3
    n = int(CONTENT_DUR * FPS)
    for i in range(n):
        buf = dec.stdout.read(nbytes)
        if len(buf) < nbytes:
            print("short read", i); break
        card = Image.frombytes("RGB", (1120, 900), buf)
        z = 1.0 + 0.055 * (i / max(n - 1, 1))
        cw, ch = 1120 / z, 900 / z
        cx, cy = (1120 - cw) / 2, (900 - ch) / 2
        card = card.crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((b.CARD_W, b.CARD_H), Image.BILINEAR)
        f = base.copy()
        f.paste(card, (0, b.CARD_Y))
        d = ImageDraw.Draw(f)
        d.rectangle((0, b.CARD_Y, W - 1, b.CARD_Y + 3), fill=GOLD)
        d.rectangle((0, b.CARD_Y + b.CARD_H - 4, W - 1, b.CARD_Y + b.CARD_H - 1), fill=GOLD)
        t = i / FPS
        for j, (cs, ce, txt, key) in enumerate(cues):
            if cs <= t <= ce:
                p = plates[j]
                f.paste(p, ((W - p.width) // 2, b.caption_paste_y(p)), p)
                break
        bar(d, INTRO_DUR + t)
        enc.stdin.write(f.tobytes())
        if i % 500 == 0:
            print("content frame", i, "/", n, flush=True)
    dec.stdout.close(); dec.wait()

    n_end = int(END_DUR * FPS)
    for i in range(n_end):
        te = i / FPS
        f = ec if te < ANIM_AT else anim.frame(te - ANIM_AT).convert("RGBA")
        d = ImageDraw.Draw(f)
        bar(d, INTRO_DUR + CONTENT_DUR + te)
        enc.stdin.write(f.convert("RGB").tobytes())
    enc.stdin.close(); enc.wait()
    print("done", OUT)

if __name__ == "__main__":
    main()
