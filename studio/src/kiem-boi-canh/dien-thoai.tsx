import React from 'react';
import { useCurrentFrame } from 'remotion';
import {
  Tabletop, Hero, LOOKS, basePose, clamp, kf,
  DienThoai, ManLive, ManLiveKol, ManNganHang, ManChuyenKhoan, ManNhomHo, ManBanHang, ManBienLai, ManBinhLuan, ManTinNhan,
  ManHuyDon, ManTimKiem, ManThongKe, ManChat, ManThongBao, ManDanhBa, ManCuocGoi, ManAnh, ANH_HOP,
} from '../engine';
import { KhungKiem, KiemComp } from './khung';

// Ảnh kiểm của dien-thoai. Ba loại:
//   KiemDienThoaiTong      lưới 16 màn nhỏ để soát nhất quán (1 khung)
//   KiemDienThoaiInsert    mỗi khung là một màn/kiểu INSERT đầy khung tại khung kiểm của nó (render --sequence)
//   KiemDienThoai<Ten>     từng màn INSERT, 60 khung, t = khung hiện tại (xem chuyển động: --frame=N)

type CH = { ten: string; tKiem: number; ve: (t: number, id: string) => React.ReactNode };

/** Nội dung ảnh mẫu cho ManAnh: mẹ đứng trong bếp ấm (shot thật truyền nội dung riêng). */
const AnhMau: React.FC = () => (
  <g>
    <rect width={ANH_HOP.w} height={ANH_HOP.h} fill="#E9C9A0" />
    <rect y={ANH_HOP.h * 0.72} width={ANH_HOP.w} height={ANH_HOP.h * 0.28} fill="#8A6446" />
    <circle cx={260} cy={90} r={70} fill="#FFF3D6" opacity={0.6} />
    <Hero look={LOOKS.me} pose={{ ...basePose, x: 170, y: 250, scale: 0.95, yaw: 0.2, expr: 'happy', armR: { a: 60, b: -60 } }} shadow={0} rimId="rimR" />
  </g>
);

const ThumbMau: React.FC = () => (
  <g>
    <rect width={100} height={100} fill="#D8C2A0" />
    <rect y={72} width={100} height={28} fill="#7B5A3E" />
    <rect x={34} y={30} width={32} height={50} rx={6} fill="#F2A93B" />
    <rect x={40} y={22} width={20} height={10} rx={3} fill="#7A2E12" />
    <rect x={36} y={44} width={28} height={18} rx={3} fill="#FBF3E2" />
  </g>
);

