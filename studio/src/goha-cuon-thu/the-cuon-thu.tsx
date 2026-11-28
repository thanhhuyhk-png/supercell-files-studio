import React from 'react';
import { useCurrentFrame, type CalculateMetadataFunction } from 'remotion';
import { NhanVat2D, type BieuCam, type Gioi, type Huong, type TuThe } from '../goha-nv2d';

// Thẻ nhân vật 2D cho cuộn thử 12 s: cùng quy ước thẻ của goha-nv2d (PNG RGBA 1920 × 1080, chân ở x 960) nhưng
//  - pxcm (số điểm ảnh mỗi cm) và floor (y của đế giày, có thể ngoài khung) chọn theo cỡ cảnh, để cận mặt vẫn nét;
//  - đổi biểu cảm giữa dải: tới khung `doi_tai` thì chuyển sang bieu_cam_sau; chớp mắt đúng `doi_tai` để che chỗ đổi.
//   npx remotion render src/index.ts TheCuonThu <ra>/ --sequence --image-format png --concurrency 2 --props '{...}'

export type TheCuonThuProps = {
  huong: Huong;
  gioi: Gioi;
  tu_the?: TuThe;
  tu_the_sau?: TuThe;
  bieu_cam?: BieuCam;
  bieu_cam_sau?: BieuCam;
  doi_tai?: number;
  pxcm?: number;
  floor?: number;
  nhin_xuong?: number;
  nhin_xuong_sau?: number;
  so_khung?: number;
  /** vòng thở (khung); thở chậm cho cảnh dài */
  nhip?: number;
};

export const tinhKhungCuonThu: CalculateMetadataFunction<TheCuonThuProps> = ({ props }) => ({
  durationInFrames: Math.max(15, Math.round(props.so_khung ?? 60)),
});

export const TheCuonThu: React.FC<TheCuonThuProps> = ({
  huong, gioi, tu_the = 'cam-dien-thoai', tu_the_sau, bieu_cam = 'binh-thuong', bieu_cam_sau, doi_tai, pxcm = 6, floor = 1040,
  nhin_xuong = 0, nhin_xuong_sau, nhip = 90,
}) => {
  const f = useCurrentFrame();
  const sau = doi_tai !== undefined && f > doi_tai + 1;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      <NhanVat2D
        huong={huong}
        gioi={gioi}
        tu_the={sau && tu_the_sau ? tu_the_sau : tu_the}
        bieu_cam={sau && bieu_cam_sau ? bieu_cam_sau : bieu_cam}
        nhin_xuong={sau && nhin_xuong_sau !== undefined ? nhin_xuong_sau : nhin_xuong}
        chop_tai={doi_tai}
        t={f}
        nhip={nhip}
        x={960}
        floor={floor}
        pxPerCm={pxcm}
      />
    </svg>
  );
};
