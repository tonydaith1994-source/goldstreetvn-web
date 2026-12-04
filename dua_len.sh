#!/usr/bin/env bash
# Đưa web GoldStreetVN lên Cloudflare — bản chạy TRÊN ĐÁM MÂY (Linux).
# Mã Cloudflare lấy từ biến môi trường CLOUDFLARE_API_TOKEN (cất trong môi trường đám mây Claude, KHÔNG ghi vào kho).
set -euo pipefail
cd "$(dirname "$0")"
if [ -z "${CLOUDFLARE_API_TOKEN:-}" ]; then echo "LOI: thieu CLOUDFLARE_API_TOKEN trong moi truong dam may"; exit 2; fi
python3 -c "import PIL" 2>/dev/null || pip install -q pillow
python3 tao_web.py
export CLOUDFLARE_ACCOUNT_ID="bcb6e5e141cd2e9d1c5b95775010f29c"
(cd _len && npx -y wrangler@4.171.0 deploy)
sleep 5
echo "KIEM: $(curl -s -o /dev/null -w '%{http_code}' "https://www.goldstreetvn.com/?v=$RANDOM")"
