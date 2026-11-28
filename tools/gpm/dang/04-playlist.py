# Chon playlist trong Postpack; chua co thi tao moi (ten + mo ta lay tu file SEO kenh, truyen qua GPM_PLAYLIST_MOTA).
import os, sys
sys.path.insert(0, os.environ["GPM_TOOLS"]); from doc_postpack import doc
ten=doc(os.environ["GPM_POSTPACK"])["Thêm vào playlist"].strip()
bam(pg, pg.locator("ytcp-video-metadata-playlists ytcp-dropdown-trigger").first); nghi(1,2)
dlg=pg.locator("ytcp-playlist-dialog")
co=dlg.get_by_text(ten, exact=True)
if co.count():
    bam(pg, co.first)
else:
    bam(pg, dlg.get_by_text("Tạo danh sách phát", exact=True).first)
    bam(pg, pg.locator("tp-yt-paper-item").filter(has_text="Danh sách phát mới").first); nghi(2,3)
    d=pg.locator("ytcp-playlist-creation-dialog").last; tb=d.locator("#textbox, textarea")
    go(pg, tb.nth(0), ten); go(pg, tb.nth(1), os.environ.get("GPM_PLAYLIST_MOTA",""))
    bam(pg, d.get_by_role("button", name="Tạo").last); nghi(3,4)   # playlist moi tu duoc tich
chup()
bam(pg, dlg.get_by_role("button", name="Xong").first)
print("playlist:", pg.locator("ytcp-video-metadata-playlists").first.inner_text()[:120].replace("\n"," | "))
