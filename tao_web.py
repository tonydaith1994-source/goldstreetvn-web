# VNGoldstreet (goldstreetvn.com) — dựng web tin tức tĩnh từ tin.json vào bd-website/_len
# Chạy: python tao_web.py   (sau đó deploy trong _len bằng wrangler)
import json, html, datetime, pathlib, shutil, sys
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
CHU_DE = "dark"  # giao diện: bố cục Investing, màu tối (anh chọn 4/12/2026)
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

SAN = [  # số hoàn phí đã kiểm (anh chốt), link đối tác giống backcomdasan.com
    ("Exness", "/anh/Exness.png", "8$", "https://one.toexness.com/a/qk5h0ao8tt"),
    ("VT Markets", "/anh/VT-Markets.png", "25$", "https://www.vn-vtmarkets.com/trade-now/?affid=28908705"),
    ("StarTrader", "/anh/Star-Trader.png", "20$", "https://www.startrader.com/vn/live-account/?affid=MzA0MDA4&ibpRebateCode=MzA0MDA4U1QxMDE0OQ=="),
    ("ThinkMarkets", "/anh/ThinkMarkets.png", "20$", "https://portal.thinkvina.com/account/individual/?pid=292596&type=1&cid=0"),
    ("GTC", "/anh/KGTC.png", "30$", "https://web.mygtc.app/login/register?ref=bE97tavw")]
SAN_HTML = ('<h2 class="muc">Sàn có hoàn phí khi giao dịch vàng</h2><div class="san-luoi">'
    + "".join(f'<div class="san"><div class="san-logo"><img src="{a}" alt="{t}" loading="lazy"></div><b>{t}</b>'
              f'<div class="san-hp">Hoàn phí <strong>{h}</strong>/lot vàng</div>'
              f'<a class="nut vang" href="{l}" rel="sponsored noopener" target="_blank">Mở tài khoản</a>'
              f'<a class="san-xem" href="https://backcomdasan.com/">Xem cách nhận hoàn phí</a></div>' for t, a, h, l in SAN)
    + '</div><p class="nho san-rr">Mở tài khoản qua link đối tác để nhận lại một phần phí giao dịch (tối đa 45$/lot tuỳ loại tài khoản; link hoàn cao hơn thì spread cao hơn). '
      'Chúng tôi nhận hoa hồng từ sàn. Forex/CFD có đòn bẩy, phần lớn tài khoản cá nhân thua lỗ; hãy tự kiểm tra giấy phép và điều khoản của sàn. Không phải lời khuyên đầu tư.</p>')

def cot_phai():
    return f"""<div class="cot-phai">
<div><h3>Giá thị trường trực tiếp</h3>{GIA_THI_TRUONG}</div>
<div><h3>Kế hoạch giao dịch vàng mỗi sáng</h3><p>Bảo Đại chia sẻ nhận định XAUUSD hằng ngày và cập nhật tin nóng trong nhóm Telegram.</p><a class="nut tim" href="{NHOM}" rel="noopener">Vào nhóm Telegram</a><a class="nut vien" href="{TG}" rel="noopener">Nhắn @baodai1994</a></div>
<div><h3>Giao dịch vàng? Nhận lại phí mỗi ngày</h3><p>Hoàn phí trên Exness, VT Markets, StarTrader, ThinkMarkets, GTC — tối đa 45$/lot vàng.</p><a class="nut vang" href="https://backcomdasan.com/">Xem mức hoàn phí</a><a class="nut vien" href="{HP}" rel="noopener">Backcom Automatic</a></div>
</div>"""

