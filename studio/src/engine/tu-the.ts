import { Pose, basePose, joints } from './rig';

// Tư thế ngồi trên rig (Goha). Rig đi bộ kiểu nhìn nghiêng: hai chân luôn vung CÙNG một phía (hướng `facing`),
// nên ngồi chỉ đọc đúng khi người nghiêng sang một bên (yaw khoảng ±0.5 đến ±0.9). Cách dùng:
//   const p = ngoiTai(floorY, x, scale, 'boGoi', { yaw: 0.6, expr: 'worried' });   // hông tự hạ xuống để chạm sàn
//   <Hero look={LOOKS.ban} pose={p} />
// Kiểu ngồi:
//   boGoi    ngồi sàn/chiếu, hai gối co lên, hai tay ôm gối (bạn trong phòng trọ)
//   xepBang  ngồi sàn/chiếu xếp bằng nhìn nghiêng: đùi ra trước, cẳng gập về sau (mâm cỗ ngày giỗ)
//   ghe      ngồi ghế/phản: đùi nằm ngang, cẳng buông thẳng xuống (hông cao bằng mặt ghế: dùng ngoiGhe)
//   them     ngồi bậc thềm, hai bàn chân đặt trên nền thấp hơn (mẹ ở bậc cửa bếp: dùng ngoiGhe với nền thấp)
export type KieuNgoi = 'boGoi' | 'xepBang' | 'ghe' | 'them';

// gan = tay gần camera (armR khi facing 1, armL khi facing -1: tay xa bị thân che), xa = tay còn lại.
// Góc tay a > 0 vung tay ra phía ngoài của chính nó: tay gần thì ra trước, tay XA thì ra SAU, nên tay xa muốn vòng ra trước phải a < 0.
// tilt và headTilt ghi theo facing 1 (dương = ngả về phía trước mặt); ngoiTai tự lật theo facing.
// boGoi: chân là chữ Λ, đùi dựng ~45° lên tới gối nhô ra trước ngực (rig đùi ngắn, gối cao nhất được tới giữa ngực mà
// vẫn lộ ra khỏi thân, vì chân vẽ SAU thân), cẳng đổ xuống bàn chân trên chiếu trước mông; thân ngả sau 10° cho gối
// thoát khỏi thân, đầu cúi về gối gợi lưng cong; tay gần khuỳu ở mép thân, cẳng tay vắt ngang trước cẳng chân,
// tay xa vòng ra trước, găng nằm ngay dưới gối.
const DANG: Record<KieuNgoi, { legL: Pose['legL']; legR: Pose['legR']; gan: Pose['armL']; xa: Pose['armL']; tilt?: number; headTilt?: number }> = {
  boGoi: { legL: { a: 141, b: -113 }, legR: { a: 145, b: -117 }, gan: { a: 18, b: 27 }, xa: { a: -41, b: -6 }, tilt: -10, headTilt: 18 },
  xepBang: { legL: { a: 82, b: -158 }, legR: { a: 72, b: -146 }, gan: { a: 20, b: -30 }, xa: { a: 20, b: -30 } },
  ghe: { legL: { a: 88, b: -88 }, legR: { a: 84, b: -90 }, gan: { a: 16, b: -20 }, xa: { a: 16, b: -20 } },
  them: { legL: { a: 86, b: -80 }, legR: { a: 82, b: -84 }, gan: { a: 14, b: -24 }, xa: { a: 14, b: -24 } },
};

/** Chỗ thấp nhất của người ngồi (theo đơn vị cục bộ, y hướng xuống): mông hoặc bàn chân, cái nào thấp hơn. */
const thapNhat = (p: Pose) => {
  const j = joints(p);
  return Math.max(14, j.legL.end.y, j.legR.end.y, j.legL.mid.y, j.legR.mid.y);
};

/**
 * Pose ngồi chạm sàn: hạ hông tới khi chỗ thấp nhất (mông hoặc bàn chân) chạm `floorY`.
 * Với 'ghe' và 'them', `floorY` là mặt ghế/bậc nơi mông ngồi; bàn chân buông xuống dưới đó (dùng ngoiGhe nếu muốn chạm nền thấp hơn).
 */
export const ngoiTai = (floorY: number, x: number, scale: number, kieu: KieuNgoi, extra: Partial<Pose> = {}): Pose => {
  const d = DANG[kieu];
  const huong = extra.facing ?? 1;
  const tay = huong === 1 ? { armR: d.gan, armL: d.xa } : { armL: d.gan, armR: d.xa };
  const p: Pose = { ...basePose, legL: d.legL, legR: d.legR, tilt: (d.tilt ?? 0) * huong, headTilt: (d.headTilt ?? 0) * huong, ...tay, ...extra, x, scale };
  const j = kieu === 'ghe' || kieu === 'them' ? 14 : thapNhat(p);
  return { ...p, y: floorY - j * scale };
};

/** Ngồi ghế: mông chạm mặt ghế `seatY`, bàn chân buông xuống (chạm nền nếu ghế cao đúng cỡ). */
export const ngoiGhe = (seatY: number, x: number, scale: number, extra: Partial<Pose> = {}): Pose => ngoiTai(seatY, x, scale, 'ghe', extra);
