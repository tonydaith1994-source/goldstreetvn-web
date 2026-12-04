# Đưa web VNGoldstreet (goldstreetvn.com) lên Cloudflare bằng mã riêng anh Bảo Đại tạo (chỉ quyền sửa Workers).
# Mã nằm trong ma_cloudflare.txt cạnh file này (anh tự dán, KHÔNG nằm trong _len nên không bị đưa lên web).
$ErrorActionPreference = "Stop"
$ma = Join-Path $PSScriptRoot "ma_cloudflare.txt"
# Không có mã ⇒ dùng đăng nhập wrangler đã lưu (anh bấm Allow 1 lần ngày 4/12/2026, KHÔNG logout).
$t = ""; if (Test-Path $ma) { $t = "$(Get-Content $ma -Raw)".Trim() }
if ($t.Length -ge 20) { $env:CLOUDFLARE_API_TOKEN = $t }
$env:CLOUDFLARE_ACCOUNT_ID = "bcb6e5e141cd2e9d1c5b95775010f29c"
python (Join-Path $PSScriptRoot "tao_web.py")
if ($LASTEXITCODE -ne 0) { throw "tao_web.py lỗi" }
Push-Location "E:\CLAUDE-DATA\du_an\bd-web-tin-tuc\_len"
try { npx wrangler deploy; if ($LASTEXITCODE -ne 0) { throw "deploy lỗi" } } finally { Pop-Location; Remove-Item Env:CLOUDFLARE_API_TOKEN -ErrorAction SilentlyContinue }
$r = Invoke-WebRequest "https://www.goldstreetvn.com/?v=$(Get-Random)" -UseBasicParsing
"KIEM: $($r.StatusCode)"


