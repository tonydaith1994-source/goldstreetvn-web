#!/usr/bin/env bash
# Đưa web GoldStreetVN lên — bản chạy TRÊN ĐÁM MÂY (Linux).
# Cách đưa lên: dựng _len rồi đẩy lên kho GitHub (nhánh main); Cloudflare Workers Builds tự triển khai từ kho
# (thư mục gốc /_len, lệnh `npx wrangler deploy`). KHÔNG cần mã Cloudflare nào.
# Dùng: bash dua_len.sh "<lời commit>"
set -euo pipefail
cd "$(dirname "$0")"
python3 -c "import PIL" 2>/dev/null || pip install -q pillow
python3 tao_web.py
git add -A tin.json nhat_ky.txt _len anh_tin 2>/dev/null || git add -A
if git diff --cached --quiet; then echo "Khong co gi moi de dua len"; else
  git commit -q -m "${1:-Cap nhat tin $(TZ=Asia/Ho_Chi_Minh date '+%d/%m %H:%M')}"
  git push -q origin HEAD:main || { git pull -q --rebase origin main && git push -q origin HEAD:main; }
fi
echo "Cho Cloudflare dung web (~2 phut)..."; sleep 120
echo "KIEM: $(curl -s -o /dev/null -w '%{http_code}' "https://www.goldstreetvn.com/?v=$RANDOM")"
