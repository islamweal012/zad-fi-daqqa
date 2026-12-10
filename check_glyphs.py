# -*- coding: utf-8 -*-
"""فحص تغطية الخطوط لكل نص بيتحرق على الشاشة، قبل أي رندر.

بيقرا نفس المصادر اللي build_name.py بيرسم منها (العنوان، الـ26 سطر كابشن،
اسم الشيخ، كارت النهاية)، ويتأكد إن كل حرف موجود في cmap الخط. أي حرف ناقص
بيطلع FAIL وبيرجع بكود 1، عشان الرندر ما يطلعش بمربعات فاضية.
"""
import importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("b", os.path.join(HERE, "build_name.py"))
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)

STATIC = [
    ("title",    b.TITLE, b.KUFI),
    ("name",     b.NAME, b.KUFI),
    ("cta",      "تابعنا ليصلك ذكر كل يوم", b.KUFI),
    ("brand",    "زاد في دقيقة", b.KUFI),
    ("question", "إيه أكتر حاجة بتقرّبك من ربنا في رجب؟", b.KUFI),
    ("pill",     "متابعة تمت المتابعة", b.KUFI),
]

def check(label, text, fontpath):
    miss = [c for c in text if c != " " and ord(c) not in b._cmap(fontpath)]
    if miss:
        print("FAIL  %-8s %r  ->  %s" % (label, text, [hex(ord(c)) for c in miss]))
        return False
    print("OK    %-8s %s" % (label, text))
    return True

ok = True
for label, text, fontpath in STATIC:
    ok &= check(label, text, fontpath)
for n, (s, e, text, kw, is_quran) in enumerate(b.CARDS, 1):
    ok &= check("line%d" % n, text, b.NASKH if is_quran else b.KUFI)

print()
print("كل السطور سليمة" if ok else "فيه سطور فيها حروف ناقصة - متعملش رندر")
sys.exit(0 if ok else 1)
