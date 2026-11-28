import React from 'react';
import { useCurrentFrame } from 'remotion';
import { ShotFrame } from './engine/episode';
import { Nv2, nv2Points, Mat } from './engine/goha-nv2';
import { LIGHT_CPD, AO_CPD } from './engine/mau-ca-phe-dem';
import { asFace, type ExprName, type PoseName } from './engine/goha-nv';
import { NV, type NvName, type NvLook } from './engine/goha-cast';

// Thẻ nhân vật 2D cho cảnh lai 3D (video đối chứng awaken, 06/11/2026): Remotion vẽ một nhân vật A·B trên nền trong suốt,
// xuất dải PNG; Blender dán dải đó lên một tấm phẳng trong bối cảnh 3D (tools/blender/canh-thu-lai-3d.py) để nhân vật
// nhận nhoè trường ảnh, sương và đổ bóng cùng bối cảnh. Chân nhân vật ở giữa đáy khung (x 960, y 1040) để Blender đặt
// tấm theo điểm chân.
//   npx remotion render src/index.ts ThuCard <ra>/ --sequence --image-format png --props '{"who":"you","phone":true}'

export type ThuCardProps = {
  who: NvName;
  face?: ExprName;
  body?: PoseName | 'phone';
  yaw?: number;
  facing?: 1 | -1;
  /** cầm điện thoại sáng trước ngực (ánh màn hình hắt lên mặt) */
  phone?: boolean;
};

const PX = 5; // px mỗi cm: người 156 cm cao 780 px, đủ nét khi máy đẩy vào trung cận
const FLOOR = 1040;
const SEAT = 48;

/** Ngồi, hai tay nâng điện thoại trước ngực. */
const NGOI_DT = { sit: 1, armL: { a: 16, b: -82 }, armR: { a: 16, b: -82 }, handL: 'open', handR: 'open' } as const;

export const ThuCard: React.FC<ThuCardProps> = ({ who, face = 'smile', body = 'stand', yaw = 0.3, facing = 1, phone = false }) => {
  const f = useCurrentFrame();
  const ngoi = body === 'phone';
  const b = ngoi ? NGOI_DT : body;
  const seat = ngoi ? SEAT : undefined;
  const pts = nv2Points({ who, x: 960, floor: FLOOR, pxPerCm: PX, body: b, yaw, facing, seat });
  const cx = (pts.handL.x + pts.handR.x) / 2;
  const cy = (pts.handL.y + pts.handR.y) / 2 - 6;
  // màn hình nhấp nháy rất nhẹ như đang lướt (đổi nội dung mỗi ~1,1 s)
  const nhap = 0.9 + 0.1 * Math.sin(f * 0.21) * Math.sin(f * 0.07);
  return (
    <ShotFrame>
      <Nv2
        who={who}
        x={960}
        floor={FLOOR}
        pxPerCm={PX}
        face={face}
        body={b}
        yaw={yaw}
        facing={facing}
        seat={seat}
        t={f}
        gaze={phone ? [0, 0.7] : undefined}
        light={LIGHT_CPD}
        shadow={0}
      />
      {phone ? (
        <g>
          {/* không vẽ quầng sáng: tấm thẻ trong Blender dùng alpha dithered, quầng mờ sẽ thành hạt; đèn điểm trong cảnh 3D thay nó */}
          <rect x={cx - 34} y={cy - 54} width={68} height={112} rx={12} fill="#1B1420" />
          <rect x={cx - 29} y={cy - 49} width={58} height={102} rx={9} fill="#D8C4FF" opacity={nhap} />
          <rect x={cx - 22} y={cy - 38} width={44} height={8} rx={4} fill="#8E6FCF" opacity={0.7} />
          <rect x={cx - 22} y={cy - 22} width={30} height={6} rx={3} fill="#8E6FCF" opacity={0.5} />
        </g>
      ) : null}
    </ShotFrame>
  );
};

// ------------------------------------------------------------------ miếng dán mặt cho nhân vật khối 3D
// Thân A·B dựng khối trong Blender (tools/blender/goha3d/nhan_vat.py); mặt vẫn vẽ bằng đúng hàm Mat của Nv2 để giữ tạo hình
// đã chốt. Khung 1024 × 1024 nền trong suốt, tâm đầu ở giữa, bán kính đầu = 1 ↔ 400 px.
//   npx remotion still src/index.ts MatDecal <ra>.png --props '{"who":"you","face":"smile"}'
export type MatDecalProps = { who: NvName; face?: ExprName; blink?: number };

export const MatDecal: React.FC<MatDecalProps> = ({ who, face = 'neutral', blink = 0 }) => {
  const L = { ...NV[who], ...(AO_CPD[who] ?? {}) } as NvLook;
  return (
    <svg width={1024} height={1024} viewBox="-1.28 -1.28 2.56 2.56">
      <Mat L={L} F={asFace(face)} blink={blink} yaw={0} nod={0} t={0} tc={(c) => c} />
    </svg>
  );
};
