import React from 'react';
import {
  AmSieuToc, BangKeo, BatPho, BatSu, ButBi, CanhTay, Chai, ChaiNghieng, CocNuoc, DuaMuong, FONT, Glow, GocTem, GoiGiaVi, GoiMi,
  Hero, HuMamTom, LEG_LEN, LOOKS, MiengTem, NgonCai, PhongBi, Tabletop, Thung, ThungMoChai, ToGiay, XepChai, basePose, longBanTay,
} from '../engine';
import { KhungKiem, KiemComp } from './khung';

// Ảnh kiểm đạo cụ (engine/vat-dung.tsx). Render từng tấm:
//   npx remotion still src/index.ts KiemVatDungTong out/kiem/vat-dung-tong.png

const Nhan: React.FC<{ x: number; y: number; children: string }> = ({ x, y, children }) => (
  <text x={x} y={y} textAnchor="middle" fontFamily={FONT.ui} fontSize={17} fill="#F6EFE3" opacity={0.85}>
    {children}
  </text>
);

/** Bảng tổng: mọi đạo cụ trên mặt bàn gỗ nhìn từ trên. */
const Tong: React.FC = () => (
  <KhungKiem>
    <Tabletop edge={1400} />
    <Glow x={1500} y={200} r={900} o={0.25} />
    <Chai x={110} y={330} s={1.8} id="tg1" />
    <Chai x={230} y={330} s={1.8} loai="xiro" nhan="xiRo" id="tg2" />
    <Chai x={350} y={330} s={1.8} loai="xiro" nhan="xiRo" tem={1} venh={0.6} id="tg3" />
    <Nhan x={230} y={370}>Chai (3 kiểu)</Nhan>
    <CocNuoc x={470} y={330} s={1.5} giotT={60} />
    <ChaiNghieng x={600} y={140} s={1.25} goc={125} dai={78} t={4} id="tgNg" />
    <CocNuoc x={613} y={330} s={1.3} />
    <Nhan x={540} y={370}>CocNuoc · ChaiNghieng</Nhan>
    <Thung x={900} y={230} s={0.95} dan={1} chu="MẸ – 30" id="tgT1" />
    <Nhan x={900} y={330}>Thung tren</Nhan>
    <Thung x={1210} y={360} s={0.82} goc="xien" dan={0.7} chu="MẸ – 30" id="tgT2" />
    <Nhan x={1240} y={400}>Thung xien</Nhan>
    <ThungMoChai x={1640} y={230} s={0.95} n={10} />
    <Nhan x={1640} y={385}>ThungMoChai</Nhan>
    <XepChai x={230} y={530} s={0.55} n={20} />
    <Nhan x={230} y={640}>XepChai 20</Nhan>
    <PhongBi x={520} y={570} s={1} day={1} />
    <Nhan x={520} y={660}>PhongBi</Nhan>
    <ToGiay x={790} y={580} s={0.48} gach={1} rot={-3} />
    <ButBi x={880} y={690} rot={-150} s={0.7} />
    <Nhan x={790} y={720}>ToGiay · ButBi</Nhan>
    <GoiMi x={1080} y={580} s={0.85} xe={0.6} />
    <GoiGiaVi x={1210} y={660} rot={12} />
    <Nhan x={1110} y={700}>GoiMi · GoiGiaVi</Nhan>
    <BangKeo x={1380} y={600} keo={0.5} />
    <Nhan x={1420} y={700}>BangKeo</Nhan>
    <MiengTem x={1700} y={580} s={2} rot={-8} venh={0.7} />
    <Nhan x={1700} y={700}>MiengTem</Nhan>
    <BatPho x={190} y={960} s={1.05} t={10} />
    <BatPho x={450} y={960} s={1.05} nguoi={1} id="tgPho2" />
    <Nhan x={320} y={1010}>BatPho nóng · nguội</Nhan>
    <BatSu x={690} y={960} s={1.1} />
    <Nhan x={690} y={1010}>BatSu</Nhan>
    <AmSieuToc x={900} y={980} s={1} den={1} hoi={1} t={20} />
    <Nhan x={900} y={1020}>AmSieuToc</Nhan>
    <DuaMuong x={1160} y={900} s={0.9} rot={-8} />
    <Nhan x={1160} y={1010}>DuaMuong</Nhan>
    <HuMamTom x={1400} y={980} s={1.25} />
    <Nhan x={1400} y={1020}>HuMamTom</Nhan>
    <NgonCai x={1700} y={850} s={0.32} />
    <Nhan x={1700} y={1020}>NgonCai</Nhan>
  </KhungKiem>
);

