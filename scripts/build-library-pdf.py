#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني library/checklist.pdf من library/checklist.md + أجزاء البوابة checklist-0N-*.md + library/errors.md.

الاستخدام:
    python3 scripts/build-library-pdf.py

محتاج بايثون 3 (مكتبة قياسية بس) + google-chrome أو chromium أو wkhtmltopdf.
"""

import html
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
LIB = os.path.join(REPO, "library")
# البوابة اتقسمت على Library/checklist-0N-*.md (قرار ٢٤٣) — الـ PDF لازم يضمها كلها،
# وإلا بنود كتير بتغيب عن الملف المطبوع (حادثة run 307–309: «حركة على نص عربي» ناقصة).
_PARTS = sorted(
    f for f in os.listdir(LIB)
    if f.startswith("checklist-") and f.endswith(".md") and f != "checklist-history.md"
)
SOURCES = ["checklist.md"] + _PARTS + ["errors.md"]
OUT_PDF = os.path.join(LIB, "checklist.pdf")

CSS = """
@page { size: A4; margin: 16mm 13mm 16mm 13mm; }
* { box-sizing: border-box; }
body {
  font-family: "Noto Naskh Arabic", "Noto Kufi Arabic", "Amiri", "Noto Sans Arabic", serif;
  direction: rtl; text-align: right;
  color: #17201c; font-size: 12.5pt; line-height: 1.8; margin: 0;
}
.cover { page-break-after: always; padding-top: 55mm; text-align: center; }
.cover h1 { font-size: 30pt; margin: 0 0 6mm; color: #0b5d3b; border: none; }
.cover .rule { width: 60mm; height: 2mm; background: #c9a227; margin: 0 auto 8mm; }
.cover p { font-size: 12pt; color: #4a5751; margin: 3mm 0; }
.cover .src { font-size: 10.5pt; color: #6b7772; margin-top: 14mm; }
h1 { font-size: 20pt; color: #0b5d3b; margin: 0 0 4mm; padding-bottom: 2mm; border-bottom: 1mm solid #c9a227; }
h2 { font-size: 15pt; color: #0b5d3b; margin: 9mm 0 3mm; page-break-after: avoid; }
h3 { font-size: 12.5pt; color: #17201c; margin: 6mm 0 1.5mm; page-break-after: avoid;
     border-right: 1.2mm solid #c9a227; padding-right: 3mm; }
p { margin: 0 0 3mm; }
p.lead { background: #f4f1e6; border: 0.3mm solid #e2d9bd; padding: 3mm 4mm; border-radius: 2mm; font-size: 11.5pt; }
.it { display: flex; gap: 3mm; margin: 0 0 2.6mm; page-break-inside: avoid; }
.it .n { flex: 0 0 8mm; height: 8mm; line-height: 8mm; text-align: center;
        background: #0b5d3b; color: #fff; border-radius: 50%; font-size: 10.5pt; font-weight: bold; }
.it .tx { flex: 1 1 auto; }
.it .tx b { color: #0b5d3b; }
ul { margin: 0 0 2.5mm; padding-right: 6mm; }
li { margin: 0 0 1.2mm; page-break-inside: avoid; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 10.5pt; background: #f0efe8;
       padding: 0 1mm; border-radius: 1mm; direction: ltr; unicode-bidi: embed; }
hr { border: none; border-top: 0.3mm solid #d8d2c2; margin: 6mm 0; }
.meta { color: #6b7772; font-size: 10pt; }
.keep { page-break-inside: avoid; break-inside: avoid; }
"""


def inline(text):
    """يهرب HTML وبعدين يطبق **bold** و `code`."""
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    return text


def md_to_html(md):
    out = []
    list_open = False
    para = []

    def flush_para():
        if para:
            out.append("<p>%s</p>" % inline(" ".join(para)))
            del para[:]

    def close_list():
        nonlocal list_open
        if list_open:
            out.append("</ul>")
            list_open = False

    for raw in md.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped:
            flush_para()
            close_list()
            continue
        if stripped.startswith("### "):
            flush_para(); close_list()
            out.append("<h3>%s</h3>" % inline(stripped[4:]))
        elif stripped.startswith("## "):
            flush_para(); close_list()
            out.append("<h2>%s</h2>" % inline(stripped[3:]))
        elif stripped.startswith("# "):
            flush_para(); close_list()
            out.append("<h1>%s</h1>" % inline(stripped[2:]))
        elif stripped == "---":
            flush_para(); close_list()
            out.append("<hr>")
        elif re.match(r"^\d+\.\s+", stripped):
            flush_para(); close_list()
            num, body = re.match(r"^(\d+)\.\s+(.*)$", stripped).groups()
            out.append('<div class="it"><span class="n">%s</span><div class="tx">%s</div></div>'
                       % (num, inline(body)))
        elif stripped.startswith("- ") or stripped.startswith("* "):
            flush_para()
            if not list_open:
                out.append("<ul>")
                list_open = True
            out.append("<li>%s</li>" % inline(stripped[2:]))
        else:
            if stripped.startswith("**") and stripped.endswith("**"):
                flush_para(); close_list()
                out.append('<p class="lead">%s</p>' % inline(stripped))
            else:
                para.append(stripped)
    flush_para(); close_list()
    return wrap_headings(out)


def wrap_headings(blocks):
    res = []
    i = 0
    while i < len(blocks):
        b = blocks[i]
        if (b.startswith("<h2>") or b.startswith("<h3>")) and i + 1 < len(blocks):
            nxt = blocks[i + 1]
            if nxt.startswith('<div class="it">') or nxt.startswith("<ul>"):
                res.append('<div class="keep">%s%s</div>' % (b, nxt))
                i += 2
                continue
        res.append(b)
        i += 1
    return "\n".join(res)


def count_repo_items():
    """عدد البنود المرقّمة في الريبو كله — من كل ملفات البوابة على القرص،
    مش من SOURCES (عشان لو جزء سقط من البناء، الفرق يبان)."""
    files = sorted(
        f for f in os.listdir(LIB)
        if f.startswith("checklist") and f.endswith(".md") and f != "checklist-history.md"
    )
    if os.path.exists(os.path.join(LIB, "errors.md")):
        files.append("errors.md")
    total = 0
    for f in files:
        with open(os.path.join(LIB, f), encoding="utf-8") as fh:
            for line in fh:
                if re.match(r"^\s*\d{1,3}\.\s+\S", line):
                    total += 1
    return total


def count_html_items(html):
    """عدد البنود اللي دخلت الـHTML اللي هيتطبع فعلًا."""
    return html.count('<div class="it">')


def build_html():
    parts = []
    parts.append('<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">')
    parts.append("<title>مكتبة زاد في دقيقة</title><style>%s</style></head><body>" % CSS)
    parts.append('<div class="cover">')
    parts.append("<h1>مكتبة زاد في دقيقة</h1>")
    parts.append('<div class="rule"></div>')
    parts.append("<p>بوابة الشيك ليست الإلزامية وسجل الأخطاء</p>")
    parts.append("<p>بند واحد فاشل = الفيديو مايطلعش</p>")
    parts.append('<p class="src">اتولد آليًا من library/checklist.md + أجزاء البوابة checklist-0N-*.md + library/errors.md<br>'
                 "بسكربت scripts/build-library-pdf.py</p>")
    parts.append("</div>")
    for name in SOURCES:
        path = os.path.join(LIB, name)
        if not os.path.exists(path):
            sys.exit("مش لاقي الملف: %s" % path)
        with open(path, encoding="utf-8") as fh:
            md = fh.read()
        parts.append(md_to_html(md))
        if name != SOURCES[-1]:
            parts.append('<hr style="page-break-after: always; border: none;">')
    parts.append("</body></html>")
    html = "\n".join(parts)
    # بوابة: البنود اللي في المصدر لازم تساوي اللي دخلت الـPDF — وإلا الـrun يقع
    repo_n = count_repo_items()
    pdf_n = count_html_items(html)
    line = "بنود في الريبو: %d · بنود في الـPDF: %d · الفرق: %d" % (repo_n, pdf_n, repo_n - pdf_n)
    print(line)
    # يظهر كـ annotation في GitHub Actions — دليل مقروء من غير فتح اللوج
    print("::notice title=عدد بنود البوابة::%s" % line)
    if repo_n != pdf_n:
        sys.exit("فشل: عدد البنود في الـPDF (%d) مش مطابق للريبو (%d) — الـPDF ناقص بنود." % (pdf_n, repo_n))
    return html


def find_chrome():
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        path = shutil.which(name)
        if path:
            return path
    return None


def render(html_path, pdf_path):
    chrome = find_chrome()
    if chrome:
        tmp_profile = tempfile.mkdtemp(prefix="libpdf-")
        cmd = [
            chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
            "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
            "--virtual-time-budget=4000",
            "--user-data-dir=%s" % tmp_profile,
            "--print-to-pdf=%s" % pdf_path,
            "file://%s" % html_path,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 1000:
            return "chrome"
        sys.stderr.write(res.stderr[-2000:] + "\n")
    wk = shutil.which("wkhtmltopdf")
    if wk:
        subprocess.run([wk, "-q", "--enable-local-file-access", html_path, pdf_path], check=True)
        return "wkhtmltopdf"
    sys.exit("مفيش متصفح كروم ولا wkhtmltopdf. نزّل واحد منهم وأعد المحاولة.")


def main():
    html_text = build_html()
    html_path = os.path.join(tempfile.mkdtemp(prefix="libhtml-"), "library.html")
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(html_text)
    engine = render(html_path, OUT_PDF)
    size = os.path.getsize(OUT_PDF)
    print("اتولد: %s (%d بايت) بالمحرك %s" % (OUT_PDF, size, engine))


if __name__ == "__main__":
    main()
