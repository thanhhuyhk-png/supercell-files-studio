# Tep > 50 MB: Playwright khong chuyen duoc qua CDP, nen dung DOM.setFileInputFiles de Chrome tu doc tu o dia.
import os
cdp=ctx.new_cdp_session(pg)
r=cdp.send("Runtime.evaluate",{"expression":"document.querySelector('ytcp-uploads-file-picker input[type=file]') || document.querySelector('input[type=file]')"})
cdp.send("DOM.setFileInputFiles",{"files":[os.environ["GPM_VIDEO"]],"objectId":r["result"]["objectId"]})
pg.locator("ytcp-video-metadata-editor").wait_for(timeout=120000); nghi(5,8)
print(pg.locator("ytcp-video-upload-progress").first.inner_text()[:150])