/** Macro chai: các trạng thái nhãn / tem trên mép bàn. */
const CHAI_TT: { p: Partial<React.ComponentProps<typeof Chai>>; t: string }[] = [
  { p: { nhan: 'matRung' }, t: 'mật rừng' },
  { p: { loai: 'xiro', nhan: 'xiRo' }, t: 'nhãn xi-rô' },
  { p: { loai: 'xiro', nhan: 'xiRo', tem: 0.6 }, t: 'tem 0.6' },
  { p: { loai: 'xiro', nhan: 'xiRo', tem: 1 }, t: 'tem 1' },
  { p: { loai: 'xiro', nhan: 'xiRo', tem: 1, venh: 0.8 }, t: 'venh 0.8' },
  { p: { loai: 'xiro', nhan: 'xiRo', tem: 1, bong: 0.5 }, t: 'bong 0.5' },
  { p: { loai: 'xiro', nhan: 'xiRo', tem: 1, bong: 1 }, t: 'bong 1' },
  { p: { nhan: 'khong' }, t: 'mật thật' },
  { p: { loai: 'xiro', nhan: 'khong' }, t: 'xi-rô' },
];
const ChaiSheet: React.FC = () => (
  <KhungKiem>
    <Tabletop edge={760} />
    <Glow x={1600} y={260} r={900} o={0.3} />
    {CHAI_TT.map((c, i) => (
      <g key={i}>
        <Chai x={120 + i * 210} y={720} s={2} id={`kc${i}`} {...c.p} />
        <Nhan x={120 + i * 210} y={820}>{c.t}</Nhan>
      </g>
    ))}
  </KhungKiem>
);

/** Cận cảnh: chai tem vênh, chai bong hẳn, và GocTem. */
const Macro: React.FC = () => (
  <KhungKiem>
    <Tabletop edge={1000} />
    <Glow x={700} y={300} r={800} o={0.3} />
    <Chai x={290} y={990} s={4.1} loai="xiro" nhan="xiRo" tem={1} venh={0.8} id="km1" />
    <Chai x={760} y={990} s={4.1} loai="xiro" nhan="xiRo" tem={1} bong={1} id="km2" />
    <defs>
      <clipPath id="kvdGoc"><rect x={1060} y={0} width={860} height={1080} /></clipPath>
    </defs>
    <g clipPath="url(#kvdGoc)">
      <GocTem x={1260} y={760} venh={0.8} t={0} />
    </g>
    <rect x={1056} y={0} width={6} height={1080} fill="#0E0C1E" />
    <Nhan x={1490} y={1050}>GocTem venh 0.8</Nhan>
  </KhungKiem>
);

/** Bóc tem từng nấc, cận: vênh 0.8 rồi bong 0.3 / 0.6 / 1 (tem nâu bong từ góc dưới trái, lộ dần «XI-RÔ»). */
const BONG_TT: { venh?: number; bong?: number; t: string }[] = [
  { venh: 0.8, t: 'venh 0.8' },
  { bong: 0.3, t: 'bong 0.3' },
  { bong: 0.6, t: 'bong 0.6' },
  { bong: 1, t: 'bong 1' },
];
const Bong: React.FC = () => (
  <KhungKiem>
    <Tabletop edge={1000} />
    <Glow x={1500} y={250} r={900} o={0.3} />
    {BONG_TT.map((c, i) => (
      <g key={i}>
        <Chai x={250 + i * 470} y={990} s={4.6} loai="xiro" nhan="xiRo" tem={1} venh={c.venh ?? 0} bong={c.bong ?? 0} id={`kb${i}`} />
        <Nhan x={250 + i * 470} y={1050}>{c.t}</Nhan>
      </g>
    ))}
  </KhungKiem>
);

