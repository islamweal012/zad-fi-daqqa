#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Smoke check لكل ملفات .py في الريبو + نداء الدوال اللي بتتغيّر توقيعاتها.

قاعدة اسلام ٢٢ ديسمبر ٢٠٢٦: قبل أي دمج يغيّر توقيع دالة، لازم نتأكد إن مفيش
منادي في الريبو اتكسر. السكربت بيعمل حاجتين:

  ١) استيراد كل ملف .py في الريبو (كل واحد في subprocess منفصل، عشان
     سكربت بيرمي SystemExit ما يوقّفش الباقي).
  ٢) نداء الدوال الحسّاسة في build_name.py بالشكلين (القديم والجديد) والتأكد
     إن الكابشن داخل النطاق ١٣٤٤–١٤٤٠ بقياس بكسلات فعلي.

التشغيل:  python3 qa/smoke_calls.py
الخروج: 0 = كله سليم · 1 = فيه فشل
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
BAND_TOP, BAND_BOTTOM = 1344, 1440

ASSETS = ("ref42_1080.png", "tap.wav")
ASSET_DIRS = ("fonts",)
MEDIA = "video-c6ed5440.mp4"          # SRC بتاع build_name — مش في الريبو


def tracked_py():
    out = subprocess.check_output(["git", "ls-files", "*.py"], cwd=REPO).decode().split()
    return [p for p in out if os.path.exists(os.path.join(REPO, p))]


def make_sandbox():
    """مجلد مؤقت فيه لينكات لكل الملفات + فيديو وهمي (عشان السكربتات اللي بتحتاج SRC)."""
    tmp = tempfile.mkdtemp(prefix="smoke-")
    for p in tracked_py():
        dst = os.path.join(tmp, p)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        os.symlink(os.path.join(REPO, p), dst)
    # كل حاجة في الريبو (ما عدا .git) عشان المسارات النسبية تشتغل زي الأصل
    for name in os.listdir(REPO):
        if name in (".git", ".github"):
            continue
        src = os.path.join(REPO, name)
        dst = os.path.join(tmp, name)
        if not os.path.lexists(dst):
            os.symlink(src, dst)
    if shutil.which("ffmpeg"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi",
                        "-i", "color=c=0x1a2233:s=1080x1920:r=30:d=70",
                        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                        os.path.join(tmp, MEDIA)], check=False)
    return tmp


def import_check(tmp, rel):
    """استيراد ملف في subprocess منفصل. بيرجّع (الحالة، الرسالة)."""
    code = (
        "import importlib.util,sys,os\n"
        f"p={os.path.join(tmp, rel)!r}\n"
        "spec=importlib.util.spec_from_file_location('m_'+os.path.basename(p)[:-3],p)\n"
        "m=importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(m)\n"
        "print('IMPORT-OK')\n"
    )
    r = subprocess.run([sys.executable, "-c", code], cwd=tmp, capture_output=True,
                       text=True, timeout=180)
    if r.returncode == 0:
        # سكربتات بترمي sys.exit(0) وقت الاستيراد ما بتطبعش IMPORT-OK — المهم كود الخروج
        return "OK", ""
    out = (r.stdout.strip().splitlines() or [""])[-1]
    err = (r.stderr.strip().splitlines() or [out or "(بدون رسالة)"])[-1]
    if "No such file or directory" in err or "Error opening input" in err:
        return "SKIP", "ملف ميديا مش موجود: " + err[:110]
    return "FAIL", err[:160]


def load_build_name():
    spec = importlib.util.spec_from_file_location("build_name", os.path.join(REPO, "build_name.py"))
    m = importlib.util.module_from_spec(spec)
    sys.argv = ["build_name.py"]
    spec.loader.exec_module(m)
    return m


