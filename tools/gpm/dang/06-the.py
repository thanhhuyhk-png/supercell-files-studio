# Kenh co the mac dinh trong Upload defaults -> xoa het roi go lai dung thu tu Postpack (the rieng truoc, the co dinh sau).
import os, sys
sys.path.insert(0, os.environ["GPM_TOOLS"]); from doc_postpack import doc
can=[x.strip() for x in doc(os.environ["GPM_POSTPACK"])["Thẻ video (tag)"].split(",")]
c=pg.locator("ytcp-form-input-container#tags-container")
dem=lambda: list(dict.fromkeys(pg.evaluate("[...document.querySelectorAll('#tags-container ytcp-chip')].map(c=>c.textContent.trim()).filter(Boolean)")))
if dem(): bam(pg, c.locator("#clear-button").first); nghi(1,2)
go(pg, c.locator("input#text-input"), ",".join(can)+",", xoa_truoc=False)
the=dem(); print("so the:", len(the), "| dung thu tu:", the==can)
