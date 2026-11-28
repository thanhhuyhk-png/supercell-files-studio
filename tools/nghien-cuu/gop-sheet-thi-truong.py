"""Gộp bảng nghiên cứu thị trường (TSV theo mẫu plans/261108-1154-nghien-cuu-thi-truong-ngoai/mau-bang-sheet.md)
thành một file XLSX nhiều tab để tải lên Google Drive (Drive tự chuyển thành Google Sheet).

Cách chạy:
    python -I tools/nghien-cuu/gop-sheet-thi-truong.py <thư mục gốc _THI-TRUONG-NGOAI> <file ra .xlsx> [--tong-quan tong-quan.tsv]

tong-quan.tsv: 2 cột (muc, noi_dung), phiên mẹ viết tay; nếu có thì thành tab đầu tiên.
--them "<tên>=<thư mục>": thêm chu-de.tsv/kenh.tsv theo mẫu cột. --tab "<tên>=<file.tsv>": chép nguyên file thành một tab (cột tự do).
Thoát mã 1 nếu cột lệch mẫu hoặc thiếu file bắt buộc của thị trường đã có thư mục sheet/.
"""
import csv
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

TEN_THI_TRUONG = {"us": "US", "kr": "Hàn", "jp": "Nhật", "de": "Đức", "fr": "Pháp", "es": "TBN-MLT", "pt": "BĐN-Brazil"}

COT = {
    "thi-truong": ["thi_truong", "ngon_ngu", "rpm_usd", "nguon_rpm", "co_mau_kenh_moi", "t1_ty_le", "t2_ty_le", "t3_ty_le",
                   "kenh_moi_moi_thang", "video_dai_moi_tuan", "top3_ty_trong_view", "diem_ty_le_thang", "diem_canh_tranh",
                   "diem_cau", "diem_rpm", "diem_kha_thi", "ket_luan_1_cau", "credit_vidiq_da_dung", "ghi_chu"],
    "chu-de": ["thi_truong", "cum_chu_de", "mo_ta", "so_kenh_nho_thang", "so_video_dai_90_ngay", "so_kenh_lon_da_lam",
               "trung_vi_view_cum", "trang_thai", "ly_do", "video_bang_chung_1", "view_1", "video_bang_chung_2", "view_2",
               "video_bang_chung_3", "view_3", "nhan", "ghi_chu"],
    "kenh": ["thi_truong", "ten_kenh", "link_kenh", "sub", "ngay_video_dau", "so_video_dai", "trung_vi_view_10_dai",
             "video_cao_nhat_view", "video_cao_nhat_link", "video_cao_nhat_tieu_de", "he_so_vuot", "kieu_hinh", "giong",
             "cum_chu_de", "nhom", "muc_thang", "la_team_lon", "nhan", "ghi_chu"],
}

NHAN_COT = {
    "thi_truong": "Thị trường", "ngon_ngu": "Ngôn ngữ", "rpm_usd": "RPM (USD/1.000 view)", "nguon_rpm": "Nguồn RPM",
    "co_mau_kenh_moi": "Cỡ mẫu kênh mới", "t1_ty_le": "T1: có video ≥100K", "t2_ty_le": "T2: trung vị ≥10K",
    "t3_ty_le": "T3: đủ bật kiếm tiền", "kenh_moi_moi_thang": "Kênh mới/tháng", "video_dai_moi_tuan": "Video dài mới/tuần",
    "top3_ty_trong_view": "Top 3 chiếm % view", "diem_ty_le_thang": "Điểm tỷ lệ thắng", "diem_canh_tranh": "Điểm cạnh tranh (10 = ít)",
    "diem_cau": "Điểm cầu", "diem_rpm": "Điểm RPM", "diem_kha_thi": "Điểm khả thi", "ket_luan_1_cau": "Kết luận",
    "credit_vidiq_da_dung": "Credit vidIQ đã dùng", "ghi_chu": "Ghi chú",
    "cum_chu_de": "Cụm chủ đề", "mo_ta": "Mô tả", "so_kenh_nho_thang": "Số kênh nhỏ thắng",
    "so_video_dai_90_ngay": "Video dài 90 ngày", "so_kenh_lon_da_lam": "Kênh lớn đã làm", "trung_vi_view_cum": "Trung vị view cụm",
    "trang_thai": "Trạng thái", "ly_do": "Lý do", "video_bang_chung_1": "Video bằng chứng 1", "view_1": "View 1",
    "video_bang_chung_2": "Video bằng chứng 2", "view_2": "View 2", "video_bang_chung_3": "Video bằng chứng 3", "view_3": "View 3",
    "nhan": "Nhãn số liệu", "ten_kenh": "Kênh", "link_kenh": "Link kênh", "sub": "Sub", "ngay_video_dau": "Video đầu",
    "so_video_dai": "Số video dài", "trung_vi_view_10_dai": "Trung vị view 10 video dài", "video_cao_nhat_view": "View video cao nhất",
    "video_cao_nhat_link": "Link video cao nhất", "video_cao_nhat_tieu_de": "Tiêu đề video cao nhất", "he_so_vuot": "Hệ số vượt",
    "kieu_hinh": "Kiểu hình", "giong": "Giọng", "nhom": "Nhóm", "muc_thang": "Mức thắng", "la_team_lon": "Team lớn?",
}

