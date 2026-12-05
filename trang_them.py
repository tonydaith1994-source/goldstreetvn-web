# GoldStreetVN — các mục "bao phủ giống vn.investing.com" (anh Bảo Đại 4/12/2026):
# thị trường + trang từng mã, kỹ thuật, công cụ tự tính, phân tích, nhà môi giới, tin theo mục, menu 2–3 tầng.
# Được tao_web.py gọi: MENU (import lúc đầu) + tao_them(w) (lúc dựng, w = module tao_web). Không đụng tin.json.
import json, html, datetime, pathlib, unicodedata, re

GOC = pathlib.Path(__file__).parent
KT = json.loads((GOC / "kien_thuc.json").read_text(encoding="utf-8-sig"))
e = lambda s: html.escape(s, quote=True)

def khong_dau(s):
    s = s.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

# ---------- dữ liệu thị trường (mã TradingView dùng được trong widget miễn phí) ----------
# nhóm: (slug, tên mục, h1 mẫu, loại tin liên quan, đoạn chung, câu hỏi chung, trang có sẵn, danh sách mã)
# mã: (slug, mã TV, tên ngắn, tên đầy đủ, một câu giới thiệu riêng)
NHOM = [
 ("tien-te", "Tiền tệ", "Tỷ giá {t} hôm nay", "Forex",
  ["Tỷ giá trên trang là giá thị trường quốc tế (liên ngân hàng/CFD), chạy liên tục 24 giờ từ sáng thứ Hai đến rạng sáng thứ Bảy giờ Việt Nam.",
   "Các yếu tố thường làm tỷ giá biến động: chênh lệch lãi suất giữa hai ngân hàng trung ương, số liệu lạm phát (CPI), việc làm (NFP), tăng trưởng GDP và tâm lý rủi ro của thị trường.",
   "Đồng USD mạnh lên thường gây áp lực lên giá vàng vì vàng được định giá bằng USD; vì vậy người giao dịch vàng hay theo dõi cùng lúc chỉ số DXY và các cặp tiền chính."],
  [("Thị trường ngoại hối mở cửa lúc nào?", "Thị trường ngoại hối giao dịch 24 giờ, từ khoảng 4–5 giờ sáng thứ Hai đến khoảng 4–5 giờ sáng thứ Bảy (giờ Việt Nam), tuỳ mùa hè/mùa đông và tuỳ sàn."),
   ("Tỷ giá trên trang có giống giá ngân hàng Việt Nam không?", "Không hoàn toàn. Đây là giá thị trường quốc tế; giá mua bán tại ngân hàng Việt Nam có thêm chênh lệch và theo tỷ giá trung tâm của Ngân hàng Nhà nước.")],
  [("/ty-gia-eurusd/", "EUR/USD"), ("/chi-so-dxy-la-gi/", "Chỉ số DXY")],
  [("usd-jpy", "FX:USDJPY", "USD/JPY", "Đô la Mỹ – Yên Nhật", "USD/JPY là cặp tiền giao dịch nhiều thứ hai thế giới, rất nhạy với chênh lệch lãi suất giữa Fed và Ngân hàng Trung ương Nhật Bản (BoJ) cùng lợi suất trái phiếu Mỹ."),
   ("gbp-usd", "FX:GBPUSD", "GBP/USD", "Bảng Anh – Đô la Mỹ", "GBP/USD (biệt danh Cable) phản ánh tương quan kinh tế Anh – Mỹ; biến động mạnh quanh các quyết định của Ngân hàng Trung ương Anh (BoE) và số liệu lạm phát Anh."),
   ("aud-usd", "FX:AUDUSD", "AUD/USD", "Đô la Úc – Đô la Mỹ", "AUD/USD là đồng tiền hàng hoá: gắn với giá quặng sắt, than, vàng và nhu cầu của Trung Quốc, cùng chính sách lãi suất của Ngân hàng Dự trữ Úc (RBA)."),
   ("usd-cad", "FX:USDCAD", "USD/CAD", "Đô la Mỹ – Đô la Canada", "USD/CAD (biệt danh Loonie) chịu ảnh hưởng lớn từ giá dầu vì Canada là nước xuất khẩu dầu, cùng chính sách của Ngân hàng Trung ương Canada (BoC)."),
   ("usd-chf", "FX:USDCHF", "USD/CHF", "Đô la Mỹ – Franc Thuỵ Sĩ", "Franc Thuỵ Sĩ là đồng tiền trú ẩn an toàn; USD/CHF thường giảm khi thị trường lo ngại rủi ro, giống cách dòng tiền tìm đến vàng."),
   ("nzd-usd", "FX:NZDUSD", "NZD/USD", "Đô la New Zealand – Đô la Mỹ", "NZD/USD (Kiwi) gắn với xuất khẩu nông sản, sữa của New Zealand và quyết định lãi suất của Ngân hàng Dự trữ New Zealand (RBNZ)."),
   ("eur-jpy", "FX:EURJPY", "EUR/JPY", "Euro – Yên Nhật", "EUR/JPY là cặp chéo phổ biến, thể hiện chênh lệch chính sách giữa Ngân hàng Trung ương châu Âu (ECB) và BoJ, hay được dùng đo khẩu vị rủi ro."),
   ("gbp-jpy", "FX:GBPJPY", "GBP/JPY", "Bảng Anh – Yên Nhật", "GBP/JPY nổi tiếng biến động mạnh trong ngày, nên được nhiều người giao dịch ngắn hạn theo dõi; rủi ro cũng cao tương ứng."),
   ("eur-gbp", "FX:EURGBP", "EUR/GBP", "Euro – Bảng Anh", "EUR/GBP thường dao động hẹp hơn các cặp khác vì hai nền kinh tế gắn chặt với nhau; biến động khi ECB và BoE đi khác hướng."),
   ("aud-jpy", "FX:AUDJPY", "AUD/JPY", "Đô la Úc – Yên Nhật", "AUD/JPY được xem là thước đo tâm lý rủi ro: thường tăng khi thị trường lạc quan và giảm mạnh khi nhà đầu tư tìm nơi trú ẩn."),
   ("eur-chf", "FX:EURCHF", "EUR/CHF", "Euro – Franc Thuỵ Sĩ", "EUR/CHF chịu ảnh hưởng của Ngân hàng Quốc gia Thuỵ Sĩ (SNB), vốn từng can thiệp để giữ franc không tăng quá mạnh."),
   ("usd-vnd", "FX_IDC:USDVND", "USD/VND", "Đô la Mỹ – Việt Nam Đồng", "USD/VND trên trang là tỷ giá thị trường quốc tế tham khảo; tỷ giá tại ngân hàng Việt Nam được điều hành theo tỷ giá trung tâm và biên độ của Ngân hàng Nhà nước."),
   ("eur-vnd", "FX_IDC:EURVND", "EUR/VND", "Euro – Việt Nam Đồng", "EUR/VND cho biết một euro đổi được bao nhiêu đồng Việt Nam theo giá quốc tế tham khảo, hữu ích khi tính chi phí nhập khẩu, du lịch, du học châu Âu."),
   ("jpy-vnd", "FX_IDC:JPYVND", "JPY/VND", "Yên Nhật – Việt Nam Đồng", "JPY/VND được nhiều người lao động, du học sinh tại Nhật quan tâm khi chuyển tiền về Việt Nam."),
   ("usd-cny", "FX_IDC:USDCNY", "USD/CNY", "Đô la Mỹ – Nhân dân tệ", "USD/CNY phản ánh chính sách tỷ giá của Ngân hàng Nhân dân Trung Quốc (PBoC); biến động của nhân dân tệ ảnh hưởng tới thương mại Việt – Trung."),
   ("usd-krw", "FX_IDC:USDKRW", "USD/KRW", "Đô la Mỹ – Won Hàn Quốc", "USD/KRW thường biến động theo xuất khẩu chip, ô tô của Hàn Quốc và dòng vốn ngoại vào chứng khoán châu Á."),
   ("usd-sgd", "FX_IDC:USDSGD", "USD/SGD", "Đô la Mỹ – Đô la Singapore", "Singapore điều hành tiền tệ bằng tỷ giá thay vì lãi suất, nên USD/SGD thường ổn định hơn nhiều cặp tiền châu Á khác."),
   ("usd-thb", "FX_IDC:USDTHB", "USD/THB", "Đô la Mỹ – Baht Thái", "USD/THB gắn với du lịch và xuất khẩu của Thái Lan; baht còn nhạy với giá vàng vì người Thái mua bán vàng nhiều.")]),
 ("hang-hoa", "Hàng hoá", "Giá {t} hôm nay", "Vàng",
  ["Giá hàng hoá trên trang là giá thị trường quốc tế dạng CFD/giao ngay, tính bằng USD, cập nhật liên tục trong giờ giao dịch.",
   "Giá hàng hoá phụ thuộc cung – cầu thực tế (sản lượng, tồn kho, thời tiết, địa chính trị) và sức mạnh đồng USD; USD yếu thường giúp hàng hoá định giá bằng USD tăng.",
   "Kim loại quý như vàng, bạc, bạch kim thường đi cùng hướng ở xu hướng lớn; dầu tăng mạnh có thể đẩy kỳ vọng lạm phát, gián tiếp ảnh hưởng tới vàng."],
  [("Giá hàng hoá trên trang tính theo đơn vị nào?", "Theo đơn vị quốc tế bằng USD: kim loại quý tính theo ounce (oz), dầu theo thùng, nông sản theo giạ (bushel) hoặc pound tuỳ mặt hàng."),
   ("Giá này có phải giá mua bán trong nước không?", "Không. Đây là giá thế giới tham khảo, chưa gồm thuế, phí, chênh lệch mua – bán của cửa hàng hay công ty trong nước.")],
  [("/gia-vang/", "Vàng XAU/USD"), ("/gia-bac-hom-nay/", "Bạc"), ("/gia-dau-hom-nay/", "Dầu WTI")],
  [("bach-kim", "OANDA:XPTUSD", "Bạch kim", "Bạch kim (Platinum) XPT/USD", "Bạch kim là kim loại quý dùng nhiều trong bộ xúc tác khí thải ô tô và trang sức; nguồn cung tập trung ở Nam Phi và Nga."),
   ("palladium", "OANDA:XPDUSD", "Palladium", "Palladium XPD/USD", "Palladium chủ yếu dùng trong bộ xúc tác xe xăng; giá rất nhạy với nguồn cung từ Nga và nhu cầu ô tô."),
   ("dong", "OANDA:XCUUSD", "Đồng", "Đồng (Copper)", "Đồng được gọi là 'tiến sĩ đồng' vì giá thường phản ánh sức khoẻ sản xuất, xây dựng toàn cầu, đặc biệt là Trung Quốc."),
   ("dau-brent", "TVC:UKOIL", "Dầu Brent", "Dầu thô Brent", "Dầu Brent là giá dầu chuẩn của châu Âu và phần lớn thị trường quốc tế; chịu ảnh hưởng từ quyết định sản lượng của OPEC+ và căng thẳng Trung Đông."),
   ("khi-tu-nhien", "OANDA:NATGASUSD", "Khí tự nhiên", "Khí tự nhiên (Natural Gas)", "Giá khí tự nhiên biến động rất mạnh theo thời tiết, mức tồn kho hằng tuần ở Mỹ và xuất khẩu khí hoá lỏng (LNG)."),
   ("lua-mi", "OANDA:WHEATUSD", "Lúa mì", "Lúa mì (Wheat)", "Giá lúa mì phụ thuộc mùa vụ ở Mỹ, Nga, Ukraine, Úc và thời tiết; xung đột ở Biển Đen từng làm giá biến động lớn."),
   ("ngo", "OANDA:CORNUSD", "Ngô", "Ngô (Corn)", "Ngô dùng làm thức ăn chăn nuôi và nhiên liệu ethanol; giá theo báo cáo mùa vụ của Bộ Nông nghiệp Mỹ (USDA)."),
   ("dau-tuong", "OANDA:SOYBNUSD", "Đậu tương", "Đậu tương (Soybean)", "Đậu tương gắn với nhu cầu nhập khẩu của Trung Quốc và mùa vụ ở Mỹ, Brazil; là nguyên liệu thức ăn chăn nuôi quan trọng của Việt Nam."),
   ("duong", "OANDA:SUGARUSD", "Đường", "Đường (Sugar)", "Giá đường phụ thuộc sản lượng mía của Brazil, Ấn Độ, Thái Lan và lượng mía dùng làm ethanol.")]),
 ("chi-so", "Chỉ số", "Chỉ số {t} hôm nay", "Thị trường",
  ["Chỉ số chứng khoán đo sức khoẻ chung của một nhóm cổ phiếu lớn; giá trên trang là giá CFD/chỉ số tham khảo, cập nhật trong giờ giao dịch.",
   "Chỉ số chịu tác động của lợi nhuận doanh nghiệp, lãi suất, số liệu kinh tế và tâm lý rủi ro. Lãi suất giảm thường hỗ trợ chứng khoán.",
   "Khi chứng khoán Mỹ giảm mạnh, dòng tiền đôi khi tìm đến tài sản trú ẩn như vàng, yên Nhật, franc Thuỵ Sĩ; nhưng trong các đợt bán tháo lớn, vàng cũng có thể bị bán để bù ký quỹ."],
  [("Chỉ số chứng khoán có giao dịch trực tiếp được không?", "Bản thân chỉ số không mua bán trực tiếp; nhà đầu tư dùng quỹ ETF, hợp đồng tương lai hoặc CFD mô phỏng chỉ số. CFD có đòn bẩy, rủi ro cao."),
   ("Vì sao giá chỉ số trên trang có lúc khác bảng điện?", "Trang hiển thị giá CFD/chỉ số tham khảo từ TradingView, có thể chạy cả ngoài giờ sàn chính nên chênh với giá đóng cửa chính thức.")],
  [],
  [("sp-500", "FOREXCOM:SPXUSD", "S&P 500", "Chỉ số S&P 500", "S&P 500 gồm khoảng 500 công ty lớn nhất niêm yết ở Mỹ, là thước đo phổ biến nhất của chứng khoán Mỹ."),
   ("nasdaq-100", "FOREXCOM:NSXUSD", "Nasdaq 100", "Chỉ số Nasdaq 100", "Nasdaq 100 gồm 100 công ty phi tài chính lớn nhất sàn Nasdaq, nặng về công nghệ như Apple, Microsoft, Nvidia."),
   ("dow-jones", "FOREXCOM:DJI", "Dow Jones", "Chỉ số Dow Jones (US30)", "Dow Jones gồm 30 công ty lớn của Mỹ, tính theo giá cổ phiếu; dân giao dịch CFD hay gọi là US30."),
   ("vix", "FRED:VIXCLS", "VIX", "Chỉ số sợ hãi VIX", "Số liệu VIX trên trang là giá đóng cửa theo ngày (nguồn FRED). VIX đo mức biến động kỳ vọng của S&P 500 trong 30 ngày; VIX tăng vọt thường đi kèm hoảng loạn trên thị trường."),
   ("nikkei-225", "OANDA:JP225USD", "Nikkei 225", "Chỉ số Nikkei 225 (Nhật Bản)", "Nikkei 225 là chỉ số chính của chứng khoán Nhật, thường đi ngược với đồng yên: yên yếu hỗ trợ doanh nghiệp xuất khẩu."),
   ("dax", "OANDA:DE30EUR", "DAX", "Chỉ số DAX 40 (Đức)", "DAX gồm 40 công ty lớn nhất nước Đức, đại diện cho chứng khoán châu Âu."),
   ("ftse-100", "OANDA:UK100GBP", "FTSE 100", "Chỉ số FTSE 100 (Anh)", "FTSE 100 gồm 100 công ty lớn nhất sàn London, có nhiều doanh nghiệp năng lượng, khai khoáng."),
   ("hang-seng", "OANDA:HK33HKD", "Hang Seng", "Chỉ số Hang Seng (Hồng Kông)", "Hang Seng phản ánh chứng khoán Hồng Kông, chịu ảnh hưởng lớn từ kinh tế và chính sách của Trung Quốc."),
   ("china-a50", "OANDA:CN50USD", "China A50", "Chỉ số FTSE China A50", "China A50 gồm 50 cổ phiếu loại A lớn nhất Trung Quốc đại lục.")]),
 ("co-phieu", "Cổ phiếu", "Giá cổ phiếu {t} hôm nay", "Thị trường",
  ["Giá cổ phiếu trên trang lấy từ TradingView, có thể trễ theo quy định của từng sàn. Hồ sơ doanh nghiệp và số liệu tài chính do TradingView cung cấp.",
   "Giá cổ phiếu phụ thuộc kết quả kinh doanh, triển vọng ngành, lãi suất và dòng tiền chung của thị trường.",
   "Cổ phiếu là tài sản rủi ro; khi thị trường hoảng loạn, nhà đầu tư thường chuyển bớt sang tài sản an toàn như vàng hoặc trái phiếu chính phủ."],
  [("Giá cổ phiếu trên trang có thời gian thực không?", "Tuỳ sàn: một số sàn hiển thị trễ khoảng 15 phút theo quy định cấp dữ liệu. Hãy đối chiếu với công ty chứng khoán trước khi đặt lệnh."),
   ("GoldStreetVN có khuyên mua cổ phiếu này không?", "Không. Trang chỉ hiển thị dữ liệu và kiến thức để tham khảo, không phải lời khuyên đầu tư.")],
  [],
  [("apple", "NASDAQ:AAPL", "Apple", "Apple Inc. (AAPL)", "Apple là công ty công nghệ lớn của Mỹ với iPhone, Mac và mảng dịch vụ."),
   ("nvidia", "NASDAQ:NVDA", "Nvidia", "Nvidia Corporation (NVDA)", "Nvidia thiết kế chip đồ hoạ (GPU) và chip trí tuệ nhân tạo cho trung tâm dữ liệu."),
   ("microsoft", "NASDAQ:MSFT", "Microsoft", "Microsoft Corporation (MSFT)", "Microsoft sở hữu Windows, Office, điện toán đám mây Azure và đầu tư lớn vào trí tuệ nhân tạo."),
   ("tesla", "NASDAQ:TSLA", "Tesla", "Tesla Inc. (TSLA)", "Tesla sản xuất ô tô điện, pin lưu trữ năng lượng; cổ phiếu nổi tiếng biến động mạnh."),
   ("amazon", "NASDAQ:AMZN", "Amazon", "Amazon.com Inc. (AMZN)", "Amazon kinh doanh thương mại điện tử và điện toán đám mây AWS."),
   ("alphabet", "NASDAQ:GOOGL", "Alphabet (Google)", "Alphabet Inc. (GOOGL)", "Alphabet là công ty mẹ của Google, YouTube và nhiều mảng công nghệ khác."),
   ("meta", "NASDAQ:META", "Meta", "Meta Platforms (META)", "Meta sở hữu Facebook, Instagram, WhatsApp; doanh thu chủ yếu từ quảng cáo.")]),
 ("etf", "Quỹ ETF", "Quỹ {t} hôm nay", "Vàng",
  ["Quỹ ETF là quỹ đầu tư niêm yết, mua bán như cổ phiếu và mô phỏng một tài sản hoặc một chỉ số.",
   "Giá ETF đi theo tài sản cơ sở: quỹ vàng theo giá vàng, quỹ chỉ số theo chỉ số.",
   "Lượng vàng nắm giữ của các quỹ ETF vàng lớn là chỉ báo dòng tiền tổ chức vào vàng mà nhiều người theo dõi."],
  [("Quỹ ETF vàng có giữ vàng thật không?", "Các quỹ ETF vàng lớn như SPDR Gold Trust công bố nắm giữ vàng vật chất cất trong kho; chi tiết xem bản cáo bạch của quỹ."),
   ("Người Việt mua quỹ ETF nước ngoài được không?", "Cần tài khoản tại công ty môi giới được phép giao dịch chứng khoán nước ngoài và tuân thủ quy định ngoại hối Việt Nam.")],
  [],
  [("spdr-gold-trust", "AMEX:GLD", "SPDR Gold (GLD)", "SPDR Gold Trust (GLD)", "GLD là quỹ ETF vàng lớn nhất thế giới, mỗi chứng chỉ đại diện cho một lượng vàng vật chất quỹ nắm giữ."),
   ("ishares-gold", "AMEX:IAU", "iShares Gold (IAU)", "iShares Gold Trust (IAU)", "IAU là quỹ ETF vàng của BlackRock, phí quản lý thấp hơn GLD."),
   ("ishares-silver", "AMEX:SLV", "iShares Silver (SLV)", "iShares Silver Trust (SLV)", "SLV là quỹ ETF bạc lớn, nắm giữ bạc vật chất."),
   ("spdr-sp-500", "AMEX:SPY", "SPDR S&P 500 (SPY)", "SPDR S&P 500 ETF (SPY)", "SPY là quỹ ETF mô phỏng chỉ số S&P 500, có thanh khoản cao nhất thế giới."),
   ("invesco-qqq", "NASDAQ:QQQ", "Invesco QQQ", "Invesco QQQ Trust (QQQ)", "QQQ mô phỏng chỉ số Nasdaq 100, nặng về cổ phiếu công nghệ."),
   ("vaneck-vietnam", "CBOE:VNM", "VanEck Vietnam", "VanEck Vietnam ETF (VNM)", "VanEck Vietnam ETF đầu tư vào cổ phiếu Việt Nam, niêm yết tại Mỹ; dòng tiền vào/ra quỹ được giới đầu tư trong nước theo dõi.")]),
 ("tien-dien-tu", "Tiền điện tử", "Giá {t} hôm nay", "Thị trường",
  ["Giá tiền điện tử trên trang lấy từ các sàn lớn qua TradingView, giao dịch 24/7 kể cả cuối tuần.",
   "Tiền điện tử biến động rất mạnh, chịu ảnh hưởng của dòng tiền quỹ ETF, chính sách quản lý, lãi suất USD và tâm lý thị trường.",
   "Bitcoin đôi khi được gọi là 'vàng kỹ thuật số', nhưng thực tế biến động lớn hơn vàng nhiều lần và tương quan với cổ phiếu công nghệ trong nhiều giai đoạn."],
  [("Tiền điện tử có hợp pháp ở Việt Nam không?", "Quy định về tài sản số tại Việt Nam đang được hoàn thiện; hãy tự tìm hiểu văn bản pháp luật hiện hành trước khi tham gia. Tiền điện tử không phải phương tiện thanh toán hợp pháp tại Việt Nam."),
   ("Vì sao giá tiền điện tử mỗi sàn hơi khác nhau?", "Mỗi sàn có sổ lệnh riêng nên giá chênh nhẹ; trang hiển thị giá của một sàn lớn để tham khảo.")],
  [],
  [("bitcoin", "BITSTAMP:BTCUSD", "Bitcoin", "Bitcoin (BTC/USD)", "Bitcoin là tiền điện tử đầu tiên và lớn nhất, nguồn cung giới hạn 21 triệu đồng."),
   ("ethereum", "BITSTAMP:ETHUSD", "Ethereum", "Ethereum (ETH/USD)", "Ethereum là nền tảng hợp đồng thông minh lớn nhất, nền móng của nhiều ứng dụng tài chính phi tập trung."),
   ("xrp", "BITSTAMP:XRPUSD", "XRP", "XRP (XRP/USD)", "XRP gắn với mạng thanh toán của Ripple, hướng tới chuyển tiền xuyên biên giới."),
   ("solana", "COINBASE:SOLUSD", "Solana", "Solana (SOL/USD)", "Solana là blockchain tốc độ cao, phí thấp, phổ biến với ứng dụng giao dịch và NFT."),
   ("bnb", "BINANCE:BNBUSDT", "BNB", "BNB (BNB/USDT)", "BNB là đồng tiền của hệ sinh thái sàn Binance và BNB Chain."),
   ("dogecoin", "BINANCE:DOGEUSDT", "Dogecoin", "Dogecoin (DOGE/USDT)", "Dogecoin ra đời như một trò đùa, nay là đồng meme lớn, giá rất nhạy với mạng xã hội.")]),
 ("trai-phieu", "Trái phiếu", "Lợi suất {t} hôm nay", "Kinh tế",
  ["Số liệu lợi suất lấy từ Ngân hàng Dự trữ Liên bang St. Louis (FRED): Mỹ cập nhật theo ngày (giá đóng cửa), Đức, Nhật, Anh theo tháng. Lợi suất trái phiếu chính phủ là lãi suất thị trường đòi hỏi khi cho chính phủ vay; giá trái phiếu và lợi suất đi ngược chiều nhau.",
   "Lợi suất chịu ảnh hưởng của kỳ vọng lãi suất ngân hàng trung ương, lạm phát và nhu cầu trú ẩn.",
   "Lợi suất trái phiếu Mỹ tăng thường gây áp lực lên vàng (vàng không trả lãi), còn lợi suất giảm thường hỗ trợ vàng."],
  [("Vì sao người giao dịch vàng theo dõi lợi suất 10 năm của Mỹ?", "Vì đó là chi phí cơ hội của việc giữ vàng: lợi suất thực cao thì giữ vàng kém hấp dẫn hơn, và ngược lại."),
   ("Lợi suất 2 năm và 10 năm khác nhau thế nào?", "Lợi suất 2 năm phản ánh kỳ vọng lãi suất Fed gần; 10 năm phản ánh tăng trưởng và lạm phát dài hạn. Khi 2 năm cao hơn 10 năm gọi là đường cong đảo ngược.")],
  [],
  [("my-10-nam", "FRED:DGS10", "Mỹ 10 năm", "Trái phiếu chính phủ Mỹ kỳ hạn 10 năm", "Lợi suất 10 năm của Mỹ là lãi suất tham chiếu quan trọng nhất thế giới, ảnh hưởng tới lãi vay mua nhà, định giá cổ phiếu và vàng."),
   ("my-2-nam", "FRED:DGS2", "Mỹ 2 năm", "Trái phiếu chính phủ Mỹ kỳ hạn 2 năm", "Lợi suất 2 năm của Mỹ bám sát kỳ vọng lãi suất Fed trong ngắn hạn."),
   ("my-30-nam", "FRED:DGS30", "Mỹ 30 năm", "Trái phiếu chính phủ Mỹ kỳ hạn 30 năm", "Lợi suất 30 năm phản ánh kỳ vọng lạm phát và nợ công dài hạn của Mỹ."),
   ("duc-10-nam", "FRED:IRLTLT01DEM156N", "Đức 10 năm", "Trái phiếu chính phủ Đức kỳ hạn 10 năm (Bund)", "Bund 10 năm là lãi suất chuẩn của khu vực đồng euro."),
   ("nhat-10-nam", "FRED:IRLTLT01JPM156N", "Nhật 10 năm", "Trái phiếu chính phủ Nhật kỳ hạn 10 năm", "Lợi suất 10 năm của Nhật chịu sự điều hành của BoJ, thay đổi chính sách ở đây có thể làm đồng yên biến động mạnh."),
   ("anh-10-nam", "FRED:IRLTLT01GBM156N", "Anh 10 năm", "Trái phiếu chính phủ Anh kỳ hạn 10 năm (Gilt)", "Gilt 10 năm phản ánh kỳ vọng lãi suất BoE và rủi ro tài khoá của Anh.")]),
]

