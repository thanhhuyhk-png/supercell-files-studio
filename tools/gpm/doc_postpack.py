"""Doc cac khoi ``` theo tieu de muc trong Postpack.md. Tra ve dict {ten muc: noi dung}."""
import re, sys
def doc(p):
    s = open(p, encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"^## ([^\n]+)\n(?:[^`\n][^\n]*\n)?```\n(.*?)\n```", s, flags=re.M | re.S):
        out[m.group(1).strip()] = m.group(2)
    return out
if __name__ == "__main__":
    for k, v in doc(sys.argv[1]).items(): print(f"[{k}] {len(v)} ky tu")