/** Thùng: dán băng keo dần, nhìn xiên, mở nắp, thùng mở có chai, cuộn băng keo. */
const ThungSheet: React.FC = () => (
  <KhungKiem>
    <Tabletop edge={1400} />
    <Glow x={1500} y={200} r={900} o={0.25} />
    {[0, 0.5, 1].map((d, i) => (
      <g key={i}>
        <Thung x={330 + i * 630} y={175} s={1.3} dan={d} chu="MẸ – 30" id={`kt${i}`} />
        <Nhan x={330 + i * 630} y={290}>{`tren dan ${d}`}</Nhan>
      </g>
    ))}
    {[
      { dan: 0, mo: 0 },
      { dan: 1, mo: 0 },
      { dan: 0, mo: 0.5 },
      { dan: 0, mo: 1 },
    ].map((p, i) => (
      <g key={i}>
        <Thung x={230 + i * 450} y={590} s={1} goc="xien" chu="MẸ – 30" id={`kx${i}`} {...p} />
        <Nhan x={260 + i * 450} y={630}>{`xien dan ${p.dan} mo ${p.mo}`}</Nhan>
      </g>
    ))}
    <ThungMoChai x={330} y={860} n={10} />
    <ThungMoChai x={800} y={860} n={4} loai="xiro" />
    <Nhan x={560} y={1010}>ThungMoChai n 10 · 4</Nhan>
    <BangKeo x={1200} y={880} keo={0.25} />
    <BangKeo x={1560} y={880} keo={0.9} rot={-6} />
    <Nhan x={1450} y={1010}>BangKeo keo 0.25 · 0.9</Nhan>
  </KhungKiem>
);

/** XepChai n = 5 / 20 / 50, rồi một hàng lớn n = 50. */
const Xep: React.FC = () => (
  <KhungKiem>
    <Tabletop edge={1000} />
    <Glow x={960} y={300} r={900} o={0.3} />
    {[5, 20, 50].map((n, i) => (
      <g key={n}>
        <XepChai x={330 + i * 630} y={250} s={0.55} n={n} />
        <Nhan x={330 + i * 630} y={360}>{`n ${n}`}</Nhan>
      </g>
    ))}
    <XepChai x={960} y={700} s={1.2} n={50} />
  </KhungKiem>
);

/** Phong bì xẹp / dày, tờ giấy gạch dần, bút bi. */
const Giay: React.FC = () => (
  <KhungKiem>
    <Tabletop edge={1400} />
    <Glow x={1300} y={300} r={900} o={0.25} />
    <PhongBi x={290} y={280} s={1.9} day={0} rot={-4} />
    <Nhan x={290} y={430}>day 0</Nhan>
    <PhongBi x={290} y={720} s={1.9} day={1} rot={3} />
    <Nhan x={290} y={880}>day 1</Nhan>
    {[0, 0.45, 1].map((g, i) => (
      <g key={i}>
        <ToGiay x={770 + i * 400} y={520} s={1} gach={g} rot={i - 1.5} />
        <Nhan x={770 + i * 400} y={770}>{`gach ${g}`}</Nhan>
      </g>
    ))}
    <ButBi x={1680} y={880} s={1.4} rot={-160} />
  </KhungKiem>
);

/** Bếp trọ: mì, gia vị, đũa thìa (trên mặt bàn), bát phở nóng/nguội, ấm, bát, hũ mắm tôm, chai nghiêng rót. */
const Bep: React.FC = () => (
  <KhungKiem>
    <Tabletop edge={800} kind="stone" wood="#7A7268" grain="#6A635A" lip="#5E5850" />
    <Glow x={1300} y={200} r={900} o={0.25} />
    <GoiMi x={200} y={250} s={1.1} xe={0} />
    <GoiMi x={480} y={250} s={1.1} xe={1} rot={4} />
    <GoiGiaVi x={660} y={300} s={1.3} rot={-15} />
    <Nhan x={420} y={370}>GoiMi xe 0 · 1 · GoiGiaVi</Nhan>
    <DuaMuong x={930} y={230} s={1.1} rot={-6} />
    <ChaiNghieng x={1250} y={140} s={1.6} goc={125} dong={0.45} dai={160} id="kbNg1" />
    <ChaiNghieng x={1600} y={140} s={1.6} goc={135} dong={1} dai={160} t={7} id="kbNg2" />
    <Nhan x={1440} y={430}>ChaiNghieng dong 0.45 · 1</Nhan>
    <BatPho x={240} y={760} s={1.7} t={0} id="kbP1" />
    <BatPho x={640} y={760} s={1.7} nguoi={1} id="kbP2" />
    <Nhan x={440} y={850}>BatPho nóng · nguội</Nhan>
    <AmSieuToc x={1000} y={770} s={1.4} den={1} hoi={1} t={30} />
    <Nhan x={1000} y={850}>AmSieuToc den 1</Nhan>
    <BatSu x={1320} y={770} s={1.3} />
    <HuMamTom x={1640} y={770} s={1.6} />
    <Nhan x={1480} y={850}>BatSu · HuMamTom</Nhan>
  </KhungKiem>
);