def ma_url(n, m): return f"/{n[0]}/{m[0]}/"
# đồng tiền → mã nước cho ô lịch kinh tế TradingView trên trang từng mã
QUOC = {"USD": "us", "EUR": "eu", "JPY": "jp", "GBP": "gb", "AUD": "au", "CAD": "ca", "CHF": "ch", "NZD": "nz", "CNY": "cn", "KRW": "kr", "SGD": "sg", "HKD": "hk", "INR": "in", "THB": "th"}

# Mã TradingView từ chối widget phân tích kỹ thuật (đã thử 4/12/2026) ⇒ ẩn ô kỹ thuật, vẫn giữ biểu đồ
KHONG_TA = {"OANDA:XPTUSD", "OANDA:XPDUSD", "TVC:UKOIL", "TVC:USOIL", "FOREXCOM:SPXUSD", "FOREXCOM:NSXUSD", "FOREXCOM:DJI",
            "OANDA:JP225USD", "OANDA:CN50USD", "OANDA:UK100GBP", "OANDA:XAGUSD", "FX_IDC:XAGUSD"}

# ---------- kỹ thuật + công cụ: (đường, tên) ----------
KY_THUAT = [("/ky-thuat/", "Tóm tắt kỹ thuật"), ("/ky-thuat/phan-tich-ky-thuat/", "Phân tích kỹ thuật"),
            ("/ky-thuat/diem-pivot/", "Điểm pivot"), ("/ky-thuat/trung-binh-dong/", "Trung bình động"),
            ("/ky-thuat/chi-bao/", "Chỉ báo"), ("/ky-thuat/mo-hinh-nen/", "Mô hình nến")]
KY_THUAT_KHAC = [("/ky-thuat/mo-hinh-nen/", "Mô hình nến"), ("/cong-cu/fibonacci/", "Công cụ tính Fibonacci"), ("/cong-cu/tinh-pivot/", "Công cụ tính điểm pivot")]
CONG_CU_LICH = [("/lich-kinh-te/", "Lịch kinh tế"), ("/cong-cu/lich-nghi-giao-dich/", "Lịch nghỉ giao dịch"), ("/lich-hop-fed/", "Lịch họp Fed")]
CONG_CU_TINH = [("/cong-cu/may-tinh-pip/", "Máy tính giá trị pip"), ("/cong-cu/tinh-ky-quy/", "Công cụ tính ký quỹ"),
                ("/cong-cu/tinh-lai-lo/", "Công cụ tính lãi lỗ"), ("/cong-cu/tinh-khoi-luong-lot/", "Tính khối lượng lot theo rủi ro"),
                ("/cong-cu/chuyen-doi-tien-te/", "Chuyển đổi tiền tệ"), ("/cong-cu/fibonacci/", "Công cụ tính Fibonacci"),
                ("/cong-cu/tinh-pivot/", "Công cụ tính điểm pivot")]
CONG_CU_BAN_DO = [("/cong-cu/ban-do-nhiet-tien-te/", "Bản đồ nhiệt tiền tệ"), ("/cong-cu/ty-gia-cheo/", "Tỷ giá chéo trực tuyến"),
                  ("/cong-cu/ban-do-nhiet-co-phieu/", "Bản đồ nhiệt cổ phiếu"), ("/cong-cu/ban-do-tien-dien-tu/", "Bản đồ tiền điện tử"),
                  ("/cong-cu/sang-loc-co-phieu/", "Sàng lọc cổ phiếu"), ("/cong-cu/sang-loc-tien-dien-tu/", "Sàng lọc tiền điện tử")]
TIN_MUC = [("Vàng", "vang"), ("Forex", "forex"), ("Kinh tế", "kinh-te"), ("Thị trường", "thi-truong"), ("Lịch kinh tế", "su-kien-kinh-te")]

