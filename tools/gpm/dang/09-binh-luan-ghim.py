# Chi chay sau khi video da Cong khai (video rieng tu khong cho binh luan). Dang binh luan ghim tu Postpack roi ghim.
import os, sys
sys.path.insert(0, os.environ["GPM_TOOLS"]); from doc_postpack import doc
pp=doc(os.environ["GPM_POSTPACK"]); bl=[v for k,v in pp.items() if k.startswith("Bình luận ghim")][0]
w=ctx.new_page(); w.goto(f"https://www.youtube.com/watch?v={os.environ['GPM_VIDEO_ID']}", wait_until="domcontentloaded"); nghi(6,8)
w.mouse.wheel(0,900); nghi(3,4)
if not w.locator("#simplebox-placeholder").count():
    print("Khong co o binh luan:", w.locator("#comments").first.inner_text()[:200]); raise SystemExit
bam(w, w.locator("#simplebox-placeholder")); go(w, w.locator("#contenteditable-root"), bl, xoa_truoc=False)
bam(w, w.locator("#submit-button")); nghi(4,6)
bl1=w.locator("ytd-comment-thread-renderer").first
bam(w, bl1.locator("#action-menu button").first); bam(w, w.locator("ytd-menu-service-item-renderer").filter(has_text="Ghim").first)
bam(w, w.locator("#confirm-button").first); nghi(3,5)
print("ghim:", w.locator("ytd-comment-thread-renderer #pinned-comment-badge").count())
