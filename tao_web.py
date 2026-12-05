# VNGoldstreet (goldstreetvn.com) — dựng web tin tức tĩnh từ tin.json vào bd-website/_len
# Chạy: python tao_web.py   (sau đó deploy trong _len bằng wrangler)
import json, html, datetime, pathlib, shutil, sys, re, hashlib, unicodedata, urllib.parse
from PIL import Image, ImageDraw, ImageFont

GOC = pathlib.Path(__file__).parent
LEN = GOC / "_len"
WEB = "https://goldstreetvn.com"  # đổi khi anh chốt tên miền
TEN = "GoldStreetVN"
TG = "https://t.me/baodai1994"
NHOM = "https://t.me/BDtradingacademy1994"
HP = "https://backcomautomatic.com/"
D = json.loads((GOC / "tin.json").read_text(encoding="utf-8-sig"))
e = lambda s: html.escape(s, quote=True)
THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
def ngay_vn(d):
    x = datetime.date.fromisoformat(d)
    return f"{THU[x.weekday()]}, {x:%d/%m/%Y}"

# ---------- biểu tượng ----------
def ve_bieu_tuong():
    for c in (512, 192, 48):
        im = Image.new("RGBA", (c, c), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, c - 1, c - 1], radius=int(c * .2), fill=(16, 22, 34))
        d.rounded_rectangle([int(c*.06), int(c*.06), c-1-int(c*.06), c-1-int(c*.06)], radius=int(c*.16), outline=(240, 185, 40), width=max(2, c // 40))
        f = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", int(c * .46))
        d.text((c / 2, c / 2 + c * .02), "GS", font=f, fill=(255, 200, 40), anchor="mm")
        im.save(LEN / ("favicon.png" if c == 48 else f"logo-{c}.png"))
    shutil.copy(LEN / "logo-192.png", LEN / "apple-touch-icon.png")

# ---------- khung trang ----------
CHU_DE = "dark"  # giao diện: bố cục Investing, màu TÍM HỒNG kiểu tradingmientrung (anh chọn 5/12/2026 chiều, thay than chì)
CSS = (GOC / "giao_dien_investing_toi.css").read_text(encoding="utf-8-sig")
GTM = """<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-PSQBDFJR"></script><script>window.dataLayer = window.dataLayer || [];function gtag(){dataLayer.push(arguments);}gtag('js', new Date());</script>"""

def tv(ten, cauhinh, cao=None):
    st = f' style="height:{cao}px"' if cao else ""
    return (f'<div class="tradingview-widget-container"{st}><div class="tradingview-widget-container__widget"></div>'
            f'<script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-{ten}.js" async>'
            f'{json.dumps(cauhinh, ensure_ascii=False)}</script></div>')

BANG_GIA = tv("ticker-tape", {"symbols": [
    {"proName": "OANDA:XAUUSD", "title": "Vàng"}, {"proName": "TVC:DXY", "title": "DXY"},
    {"proName": "OANDA:XAGUSD", "title": "Bạc"}, {"proName": "TVC:USOIL", "title": "Dầu WTI"},
    {"proName": "FX:EURUSD", "title": "EUR/USD"}, {"proName": "FX:USDJPY", "title": "USD/JPY"},
    {"proName": "FOREXCOM:SPXUSD", "title": "S&P 500"}, {"proName": "BITSTAMP:BTCUSD", "title": "Bitcoin"}],
    "showSymbolLogo": True, "isTransparent": True, "displayMode": "adaptive", "colorTheme": CHU_DE, "locale": "vi_VN"})

GIA_THI_TRUONG = tv("market-quotes", {"width": "100%", "height": 520, "symbolsGroups": [
    {"name": "Hàng hoá", "symbols": [{"name": "OANDA:XAUUSD", "displayName": "Vàng XAU/USD"}, {"name": "OANDA:XAGUSD", "displayName": "Bạc XAG/USD"}, {"name": "TVC:USOIL", "displayName": "Dầu WTI"}]},
    {"name": "Tiền tệ", "symbols": [{"name": "TVC:DXY", "displayName": "Chỉ số USD (DXY)"}, {"name": "FX:EURUSD", "displayName": "EUR/USD"}, {"name": "FX:USDJPY", "displayName": "USD/JPY"}, {"name": "FX:GBPUSD", "displayName": "GBP/USD"}]},
    {"name": "Chỉ số", "symbols": [{"name": "FOREXCOM:SPXUSD", "displayName": "S&P 500"}, {"name": "FOREXCOM:NSXUSD", "displayName": "Nasdaq 100"}, {"name": "BITSTAMP:BTCUSD", "displayName": "Bitcoin"}]}],
    "showSymbolLogo": True, "isTransparent": True, "colorTheme": CHU_DE, "locale": "vi_VN"})

LICH_TV = tv("events", {"colorTheme": CHU_DE, "isTransparent": True, "width": "100%", "height": "720", "locale": "vi_VN",
                        "importanceFilter": "0,1", "countryFilter": "us,eu,gb,jp,cn,ca,au,ch"})

BIEU_DO = tv("advanced-chart", {"autosize": False, "width": "100%", "height": 520, "symbol": "OANDA:XAUUSD", "interval": "60",
                                "timezone": "Asia/Ho_Chi_Minh", "theme": CHU_DE, "style": "1", "locale": "vi_VN",
                                "allow_symbol_change": True, "hide_side_toolbar": False, "support_host": "https://www.tradingview.com"})

# Menu 2–3 tầng kiểu Investing (thả dọc có ›, bảng nhiều cột) + hàng tầng 2 theo mục đang xem: ở trang_them.py
import trang_them
CSS += trang_them.CSS_THEM
# ảnh bài + 2 hộp cột phải (Tin mới nhận, Phổ biến nhất) — cùng màu tối kiểu Investing
CSS += (".the-bai.co-anh{display:grid;grid-template-columns:200px minmax(0,1fr);gap:16px;align-items:start}"
        ".the-bai img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:4px;border:1px solid var(--vien);background:#1b1b30}"
        ".the-bai.co-anh h2{margin-top:2px}"
        "@media(max-width:600px){.the-bai.co-anh{grid-template-columns:118px minmax(0,1fr);gap:12px}.the-bai.co-anh p{display:none}.the-bai.co-anh h2{font-size:15.5px}}"
        ".anh-bai{margin:4px 0 16px}.anh-bai img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:6px;border:1px solid var(--vien);background:#1b1b30}"
        ".anh-bai figcaption{color:var(--mo);font-size:12px;margin-top:6px}"
        ".ds-tin{list-style:none}.ds-tin li{display:flex;gap:10px;padding:8px 0;border-bottom:1px solid var(--vien);font-size:14px;line-height:1.4}"
        ".ds-tin li:last-child{border-bottom:0}.ds-tin .gio{min-width:40px;font-size:12.5px}.ds-tin a:hover,.ds-pb a:hover{color:var(--vang)}"
        ".ds-pb{list-style:none;counter-reset:pb}.ds-pb li{counter-increment:pb;display:flex;gap:10px;padding:8px 0;border-bottom:1px solid var(--vien);font-size:14px;line-height:1.4}"
        ".ds-pb li:last-child{border-bottom:0}.ds-pb li:before{content:counter(pb);flex:none;width:22px;height:22px;border-radius:50%;background:#1b1b30;color:var(--vang);font:700 12px/22px Roboto,Arial,sans-serif;text-align:center}"
        ".hop-tin .xem-them{display:inline-block;margin-top:8px;color:var(--vang);font-size:13px;font-weight:700}.pb-ghi{margin-top:6px}")
CSS += trang_them.CSS_INV  # bố cục học từ vn.investing.com lần 2 (anh 5/12/2026): đầu trang 2 tầng + tìm kiếm, chân trang, thanh đáy điện thoại…

# ---------- biểu tượng nét (tự vẽ, không lấy của Investing) ----------
ICON = {"menu": '<path d="M4 6h16M4 12h16M4 18h16"/>', "tim": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
        "bieu_do": '<path d="M4 20V11M10 20V5M16 20v-6M21 20H3"/>', "tin": '<path d="M4 5h13v14H6a2 2 0 0 1-2-2zM17 9h3v8a2 2 0 0 1-2 2M7 9h7M7 13h7M7 17h4"/>',
        "lich": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
        "may_tinh": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M8 6h8M8 11h1M12 11h1M8 15h1M12 15h1M8 19h1M12 19h1M16 11v8"/>',
        "vang": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/>', "ky_thuat": '<path d="M4 18a8 8 0 1 1 16 0"/><path d="m12 18 4-6"/>',
        "san": '<path d="M3 10 12 4l9 6M5 10v8M9 10v8M15 10v8M19 10v8M3 20h18"/>', "fibo": '<path d="M3 20 21 4M3 7h18M3 11h18M3 15h18"/>',
        "pip": '<path d="M19 5 5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/>',
        "ban_do": '<rect x="3" y="3" width="8" height="8"/><rect x="13" y="3" width="8" height="5"/><rect x="13" y="10" width="8" height="11"/><rect x="3" y="13" width="8" height="8"/>',
        "doi": '<path d="M4 8h15l-3-3M20 16H5l3 3"/>', "nen": '<path d="M7 3v18M17 3v18"/><rect x="5" y="7" width="4" height="8"/><rect x="15" y="9" width="4" height="6"/>',
        "gui": '<path d="M21 4 3 11l6 2 2 6 3-4 5 4z"/>', "yt": '<rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path d="m10 9.5 5 2.5-5 2.5z" fill="currentColor"/>', "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>'}
def svg(ten, c=22):
    return (f'<svg viewBox="0 0 24 24" width="{c}" height="{c}" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[ten]}</svg>')
FB = "https://www.facebook.com/profile.php?id=61597248740622"  # page Facebook mới của anh (28/11/2026)
YT = "https://www.youtube.com/@baodaitrading"  # kênh YouTube (cùng link trên backcomdasan.com) — anh 5/12/2026 dặn thêm vào "Theo dõi chúng tôi"
DAY = [("/thi-truong/", "Thị trường", "bieu_do"), ("/tin/moi-nhan/", "Tin tức", "tin"), ("/lich-kinh-te/", "Lịch", "lich"), ("/cong-cu/", "Công cụ", "may_tinh")]
CHAN_COT = [("Tin tức", [("/tin/moi-nhan/", "Tin mới nhận"), ("/tin/pho-bien/", "Phổ biến nhất"), ("/tin/nong-hoi/", "Tin nóng hổi"), ("/tin-nhanh/", "Tin nhanh"), ("/phan-tich/", "Phân tích")]),
            ("Thị trường", [("/gia-vang/", "Giá vàng"), ("/tien-te/", "Tiền tệ"), ("/hang-hoa/", "Hàng hoá"), ("/chi-so/", "Chỉ số"), ("/tien-dien-tu/", "Tiền điện tử"), ("/bieu-do/", "Biểu đồ")]),
            ("Công cụ", [("/lich-kinh-te/", "Lịch kinh tế"), ("/ky-thuat/", "Tóm tắt kỹ thuật"), ("/cong-cu/tinh-lai-lo/", "Tính lãi lỗ"), ("/cong-cu/may-tinh-pip/", "Máy tính pip"), ("/cong-cu/chuyen-doi-tien-te/", "Chuyển đổi tiền tệ")]),
            ("GoldStreetVN", [("/gioi-thieu/", "Giới thiệu"), ("/lien-he/", "Liên hệ"), ("/nha-moi-gioi/", "Sàn có hoàn phí"), ("/kien-thuc/", "Kiến thức"), ("/tim-kiem/", "Tìm kiếm")])]
CHAN_DAY = [("/gioi-thieu/", "Giới thiệu"), ("/canh-bao-rui-ro/", "Cảnh báo rủi ro"), ("/chinh-sach-bao-mat/", "Chính sách bảo mật"), ("/lien-he/", "Liên hệ")]
TRANG_DS = {}  # đường → (tiêu đề, nhóm) cho ô tìm kiếm (/tim.json)
JS_CHUNG = ('<script>(function(){var b=document.body;document.querySelectorAll(".nut-menu").forEach(function(x){x.addEventListener("click",function(){b.classList.toggle("mo-menu")})});'
            'var n=Date.now();document.querySelectorAll("time[data-t]").forEach(function(x){var p=(n-Date.parse(x.dataset.t))/6e4;if(!(p>=0))return;'
            'x.textContent=p<60?Math.max(1,Math.round(p))+" phút trước":p<1440?Math.round(p/60)+" giờ trước":p<10080?Math.round(p/1440)+" ngày trước":x.textContent})})();</script>')
def muc(t, h=None, dau=False, the="h2"):
    """Tiêu đề khối kiểu Investing: 'Tin tức ›' bấm sang trang mục."""
    st = ' style="margin-top:0"' if dau else ""
    noi = f'<a href="{h}">{t} <span>›</span></a>' if h else t
    return f'<{the} class="muc"{st}>{noi}</{the}>'

SAN = [  # số hoàn phí đã kiểm (anh chốt), link đối tác giống backcomdasan.com
    ("Exness", "/anh/Exness.png", "8$", "https://one.toexness.com/a/qk5h0ao8tt"),
    ("VT Markets", "/anh/VT-Markets.png", "25$", "https://www.vn-vtmarkets.com/trade-now/?affid=28908705"),
    ("StarTrader", "/anh/Star-Trader.png", "20$", "https://www.startrader.com/vn/live-account/?affid=MzA0MDA4&ibpRebateCode=MzA0MDA4U1QxMDE0OQ=="),
    ("ThinkMarkets", "/anh/ThinkMarkets.png", "20$", "https://portal.thinkvina.com/account/individual/?pid=292596&type=1&cid=0"),
    ("GTC", "/anh/KGTC.png", "30$", "https://web.mygtc.app/login/register?ref=bE97tavw")]
SAN_HTML = (muc("Sàn có hoàn phí khi giao dịch vàng", "/nha-moi-gioi/") + '<div class="san-luoi">'
    + "".join(f'<div class="san"><div class="san-logo"><img src="{a}" alt="{t}" loading="lazy"></div><b>{t}</b>'
              f'<div class="san-hp">Hoàn phí <strong>{h}</strong>/lot vàng</div>'
              f'<a class="nut vang" href="{l}" rel="sponsored noopener" target="_blank">Mở tài khoản</a>'
              f'<a class="san-xem" href="https://backcomdasan.com/">Xem cách nhận hoàn phí</a></div>' for t, a, h, l in SAN)
    + '</div><p class="nho san-rr">Mở tài khoản qua link đối tác để nhận lại một phần phí giao dịch (tối đa 45$/lot tuỳ loại tài khoản; link hoàn cao hơn thì spread cao hơn). '
      'Chúng tôi nhận hoa hồng từ sàn. Forex/CFD có đòn bẩy, phần lớn tài khoản cá nhân thua lỗ; hãy tự kiểm tra giấy phép và điều khoản của sàn. Không phải lời khuyên đầu tư.</p>'
      '<a class="xem-het" href="/nha-moi-gioi/">Xem tất cả nhà môi giới →</a>')

def cot_phai():
    return f"""<div class="cot-phai">
<div><h3>Giá thị trường trực tiếp</h3>{GIA_THI_TRUONG}</div>
{HOP_MOI}{HOP_PHO_BIEN}
<div><h3>Kế hoạch giao dịch vàng mỗi sáng</h3><p>Bảo Đại chia sẻ nhận định XAUUSD hằng ngày và cập nhật tin nóng trong nhóm Telegram.</p><a class="nut tim" href="{NHOM}" rel="noopener">Vào nhóm Telegram</a><a class="nut vien" href="{TG}" rel="noopener">Nhắn @baodai1994</a></div>
<div><h3>Giao dịch vàng? Nhận lại phí mỗi ngày</h3><p>Hoàn phí trên Exness, VT Markets, StarTrader, ThinkMarkets, GTC — tối đa 45$/lot vàng.</p><a class="nut vang" href="https://backcomdasan.com/">Xem mức hoàn phí</a><a class="nut vien" href="{HP}" rel="noopener">Backcom Automatic</a></div>
</div>"""

def trang(duong, tieu_de, mo_ta, tieu_de_dau, than, ld=None, phai=True, loai="website", them_dau="", anh=None):
    url = WEB + duong
    menu = trang_them.menu_html(duong)
    MENU_PHU = "".join(f'<a href="{h}">{t}</a>' for h, t in trang_them.menu_phu(duong))
    lds = [{"@context": "https://schema.org", "@type": "WebSite", "name": TEN, "alternateName": ["Gold Street VN", "Vietnam Gold Street", "goldstreetvn.com"], "url": WEB + "/"}] if duong == "/" else []
    if ld: lds.append(ld)
    ldt = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    xac_minh = '<meta name="google-site-verification" content="ko3tOxaEz_a-BtkzqwHNhpAwK58ObVHqKEFnhykgKCY" />\n' if duong == "/" else ""
    noi = f'<div class="trong"><div>{than}</div>{cot_phai()}</div>' if phai else f'<div class="trong" style="grid-template-columns:1fr">{than}</div>'
    TRANG_DS[duong] = (re.sub(r"\s*[|–]\s*GoldStreetVN.*$", "", tieu_de) if duong != "/" else TEN, re.sub(r"<[^>]+>|^\W+", "", tieu_de_dau).split(" · ")[0].strip())
    day = "".join(f'<a href="{h}"{" class=bat" if (duong.startswith("/tin") if h.startswith("/tin") else duong.startswith(h)) else ""}>{svg(i)}{t}</a>' for h, t, i in DAY)
    chan = "".join(f'<div class="chan-cot"><b>{t}</b>' + "".join(f'<a href="{h}">{x}</a>' for h, x in ds) + "</div>" for t, ds in CHAN_COT)
    return f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{xac_minh}{GTM}
<title>{e(tieu_de)}</title>
<meta name="description" content="{e(mo_ta)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.png" type="image/png"><link rel="icon" href="/logo-192.png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:site_name" content="{TEN}"><meta property="og:type" content="{loai}"><meta property="og:title" content="{e(tieu_de)}"><meta property="og:description" content="{e(mo_ta)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{anh or WEB + "/logo-512.png"}">{'<meta name="twitter:card" content="summary_large_image">' if anh else ""}<meta property="og:locale" content="vi_VN">
<meta name="theme-color" content="#070710">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>{CSS}</style>{them_dau}{ldt}
</head>
<body><div class="khung">
<aside><button class="nut-menu" type="button" aria-label="Mở menu">{svg("menu")}</button><a class="logo" href="/"><img src="/logo-192.png" alt="{TEN}"><span>Gold<b>Street</b>VN</span></a>
<form class="tim-kiem" action="/tim-kiem/" role="search">{svg("tim", 18)}<input name="q" type="search" placeholder="Tìm tin tức, mã giao dịch, công cụ…" aria-label="Tìm kiếm"></form>
<a class="tim-icon" href="/tim-kiem/" aria-label="Tìm kiếm">{svg("tim")}</a>
<nav class="menu">{menu}</nav>
<div class="ben-them"><a class="nut tim" href="{NHOM}" rel="noopener">Nhóm Telegram</a><a class="nut vang" href="https://backcomdasan.com/">Nhận hoàn phí</a>
<p class="ben-nho">Tin vàng, forex, lịch kinh tế bằng tiếng Việt. Giờ trên web là giờ Việt Nam (GMT+7).</p></div></aside>
<div class="giua"><nav class="menu-phu">{MENU_PHU}</nav><div class="bang-gia">{BANG_GIA}</div>
<div class="dau">{tieu_de_dau}</div>
{noi}
<footer><div class="chan-tren"><div class="chan-logo"><a class="logo" href="/"><img src="/logo-192.png" alt="{TEN}" width="32" height="32"><span>Gold<b>Street</b>VN</span></a>
<p>Tin vàng, forex, lịch kinh tế và công cụ giao dịch bằng tiếng Việt. Giờ trên web là giờ Việt Nam (GMT+7).</p>
<b style="margin-top:14px">Theo dõi chúng tôi</b><div class="mxh"><a href="{NHOM}" rel="noopener" aria-label="Nhóm Telegram">{svg("gui", 18)}</a><a href="{FB}" rel="noopener" aria-label="Facebook" class="fb">f</a><a href="{YT}" rel="noopener" aria-label="YouTube">{svg("yt", 20)}</a><a href="{TG}" rel="noopener" aria-label="Nhắn Telegram @baodai1994">@</a></div></div>
{chan}</div>
<div class="chan-rr"><p class="rr">Cảnh báo rủi ro: vàng, forex và CFD có đòn bẩy, bạn có thể mất toàn bộ vốn. Tin tức và nhận định trên {TEN} chỉ để tham khảo, không phải lời khuyên đầu tư.</p>
<p>{TEN} là trang tin của cộng đồng Bảo Đại Trading Academy. Tin do {TEN} biên tập, chỉ để tham khảo. Giá và lịch kinh tế hiển thị qua TradingView.</p>
<p>Công khai: chúng tôi nhận hoa hồng từ sàn khi bạn đăng ký hoàn phí qua link đối tác; chúng tôi không phải sàn giao dịch, không giữ tiền của bạn. Liên hệ: Telegram @baodai1994 · Huế, Việt Nam.</p>
<p>Hoàn phí giao dịch: <a href="https://backcomautomatic.com/" style="text-decoration:underline">Backcom Automatic</a> · <a href="https://backcomdasan.com/" style="text-decoration:underline">backcomdasan.com</a> · <a href="/nha-moi-gioi/" style="text-decoration:underline">Sàn có hoàn phí</a></p></div>
<div class="chan-day"><span>© 2026 {TEN}. Mọi quyền được bảo lưu.</span><nav>{"".join(f'<a href="{h}">{t}</a>' for h, t in CHAN_DAY)}</nav></div></footer>
</div></div>
<nav class="thanh-day">{day}<button class="nut-menu" type="button">{svg("menu")}Menu</button></nav>{JS_CHUNG}
</body></html>"""

def ghi(duong, noi_dung):
    p = LEN / duong.strip("/") / "index.html" if duong != "/" else LEN / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(noi_dung, encoding="utf-8")

KT = json.loads((GOC / "kien_thuc.json").read_text(encoding="utf-8-sig"))
def luoi_kt(bo=None):
    return '<div class="kt">' + "".join(f'<a href="/{k["slug"]}/">{e(k["h1"])}<span>{e(k["nhom"])}</span></a>' for k in KT if k is not bo) + "</div>"
THI_TRUONG = tv("market-overview", {"colorTheme": CHU_DE, "dateRange": "1D", "showChart": True, "locale": "vi_VN", "width": "100%", "height": 470,
    "isTransparent": True, "showSymbolLogo": True, "showFloatingTooltip": True, "tabs": [
    {"title": "Hàng hoá", "symbols": [{"s": "OANDA:XAUUSD", "d": "Vàng"}, {"s": "OANDA:XAGUSD", "d": "Bạc"}, {"s": "TVC:USOIL", "d": "Dầu WTI"}, {"s": "TVC:UKOIL", "d": "Dầu Brent"}]},
    {"title": "Tiền tệ", "symbols": [{"s": "TVC:DXY", "d": "DXY"}, {"s": "FX:EURUSD", "d": "EUR/USD"}, {"s": "FX:USDJPY", "d": "USD/JPY"}, {"s": "FX:GBPUSD", "d": "GBP/USD"}, {"s": "FX_IDC:USDVND", "d": "USD/VND"}]},
    {"title": "Chỉ số", "symbols": [{"s": "FOREXCOM:SPXUSD", "d": "S&P 500"}, {"s": "FOREXCOM:NSXUSD", "d": "Nasdaq 100"}, {"s": "FOREXCOM:DJI", "d": "Dow Jones"}, {"s": "BITSTAMP:BTCUSD", "d": "Bitcoin"}]}]})

BAI = sorted(D["bai"], key=lambda b: (b["ngay"], b["gio"]), reverse=True)
TIN = sorted(D["tin_nhanh"], key=lambda t: (t["ngay"], t["gio"]), reverse=True)
HOP_MOI = HOP_PHO_BIEN = ""  # dựng trong tao() (sau khi có ANH)

# Nguồn bài: chỉ ghi NƠI PHÁT RA TIN GỐC (Reuters, Fed, BLS…), bài đứng tên GoldStreetVN tổng hợp.
# Trang tổng hợp lại (Investing, VNWallStreet, CafeF, Vietstock, Telegram) KHÔNG BAO GIỜ hiện tên.
# (anh Bảo Đại 5/12/2026: "tổng hợp theo báo nào thì viết theo báo đó" — CafeF, Vietstock, Kitco, Reuters… được ghi)
CAM_NGUON = ("investing", "wallstreet", "wall street", "vnws", "t.me", "telegram")
def cam(s):
    s = (s or "").lower().replace("wall street journal", "")  # WSJ là báo gốc, được ghi
    return next((c for c in CAM_NGUON if c in s), None)
def ds_nguon(ng):
    ds = ng if isinstance(ng, list) else ([{"ten": x.strip()} for x in ng.split(",")] if ng else [])
    out = []
    for x in ds:
        x = x if isinstance(x, dict) else {"ten": str(x)}
        ten, url = (x.get("ten") or "").strip(), (x.get("url") or "").strip()
        if ten and not cam(ten + " " + url):
            out.append((ten, url))
    return out

def kiem_tin():
    """Chặn dựng web nếu chữ trong tin.json nhắc trang tổng hợp bị cấm, hoặc bài không có nguồn hợp lệ."""
    loi = []
    for b in D["bai"]:
        for ten, chu in [("tieu_de", b.get("tieu_de")), ("mo_ta", b.get("mo_ta"))] + [(f"than[{i}]", p) for i, p in enumerate(b.get("than", []))]:
            if cam(chu): loi.append(f'bai {b["slug"]} · {ten} nhắc "{cam(chu)}": {chu[:100]}')
        if not ds_nguon(b.get("nguon")):
            loi.append(f'bai {b["slug"]} · `nguon` trống (phải ghi báo / cơ quan gốc)')
    for t in D["tin_nhanh"]:
        if cam(t.get("chu")): loi.append(f'tin_nhanh {t["ngay"]} {t["gio"]} nhắc "{cam(t["chu"])}": {t["chu"][:100]}')
    if loi:
        print("LOI NGUON — sửa tin.json rồi dựng lại (chỉ ghi nguồn gốc):", *loi, sep="\n  ", file=sys.stderr)
        sys.exit(1)

def nguon_html(ng):
    ok = []
    for ten, url in ds_nguon(ng):
        ok.append(f'<a href="{e(url)}" rel="nofollow noopener" target="_blank">{e(ten)}</a>' if url.startswith("http") else e(ten))
    theo = f" · Theo {', '.join(ok)}" if ok else ""
    return f'<div class="nguon"><b>{TEN} tổng hợp</b>{theo}</div>'

# ---------- ảnh bài (kho ảnh miễn phí Unsplash: anh_tin/, chép vào _len/anh/tin/ khi dựng) ----------
KHO_ANH = json.loads((GOC / "anh_tin" / "kho.json").read_text(encoding="utf-8-sig"))
TEP_ANH = {x["tep"] for x in KHO_ANH}
def _co(tag, chu): return re.search(r"(?<!\w)" + re.escape(tag) + r"(?!\w)", chu) is not None
def diem_anh(k, chu):  # điểm ảnh theo nội dung: từ khoá khớp (dài = nặng), chủ đề ở ĐẦU tin (45 ký tự đầu) nhân 3 — ảnh phải đúng chủ đề chính
    d, dau = 0, 999
    for t in k["tag"]:
        m = re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", chu)
        if m: d += len(t.split()) * (3 if m.start() < 45 else 1); dau = min(dau, m.start())
    return d + (0.001 * (999 - dau) if d else 0)  # hoà điểm ⇒ chủ đề nhắc TRƯỚC thắng
def gan_anh():
    """`anh` trong tin.json nếu có; không có ⇒ tự chọn theo từ khoá loai/tieu_de (cố định, 2 bài liền nhau không trùng ảnh)."""
    anh, truoc = {}, None
    for b in sorted(D["bai"], key=lambda b: (b["ngay"], b["gio"], b["slug"])):
        a = b.get("anh")
        if a not in TEP_ANH:
            chu = unicodedata.normalize("NFC", b["tieu_de"] + " " + b["loai"]).lower()
            diem = [(diem_anh(x, chu), x["tep"]) for x in KHO_ANH]
            cao = max(d for d, _ in diem)
            ung = [t for d, t in diem if d == cao and t != truoc] if cao else [t for t in TEP_ANH if t.startswith("bieu-do") and t != truoc]
            ung = ung or [t for d, t in diem if d == cao]
            ung.sort(key=lambda t: hashlib.md5((b["slug"] + t).encode()).hexdigest())
            a = ung[0]
        anh[b["slug"]] = truoc = a
    return anh
ANH = gan_anh()
def chep_anh():
    dich = LEN / "anh" / "tin"; dich.mkdir(parents=True, exist_ok=True)
    for f in (GOC / "anh_tin").glob("*.webp"):
        o = dich / f.name
        if not o.exists() or o.stat().st_size != f.stat().st_size: shutil.copy2(f, o)

def the_bai(b):
    a = ANH.get(b["slug"])
    hinh = f'<img src="/anh/tin/{a}" alt="" loading="lazy" width="1200" height="675">' if a else ""
    return (f'<a class="the-bai{" co-anh" if a else ""}" href="/tin/{b["slug"]}/">{hinh}<div><span class="nhan">{e(b["loai"])}</span><span class="nho">{b["gio"]} · {b["ngay"][8:]}/{b["ngay"][5:7]}</span>'
            f'<h2>{e(b["tieu_de"])}</h2><p>{e(b["mo_ta"])}</p></div></a>')

# ---------- khối tin kiểu Investing: ảnh + tiêu đề + "Theo <báo> • x giờ trước" ----------
MUC_SLUG = dict(trang_them.TIN_MUC)
def ng_bai(b): return ", ".join(x for x, _ in ds_nguon(b.get("nguon"))) or TEN
def t_bai(n, g): return f'<time data-t="{n}T{g}:00+07:00">{g} · {n[8:]}/{n[5:7]}</time>'
def theo(b): return f'<span class="nho">Theo {e(ng_bai(b))} • {t_bai(b["ngay"], b["gio"])}</span>'
def hinh(b, r=160, c=100, lazy=True):
    a = ANH.get(b["slug"])
    return f'<img src="/anh/tin/{a}" alt="" {"loading=lazy " if lazy else "fetchpriority=high "}width="{r}" height="{c}">' if a else '<span class="anh-trong"></span>'
def tin_anh(b):  # 1 dòng danh sách tin: ảnh trái · tiêu đề đậm · 1 dòng tóm tắt · Theo <báo> • x giờ trước
    return f'<a class="tin-anh" href="/tin/{b["slug"]}/">{hinh(b)}<div><h3>{e(b["tieu_de"])}</h3><p>{e(b["mo_ta"])}</p>{theo(b)}</div></a>'
def anh_tin_nhanh(t):  # tin nhanh không có ảnh riêng ⇒ chọn ảnh trong kho theo từ khoá nội dung (cố định theo tin)
    chu = unicodedata.normalize("NFC", t["chu"]).lower()
    diem = [(diem_anh(k, chu), k["tep"]) for k in KHO_ANH]
    cao = max(d for d, _ in diem)
    ung = sorted([f for d, f in diem if d == cao] if cao else [f for f in TEP_ANH if f.startswith("bieu-do")] or sorted(TEP_ANH))
    return sorted(ung, key=lambda f: hashlib.md5((t["ngay"] + t["gio"] + t["chu"][:40] + f).encode()).hexdigest())[0]
def tin_nhanh_anh(t):  # tin nhanh không có bài riêng: ảnh kho theo nội dung, câu đầu làm tiêu đề
    chu = t["chu"]; m = re.match(r"(.{25,150}?[.:!?])\s+(.+)", chu)
    td, con = (m.group(1).rstrip(":"), m.group(2)) if m else (chu, "")
    h = f'/tin/{t["tin"]}/' if t.get("tin") else "/tin-nhanh/"
    return (f'<a class="tin-anh{" nong" if t["nong"] else ""}" href="{h}"><img src="/anh/tin/{anh_tin_nhanh(t)}" alt="" loading="lazy" width="160" height="100"><div><h3>{e(td)}</h3>{f"<p>{e(con)}</p>" if con else ""}'
            f'<span class="nho">{TEN} • {t_bai(t["ngay"], t["gio"])}</span></div></a>')
def ds_tin_anh(bai, tin=(), n=60):
    ds = [((b["ngay"], b["gio"]), tin_anh(b)) for b in bai] + [((t["ngay"], t["gio"]), tin_nhanh_anh(t)) for t in tin if not t.get("tin")]
    ds.sort(key=lambda x: x[0], reverse=True)
    return '<div class="ds-tin-anh">' + "".join(h.replace(' loading="lazy"', "").replace(" loading=lazy", "") if i < 6 else h for i, (_, h) in enumerate(ds[:n])) + "</div>"
def tin_lon(b):
    return (f'<a class="tin-lon" href="/tin/{b["slug"]}/">{hinh(b, 1200, 675, False)}<div><span class="nhan">{e(b["loai"])}</span>'
            f'<h3>{e(b["tieu_de"])}</h3><p>{e(b["mo_ta"])}</p>{theo(b)}</div></a>')
def tin_hang(ds):
    return '<div class="tin-hang">' + "".join(f'<a href="/tin/{b["slug"]}/">{hinh(b, 400, 250)}<h4>{e(b["tieu_de"])}</h4>{theo(b)}</a>' for b in ds) + "</div>"
def luoi_tin(ds):  # lưới 2 cột: tiêu đề + nguồn bên trái, ảnh nhỏ bên phải (kiểu tin trên trang từng mã)
    return '<div class="luoi-tin">' + "".join(f'<a href="/tin/{b["slug"]}/"><div><h4>{e(b["tieu_de"])}</h4>{theo(b)}</div>{hinh(b, 120, 80)}</a>' for b in ds) + "</div>"

# ---------- cột phải: "Tin mới nhận" (tĩnh) + "Phổ biến nhất" (lượt đọc thật từ /api/pho-bien) ----------
def hop_moi(n=6):
    ds = [(b["ngay"], b["gio"], b["tieu_de"], f'/tin/{b["slug"]}/') for b in BAI]
    ds += [(t["ngay"], t["gio"], t["chu"], f'/tin/{t["tin"]}/' if t.get("tin") else "/tin-nhanh/") for t in TIN]
    ds.sort(key=lambda x: (x[0], x[1]), reverse=True)
    out, da = [], set()
    for ngay, gio, chu, h in ds:
        if h != "/tin-nhanh/" and h in da: continue
        da.add(h); chu = chu if len(chu) <= 110 else chu[:107].rsplit(" ", 1)[0] + "…"
        out.append(f'<li><span class="gio">{gio}</span><a href="{h}">{e(chu)}</a></li>')
        if len(out) == n: break
    return f'<div class="hop-tin"><h3>Tin mới nhận</h3><ul class="ds-tin">{"".join(out)}</ul><a class="xem-them" href="/tin-nhanh/">Xem tất cả tin nhanh →</a></div>'

JS_BAI = ('function tinPB(x,b){var a=document.createElement("a");a.className="pb";a.href="/tin/"+x.slug+"/";'
          'a.innerHTML=(b.a?\'<img loading="lazy" width="80" height="54" alt="" src="/anh/tin/\'+b.a+\'">\':"")+"<div><h4></h4><span class=nho></span></div>";'
          'a.querySelector("h4").textContent=b.t;a.querySelector(".nho").textContent="Theo "+b.n;return a}')
def pb_dong(b):
    return f'<a class="pb" href="/tin/{b["slug"]}/">{hinh(b, 80, 54)}<div><h4>{e(b["tieu_de"])}</h4>{theo(b)}</div></a>'
def hop_pho_bien():
    return ('<div class="hop-tin" id="pho-bien"><h3>Phổ biến nhất</h3><div class="ds-pb2">' + "".join(pb_dong(b) for b in BAI[:5]) + '</div>'
            '<p class="nho pb-ghi">Đang thống kê lượt đọc — tạm hiện bài mới nhất.</p><a class="xem-them" href="/tin/pho-bien/">Xem thêm →</a></div>'
            '<script>(function(){var h=document.getElementById("pho-bien");if(!h||!window.fetch)return;' + JS_BAI + ';'
            'Promise.all([fetch("/api/pho-bien").then(function(r){return r.json()}),fetch("/tin/bai.json").then(function(r){return r.json()})]).then(function(k){'
            'var ds=(k[0].bai||[]).filter(function(x){return k[1][x.slug]});if(ds.length<3)return;'
            'var o=h.querySelector(".ds-pb2");o.innerHTML="";ds.forEach(function(x){o.appendChild(tinPB(x,k[1][x.slug]))});'
            'h.querySelector(".pb-ghi").textContent="Theo lượt đọc 7 ngày qua";})["catch"](function(){})})();</script>')

def dong_tin(n=None):
    out, ngay = [], None
    for t in TIN[:n]:
        if t["ngay"] != ngay:
            ngay = t["ngay"]; out.append(f'<div class="ngay">{ngay_vn(ngay)}</div>')
        doc = f'<a class="doc" href="/tin/{t["tin"]}/">Đọc tiếp →</a>' if t.get("tin") else ""
        out.append(f'<div class="tin{" nong" if t["nong"] else ""}"><span class="gio">{t["gio"]}</span><div><span class="chu">{e(t["chu"])}</span>{doc}</div></div>')
    return "".join(out)

def bang_lich(ngan=False, tien=None):
    L = D["lich"]
    rows = [f'<tr class="dong-ngay"><td colspan="7">{ngay_vn(L["ngay"])}</td></tr>']
    for m in L["muc"]:
        if ngan and m["sao"] < 3: continue
        if tien and m["nuoc"] not in tien: continue
        sao = "★" * m["sao"] + f'<span>{"★" * (3 - m["sao"])}</span>'
        rows.append(f'<tr><td>{m["gio"]}</td><td>{m["co"]} {m["nuoc"]}</td><td>{e(m["su_kien"])}</td><td class="sao">{sao}</td>'
                    f'<td class="so">{m["truoc"] or "–"}</td><td class="so">{m["du_bao"] or "–"}</td><td class="so tt">{m["thuc_te"] or "–"}</td></tr>')
    return ('<div style="overflow-x:auto"><table><thead><tr><th>Giờ VN</th><th>Tiền tệ</th><th>Sự kiện</th><th>Mức</th><th style="text-align:right">Trước đó</th><th style="text-align:right">Dự báo</th><th style="text-align:right">Thực tế</th></tr></thead><tbody>'
            + "".join(rows) + ("" if len(rows) > 1 else '<tr><td colspan="7" class="nho" style="text-align:center;padding:14px">Không có sự kiện quan trọng trong ngày này (cuối tuần / ngày nghỉ). Xem lịch cả tuần bên dưới.</td></tr>')
            + "</tbody></table></div>")

def kiem_anh():
    """LUẬT ẢNH: ảnh tin / bài phải LIÊN QUAN NỘI DUNG (chủ đề ở đầu tin quyết định). Tin không khớp từ khoá ảnh nào trong
    anh_tin/kho.json ⇒ đang dùng ảnh biểu đồ chung ⇒ in ra để bổ sung tag (hoặc thêm ảnh Unsplash đúng chủ đề) — không chặn dựng."""
    thieu = []
    for t in D["tin_nhanh"][:200]:
        chu = unicodedata.normalize("NFC", t["chu"]).lower()
        if not max(diem_anh(k, chu) for k in KHO_ANH): thieu.append(f'tin_nhanh {t["ngay"]} {t["gio"]}: {t["chu"][:90]}')
    for b in D["bai"]:
        chu = unicodedata.normalize("NFC", b["tieu_de"] + " " + b["loai"]).lower()
        if not b.get("anh") and not max(diem_anh(k, chu) for k in KHO_ANH): thieu.append(f'bai {b["slug"]}: {b["tieu_de"][:90]}')
    if thieu: print(f"ANH CHUA KHOP NOI DUNG ({len(thieu)}) — thêm tag vào anh_tin/kho.json:", *thieu[:30], sep="\n  ")
def tao():
    global HOP_MOI, HOP_PHO_BIEN
    kiem_tin()
    kiem_anh()
    chep_anh()
    HOP_MOI, HOP_PHO_BIEN = hop_moi(), hop_pho_bien()
    (LEN / "tin").mkdir(parents=True, exist_ok=True)
    (LEN / "tin" / "ten-bai.json").write_text(json.dumps({b["slug"]: b["tieu_de"] for b in BAI}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    (LEN / "tin" / "bai.json").write_text(json.dumps({b["slug"]: {"t": b["tieu_de"], "a": ANH.get(b["slug"], ""), "n": ng_bai(b), "d": f'{b["ngay"]}T{b["gio"]}:00+07:00', "m": b["mo_ta"]} for b in BAI},
                                                     ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    if not (LEN / "logo-512.png").exists():  # logo đã có ⇒ giữ nguyên (máy đám mây không có font Windows)
        ve_bieu_tuong()
    hom_nay = ngay_vn(D["lich"]["ngay"])
    # trang chủ — thứ tự khối học từ trang chủ Investing (anh 5/12/2026): lối tắt · Thị trường · Tin tức (1 lớn + 4 nhỏ) · Nhà môi giới · Lịch · Công cụ · Phân tích · bảng giá 2 cột
    LOI_TAT = [("/gia-vang/", "Giá vàng trực tiếp", "vang"), ("/bieu-do/", "Biểu đồ", "bieu_do"), ("/lich-kinh-te/", "Lịch kinh tế", "lich"),
               ("/ky-thuat/", "Tóm tắt kỹ thuật", "ky_thuat"), ("/cong-cu/tinh-lai-lo/", "Tính lãi lỗ", "may_tinh"), ("/nha-moi-gioi/", "Sàn hoàn phí", "san")]
    O_CC = [("/lich-kinh-te/", "Lịch kinh tế", "lich"), ("/cong-cu/may-tinh-pip/", "Máy tính pip", "pip"), ("/cong-cu/tinh-ky-quy/", "Tính ký quỹ", "may_tinh"),
            ("/cong-cu/tinh-lai-lo/", "Tính lãi lỗ", "vang"), ("/cong-cu/fibonacci/", "Fibonacci", "fibo"), ("/cong-cu/tinh-pivot/", "Điểm pivot", "ky_thuat"),
            ("/cong-cu/chuyen-doi-tien-te/", "Chuyển đổi tiền tệ", "doi"), ("/cong-cu/ban-do-nhiet-tien-te/", "Bản đồ nhiệt tiền tệ", "ban_do"),
            ("/ky-thuat/mo-hinh-nen/", "Mô hình nến", "nen"), ("/cong-cu/lich-nghi-giao-dich/", "Lịch nghỉ giao dịch", "lich"),
            ("/bieu-do/", "Biểu đồ trực tuyến", "bieu_do"), ("/cong-cu/tinh-khoi-luong-lot/", "Khối lượng lot", "pip")]
    def bang_nho(n):  # 1 ô bảng giá nhỏ (n = nhóm thị trường trong trang_them.NHOM)
        return (muc(n[1], f"/{n[0]}/", the="h3") + tv("market-quotes", {"width": "100%", "height": 330, "symbolsGroups": [{"name": n[1], "symbols": [{"name": m[1], "displayName": m[2]} for m in n[7][:6]]}],
                "showSymbolLogo": True, "isTransparent": True, "colorTheme": CHU_DE, "locale": "vi_VN"}))
    NH = {n[0]: n for n in trang_them.NHOM}
    than = ('<nav class="loi-tat">' + "".join(f'<a href="{h}">{svg(i, 18)}{t}</a>' for h, t, i in LOI_TAT) + "</nav>"
            + muc("Thị trường", "/thi-truong/", dau=True) + f'<div class="tv">{THI_TRUONG}</div>'
            + muc("Tin tức", "/tin/moi-nhan/") + tin_lon(BAI[0]) + tin_hang(BAI[1:5]) + '<a class="xem-het" href="/tin/moi-nhan/">Xem thêm tin tức →</a>'
            + SAN_HTML
            + muc(f"Lịch kinh tế · {hom_nay}", "/lich-kinh-te/") + bang_lich(ngan=True) + '<a class="xem-het" href="/lich-kinh-te/">Hiển thị tất cả sự kiện →</a>'
            + muc("Công cụ", "/cong-cu/") + '<nav class="o-cc">' + "".join(f'<a href="{h}">{svg(i, 30)}{t}</a>' for h, t, i in O_CC) + "</nav>"
            + (muc("Phân tích & nhận định", "/phan-tich/") + luoi_tin(BAI[5:9]) + '<a class="xem-het" href="/phan-tich/">Xem thêm phân tích →</a>' if len(BAI) >= 9 else "")
            + muc("Tin nhanh", "/tin-nhanh/") + dong_tin(15) + '<a class="xem-het" href="/tin-nhanh/">Xem tất cả tin nhanh →</a>'
            + '<div class="gia-2cot">' + "".join(f"<div>{bang_nho(NH[k])}</div>" for k in ("chi-so", "hang-hoa", "tien-te", "tien-dien-tu") if k in NH) + "</div>"
            + muc("Kiến thức cho người mới", "/kien-thuc/") + luoi_kt())
    ghi("/", trang("/", f"{TEN} – Tin vàng, forex, giá vàng XAUUSD và lịch kinh tế hôm nay",
                   "Tin vàng và forex nhanh bằng tiếng Việt: giá vàng XAUUSD trực tiếp, chỉ số DXY, lịch kinh tế hôm nay theo giờ Việt Nam, tin Fed, NFP, CPI và nhận định thị trường.",
                   "🏠 Trang chủ", than))
    # lịch kinh tế — thẻ trên cùng + nút ngày + giờ hiện tại như Investing
    the_lich = ('<nav class="the-lich"><a class="bat" href="/lich-kinh-te/">Lịch kinh tế</a><a href="/cong-cu/lich-nghi-giao-dich/">Ngày nghỉ lễ</a>'
                '<a href="/lich-hop-fed/">Lịch họp Fed</a><a href="/tin/nong-hoi/">Tin nóng hổi</a></nav>')
    than = (f'<h1 style="font-size:24px;margin-bottom:6px">Lịch kinh tế hôm nay · {hom_nay}</h1><p class="nho" style="margin-bottom:6px">Mức ★★★ là tin thường làm vàng và USD biến động mạnh.</p>'
            + the_lich + '<div class="chip-ngay"><a class="bat" href="#hom-nay">Hôm nay</a><a href="#ca-tuan">Cả tuần</a>'
            '<span class="nho dong-ho">Giờ hiện tại: <b id="gio-vn">--:--</b> (GMT+7)</span></div>'
            f'<div id="hom-nay">{bang_lich()}</div>' + muc("Lịch kinh tế cập nhật tự động cả tuần") + '<p class="nho" id="ca-tuan" style="margin-bottom:10px">Kết quả thực tế hiện ngay khi công bố. Giờ hiển thị theo múi giờ máy bạn.</p>'
            f'<div class="tv">{LICH_TV}</div>'
            f'<div class="keo"><h3>Nhận cảnh báo tin mạnh trước giờ công bố</h3><p>Nhóm Telegram nhắc trước các tin NFP, CPI, Fed và kế hoạch vàng mỗi sáng.</p><div class="hai" style="margin-top:12px"><a class="nut tim" href="{NHOM}">Vào nhóm Telegram</a></div></div>'
            '<script>(function(){var g=document.getElementById("gio-vn");function c(){g.textContent=new Date().toLocaleTimeString("vi-VN",{timeZone:"Asia/Ho_Chi_Minh",hour:"2-digit",minute:"2-digit"})}c();setInterval(c,30000)})();</script>')
    ghi("/lich-kinh-te/", trang("/lich-kinh-te/", f"Lịch kinh tế hôm nay {D['lich']['ngay'][8:]}/{D['lich']['ngay'][5:7]} – giờ Việt Nam, NFP, CPI, Fed | {TEN}",
                                "Lịch kinh tế hôm nay theo giờ Việt Nam: giờ công bố, mức quan trọng, số trước đó, dự báo và thực tế của NFP, CPI, lãi suất Fed và các tin ảnh hưởng giá vàng.",
                                "📅 Lịch kinh tế", than))
    # giá vàng
    than = (f'<h1 style="font-size:24px;margin-bottom:6px">Giá vàng XAUUSD trực tiếp</h1><p class="nho" style="margin-bottom:14px">Biểu đồ vàng thế giới (USD/oz) cập nhật liên tục, giờ Việt Nam. Đổi khung thời gian hoặc mã khác ngay trên biểu đồ.</p>'
            f'<div class="tv">{BIEU_DO}</div>' + muc("Tin vàng mới nhất", "/tin/vang/") + ds_tin_anh([b for b in BAI if b["loai"] == "Vàng"] or BAI[:4]))
    ghi("/gia-vang/", trang("/gia-vang/", f"Giá vàng XAUUSD trực tiếp hôm nay – biểu đồ vàng thế giới | {TEN}",
                            "Giá vàng thế giới XAUUSD trực tiếp, biểu đồ nến theo giờ Việt Nam, kèm tin vàng mới nhất và chỉ số DXY.",
                            "🟡 Giá vàng trực tiếp", than))
    # danh sách tin (kiểu "Bản tin tài chính" của Investing)
    ghi("/tin/", trang("/tin/", f"Tin tức vàng, forex, kinh tế mới nhất | {TEN}", "Tổng hợp tin vàng, forex, Fed, lãi suất và kinh tế thế giới mới nhất bằng tiếng Việt.",
                       "📰 Tin tức", '<h1 style="font-size:24px;margin-bottom:6px">Tin tức</h1>' + ds_tin_anh(BAI, TIN)))
    # từng bài — bố cục bài tin Investing: tiêu đề · dòng nguồn/mục/ngày đăng + chia sẻ, cỡ chữ · ảnh · bài · tin liên quan lưới 2 cột
    for b in BAI:
        duong = f'/tin/{b["slug"]}/'
        iso = f'{b["ngay"]}T{b["gio"]}:00+07:00'
        anh_url = f'{WEB}/anh/tin/{ANH[b["slug"]]}'
        ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": b["tieu_de"], "description": b["mo_ta"],
              "datePublished": iso, "dateModified": iso, "inLanguage": "vi", "mainEntityOfPage": WEB + duong,
              "image": [anh_url], "author": {"@type": "Organization", "name": TEN, "url": WEB + "/"},
              "publisher": {"@type": "Organization", "name": TEN, "logo": {"@type": "ImageObject", "url": WEB + "/logo-512.png"}}}
        lq = sorted([x for x in BAI if x is not b], key=lambda x: x["loai"] != b["loai"])[:6]
        ms = MUC_SLUG.get(b["loai"]); hm = f"/tin/{ms}/" if ms else "/tin/"
        u = urllib.parse.quote(WEB + duong, safe="")
        chia = (f'<div class="chia"><a href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener" aria-label="Chia sẻ Facebook" class="fb">f</a>'
                f'<a href="https://t.me/share/url?url={u}&text={urllib.parse.quote(b["tieu_de"])}" target="_blank" rel="noopener" aria-label="Chia sẻ Telegram">{svg("gui", 16)}</a>'
                f'<button type="button" id="chep" aria-label="Chép đường dẫn">{svg("link", 16)}</button>'
                '<button type="button" id="co-chu" aria-label="Đổi cỡ chữ">A<small>A</small></button></div>')
        than = (f'<article class="bai" id="bai"><h1>{e(b["tieu_de"])}</h1>'
                f'<div class="bai-meta"><div class="ai"><b>{TEN} tổng hợp</b><span>Theo {e(ng_bai(b))}</span><a class="muc-bai" href="{hm}">{e(b["loai"])}</a>'
                f'<span>Ngày đăng {b["ngay"][8:]}/{b["ngay"][5:7]}/{b["ngay"][:4]}, {b["gio"]}</span></div>{chia}</div>'
                f'<figure class="anh-bai"><img src="/anh/tin/{ANH[b["slug"]]}" alt="{e(b["tieu_de"])}" width="1200" height="675" fetchpriority="high"><figcaption>Ảnh minh hoạ</figcaption></figure>'
                f'<p class="sapo">{e(b["mo_ta"])}</p>'
                + "".join(f"<p>{e(p)}</p>" for p in b["than"])
                + nguon_html(b.get("nguon"))
                + f'<div class="keo"><h3>Nhận tin nóng + kế hoạch vàng mỗi sáng</h3><p>Vào nhóm Telegram của Bảo Đại để nhận tin như thế này sớm nhất. Đang giao dịch vàng? Nhận lại tới 45$ mỗi lot phí giao dịch.</p>'
                f'<div class="hai" style="margin-top:12px"><a class="nut tim" href="{NHOM}">Vào nhóm Telegram</a><a class="nut vang" href="https://backcomdasan.com/">Nhận hoàn phí</a></div></div>'
                f'</article>' + muc("Tin liên quan", hm) + luoi_tin(lq) + '<a class="xem-het" href="/tin/moi-nhan/">Xem thêm tin tức →</a>' + SAN_HTML
                + f'<script>(function(){{try{{var s="{b["slug"]}",k="xem:"+s;if(sessionStorage.getItem(k))return;sessionStorage.setItem(k,1);'
                f'navigator.sendBeacon&&navigator.sendBeacon("/api/xem",new Blob([JSON.stringify({{slug:s}})],{{type:"application/json"}}))}}catch(e){{}}}})();'
                'document.getElementById("co-chu").onclick=function(){document.getElementById("bai").classList.toggle("chu-to")};'
                'document.getElementById("chep").onclick=function(){var t=this;navigator.clipboard&&navigator.clipboard.writeText(location.href).then(function(){t.classList.add("da");setTimeout(function(){t.classList.remove("da")},1500)})};</script>')
        ghi(duong, trang(duong, f'{b["tieu_de"]} | {TEN}', b["mo_ta"], f'<a href="/tin/">Tin tức</a> › <a href="{hm}">{e(b["loai"])}</a>', than, ld=ld, loai="article",
                         them_dau=f'<meta property="article:published_time" content="{iso}">', anh=anh_url))
    # kiến thức (trang trả lời câu hỏi, kiểu Investing)
    for k in KT:
        duong = f'/{k["slug"]}/'
        bd = f'<div class="tv">{tv("advanced-chart", {"autosize": False, "width": "100%", "height": 460, "symbol": k["ma"], "interval": "60", "timezone": "Asia/Ho_Chi_Minh", "theme": CHU_DE, "style": "1", "locale": "vi_VN", "allow_symbol_change": True, "support_host": "https://www.tradingview.com"})}</div>' if k["ma"] else ""
        noi = "".join(f'<h2 class="muc">{e(h)}</h2>' + "".join(f"<p>{e(p)}</p>" for p in ps) for h, ps in k["muc"])
        lk = ('<h2 class="muc">Công cụ và bài liên quan</h2><div class="kt">' + "".join(f'<a href="{h}">{e(t)}</a>' for h, t in k["lien_ket"]) + "</div>") if k.get("lien_ket") else ""
        hoi = "".join(f"<details open><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in k["hoi"])
        ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in k["hoi"]]}
        hk = (f'<figure class="anh-bai"><img src="/anh/tin/{k["anh"]}" alt="{e(k["h1"])}" width="1200" height="675" fetchpriority="high"><figcaption>Ảnh minh hoạ</figcaption></figure>' if k.get("anh") in TEP_ANH else "")
        ngk = nguon_html(k["nguon"]) if k.get("nguon") else ""
        than = (f'<article class="bai"><span class="nhan">{e(k["nhom"])}</span><h1>{e(k["h1"])}</h1>{hk}<p class="sapo">{e(k["mo_ta"])}</p>{bd}{noi}{ngk}{lk}'
                f'<h2 class="muc">Câu hỏi thường gặp</h2>{hoi}'
                f'<div class="keo"><h3>Theo dõi vàng mỗi ngày cùng Bảo Đại</h3><p>Kế hoạch vàng mỗi sáng trong nhóm Telegram. Giao dịch vàng? Nhận lại tới 45$ mỗi lot phí giao dịch.</p>'
                f'<div class="hai" style="margin-top:12px"><a class="nut tim" href="{NHOM}">Vào nhóm Telegram</a><a class="nut vang" href="https://backcomdasan.com/">Nhận hoàn phí</a></div></div></article>'
                f'<h2 class="muc">Kiến thức khác</h2>{luoi_kt(k)}')
        ghi(duong, trang(duong, f'{k["tieu_de"]} | {TEN}', k["mo_ta"], f'📘 {e(k["nhom"])}', than, ld=ld, loai="article",
                         anh=f'{WEB}/anh/tin/{k["anh"]}' if k.get("anh") in TEP_ANH else None))
    ghi("/kien-thuc/", trang("/kien-thuc/", f"Kiến thức vàng, forex và tin kinh tế cho người mới | {TEN}",
                             "Giải thích dễ hiểu: XAUUSD là gì, NFP, CPI, lịch họp Fed, giờ giao dịch vàng, chỉ số DXY, giá bạc, giá dầu, EUR/USD.",
                             "📘 Kiến thức", f'<h1 style="font-size:24px;margin-bottom:14px">Kiến thức vàng & forex</h1>{luoi_kt()}'))
    # trang giới thiệu / liên hệ / rủi ro / bảo mật (hàng liên kết chân trang kiểu Investing) — chỉ ghi điều có thật
    THONG_TIN = [
     ("/gioi-thieu/", "Giới thiệu GoldStreetVN", "GoldStreetVN là trang tin vàng, forex và lịch kinh tế bằng tiếng Việt của cộng đồng Bảo Đại Trading Academy (Huế).", [
       ("GoldStreetVN là gì", [f"{TEN} là trang tin tiếng Việt về vàng (XAU/USD), ngoại hối, chỉ số USD, lịch kinh tế và các công cụ giao dịch miễn phí, do cộng đồng Bảo Đại Trading Academy ở Huế thực hiện.",
                               "Giờ trên toàn bộ trang là giờ Việt Nam (GMT+7). Giá, biểu đồ, bảng kỹ thuật và lịch cả tuần hiển thị trực tiếp qua TradingView."]),
       ("Cách chúng tôi làm tin", [f"Tin được tổng hợp từ báo và cơ quan phát tin gốc (ví dụ Reuters, Fed, Bộ Lao động Mỹ…), viết lại ngắn gọn bằng tiếng Việt. Cuối mỗi bài ghi rõ “{TEN} tổng hợp · Theo <báo gốc>”.",
                                   "Ảnh trong bài là ảnh minh hoạ từ kho ảnh miễn phí, không phải ảnh hiện trường. Phát hiện sai sót, vui lòng nhắn Telegram @baodai1994 để chúng tôi sửa."]),
       ("Nguồn thu và công khai", [f"{TEN} không phải sàn giao dịch, không nhận và không giữ tiền của bạn. Chúng tôi nhận hoa hồng từ sàn khi bạn mở tài khoản hoàn phí qua link đối tác; một phần hoa hồng được hoàn lại cho bạn theo mỗi lot giao dịch.",
                                   "Nội dung trên trang chỉ để tham khảo, không phải lời khuyên đầu tư."])]),
     ("/lien-he/", "Liên hệ GoldStreetVN", "Liên hệ GoldStreetVN qua Telegram @baodai1994 hoặc nhóm Telegram Bảo Đại Trading Academy.", [
       ("Kênh liên hệ", ["Nhắn trực tiếp: Telegram @baodai1994 (góp ý, báo lỗi tin, hỏi về hoàn phí).",
                         "Nhóm cộng đồng: Telegram Bảo Đại Trading Academy — kế hoạch vàng mỗi sáng và tin nóng.",
                         "Địa chỉ: Huế, Việt Nam."])]),
     ("/canh-bao-rui-ro/", "Cảnh báo rủi ro", "Cảnh báo rủi ro khi giao dịch vàng, forex và CFD có đòn bẩy.", [
       ("Rủi ro khi giao dịch", ["Vàng, forex và CFD là sản phẩm có đòn bẩy: giá biến động nhanh, bạn có thể mất toàn bộ số tiền đã nạp. Phần lớn tài khoản cá nhân giao dịch CFD bị thua lỗ.",
                                "Chỉ giao dịch bằng tiền bạn chấp nhận mất. Hãy hiểu rõ sản phẩm, phí, phí qua đêm và điều kiện của sàn trước khi giao dịch."]),
       ("Về nội dung trên GoldStreetVN", ["Tin tức, nhận định, tín hiệu kỹ thuật và công cụ tính chỉ để tham khảo, không phải lời khuyên đầu tư hay khuyến nghị mua bán.",
                                          "Giá trên trang có thể khác giá tại sàn của bạn. Chúng tôi không chịu trách nhiệm cho quyết định giao dịch dựa trên nội dung của trang.",
                                          "Hãy tự kiểm tra giấy phép và điều khoản của sàn trước khi mở tài khoản, kể cả các sàn có trong mục hoàn phí."])]),
     ("/chinh-sach-bao-mat/", "Chính sách bảo mật", "GoldStreetVN thu thập dữ liệu gì và dùng vào việc gì.", [
       ("Dữ liệu chúng tôi dùng", [f"{TEN} không có tài khoản người dùng và không có biểu mẫu thu thông tin cá nhân.",
                                   "Chúng tôi dùng Google Analytics (qua Google Tag Manager) để thống kê ẩn danh số lượt xem và trang được đọc nhiều.",
                                   "Mục “Phổ biến nhất” chỉ đếm số lượt đọc của từng bài theo ngày; không lưu tên, email hay địa chỉ IP của bạn."]),
       ("Công cụ và nội dung bên thứ ba", ["Các công cụ tính (pip, ký quỹ, lãi lỗ, Fibonacci, pivot…) chạy ngay trên máy bạn, số liệu nhập không gửi đi đâu. Công cụ chuyển đổi tiền tệ đọc tỷ giá từ một dịch vụ tỷ giá công khai.",
                                          "Bảng giá, biểu đồ và lịch kinh tế được tải từ TradingView; TradingView có thể dùng cookie theo chính sách riêng của họ.",
                                          "Khi bấm link sang sàn giao dịch hoặc mạng xã hội, bạn rời GoldStreetVN và theo chính sách của trang đó."])])]
    for duong, td, mo, phan in THONG_TIN:
        noi = "".join(muc(h) + "".join(f"<p>{e(x)}</p>" for x in ps) for h, ps in phan)
        than = (f'<article class="bai"><h1>{e(td)}</h1><p class="sapo">{e(mo)}</p>{noi}'
                f'<div class="hai" style="margin-top:16px"><a class="nut tim" href="{NHOM}" rel="noopener">Nhóm Telegram</a><a class="nut vien" href="{TG}" rel="noopener">Nhắn @baodai1994</a></div></article>')
        ghi(duong, trang(duong, f"{td} | {TEN}", mo, f"ℹ️ {td}", than))
    urls_moi = [x[0] for x in THONG_TIN]
    # sitemap + robots
    hn = D["lich"]["ngay"]
    BAI_SLUG = {b["slug"] for b in BAI}
    urls = ([("/", hn), ("/lich-kinh-te/", hn), ("/gia-vang/", hn), ("/tin/", hn), ("/kien-thuc/", hn)] + [(f'/{k["slug"]}/', hn) for k in KT]
            + [(f'/tin/{b["slug"]}/', b["ngay"]) for b in BAI])
    urls += [(u, hn) for u in trang_them.tao_them(sys.modules[__name__]) + urls_moi]
    # tìm kiếm (ô tìm ở đầu trang, kiểu Investing): chỉ mục tĩnh /tim.json + trang /tim-kiem/ tìm ngay trên máy
    chi_muc = [[f'/tin/{b["slug"]}/', b["tieu_de"], b["loai"], b["mo_ta"]] for b in BAI] + [[d, t, n] for d, (t, n) in TRANG_DS.items() if d[5:-1] not in BAI_SLUG]
    (LEN / "tim.json").write_text(json.dumps(chi_muc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    than = ('<h1 style="font-size:24px;margin-bottom:10px">Tìm kiếm</h1><form class="tim-trang" action="/tim-kiem/"><input id="q" name="q" type="search" placeholder="Ví dụ: vàng, NFP, USD/JPY, tính lãi lỗ…" autofocus><button class="nut vang">Tìm</button></form>'
            '<p class="nho" id="tk-dem" style="margin:10px 0"></p><div id="tk-kq" class="tk-kq"></div>'
            '<script>(function(){var q=new URLSearchParams(location.search).get("q")||"",o=document.getElementById("tk-kq"),d=document.getElementById("tk-dem");document.getElementById("q").value=q;'
            'function bo(s){return(s||"").normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").replace(/đ/g,"d").replace(/Đ/g,"D").toLowerCase()}'
            'if(!q.trim()){d.textContent="Gõ từ cần tìm: tên mã, công cụ, sự kiện hoặc chủ đề tin.";return}'
            'fetch("/tim.json").then(function(r){return r.json()}).then(function(ds){var w=bo(q).split(/\\s+/).filter(Boolean);'
            'var kq=ds.filter(function(x){var c=bo(x[1]+" "+x[2]+" "+(x[3]||"")+" "+x[0]);return w.every(function(k){return c.indexOf(k)>=0})});'
            'd.textContent=kq.length?("Có "+kq.length+" kết quả cho “"+q+"”"):("Không tìm thấy “"+q+"”. Thử từ ngắn hơn, ví dụ: vàng, usd, lịch.");'
            'kq.slice(0,60).forEach(function(x){var a=document.createElement("a");a.href=x[0];a.innerHTML="<span class=nhan></span><b></b><small></small>";'
            'a.querySelector(".nhan").textContent=x[2];a.querySelector("b").textContent=x[1];a.querySelector("small").textContent=x[3]||x[0];o.appendChild(a)})})})();</script>')
    ghi("/tim-kiem/", trang("/tim-kiem/", f"Tìm kiếm tin tức, mã giao dịch, công cụ | {TEN}", "Tìm nhanh tin vàng, forex, mã giao dịch, công cụ tính và kiến thức trên GoldStreetVN.", "🔎 Tìm kiếm", than))
    urls.append(("/tim-kiem/", hn))
    (LEN / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{WEB}{u}</loc><lastmod>{d}</lastmod></url>" for u, d in urls) + "</urlset>\n", encoding="utf-8")
    (LEN / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {WEB}/sitemap.xml\n", encoding="utf-8")
    print("xong:", len(urls), "trang")

if __name__ == "__main__":
    tao()