const DS: CH[] = [
  { ten: 'Live', tKiem: 30, ve: (t, id) => <ManLive t={t} id={id} avatarDau /> },
  { ten: 'LiveWow', tKiem: 30, ve: (t, id) => <ManLive t={t} id={id} wow /> },
  { ten: 'Kol', tKiem: 26, ve: (t, id) => <ManLiveKol t={t} id={id} dem={clamp(t / 50)} /> },
  { ten: 'KolChot', tKiem: 46, ve: (t, id) => <ManLiveKol t={t} id={id} dem={clamp(t / 50)} /> },
  { ten: 'NganHang', tKiem: 6, ve: (t, id) => <ManNganHang t={t} id={id} nhay={1} /> },
  { ten: 'ChuyenKhoan', tKiem: 10, ve: (t, id) => <ManChuyenKhoan t={t} id={id} tien={clamp(t / 60)} /> },
  { ten: 'ChuyenKhoanXong', tKiem: 56, ve: (t, id) => <ManChuyenKhoan t={t} id={id} tien={clamp(t / 60)} /> },
  { ten: 'NhomKhoe', tKiem: 22, ve: (t, id) => <ManNhomHo t={t} id={id} kieu="khoe" /> },
  { ten: 'NhomChot', tKiem: 32, ve: (t, id) => <ManNhomHo t={t} id={id} kieu="chot" /> },
  { ten: 'NhomLo', tKiem: 24, ve: (t, id) => <ManNhomHo t={t} id={id} kieu="lo" /> },
  { ten: 'BanHang', tKiem: 50, ve: (t, id) => <ManBanHang t={t} id={id} lai={clamp((t - 10) / 36)} /> },
  { ten: 'BienLaiTro', tKiem: 20, ve: (t, id) => <ManBienLai t={t} id={id} kieu="tro" /> },
  { ten: 'BienLaiMua', tKiem: 20, ve: (t, id) => <ManBienLai t={t} id={id} kieu="mua" /> },
  { ten: 'BinhLuanThung', tKiem: 30, ve: (t, id) => <ManBinhLuan t={t} id={id} kieu="thung" /> },
  { ten: 'BinhLuanBongHoa', tKiem: 20, ve: (t, id) => <ManBinhLuan t={t} id={id} kieu="bongHoa" /> },
  { ten: 'TinNhan', tKiem: 30, ve: (t, id) => <ManTinNhan t={t} id={id} /> },
  { ten: 'HuyDonHuy', tKiem: 10, ve: (t, id) => <ManHuyDon t={t} id={id} nut="huy" /> },
  { ten: 'HuyDonGiao', tKiem: 44, ve: (t, id) => <ManHuyDon t={t} id={id} nut="giao" bam={clamp((t - 4) / 44)} /> },
  { ten: 'TimKiem', tKiem: 50, ve: (t, id) => <ManTimKiem t={t} id={id} /> },
  { ten: 'ThongKe', tKiem: 50, ve: (t, id) => <ManThongKe t={t} id={id} dem={clamp(t / 40)} /> },
  { ten: 'Chat', tKiem: 52, ve: (t, id) => <ManChat t={t} id={id} /> },
  { ten: 'ThongBao', tKiem: 20, ve: (t, id) => <ManThongBao t={t} id={id} anh={<ThumbMau />} /> },
  { ten: 'DanhBa', tKiem: 20, ve: (t, id) => <ManDanhBa t={t} id={id} /> },
  { ten: 'GoiDen', tKiem: 8, ve: (t, id) => <ManCuocGoi t={t} id={id} kieu="den" rung={6} /> },
  { ten: 'DangNghe', tKiem: 40, ve: (t, id) => <ManCuocGoi t={t} id={id} kieu="dang" /> },
  { ten: 'Anh', tKiem: 0, ve: (t, id) => <ManAnh t={t} id={id} zoom={kf(t, [[0, 1], [50, 2.2]])} cx={170} cy={150}><AnhMau /></ManAnh> },
  { ten: 'AnhZoom', tKiem: 50, ve: (t, id) => <ManAnh t={t} id={id} zoom={kf(t, [[0, 1], [50, 2.2]])} cx={170} cy={150}><AnhMau /></ManAnh> },
];

/** Nền INSERT: mặt bàn gỗ tối nhìn từ trên, tối dần ra mép. */
const NenBan: React.FC = () => (
  <g>
    <defs>
      <radialGradient id="kdtVig" cx="0.5" cy="0.5" r="0.75">
        <stop offset="40%" stopColor="#000" stopOpacity={0} />
        <stop offset="100%" stopColor="#000" stopOpacity={0.75} />
      </radialGradient>
    </defs>
    <Tabletop edge={1400} wood="#3A2B26" grain="#30231E" lip="#2A1E1A" />
    <rect width={1920} height={1080} fill="url(#kdtVig)" />
  </g>
);

const Insert: React.FC<{ ch: CH; t: number; i: number }> = ({ ch, t, i }) => (
  <KhungKiem>
    <NenBan />
    <DienThoai x={960} y={540} s={1.2} rot={i % 2 ? 4 : -4} glow={0.45} id="kdt">
      {ch.ve(t, `kdm${i}`)}
    </DienThoai>
    <text x={40} y={60} fontFamily="IBM Plex Mono" fontSize={26} fill="#F6EFE3" opacity={0.6}>
      {`${ch.ten} t=${t}`}
    </text>
  </KhungKiem>
);

const InsertSeq: React.FC = () => {
  const f = useCurrentFrame();
  const ch = DS[Math.min(f, DS.length - 1)];
  return <Insert ch={ch} t={ch.tKiem} i={f} />;
};