# ---------- MENU 2–3 tầng (kiểu Investing): mỗi mục = (đường, tên, kiểu, con)
# kiểu "doc": con = [(đường, tên, [cháu…])]  → thả dọc, mục có cháu mở sang phải (›)
# kiểu "cot": con = [(tiêu đề cột, [(đường, tên)…])] → bảng nhiều cột
def _chau(n): return [(ma_url(n, m), m[2]) for m in n[7]] + list(n[6])
MENU = [
 ("/thi-truong/", "Thị trường", "doc", [(f"/{n[0]}/", n[1], _chau(n)) for n in NHOM] + [("/bieu-do/", "Biểu đồ", [])]),
 ("/gia-vang/", "Giá vàng", "doc", [("/gia-vang/", "Giá vàng XAU/USD trực tiếp", []), ("/gia-bac-hom-nay/", "Giá bạc", []),
     ("/hang-hoa/bach-kim/", "Giá bạch kim", []), ("/etf/spdr-gold-trust/", "Quỹ vàng SPDR (GLD)", []),
     ("/xauusd-la-gi/", "XAUUSD là gì", []), ("/gio-giao-dich-vang/", "Giờ giao dịch vàng", []), ("/cong-cu/tinh-lai-lo/", "Tính lãi lỗ lot vàng", [])]),
 ("/tin/", "Tin tức", "doc", [("/tin/", "Tất cả tin", []), ("/tin/moi-nhan/", "Tin mới nhận", []), ("/tin/pho-bien/", "Phổ biến nhất", []),
     ("/tin/nong-hoi/", "Tin nóng hổi", []), ("/tin-nhanh/", "Tin nhanh", [])]
     + [(f"/tin/{s}/", t, []) for t, s in TIN_MUC[:4]] + [("/lich-kinh-te/", "Lịch kinh tế", [])]),
 ("/phan-tich/", "Phân tích", "doc", [("/phan-tich/", "Tổng quan thị trường", [])] + [(f"/phan-tich/#{s}", t, []) for t, s in TIN_MUC[:4]]),
 ("/ky-thuat/", "Kỹ thuật", "cot", [("Công cụ", KY_THUAT), ("Công cụ kỹ thuật khác", KY_THUAT_KHAC)]),
 ("/nha-moi-gioi/", "Nhà môi giới", "doc", [("/nha-moi-gioi/", "Sàn có hoàn phí", []), ("https://backcomdasan.com/", "Cách nhận hoàn phí", [])]),
 ("/cong-cu/", "Công cụ", "cot", [("Lịch", CONG_CU_LICH), ("Công cụ tính", CONG_CU_TINH), ("Bản đồ & sàng lọc", CONG_CU_BAN_DO)]),
 ("/lich-kinh-te/", "Lịch kinh tế", "doc", []),
 ("/kien-thuc/", "Kiến thức", "doc", [(f'/{k["slug"]}/', k["h1"], []) for k in KT]),
]

def menu_html(duong):
    def la(h): return h == duong or (h not in ("/",) and not h.startswith("http") and duong.startswith(h.split("#")[0]) and len(h) > 1)
    out = []
    for h, t, kieu, con in MENU:
        bat = la(h) or any(la(c[0]) for c in (con if kieu == "doc" else [x for _, xs in con for x in xs]))
        if not con:
            out.append(f'<div class="nhom"><a href="{h}"{" class=bat" if bat else ""}>{t}</a></div>'); continue
        if kieu == "doc":
            dong = "".join(
                f'<div class="dong{" co" if ch else ""}"><a href="{ch_h}">{ch_t}</a>'
                + (f'<div class="chau">' + "".join(f'<a href="{x}">{y}</a>' for x, y in ch) + "</div>" if ch else "") + "</div>"
                for ch_h, ch_t, ch in con)
            out.append(f'<div class="nhom"><a href="{h}"{" class=bat" if bat else ""}>{t}</a><div class="con doc">{dong}</div></div>')
        else:
            cot = "".join(f'<div class="cot"><b>{tt}</b>' + "".join(f'<a href="{x}">{y}</a>' for x, y in xs) + "</div>" for tt, xs in con)
            out.append(f'<div class="nhom"><a href="{h}"{" class=bat" if bat else ""}>{t}</a><div class="con cot-n">{cot}</div></div>')
    return "".join(out)

PHU_CHU = [("/gia-vang/", "Giá vàng"), ("/tien-te/", "Tiền tệ"), ("/gia-bac-hom-nay/", "Giá bạc"), ("/chi-so-dxy-la-gi/", "Chỉ số DXY"),
           ("/gia-dau-hom-nay/", "Giá dầu"), ("/ty-gia-eurusd/", "EUR/USD"), ("/tien-te/usd-jpy/", "USD/JPY"), ("/tien-te/usd-vnd/", "USD/VND"),
           ("/lich-kinh-te/", "Lịch kinh tế"), ("/ky-thuat/", "Kỹ thuật"), ("/cong-cu/tinh-lai-lo/", "Tính lãi lỗ"), ("/nfp-la-gi/", "NFP"),
           ("/cpi-my-la-gi/", "CPI Mỹ"), ("/lich-hop-fed/", "Lịch họp Fed"), ("/tien-dien-tu/bitcoin/", "Bitcoin"), ("/chi-so/sp-500/", "S&P 500")]

def menu_phu(duong):
    """Hàng tầng 2: mục con của phần đang xem (trang chủ: lối tắt phổ biến)."""
    for n in NHOM:
        if duong.startswith(f"/{n[0]}/"):
            return [(f"/{n[0]}/", f"Tất cả {n[1].lower()}")] + _chau(n)
    for h, t, kieu, con in MENU:
        ds = [(c[0], c[1]) for c in con] if kieu == "doc" else [x for _, xs in con for x in xs]
        if h != "/" and (duong.startswith(h) or any(duong == c[0] for c in ds)):
            if h == "/thi-truong/": return [(f"/{n[0]}/", n[1]) for n in NHOM] + [("/bieu-do/", "Biểu đồ")]
            return ds or PHU_CHU
    return PHU_CHU

# ---------- CSS thêm (menu thả, công cụ tính, lưới) ----------
CSS_THEM = """
.menu{align-items:stretch}.menu .nhom{position:relative;display:flex}
.menu .con{display:none;position:absolute;top:100%;left:0;z-index:50;background:#1a1c21;border:1px solid var(--vien);border-top:3px solid var(--cam);box-shadow:0 10px 30px #000a}
.menu .nhom:hover>.con{display:block}
.menu .con a{display:block;height:auto;border:0;padding:9px 14px;font-weight:600;font-size:14px;color:var(--dam);white-space:nowrap}
.menu .con a:hover{color:var(--cam);background:#1c2638}
.menu .con.doc{min-width:220px;padding:4px 0}.menu .dong{position:relative;border-bottom:1px solid #262930}
.menu .dong.co>a:after{content:"›";float:right;margin-left:18px;color:var(--mo);font-size:16px;line-height:1}
.menu .chau{display:none;position:absolute;left:100%;top:-4px;min-width:210px;max-height:78vh;overflow-y:auto;background:#1a1c21;border:1px solid var(--vien);box-shadow:0 10px 30px #000a;padding:4px 0}
.menu .dong:hover>.chau{display:block}.menu .chau a{font-weight:500}
.menu .con.cot-n{display:none;padding:14px 8px;gap:8px;min-width:460px}.menu .nhom:hover>.con.cot-n{display:flex}
.menu .cot{min-width:210px;padding:0 6px}.menu .cot+.cot{border-left:1px solid var(--vien)}.menu .cot b{display:block;padding:2px 8px 8px;font-size:15px;color:var(--dam)}
.menu .cot a{padding:6px 8px;font-weight:600}.menu .cot a:before{content:"→ ";color:var(--mo)}
.menu .nhom:nth-last-child(-n+4) .con{left:auto;right:0}.menu .nhom:nth-last-child(-n+4) .chau{left:auto;right:100%}
@media(max-width:1380px){.ben-them .vang{display:none}.menu>.nhom>a{padding:0 9px;font-size:14px}}
@media(max-width:860px){.menu .con{display:none!important}}
.tab-ma{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0 16px}.tab-ma a{padding:6px 14px;border:1px solid var(--vien);border-radius:16px;font-size:13.5px;font-weight:600;color:var(--mo)}.tab-ma a:hover{color:var(--vang);border-color:var(--vang)}
.luoi2{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}.luoi2>div{background:var(--the);border:1px solid var(--vien);border-radius:6px;padding:8px}.luoi2 h3{font-size:15px;padding:4px 6px 0}
.cc{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:12px;background:#202228;border:1px solid var(--vien);border-radius:8px;padding:16px;margin:8px 0 14px}
.cc label{display:flex;flex-direction:column;gap:5px;font-size:13px;color:var(--mo);font-weight:600}
.cc input,.cc select{background:#131417;color:var(--dam);border:1px solid #3a3d46;border-radius:6px;padding:9px 10px;font:500 15px Roboto,Arial,sans-serif}
.cc input:focus,.cc select:focus{outline:2px solid var(--cam);border-color:transparent}
.cc button{align-self:end;background:var(--vang);color:#111;border:0;border-radius:20px;padding:10px 16px;font:700 14px Roboto,Arial,sans-serif;cursor:pointer}
.kq{background:#17181c;border:1px solid var(--vien);border-left:3px solid var(--vang);border-radius:6px;padding:14px 16px;margin-bottom:14px;font-size:15.5px}.kq b{color:var(--vang);font-size:20px}
.kq table{margin-top:8px}.ma-ds{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:8px;margin:6px 0 10px}
.ma-ds a{display:block;border:1px solid var(--vien);border-radius:6px;padding:10px 12px;font-weight:700;color:var(--dam);font-size:14px}.ma-ds a span{display:block;font-weight:400;color:var(--mo);font-size:12px;margin-top:2px}.ma-ds a:hover{border-color:var(--cam);color:var(--cam)}
.nen-ds{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}.nen-ds>div{background:#17181c;border:1px solid var(--vien);border-radius:6px;padding:12px}.nen-ds svg{display:block;margin:4px 0 8px;background:#0c121b;border-radius:4px}.nen-ds h3{font-size:16px}.nen-ds p{font-size:14px;color:var(--mo);margin:0}
.ds-trang{list-style:none;padding:0}.ds-trang li{display:flex;gap:12px;padding:10px 2px;border-bottom:1px solid var(--vien)}.ds-trang .gio{flex:none;min-width:84px}.ds-trang a{color:var(--dam);font-weight:500}.ds-trang a:hover{color:var(--vang)}ol.ds-trang{list-style:decimal;padding-left:22px}ol.ds-trang li{display:list-item}
.ds-tin-anh{border-top:1px solid var(--vien)}.tin-anh{display:flex;gap:16px;padding:16px 0;border-bottom:1px solid var(--vien)}.tin-anh img,.tin-anh-trong{flex:none;width:160px;height:100px;object-fit:cover;border-radius:4px;background:#262930}.tin-anh h3{font-size:17px;line-height:1.4;color:var(--dam);margin:0 0 6px}.tin-anh:hover h3{color:var(--vang)}.tin-anh p{font-size:13.5px;color:var(--mo);margin:0 0 6px;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden}@media(max-width:600px){.tin-anh{gap:10px}.tin-anh img,.tin-anh-trong{width:110px;height:72px}.tin-anh h3{font-size:15px}.tin-anh p{display:none}}
.bai-noi{font-size:16px;line-height:1.7}.bai-noi p{margin:0 0 12px}
"""

