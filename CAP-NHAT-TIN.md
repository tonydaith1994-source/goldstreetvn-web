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
   - Tin nhanh — BẮT BUỘC MỖI LẦN, ĐỌC ĐẦU TIÊN (anh Bảo Đại 6/12/2026 "sao không đăng tin gì mới": cuối tuần CafeF/Kitco im, máy bỏ sót kênh này dù có tin lớn Iran/Houthi/Qatar): đọc bằng curl, KHÔNG dùng WebFetch:
     `curl -s -A 'Mozilla/5.0' https://t.me/s/tintucvnws | python3 -c "import sys,re,html;s=sys.stdin.read();[print(t,'|',re.sub('<[^>]+>','',html.unescape(x))[:300]) for t,x in re.findall(r'datetime=\"([^\"]+)\".*?tgme_widget_message_text[^>]*>(.*?)</div>',s,re.S)]"` (giờ UTC, +7 ra giờ VN; cần cũ hơn ⇒ thêm `?before=<id>`). Mọi tin tài chính / địa chính trị / năng lượng sau lần cập nhật trước ⇒ thành tin nhanh (viết lại, không nhắc tên kênh). Curl lỗi ⇒ ghi `TG LOI` vào nhật ký.
   Cùng một tin nhiều nguồn ⇒ gộp thành 1 tin, số liệu lấy từ nguồn gốc (Fed, BLS, số chính thức) hoặc trùng ở ≥ 2 nguồn; số chỉ có ở 1 nguồn ⇒ ghi "theo báo cáo" và không đưa lên tiêu đề.
   KHÔNG chép câu, KHÔNG lấy ảnh của bất kỳ báo nào (bản quyền).
   NGUỒN = BÁO / CƠ QUAN MÌNH THẬT SỰ TỔNG HỢP TỪ (anh Bảo Đại 5/12/2026: "GoldStreetVN tổng hợp theo báo nào thì viết theo báo đó"): bài đứng tên "GoldStreetVN tổng hợp", cuối bài ghi đúng tên báo đã đọc và/hoặc nơi phát tin gốc (Reuters, Bloomberg, CNBC, AP, WSJ, FT, Kitco, FXStreet, CafeF, Vietstock, VnExpress, Fed, BLS, BEA, ECB, OECD, IMF, Hội đồng Vàng Thế giới, CME FedWatch, thông cáo công ty…). CHỈ CẤM 3 trang tổng hợp lại: Investing, VNWallStreet, tintucvnws / Telegram — tin đọc từ các trang này thì mở bài gốc mà họ trích ("theo Reuters", "dữ liệu Bộ Lao động Mỹ"…) và ghi tên nguồn gốc đó. `nguon` KHÔNG BAO GIỜ để trống (không tìm ra báo nào đăng ⇒ không viết bài, chỉ đưa tin nhanh). Trong chữ của tin nhanh / bài cũng không được nhắc Investing, VNWallStreet, Telegram, "Wall Street" (thị trường Mỹ thì viết "Phố Wall"). Mã web TỰ CHẶN: `tao_web.py` dừng (báo LOI NGUON, không đưa lên) nếu chữ trong `tin.json` nhắc các tên cấm hoặc bài có `nguon` trống ⇒ viết lại câu đó chỉ ghi nguồn gốc / thêm nguồn, rồi chạy lại.
   Chỉ lấy tin TỪ lần cập nhật trước (xem giờ tin mới nhất trong `tin.json`).
2. Thêm vào `tin_nhanh` 5–15 tin ngắn (1–2 câu, giờ VN `HH:MM`, `ngay` ISO, `nong: true` cho tin giá vàng/USD biến động mạnh hoặc tin Fed/NFP/CPI).
   Chủ đề ưu tiên: vàng, bạc, DXY/USD, Fed, số liệu Mỹ, ngân hàng trung ương, dầu, chứng khoán Mỹ ảnh hưởng vàng.
