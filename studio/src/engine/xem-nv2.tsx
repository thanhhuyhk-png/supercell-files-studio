import React from 'react';
import { useCurrentFrame } from 'remotion';
import { ShotFrame } from './episode';
import { Layer, clampCam, type Cam } from './sets2d/cam';
import { HanhLangBack, HanhLangFront, HANH_LANG, hallMark } from './sets2d/hanh-lang';
import { NV, NV_MAIN, NV_EXTRA, type NvName } from './goha-cast';
import { LIGHT, EXPR_VI, POSE_VI, walkBody, talkAt, type ExprName, type PoseName, type NvLight } from './goha-nv';
import { Nv2, walkCmPerFrame2 } from './goha-nv2';
import { CPD, GradCPD, LIGHT_CPD } from './mau-ca-phe-dem';

// Bảng xem nhân vật 2D mới (goha-nv2.tsx, hướng A·B). Composition XemNv2, mỗi khung một trang:
//   0 dàn chính · 1 vai phụ · 2 biểu cảm · 3 tư thế · 4 xoay người + bước · 5 bóng đen · 6 ánh sáng · 7 hành lang
// XemNv2Dong (120 khung): nói, chớp mắt, đi bộ, dồn trọng tâm khi đứng yên.
//   npx remotion render src/index.ts XemNv2 out/lie-shrink/nv2/khung --sequence --image-format=jpeg

const FONT = 'Be Vietnam Pro, sans-serif';
const MUC = CPD.chu; // chữ sáng trên nền Cà phê đêm

const Nen: React.FC<{ san?: number; sang?: boolean }> = ({ san = 1000, sang }) => (
  sang ? (
    <g>
      <rect width={1920} height={1080} fill="#EAD4BA" />
      <rect y={san} width={1920} height={1080 - san} fill="#C9B096" />
    </g>
  ) : (
  <g>
    <defs>
      <linearGradient id="nenNv2" x1={0} y1={0} x2={0} y2={1}>
        <stop offset={0} stopColor={CPD.nen[0]} />
        <stop offset={1} stopColor={CPD.nen[1]} />
      </linearGradient>
    </defs>
    <rect width={1920} height={1080} fill="url(#nenNv2)" />
    <rect y={san} width={1920} height={1080 - san} fill={CPD.nen[2]} />
  </g>
  )
);
const Tieude: React.FC<{ trang: string; mau?: string }> = ({ trang, mau = MUC }) => (
  <g>
    <text x={48} y={66} fontFamily={FONT} fontWeight={800} fontSize={40} fill={mau}>Nhân vật mới · A·B</text>
    <text x={1872} y={66} textAnchor="end" fontFamily={FONT} fontWeight={600} fontSize={30} fill={mau} opacity={0.7}>{trang}</text>
  </g>
);
const Nhan: React.FC<{ x: number; y: number; chu: string; co?: number; mau?: string }> = ({ x, y, chu, co = 26, mau = MUC }) => (
  <text x={x} y={y} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={co} fill={mau}>{chu}</text>
);

const TrangDan: React.FC<{ ai: NvName[]; k: number; tieu: string; sil?: string; t: number }> = ({ ai, k, tieu, sil, t }) => {
  const san = 950;
  const w = 1700 / ai.length;
  const mat: ExprName[] = ['smile', 'happy', 'doubt', 'tender', 'neutral', 'smirk', 'worried', 'proud', 'blank', 'embarrassed'];
  return (
    <g>
      <Nen san={san} sang={!!sil} />
      {[50, 100, 150].map((cm) => (
        <g key={cm} opacity={0.3}>
          <line x1={150} x2={1860} y1={san - cm * k} y2={san - cm * k} stroke="#6A5040" strokeWidth={1.5} strokeDasharray="6 10" />
          <text x={140} y={san - cm * k + 8} textAnchor="end" fontFamily={FONT} fontSize={22} fill="#6A5040">{cm} cm</text>
        </g>
      ))}
      {ai.map((a, i) => (
        <Nv2 key={a} who={a} x={150 + w * (i + 0.5)} floor={san} pxPerCm={k} face={mat[i % mat.length]} yaw={0.35} facing={i < ai.length / 2 ? 1 : -1} t={t + i * 17} sil={sil} />
      ))}
      {ai.map((a, i) => (
        <Nhan key={a} x={150 + w * (i + 0.5)} y={san + 50 + (ai.length > 6 ? (i % 2) * 34 : 0)} chu={`${NV[a].label} · ${NV[a].cm}`} co={ai.length > 6 ? 20 : 26} mau={sil ? '#2A1E2E' : MUC} />
      ))}
      <Tieude trang={tieu} mau={sil ? '#2A1E2E' : MUC} />
    </g>
  );
};

