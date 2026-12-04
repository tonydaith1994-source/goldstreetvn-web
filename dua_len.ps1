# Đưa web GoldStreetVN (goldstreetvn.com) lên từ MÁY CỤC BỘ.
# Cách đưa lên (từ 4/12/2026): dựng _len rồi đẩy lên kho GitHub riêng tư tonydaith1994-source/goldstreetvn-web (nhánh main);
# Cloudflare Workers Builds tự triển khai từ kho. Đăng nhập GitHub đã lưu trên máy (KHÔNG đăng xuất).
$ErrorActionPreference = "Stop"
$git = "C:\Program Files\Git\cmd\git.exe"
Set-Location $PSScriptRoot
& $git pull -q --rebase origin main
python (Join-Path $PSScriptRoot "tao_web.py")
if ($LASTEXITCODE -ne 0) { throw "tao_web.py lỗi" }
& $git add -A
& $git diff --cached --quiet
if ($LASTEXITCODE -ne 0) { & $git commit -q -m "Sua tu may cuc bo $(Get-Date -Format 'dd/MM HH:mm')"; & $git push -q origin main; if ($LASTEXITCODE -ne 0) { throw "đẩy lên GitHub lỗi" } }
"Chờ Cloudflare dựng web (~2 phút)..."; Start-Sleep 120
$r = Invoke-WebRequest "https://www.goldstreetvn.com/?v=$(Get-Random)" -UseBasicParsing
"KIEM: $($r.StatusCode)"