3. BÀI DÀI CHỈ CHO TIN THẬT LỚN (anh Bảo Đại 4/12: tránh Google coi là nội dung hàng loạt): Fed / lãi suất, NFP, CPI, PCE, GDP Mỹ, vàng hoặc USD biến động mạnh, ngân hàng trung ương lớn, địa chính trị tác động thẳng tới vàng.
   Mỗi lần chạy TỐI ĐA 1 bài (2 bài chỉ khi có 2 tin cực lớn khác nhau); cả ngày TỐI ĐA 6 bài — đếm trước: `python3 -c "import json,datetime,zoneinfo;d=json.load(open('tin.json'));n=datetime.datetime.now(zoneinfo.ZoneInfo('Asia/Ho_Chi_Minh')).date().isoformat();print(sum(b['ngay']==n for b in d['bai']))"` ≥ 6 ⇒ hôm nay chỉ thêm tin nhanh. Không có tin lớn ⇒ không viết bài, chỉ tin nhanh.
   CUỐI TUẦN VẪN LÀM ĐỦ (anh Bảo Đại 6/12/2026 "ghi vào luật cuối tuần vẫn làm"): thứ Bảy, Chủ nhật chạy đủ 9 lần/ngày như ngày thường, mỗi lần vẫn đọc kênh tin nhanh + báo và đăng mọi tin mới; "cuối tuần" KHÔNG BAO GIỜ là lý do bỏ tin. Mỗi ngày VẪN có 1 bài (lần chạy đầu tiên trong ngày còn thiếu bài): thứ Bảy = "Tổng kết tuần vàng" (giá đóng cửa tuần chỉ lấy số có trong nguồn, vì sao lên/xuống, tin lớn trong tuần); Chủ nhật = "Lịch kinh tế và điều cần theo dõi tuần tới" (sự kiện tuần sau, vì sao quan trọng với vàng/USD) — hoặc bài địa chính trị nếu có tin lớn (Trung Đông, eo Hormuz, dầu). Vẫn đủ luật nguồn / ảnh / không đoán giá.
   Không viết 2 bài cùng một chủ đề trong ngày (cập nhật bằng tin nhanh). Mỗi bài phải có phần riêng "Vì sao quan trọng với vàng / USD" + "Cần theo dõi gì tiếp" để có giá trị riêng, không chỉ kể lại tin.
   Viết bài vào `bai` (slug không dấu, gạch ngang, có ngày; 4–6 đoạn; giải thích "vì sao quan trọng với vàng/USD"; `nguon` = danh sách báo / nguồn gốc (không được trống) `[{"ten": "Reuters", "url": "<link bài gốc nếu có>"}]` theo mục 1 — web hiện cuối bài "GoldStreetVN tổng hợp · Theo …"; thân bài cũng chỉ được nhắc nguồn gốc, CẤM nhắc Investing / VNWallStreet / Telegram). Gắn `"tin": "<slug>"` vào tin nhanh tương ứng.
   LUẬT ẢNH (anh Bảo Đại 5/12/2026: "khi lấy hình ảnh phải liên quan tới nội dung"): ảnh mọi tin / bài phải ĐÚNG CHỦ ĐỀ CHÍNH (chủ ngữ đầu tin): cổ phiếu ⇒ bảng điện / biểu đồ nến (không lấy ảnh toà nhà Phố Wall), bạc ⇒ bạc thỏi, quân sự / Hormuz ⇒ chiến hạm, AI / Nvidia / OpenAI ⇒ máy chủ, BOJ ⇒ Tokyo… Web tự chọn theo `tag` trong `anh_tin/kho.json` (chủ đề ở 45 ký tự đầu nặng ×3, hoà điểm ⇒ chủ đề nhắc trước thắng). Lúc dựng, `tao_web.py` in "ANH CHUA KHOP NOI DUNG" ⇒ thêm `tag` đúng cho ảnh hợp nhất trong `kho.json` (chữ thường có dấu), chưa có ảnh hợp thì thêm ảnh Unsplash/Pexels miễn phí đúng chủ đề.
   DÒNG TELEGRAM (anh Bảo Đại 6/12/2026: robot đăng kênh @BDtradingacademy1994 lúc 11h + 15h, `tele/tele_dang.py`): mỗi bài mới thêm `"tele": "<1–2 câu, ≤ 220 ký tự: tin này làm vàng / USD lên hay xuống và vì sao>"` — chỉ dùng điều có trong nguồn, dạng "có thể hỗ trợ / gây áp lực lên vàng", không khuyên mua bán, không đoán giá. Robot tự lấy bài mới nhất chưa đăng; không có bài thì đăng "Điểm tin nhanh" từ `tin_nhanh`. Đừng sửa `tele/da_dang.json`.
   ẢNH BÀI: mỗi bài mới thêm `"anh": "<tên tệp>.webp"` — chọn tệp hợp chủ đề nhất trong `anh_tin/kho.json` (xem `mo_ta` + `tag`), tránh trùng ảnh bài ngay trước. TUYỆT ĐỐI không tải ảnh từ báo / trang tin nào (Reuters, Getty, AP, Investing…). Quên `anh` thì web tự chọn theo từ khoá. Kho ảnh chỉ thêm ảnh miễn phí dùng thương mại (Unsplash/Pexels hoặc CC0 / Public Domain qua Openverse) và ghi vào `kho.json` (`tep`, `mo_ta`, `tag` chữ thường có dấu, `nguon`, `giay_phep`); tag tránh từ dễ khớp nhầm (đường, ý, anh, điện, luật…). Giao diện màu THAN CHÌ + VÀNG KIM (nền #131417, vàng #e7b24a; anh chốt 5/12/2026 tối) — không đổi màu.
   Hộp "Tin mới nhận" và "Phổ biến nhất" (lượt đọc thật, Worker `_len/worker.js` + KV `XEM`) ở cột phải là TỰ ĐỘNG — không cần làm gì.
4. Lần chạy 6h: thay `lich` bằng lịch kinh tế của ngày (giờ VN, trước đó / dự báo; `sao` 1–3). Các lần sau: điền `thuc_te` cho mục đã công bố. Không có tin mới đáng kể ⇒ không đưa lên, chỉ ghi nhật ký.
5. Giữ gọn: `tin_nhanh` tối đa 80 tin mới nhất. Bài cũ GIỮ NGUYÊN (để Google lập chỉ mục), không xoá.
6. Ghi 1 dòng vào `nhat_ky.txt` (giờ VN · số tin nhanh · số bài · `TG <số tin đọc được từ kênh tin nhanh>`), rồi đám mây: `bash dua_len.sh "Tin <giờ VN>"` (dựng `_len`, commit, đẩy `main`, chờ 2 phút) → phải in `KIEM: 200`.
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
