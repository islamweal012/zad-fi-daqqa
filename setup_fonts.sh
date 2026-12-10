#!/usr/bin/env bash
# ينسخ خطوط الريبو لمكان خطوط النظام (لو مش عايز السكربتات تقرأ من fonts/).
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
DEST=/usr/share/fonts/truetype/noto
sudo mkdir -p "$DEST"
sudo cp "$DIR"/fonts/*.ttf "$DEST"/
sudo fc-cache -f >/dev/null
echo "تم نسخ الخطوط إلى $DEST"