# ---------- bố cục học từ vn.investing.com lần 2 (anh Bảo Đại 5/12/2026) ----------
CSS_INV = """
aside{display:grid;grid-template-columns:auto minmax(0,1fr) auto;grid-template-areas:"logo tim them" "menu menu menu";column-gap:24px;height:auto}
aside .logo{grid-area:logo;height:58px}.tim-kiem{grid-area:tim;position:relative;width:100%;max-width:600px;justify-self:center}
.tim-kiem svg{position:absolute;left:12px;top:50%;transform:translateY(-50%);color:var(--mo)}
.tim-kiem input{width:100%;background:#131417;border:1px solid #3a3d46;border-radius:6px;color:var(--dam);padding:10px 12px 10px 38px;font:500 14px Roboto,Arial,sans-serif}
.tim-kiem input:focus{outline:2px solid var(--cam);border-color:transparent}
aside .ben-them{grid-area:them}aside .menu{grid-area:menu;height:44px;border-top:1px solid var(--vien)}aside .menu>.nhom:first-child>a{padding-left:0}
.nut-menu,.tim-icon{display:none;align-items:center;justify-content:center;background:none;border:0;color:var(--dam);cursor:pointer;padding:6px}
.thanh-day{display:none;position:fixed;left:0;right:0;bottom:0;z-index:70;background:#0e0f12;border-top:1px solid var(--vien);height:60px}
.thanh-day a,.thanh-day button{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;color:var(--mo);font:500 11px Roboto,Arial,sans-serif;background:none;border:0;padding:0}
.thanh-day a.bat{color:var(--vang)}
h2.muc a,h3.muc a{display:inline-flex;align-items:center;gap:6px}h2.muc a span,h3.muc a span{color:var(--mo);font-size:1.15em;line-height:1}h2.muc a:hover,h3.muc a:hover{color:var(--vang)}
h3.muc{font-size:17px;margin:4px 0 8px;padding-bottom:6px;border-bottom:1px solid var(--vien)}
.xem-het{display:block;text-align:right;color:var(--vang);font-size:13.5px;font-weight:700;margin-top:10px}
.loi-tat{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin:0 0 20px}.loi-tat a{display:flex;align-items:center;gap:7px;border:1px solid var(--vien);border-radius:20px;padding:7px 14px;font-size:13.5px;font-weight:600;color:var(--dam);background:#1a1c21}.loi-tat a svg{color:var(--vang)}.loi-tat a:hover{border-color:var(--vang);color:var(--vang)}
.tin-lon{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:20px;padding:8px 0 18px;border-bottom:1px solid var(--vien);margin-bottom:16px}.tin-lon img{width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;border-radius:6px;background:#262930}
.tin-lon h3{font-size:25px;line-height:1.3;color:var(--dam);margin:4px 0 10px}.tin-lon p{color:var(--mo);font-size:14.5px;margin-bottom:10px}.tin-lon:hover h3{color:var(--vang)}
.tin-hang{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}.tin-hang img{width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;border-radius:4px;margin-bottom:8px;background:#262930}
.tin-hang h4{font-size:14.5px;line-height:1.4;color:var(--dam);margin-bottom:4px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}.tin-hang a:hover h4{color:var(--vang)}
.o-cc{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:4px;border:1px solid var(--vien);border-radius:8px;padding:12px}.o-cc a{display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;padding:12px 4px;font-size:13px;font-weight:600;color:var(--dam);border-radius:6px}.o-cc a svg{color:var(--vang)}.o-cc a:hover{background:#262930;color:var(--vang)}
.luoi-tin{display:grid;grid-template-columns:1fr 1fr;gap:0 28px}.luoi-tin a{display:flex;gap:14px;justify-content:space-between;align-items:flex-start;padding:14px 0;border-bottom:1px solid var(--vien)}
.luoi-tin h4{font-size:15px;line-height:1.4;color:var(--dam);margin-bottom:6px}.luoi-tin img,.luoi-tin .anh-trong{flex:none;width:110px;height:72px;object-fit:cover;border-radius:4px;background:#262930}.luoi-tin a:hover h4{color:var(--vang)}
.anh-trong{display:block;flex:none;width:160px;height:100px;border-radius:4px;background:#262930}.anh-trong.gs{display:flex;align-items:center;justify-content:center;font:900 26px Roboto,Arial,sans-serif;color:var(--vang);background:linear-gradient(135deg,#262930,#1a1c21);border:1px solid var(--vien)}
.tin-anh.nong h3:before{content:"● ";color:var(--do)}
.gia-2cot{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:26px}.gia-2cot .tradingview-widget-container{border:1px solid var(--vien);border-radius:6px;overflow:hidden}
.ds-pb2 .pb{display:flex;gap:10px;padding:9px 0;border-bottom:1px solid var(--vien)}.ds-pb2 .pb:last-child{border-bottom:0}.ds-pb2 img,.ds-pb2 .anh-trong{flex:none;width:80px;height:54px;object-fit:cover;border-radius:4px}
.ds-pb2 h4{font-size:13.5px;line-height:1.35;color:var(--dam);font-weight:600;margin-bottom:3px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}.ds-pb2 .pb:hover h4{color:var(--vang)}.ds-pb2 .nho{font-size:11.5px}
.bai-meta{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;border-bottom:1px solid var(--vien);padding:0 0 12px;margin:0 0 16px;font-size:13px;color:var(--mo)}
.bai-meta .ai{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:center}.bai-meta b{color:var(--dam)}.bai-meta .muc-bai{color:var(--vang);font-weight:700}
.chia{display:flex;gap:6px}.chia a,.chia button{width:34px;height:34px;border-radius:50%;border:1px solid var(--vien);background:#1a1c21;color:var(--dam);display:flex;align-items:center;justify-content:center;cursor:pointer;font:700 15px Roboto,Arial,sans-serif;padding:0}
.chia small{font-size:10px}.chia a:hover,.chia button:hover,.chia .da{border-color:var(--vang);color:var(--vang)}
.bai.chu-to p{font-size:19px}.bai.chu-to .sapo{font-size:20px}.bai h1{margin-top:0}
.fb{font:900 17px Georgia,serif!important}
.the-lich{display:flex;gap:2px;border-bottom:1px solid var(--vien);margin:10px 0 12px;overflow-x:auto;scrollbar-width:none}.the-lich a{padding:9px 14px;font-weight:700;font-size:14px;color:var(--mo);border-bottom:3px solid transparent;white-space:nowrap}.the-lich a.bat,.the-lich a:hover{color:var(--dam);border-bottom-color:var(--vang)}
.chip-ngay{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:10px}.chip-ngay a{padding:6px 14px;border:1px solid var(--vien);border-radius:16px;font-size:13px;font-weight:600;color:var(--mo)}.chip-ngay a.bat{background:#262930;color:var(--vang);border-color:var(--vang)}.dong-ho{margin-left:auto}
tr.dong-ngay td{text-align:center;font-weight:700;color:var(--dam);background:#202228}
.tim-trang{display:flex;gap:8px}.tim-trang input{flex:1;background:#131417;border:1px solid #3a3d46;border-radius:6px;color:var(--dam);padding:11px 12px;font:500 16px Roboto,Arial,sans-serif}.tim-trang .nut{margin:0}
.tk-kq a{display:block;padding:12px 0;border-bottom:1px solid var(--vien)}.tk-kq b{display:block;color:var(--dam);font-size:16px}.tk-kq a:hover b{color:var(--vang)}.tk-kq small{display:block;color:var(--mo);font-size:13px;margin-top:3px}
footer{padding:0;background:#0e0f12}.chan-tren{display:grid;grid-template-columns:1.5fr repeat(4,1fr);gap:24px;padding:30px max(16px,calc((100vw - 1280px)/2)) 24px;border-top:1px solid var(--vien)}
.chan-tren b{display:block;color:var(--dam);font-size:14.5px;margin-bottom:10px}.chan-tren a{display:block;color:var(--mo);font-size:13.5px;padding:3px 0}.chan-tren a:hover{color:var(--vang)}
.chan-logo .logo{font-size:19px;margin-bottom:10px;color:var(--dam)}.chan-logo p{font-size:13px;color:var(--mo);max-width:330px}
.mxh{display:flex;gap:8px}.mxh a{width:38px;height:38px;border-radius:50%;background:#262930;display:flex;align-items:center;justify-content:center;padding:0;color:var(--dam);font-weight:900}.mxh a:hover{background:var(--vang);color:#111}
.chan-rr{background:#0a0b0d;padding:20px max(16px,calc((100vw - 1280px)/2)) 6px;font-size:12.5px;line-height:1.6;color:#8c8f97}.chan-rr p{margin-bottom:10px}
.chan-day{display:flex;flex-wrap:wrap;gap:8px 18px;justify-content:space-between;padding:14px max(16px,calc((100vw - 1280px)/2));background:#0a0b0d;border-top:1px solid #1d1f25;font-size:12.5px;color:#8c8f97}.chan-day nav{display:flex;gap:16px;flex-wrap:wrap}.chan-day a:hover{color:var(--vang)}
@media(max-width:1100px){.tim-kiem{max-width:none}.trong{grid-template-columns:minmax(0,1fr)!important}.trong>*,.giua{min-width:0;max-width:100%}}
html,body{overflow-x:hidden}
@media(max-width:860px){
aside{grid-template-columns:auto minmax(0,1fr) auto;grid-template-areas:"nutm logo timi";height:54px;overflow:visible;column-gap:6px;padding:0 8px}
aside .logo{height:54px}.nut-menu{grid-area:nutm}.tim-icon{grid-area:timi}.nut-menu,.tim-icon{display:flex}.tim-kiem{display:none}
aside .menu{display:none}
body.mo-menu{overflow:hidden}body.mo-menu aside .menu{display:block;position:fixed;top:54px;left:0;right:0;bottom:60px;background:var(--ben);overflow-y:auto;padding:6px 18px 30px;height:auto;z-index:60;border-top:1px solid var(--vien)}
body.mo-menu .menu .nhom{display:block;border-bottom:1px solid var(--vien)}body.mo-menu .menu>.nhom>a{height:auto;padding:13px 0;font-size:16px;border:0}
body.mo-menu .menu .con,body.mo-menu .menu .con.cot-n{display:block!important;position:static;border:0;box-shadow:none;background:none;padding:0 0 10px 12px;min-width:0}
body.mo-menu .menu .chau{display:none!important}body.mo-menu .menu .con a{padding:7px 0;font-weight:500;color:var(--mo);white-space:normal}
body.mo-menu .menu .cot{border:0!important;padding:0;min-width:0}body.mo-menu .menu .cot b{padding:6px 0;font-size:14px}body.mo-menu .menu .dong{border:0}body.mo-menu .menu .dong.co>a:after{content:none}
body.mo-menu .nut-menu svg{color:var(--vang)}
.thanh-day{display:flex}body{padding-bottom:60px}
.tin-lon{grid-template-columns:1fr}.tin-lon h3{font-size:20px}.tin-hang{grid-template-columns:1fr 1fr}.luoi-tin,.gia-2cot{grid-template-columns:1fr}
.chan-tren{grid-template-columns:1fr 1fr}.chan-logo{grid-column:1/-1}.dong-ho{margin-left:0}
.loi-tat{justify-content:flex-start;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin:0 -14px 16px;padding:0 14px}.loi-tat a{flex:none}
}
@media(max-width:600px){.anh-trong{width:110px;height:72px}.anh-trong.gs{font-size:20px}.luoi-tin img,.luoi-tin .anh-trong{width:96px;height:64px}}
"""

# ---------- JS công cụ tự tính (không gửi dữ liệu đi đâu, trừ chuyển đổi tiền tệ đọc tỷ giá công khai) ----------
CC_JS = r"""<script>
const SP={XAUUSD:{t:'Vàng XAU/USD',c:100,p:0.1,q:1,dv:'oz'},XAGUSD:{t:'Bạc XAG/USD',c:5000,p:0.01,q:1,dv:'oz'},
EURUSD:{t:'EUR/USD',c:1e5,p:1e-4,q:1},GBPUSD:{t:'GBP/USD',c:1e5,p:1e-4,q:1},AUDUSD:{t:'AUD/USD',c:1e5,p:1e-4,q:1},NZDUSD:{t:'NZD/USD',c:1e5,p:1e-4,q:1},
USDJPY:{t:'USD/JPY',c:1e5,p:0.01,q:0},USDCAD:{t:'USD/CAD',c:1e5,p:1e-4,q:0},USDCHF:{t:'USD/CHF',c:1e5,p:1e-4,q:0},BTCUSD:{t:'Bitcoin BTC/USD',c:1,p:1,q:1}};
const $=id=>document.getElementById(id), so=id=>parseFloat(String($(id).value).replace(',','.'));
const f=(x,d=2)=>isFinite(x)?x.toLocaleString('vi-VN',{minimumFractionDigits:d,maximumFractionDigits:d}):'–';
document.querySelectorAll('select.sp').forEach(s=>{for(const k in SP){const o=document.createElement('option');o.value=k;o.textContent=SP[k].t;s.appendChild(o)}});
// giá trị (USD) khi giá chạy một khoảng d, với L lot, giá hiện tại g
function giaTri(k,d,L,g){const s=SP[k];return s.q?d*s.c*L:d*s.c*L/g}
function canGia(k){return !SP[k].q}
document.querySelectorAll('select.sp').forEach(s=>s.addEventListener('change',()=>{const n=document.querySelector('.can-gia');if(n)n.style.opacity=canGia(s.value)||s.dataset.luonGia?1:.45}));
function pip(){const k=$('sp').value,L=so('lot')||1,g=so('gia'),s=SP[k];if(canGia(k)&&!g){$('kq').innerHTML='Cặp này cần nhập giá hiện tại để đổi ra USD.';return}
 const v=giaTri(k,s.p,L,g);let h=`1 pip (${s.p}) của <b>${f(L)} lot ${s.t}</b> = <b>${f(v)} $</b><br>10 pip = ${f(v*10)} $ · 100 pip = ${f(v*100)} $`;
 if(k=='XAUUSD')h+=`<br>Giá vàng chạy 1 $ (ví dụ từ ...,00 lên ...+1,00) = <b>${f(giaTri(k,1,L,g))} $</b>`;$('kq').innerHTML=h}
function kyQuy(){const k=$('sp').value,L=so('lot')||1,g=so('gia'),dbs=so('dbs'),s=SP[k];if(!g&&s.q){$('kq').innerHTML='Nhập giá hiện tại.';return}
 const gt=s.q?L*s.c*g:L*s.c;$('kq').innerHTML=`Giá trị hợp đồng ≈ <b>${f(gt)} $</b><br>Ký quỹ cần với đòn bẩy 1:${dbs} ≈ <b>${f(gt/dbs)} $</b><br><span class="nho">Mỗi sàn có thể áp đòn bẩy khác cho vàng, giờ tin tức, cuối tuần. Kiểm tra điều kiện sàn của bạn.</span>`}
function laiLo(){const k=$('sp').value,L=so('lot')||1,a=so('mo'),b=so('dong'),cd=parseInt($('chieu').value),s=SP[k];if(!a||!b){$('kq').innerHTML='Nhập giá mở và giá đóng lệnh.';return}
 const d=(b-a)*cd,v=giaTri(k,d,L,b);let h=`${cd>0?'Mua':'Bán'} ${f(L)} lot ${s.t}: giá chạy ${f(d/s.p,1)} pip → ${v>=0?'Lãi':'Lỗ'} <b>${f(Math.abs(v))} $</b>`;
 if(k=='XAUUSD'&&window.HP){h+='<table><tr><th>Nếu mở tài khoản hoàn phí</th><th style="text-align:right">Hoàn lại cho '+f(L)+' lot</th></tr>'+HP.map(x=>`<tr><td>${x[0]} (${x[1]}$/lot)</td><td class="so">${f(L*x[1])} $</td></tr>`).join('')+'</table><span class="nho">Hoàn phí tính theo lot đã giao dịch, lãi hay lỗ đều nhận. <a href="/nha-moi-gioi/" style="color:var(--vang)">Xem sàn hoàn phí →</a></span>'}
 $('kq').innerHTML=h}
function lot(){const k=$('sp').value,v=so('von'),r=so('rr'),sl=so('sl'),g=so('gia'),s=SP[k];if(!v||!r||!sl){$('kq').innerHTML='Nhập vốn, % rủi ro và số pip dừng lỗ.';return}
 if(canGia(k)&&!g){$('kq').innerHTML='Cặp này cần nhập giá hiện tại.';return}const tien=v*r/100,mot=giaTri(k,s.p,1,g),L=Math.floor(tien/(sl*mot)*100)/100;
 $('kq').innerHTML=`Số tiền chấp nhận mất: <b>${f(tien)} $</b><br>Khối lượng tối đa: <b>${f(L)} lot</b> (dừng lỗ ${f(sl,0)} pip, 1 pip/lot = ${f(mot)} $)<br><span class="nho">Làm tròn xuống 0,01 lot. Giá có thể trượt qua dừng lỗ khi tin mạnh.</span>`}
function fibo(){const H=so('cao'),L=so('thap'),x=$('xu').value;if(!H||!L||H<=L){$('kq').innerHTML='Nhập đỉnh lớn hơn đáy.';return}const r=H-L,
 ts=[0,23.6,38.2,50,61.8,78.6,100],ms=[127.2,161.8,261.8];const hl=p=>x=='tang'?H-r*p/100:L+r*p/100, mr=p=>x=='tang'?L+r*p/100:H-r*p/100;
 $('kq').innerHTML='<table><tr><th>Mức hồi (retracement)</th><th style="text-align:right">Giá</th></tr>'+ts.map(p=>`<tr><td>${f(p,1)}%</td><td class="so">${f(hl(p),4)}</td></tr>`).join('')+
 '<tr><th>Mức mở rộng (extension)</th><th></th></tr>'+ms.map(p=>`<tr><td>${f(p,1)}%</td><td class="so">${f(mr(p),4)}</td></tr>`).join('')+'</table>'}
function pivot(){const H=so('cao'),L=so('thap'),C=so('dong');if(!H||!L||!C){$('kq').innerHTML='Nhập đủ giá cao, thấp, đóng cửa phiên trước.';return}const r=H-L,P=(H+L+C)/3,W=(H+L+2*C)/4;
 const B={'Cổ điển':[H+2*(P-L),P+r,2*P-L,P,2*P-H,P-r,L-2*(H-P)],'Fibonacci':[P+r,P+.618*r,P+.382*r,P,P-.382*r,P-.618*r,P-r],
 'Camarilla':[C+r*1.1/4,C+r*1.1/6,C+r*1.1/12,P,C-r*1.1/12,C-r*1.1/6,C-r*1.1/4],'Woodie':[H+2*(W-L),W+r,2*W-L,W,2*W-H,W-r,L-2*(H-W)]};
 $('kq').innerHTML='<div style="overflow-x:auto"><table><tr><th>Kiểu</th><th>R3</th><th>R2</th><th>R1</th><th>Pivot</th><th>S1</th><th>S2</th><th>S3</th></tr>'+Object.entries(B).map(([k,v])=>`<tr><td>${k}</td>${v.map(x=>`<td class="so">${f(x,4)}</td>`).join('')}</tr>`).join('')+'</table></div>'}
</script>"""

DOI_JS = r"""<script>
const TEN={USD:'Đô la Mỹ',VND:'Việt Nam Đồng',EUR:'Euro',JPY:'Yên Nhật',GBP:'Bảng Anh',AUD:'Đô la Úc',CAD:'Đô la Canada',CHF:'Franc Thuỵ Sĩ',CNY:'Nhân dân tệ',KRW:'Won Hàn Quốc',SGD:'Đô la Singapore',THB:'Baht Thái',TWD:'Đô la Đài Loan',HKD:'Đô la Hồng Kông',NZD:'Đô la New Zealand',MYR:'Ringgit Malaysia',LAK:'Kíp Lào',KHR:'Riel Campuchia',RUB:'Rúp Nga',INR:'Rupee Ấn Độ',AED:'Dirham UAE'};
let R=null;const $=id=>document.getElementById(id);
for(const s of ['tu','sang'])for(const k in TEN){const o=document.createElement('option');o.value=k;o.textContent=k+' – '+TEN[k];$(s).appendChild(o)}
$('tu').value='USD';$('sang').value='VND';
function doi(){if(!R){$('kq').textContent='Đang tải tỷ giá…';return}const a=parseFloat(String($('so').value).replace(/\./g,'').replace(',','.'))||0,t=$('tu').value,s=$('sang').value,ty=R.rates[s]/R.rates[t];
 const f=(x)=>x.toLocaleString('vi-VN',{maximumFractionDigits:x<1?6:2});
 $('kq').innerHTML=`<b>${f(a)} ${t}</b> = <b>${f(a*ty)} ${s}</b><br>1 ${t} = ${f(ty)} ${s} · 1 ${s} = ${f(1/ty)} ${t}<br><span class="nho">Tỷ giá tham khảo quốc tế, cập nhật ${new Date(R.time_last_update_unix*1000).toLocaleString('vi-VN')} (nguồn: open.er-api.com). Ngân hàng mua bán theo giá riêng.</span>`}
fetch('https://open.er-api.com/v6/latest/USD').then(r=>r.json()).then(j=>{if(j.result!=='success')throw 0;R=j;doi()}).catch(()=>{$('kq').textContent='Chưa tải được tỷ giá, hãy thử lại sau.'});
['so','tu','sang'].forEach(i=>$(i).addEventListener('input',doi));$('dao').onclick=()=>{const t=$('tu').value;$('tu').value=$('sang').value;$('sang').value=t;doi()};
</script>"""

