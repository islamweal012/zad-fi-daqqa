#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""run_lab.py — يشغّل look.py و mix.py على أي فيديو ويطلع سجل JSON للداشبورد.

الاستخدام:
    python3 lab/run_lab.py film.mp4
    python3 lab/run_lab.py film.mp4 --label "رجب v4" --dashboard ../zad-mission-control/data/lab.json
    python3 lab/run_lab.py film.mp4 --no-mix        # قياس بس، من غير تطبيع صوت

المخرجات:
    lab/out/<name>.json          السجل الكامل للفيديو ده
    <dashboard> (اختياري)        بيتحدّث فيه results[] و updated_at

محتاج python3 + ffmpeg بس. السكربتين المتقاسين من motionmaxxing (Apache-2.0).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LOOK = os.path.join(HERE, "look.py")
MIX = os.path.join(HERE, "mix.py")


def die(msg):
    print("error: " + msg, file=sys.stderr)
    sys.exit(1)


def need(binary):
    if not shutil.which(binary):
        die("مش لاقي %s في الـPATH" % binary)


def run(cmd, timeout=900):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout + p.stderr


def probe(video):
    code, out = run(["ffprobe", "-v", "error", "-show_entries",
                     "stream=codec_type,width,height,r_frame_rate:format=duration,size",
                     "-of", "json", video], 120)
    if code != 0:
        die("ffprobe فشل على الملف: " + out.strip()[:300])
    data = json.loads(out)
    info = {"duration": float(data.get("format", {}).get("duration") or 0),
            "bytes": int(data.get("format", {}).get("size") or 0),
            "has_audio": False, "width": None, "height": None, "fps": None}
    for s in data.get("streams", []):
        if s.get("codec_type") == "video" and info["width"] is None:
            info["width"], info["height"] = s.get("width"), s.get("height")
            num, _, den = (s.get("r_frame_rate") or "0/1").partition("/")
            try:
                info["fps"] = round(float(num) / float(den or 1), 3)
            except (ValueError, ZeroDivisionError):
                pass
        if s.get("codec_type") == "audio":
            info["has_audio"] = True
    return info


def parse_look(stdout, gates_path):
    rec = {}
    m = re.search(r"^cuts\s+(\d+) detected", stdout, re.M)
    if m:
        rec["cuts"] = int(m.group(1))
    m = re.search(r"^final shot\s+([\d.]+)-([\d.]+)s.*?end hold ~\s*([\d.]+) s", stdout, re.M)
    if m:
        rec["final_shot_start"] = float(m.group(1))
        rec["final_shot_len"] = round(float(m.group(2)) - float(m.group(1)), 2)
        rec["end_hold"] = float(m.group(3))
    m = re.search(r"^static-ish\s+longest [\d.]+-[\d.]+s \(([\d.]+)s", stdout, re.M)
    if m:
        rec["longest_static"] = float(m.group(1))
    m = re.search(r"^still\s+(.*)$", stdout, re.M)
    if m and "no frozen" not in m.group(1):
        rec["frozen_stretches"] = [x.strip() for x in m.group(1).split(";") if x.strip()]
    m = re.search(r"integrated\s+(-?\d+(?:\.\d+)?) LUFS\s+LRA ([\d.]+) LU\s+true peak (-?\d+(?:\.\d+)?) dBFS", stdout)
    if m:
        rec["lufs"] = float(m.group(1))
        rec["lra"] = float(m.group(2))
        rec["true_peak"] = float(m.group(3))
    m = re.search(r"cut sync\s+(\d+) of (\d+) cuts", stdout)
    if m:
        rec["cuts_on_sound"] = int(m.group(1))
        rec["cuts_total"] = int(m.group(2))
    m = re.search(r"mean frame-to-frame luma change ([\d.]+)/255", stdout)
    if m:
        rec["motion_mean"] = float(m.group(1))
    rec["flags"] = [ln.split("FLAG", 1)[1].strip()
                    for ln in stdout.splitlines() if ln.strip().startswith("FLAG")]
    if os.path.isfile(gates_path):
        with open(gates_path, encoding="utf-8") as fh:
            g = json.load(fh)
        rec["gates"] = [{"id": x.get("id"), "name": x.get("name"), "status": x.get("status"),
                         "detail": x.get("detail")} for x in g.get("gates", [])]
        rec["gates_pass"] = all(x.get("status") != "FAIL" for x in g.get("gates", []))
    return rec


