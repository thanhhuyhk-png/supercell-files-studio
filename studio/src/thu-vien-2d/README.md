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

## `dung-phim.tsx` — kỹ thuật dựng phim (đợt 2, dựng 2026-11-28)
| Thành phần | Tác dụng |
|---|---|
| `BANG.chieu_yen / bao_toi / cu_danh / cuu_ho / tuong_niem` | bảng màu theo đoạn phim (trời 4 dải, tông phủ, đèn bật/tắt, lượng mưa, màu mây) |
| `tronBang(a, b, p)`, `tronMau` | trộn hai bảng màu để chuyển đoạn mượt |
| `PhuTong` | lớp phủ tông của đoạn |
| `LayNet mo={px}` + `keoNet(t, [[khung, giá trị]…])` | làm mờ theo độ sâu; kéo nét từ tiền cảnh sang dãy nhà (rack focus) |
| `rungMay(t, manh)` | rung tay cho đoạn cú đánh |
| `DenCuuHo` | đèn xe cứu hộ đỏ–xanh nhấp nháy, hắt màu lên cảnh |
| `ChuyenCanh kieu='tron' \| 'iris' \| 'zoom_vao' \| 'gat_may'` | chuyển cảnh liền mạch giữa hai cảnh A → B theo tiến độ p |

`pho.tsx` thêm: `TroiBao mau={…}` (đổi màu trời theo đoạn), `CuaSo vo` (kính vỡ), `NhaThuocDia hu={0..2}` — hư hại liền mạch, làm hoạt hình được:
0 → 1 kính vỡ, ngói bay, mái nhấc–xoay–bay khỏi khung, lộ kèo gãy; 1 → 2 tường sụp răng cưa từ trên xuống, đống vụn lớn dần (thứ tự hỏng nhà gỗ theo NIST: mái trước, tường sau).

Khuôn cảnh có tham số: `CanhPho` trong `ThuDot2.tsx` (bảng màu, lốc, hư hại từng nhà, đèn, chớp, độ mờ 3 lớp, rung, cứu hộ, zoom).
Demo `ThuDot2` (390 khung, 13 giây): chiều yên (kéo nét) → bão tới → cú đánh (nhà sụp, rung, chớp) → gạt mây → cứu hộ trong đêm → iris → bình minh tưởng niệm.
