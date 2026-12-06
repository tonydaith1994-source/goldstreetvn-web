"""Robot Telegram: đăng 1 bài tin tức GoldStreetVN lên kênh @BDtradingacademy1994.

Chạy bởi GitHub Actions lúc 11:00 và 15:00 giờ VN (.github/workflows/telegram.yml).
- Chọn bài mới nhất trong tin.json (48 giờ gần đây) chưa đăng; không có bài mới
  ⇒ đăng "ĐIỂM TIN NHANH" gồm 3–4 tin nhanh mới nhất chưa đăng.
- Ảnh = thẻ tin TỰ LÀM (ảnh kho anh_tin miễn phí + tít + nhãn kênh), không lấy ảnh báo.
- Chữ: 🔥 TÍT IN HOA · 1–2 dòng tác động lên vàng (trường `tele` của bài, thiếu thì `mo_ta`)
  · link đọc đủ trên goldstreetvn.com · "GoldStreetVN tổng hợp · Theo <báo>".
- Mã bot lấy từ biến môi trường TELEGRAM_BOT_TOKEN (GitHub Secret do anh Bảo Đại tự cất).
Chạy thử không đăng: python tele/tele_dang.py --thu   (in chữ + lưu tele/_thu.jpg)
"""
import datetime as dt
import io
import json
import os
import sys
import urllib.request
import uuid
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parent.parent
TELE = GOC / "tele"
DA_DANG = TELE / "da_dang.json"
WEB = "https://goldstreetvn.com"
KENH = os.environ.get("TELEGRAM_CHAT_ID", "@BDtradingacademy1994")
VN = ZoneInfo("Asia/Ho_Chi_Minh")
CAM = ("investing", "vnwallstreet", "tintucvnws", "telegram", "wall street")

NEN, THE, VANG, CHU, PHU = (19, 20, 23), (30, 32, 38), (231, 178, 74), (236, 235, 231), (154, 156, 163)


def font(ten, co):
    return ImageFont.truetype(str(TELE / ten), co)


def luc(x):
    return dt.datetime.fromisoformat(f"{x['ngay']}T{x['gio']}").replace(tzinfo=VN)


def nguon_chu(ds):
    ten = [n["ten"] for n in ds or [] if not any(c in n["ten"].lower() for c in CAM)]
    return "GoldStreetVN tổng hợp" + (" · Theo " + ", ".join(ten) if ten else "")


def chon(d, da):
    bay_gio = dt.datetime.now(VN)
    bai = [b for b in d["bai"] if b["slug"] not in da["bai"] and bay_gio - luc(b) < dt.timedelta(hours=48)]
    bai.sort(key=luc, reverse=True)
    if bai:
        b = bai[0]
        tac_dong = (b.get("tele") or b.get("mo_ta") or "").strip()
        return {
            "loai": "bai", "khoa": b["slug"], "tit": b["tieu_de"], "dong": tac_dong,
            "link": f"{WEB}/tin/{b['slug']}/", "nguon": nguon_chu(b.get("nguon")), "anh": b.get("anh"),
        }
    tin = [t for t in d["tin_nhanh"] if (t["ngay"] + t["gio"] + t["chu"][:30]) not in da["tin"]
           and bay_gio - luc(t) < dt.timedelta(hours=24)]
    tin.sort(key=lambda t: (t.get("nong", False), luc(t)), reverse=True)
    tin = sorted(tin[:4], key=luc, reverse=True)
    if not tin:
        return None
    ds = [n for t in tin for n in t.get("nguon", [])]
    return {
        "loai": "tin", "khoa": [t["ngay"] + t["gio"] + t["chu"][:30] for t in tin],
        "tit": f"Điểm tin nhanh {tin[0]['gio']} ngày {dt.date.fromisoformat(tin[0]['ngay']):%d/%m}",
        "dong": "\n".join("• " + t["chu"].split(" (theo")[0].rstrip(".") + "." for t in tin),
        "link": f"{WEB}/", "nguon": nguon_chu(ds), "anh": None,
    }


