#!/usr/bin/env python3
"""حارس الـworkflows — قواعد اسلام الأمنية (قرار ٢١ ديسمبر).

بيرفض أي workflow فيه:
1. pull_request_target
2. طباعة أو كتابة أي secret في اللوجز أو الملفات
3. لو الـworkflow بيستخدم YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN:
   لازم يكون تشغيله workflow_dispatch أو schedule بس (ممنوع push/pull_request)
4. ولو بيستخدم الـYT_*: لازم permissions read-only (مفيش أي write)

بيخرج بـexit code غير صفري لو أي ملف فشل.
"""
import re
import sys
from pathlib import Path

WF_DIR = Path(".github/workflows")
YT_SECRETS = ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")
PRINT_TOKENS = ("echo", "printf", "print(", "cat ", "tee ", ">>", "> ", "set -x",
                "github_env", "github_output", "set-output", "save-state")


def block(text: str, key: str) -> str:
    """يرجع جسم بلوك YAML على المستوى الأعلى (on: / permissions:)."""
    lines = text.splitlines()
    out = []
    started = False
    for line in lines:
        if re.match(rf"^{key}\s*:", line):
            started = True
            out.append(line)
            continue
        if started:
            if line.strip() and not line.startswith((" ", "\t")):
                break
            out.append(line)
    return "\n".join(out)


def check(path: Path):
    problems = []
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    for i, line in enumerate(lines, 1):
        code = line.split("#", 1)[0]

        # 1) pull_request_target ممنوع منعًا باتًا
        if "pull_request_target" in code:
            problems.append(f"{path}:{i}: pull_request_target ممنوع")

        # 2) ممنوع طبع أو كتابة أي secret
        if "secrets." in code:
            low = code.lower()
            if any(tok in low for tok in PRINT_TOKENS):
                problems.append(f"{path}:{i}: طباعة/كتابة secret — {code.strip()[:90]}")

    # 3 و4) قواعد أي workflow بيستخدم توكنات يوتيوب
    if any(s in text for s in YT_SECRETS):
        on_block = block(text, "on")
        triggers = re.findall(r"^\s{0,4}([a-z_]+)\s*:", on_block, re.MULTILINE)
        triggers = [t for t in triggers if t != "on"]
        bad = [t for t in triggers if t not in ("workflow_dispatch", "schedule")]
        if bad:
            problems.append(f"{path}: بيستخدم YT_* ومشغّلاته مش dispatch/schedule بس — {bad}")
        perms = block(text, "permissions")
        if not perms.strip():
            problems.append(f"{path}: بيستخدم YT_* ومفيش permissions مكتوبة (read-only إلزامي)")
        elif "write" in perms:
            problems.append(f"{path}: بيستخدم YT_* وفيه صلاحية write — لازم read-only")
    return problems


def main() -> int:
    if not WF_DIR.is_dir():
        print(f"مفيش فولدر {WF_DIR}")
        return 1

    files = sorted(list(WF_DIR.glob("*.yml")) + list(WF_DIR.glob("*.yaml")))
    if not files:
        print("مفيش أي workflow في الريبو")
        return 0

    failures = 0
    for path in files:
        problems = check(path)
        if problems:
            failures += 1
            print(f"FAIL  {path}")
            for p in problems:
                print(f"      - {p}")
        else:
            print(f"PASS  {path}")

    print(f"\n{len(files)} workflow · {len(files) - failures} PASS · {failures} FAIL")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
