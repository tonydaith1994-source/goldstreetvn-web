# Cập nhật tin GoldStreetVN (goldstreetvn.com) — 2 GIỜ MỘT LẦN 6h–22h giờ VN, CHẠY TRÊN ĐÁM MÂY

Chạy ở đâu: lịch đám mây Claude "Cập nhật tin GoldStreetVN" (claude.ai/code/routines), máy anh Bảo Đại tắt vẫn chạy.
Mã nguồn: kho GitHub RIÊNG TƯ `tonydaith1994-source/goldstreetvn-web` (nhánh `main`). Máy cục bộ: `E:\CLAUDE-DATA\du_an\bd-web-tin-tuc\` là bản sao của kho.
Dữ liệu web = `tin.json`; dựng + đẩy lên kho = `dua_len.sh` (đám mây) / `dua_len.ps1` (máy cục bộ).
Đưa lên web: Cloudflare Workers Builds nối với kho (thư mục `/_len`, `npx wrangler deploy`) — đẩy lên nhánh `main` là web tự cập nhật sau ~1–2 phút. KHÔNG cần mã Cloudflare.

## Các bước (mỗi lần chạy)
0. Giờ VN: `TZ=Asia/Ho_Chi_Minh date '+%Y-%m-%d %H:%M'` (máy đám mây chạy giờ UTC). `git pull` cho chắc bản mới nhất.
1. Đọc NHIỀU NGUỒN BÁO như Investing (anh Bảo Đại 5/12/2026 "tự lấy tin tức từ các nguồn báo khác nhau giống investing"), mỗi lần đọc ≥ 3 nguồn (WebFetch / curl; nguồn nào chặn hoặc lỗi thì bỏ qua, dùng nguồn khác):
   - Investing tiếng Việt: `https://vn.investing.com/news/commodities-news` · `https://vn.investing.com/news/economy-news` · `https://vn.investing.com/news/forex-news`
   - CafeF tài chính quốc tế: `https://cafef.vn/tai-chinh-quoc-te.chn` · Vietstock hàng hoá / vàng: `https://vietstock.vn/hang-hoa.htm`
   - Quốc tế: `https://www.kitco.com/news/` · `https://www.fxstreet.com/news` · thông cáo Fed `https://www.federalreserve.gov/newsevents/pressreleases.htm` · BLS `https://www.bls.gov/bls/newsrels.htm`
   - Tin nhanh: `https://t.me/s/tintucvnws` (+ `?before=<id>` nếu cần tin cũ hơn trong ngày).
   Cùng một tin nhiều nguồn ⇒ gộp thành 1 tin, số liệu lấy từ nguồn gốc (Fed, BLS, số chính thức) hoặc trùng ở ≥ 2 nguồn; số chỉ có ở 1 nguồn ⇒ ghi "theo báo cáo" và không đưa lên tiêu đề.
   KHÔNG chép câu, KHÔNG lấy ảnh của bất kỳ báo nào (bản quyền).
   NGUỒN = NƠI PHÁT RA TIN GỐC, như Investing làm (anh Bảo Đại 5/12/2026: ghi Investing / VNWallStreet thì người đọc biết mình chép của 2 web đó): bài đứng tên "GoldStreetVN tổng hợp", chỉ ghi hãng tin / cơ quan gốc mà các trang kia trích (Reuters, Bloomberg, CNBC, AP, WSJ, FT, Kitco, Fed, BLS, BEA, ECB, OECD, IMF, Hội đồng Vàng Thế giới, CME FedWatch, thông cáo công ty…). Tìm tên gốc trong chính bài đọc được ("theo Reuters", "dữ liệu Bộ Lao động Mỹ"…). CẤM ghi Investing, VNWallStreet, tintucvnws / Telegram, CafeF, Vietstock (trang tổng hợp lại) — mã web cũng tự lọc bỏ các tên này. Không rõ nguồn gốc ⇒ `nguon` = [] (web chỉ hiện "GoldStreetVN tổng hợp").
   Chỉ lấy tin TỪ lần cập nhật trước (xem giờ tin mới nhất trong `tin.json`).
2. Thêm vào `tin_nhanh` 5–15 tin ngắn (1–2 câu, giờ VN `HH:MM`, `ngay` ISO, `nong: true` cho tin giá vàng/USD biến động mạnh hoặc tin Fed/NFP/CPI).
   Chủ đề ưu tiên: vàng, bạc, DXY/USD, Fed, số liệu Mỹ, ngân hàng trung ương, dầu, chứng khoán Mỹ ảnh hưởng vàng.
