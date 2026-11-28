"""Chay mot doan lenh Playwright tren tab YouTube Studio cua profile GPM dang mo (CDP).
Dung: python -I -X utf8 tools/gpm/buoc.py <dia_chi_cdp> <file_lenh.py> [anh.png]
File lenh duoc exec voi bien: pg (trang Studio), nghi, bam, go, chup.
"""
import random, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

def nghi(a=0.8, b=2.5): time.sleep(random.uniform(a, b))

def bam(pg, loc):
    loc.wait_for(state="visible", timeout=60000)
    loc.scroll_into_view_if_needed()
    hop = loc.bounding_box()
    if hop:
        x = hop["x"] + hop["width"] * random.uniform(0.3, 0.7)
        y = hop["y"] + hop["height"] * random.uniform(0.3, 0.7)
        pg.mouse.move(x, y, steps=random.randint(8, 20)); nghi(0.2, 0.6); pg.mouse.click(x, y)
    else:
        loc.click()
    nghi()

def go(pg, loc, chu, xoa_truoc=True):
    bam(pg, loc)
    if xoa_truoc:
        pg.keyboard.press("Control+A"); nghi(0.2, 0.5); pg.keyboard.press("Backspace"); nghi(0.3, 0.8)
    for i, dong in enumerate(chu.split("\n")):
        if i: pg.keyboard.press("Shift+Enter")
        j = 0
        while j < len(dong):
            n = random.randint(1, 4)
            pg.keyboard.type(dong[j:j + n], delay=random.randint(30, 90)); j += n
            if random.random() < 0.02: nghi(0.4, 1.0)
    nghi()

addr, lenh = sys.argv[1], sys.argv[2]
anh = sys.argv[3] if len(sys.argv) > 3 else None
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp(f"http://{addr}")
    ctx = b.contexts[0]
    ds = [x for x in ctx.pages if "studio.youtube.com" in x.url]
    pg = ds[-1] if ds else ctx.new_page()
    pg.bring_to_front()
    def chup(ten=None):
        if anh: pg.screenshot(path=anh)
    try:
        exec(Path(lenh).read_text(encoding="utf-8"), {"pg": pg, "nghi": nghi, "bam": bam, "go": go, "chup": chup, "ctx": ctx})
    finally:
        if anh: pg.screenshot(path=anh)
