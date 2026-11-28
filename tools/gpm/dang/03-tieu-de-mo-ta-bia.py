import os, sys
sys.path.insert(0, os.environ["GPM_TOOLS"]); from doc_postpack import doc
pp=doc(os.environ["GPM_POSTPACK"])
hop=pg.locator("ytcp-social-suggestions-textbox #textbox")
go(pg, hop.nth(0), pp["Tiêu đề"]); go(pg, hop.nth(1), pp["Mô tả"])
cdp=ctx.new_cdp_session(pg)
r=cdp.send("Runtime.evaluate",{"expression":"document.querySelector('input#file-loader')"})
cdp.send("DOM.setFileInputFiles",{"files":[os.environ["GPM_THUMB"]],"objectId":r["result"]["objectId"]}); nghi(4,6)
print("tieu de khop:", hop.nth(0).inner_text().strip()==pp["Tiêu đề"], "| mo ta khop:", hop.nth(1).inner_text().strip()==pp["Mô tả"].strip())
