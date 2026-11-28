import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { BangDiem, ChipNghi, ChipSoLieu, PAIRS, Texture, TEX_KINDS, TEX_LOOP, TEX_W, TEX_H, type TexKind } from '../goha-ui';
import { ChipSoLieuEn } from './chip-so-lieu-en';
import { DEMO_EN } from '../goha-ui/du-lieu/en';
import type { DemoChu } from '../goha-ui/du-lieu/kieu';

// Lớp UI của cuộn thử 12 s (30 fps, nền trong suốt). Mốc theo khung toàn cuộn; bảng mốc cắt ở mat-cat.ts.
//   npx remotion render src/index.ts CuonThuUi <ra>/ --sequence --image-format png --concurrency 2
// Số trên chip là số MINH HOẠ của cuộn thử, không phải dữ kiện.

export const CUON_THU_KHUNG = 360;
/** mốc của bản v3 (dàn cảnh khác: tổng đài từ khung 102, bến xe 162–263, cận mặt 264) */
const M3 = { nghi: 104, nghiHet: 162, dem: 206, demHet: 264, diem: 264, doi: 298 };
const { ham, tim, ngoc } = PAIRS;

export const CuonThuUi: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      {/* thế giới trong đầu (khung 90–155): lo âu nổi lên, thanh TIẾN ĐỘ ĐI NGỦ tụt */}
      {f < 156 ? <ChipNghi
        f={f}
        at={92}
        until={158}
        dau={{ x: 900, y: 700 }}
        nhan="TIẾN ĐỘ ĐI NGỦ"
        start={82}
        pair={tim}
        thanh={{ x: 1790, y: 190, h: 640 }}
        size={40}
        chips={[
          { text: 'MAI CÒN HỌP 8H', at: 98, delta: -26, dx: -380, dy: -300 },
          { text: 'TIN CHƯA TRẢ LỜI', at: 114, delta: -22, dx: 330, dy: -330 },
          { text: 'SAO CHƯA NGỦ?', at: 130, delta: -17, tone: 'red', dx: -80, dy: -470 },
        ]}
      /> : null}
      {/* số liệu thành vật thể ở bến xe: chip đếm số (khung 196–258) */}
      <ChipSoLieu f={f} at={196} until={258} value={1000} label="CỪU ĐÃ ĐẾM" pair={ngoc} x={1500} y={230} size={104} run={44} />
      {/* bảng điểm góc trên trái, đổi số khi nhân vật chớp mắt đổi nét mặt (khung 290) */}
      <BangDiem
        f={f}
        at={258}
        a={{ label: 'NGỦ', pair: ham, start: 0 }}
        b={{ label: 'THỨC', pair: tim, start: 1, steps: [{ at: 292, to: 2 }] }}
      />
    </AbsoluteFill>
  );
};

export const CuonThuUi3: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      {f < M3.nghiHet ? (
        <ChipNghi
          f={f}
          at={M3.nghi}
          dau={{ x: 900, y: 700 }}
          nhan="TIẾN ĐỘ ĐI NGỦ"
          start={82}
          pair={tim}
          thanh={{ x: 1790, y: 190, h: 640 }}
          size={40}
          chips={[
            { text: 'MAI CÒN HỌP 8H', at: 110, delta: -26, dx: -380, dy: -300 },
            { text: 'TIN CHƯA TRẢ LỜI', at: 124, delta: -22, dx: 330, dy: -330 },
            { text: 'SAO CHƯA NGỦ?', at: 138, delta: -17, tone: 'red', dx: -80, dy: -470 },
          ]}
        />
      ) : null}
      <ChipSoLieu f={f} at={M3.dem} until={M3.demHet} value={1000} label="CỪU ĐÃ ĐẾM" pair={ngoc} x={1500} y={230} size={104} run={44} />
      <BangDiem f={f} at={M3.diem} a={{ label: 'NGỦ', pair: ham, start: 0 }} b={{ label: 'THỨC', pair: tim, start: 1, steps: [{ at: M3.doi, to: 2 }] }} />
    </AbsoluteFill>
  );
};

export const CuonThuUi4: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      {f < M3.nghiHet ? (
        <ChipNghi
          f={f}
          at={M3.nghi}
          dau={{ x: 960, y: 930 }}
          nhan="TIẾN ĐỘ ĐI NGỦ"
          start={82}
          pair={tim}
          thanh={{ x: 1790, y: 190, h: 640 }}
          size={34}
          chips={[
            { text: 'MAI CÒN HỌP 8H', at: 110, delta: -26, dx: -640, dy: -60 },
            { text: 'TIN CHƯA TRẢ LỜI', at: 124, delta: -22, dx: 600, dy: -100 },
            { text: 'SAO CHƯA NGỦ?', at: 138, delta: -17, tone: 'red', dx: -20, dy: -190 },
          ]}
        />
      ) : null}
      <ChipSoLieu f={f} at={M3.dem} until={M3.demHet} value={1000} label="CỪU ĐÃ ĐẾM" pair={ngoc} x={1500} y={230} size={104} run={44} />
      <BangDiem f={f} at={M3.diem} a={{ label: 'NGỦ', pair: ham, start: 0 }} b={{ label: 'THỨC', pair: tim, start: 1, steps: [{ at: M3.doi, to: 2 }] }} />
    </AbsoluteFill>
  );
};

