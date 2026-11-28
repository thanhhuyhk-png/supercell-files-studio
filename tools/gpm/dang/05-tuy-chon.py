# Khong danh cho tre em, mo "Hien them", khong quang cao tra phi, khong noi dung bi chinh sua/tong hop (hoat hinh 2D ve bang code).
for ten in ["VIDEO_MADE_FOR_KIDS_NOT_MFK"]: bam(pg, pg.locator(f"tp-yt-paper-radio-button[name={ten}]"))
bam(pg, pg.locator("ytcp-button#toggle-button")); nghi(1,2)
for ten in ["VIDEO_PAID_PRODUCT_PLACEMENT_NO","VIDEO_HAS_ALTERED_CONTENT_NO"]: bam(pg, pg.locator(f"tp-yt-paper-radio-button[name={ten}]"))
print("da chon:", pg.evaluate("[...document.querySelectorAll('tp-yt-paper-radio-button[aria-checked=true]')].map(r=>r.getAttribute('name'))"))
print("danh muc:", pg.locator("#category").first.inner_text()[:40].replace("\n"," "))
