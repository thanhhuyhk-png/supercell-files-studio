# Chi chay khi 07 in PRIVATE va thanh tien do bao "Da kiem tra xong".
bam(pg, pg.locator("ytcp-button#done-button")); nghi(5,7)
pg.goto(pg.url.split("/videos")[0]+"/videos/upload", wait_until="domcontentloaded"); nghi(4,6)
print(pg.locator("ytcp-video-row").first.inner_text()[:200].replace("\n"," | "))