const BC: ExprName[] = ['neutral', 'happy', 'laugh', 'smirk', 'fakeSmile', 'shock', 'worried', 'sad', 'cry', 'guilty', 'angry', 'doubt', 'proud', 'embarrassed', 'determined', 'tender'];
const TrangBieuCam: React.FC<{ t: number }> = ({ t }) => {
  const cw = 450;
  const ch = 228;
  return (
    <g>
      <Nen san={1080} />
      {BC.map((e, i) => {
        const c = i % 4;
        const r = Math.floor(i / 4);
        const x0 = 30 + c * (cw + 15);
        const y0 = 100 + r * (ch + 12);
        const k = 3.9;
        const id = `bc${i}`;
        return (
          <g key={e}>
            <clipPath id={id}>
              <rect x={x0} y={y0} width={cw} height={ch} rx={14} />
            </clipPath>
            <rect x={x0} y={y0} width={cw} height={ch} rx={14} fill="#3A2A26" />
            <g clipPath={`url(#${id})`}>
              <Nv2 who="you" x={x0 + cw / 2 + 40} floor={y0 + 34 + 162 * k} pxPerCm={k} face={e} yaw={0.3} t={t} alive={0} blink={0} />
            </g>
            <rect x={x0 + 12} y={y0 + ch - 48} width={EXPR_VI[e].length * 15 + 30} height={38} rx={9} fill="#140D0B" opacity={0.82} />
            <text x={x0 + 27} y={y0 + ch - 21} fontFamily={FONT} fontWeight={700} fontSize={22} fill="#FFF3DE">{EXPR_VI[e]}</text>
          </g>
        );
      })}
      <Tieude trang='16 biểu cảm của "you" (cùng bộ EXPR với bản cũ)' />
    </g>
  );
};

const TT: [PoseName, ExprName][] = [
  ['stand', 'neutral'], ['relaxed', 'smile'], ['point', 'determined'], ['wave', 'happy'], ['handsHips', 'proud'], ['armsCrossed', 'doubt'],
  ['thinking', 'doubt'], ['facepalm', 'embarrassed'], ['cheer', 'laugh'], ['shrug', 'fakeSmile'], ['slump', 'sad'], ['sit', 'tender'],
];
const TrangTuThe: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <Nen san={1080} />
    {[0, 1].map((r) => (
      <rect key={r} x={0} y={r === 0 ? 520 : 1000} width={1920} height={6} fill="#6B4A3A" />
    ))}
    {TT.map(([p, e], i) => {
      const c = i % 6;
      const r = Math.floor(i / 6);
      const x = 170 + c * 316;
      const floor = r === 0 ? 520 : 1000;
      return (
        <g key={p}>
          {p === 'sit' ? <rect x={x - 40} y={floor - 48 * 2.3} width={80} height={48 * 2.3} fill="#9A6F55" /> : null}
          <Nv2 who={i % 3 === 2 ? 'coach' : i % 3 === 1 ? 'friend' : 'you'} x={x} floor={floor} pxPerCm={2.3} face={e} body={p} yaw={p === 'sit' ? 0.8 : 0.35} t={t} seat={p === 'sit' ? 48 : undefined} />
          <text x={x} y={floor + 34} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={24} fill={MUC}>{POSE_VI[p]}</text>
        </g>
      );
    })}
    <Tieude trang="12 tư thế (cùng bộ POSE với bản cũ)" />
  </g>
);

const TrangXoay: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <Nen san={560} />
    <rect x={0} y={1000} width={1920} height={80} fill={CPD.nen[2]} />
    {[0, 0.25, 0.5, 0.75, 1].map((yaw, i) => (
      <g key={yaw}>
        <Nv2 who="you" x={170 + i * 200} floor={560} pxPerCm={2.6} face="smile" yaw={yaw} t={t} />
        <Nv2 who="coach" x={1180 + i * 170} floor={560} pxPerCm={2.0} face="neutral" yaw={yaw} t={t} />
        <Nhan x={170 + i * 200} y={600} chu={`xoay ${yaw}`} co={22} />
      </g>
    ))}
    {[0, 1, 2, 3, 4, 5].map((i) => (
      <Nv2 key={i} who={i % 2 ? 'friend' : 'you'} x={200 + i * 300} floor={1030} pxPerCm={2.0} body={walkBody(i * 1.05)} facing={1} face="smile" t={t} />
    ))}
    <Nhan x={1700} y={640} chu="Dưới: bước đi (walkBody, 6 pha)" co={22} />
    <Tieude trang="Xoay người 0 → 1 và bước đi" />
  </g>
);

const DEN: [string, NvLight][] = [['ngày', LIGHT.day], ['ấm', LIGHT.warm], ['đêm', LIGHT.night], ['hoàng hôn', LIGHT.dusk], ['lạnh', LIGHT.cold], ['cà phê đêm (mặc định)', LIGHT_CPD]];
const TrangAnhSang: React.FC<{ t: number }> = ({ t }) => (
  <g>
    {DEN.map(([ten, l], i) => {
      const x0 = i * 320;
      const nen = ['#EDE3D0', '#E9C9A0', '#22264A', '#5A3A5E', '#C9D6E6', '#2E201C'][i];
      return (
        <g key={ten}>
          <rect x={x0} y={0} width={320} height={1080} fill={nen} />
          <Nv2 who="you" x={x0 + 110} floor={960} pxPerCm={2.7} face="smile" yaw={0.35} light={l} t={t} />
          <Nv2 who="mom" x={x0 + 225} floor={960} pxPerCm={2.7} face="tender" yaw={0.35} facing={-1} light={l} t={t} />
          <text x={x0 + 160} y={1040} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={26} fill={i === 2 || i === 3 || i === 5 ? '#FFF3DE' : '#2A1E2E'}>{ten}</text>
        </g>
      );
    })}
    <rect x={0} y={0} width={1920} height={96} fill="#1A1430" opacity={0.55} />
    <Tieude trang="Ánh sáng (LIGHT của bản cũ)" mau="#FFF3DE" />
  </g>
);