def svg_nen(ns):
    lo = min(n[2] for n in ns); hi = max(n[1] for n in ns); W = 26 * len(ns) + 10; Hh = 90
    y = lambda v: 8 + (hi - v) / (hi - lo) * (Hh - 16)
    out = []
    for i, (o, h, l, c) in enumerate(ns):
        x = 10 + i * 26; mau = "#22c55e" if c >= o else "#ef4444"
        out.append(f'<line x1="{x+8}" x2="{x+8}" y1="{y(h):.1f}" y2="{y(l):.1f}" stroke="{mau}" stroke-width="2"/>'
                   f'<rect x="{x}" y="{min(y(o), y(c)):.1f}" width="16" height="{max(2, abs(y(o)-y(c))):.1f}" fill="{mau}"/>')
    return f'<svg width="{W}" height="{Hh}" viewBox="0 0 {W} {Hh}" role="img" aria-hidden="true">{"".join(out)}</svg>'

NEN = [
 ("Doji", "Lưỡng lự", [(10, 12, 7, 9), (9, 10, 6, 7), (7, 9, 5, 7.05)], "Giá mở và đóng gần như bằng nhau: bên mua và bên bán cân bằng. Xuất hiện sau một đợt chạy dài thì báo hiệu xu hướng có thể chững lại."),
 ("Búa (Hammer)", "Đảo chiều tăng", [(10, 10.5, 8, 8.5), (8.5, 9, 6.5, 7), (7, 7.6, 4.5, 7.5)], "Thân nhỏ ở trên, râu dưới dài ít nhất gấp đôi thân, xuất hiện sau đà giảm: bên bán đẩy xuống nhưng bên mua kéo lên lại."),
 ("Người treo cổ (Hanging Man)", "Đảo chiều giảm", [(5, 6.5, 4.8, 6.3), (6.3, 8, 6, 7.8), (8.2, 8.4, 5.6, 8)], "Hình dạng giống nến Búa nhưng xuất hiện sau đà tăng, cảnh báo lực mua đang yếu đi."),
 ("Sao băng (Shooting Star)", "Đảo chiều giảm", [(5, 6.6, 4.8, 6.4), (6.4, 7.6, 6.2, 7.4), (7.5, 10, 7.2, 7.3)], "Thân nhỏ ở dưới, râu trên dài sau đà tăng: giá bị từ chối ở vùng cao."),
 ("Nhấn chìm tăng (Bullish Engulfing)", "Đảo chiều tăng", [(9, 9.3, 7.5, 7.8), (7.8, 8, 6.3, 6.6), (6.4, 8.8, 6.2, 8.6)], "Nến tăng lớn bao trùm hoàn toàn thân nến giảm trước đó sau một đợt giảm."),
 ("Nhấn chìm giảm (Bearish Engulfing)", "Đảo chiều giảm", [(5, 6.4, 4.8, 6.2), (6.2, 7.6, 6, 7.3), (7.5, 7.7, 5.3, 5.6)], "Nến giảm lớn bao trùm thân nến tăng trước đó sau một đợt tăng."),
 ("Sao mai (Morning Star)", "Đảo chiều tăng", [(10, 10.2, 7.4, 7.6), (7.2, 7.6, 6.6, 7.1), (7.3, 9.6, 7.2, 9.4)], "Ba nến: nến giảm dài, nến thân nhỏ ở đáy, rồi nến tăng dài đóng cửa sâu vào thân nến đầu."),
 ("Sao hôm (Evening Star)", "Đảo chiều giảm", [(5, 7.8, 4.9, 7.6), (7.9, 8.5, 7.7, 8.1), (7.8, 7.9, 5.4, 5.6)], "Ngược với Sao mai: nến tăng dài, nến thân nhỏ ở đỉnh, rồi nến giảm dài."),
 ("Ba chàng lính trắng", "Tiếp diễn/đảo chiều tăng", [(5, 6.6, 4.9, 6.4), (6.2, 8, 6.1, 7.8), (7.6, 9.6, 7.5, 9.4)], "Ba nến tăng liên tiếp, mỗi nến đóng cửa cao hơn nến trước, cho thấy lực mua áp đảo."),
 ("Ba con quạ đen", "Tiếp diễn/đảo chiều giảm", [(9.5, 9.6, 7.9, 8.1), (8.3, 8.4, 6.5, 6.7), (6.9, 7, 5, 5.2)], "Ba nến giảm liên tiếp, mỗi nến đóng cửa thấp hơn nến trước, lực bán áp đảo."),
 ("Mẹ bồng con tăng (Bullish Harami)", "Đảo chiều tăng", [(9.6, 9.8, 8.4, 8.6), (8.8, 9, 5.8, 6), (6.6, 7.6, 6.4, 7.4)], "Nến tăng nhỏ nằm gọn trong thân nến giảm lớn trước đó: đà giảm chậm lại."),
 ("Marubozu", "Lực mạnh một phía", [(6, 6.6, 5.8, 6.4), (6.4, 6.7, 6.2, 6.3), (6.3, 9.5, 6.3, 9.5)], "Nến thân dài gần như không có râu: một bên kiểm soát hoàn toàn phiên giao dịch."),
]

