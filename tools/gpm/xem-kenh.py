"""Ket noi profile GPM dang mo (CDP), vao YouTube Studio, in ten kenh dang dang nhap. Khong dang gi."""
import sys
from playwright.sync_api import sync_playwright
addr = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp(f"http://{addr}")
    ctx = b.contexts[0]
    pg = ctx.new_page()
    pg.goto("https://studio.youtube.com", wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(8000)
    print("URL:", pg.url)
    print("TITLE:", pg.title())
    for sel in ["#entity-name", "ytcp-ve#channel-name", ".channel-title"]:
        try:
            t = pg.locator(sel).first.inner_text(timeout=3000).strip()
            if t: print("KENH:", t); break
        except Exception: pass
    pg.screenshot(path=sys.argv[2])