/** Cốc nước: giọt mật rơi, chạm, chìm tròn, nằm đáy. */
const GIOT = [-14, -4, 0, 3, 10, 22, 40, 90];
const Coc: React.FC = () => (
  <KhungKiem>
    <Tabletop edge={900} />
    <Glow x={960} y={200} r={900} o={0.3} />
    {GIOT.map((g, i) => (
      <g key={i}>
        <CocNuoc x={140 + i * 235} y={880} s={2.2} giotT={g} t={g} />
        <Nhan x={140 + i * 235} y={960}>{`giotT ${g}`}</Nhan>
      </g>
    ))}
  </KhungKiem>
);

/** Cánh tay vào cảnh từ 4 hướng, các kiểu tay, tay ôm chai, tay cháu bé. */
const Tay: React.FC = () => (
  <KhungKiem>
    <Tabletop edge={1400} />
    <Glow x={960} y={400} r={900} o={0.3} />
    <CanhTay tu="trai" x={420} y={300} kieu="mo" />
    <CanhTay tu="phai" x={1500} y={280} kieu="chi" />
    <CanhTay tu="tren" x={920} y={380} kieu="nam" />
    <CanhTay tu="duoi" x={640} y={760} kieu="ngon" />
    <CanhTay tu="phai" x={1478} y={800} kieu="cam" lop="sau" om={114} cong={0.1} />
    <Chai x={1420} y={860} s={2.2} id="ktC" />
    <CanhTay tu="phai" x={1478} y={800} kieu="cam" lop="truoc" om={114} cong={0.1} />
    <CanhTay tu="duoi" x={1040} y={830} kieu="mo" nho />
    <Nhan x={420} y={450}>trai · mo</Nhan>
    <Nhan x={1480} y={420}>phai · chi</Nhan>
    <Nhan x={920} y={560}>tren · nam</Nhan>
    <Nhan x={560} y={900}>duoi · ngon</Nhan>
    <Nhan x={1300} y={960}>phai · cam (sau/chai/truoc)</Nhan>
    <Nhan x={1040} y={960}>nho</Nhan>
  </KhungKiem>
);

/** Ngón cái lơ lửng / nhấn, và người que LOOKS.ban cầm chai trên tay. */
const CAM_POSE = { ...basePose, x: 1460, y: 520, scale: 1.3, yaw: 0.35, armR: { a: 60, b: 90 }, expr: 'smug' as const };
const Cam: React.FC = () => {
  const h = longBanTay(CAM_POSE, 'R');
  const san = CAM_POSE.y + LEG_LEN * CAM_POSE.scale;
  return (
    <KhungKiem bg="#2B2230">
      <rect x={0} y={san} width={1920} height={1080 - san} fill="#3A2E33" />
      <Glow x={1700} y={200} r={800} o={0.35} />
      {/* màn hình điện thoại giả (chỉ làm nền thử) */}
      {[0, 1].map((i) => (
        <g key={i}>
          <rect x={160 + i * 440} y={180} width={360} height={720} rx={40} fill="#14121C" />
          <rect x={180 + i * 440} y={200} width={320} height={680} rx={28} fill="#22303A" />
          <rect x={250 + i * 440} y={700} width={180} height={64} rx={32} fill="#E04A3A" />
          <NgonCai x={340 + i * 440} y={732} s={0.62} bam={i} />
          <Nhan x={340 + i * 440} y={950}>{`NgonCai bam ${i}`}</Nhan>
        </g>
      ))}
      <ellipse cx={CAM_POSE.x} cy={san + 8} rx={95} ry={14} fill="#000" opacity={0.3} />
      <Chai x={h.x} y={h.y + 6 * CAM_POSE.scale} s={CAM_POSE.scale} nen={0} id="kcam" />
      <Hero look={LOOKS.ban} pose={CAM_POSE} shadow={0} />
      <Nhan x={1460} y={1000}>LOOKS.ban cầm Chai (s = pose.scale)</Nhan>
    </KhungKiem>
  );
};

export const kiemVatDung: KiemComp[] = [
  { id: 'KiemVatDungTong', Component: Tong },
  { id: 'KiemVatDungChai', Component: ChaiSheet },
  { id: 'KiemVatDungMacro', Component: Macro },
  { id: 'KiemVatDungBong', Component: Bong },
  { id: 'KiemVatDungThung', Component: ThungSheet },
  { id: 'KiemVatDungXep', Component: Xep },
  { id: 'KiemVatDungGiay', Component: Giay },
  { id: 'KiemVatDungBep', Component: Bep },
  { id: 'KiemVatDungCoc', Component: Coc },
  { id: 'KiemVatDungTay', Component: Tay },
  { id: 'KiemVatDungCam', Component: Cam },
];