MAU_TRANG_THAI = {"xanh": "C6EFCE", "vang": "FFEB9C", "do": "FFC7CE"}
THU_TU_TRANG_THAI = {"xanh": 0, "vang": 1, "do": 2}


def doc_tsv(duong_dan: Path, loai: str) -> list[dict]:
    with duong_dan.open(encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f, delimiter="\t")
        if r.fieldnames != COT[loai]:
            thieu = [c for c in COT[loai] if c not in (r.fieldnames or [])]
            thua = [c for c in (r.fieldnames or []) if c not in COT[loai]]
            raise ValueError(f"{duong_dan}: cột lệch mẫu (thiếu {thieu}, thừa {thua})")
        return [dict(d) for d in r]


def so_hoac_chu(v: str):
    if v is None:
        return None
    v = v.strip()
    if v == "":
        return None
    try:
        return int(v) if v.lstrip("-").isdigit() else float(v)
    except ValueError:
        return v


def ghi_tab(wb: Workbook, ten: str, cot: list[str], dong: list[dict], to_mau_trang_thai: bool = False):
    ws = wb.create_sheet(ten[:31])
    ws.append([NHAN_COT.get(c, c) for c in cot])
    for c in ws[1]:
        c.font = Font(bold=True)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for d in dong:
        ws.append([so_hoac_chu(d.get(c, "")) for c in cot])
        for c in ws[ws.max_row]:
            if isinstance(c.value, str) and c.value.startswith("="):
                c.data_type = "s"  # chữ bắt đầu bằng "=" giữ là chữ, không thành công thức
        if to_mau_trang_thai and "trang_thai" in cot:
            mau = MAU_TRANG_THAI.get((d.get("trang_thai") or "").strip().lower())
            if mau:
                for c in ws[ws.max_row]:
                    c.fill = PatternFill("solid", fgColor=mau)
    ws.freeze_panes = "C2"
    for i, c in enumerate(cot, 1):
        dai = max([len(str(NHAN_COT.get(c, c)))] + [len(str(d.get(c, "") or "")) for d in dong[:200]])
        ws.column_dimensions[get_column_letter(i)].width = min(max(10, dai + 2), 60)
    return ws


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) < 3:
        print(__doc__)
        return 2
    goc, ra = Path(argv[1]), Path(argv[2])
    tong_quan = Path(argv[argv.index("--tong-quan") + 1]) if "--tong-quan" in argv else None

    bang = {"thi-truong": [], "chu-de": [], "kenh": []}
    kenh_theo_ma: dict[str, list[dict]] = {}
    loi = []
    for ma in TEN_THI_TRUONG:
        thu_muc = goc / ma / "sheet"
        if not thu_muc.is_dir():
            print(f"bỏ qua {ma}: chưa có {thu_muc}")
            continue
        for loai in bang:
            f = thu_muc / f"{loai}.tsv"
            if not f.is_file():
                loi.append(f"thiếu {f}")
                continue
            try:
                dong = doc_tsv(f, loai)
            except ValueError as e:
                loi.append(str(e))
                continue
            bang[loai].extend(dong)
            if loai == "kenh":
                kenh_theo_ma[ma] = dong
            print(f"{ma}/{loai}: {len(dong)} dòng")
    # Nguồn phụ: --them "<tên tab>=<thư mục>" (lặp được), mỗi thư mục có chu-de.tsv và/hoặc kenh.tsv
    kenh_phu: dict[str, list[dict]] = {}
    for i, a in enumerate(argv):
        if a != "--them" or i + 1 >= len(argv):
            continue
        ten, _, thu_muc = argv[i + 1].partition("=")
        for loai in ("chu-de", "kenh"):
            f = Path(thu_muc) / f"{loai}.tsv"
            if not f.is_file():
                continue
            try:
                dong = doc_tsv(f, loai)
            except ValueError as e:
                loi.append(str(e))
                continue
            for d in dong:
                d["ghi_chu"] = f"[{ten}] " + (d.get("ghi_chu") or "")
            if loai == "chu-de":
                bang["chu-de"].extend(dong)
            else:
                kenh_phu[ten] = dong
                bang["kenh"].extend(dong)
            print(f"{ten}/{loai}: {len(dong)} dòng")
    if loi:
        print("LỖI:\n  " + "\n  ".join(loi))
        return 1

    wb = Workbook()
    wb.remove(wb.active)
    if tong_quan and tong_quan.is_file():
        with tong_quan.open(encoding="utf-8-sig", newline="") as f:
            tq = list(csv.DictReader(f, delimiter="\t"))
        ws = wb.create_sheet("Tổng quan")
        for d in tq:
            ws.append([d.get("muc", ""), d.get("noi_dung", "")])
        ws.column_dimensions["A"].width = 28
        ws.column_dimensions["B"].width = 120
        for row in ws.iter_rows():
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
            row[0].font = Font(bold=True)

    ghi_tab(wb, "Thị trường", COT["thi-truong"], bang["thi-truong"])
    chu_de = sorted(bang["chu-de"], key=lambda d: (THU_TU_TRANG_THAI.get((d.get("trang_thai") or "").lower(), 9),
                                                    -(so_hoac_chu(d.get("so_kenh_nho_thang") or "0") or 0)))
    ghi_tab(wb, "Chủ đề", COT["chu-de"], chu_de, to_mau_trang_thai=True)
    xanh = [d for d in bang["kenh"] if (d.get("nhom") or "").strip() == "xanh"]
    ghi_tab(wb, "Kênh xanh (mọi nước)", COT["kenh"], xanh)
    for ma, dong in kenh_theo_ma.items():
        dong = sorted(dong, key=lambda d: -(so_hoac_chu(d.get("video_cao_nhat_view") or "0") or 0))
        ghi_tab(wb, f"Kênh {TEN_THI_TRUONG[ma]}", COT["kenh"], dong)
    for ten, dong in kenh_phu.items():
        dong = sorted(dong, key=lambda d: -(so_hoac_chu(d.get("video_cao_nhat_view") or "0") or 0))
        ghi_tab(wb, f"Kênh {ten}", COT["kenh"], dong)

    # Tab chép nguyên: --tab "<tên tab>=<file.tsv>" (lặp được), giữ cột của file, dòng đầu là tiêu đề
    for i, a in enumerate(argv):
        if a != "--tab" or i + 1 >= len(argv):
            continue
        ten, _, f = argv[i + 1].partition("=")
        f = Path(f)
        if not f.is_file():
            print(f"LỖI: thiếu {f}")
            return 1
        with f.open(encoding="utf-8-sig", newline="") as fh:
            r = csv.DictReader(fh, delimiter="\t")
            cot, dong = list(r.fieldnames or []), [dict(d) for d in r]
        ghi_tab(wb, ten, cot, dong)
        print(f"{ten}: {len(dong)} dòng")

    ra.parent.mkdir(parents=True, exist_ok=True)
    wb.save(ra)
    print(f"Đã ghi {ra} ({len(wb.sheetnames)} tab: {', '.join(wb.sheetnames)})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