export const CuonThuUi7: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      {f < M3.nghiHet ? (
        <ChipNghi
          f={f}
          at={M3.nghi}
          dau={{ x: 960, y: 930 }}
          nhan="TIẾN ĐỘ ĐI NGỦ"
          start={82}
          pair={tim}
          thanh={{ x: 1790, y: 190, h: 640 }}
          size={34}
          chips={[
            { text: 'MAI CÒN HỌP 8H', at: 110, delta: -26, dx: -560, dy: -80 },
            { text: 'TIN CHƯA TRẢ LỜI', at: 124, delta: -22, dx: 420, dy: -200 },
            { text: 'SAO CHƯA NGỦ?', at: 138, delta: -17, tone: 'red', dx: -40, dy: -220 },
          ]}
        />
      ) : null}
      <ChipSoLieu f={f} at={M3.dem} until={M3.demHet} value={1000} label="CỪU ĐÃ ĐẾM" pair={ngoc} x={1640} y={890} size={92} run={44} />
      <BangDiem f={f} at={M3.diem} a={{ label: 'NGỦ', pair: ham, start: 0 }} b={{ label: 'THỨC', pair: tim, start: 1, steps: [{ at: M3.doi, to: 2 }] }} />
    </AbsoluteFill>
  );
};

/** v8: nhãn thanh đo vào trong vùng an toàn (cách mép phải >= 96 px); chữ lấy từ du-lieu, mặc định tiếng Việt, `en` cho bản tiếng Anh */
const VI8 = { nhan: 'TIẾN ĐỘ ĐI NGỦ', chip: ['MAI CÒN HỌP 8H', 'TIN CHƯA TRẢ LỜI', 'SAO CHƯA NGỦ?'], cuu: 'CỪU ĐÃ ĐẾM', ngu: 'NGỦ', thuc: 'THỨC' };
const EN8 = { nhan: DEMO_EN.nghi.nhan, chip: DEMO_EN.nghi.chip, cuu: DEMO_EN.chip.nhan, ngu: DEMO_EN.bangDiem.a, thuc: DEMO_EN.bangDiem.b };

export const CuonThuUi8: React.FC<{ en?: boolean }> = ({ en = false }) => {
  const f = useCurrentFrame();
  const T = en ? EN8 : VI8;
  return (
    <AbsoluteFill>
      {f < M3.nghiHet ? (
        <ChipNghi
          f={f}
          at={M3.nghi}
          dau={{ x: 960, y: 930 }}
          nhan={T.nhan}
          start={82}
          pair={tim}
          thanh={{ x: 1670, y: 190, h: 640 }}
          size={34}
          chips={[
            { text: T.chip[0], at: 110, delta: -26, dx: -560, dy: -80 },
            { text: T.chip[1], at: 124, delta: -22, dx: 420, dy: -200 },
            { text: T.chip[2], at: 138, delta: -17, tone: 'red', dx: -40, dy: -220 },
          ]}
        />
      ) : null}
      {en ? (
        <ChipSoLieuEn f={f} at={M3.dem} until={M3.demHet} value={1000} label={T.cuu} pair={ngoc} x={1640} y={890} size={92} run={44} />
      ) : (
        <ChipSoLieu f={f} at={M3.dem} until={M3.demHet} value={1000} label={T.cuu} pair={ngoc} x={1640} y={890} size={92} run={44} />
      )}
      <BangDiem f={f} at={M3.diem} a={{ label: T.ngu, pair: ham, start: 0 }} b={{ label: T.thuc, pair: tim, start: 1, steps: [{ at: M3.doi, to: 2 }] }} />
    </AbsoluteFill>
  );
};

/** texture màn hình 16:9 tiếng Anh cho các màn hình động trong cảnh Blender (cùng tên/độ dài vòng như goha-ui) */
export const CuonThuTexEn: React.FC<{ kind: TexKind }> = ({ kind }) => {
  const f = useCurrentFrame();
  const T: DemoChu = DEMO_EN;
  return <Texture kind={kind} f={f} pair={ham} nhan={T.tex.nhan} danh={T.tex.danh} w={TEX_W} h={TEX_H} />;
};
export const CUON_THU_TEX_EN = TEX_KINDS.map((k) => ({ id: `CuonThuTexEn-${k}`, kind: k, frames: TEX_LOOP[k] }));