def parse_mix(stdout):
    m = re.search(r"integrated=(-?\d+(?:\.\d+)?) LUFS\s+true-peak=(-?\d+(?:\.\d+)?) dBFS", stdout)
    if not m:
        return None
    return {"lufs": float(m.group(1)), "true_peak": float(m.group(2))}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--label", help="اسم يظهر في الداشبورد (افتراضي: اسم الملف)")
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    ap.add_argument("--dashboard", help="ملف data/lab.json بتاع الداشبورد يتحدّث فيه")
    ap.add_argument("--no-mix", action="store_true", help="من غير mix.py (قياس بس)")
    args = ap.parse_args()

    need("ffmpeg")
    need("ffprobe")
    if not os.path.isfile(args.video):
        die("مفيش ملف بالمسار ده: " + args.video)
    if not os.path.isfile(LOOK):
        die("مفيش look.py جنب السكربت")

    os.makedirs(args.out, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.video))[0]
    work = os.path.join(args.out, stem + "-look")

    info = probe(args.video)
    code, out = run([sys.executable, LOOK, args.video, "--out", work], 1800)
    if code not in (0, 3):
        die("look.py فشل (كود %d):\n%s" % (code, out[-800:]))
    record = {
        "date": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "label": args.label or stem,
        "file": os.path.basename(args.video),
        "duration": round(info["duration"], 2),
        "resolution": "%sx%s" % (info["width"], info["height"]),
        "fps": info["fps"],
        "size_mb": round(info["bytes"] / 1048576, 2),
    }
    record.update(parse_look(out, os.path.join(work, "gates.json")))
    record["look_exit"] = code

    if info["has_audio"] and not args.no_mix and os.path.isfile(MIX):
        with tempfile.TemporaryDirectory() as td:
            audio = os.path.join(td, "audio.m4a")
            code_a, out_a = run(["ffmpeg", "-y", "-v", "error", "-i", args.video,
                                 "-vn", "-ac", "2", "-ar", "48000", audio], 600)
            if code_a == 0:
                wav = os.path.join(args.out, stem + "-mix.wav")
                code_m, out_m = run([sys.executable, MIX, "--duration", "%.2f" % info["duration"],
                                     "--out", wav, "--vo", audio + "@0"], 900)
                record["mix"] = parse_mix(out_m) or {"error": out_m.strip()[-300:]}
                record["mix_exit"] = code_m
                if code_m == 0 and os.path.isfile(wav):
                    record["mix_file"] = os.path.relpath(wav, HERE)

    out_json = os.path.join(args.out, stem + ".json")
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(record, fh, ensure_ascii=False, indent=1)

    if args.dashboard:
        dash = {"updated_at": None, "results": [], "techniques": []}
        if os.path.isfile(args.dashboard):
            with open(args.dashboard, encoding="utf-8") as fh:
                dash = json.load(fh)
        results = [r for r in dash.get("results", []) if r.get("file") != record["file"]]
        results.insert(0, record)
        dash["results"] = results[:50]
        dash["updated_at"] = record["date"]
        with open(args.dashboard, "w", encoding="utf-8") as fh:
            json.dump(dash, fh, ensure_ascii=False, indent=1)

    print(json.dumps(record, ensure_ascii=False, indent=1))
    print("\nسجل: " + out_json)


if __name__ == "__main__":
    main()
