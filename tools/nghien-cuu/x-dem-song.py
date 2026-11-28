"""Đếm số bài trên X theo ngày (7 ngày gần nhất) cho các cụm từ để soi sóng, và lấy bài nhiều tương tác nhất cho vài cụm chính.

Cách chạy (khoá đọc từ biến môi trường X_BEARER_TOKEN, không in khoá):
    python -I tools/nghien-cuu/x-dem-song.py <thư mục ra>

Ra: dem-theo-ngay.tsv (cụm, ngày, số bài), tom-tat.tsv (tổng, đỉnh, đà 3 ngày cuối / 3 ngày đầu), bai-noi-bat.tsv.
"""
import csv
import os
import sys
import time
from pathlib import Path

import requests

API = "https://api.x.com/2/tweets"
CUM = {
    # chuẩn bị khẩn cấp
    "emergency kit": '"emergency kit"', "72 hour kit": '"72 hour kit" OR "72-hour kit"', "go bag": '"go bag" OR "bug out bag"',
    "food storage": '"food storage" OR "stockpile food" OR "stock up on food"', "water storage": '"water storage" OR "store water"',
    "canned food": '"canned food" OR "canned goods"', "shelter in place": '"shelter in place"', "evacuation": "evacuation plan",
    "prepper": "prepper OR prepping", "bunker": "bunker shelter",
    # khủng hoảng, xung đột
    "iran war": "Iran war", "iran us": "Iran (US OR America OR United States)", "military draft": '"military draft" OR "draft registration"',
    "nuclear": '"nuclear war" OR "nuclear attack"', "gas prices": '"gas prices"', "power outage": '"power outage" OR blackout',
    "grid down": '"power grid" OR "grid down"', "internet outage": '"internet outage" OR "internet down"',
    # mùa vụ tiền bạc và lừa đảo
    "holiday scam": '"holiday scam" OR "Black Friday scam" OR "package scam"', "scam text": '"scam text" OR "text scam"',
    "open enrollment": '"open enrollment"', "credit card debt": '"credit card debt"', "tax season": '"tax season" OR "tax refund"',
    "winter storm": '"winter storm" OR "snow storm"', "layoffs": "layoffs OR laid off",
}
NOI_BAT = ["iran war", "emergency kit", "food storage", "military draft", "power outage", "holiday scam"]


def goi(url: str, params: dict, h: dict) -> dict:
    for lan in range(3):
        r = requests.get(url, headers=h, params=params, timeout=30)
        if r.status_code == 429:
            cho = max(5, int(r.headers.get("x-rate-limit-reset", time.time() + 60)) - int(time.time()))
            print(f"429, nghỉ {cho}s")
            time.sleep(min(cho, 900))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"Không gọi được {url} sau 3 lần")


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) < 2:
        print(__doc__)
        return 2
    ra = Path(argv[1])
    ra.mkdir(parents=True, exist_ok=True)
    token = os.environ.get("X_BEARER_TOKEN")
    if not token:
        print("Thiếu biến môi trường X_BEARER_TOKEN")
        return 1
    h = {"Authorization": f"Bearer {token}"}

    dem, tom = [], []
    for ten, q in CUM.items():
        j = goi(f"{API}/counts/recent", {"query": f"({q}) lang:en -is:retweet", "granularity": "day"}, h)
        ngay = [(d["start"][:10], d["tweet_count"]) for d in j.get("data", [])]
        dem += [(ten, n, c) for n, c in ngay]
        so = [c for _, c in ngay]
        dau, cuoi = sum(so[:3]) or 1, sum(so[-3:])
        dinh = max(ngay, key=lambda x: x[1]) if ngay else ("", 0)
        tom.append((ten, sum(so), dinh[0], dinh[1], round(cuoi / dau, 2)))
        print(f"{ten:18} tổng {sum(so):>7}  đỉnh {dinh[0]} ({dinh[1]})  đà {cuoi / dau:.2f}")
        time.sleep(1.2)

    bai = []
    for ten in NOI_BAT:
        j = goi(f"{API}/search/recent", {
            "query": f"({CUM[ten]}) lang:en -is:retweet -is:reply", "max_results": 25, "sort_order": "relevancy",
            "tweet.fields": "created_at,public_metrics,author_id", "expansions": "author_id", "user.fields": "username,public_metrics",
        }, h)
        users = {u["id"]: u for u in j.get("includes", {}).get("users", [])}
        for t in j.get("data", []):
            m, u = t["public_metrics"], users.get(t["author_id"], {})
            bai.append((ten, t["created_at"][:10], u.get("username", ""), u.get("public_metrics", {}).get("followers_count", ""),
                        m["like_count"], m["retweet_count"], m.get("impression_count", ""),
                        f"https://x.com/{u.get('username', 'i')}/status/{t['id']}", t["text"].replace("\n", " ")[:280]))
        time.sleep(1.2)

    def ghi(ten_file: str, cot: list[str], dong: list[tuple]) -> None:
        with (ra / ten_file).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(cot)
            w.writerows(dong)

    ghi("dem-theo-ngay.tsv", ["cum", "ngay", "so_bai"], dem)
    ghi("tom-tat.tsv", ["cum", "tong_7_ngay", "ngay_dinh", "so_bai_dinh", "da_3_cuoi_chia_3_dau"], sorted(tom, key=lambda x: -x[1]))
    ghi("bai-noi-bat.tsv", ["cum", "ngay", "tai_khoan", "nguoi_theo_doi", "like", "repost", "luot_xem", "link", "noi_dung"], bai)
    print(f"Đã ghi {ra} ({len(CUM)} cụm đếm, {len(bai)} bài nổi bật)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