def the_tin(muc):
    W, H = 1280, 720
    im = Image.new("RGB", (W, H), NEN)
    anh = GOC / "anh_tin" / (muc["anh"] or "")
    if muc["anh"] and anh.exists():
        a = Image.open(anh).convert("RGB")
        ty = max(W / a.width, H / a.height)
        a = a.resize((int(a.width * ty) + 1, int(a.height * ty) + 1))
        a = a.crop(((a.width - W) // 2, (a.height - H) // 2, (a.width - W) // 2 + W, (a.height - H) // 2 + H))
        im.paste(a)
    # lớp tối phía dưới để chữ rõ
    toi = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(toi)
    for y in range(H):
        dv.line([(0, y), (W, y)], fill=int(max(250 * min(1, max(0, (y - 120) / 380)), 215 * max(0, 1 - y / 190))))
    im.paste(Image.new("RGB", (W, H), NEN), (0, 0), toi)
    v = ImageDraw.Draw(im)
    # nhãn kênh
    v.rounded_rectangle((48, 44, 118, 114), 16, fill=VANG)
    v.text((83, 79), "GS", font=font("BeVietnamPro-ExtraBold.ttf", 34), fill=(17, 17, 17), anchor="mm")
    v.text((134, 50), "GoldStreetVN", font=font("BeVietnamPro-ExtraBold.ttf", 32), fill=CHU)
    v.text((134, 88), "Bảo Đại Trading Academy", font=font("BeVietnamPro-SemiBold.ttf", 22), fill=VANG)
    # tít
    f = font("BeVietnamPro-ExtraBold.ttf", 54)
    dong, cur = [], ""
    for tu in muc["tit"].upper().split():
        thu_ = (cur + " " + tu).strip()
        if v.textlength(thu_, font=f) > W - 96 and cur:
            dong.append(cur)
            cur = tu
        else:
            cur = thu_
    dong = (dong + [cur])[:4]
    y = H - 70 - len(dong) * 66
    v.rectangle((48, y - 22, 120, y - 14), fill=VANG)
    for d_ in dong:
        v.text((48, y), d_, font=f, fill=CHU)
        y += 66
    v.text((48, H - 52), "Đọc đủ tin: goldstreetvn.com", font=font("BeVietnamPro-SemiBold.ttf", 24), fill=PHU)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return buf.getvalue()


def chu_bai(muc):
    chu = f"🔥 {muc['tit'].upper()}\n\n{muc['dong']}\n\n👉 Đọc đủ tin: {muc['link']}\n\n{muc['nguon']}"
    for c in CAM:
        if c in chu.lower().replace("goldstreetvn", ""):
            raise SystemExit(f"LOI NGUON: chữ bài nhắc tên cấm '{c}'")
    return chu[:1020]


def gui(token, anh, chu):
    ranh = uuid.uuid4().hex
    than = b""
    for ten, gia in (("chat_id", KENH), ("caption", chu)):
        than += f"--{ranh}\r\nContent-Disposition: form-data; name=\"{ten}\"\r\n\r\n{gia}\r\n".encode()
    than += (f"--{ranh}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"tin.jpg\"\r\n"
             "Content-Type: image/jpeg\r\n\r\n").encode() + anh + f"\r\n--{ranh}--\r\n".encode()
    yc = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendPhoto", data=than,
                                headers={"Content-Type": f"multipart/form-data; boundary={ranh}"})
    with urllib.request.urlopen(yc, timeout=60) as r:
        kq = json.load(r)
    if not kq.get("ok"):
        raise SystemExit(f"Telegram lỗi: {kq}")
    return kq["result"]["message_id"]


def main():
    thu = "--thu" in sys.argv
    d = json.loads((GOC / "tin.json").read_text(encoding="utf-8"))
    da = json.loads(DA_DANG.read_text(encoding="utf-8")) if DA_DANG.exists() else {"bai": [], "tin": [], "nhat_ky": []}
    muc = chon(d, da)
    if not muc:
        print("KHONG CO TIN MOI — không đăng")
        return
    anh, chu = the_tin(muc), chu_bai(muc)
    if thu:
        (TELE / "_thu.jpg").write_bytes(anh)
        print(chu)
        print("THU: đã lưu tele/_thu.jpg, KHÔNG đăng")
        return
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("THIEU TELEGRAM_BOT_TOKEN (GitHub Secret)")
    mid = gui(token, anh, chu)
    if muc["loai"] == "bai":
        da["bai"].append(muc["khoa"])
    else:
        da["tin"].extend(muc["khoa"])
    da["bai"], da["tin"] = da["bai"][-200:], da["tin"][-400:]
    da["nhat_ky"] = (da.get("nhat_ky", []) + [f"{dt.datetime.now(VN):%Y-%m-%d %H:%M} · {muc['loai']} · {muc['tit'][:60]} · msg {mid}"])[-100:]
    DA_DANG.write_text(json.dumps(da, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"DA DANG: {muc['tit']} (msg {mid})")


if __name__ == "__main__":
    main()