3. BÀI DÀI CHỈ CHO TIN THẬT LỚN (anh Bảo Đại 4/12: tránh Google coi là nội dung hàng loạt): Fed / lãi suất, NFP, CPI, PCE, GDP Mỹ, vàng hoặc USD biến động mạnh, ngân hàng trung ương lớn, địa chính trị tác động thẳng tới vàng.
   Mỗi lần chạy TỐI ĐA 1 bài (2 bài chỉ khi có 2 tin cực lớn khác nhau); cả ngày TỐI ĐA 6 bài — đếm trước: `python3 -c "import json,datetime,zoneinfo;d=json.load(open('tin.json'));n=datetime.datetime.now(zoneinfo.ZoneInfo('Asia/Ho_Chi_Minh')).date().isoformat();print(sum(b['ngay']==n for b in d['bai']))"` ≥ 6 ⇒ hôm nay chỉ thêm tin nhanh. Không có tin lớn ⇒ không viết bài, chỉ tin nhanh.
   Không viết 2 bài cùng một chủ đề trong ngày (cập nhật bằng tin nhanh). Mỗi bài phải có phần riêng "Vì sao quan trọng với vàng / USD" + "Cần theo dõi gì tiếp" để có giá trị riêng, không chỉ kể lại tin.
   Viết bài vào `bai` (slug không dấu, gạch ngang, có ngày; 4–6 đoạn; giải thích "vì sao quan trọng với vàng/USD"; `nguon` = danh sách nguồn GỐC `[{"ten": "Reuters", "url": "<link bài gốc nếu có>"}]` theo mục 1 — web hiện cuối bài "GoldStreetVN tổng hợp · Theo …"; thân bài cũng chỉ được nhắc nguồn gốc, CẤM nhắc Investing / VNWallStreet / CafeF / Vietstock / Telegram). Gắn `"tin": "<slug>"` vào tin nhanh tương ứng.
4. Lần chạy 6h: thay `lich` bằng lịch kinh tế của ngày (giờ VN, trước đó / dự báo; `sao` 1–3). Các lần sau: điền `thuc_te` cho mục đã công bố. Không có tin mới đáng kể ⇒ không đưa lên, chỉ ghi nhật ký.
5. Giữ gọn: `tin_nhanh` tối đa 80 tin mới nhất. Bài cũ GIỮ NGUYÊN (để Google lập chỉ mục), không xoá.
6. Ghi 1 dòng vào `nhat_ky.txt` (giờ VN · số tin nhanh · số bài), rồi đám mây: `bash dua_len.sh "Tin <giờ VN>"` (dựng `_len`, commit, đẩy `main`, chờ 2 phút) → phải in `KIEM: 200`.
   (Máy cục bộ: `powershell -ExecutionPolicy Bypass -File dua_len.ps1`.)
7. `curl -s https://www.goldstreetvn.com/ | grep` một tiêu đề tin mới ⇒ phải thấy (chưa thấy thì chờ thêm 1 phút, kiểm lại 1 lần).

## Sửa trên máy cục bộ (bài kiến thức mới, sửa giao diện, sửa mã…)
- TRƯỚC khi sửa: `git pull` trong `E:\CLAUDE-DATA\du_an\bd-web-tin-tuc` (lấy tin đám mây vừa viết, tránh ghi đè).
- SAU khi sửa: `git add -A && git commit -m "…" && git push` NGAY, rồi mới (nếu cần) đưa lên web. Không đẩy ⇒ lần chạy đám mây sau sẽ dựng lại web từ bản cũ trên kho, mất phần sửa.
- Git: `C:\Program Files\Git\cmd\git.exe`; đăng nhập GitHub đã lưu trên máy (anh dặn 4/12: đăng nhập 1 lần, KHÔNG đăng xuất).

## Luật cứng
- VIẾT LẠI bằng lời mình, KHÔNG chép nguyên câu của kênh khác; chỉ dùng số liệu có trong nguồn, không bịa số, không đoán giá.
- Không khuyên mua/bán, không "chắc chắn tăng/giảm", không xưng tư vấn tài chính. Nhận định chỉ dạng "cần theo dõi".
- KHÔNG đổi giao diện (bố cục Investing màu tối anh đã duyệt). Không đụng `_len/hoan-phi/`, số hoàn phí, `_len/google2258ac6070f797d9.html`.
- Không đụng backcomdasan.com / backcomautomatic.com. Không nhập mật khẩu ở đâu cả. Không chạy wrangler login/logout.
- Tin chỉ là quảng cáo / kêu gọi nạp tiền / tin không liên quan tài chính ⇒ bỏ.
- Nguồn lỗi / đưa lên lỗi ⇒ không thử mò, ghi lý do vào `nhat_ky.txt`, vẫn commit + push nhật ký, kết thúc bằng 1 câu tiếng Việt báo lỗi gì.