const TrangHanhLang: React.FC<{ t: number }> = ({ t }) => {
  const mY = hallMark(0.4, 0.76);
  const mF = hallMark(0.6, 0.76);
  const mC = hallMark(0.8, 0.6);
  const mM = hallMark(0.18, 0.56);
  const z = 4.0 / mY.k;
  const cam: Cam = clampCam({ x: (mY.x + mF.x) / 2 + 10, y: mY.y - 455 / z, z }, HANH_LANG.bounds);
  const l = { ...LIGHT_CPD, from: 1 as const };
  return (
    <g>
      <defs>
        <GradCPD id="cpdHl" />
      </defs>
      <g filter="url(#cpdHl)">
        <HanhLangBack cam={cam} t={t} />
      </g>
      <Layer cam={cam}>
        <Nv2 who="mom" x={mM.x} floor={mM.y} pxPerCm={mM.k} face="tender" yaw={0.3} light={l} t={t} zoom={z} />
        <Nv2 who="coach" x={mC.x} floor={mC.y} pxPerCm={mC.k} face="doubt" body="handsHips" yaw={0.4} facing={-1} light={l} t={t} zoom={z} />
        <Nv2 who="you" x={mY.x} floor={mY.y} pxPerCm={mY.k} face="worried" body="clasp" yaw={0.4} light={l} t={t} zoom={z} />
        <Nv2 who="friend" x={mF.x} floor={mF.y} pxPerCm={mF.k} face="happy" yaw={0.4} facing={-1} light={l} t={t} zoom={z} talk={0.3} />
      </Layer>
      <g filter="url(#cpdHl)">
        <HanhLangFront cam={cam} t={t} noFg />
      </g>
      <rect x={30} y={24} width={560} height={58} rx={12} fill="#1A1430" opacity={0.6} />
      <text x={52} y={64} fontFamily={FONT} fontWeight={700} fontSize={30} fill="#FFF3DE">Nhân vật mới A·B · trong hành lang</text>
    </g>
  );
};

export const XemNv2: React.FC = () => {
  const p = useCurrentFrame();
  const t = 40;
  return (
    <ShotFrame>
      {p === 0 ? <TrangDan ai={NV_MAIN} k={4.0} tieu="Dàn chính (đầu ≈ 20 % chiều cao)" t={t} /> : null}
      {p === 1 ? <TrangDan ai={NV_EXTRA} k={2.9} tieu="Vai phụ: mỗi người một kiểu tóc giấy" t={t} /> : null}
      {p === 2 ? <TrangBieuCam t={t} /> : null}
      {p === 3 ? <TrangTuThe t={t} /> : null}
      {p === 4 ? <TrangXoay t={t} /> : null}
      {p === 5 ? (
        <g>
          <TrangDan ai={[...NV_MAIN, ...NV_EXTRA.slice(0, 4)]} k={2.6} tieu="Thử bóng đen: nhận ra ai là ai?" sil="#16121A" t={t} />
        </g>
      ) : null}
      {p === 6 ? <TrangAnhSang t={t} /> : null}
      {p === 7 ? <TrangHanhLang t={60} /> : null}
    </ShotFrame>
  );
};

/** Chuyển động: "you" nói (miệng theo âm tiết) và chớp mắt; bạn thân đi ngang; HLV, mẹ đứng yên dồn trọng tâm. */
export const XemNv2Dong: React.FC = () => {
  const f = useCurrentFrame();
  const fx = 160 + f * walkCmPerFrame2('friend', 0.22) * 3.4; // cm mỗi khung × px mỗi cm
  return (
    <ShotFrame>
      <Nen san={900} />
      <Nv2 who="mom" x={300} floor={900} pxPerCm={3.4} face="tender" yaw={0.35} t={f} />
      <Nv2 who="coach" x={1640} floor={900} pxPerCm={3.4} face="doubt" body="armsCrossed" yaw={0.35} facing={-1} t={f} />
      <Nv2 who="friend" x={fx} floor={940} pxPerCm={3.4} face="happy" body={walkBody(f * 0.22)} t={f} />
      <Nv2 who="you" x={960} floor={900} pxPerCm={3.4} face={f < 60 ? 'smile' : 'worried'} talk={talkAt(f, [[8, 52], [70, 112]])} yaw={0.35} t={f} />
      <Tieude trang="Nói · chớp mắt · đi · dồn trọng tâm" />
    </ShotFrame>
  );
};
