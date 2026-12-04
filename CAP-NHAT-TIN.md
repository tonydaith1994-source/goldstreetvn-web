# Cập nhật tin GoldStreetVN (goldstreetvn.com) — việc máy tự làm 2 GIỜ MỘT LẦN 6h–22h

Thư mục: `E:\CLAUDE-DATA\du_an\bd-web-tin-tuc\`. Dữ liệu web = `tin.json`; dựng + đưa lên = `dua_len.ps1`.

## Các bước
1. Đọc nguồn (bản web, không cần đăng nhập): `https://t.me/s/tintucvnws` (+ `?before=<id>` nếu cần tin cũ hơn trong ngày).
   Chỉ lấy tin TỪ lần cập nhật trước (xem giờ tin mới nhất trong `tin.json`).
2. Thêm vào `tin_nhanh` 5–15 tin ngắn (1–2 câu, giờ VN `HH:MM`, `ngay` ISO, `nong: true` cho tin giá vàng/USD biến động mạnh hoặc tin Fed/NFP/CPI).
   Chủ đề ưu tiên: vàng, bạc, DXY/USD, Fed, số liệu Mỹ, ngân hàng trung ương, dầu, chứng khoán Mỹ ảnh hưởng vàng.
3. Viết 2–3 bài mới vào `bai` cho các tin lớn nhất (slug không dấu, gạch ngang, có ngày; 4–6 đoạn; giải thích "vì sao quan trọng với vàng/USD"; `nguon` ghi rõ nguồn gốc nếu tin có nêu, luôn kèm "VNwallstreet (t.me/tintucvnws)"). Gắn `"tin": "<slug>"` vào tin nhanh tương ứng.
4. Lần chạy 6h: thay `lich` bằng lịch kinh tế của ngày (giờ VN, trước đó / dự báo; `sao` 1–3). Các lần sau: điền `thuc_te` cho mục đã công bố. Không có tin mới đáng kể ⇒ không đưa lên, chỉ ghi nhật ký.
5. Giữ gọn: `tin_nhanh` tối đa 80 tin mới nhất. Bài cũ GIỮ NGUYÊN (để Google lập chỉ mục), không xoá.
6. Chạy `powershell -ExecutionPolicy Bypass -File "E:\CLAUDE-DATA\du_an\bd-web-tin-tuc\dua_len.ps1"` → phải in `KIEM: 200`.
7. Mở `https://goldstreetvn.com/` kiểm tin mới đã hiện.

## Luật cứng
- VIẾT LẠI bằng lời mình, KHÔNG chép nguyên câu của kênh khác; chỉ dùng số liệu có trong nguồn, không bịa số, không đoán giá.
- Không khuyên mua/bán, không "chắc chắn tăng/giảm", không xưng tư vấn tài chính. Nhận định chỉ dạng "cần theo dõi".
- Không đụng `_len/hoan-phi/` và số hoàn phí. Không nhập mật khẩu ở đâu cả.
- Tin chỉ là quảng cáo / kêu gọi nạp tiền / tin không liên quan tài chính ⇒ bỏ.
- Nguồn lỗi / không đọc được ⇒ không đưa lên, dừng, ghi lý do vào `nhat_ky.txt`.
- Mỗi lần chạy ghi 1 dòng vào `nhat_ky.txt`: giờ · số tin nhanh · số bài · kết quả KIEM.


