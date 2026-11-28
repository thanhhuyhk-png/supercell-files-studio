import os
pg.goto(f"https://studio.youtube.com/channel/{os.environ['GPM_KENH_ID']}/videos/upload?d=ud", wait_until="domcontentloaded"); nghi(5,7)
print("hop tai:", pg.locator("ytcp-uploads-dialog").count(), "| o tep:", pg.locator("input[type=file]").count())