const TONG = ['Live', 'Kol', 'NganHang', 'ChuyenKhoan', 'NhomKhoe', 'BanHang', 'BienLaiTro', 'BinhLuanThung', 'TinNhan', 'HuyDonHuy', 'TimKiem', 'ThongKe', 'Chat', 'ThongBao', 'GoiDen', 'Anh'];
const Tong: React.FC = () => (
  <KhungKiem bg="#17141E">
    {TONG.map((ten, i) => {
      const ch = DS.find((c) => c.ten === ten)!;
      return (
        <DienThoai key={ten} x={120 + (i % 8) * 240} y={i < 8 ? 266 : 810} s={0.54} id={`kdt${i}`}>
          {ch.ve(ch.tKiem, `kdtm${i}`)}
        </DienThoai>
      );
    })}
  </KhungKiem>
);

/** Lật trang chuyển động: mỗi khung là một màn ở 6 thời điểm (soát nảy, gõ, cuộn, đếm). */
const LAT: [string, number[]][] = [
  ['KolChot', [0, 14, 30, 40, 44, 50]],
  ['ChuyenKhoan', [0, 18, 24, 30, 36, 50]],
  ['HuyDonGiao', [0, 8, 14, 24, 28, 44]],
  ['TinNhan', [0, 10, 16, 18, 22, 30]],
  ['Chat', [0, 6, 12, 24, 34, 48]],
  ['NhomChot', [0, 3, 10, 20, 40, 59]],
  ['ThongBao', [0, 2, 4, 6, 9, 20]],
  ['BinhLuanThung', [0, 4, 10, 16, 22, 30]],
  ['TimKiem', [0, 10, 20, 30, 40, 50]],
  ['NhomKhoe', [0, 8, 14, 20, 30, 50]],
];
const LatTrang: React.FC = () => {
  const f = useCurrentFrame();
  const [ten, ts] = LAT[Math.min(f, LAT.length - 1)];
  const ch = DS.find((c) => c.ten === ten)!;
  return (
    <KhungKiem bg="#17141E">
      {ts.map((t, i) => (
        <g key={i}>
          <DienThoai x={330 + (i % 3) * 630} y={i < 3 ? 272 : 808} s={0.6} id={`klt${i}`}>
            {ch.ve(t, `kltm${i}`)}
          </DienThoai>
          <text x={330 + (i % 3) * 630 + 150} y={i < 3 ? 60 : 596} fontFamily="IBM Plex Mono" fontSize={30} fill="#F6EFE3">
            {`${ten} t=${t}`}
          </text>
        </g>
      ))}
    </KhungKiem>
  );
};

/** Giờ máy theo prop `gio` của DienThoai: thanh trạng thái, màn khoá, giờ tin nhắn cùng đổi; máy cuối để mặc định. */
const GIO: [string, string | undefined][] = [
  ['ThongBao', '20:15'],
  ['TinNhan', '23:58'],
  ['Live', '20:15'],
  ['ThongBao', undefined],
];
const Gio: React.FC = () => (
  <KhungKiem bg="#17141E">
    {GIO.map(([ten, gio], i) => {
      const ch = DS.find((c) => c.ten === ten)!;
      return (
        <g key={i}>
          <DienThoai x={250 + i * 470} y={520} s={0.95} gio={gio} id={`kg${i}`}>
            {ch.ve(ch.tKiem, `kgm${i}`)}
          </DienThoai>
          <text x={250 + i * 470} y={1050} textAnchor="middle" fontFamily="IBM Plex Mono" fontSize={26} fill="#F6EFE3">
            {`${ten} gio=${gio ?? '(mặc định)'}`}
          </text>
        </g>
      );
    })}
  </KhungKiem>
);

export const kiemDienThoai: KiemComp[] = [
  { id: 'KiemDienThoaiTong', Component: Tong },
  { id: 'KiemDienThoaiGio', Component: Gio },
  { id: 'KiemDienThoaiLatTrang', Component: LatTrang, frames: LAT.length },
  { id: 'KiemDienThoaiInsert', Component: InsertSeq, frames: DS.length },
  ...DS.map((ch, i) => ({
    id: `KiemDienThoai${ch.ten}`,
    Component: () => {
      const f = useCurrentFrame();
      return <Insert ch={ch} t={f} i={i} />;
    },
    frames: 60,
  })),
];
