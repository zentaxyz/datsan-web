import unicodedata
from functions.chunker import chunk_pages, clean_text, strip_heading, _split_long, DEFAULT_MAX_CHARS

def run(pages, **kw):
    return chunk_pages(pages, **kw)

# 1. NFD input phải match heading
nfd = unicodedata.normalize("NFD", "Điều 3. Hủy sân\n1. Khách hàng được hủy sân.\n")
c = run([{"text": nfd, "page": 1}])
assert len(c) == 1 and c[0].article == "Điều 3. Hủy sân", c
assert unicodedata.is_normalized("NFC", c[0].text)
print("1 NFD ok")

# 2. ĐIỀU viết hoa, không dấu câu
c = run([{"text": "ĐIỀU 4 QUY ĐỊNH VỀ ĐẶT CỌC\n1. Khách hàng đặt cọc 30%.\n", "page": 1}])
assert c[0].article == "ĐIỀU 4 QUY ĐỊNH VỀ ĐẶT CỌC", c[0].article
print("2 uppercase heading ok")

# 3. Tiêu đề ở dòng kế tiếp
c = run([{"text": "Điều 7.\nQuy định hoàn tiền\n1. Hoàn tiền trong 7 ngày.\n", "page": 1}])
assert c[0].article == "Điều 7. Quy định hoàn tiền", c[0].article
assert c[0].text.splitlines()[1] == "1. Hoàn tiền trong 7 ngày."
print("3 title on next line ok")

# 4. "Điều 5." đứng một mình sau dòng chưa kết thúc câu => tham chiếu, không phải heading
c = run([{"text": "Điều 1. Chung\n1. Áp dụng theo quy định tại\nĐiều 5.\nKhách hàng phải tuân thủ.\n", "page": 1}])
assert len(c) == 1 and "Điều 5." in c[0].text, [x.text for x in c]
print("4 dangling cross-ref ok:", repr(c[0].text))

# 5. Số tiền không bị coi là khoản
c = run([{"text": "Điều 2. Phí\n1. Phí đặt sân là\n1.000.000 đồng mỗi giờ.\n", "page": 1}])
assert len(c[0].text.splitlines()) == 2, c[0].text
print("5 money ok:", repr(c[0].text))

# 6. "Mục 3 của Điều này" không phải chương
c = run([{"text": "Điều 2. Phí\n1. Áp dụng như quy định tại\nMục 3 của Điều này.\n", "page": 1}])
assert c[0].chapter == "" and len(c) == 1
print("6 mục cross-ref ok")

# 7. Điều dài phải bị cắt, mỗi chunk bắt đầu bằng heading, danh sách không bị gãy giữa chừng khi vừa
items = "\n".join(f"{i}. " + ("Nội dung khoản số %d của điều khoản. " % i) * 6 for i in range(1, 15))
c = run([{"text": "Điều 9. Điều dài\n" + items, "page": 1}], max_chars=700)
assert len(c) > 1
for x in c:
    assert x.text.startswith("Điều 9. Điều dài\n"), x.text[:40]
    assert len(x.text) <= 700 + 5, len(x.text)
    assert x.parts == len(c)
assert [x.part for x in c] == list(range(len(c)))
# mọi khoản đều có mặt đúng 1 lần
joined = "\n".join(strip_heading(x.text, x.article) for x in c)
for i in range(1, 15):
    assert joined.count(f"\n{i}. ") + (1 if joined.startswith(f"{i}. ") else 0) == 1, i
print("7 long article ok:", len(c), "chunks")

# 8. Khoản + điểm con giữ chung chunk khi vừa
body = "Điều 10. Tìm kiếm\n1. Tiêu chí tìm kiếm gồm:\na) Vị trí;\nb) Loại hình;\nc) Giá;\nd) Giờ;\nđ) Tiện ích.\n2. Kết quả hiển thị theo thứ tự phù hợp."
c = run([{"text": body, "page": 1}], max_chars=900)
assert len(c) == 1 and c[0].text.count("\n") == 7
print("8 sub-items stay together ok")

# 9. Đoạn dài không có dấu câu bị cắt cứng
long_text = "từ " * 1000
parts = _split_long(long_text.strip(), 300)
assert all(len(p) <= 300 for p in parts) and "".join(parts).replace(" ", "") == long_text.replace(" ", "")
parts = _split_long("a" * 1000, 300)
assert all(len(p) <= 300 for p in parts) and "".join(parts) == "a" * 1000
print("9 hard split ok")

# 10. TXT (page None), 1 trang, trang rỗng, tài liệu rỗng
c = run([{"text": "Điều 1. A\n1. B.\nĐiều 2. C\n1. D.", "page": None}])
assert len(c) == 2 and c[0].page is None and c[0].page_end is None
assert run([]) == []
assert run([{"text": "   \n  ", "page": 1}]) == []
print("10 txt/empty ok")

# 11. Văn bản trước Điều đầu tiên (preamble) vẫn được giữ
c = run([{"text": "Lời mở đầu của tài liệu.\nĐiều 1. A\n1. B.", "page": 1}])
assert c[0].article == "" and c[0].text == "Lời mở đầu của tài liệu." and c[1].article == "Điều 1. A"
print("11 preamble ok")

# 12. Header/footer không bị xóa khi tài liệu chỉ có 2 trang nhưng số trang kiểu "Trang N" vẫn bị bỏ
c = run([{"text": "Điều 1. A\n1. B.\nTrang 1", "page": 1}, {"text": "2. C.\nTrang 2", "page": 2}])
assert "Trang" not in "".join(x.text for x in c), c
print("12 page number pattern ok")

# 13. Nội dung thật lặp lại ở thân trang KHÔNG bị xóa (chỉ xóa ở mép)
pages = []
for p in range(1, 7):
    body = ["Header cố định", "Điều %d. Mục %d" % (p, p)] + ["Dòng thân %d.%d." % (p, i) for i in range(10)] + ["Dòng chung ở giữa."] * 1 + ["Dòng thân cuối %d." % p, "Chân trang cố định", "%d" % p]
    # chèn dòng giữa trang để chắc nó không ở mép
    body = body[:6] + ["Lặp lại giữa trang"] + body[6:]
    pages.append({"text": "\n".join(body), "page": p})
c = run(pages)
txt = "\n".join(x.text for x in c)
assert "Header cố định" not in txt and "Chân trang cố định" not in txt
assert txt.count("Lặp lại giữa trang") == 6, txt.count("Lặp lại giữa trang")
print("13 furniture only at edges ok")

# 14. Điều trải qua trang: page/page_end
c = run([{"text": "Điều 1. A\n1. Câu bắt đầu ở trang 1 và", "page": 1}, {"text": "kết thúc ở trang 2.\n2. Khoản hai.", "page": 2}])
assert (c[0].page, c[0].page_end) == (1, 2)
assert "và kết thúc ở trang 2." in c[0].text
print("14 cross-page join ok")

# 15. Mọi chunk đều không rỗng và chunk index liên tục
for x in c: assert x.text.strip()
print("ALL OK")
