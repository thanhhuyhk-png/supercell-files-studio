# Thư viện 2D vector (Remotion SVG) — dùng chung mọi tập

## `pho.tsx` — thành phần cảnh phố Mỹ
`TroiBao`, `DaiMay` (mây lượn sóng), `VetMay`, `Loc` (phễu tối có dải xoắn chạy theo khung), `Mua`, `Cay` (tán nhiều cụm có viền, `lac` theo gió),
`Bui`, `CuaSo`, `NhaThuocDia` (nhà 2 tầng + gara, `kieu` 0–2, `den` 0..1), `Xe`, `HomThu`, `NenPho` (cỏ, lối đi, vỉa hè, đường, `phanChieu` đèn trên đường ướt).

## `hieu-ung.tsx` — bộ hiệu ứng không khí (đợt 1, dựng 2026-11-28)
| Thành phần | Tác dụng |
|---|---|
| `SuongLop` | sương giữa các lớp → lớp xa nhạt, ngả màu trời, có chiều sâu |
| `VanHat` | vân hạt phim (đổi mỗi 2 khung) + vân giấy, phủ toàn khung |
| `chopManh(t, [khung…])` + `ChopTroi` + `ChopToi` | chớp nháy đôi; chân trời bừng sáng phía sau, tiền cảnh tối lại → nhà, cây, phễu thành bóng ngược sáng |
| `QuangDen`, `VungSangDat` | quầng sáng ấm quanh cửa sổ/đèn xe, vệt sáng hắt xuống cỏ |
| `nhapNhay(t, tu, den, seed)` | đèn chập chờn rồi mất điện (truyền vào `den` của nhà) |
| `DayDien` | cột + dây điện võng, đung đưa theo gió |
| `LaBay` | lá/mảnh nhỏ bị cuốn xoắn về tâm lốc |
| `MuaBan` | hạt mưa bắn trên mặt đường/cỏ |
| `RemMua` | rèm mưa trắng đục cuốn ngang (lốc tới gần) |

Thứ tự lớp: Trời → ChopTroi → lớp xa → SuongLop → lớp giữa (+ QuangDen) → SuongLop nhẹ → lớp gần → mưa/lá → VanHat → ChopToi → tối góc.

## Cảnh mẫu
- `ThuPhoTruocBao` (v1, chỉ thành phần) và `ThuPhoTruocBaoV2` (v1 + bộ hiệu ứng) — 150 khung. Tập mới chép `ThuPhoTruocBaoV2.tsx` làm khuôn.
- Render thử: `npx remotion still src/index.ts ThuPhoTruocBaoV2 out.png --frame=59`.