def trang(duong, tieu_de, mo_ta, tieu_de_dau, than, ld=None, phai=True, loai="website", them_dau=""):
    url = WEB + duong
    menu = trang_them.menu_html(duong)
    MENU_PHU = "".join(f'<a href="{h}">{t}</a>' for h, t in trang_them.menu_phu(duong))
    lds = [{"@context": "https://schema.org", "@type": "WebSite", "name": TEN, "alternateName": ["Gold Street VN", "Vietnam Gold Street", "goldstreetvn.com"], "url": WEB + "/"}] if duong == "/" else []
    if ld: lds.append(ld)
    ldt = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    xac_minh = '<meta name="google-site-verification" content="ko3tOxaEz_a-BtkzqwHNhpAwK58ObVHqKEFnhykgKCY" />\n' if duong == "/" else ""
    noi = f'<div class="trong"><div>{than}</div>{cot_phai()}</div>' if phai else f'<div class="trong" style="grid-template-columns:1fr">{than}</div>'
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
<meta property="og:site_name" content="{TEN}"><meta property="og:type" content="{loai}"><meta property="og:title" content="{e(tieu_de)}"><meta property="og:description" content="{e(mo_ta)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{WEB}/logo-512.png"><meta property="og:locale" content="vi_VN">
<meta name="theme-color" content="#0f1520">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>{CSS}</style>{them_dau}{ldt}
</head>
<body><div class="khung">
<aside><a class="logo" href="/"><img src="/logo-192.png" alt="{TEN}"><span>Gold<b>Street</b>VN</span></a>
<nav class="menu">{menu}</nav>
<div class="ben-them"><a class="nut tim" href="{NHOM}" rel="noopener">Nhóm Telegram</a><a class="nut vang" href="https://backcomdasan.com/">Nhận hoàn phí</a>
<p class="ben-nho">Tin vàng, forex, lịch kinh tế bằng tiếng Việt. Giờ trên web là giờ Việt Nam (GMT+7).</p></div></aside>
<div class="giua"><nav class="menu-phu">{MENU_PHU}</nav><div class="bang-gia">{BANG_GIA}</div>
<div class="dau">{tieu_de_dau}</div>
{noi}
<footer><p class="rr">Cảnh báo rủi ro: vàng, forex và CFD có đòn bẩy, bạn có thể mất toàn bộ vốn. Tin tức và nhận định trên {TEN} chỉ để tham khảo, không phải lời khuyên đầu tư.</p>
<p>{TEN} là trang tin của cộng đồng Bảo Đại Trading Academy. Tin do {TEN} biên tập, chỉ để tham khảo. Giá và lịch kinh tế hiển thị qua TradingView.</p>
<p>Công khai: chúng tôi nhận hoa hồng từ sàn khi bạn đăng ký hoàn phí qua link đối tác; chúng tôi không phải sàn giao dịch, không giữ tiền của bạn. Liên hệ: Telegram @baodai1994 · Huế, Việt Nam.</p>
<p>Hoàn phí giao dịch: <a href="https://backcomautomatic.com/" style="text-decoration:underline">Backcom Automatic</a> · <a href="https://backcomdasan.com/" style="text-decoration:underline">backcomdasan.com</a> · <a href="/nha-moi-gioi/" style="text-decoration:underline">Sàn có hoàn phí</a></p>
<p>© 2026 {TEN}</p></footer>
</div></div></body></html>"""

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

# Nguồn bài: chỉ ghi NƠI PHÁT RA TIN GỐC (Reuters, Fed, BLS…), bài đứng tên GoldStreetVN tổng hợp.
# Trang tổng hợp lại (Investing, VNWallStreet, CafeF, Vietstock, Telegram) KHÔNG BAO GIỜ hiện tên.
CAM_NGUON = ("investing", "wallstreet", "wall street", "vnws", "t.me", "telegram", "cafef", "vietstock")
def nguon_html(ng):
    ds = ng if isinstance(ng, list) else ([{"ten": x.strip()} for x in ng.split(",")] if ng else [])
    ok = []
    for x in ds:
        x = x if isinstance(x, dict) else {"ten": str(x)}
        ten, url = (x.get("ten") or "").strip(), (x.get("url") or "").strip()
        if not ten or any(c in (ten + " " + url).lower() for c in CAM_NGUON):
            continue
        ok.append(f'<a href="{e(url)}" rel="nofollow noopener" target="_blank">{e(ten)}</a>' if url.startswith("http") else e(ten))
    theo = f" · Theo {', '.join(ok)}" if ok else ""
    return f'<div class="nguon"><b>{TEN} tổng hợp</b>{theo}</div>'

def the_bai(b):
    return (f'<a class="the-bai" href="/tin/{b["slug"]}/"><span class="nhan">{e(b["loai"])}</span><span class="nho">{b["gio"]} · {b["ngay"][8:]}/{b["ngay"][5:7]}</span>'
            f'<h2>{e(b["tieu_de"])}</h2><p>{e(b["mo_ta"])}</p></a>')

def dong_tin():
    out, ngay = [], None
    for t in TIN:
        if t["ngay"] != ngay:
            ngay = t["ngay"]; out.append(f'<div class="ngay">{ngay_vn(ngay)}</div>')
        doc = f'<a class="doc" href="/tin/{t["tin"]}/">Đọc tiếp →</a>' if t.get("tin") else ""
        out.append(f'<div class="tin{" nong" if t["nong"] else ""}"><span class="gio">{t["gio"]}</span><div><span class="chu">{e(t["chu"])}</span>{doc}</div></div>')
    return "".join(out)

def bang_lich(ngan=False):
    L = D["lich"]
    rows = []
    for m in L["muc"]:
        if ngan and m["sao"] < 3: continue
        sao = "★" * m["sao"] + f'<span>{"★" * (3 - m["sao"])}</span>'
        rows.append(f'<tr><td>{m["gio"]}</td><td>{m["co"]} {m["nuoc"]}</td><td>{e(m["su_kien"])}</td><td class="sao">{sao}</td>'
                    f'<td class="so">{m["truoc"] or "–"}</td><td class="so">{m["du_bao"] or "–"}</td><td class="so tt">{m["thuc_te"] or "–"}</td></tr>')
    return ('<div style="overflow-x:auto"><table><thead><tr><th>Giờ VN</th><th>Tiền tệ</th><th>Sự kiện</th><th>Mức</th><th style="text-align:right">Trước đó</th><th style="text-align:right">Dự báo</th><th style="text-align:right">Thực tế</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table></div>")

def tao():
    if not (LEN / "logo-512.png").exists():  # logo đã có ⇒ giữ nguyên (máy đám mây không có font Windows)
        ve_bieu_tuong()
    hom_nay = ngay_vn(D["lich"]["ngay"])
    # trang chủ
    than = (f'<h2 class="muc" style="margin-top:0">Thị trường</h2><div class="tv">{THI_TRUONG}</div><h2 class="muc">Tin nổi bật</h2>{the_bai(BAI[0])}{the_bai(BAI[1])}{SAN_HTML}'
            f'<h2 class="muc">Sự kiện quan trọng hôm nay · {hom_nay}</h2>{bang_lich(ngan=True)}<p class="nho" style="margin-top:8px"><a href="/lich-kinh-te/" style="color:var(--vang)">Xem đủ lịch kinh tế →</a></p>'
            f'<h2 class="muc">Tin nhanh</h2>{dong_tin()}'
            f'<h2 class="muc">Bài mới</h2>{"".join(the_bai(b) for b in BAI[2:])}<h2 class="muc">Kiến thức cho người mới</h2>{luoi_kt()}')
    ghi("/", trang("/", f"{TEN} – Tin vàng, forex, giá vàng XAUUSD và lịch kinh tế hôm nay",
                   "Tin vàng và forex nhanh bằng tiếng Việt: giá vàng XAUUSD trực tiếp, chỉ số DXY, lịch kinh tế hôm nay theo giờ Việt Nam, tin Fed, NFP, CPI và nhận định thị trường.",
                   "🏠 Trang chủ", than))
    # lịch kinh tế
    than = (f'<h1 style="font-size:24px;margin-bottom:6px">Lịch kinh tế hôm nay · {hom_nay}</h1><p class="nho" style="margin-bottom:14px">Giờ Việt Nam (GMT+7). Mức ★★★ là tin thường làm vàng và USD biến động mạnh.</p>'
            f'{bang_lich()}<h2 class="muc">Lịch kinh tế cập nhật tự động cả tuần</h2><p class="nho" style="margin-bottom:10px">Kết quả thực tế hiện ngay khi công bố. Giờ hiển thị theo múi giờ máy bạn.</p><div class="tv">{LICH_TV}</div>'
            f'<div class="keo"><h3>Nhận cảnh báo tin mạnh trước giờ công bố</h3><p>Nhóm Telegram nhắc trước các tin NFP, CPI, Fed và kế hoạch vàng mỗi sáng.</p><div class="hai" style="margin-top:12px"><a class="nut tim" href="{NHOM}">Vào nhóm Telegram</a></div></div>')
    ghi("/lich-kinh-te/", trang("/lich-kinh-te/", f"Lịch kinh tế hôm nay {D['lich']['ngay'][8:]}/{D['lich']['ngay'][5:7]} – giờ Việt Nam, NFP, CPI, Fed | {TEN}",
                                "Lịch kinh tế hôm nay theo giờ Việt Nam: giờ công bố, mức quan trọng, số trước đó, dự báo và thực tế của NFP, CPI, lãi suất Fed và các tin ảnh hưởng giá vàng.",
                                "📅 Lịch kinh tế", than))
    # giá vàng
    than = (f'<h1 style="font-size:24px;margin-bottom:6px">Giá vàng XAUUSD trực tiếp</h1><p class="nho" style="margin-bottom:14px">Biểu đồ vàng thế giới (USD/oz) cập nhật liên tục, giờ Việt Nam. Đổi khung thời gian hoặc mã khác ngay trên biểu đồ.</p>'
            f'<div class="tv">{BIEU_DO}</div><h2 class="muc">Tin vàng mới nhất</h2>{"".join(the_bai(b) for b in BAI if b["loai"] == "Vàng")}')
    ghi("/gia-vang/", trang("/gia-vang/", f"Giá vàng XAUUSD trực tiếp hôm nay – biểu đồ vàng thế giới | {TEN}",
                            "Giá vàng thế giới XAUUSD trực tiếp, biểu đồ nến theo giờ Việt Nam, kèm tin vàng mới nhất và chỉ số DXY.",
                            "🟡 Giá vàng trực tiếp", than))
    # danh sách tin
    ghi("/tin/", trang("/tin/", f"Tin tức vàng, forex, kinh tế mới nhất | {TEN}", "Tổng hợp tin vàng, forex, Fed, lãi suất và kinh tế thế giới mới nhất bằng tiếng Việt.",
                       "📰 Tin tức", "".join(the_bai(b) for b in BAI)))
    # từng bài
    for b in BAI:
        duong = f'/tin/{b["slug"]}/'
        iso = f'{b["ngay"]}T{b["gio"]}:00+07:00'
        ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": b["tieu_de"], "description": b["mo_ta"],
              "datePublished": iso, "dateModified": iso, "inLanguage": "vi", "mainEntityOfPage": WEB + duong,
              "image": [WEB + "/logo-512.png"], "author": {"@type": "Organization", "name": TEN, "url": WEB + "/"},
              "publisher": {"@type": "Organization", "name": TEN, "logo": {"@type": "ImageObject", "url": WEB + "/logo-512.png"}}}
        khac = "".join(the_bai(x) for x in BAI if x is not b)[:100000]
        than = (f'<article class="bai"><span class="nhan">{e(b["loai"])}</span><span class="nho">{ngay_vn(b["ngay"])} · {b["gio"]} (giờ VN)</span>'
                f'<h1>{e(b["tieu_de"])}</h1><p class="sapo">{e(b["mo_ta"])}</p>'
                + "".join(f"<p>{e(p)}</p>" for p in b["than"])
                + nguon_html(b.get("nguon"))
                + f'<div class="keo"><h3>Nhận tin nóng + kế hoạch vàng mỗi sáng</h3><p>Vào nhóm Telegram của Bảo Đại để nhận tin như thế này sớm nhất. Đang giao dịch vàng? Nhận lại tới 45$ mỗi lot phí giao dịch.</p>'
                f'<div class="hai" style="margin-top:12px"><a class="nut tim" href="{NHOM}">Vào nhóm Telegram</a><a class="nut vang" href="https://backcomdasan.com/">Nhận hoàn phí</a></div></div>'
                f'</article>{SAN_HTML}<h2 class="muc">Tin khác</h2>{khac}')
        ghi(duong, trang(duong, f'{b["tieu_de"]} | {TEN}', b["mo_ta"], f'📰 {e(b["loai"])}', than, ld=ld, loai="article",
                         them_dau=f'<meta property="article:published_time" content="{iso}">'))
    # kiến thức (trang trả lời câu hỏi, kiểu Investing)
    for k in KT:
        duong = f'/{k["slug"]}/'
        bd = f'<div class="tv">{tv("advanced-chart", {"autosize": False, "width": "100%", "height": 460, "symbol": k["ma"], "interval": "60", "timezone": "Asia/Ho_Chi_Minh", "theme": CHU_DE, "style": "1", "locale": "vi_VN", "allow_symbol_change": True, "support_host": "https://www.tradingview.com"})}</div>' if k["ma"] else ""
        noi = "".join(f'<h2 class="muc">{e(h)}</h2>' + "".join(f"<p>{e(p)}</p>" for p in ps) for h, ps in k["muc"])
        lk = ('<h2 class="muc">Công cụ và bài liên quan</h2><div class="kt">' + "".join(f'<a href="{h}">{e(t)}</a>' for h, t in k["lien_ket"]) + "</div>") if k.get("lien_ket") else ""
        hoi = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in k["hoi"])
        ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in k["hoi"]]}
        than = (f'<article class="bai"><span class="nhan">{e(k["nhom"])}</span><h1>{e(k["h1"])}</h1><p class="sapo">{e(k["mo_ta"])}</p>{bd}{noi}{lk}'
                f'<h2 class="muc">Câu hỏi thường gặp</h2>{hoi}'
                f'<div class="keo"><h3>Theo dõi vàng mỗi ngày cùng Bảo Đại</h3><p>Kế hoạch vàng mỗi sáng trong nhóm Telegram. Giao dịch vàng? Nhận lại tới 45$ mỗi lot phí giao dịch.</p>'
                f'<div class="hai" style="margin-top:12px"><a class="nut tim" href="{NHOM}">Vào nhóm Telegram</a><a class="nut vang" href="https://backcomdasan.com/">Nhận hoàn phí</a></div></div></article>'
                f'<h2 class="muc">Kiến thức khác</h2>{luoi_kt(k)}')
        ghi(duong, trang(duong, f'{k["tieu_de"]} | {TEN}', k["mo_ta"], f'📘 {e(k["nhom"])}', than, ld=ld, loai="article"))
    ghi("/kien-thuc/", trang("/kien-thuc/", f"Kiến thức vàng, forex và tin kinh tế cho người mới | {TEN}",
                             "Giải thích dễ hiểu: XAUUSD là gì, NFP, CPI, lịch họp Fed, giờ giao dịch vàng, chỉ số DXY, giá bạc, giá dầu, EUR/USD.",
                             "📘 Kiến thức", f'<h1 style="font-size:24px;margin-bottom:14px">Kiến thức vàng & forex</h1>{luoi_kt()}'))
    # sitemap + robots
    hn = D["lich"]["ngay"]
    urls = ([("/", hn), ("/lich-kinh-te/", hn), ("/gia-vang/", hn), ("/tin/", hn), ("/kien-thuc/", hn)] + [(f'/{k["slug"]}/', hn) for k in KT]
            + [(f'/tin/{b["slug"]}/', b["ngay"]) for b in BAI])
    urls += [(u, hn) for u in trang_them.tao_them(sys.modules[__name__])]
    (LEN / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{WEB}{u}</loc><lastmod>{d}</lastmod></url>" for u, d in urls) + "</urlset>\n", encoding="utf-8")
    (LEN / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {WEB}/sitemap.xml\n", encoding="utf-8")
    print("xong:", len(urls), "trang")

if __name__ == "__main__":
    tao()
