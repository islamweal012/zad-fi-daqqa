#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""nightly_report.py — سجل الفحص الليلي لريبو القناة.

مش بيرندر ومش بينشر ومش بيلمس أي ملف محتوى.
بيسجّل حقائق الريبو زي ما هي:
  - نتيجة فحص تغطية الحروف (check_glyphs.py) اللي اتشغّل قبله
  - حركة الكوميتات في آخر ٢٤ ساعة
  - عدد سجلات الطابور والأرشيف

المخرجات:
    log/<التاريخ>.md   سجل اليوم
    log/health.json    نفس الحقائق للآلة (آخر ٣٠ يوم)
"""

import datetime as dt
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAIRO = dt.timezone(dt.timedelta(hours=2), "Africa/Cairo")


def git(*args):
    try:
        p = subprocess.run(
            ["git"] + list(args),
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=120,
        )
        return p.stdout.strip() if p.returncode == 0 else ""
    except Exception:
        return ""


def count(pattern):
    return len(glob.glob(os.path.join(ROOT, pattern)))


def tail(path, lines=25):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read().strip()
    except OSError:
        return ""
    return "\n".join(text.splitlines()[-lines:])


def main():
    now = dt.datetime.now(CAIRO)
    day = now.strftime("%Y-%m-%d")

    result = os.environ.get("GLYPHS_RESULT", "unknown").strip().lower()
    glyph_ok = result == "success"
    glyph_log = tail(os.environ.get("GLYPHS_LOG", ""))
    run_url = os.environ.get("RUN_URL", "").strip()

    commits_raw = git("log", "--since=24 hours ago", "--pretty=%h\t%ad\t%s", "--date=format:%H:%M")
    commits = [line for line in commits_raw.splitlines() if line.strip()]

    files_raw = git("log", "--since=24 hours ago", "--name-only", "--pretty=format:")
    changed = sorted({line.strip() for line in files_raw.splitlines() if line.strip()})

    queue_n = count("content/queue/*.json")
    published_n = count("content/published/*.json")

    facts = {
        "date": day,
        "at": now.isoformat(),
        "glyphs": "pass" if glyph_ok else ("fail" if result == "failure" else result),
        "commits_24h": len(commits),
        "files_changed_24h": len(changed),
        "queue_records": queue_n,
        "published_records": published_n,
        "python": sys.version.split()[0],
        "run_url": run_url,
    }

    lines = []
    lines.append("# الفحص الليلي — %s" % day)
    lines.append("")
    lines.append("اتولّد لوحده من GitHub Actions. مش فيه رقم مكتوب بالإيد.")
    lines.append("")
    lines.append("| الحاجة | النتيجة |")
    lines.append("| --- | --- |")
    lines.append("| فحص تغطية الحروف | %s |" % ("سليم ✓" if glyph_ok else "فشل ✕"))
    lines.append("| كوميتات آخر ٢٤ ساعة | %d |" % len(commits))
    lines.append("| ملفات اتغيّرت آخر ٢٤ ساعة | %d |" % len(changed))
    lines.append("| سجلات في الطابور | %d |" % queue_n)
    lines.append("| سجلات في الأرشيف | %d |" % published_n)
    lines.append("| بايثون | %s |" % facts["python"])
    lines.append("")
    lines.append("وقت التشغيل: %s (القاهرة)" % now.strftime("%Y-%m-%d %H:%M"))
    if run_url:
        lines.append("")
        lines.append("التشغيل: %s" % run_url)

    if commits:
        lines.append("")
        lines.append("## الكوميتات")
        for c in commits[:20]:
            lines.append("- %s" % c.replace("\t", " · "))

    if not glyph_ok and glyph_log:
        lines.append("")
        lines.append("## آخر السطور من الفحص")
        lines.append("")
        lines.append("```")
        lines.append(glyph_log)
        lines.append("```")

    os.makedirs(os.path.join(ROOT, "log"), exist_ok=True)
    with open(os.path.join(ROOT, "log", "%s.md" % day), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    health_path = os.path.join(ROOT, "log", "health.json")
    health = {"schema_version": 1, "days": []}
    if os.path.exists(health_path):
        try:
            with open(health_path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded.get("days"), list):
                health = loaded
        except Exception:
            pass
    health["days"] = [d for d in health["days"] if d.get("date") != day]
    health["days"].append(facts)
    health["days"] = sorted(health["days"], key=lambda d: d.get("date", ""))[-30:]
    with open(health_path, "w", encoding="utf-8") as f:
        json.dump(health, f, ensure_ascii=False, indent=1)
        f.write("\n")

    print("فحص ليلي %s: الحروف=%s · كوميتات=%d · طابور=%d · أرشيف=%d"
          % (day, facts["glyphs"], len(commits), queue_n, published_n))


if __name__ == "__main__":
    main()