def api_checks():
    """نداء الدوال الحسّاسة بالشكل القديم والجديد + قياس الحبر الفعلي."""
    import inspect
    from PIL import ImageChops

    b = load_build_name()
    results = []

    def rec(name, ok, detail=""):
        results.append((name, "PASS" if ok else "FAIL", detail))

    # ---- التوقيعات ----
    sig_rc = list(inspect.signature(b.render_caption).parameters)
    rec("توقيع render_caption", sig_rc[:2] == ["text", "key"] and len(sig_rc) == 3,
        str(sig_rc))
    sig_py = list(inspect.signature(b.caption_paste_y).parameters)
    rec("توقيع caption_paste_y", sig_py == ["img"], str(sig_py))
    sig_sc = list(inspect.signature(b.split_cue).parameters)
    rec("توقيع split_cue", sig_sc == ["start", "end", "text", "key", "word_times",
                                      "allow_estimated"], str(sig_sc))
    sig_b = inspect.signature(b.build).parameters
    rec("افتراضي build إنتاجي", sig_b["mode"].default == "prod", str(sig_b["mode"].default))

    # ---- نداءات ----
    def call(name, fn, want_exc=None):
        """بينفّذ نداء ويسجّل PASS/FAIL — الاستثناء غير المتوقع = FAIL مش كراش."""
        try:
            out = fn()
        except (Exception, SystemExit) as exc:        # noqa: BLE001
            if want_exc and isinstance(exc, want_exc):
                rec(name, True, type(exc).__name__)
            else:
                rec(name, False, f"{type(exc).__name__}: {exc}")
            return None
        if want_exc:
            rec(name, False, f"متوقع {want_exc.__name__} ومفيش استثناء")
            return None
        rec(name, True, str(out)[:60])
        return out

    img = call("render_caption(text, key)", lambda: b.render_caption("قال سبحانه وتعالى", "سبحانه").size)
    call("render_caption(text, key, False)",
         lambda: b.render_caption("قال سبحانه وتعالى", "سبحانه", False).size)
    call("render_caption(..., True) بيرفض",
         lambda: b.render_caption("x", "x", True), want_exc=SystemExit)
    img = b.render_caption("قال سبحانه وتعالى", "سبحانه")
    call("caption_paste_y(صورة)", lambda: b.caption_paste_y(img))

    long_txt = "لأن الذنب بيضاعف في الأشهر الحرم"
    call("split_cue من غير word_times بيرفض",
         lambda: b.split_cue(3.6, 5.9, long_txt, "بيضاعف"), want_exc=ValueError)

    ws = long_txt.split()
    wt = [[3.60 + i * 0.3, 3.90 + i * 0.3] for i in range(len(ws))]
    cues = call("split_cue بتوقيت كلمات",
                lambda: len(b.split_cue(3.6, 5.9, long_txt, "بيضاعف", word_times=wt)))
    rec("split_cue رجّع كيوبات", cues == 2, f"{cues} كيو")

    call("build إنتاجي + allow_estimated بيرفض",
         lambda: b.build("prod", allow_estimated=True), want_exc=SystemExit)

    # ---- قياس الحبر على الفريم الناتج ----
    fake = {}
    for (s0, e0, t, k, *_r) in b.CARDS:
        w = t.split()
        step = (e0 - s0) / len(w)
        fake[t] = [[round(s0 + i * step, 3), round(s0 + (i + 1) * step, 3)] for i in range(len(w))]
    all_cues = b.split_all(b.CARDS, word_times=fake)
    logo = b.make_logo(); bd = b.make_backdrop(); ov = b.static_overlay(logo)
    base = bd.copy(); base.paste(ov, (0, 0), ov); base = base.convert("RGB")
    outside = []
    for (s, e, t, k) in all_cues:
        p = b.render_caption(t, k)
        f = base.copy()
        f.paste(p, ((b.W - p.width) // 2, b.caption_paste_y(p)), p)
        bb = ImageChops.difference(base, f).convert("L").getbbox()
        if bb[1] < BAND_TOP or bb[3] - 1 > BAND_BOTTOM:
            outside.append((t, bb[1], bb[3] - 1))
    rec(f"حبر {len(all_cues)} كيو جوه {BAND_TOP}–{BAND_BOTTOM}",
        not outside, f"بره النطاق: {outside}" if outside else "كلهم جوه")

    return results


def main():
    print(f"smoke check — {REPO}")
    print(f"ملفات .py: {len(tracked_py())}")
    tmp = make_sandbox()
    try:
        print("\n=== استيراد كل ملفات .py ===")
        bad = 0
        for rel in tracked_py():
            try:
                status, msg = import_check(tmp, rel)
            except subprocess.TimeoutExpired:
                status, msg = "FAIL", "timeout 180s"
            print(f"  {status:<5} {rel:<32} {msg}")
            if status == "FAIL":
                bad += 1

        print("\n=== نداء الدوال الحسّاسة (build_name) ===")
        cwd0 = os.getcwd()
        os.chdir(tmp)                      # عشان SRC والأصول النسبية
        try:
            results = api_checks()
        finally:
            os.chdir(cwd0)
        for name, status, detail in results:
            print(f"  {status:<5} {name:<40} {detail}")
        api_bad = sum(1 for _n, s, _d in results if s == "FAIL")

        total_bad = bad + api_bad
        print(f"\nالنتيجة: استيراد فاشل {bad} · نداءات فاشلة {api_bad}")
        print("SMOKE OK" if total_bad == 0 else "SMOKE FAILED")
        return 0 if total_bad == 0 else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
