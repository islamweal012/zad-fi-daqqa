#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ملف إشارة (pointer) — البناء الحقيقي في CCI/studio/build.py، والملف ده مش بيبني حاجة.
"""studio/build.py — إشارة (pointer) للباني الموحّد في CCI.

الباني الموحّد اتنقل من zad إلى CCI (قرار اسلام ٢٥ ديسمبر ٢٠٢٦) وبقى في
CCI/studio/build.py جنب Library/ و qa/. الملف ده مش بيبني حاجة — بيوجّه بس.

بيرجع كود ٧٨ (EX_CONFIG) عن قصد: لو أي سكربت أو cron نادى الملف ده وهو متوقع
فيديو، لازم يبان إنه فشل — مش نجاح كاذب بمخرج فاضي.

الريبو: https://github.com/islamweal012/Content-Creation-Infrastructure
"""

EX_CONFIG = 78  # sysexits.h — خطأ في الإعداد: الطلب اتحوّل لمكان تاني

POINTER = "studio/build.py في CCI"
REPO = "https://github.com/islamweal012/Content-Creation-Infrastructure"
MESSAGE = (
    "الباني الموحّد اتنقل: CCI/studio/build.py — قرار اسلام ٢٥ ديسمبر ٢٠٢٦\n"
    f"الريبو: {REPO}\n"
    "الملف ده إشارة بس ومش بيبني حاجة — الكود 78 معناه: اتنقل، مش نجاح."
)


def main(argv=None):
    """يطبع الإشارة ويرجع ٧٨ — فشل واضح بدل نجاح كاذب."""
    print(MESSAGE, file=__import__("sys").stderr)
    return EX_CONFIG


if __name__ == "__main__":
    import sys

    sys.exit(main(sys.argv[1:]))
