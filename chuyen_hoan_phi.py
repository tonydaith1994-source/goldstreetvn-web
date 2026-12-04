# Chuyển trang hoàn phí cũ (trang chủ backcomdasan.com trước 4/12/2026) sang /hoan-phi/
# Nguồn: bd-website/index_backcom_truoc_tin_tuc_0412.html -> _len/hoan-phi/index.html
import pathlib
B = pathlib.Path(r"E:\CLAUDE-DATA\du_an\bd-website")
s = (B / "index_backcom_truoc_tin_tuc_0412.html").read_text(encoding="utf-8")
thay = [
    ('href="https://backcomdasan.com/"', 'href="https://backcomdasan.com/hoan-phi/"'),
    ('<link rel="icon" href="anh/tai-xuong-2.png">', '<link rel="icon" href="/favicon.png" type="image/png">'),
    ('src="anh/', 'src="/anh/'), ('href="anh/', 'href="/anh/'),
    ("'anh/", "'/anh/"),
    ('<a href="#top" aria-label="Backcom Automatic">', '<a href="/" aria-label="Về trang tin tức">'),
    ('<nav><a href="#san"', '<nav><a href="/" data-i="m0">Tin tức</a><a href="#san"'),
    ("const EN={m1:", "const EN={m0:'News',m1:"),
]
for a, b in thay:
    assert a in s, a
    s = s.replace(a, b)
out = B / "_len" / "hoan-phi" / "index.html"
out.write_text(s, encoding="utf-8")
print("ok", out)