def ngay_le(nam):
    """Ngày nghỉ lễ Mỹ (ảnh hưởng giờ giao dịch vàng/forex) + Giáng sinh, Năm mới."""
    D = datetime.date
    def thu_n(th, wd, n):  # thứ wd (0=T2) lần thứ n trong tháng
        d = D(nam, th, 1); d += datetime.timedelta((wd - d.weekday()) % 7); return d + datetime.timedelta(7 * (n - 1))
    def cuoi(th, wd):
        d = D(nam, th + 1, 1) - datetime.timedelta(1); return d - datetime.timedelta((d.weekday() - wd) % 7)
    def nghi_bu(d):
        return d - datetime.timedelta(1) if d.weekday() == 5 else d + datetime.timedelta(1) if d.weekday() == 6 else d
    a = nam % 19; b, c = divmod(nam, 100); dd, ee = divmod(b, 4); g = (8 * b + 13) // 25
    h = (19 * a + b - dd - g + 15) % 30; i, k = divmod(c, 4); l = (32 + 2 * ee + 2 * i - h - k) % 7; m = (a + 11 * h + 19 * l) // 433
    phs = D(nam, (h + l - 7 * m + 90) // 25, (h + l - 7 * m + 33 * ((h + l - 7 * m + 90) // 25) + 19) % 32)
    return [
     (D(nam, 1, 1) if D(nam, 1, 1).weekday() < 5 else nghi_bu(D(nam, 1, 1)), "Năm mới (Tết Dương lịch)", "Đa số sàn nghỉ hoặc mở cửa muộn; thanh khoản rất thấp."),
     (thu_n(1, 0, 3), "Ngày Martin Luther King (Mỹ)", "Sàn Mỹ nghỉ; vàng/forex thường đóng cửa sớm, thanh khoản thấp."),
     (thu_n(2, 0, 3), "Ngày Tổng thống (Mỹ)", "Sàn Mỹ nghỉ; vàng/forex thường đóng cửa sớm."),
     (phs - datetime.timedelta(2), "Thứ Sáu Tuần Thánh (Good Friday)", "Nhiều sàn đóng cửa vàng và chỉ số; forex thanh khoản rất thấp. Số liệu Mỹ vẫn có thể công bố."),
     (cuoi(5, 0), "Ngày Tưởng niệm (Mỹ)", "Sàn Mỹ nghỉ; vàng/forex thường đóng cửa sớm."),
     (nghi_bu(D(nam, 6, 19)), "Ngày Juneteenth (Mỹ)", "Sàn Mỹ nghỉ; vàng/forex thường đóng cửa sớm."),
     (nghi_bu(D(nam, 7, 4)), "Quốc khánh Mỹ", "Sàn Mỹ nghỉ; vàng/forex thường đóng cửa sớm."),
     (thu_n(9, 0, 1), "Ngày Lao động (Mỹ)", "Sàn Mỹ nghỉ; vàng/forex thường đóng cửa sớm."),
     (thu_n(11, 3, 4), "Lễ Tạ ơn (Mỹ)", "Sàn Mỹ nghỉ; ngày hôm sau thường đóng cửa sớm."),
     (nghi_bu(D(nam, 12, 25)), "Giáng sinh", "Đa số sàn nghỉ vàng, forex, chỉ số; ngày 24/12 thường đóng cửa sớm."),
    ]

# ---------- dựng trang ----------
def tao_them(w):
    tv, CHU_DE, trang, ghi, the_bai, BAI, NHOM_TG, SAN_HTML = w.tv, w.CHU_DE, w.trang, w.ghi, w.the_bai, w.BAI, w.NHOM, w.SAN_HTML
    urls = []
    def dat(duong, td, mo, dau, than, ld=None):
        ghi(duong, trang(duong, td, mo, dau, than, ld=ld)); urls.append(duong)
    keo = (f'<div class="keo"><h3>Nhận tin nóng + kế hoạch vàng mỗi sáng</h3><p>Vào nhóm Telegram của Bảo Đại để nhận cảnh báo tin mạnh và nhận định XAUUSD hằng ngày. '
           f'Đang giao dịch? Nhận lại tới 45$ mỗi lot phí giao dịch.</p><div class="hai" style="margin-top:12px"><a class="nut tim" href="{NHOM_TG}" rel="noopener">Vào nhóm Telegram</a>'
           f'<a class="nut vang" href="/nha-moi-gioi/">Xem sàn hoàn phí</a></div></div>')
    cuoi = keo + SAN_HTML
    def faq_ld(hoi): return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in hoi]}
    def hoi_html(hoi): return '<h2 class="muc">Câu hỏi thường gặp</h2>' + "".join(f"<details open><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in hoi)
    def tin_lq(loai, n=4):
        ds = ([b for b in BAI if b["loai"] == loai] + [b for b in BAI if b["loai"] != loai])[:n]
        return w.luoi_tin(ds)
    h1 = lambda t, mo="": f'<h1 style="font-size:24px;margin-bottom:6px">{e(t)}</h1>' + (f'<p class="nho" style="margin-bottom:14px">{mo}</p>' if mo else "")
    TA = lambda ma, cao=450, mode="single", kh="1h": tv("technical-analysis", {"interval": kh, "width": "100%", "isTransparent": True, "height": cao, "symbol": ma,
                                                       "showIntervalTabs": True, "displayMode": mode, "locale": "vi_VN", "colorTheme": CHU_DE})
    CHART = lambda ma, cao=480, them=None: tv("advanced-chart", dict({"autosize": False, "width": "100%", "height": cao, "symbol": ma, "interval": "60",
        "timezone": "Asia/Ho_Chi_Minh", "theme": CHU_DE, "style": "1", "locale": "vi_VN", "allow_symbol_change": True, "support_host": "https://www.tradingview.com"}, **(them or {})))
    INFO = lambda ma: tv("symbol-info", {"symbol": ma, "width": "100%", "locale": "vi_VN", "colorTheme": CHU_DE, "isTransparent": True})
    QUOTES = lambda nhom: tv("market-quotes", {"width": "100%", "height": 560, "symbolsGroups": nhom, "showSymbolLogo": True, "isTransparent": True, "colorTheme": CHU_DE, "locale": "vi_VN"})
    SCREEN = lambda thi, cot, cao=560: tv("screener", {"width": "100%", "height": cao, "defaultColumn": cot, "defaultScreen": "general", "market": thi,
                                                     "showToolbar": True, "colorTheme": CHU_DE, "locale": "vi_VN", "isTransparent": True})
    def ds_ma(n, bo=None):
        return '<div class="ma-ds">' + "".join(f'<a href="{ma_url(n, m)}">{e(m[2])}<span>{e(m[3])}</span></a>' for m in n[7] if m is not bo) \
               + "".join(f'<a href="{h}">{e(t)}<span>Trang có sẵn</span></a>' for h, t in n[6]) + "</div>"

    # --- từng nhóm thị trường + từng mã ---
    for n in NHOM:
        slug, ten, mau_h1, loai_tin, doan, hoi_chung, _, ds = n
        for m in ds:
            ms, ma, tn, td, mo = m
            duong = ma_url(n, m); tieu = mau_h1.format(t=tn)
            hoi = [(f"{tieu} là bao nhiêu?", f"Giá {tn} trên trang cập nhật trực tiếp từ TradingView ở ô giá đầu trang và biểu đồ; giờ trên biểu đồ là giờ Việt Nam (GMT+7).")] + hoi_chung
            ta_html = "" if slug == "trai-phieu" or ma in KHONG_TA else f'<h2 class="muc" id="ky-thuat">Phân tích kỹ thuật {e(tn)}</h2><p class="nho" style="margin-bottom:8px">Tổng hợp tín hiệu từ chỉ báo dao động và trung bình động (TradingView). Chỉ để tham khảo, không phải khuyến nghị mua/bán.</p><div class="tv">{TA(ma, 450, "multiple")}</div>'
            tien = [x.upper() for x in ms.split("-")] if slug == "tien-te" and len(ms) == 7 else ["USD"]
            nuoc = ",".join(QUOC[x] for x in tien if x in QUOC) or "us"
            lich = (f'<h2 class="muc" id="lich">Lịch kinh tế {"/".join(tien)}</h2>' + w.bang_lich(ngan=False, tien=set(tien))
                    + f'<p class="nho" style="margin:10px 0 8px">Cả tuần — {"/".join(tien)}:</p><div class="tv">{tv("events", {"colorTheme": CHU_DE, "isTransparent": True, "width": "100%", "height": "420", "locale": "vi_VN", "importanceFilter": "0,1", "countryFilter": nuoc})}</div>')
            ho_so = ""
            if slug in ("co-phieu", "etf"):
                ho_so = (f'<h2 class="muc" id="ho-so">Hồ sơ</h2><div class="tv">{tv("symbol-profile", {"width": "100%", "height": 420, "isTransparent": True, "colorTheme": CHU_DE, "symbol": ma, "locale": "vi_VN"})}</div>')
                if slug == "co-phieu":
                    ho_so += f'<h2 class="muc" id="tai-chinh">Tài chính</h2><div class="tv">{tv("financials", {"isTransparent": True, "largeChartUrl": "", "displayMode": "regular", "width": "100%", "height": 620, "colorTheme": CHU_DE, "symbol": ma, "locale": "vi_VN"})}</div>'
            than = (f'<article class="bai" style="max-width:none"><span class="nhan">{e(ten)}</span>{h1(tieu)}'
                    f'<p class="nho" style="margin-bottom:10px">{e(td)} · giá trực tiếp, giờ Việt Nam</p>'
                    f'<div class="tv">{INFO(ma)}</div>'
                    f'<nav class="tab-ma"><a href="#bieu-do">Biểu đồ</a><a href="#tin">Tin tức</a>{"<a href=#ky-thuat>Kỹ thuật</a>" if ta_html else ""}{"<a href=#ho-so>Hồ sơ</a>" if ho_so else ""}<a href="#lich">Lịch kinh tế</a><a href="#gioi-thieu">Giới thiệu</a><a href="#hoi-dap">Hỏi đáp</a></nav>'
                    f'<h2 class="muc" id="bieu-do" style="margin-top:6px">Biểu đồ {e(tn)}</h2><div class="tv">{CHART(ma)}</div>'
                    f'<h2 class="muc" id="tin"><a href="/tin/moi-nhan/">Tin tức về {e(tn)} <span>›</span></a></h2>{tin_lq(loai_tin, 6)}'
                    f'{ta_html}{ho_so}{lich}'
                    f'<h2 class="muc">Mọi người cũng xem</h2>{ds_ma(n, m)}'
                    f'<h2 class="muc" id="gioi-thieu">Về {e(td)}</h2><div class="bai-noi"><p>{e(mo)}</p>' + "".join(f"<p>{e(p)}</p>" for p in doan) + "</div>"
                    f'<div id="hoi-dap">{hoi_html(hoi)}</div>{keo}</article>{SAN_HTML}')
            dat(duong, f"{tieu} – biểu đồ, phân tích kỹ thuật | GoldStreetVN",
                f"{tieu}: giá {tn} trực tiếp, biểu đồ nến theo giờ Việt Nam, tín hiệu phân tích kỹ thuật và tin tức liên quan. {mo}"[:300],
                f"📈 {e(ten)} · {e(tn)}", than, ld=faq_ld(hoi))
        # trang nhóm
        nhom_ql = [{"name": ten, "symbols": [{"name": m[1], "displayName": m[2]} for m in ds]}]
        them = ""
        if slug == "tien-te":
            them = (f'<h2 class="muc">Tỷ giá chéo trực tuyến</h2><div class="tv">{tv("forex-cross-rates", {"width": "100%", "height": 420, "currencies": ["EUR", "USD", "JPY", "GBP", "CHF", "AUD", "CAD", "NZD"], "isTransparent": True, "colorTheme": CHU_DE, "locale": "vi_VN"})}</div>'
                    f'<h2 class="muc">Bản đồ nhiệt tiền tệ</h2><div class="tv">{tv("forex-heat-map", {"width": "100%", "height": 420, "currencies": ["EUR", "USD", "JPY", "GBP", "CHF", "AUD", "CAD", "NZD"], "isTransparent": True, "colorTheme": CHU_DE, "locale": "vi_VN"})}</div>')
            nhom_ql = [{"name": "Cặp chính", "symbols": [{"name": "FX:EURUSD", "displayName": "EUR/USD"}] + [{"name": m[1], "displayName": m[2]} for m in ds[:6]]},
                       {"name": "Cặp chéo", "symbols": [{"name": m[1], "displayName": m[2]} for m in ds[6:11]]},
                       {"name": "Châu Á & VND", "symbols": [{"name": m[1], "displayName": m[2]} for m in ds[11:]]}]
        elif slug == "hang-hoa":
            nhom_ql = [{"name": "Kim loại", "symbols": [{"name": "OANDA:XAUUSD", "displayName": "Vàng"}, {"name": "OANDA:XAGUSD", "displayName": "Bạc"}] + [{"name": m[1], "displayName": m[2]} for m in ds[:3]]},
                       {"name": "Năng lượng", "symbols": [{"name": "TVC:USOIL", "displayName": "Dầu WTI"}] + [{"name": m[1], "displayName": m[2]} for m in ds[3:5]]},
                       {"name": "Nông sản", "symbols": [{"name": m[1], "displayName": m[2]} for m in ds[5:]]}]
        elif slug == "chi-so":
            them = f'<h2 class="muc">Bản đồ nhiệt S&P 500</h2><div class="tv">{tv("stock-heatmap", {"exchanges": [], "dataSource": "SPX500", "grouping": "sector", "blockSize": "market_cap_basic", "blockColor": "change", "locale": "vi_VN", "colorTheme": CHU_DE, "hasTopBar": False, "isTransparent": True, "width": "100%", "height": 520})}</div>'
        elif slug == "tien-dien-tu":
            them = f'<h2 class="muc">Bản đồ tiền điện tử</h2><div class="tv">{tv("crypto-coins-heatmap", {"dataSource": "Crypto", "blockSize": "market_cap_calc", "blockColor": "change", "locale": "vi_VN", "colorTheme": CHU_DE, "hasTopBar": False, "isTransparent": True, "width": "100%", "height": 520})}</div>'
        elif slug == "co-phieu":
            them = f'<h2 class="muc">Mã tăng / giảm mạnh nhất (Mỹ)</h2><div class="tv">{tv("hotlists", {"colorTheme": CHU_DE, "dateRange": "1D", "exchange": "US", "showChart": True, "locale": "vi_VN", "width": "100%", "height": 560, "isTransparent": True, "showSymbolLogo": True})}</div>'
        than = (h1(f"{ten} – giá trực tiếp hôm nay", e(doan[0])) + f'<div class="tv">{QUOTES(nhom_ql)}</div><h2 class="muc">Xem chi tiết từng mã</h2>{ds_ma(n)}{them}'
                f'<h2 class="muc">Điều cần biết</h2><div class="bai-noi">' + "".join(f"<p>{e(p)}</p>" for p in doan[1:]) + f'</div>{hoi_html(hoi_chung)}{tin_lq(loai_tin, 3)}{cuoi}')
        dat(f"/{slug}/", f"{ten} – bảng giá trực tiếp hôm nay, biểu đồ, phân tích | GoldStreetVN",
            f"Bảng giá {ten.lower()} trực tiếp: " + ", ".join(m[2] for m in ds[:8]) + ". Biểu đồ, phân tích kỹ thuật và tin liên quan theo giờ Việt Nam.",
            f"📈 Thị trường · {e(ten)}", than, ld=faq_ld(hoi_chung))

    # --- thị trường (tổng) ---
    than = (h1("Thị trường hôm nay", "Toàn cảnh giá vàng, tiền tệ, hàng hoá, chỉ số, cổ phiếu, tiền điện tử và trái phiếu — cập nhật trực tiếp, giờ Việt Nam.")
            + f'<div class="tv">{w.THI_TRUONG}</div>'
            + "".join(f'<h2 class="muc"><a href="/{n[0]}/">{e(n[1])} →</a></h2>{ds_ma(n)}' for n in NHOM) + cuoi)
    dat("/thi-truong/", "Thị trường tài chính hôm nay – vàng, tiền tệ, chỉ số, tiền điện tử | GoldStreetVN",
        "Toàn cảnh thị trường tài chính trực tiếp bằng tiếng Việt: giá vàng, tỷ giá ngoại tệ, hàng hoá, chỉ số chứng khoán, cổ phiếu, Bitcoin và lợi suất trái phiếu.",
        "📈 Thị trường", than)

    # --- biểu đồ ---
    ds_xem = ["OANDA:XAUUSD", "OANDA:XAGUSD", "TVC:DXY", "FX:EURUSD", "FX:USDJPY", "FX:GBPUSD", "FX:AUDUSD", "TVC:USOIL", "FOREXCOM:SPXUSD", "BITSTAMP:BTCUSD", "FRED:DGS10"]
    than = (h1("Biểu đồ trực tuyến", "Biểu đồ nến đầy đủ công cụ vẽ, chỉ báo, đổi khung thời gian; bấm danh sách bên phải để đổi mã. Giờ Việt Nam.")
            + f'<div class="tv">{CHART("OANDA:XAUUSD", 680, {"watchlist": ds_xem, "details": True, "hotlist": False, "calendar": False, "withdateranges": True})}</div>'
            + '<h2 class="muc">Biểu đồ theo nhóm</h2>' + "".join(f'<h3 style="margin:12px 0 4px">{e(n[1])}</h3>{ds_ma(n)}' for n in NHOM) + cuoi)
    dat("/bieu-do/", "Biểu đồ trực tuyến vàng, forex, chỉ số, Bitcoin – giờ Việt Nam | GoldStreetVN",
        "Biểu đồ nến trực tuyến miễn phí: vàng XAUUSD, EUR/USD, USD/JPY, DXY, dầu, S&P 500, Bitcoin; đầy đủ chỉ báo và công cụ vẽ, giờ Việt Nam.",
        "📊 Biểu đồ", than)

    # --- kỹ thuật ---
    tom = [("Vàng XAU/USD", "OANDA:XAUUSD"), ("Bạc XAG/USD", "TVC:SILVER"), ("EUR/USD", "FX:EURUSD"), ("USD/JPY", "FX:USDJPY"), ("GBP/USD", "FX:GBPUSD"),
           ("AUD/USD", "FX:AUDUSD"), ("USD/CAD", "FX:USDCAD"), ("USD/CHF", "FX:USDCHF"), ("Chỉ số DXY", "TVC:DXY"), ("EUR/JPY", "FX:EURJPY"), ("Ethereum", "BITSTAMP:ETHUSD"), ("Bitcoin", "BITSTAMP:BTCUSD")]
    hoi_kt = [("Tóm tắt kỹ thuật được tính thế nào?", "TradingView tổng hợp tín hiệu của các đường trung bình động (MA, EMA) và chỉ báo dao động (RSI, MACD, Stochastic…) rồi xếp thành Bán mạnh, Bán, Trung lập, Mua, Mua mạnh."),
              ("Có nên vào lệnh theo tín hiệu 'Mua mạnh' không?", "Không nên dùng riêng tín hiệu này. Đây là tổng hợp cơ học để tham khảo; hãy kết hợp lịch tin, vùng giá quan trọng và quản lý vốn.")]
    than = (h1("Tóm tắt kỹ thuật", "Tín hiệu kỹ thuật tổng hợp của vàng và các cặp tiền chính; bấm 1m, 5m, 1h, 1D… trên từng ô để đổi khung. Chỉ để tham khảo.")
            + '<div class="luoi2">' + "".join(f'<div><h3>{e(t)}</h3>{TA(m, 400)}</div>' for t, m in tom) + "</div>"
            + '<h2 class="muc">Công cụ kỹ thuật</h2><div class="kt">' + "".join(f'<a href="{h}">{t}</a>' for h, t in KY_THUAT[1:] + KY_THUAT_KHAC[1:]) + "</div>"
            + hoi_html(hoi_kt) + cuoi)
    dat("/ky-thuat/", "Tóm tắt kỹ thuật vàng, forex hôm nay – tín hiệu mua bán tổng hợp | GoldStreetVN",
        "Tóm tắt phân tích kỹ thuật XAUUSD, bạc, EUR/USD, USD/JPY, GBP/USD, DXY, Bitcoin: tín hiệu tổng hợp từ trung bình động và chỉ báo theo từng khung thời gian.",
        "📐 Kỹ thuật", than, ld=faq_ld(hoi_kt))
    than = (h1("Phân tích kỹ thuật vàng XAU/USD", "Bảng chi tiết: tín hiệu tổng hợp, nhóm chỉ báo dao động và nhóm trung bình động. Đổi khung thời gian ngay trên bảng.")
            + f'<div class="tv">{TA("OANDA:XAUUSD", 520, "multiple")}</div><h2 class="muc">Các cặp tiền chính</h2><div class="luoi2">'
            + "".join(f'<div><h3>{e(t)}</h3>{TA(m, 520, "multiple")}</div>' for t, m in tom[2:6]) + "</div>"
            + '<h2 class="muc">Phân tích kỹ thuật từng mã</h2>' + ds_ma(NHOM[0]) + cuoi)
    dat("/ky-thuat/phan-tich-ky-thuat/", "Phân tích kỹ thuật XAUUSD và forex – chỉ báo, trung bình động | GoldStreetVN",
        "Phân tích kỹ thuật chi tiết vàng XAUUSD và các cặp tiền chính: tín hiệu RSI, MACD, Stochastic, MA, EMA tổng hợp theo khung 1 phút đến 1 tháng.",
        "📐 Kỹ thuật · Phân tích kỹ thuật", than)
    than = (h1("Trung bình động (Moving Average) các cặp tiền", "Bảng sàng lọc forex theo tín hiệu trung bình động (SMA, EMA 10–200). Bấm tiêu đề cột để sắp xếp.")
            + f'<div class="tv">{SCREEN("forex", "moving_averages")}</div><div class="bai-noi">'
            "<p>Đường trung bình động (MA) là giá trung bình của N nến gần nhất, giúp làm mượt biến động để nhìn xu hướng. SMA tính trung bình đều; EMA ưu tiên nến gần hơn nên phản ứng nhanh hơn.</p>"
            "<p>Cách đọc phổ biến: giá nằm trên MA 200 thường được coi là xu hướng lớn tăng; MA ngắn cắt lên MA dài (giao cắt vàng) là tín hiệu tăng, cắt xuống (giao cắt tử thần) là tín hiệu giảm. MA hay trễ so với giá, nên dễ nhiễu khi thị trường đi ngang.</p></div>"
            + cuoi)
    dat("/ky-thuat/trung-binh-dong/", "Trung bình động MA, EMA các cặp tiền – bảng tín hiệu | GoldStreetVN",
        "Bảng tín hiệu trung bình động SMA, EMA 10, 20, 50, 100, 200 của các cặp tiền forex, kèm giải thích cách đọc MA cho người mới.", "📐 Kỹ thuật · Trung bình động", than)
    than = (h1("Chỉ báo kỹ thuật các cặp tiền", "Bảng sàng lọc forex theo nhóm chỉ báo dao động: RSI, Stochastic, CCI, ADX, Momentum, MACD…")
            + f'<div class="tv">{SCREEN("forex", "oscillators")}</div><div class="bai-noi">'
            "<p>RSI đo sức mạnh tương đối trên thang 0–100: trên 70 thường gọi là quá mua, dưới 30 là quá bán. Stochastic so giá đóng cửa với biên độ gần đây. MACD đo khoảng cách hai đường EMA để thấy đà tăng/giảm. ADX đo độ mạnh của xu hướng, không cho biết hướng.</p>"
            "<p>Chỉ báo dao động hữu ích khi thị trường đi ngang; trong xu hướng mạnh, RSI có thể ở vùng quá mua/quá bán rất lâu. Không nên dùng một chỉ báo đơn lẻ để vào lệnh.</p></div>" + cuoi)
    dat("/ky-thuat/chi-bao/", "Chỉ báo kỹ thuật RSI, MACD, Stochastic các cặp tiền | GoldStreetVN",
        "Bảng chỉ báo kỹ thuật RSI, MACD, Stochastic, CCI, ADX của các cặp tiền forex cập nhật trực tiếp, kèm cách đọc cho người mới.", "📐 Kỹ thuật · Chỉ báo", than)
    than = (h1("Mô hình nến Nhật phổ biến", "12 mô hình nến hay gặp khi giao dịch vàng và forex, hình minh hoạ và cách hiểu ngắn gọn.")
            + '<div class="nen-ds">' + "".join(f'<div><h3>{e(t)}</h3><span class="nhan">{e(k)}</span>{svg_nen(ns)}<p>{e(m)}</p></div>' for t, k, ns, m in NEN) + "</div>"
            + '<div class="bai-noi" style="margin-top:16px"><p>Mô hình nến có độ tin cậy cao hơn khi xuất hiện ở vùng hỗ trợ/kháng cự quan trọng, trên khung thời gian lớn (H4, D1) và được nến sau xác nhận. Một mô hình đơn lẻ không đủ để vào lệnh.</p></div>'
            + cuoi)
    dat("/ky-thuat/mo-hinh-nen/", "Mô hình nến Nhật: Doji, Búa, Nhấn chìm, Sao mai… có hình minh hoạ | GoldStreetVN",
        "Tổng hợp 12 mô hình nến Nhật phổ biến: Doji, Búa, Người treo cổ, Sao băng, Nhấn chìm, Sao mai, Sao hôm, Ba chàng lính trắng, Ba con quạ đen, có hình minh hoạ.",
        "📐 Kỹ thuật · Mô hình nến", than)

    # --- công cụ tự tính ---
    hp_js = "<script>window.HP=" + json.dumps([[s[0], int(s[2].rstrip("$"))] for s in w.SAN], ensure_ascii=False) + "</script>"
    def cong_cu(duong, td, mo, dau, gioi, form, nut, ham, giai, hoi=None):
        than = (h1(gioi[0], gioi[1]) + f'<form class="cc" onsubmit="event.preventDefault();{ham}()">{form}<button>{nut}</button></form>'
                f'<div class="kq" id="kq">Nhập số rồi bấm “{nut}”.</div><div class="bai-noi">' + "".join(f"<p>{p}</p>" for p in giai) + "</div>"
                + (hoi_html(hoi) if hoi else "") + hp_js + CC_JS + cuoi)
        dat(duong, td, mo, dau, than, ld=faq_ld(hoi) if hoi else None)
    LOT = '<label>Khối lượng (lot)<input id="lot" inputmode="decimal" value="1"></label>'
    GIA = '<label class="can-gia">Giá hiện tại (cặp USD/xxx)<input id="gia" inputmode="decimal" placeholder="xem bảng giá"></label>'
    SPS = '<label>Mã giao dịch<select id="sp" class="sp"></select></label>'
    cong_cu("/cong-cu/may-tinh-pip/", "Máy tính giá trị pip vàng, forex – 1 pip bao nhiêu tiền | GoldStreetVN",
            "Tính giá trị 1 pip theo lot cho vàng XAUUSD, bạc, EUR/USD, GBP/USD, USD/JPY, Bitcoin. Biết ngay 1 giá vàng bằng bao nhiêu USD mỗi lot.",
            "🧮 Công cụ · Máy tính pip", ("Máy tính giá trị pip", "Biết trước mỗi pip giá chạy bằng bao nhiêu tiền để đặt dừng lỗ và khối lượng hợp lý."),
            SPS + LOT + GIA, "Tính", "pip",
            ["Quy ước trên công cụ: vàng 1 lot = 100 oz, 1 pip = 0,1$ giá; bạc 1 lot = 5.000 oz, 1 pip = 0,01$; cặp tiền 1 lot = 100.000 đơn vị, 1 pip = 0,0001 (cặp có JPY là 0,01).",
             "Cặp có USD đứng sau (EUR/USD, XAU/USD…) thì giá trị pip cố định theo USD. Cặp có USD đứng trước (USD/JPY, USD/CAD…) cần giá hiện tại để đổi ra USD.",
             "Một số sàn tính pip vàng là 0,01$ hoặc hợp đồng khác 100 oz — hãy xem đặc tả hợp đồng trên sàn của bạn."],
            [("1 lot vàng giá chạy 1$ thì lãi lỗ bao nhiêu?", "Với hợp đồng tiêu chuẩn 100 oz, giá vàng chạy 1$ tương đương 100$ cho 1 lot, 10$ cho 0,1 lot, 1$ cho 0,01 lot."),
             ("1 pip EUR/USD bao nhiêu tiền?", "Với 1 lot tiêu chuẩn (100.000 EUR), 1 pip (0,0001) bằng 10$.")])
    cong_cu("/cong-cu/tinh-ky-quy/", "Công cụ tính ký quỹ (margin) vàng, forex theo đòn bẩy | GoldStreetVN",
            "Tính tiền ký quỹ cần có khi mở lệnh vàng XAUUSD, EUR/USD, USD/JPY… theo khối lượng lot và đòn bẩy 1:50 đến 1:2000.",
            "🧮 Công cụ · Tính ký quỹ", ("Công cụ tính ký quỹ", "Số tiền sàn giữ lại khi bạn mở lệnh, tuỳ khối lượng và đòn bẩy."),
            SPS + LOT + '<label>Giá hiện tại<input id="gia" inputmode="decimal" placeholder="xem bảng giá"></label>'
            + '<label>Đòn bẩy<select id="dbs">' + "".join(f'<option value="{x}"{" selected" if x == 500 else ""}>1:{x}</option>' for x in (30, 50, 100, 200, 400, 500, 1000, 2000)) + "</select></label>",
            "Tính", "kyQuy",
            ["Ký quỹ = giá trị hợp đồng ÷ đòn bẩy. Ví dụ đọc kết quả: đòn bẩy càng cao, ký quỹ càng ít nhưng tài khoản càng dễ bị cháy khi giá đi ngược.",
             "Đòn bẩy cao không làm lệnh lãi nhiều hơn — lãi lỗ chỉ phụ thuộc khối lượng lot và số pip giá chạy."],
            [("Đòn bẩy 1:500 nghĩa là gì?", "Bạn chỉ cần ký quỹ 1/500 giá trị hợp đồng để mở lệnh. Lãi lỗ vẫn tính trên toàn bộ giá trị hợp đồng nên rủi ro lớn.")])
    cong_cu("/cong-cu/tinh-lai-lo/", "Công cụ tính lãi lỗ lệnh vàng, forex theo lot | GoldStreetVN",
            "Tính lãi lỗ lệnh mua/bán vàng XAUUSD, EUR/USD, USD/JPY… theo giá mở, giá đóng và khối lượng lot; kèm số tiền hoàn phí nhận lại theo từng sàn.",
            "🧮 Công cụ · Tính lãi lỗ", ("Công cụ tính lãi lỗ", "Nhập giá mở, giá đóng và khối lượng để biết lệnh lãi lỗ bao nhiêu USD."),
            SPS + '<label>Chiều lệnh<select id="chieu"><option value="1">Mua (Buy)</option><option value="-1">Bán (Sell)</option></select></label>' + LOT
            + '<label>Giá mở lệnh<input id="mo" inputmode="decimal"></label><label>Giá đóng lệnh<input id="dong" inputmode="decimal"></label>',
            "Tính", "laiLo",
            ["Lãi lỗ trên công cụ chưa tính phí qua đêm (swap), hoa hồng và chênh lệch giá (spread) của sàn.",
             "Với vàng, bảng dưới kết quả cho biết số tiền hoàn phí bạn nhận lại theo khối lượng nếu mở tài khoản qua link hoàn phí — tính theo lot đã giao dịch, lãi hay lỗ đều nhận."])
    cong_cu("/cong-cu/tinh-khoi-luong-lot/", "Tính khối lượng lot theo % rủi ro – quản lý vốn vàng, forex | GoldStreetVN",
            "Tính khối lượng lot tối đa theo số vốn, % rủi ro chấp nhận và số pip dừng lỗ cho vàng XAUUSD và các cặp tiền. Công cụ quản lý vốn miễn phí.",
            "🧮 Công cụ · Khối lượng lot", ("Tính khối lượng lot theo rủi ro", "Quy tắc quản lý vốn: mỗi lệnh chỉ chấp nhận mất một phần nhỏ tài khoản."),
            SPS + '<label>Vốn tài khoản ($)<input id="von" inputmode="decimal"></label><label>Rủi ro mỗi lệnh (%)<input id="rr" inputmode="decimal" value="1"></label>'
            + '<label>Dừng lỗ (pip)<input id="sl" inputmode="decimal"></label>' + GIA, "Tính", "lot",
            ["Nhiều người giao dịch lâu năm chỉ chấp nhận mất 1–2% tài khoản mỗi lệnh để sống sót qua chuỗi thua.",
             "Với vàng, 1 pip = 0,1$ giá: dừng lỗ 5$ giá tương đương 50 pip."])
    cong_cu("/cong-cu/fibonacci/", "Công cụ tính Fibonacci hồi quy và mở rộng | GoldStreetVN",
            "Tính các mức Fibonacci 23,6%, 38,2%, 50%, 61,8%, 78,6% và mở rộng 127,2%, 161,8% từ đỉnh và đáy cho vàng, forex.",
            "🧮 Công cụ · Fibonacci", ("Công cụ tính Fibonacci", "Nhập đỉnh, đáy của sóng gần nhất để có các mức hồi và mức mở rộng."),
            '<label>Đỉnh (giá cao)<input id="cao" inputmode="decimal"></label><label>Đáy (giá thấp)<input id="thap" inputmode="decimal"></label>'
            '<label>Xu hướng<select id="xu"><option value="tang">Tăng (đo từ đáy lên đỉnh)</option><option value="giam">Giảm (đo từ đỉnh xuống đáy)</option></select></label>',
            "Tính", "fibo",
            ["Trong xu hướng tăng, giá hay điều chỉnh về các mức 38,2%–61,8% trước khi đi tiếp; mức mở rộng 127,2% và 161,8% thường dùng làm mục tiêu chốt lời.",
             "Fibonacci chỉ là vùng tham khảo, nên kết hợp với hỗ trợ/kháng cự và mô hình nến."])
    cong_cu("/cong-cu/tinh-pivot/", "Công cụ tính điểm pivot: Cổ điển, Fibonacci, Camarilla, Woodie | GoldStreetVN",
            "Tính điểm pivot, hỗ trợ S1–S3 và kháng cự R1–R3 theo 4 kiểu Cổ điển, Fibonacci, Camarilla, Woodie từ giá cao, thấp, đóng cửa phiên trước.",
            "🧮 Công cụ · Điểm pivot", ("Công cụ tính điểm pivot", "Nhập giá cao, thấp, đóng cửa của phiên (ngày/tuần) trước."),
            '<label>Giá cao<input id="cao" inputmode="decimal"></label><label>Giá thấp<input id="thap" inputmode="decimal"></label><label>Giá đóng cửa<input id="dong" inputmode="decimal"></label>',
            "Tính", "pivot",
            ["Điểm pivot là mốc cân bằng của phiên; giá trên pivot thường được coi là thiên tăng, dưới pivot thiên giảm. R1–R3 là các mức kháng cự, S1–S3 là các mức hỗ trợ.",
             "Vàng giao dịch gần 24 giờ nên mỗi sàn có thể chốt giá đóng cửa ngày khác nhau; hãy dùng cùng một nguồn dữ liệu."])
    ghi_kt = '<p class="nho">Công cụ tính ngay trên máy bạn, không lưu số liệu nhập.</p>'
    than = (h1("Điểm pivot hôm nay", "Tự tính điểm pivot cho vàng và các cặp tiền từ giá phiên trước.")
            + f'<form class="cc" onsubmit="event.preventDefault();pivot()"><label>Giá cao<input id="cao" inputmode="decimal"></label><label>Giá thấp<input id="thap" inputmode="decimal"></label><label>Giá đóng cửa<input id="dong" inputmode="decimal"></label><button>Tính</button></form><div class="kq" id="kq">Lấy giá cao, thấp, đóng cửa của nến ngày hôm qua trên biểu đồ bên dưới.</div>{ghi_kt}'
            + f'<div class="tv">{CHART("OANDA:XAUUSD", 460, {"interval": "D"})}</div><div class="bai-noi"><p>Cách dùng: chọn khung D (ngày) trên biểu đồ, rê chuột vào nến hôm qua để đọc giá Cao (H), Thấp (L), Đóng cửa (C), rồi nhập vào ô trên.</p></div>'
            + hp_js + CC_JS + cuoi)
    dat("/ky-thuat/diem-pivot/", "Điểm pivot vàng XAUUSD, forex hôm nay – hỗ trợ, kháng cự | GoldStreetVN",
        "Tính điểm pivot, hỗ trợ và kháng cự hôm nay cho vàng XAUUSD và các cặp tiền theo kiểu Cổ điển, Fibonacci, Camarilla, Woodie.", "📐 Kỹ thuật · Điểm pivot", than)

    # chuyển đổi tiền tệ
    than = (h1("Chuyển đổi tiền tệ", "Đổi nhanh USD, VND, EUR, JPY, KRW, CNY… theo tỷ giá tham khảo quốc tế cập nhật hằng ngày.")
            + '<form class="cc" onsubmit="event.preventDefault();doi()"><label>Số tiền<input id="so" inputmode="decimal" value="1"></label><label>Từ<select id="tu"></select></label>'
              '<label>Sang<select id="sang"></select></label><button type="button" id="dao">⇄ Đảo chiều</button></form><div class="kq" id="kq">Đang tải tỷ giá…</div>'
            + f'<h2 class="muc">Tỷ giá chéo trực tuyến</h2><div class="tv">{tv("forex-cross-rates", {"width": "100%", "height": 400, "currencies": ["USD", "EUR", "JPY", "GBP", "CNY", "KRW", "SGD", "AUD"], "isTransparent": True, "colorTheme": CHU_DE, "locale": "vi_VN"})}</div>'
            + DOI_JS + hoi_html([("Tỷ giá trên công cụ có phải tỷ giá ngân hàng không?", "Không. Đây là tỷ giá tham khảo quốc tế; ngân hàng và tiệm vàng mua bán theo giá riêng có chênh lệch.")]) + cuoi)
    dat("/cong-cu/chuyen-doi-tien-te/", "Chuyển đổi tiền tệ USD sang VND, EUR, JPY, KRW hôm nay | GoldStreetVN",
        "Công cụ chuyển đổi tiền tệ miễn phí: đổi USD sang VND, EUR, Yên Nhật, Won, Nhân dân tệ và ngược lại theo tỷ giá tham khảo quốc tế.", "🧮 Công cụ · Chuyển đổi tiền tệ", than)

    # bản đồ / sàng lọc
    TIEN8 = ["EUR", "USD", "JPY", "GBP", "CHF", "AUD", "CAD", "NZD", "CNY"]
    ban_do = [
     ("/cong-cu/ban-do-nhiet-tien-te/", "Bản đồ nhiệt tiền tệ – đồng tiền nào mạnh nhất hôm nay | GoldStreetVN", "Bản đồ nhiệt tiền tệ cho biết đồng tiền nào đang mạnh, yếu so với các đồng còn lại: USD, EUR, JPY, GBP, CHF, AUD, CAD, NZD.",
      "Bản đồ nhiệt tiền tệ", "Ô xanh: đồng tiền ở hàng tăng so với đồng ở cột; ô đỏ: giảm. Nhìn nhanh đồng nào mạnh nhất, yếu nhất trong ngày.",
      tv("forex-heat-map", {"width": "100%", "height": 520, "currencies": TIEN8, "isTransparent": True, "colorTheme": CHU_DE, "locale": "vi_VN"})),
     ("/cong-cu/ty-gia-cheo/", "Tỷ giá chéo trực tuyến các đồng tiền chính | GoldStreetVN", "Bảng tỷ giá chéo trực tuyến giữa USD, EUR, JPY, GBP, CHF, AUD, CAD, NZD, CNY cập nhật liên tục.",
      "Tỷ giá chéo trực tuyến", "Bảng tỷ giá giữa từng cặp đồng tiền chính, cập nhật liên tục.",
      tv("forex-cross-rates", {"width": "100%", "height": 520, "currencies": TIEN8, "isTransparent": True, "colorTheme": CHU_DE, "locale": "vi_VN"})),
     ("/cong-cu/ban-do-nhiet-co-phieu/", "Bản đồ nhiệt cổ phiếu S&P 500 hôm nay | GoldStreetVN", "Bản đồ nhiệt cổ phiếu S&P 500 theo ngành và vốn hoá: nhìn nhanh nhóm nào tăng, giảm mạnh trong phiên.",
      "Bản đồ nhiệt cổ phiếu S&P 500", "Ô càng to là công ty càng lớn; xanh là tăng, đỏ là giảm trong phiên.",
      tv("stock-heatmap", {"exchanges": [], "dataSource": "SPX500", "grouping": "sector", "blockSize": "market_cap_basic", "blockColor": "change", "locale": "vi_VN", "colorTheme": CHU_DE, "hasTopBar": True, "isTransparent": True, "width": "100%", "height": 640})),
     ("/cong-cu/ban-do-tien-dien-tu/", "Bản đồ nhiệt tiền điện tử hôm nay | GoldStreetVN", "Bản đồ nhiệt thị trường tiền điện tử theo vốn hoá: Bitcoin, Ethereum, XRP, Solana tăng giảm bao nhiêu trong 24 giờ.",
      "Bản đồ tiền điện tử", "Ô càng to là đồng có vốn hoá càng lớn; xanh tăng, đỏ giảm.",
      tv("crypto-coins-heatmap", {"dataSource": "Crypto", "blockSize": "market_cap_calc", "blockColor": "change", "locale": "vi_VN", "colorTheme": CHU_DE, "hasTopBar": True, "isTransparent": True, "width": "100%", "height": 640})),
     ("/cong-cu/sang-loc-co-phieu/", "Sàng lọc cổ phiếu Mỹ miễn phí | GoldStreetVN", "Bộ sàng lọc cổ phiếu Mỹ: lọc theo hiệu suất, định giá, cổ tức, tín hiệu kỹ thuật.",
      "Sàng lọc cổ phiếu", "Cổ phiếu Mỹ. Bấm tiêu đề cột để sắp xếp, đổi bộ lọc ở thanh công cụ.",
      SCREEN("america", "overview", 680)),
     ("/cong-cu/sang-loc-tien-dien-tu/", "Sàng lọc tiền điện tử theo vốn hoá, khối lượng | GoldStreetVN", "Bảng sàng lọc tiền điện tử: giá, vốn hoá, khối lượng 24 giờ, biến động và tín hiệu kỹ thuật.",
      "Sàng lọc tiền điện tử", "Bấm tiêu đề cột để sắp xếp theo vốn hoá, khối lượng hay mức tăng giảm.",
      tv("crypto-mkt-screener", {"width": "100%", "height": 620, "defaultColumn": "overview", "screener_type": "crypto_mkt", "displayCurrency": "USD", "colorTheme": CHU_DE, "locale": "vi_VN", "isTransparent": True})),
    ]
    for duong, td, mo, t, gt, wg in ban_do:
        dat(duong, td, mo, f"🧮 Công cụ · {t}", h1(t, gt) + f'<div class="tv">{wg}</div>' + cuoi)

    # lịch nghỉ giao dịch
    hom = datetime.date.today()
    le = sorted([x for y in (hom.year, hom.year + 1) for x in ngay_le(y) if x[0] >= hom])[:14]
    THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
    bang = ('<div style="overflow-x:auto"><table><thead><tr><th>Ngày</th><th>Ngày lễ</th><th>Ảnh hưởng tới giao dịch</th></tr></thead><tbody>'
            + "".join(f"<tr><td style='white-space:nowrap'>{THU[d.weekday()]}, {d:%d/%m/%Y}</td><td>{e(t)}</td><td>{e(a)}</td></tr>" for d, t, a in le) + "</tbody></table></div>")
    hoi_le = [("Ngày lễ Mỹ có giao dịch vàng không?", "Thường vẫn mở nhưng đóng cửa sớm hơn bình thường và thanh khoản thấp; một số ngày như Giáng sinh, Năm mới, Thứ Sáu Tuần Thánh nhiều sàn nghỉ hẳn. Giờ chính xác theo thông báo của sàn."),
              ("Vì sao ngày lễ dễ có biến động bất thường?", "Ít người giao dịch nên chỉ một lệnh lớn cũng có thể làm giá giật mạnh, spread giãn rộng.")]
    than = (h1("Lịch nghỉ giao dịch", "Các ngày lễ sắp tới ảnh hưởng giờ giao dịch vàng, forex và chứng khoán Mỹ. Ngày theo giờ Mỹ; giờ đóng/mở cụ thể theo thông báo của sàn bạn dùng.")
            + bang + hoi_html(hoi_le) + cuoi)
    dat("/cong-cu/lich-nghi-giao-dich/", "Lịch nghỉ giao dịch vàng, forex các ngày lễ sắp tới | GoldStreetVN",
        "Lịch nghỉ lễ ảnh hưởng giờ giao dịch vàng XAUUSD, forex và chứng khoán Mỹ: Giáng sinh, Năm mới, Good Friday, Lễ Tạ ơn, Quốc khánh Mỹ…", "🧮 Công cụ · Lịch nghỉ giao dịch", than, ld=faq_ld(hoi_le))

    # công cụ (tổng)
    nhom_cc = [("Lịch", CONG_CU_LICH), ("Công cụ tính", CONG_CU_TINH), ("Bản đồ & sàng lọc", CONG_CU_BAN_DO), ("Kỹ thuật", KY_THUAT)]
    than = (h1("Công cụ giao dịch", "Lịch kinh tế, máy tính pip, ký quỹ, lãi lỗ, khối lượng lot, Fibonacci, pivot, chuyển đổi tiền tệ, bản đồ nhiệt — miễn phí, bằng tiếng Việt.")
            + "".join(f'<h2 class="muc">{t}</h2><div class="kt">' + "".join(f'<a href="{h}">{x}</a>' for h, x in ds) + "</div>" for t, ds in nhom_cc) + cuoi)
    dat("/cong-cu/", "Công cụ giao dịch vàng, forex miễn phí – máy tính pip, ký quỹ, lãi lỗ | GoldStreetVN",
        "Bộ công cụ giao dịch miễn phí: lịch kinh tế, máy tính pip, ký quỹ, lãi lỗ lot vàng, khối lượng lot theo rủi ro, Fibonacci, pivot, chuyển đổi tiền tệ, bản đồ nhiệt.",
        "🧮 Công cụ", than)

    # --- tin theo mục + tin nhanh + phân tích ---
    for t, s in TIN_MUC:
        ds = [b for b in BAI if b["loai"] == t]
        than = h1(f"Tin {t.lower()} mới nhất") + (w.ds_tin_anh(ds) if ds else '<p class="nho" style="margin-bottom:8px">Chưa có bài mới trong mục này — tin mới nhất:</p>' + w.ds_tin_anh(BAI[:6])) + cuoi
        dat(f"/tin/{s}/", f"Tin {t.lower()} mới nhất hôm nay | GoldStreetVN", f"Tổng hợp tin {t.lower()} mới nhất bằng tiếng Việt, viết dễ hiểu, cập nhật nhiều lần mỗi ngày.",
            f"📰 Tin tức · {e(t)}", than)
    than = h1("Tin nhanh thị trường", "Tin ngắn cập nhật nhiều lần mỗi ngày, giờ Việt Nam. Chấm đỏ là tin nóng có thể làm vàng/USD biến động mạnh.") + w.dong_tin() + cuoi
    dat("/tin-nhanh/", "Tin nhanh vàng, forex, kinh tế – cập nhật liên tục | GoldStreetVN",
        "Tin nhanh thị trường bằng tiếng Việt: giá vàng, USD, Fed, số liệu Mỹ, dầu, chứng khoán — cập nhật liên tục theo giờ Việt Nam.", "📰 Tin nhanh", than)
    # --- Tin mới nhận · Phổ biến nhất · Tin nóng hổi (kiểu Investing, anh 5/12/2026) ---
    def dong_ds(ds):
        return '<ul class="ds-tin ds-trang">' + "".join(f'<li><span class="gio">{g} · {n[8:]}/{n[5:7]}</span><a href="{h}">{e(c)}</a></li>' for n, g, c, h in ds) + "</ul>"
    ds = [(b["ngay"], b["gio"], b["tieu_de"], f'/tin/{b["slug"]}/') for b in BAI]
    ds += [(x["ngay"], x["gio"], x["chu"], f'/tin/{x["tin"]}/' if x.get("tin") else "/tin-nhanh/") for x in w.TIN if not x.get("tin")]
    ds.sort(key=lambda x: (x[0], x[1]), reverse=True)
    than = (h1("Bản tin tài chính mới nhất", "Tin vàng, forex, kinh tế mới nhất theo thời gian, viết lại bằng tiếng Việt và ghi nguồn báo gốc.")
            + w.ds_tin_anh(BAI, w.TIN, 80)
            + '<p class="nho" style="margin-top:12px"><a href="/tin-nhanh/" style="color:var(--vang)">Xem tin nhanh từng giờ →</a></p>' + cuoi)
    dat("/tin/moi-nhan/", "Tin mới nhận – tin vàng, forex, kinh tế mới nhất | GoldStreetVN",
        "Tin mới nhận theo thời gian: giá vàng, USD, Fed, số liệu kinh tế Mỹ, dầu và chứng khoán — cập nhật liên tục bằng tiếng Việt, giờ Việt Nam.", "📰 Tin tức · Tin mới nhận", than)
    nong = [x for x in w.TIN if x["nong"]]
    ds_n = [(x["ngay"], x["gio"], x["chu"], f'/tin/{x["tin"]}/' if x.get("tin") else "/tin-nhanh/") for x in nong]
    than = (h1("Tin nóng hổi", "Tin có thể làm vàng và USD biến động mạnh: Fed, NFP, CPI, giá vàng/USD chạy mạnh. Giờ Việt Nam.")
            + ('<div class="ds-tin-anh">' + "".join(w.tin_nhanh_anh(x) for x in nong[:60]) + "</div>" if nong else '<p class="nho">Chưa có tin nóng mới, xem <a href="/tin/moi-nhan/" style="color:var(--vang)">tin mới nhận</a>.</p>') + cuoi)
    dat("/tin/nong-hoi/", "Tin nóng hổi vàng, USD, Fed hôm nay | GoldStreetVN",
        "Tin nóng hổi làm giá vàng và đồng USD biến động: quyết định Fed, NFP, CPI, giá vàng tăng giảm mạnh — cập nhật nhanh bằng tiếng Việt.", "📰 Tin tức · Tin nóng hổi", than)
    than = (h1("Tin phổ biến nhất", "Xếp theo lượt đọc thật của bạn đọc GoldStreetVN trong 7 ngày qua.")
            + f'<div id="pb-trang"><div class="ds-tin-anh">{"".join(w.tin_anh(b) for b in BAI[:10])}</div><p class="nho pb-ghi" style="margin-top:8px">Đang thống kê lượt đọc — tạm hiện bài mới nhất.</p></div>'
            + '<script>(function(){var h=document.getElementById("pb-trang");if(!h||!window.fetch)return;'
              'Promise.all([fetch("/api/pho-bien?n=20").then(function(r){return r.json()}),fetch("/tin/bai.json").then(function(r){return r.json()})]).then(function(k){'
              'var ds=(k[0].bai||[]).filter(function(x){return k[1][x.slug]});if(ds.length<3)return;var o=h.querySelector(".ds-tin-anh");o.innerHTML="";'
              'ds.forEach(function(x){var b=k[1][x.slug],a=document.createElement("a");a.className="tin-anh";a.href="/tin/"+x.slug+"/";'
              'a.innerHTML=(b.a?\'<img loading="lazy" width="160" height="100" alt="" src="/anh/tin/\'+b.a+\'">\':"<span class=anh-trong></span>")+"<div><h3></h3><p></p><span class=nho></span></div>";'
              'a.querySelector("h3").textContent=b.t;a.querySelector("p").textContent=b.m;a.querySelector(".nho").textContent="Theo "+b.n+" • "+x.xem+" lượt đọc";o.appendChild(a)});'
              'h.querySelector(".pb-ghi").textContent="Theo lượt đọc 7 ngày qua";})["catch"](function(){})})();</script>' + cuoi)
    dat("/tin/pho-bien/", "Tin phổ biến nhất – bài được đọc nhiều | GoldStreetVN",
        "Những bài tin vàng, forex, kinh tế được bạn đọc GoldStreetVN đọc nhiều nhất trong 7 ngày qua.", "📰 Tin tức · Phổ biến nhất", than)
    than = (h1("Phân tích & nhận định thị trường", "Bài phân tích giải thích vì sao tin tức quan trọng với vàng và USD, kèm tín hiệu kỹ thuật tổng hợp. Chỉ để tham khảo, không phải lời khuyên đầu tư.")
            + w.luoi_tin(BAI[:4])
            + '<h2 class="muc">Phân tích mới nhất</h2><nav class="the-lich">' + "".join(f'<a href="#{s}">{e(t)}</a>' for t, s in TIN_MUC[:4] if any(b["loai"] == t for b in BAI)) + "</nav>"
            + "".join(f'<h3 class="muc" id="{s}"><a href="/tin/{s}/">{e(t)} <span>›</span></a></h3>' + w.ds_tin_anh([b for b in BAI if b["loai"] == t]) for t, s in TIN_MUC[:4] if any(b["loai"] == t for b in BAI))
            + f'<h2 class="muc">Tín hiệu kỹ thuật hôm nay</h2><div class="luoi2"><div><h3>Vàng XAU/USD</h3>{TA("OANDA:XAUUSD", 400)}</div><div><h3>Chỉ số DXY</h3>{TA("TVC:DXY", 400)}</div></div>'
            + cuoi)
    dat("/phan-tich/", "Phân tích thị trường vàng, forex hôm nay – nhận định XAUUSD | GoldStreetVN",
        "Phân tích và nhận định thị trường vàng XAUUSD, USD, forex, kinh tế thế giới bằng tiếng Việt, kèm tín hiệu kỹ thuật tổng hợp.", "🔎 Phân tích", than)

    # --- nhà môi giới ---
    HD = {"Exness": "exness", "VT Markets": "vt-markets", "StarTrader": "star-trader", "ThinkMarkets": "thinkmarkets", "GTC": "gtc"}  # trang từng sàn trên backcomautomatic.com
    bang_san = ('<div style="overflow-x:auto"><table><thead><tr><th>Sàn</th><th style="text-align:right">Hoàn phí / lot vàng</th><th>Mở tài khoản</th><th>Hướng dẫn</th></tr></thead><tbody>'
                + "".join(f'<tr><td><b>{e(t)}</b></td><td class="so tt">{h}</td><td><a href="{l}" rel="sponsored noopener" target="_blank" style="color:var(--vang);font-weight:700">Mở qua link hoàn phí →</a></td><td><a href="https://backcomautomatic.com/backcom-{HD[t]}/" style="color:var(--mo);text-decoration:underline">Cách nhận hoàn phí {e(t)}</a></td></tr>' for t, a, h, l in w.SAN)
                + "</tbody></table></div>")
    hoi_s = [("Hoàn phí (backcom) là gì?", "Khi bạn mở tài khoản qua link đối tác, sàn trả hoa hồng cho đối tác; đối tác chia lại cho bạn một phần theo mỗi lot đã giao dịch, lãi hay lỗ đều nhận."),
             ("Hoàn phí có làm giá giao dịch đắt hơn không?", "Tuỳ loại tài khoản: link có mức hoàn cao hơn thường đi kèm spread cao hơn. Hãy so sánh tổng chi phí trước khi chọn."),
             ("GoldStreetVN có phải sàn giao dịch không?", "Không. Chúng tôi là trang tin, không giữ tiền của bạn; tiền nằm trong tài khoản của bạn tại sàn.")]
    than = (h1("Nhà môi giới có hoàn phí khi giao dịch vàng", "Các sàn đang có chương trình hoàn phí qua đối tác của cộng đồng Bảo Đại Trading Academy. Mức hoàn tính theo mỗi lot vàng đã giao dịch.")
            + bang_san + SAN_HTML + '<h2 class="muc">Cách nhận hoàn phí</h2><div class="bai-noi"><p>1. Mở tài khoản mới qua link trên (hoặc chuyển tài khoản cũ về đối tác nếu sàn cho phép).</p>'
              '<p>2. Nhắn Telegram @baodai1994 mã tài khoản để được ghi nhận.</p><p>3. Giao dịch như bình thường; hoàn phí được trả theo chu kỳ của từng sàn. Chi tiết từng bước xem tại <a href="https://backcomdasan.com/" style="color:var(--vang)">backcomdasan.com</a>.</p></div>'
            + hoi_html(hoi_s) + keo)
    dat("/nha-moi-gioi/", "Sàn có hoàn phí khi giao dịch vàng – Exness, VT Markets, StarTrader | GoldStreetVN",
        "Danh sách sàn có hoàn phí (backcom) khi giao dịch vàng: Exness 8$, VT Markets 25$, StarTrader 20$, ThinkMarkets 20$, GTC 30$ mỗi lot. Cách nhận hoàn phí.",
        "🏦 Nhà môi giới", than, ld=faq_ld(hoi_s))
    return urls
