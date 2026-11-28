import React from 'react';
import { Composition } from 'remotion';
import './engine/fonts';
import { STUDIO } from './studio.config';
import { EPISODES } from './episodes';
import { CastSheet } from './CastSheet';
import { KiemChu } from './KiemChu';
import { CastVN } from './CastVN';
import { Test3D } from './Test3D';
import { Cast3D, Cast3DPoses, Test3DKitchen, Test3DHall, Test3DNight, Test3DSofa } from './kiem-3d';
import { KIEM_BOI_CANH } from './kiem-boi-canh';
import { XEM_NHAN_VAT } from './XemNhanVat';
import { XemNv2, XemNv2Dong } from './engine/xem-nv2';
import { XemMau } from './engine/xem-mau';
import { ThuCard, MatDecal, type ThuCardProps, type MatDecalProps } from './thu-doi-chung';
import { SinhTon365LopPhu, SinhTon365LopPhuBang, CANH as CANH_365, TONG_KHUNG as TONG_365 } from './lop-phu/canh';
import { GohaUiFolder } from './goha-ui/xem-thu';
import { TheNv2D, XemNv2D, tinhKhungThe, XEM_W, XEM_H, type TheNv2DProps } from './goha-nv2d';
import { TheCuonThu, tinhKhungCuonThu, type TheCuonThuProps } from './goha-cuon-thu/the-cuon-thu';
import { CuonThuUi10En } from './goha-cuon-thu/ui-v10';
import { CuonThuUi11En } from './goha-cuon-thu/ui-v11';
import { CuonThuUi, CuonThuUi3, CuonThuUi4, CuonThuUi7, CuonThuUi8, CuonThuTexEn, CUON_THU_TEX_EN, CUON_THU_KHUNG } from './goha-cuon-thu/ui';

// Mỗi tập phim tự động có 2 composition: <Id> (bản phim) và <Id>Board (1 khung mỗi cảnh cho storyboard).
// Chạy xem trước:
//   npx remotion studio src/index.ts --port 3430

export const Root: React.FC = () => {
  const common = { width: STUDIO.width, height: STUDIO.height, fps: STUDIO.fps };
  return (
    <>
      {EPISODES.map((e) => (
        <React.Fragment key={e.id}>
          <Composition id={e.id} component={e.Main} durationInFrames={Math.max(1, e.total)} {...common} />
          <Composition id={`${e.id}Board`} component={e.Board} durationInFrames={Math.max(1, e.shotCount)} {...common} />
        </React.Fragment>
      ))}
      <Composition id="Cast" component={CastSheet} durationInFrames={1} {...common} />
      <Composition id="KiemChu" component={KiemChu} durationInFrames={1} {...common} />
      <Composition id="CastVN" component={CastVN} durationInFrames={1} {...common} />
      <Composition id="ThuPhoTruocBao" lazyComponent={() => import('./thu-vien-2d/ThuPhoTruocBao')} durationInFrames={150} {...common} />
      <Composition id="ThuPhoTruocBaoV2" lazyComponent={() => import('./thu-vien-2d/ThuPhoTruocBaoV2')} durationInFrames={150} {...common} />
      <Composition id="ThuDot2" lazyComponent={() => import('./thu-vien-2d/ThuDot2')} durationInFrames={390} {...common} />
      <Composition id="XemBoiCanh2D" lazyComponent={() => import('./engine/sets2d/xem-boi-canh')} durationInFrames={40} {...common} />
      <Composition id="XemMay25D" lazyComponent={() => import('./engine/xem-may25d')} durationInFrames={360} {...common} />
      <Composition id="XemSong25D" lazyComponent={() => import('./engine/xem-song25d')} durationInFrames={360} {...common} />
      <Composition id="XemTaoHinh3Huong" lazyComponent={() => import('./engine/nv-thu-3-huong')} durationInFrames={20} {...common} />
      <Composition id="XemNv2" component={XemNv2} durationInFrames={8} {...common} />
      <Composition id="XemNv2Dong" component={XemNv2Dong} durationInFrames={120} {...common} />
      <Composition id="ThuCard" component={ThuCard} durationInFrames={150} {...common} defaultProps={{ who: 'you', phone: true, body: 'phone' } as ThuCardProps} />
      <Composition id="MatDecal" component={MatDecal} durationInFrames={1} fps={30} width={1024} height={1024} defaultProps={{ who: 'you', face: 'smile' } as MatDecalProps} />
      <Composition id="SinhTon365LopPhuBang" component={SinhTon365LopPhuBang} durationInFrames={CANH_365.length} {...common} />
      <Composition id="SinhTon365LopPhu" component={SinhTon365LopPhu} durationInFrames={TONG_365} {...common} />
      <Composition id="XemMau" component={XemMau} durationInFrames={8} {...common} />
      <Composition id="Test3D" component={Test3D} durationInFrames={120} {...common} />
      <Composition id="Cast3D" component={Cast3D} durationInFrames={1} {...common} />
      <Composition id="Cast3DPoses" component={Cast3DPoses} durationInFrames={1} {...common} />
      <Composition id="Test3DKitchen" component={Test3DKitchen} durationInFrames={90} {...common} />
      <Composition id="Test3DHall" component={Test3DHall} durationInFrames={90} {...common} />
      <Composition id="Test3DNight" component={Test3DNight} durationInFrames={90} {...common} />
      <Composition id="Test3DSofa" component={Test3DSofa} durationInFrames={90} {...common} />
      {KIEM_BOI_CANH.map((k) => (
        <Composition key={k.id} id={k.id} component={k.Component} durationInFrames={k.frames ?? 1} {...common} />
      ))}
      <Composition id="TheNv2D" component={TheNv2D} durationInFrames={30} calculateMetadata={tinhKhungThe} {...common} defaultProps={{ huong: 'den-long', gioi: 'nam', tu_the: 'vay' } as TheNv2DProps} />
      <Composition id="TheCuonThu" component={TheCuonThu} durationInFrames={60} calculateMetadata={tinhKhungCuonThu} {...common} defaultProps={{ huong: 'den-long', gioi: 'nam' } as TheCuonThuProps} />
      <Composition id="CuonThuUi" component={CuonThuUi} durationInFrames={CUON_THU_KHUNG} {...common} />
      <Composition id="CuonThuUi3" component={CuonThuUi3} durationInFrames={CUON_THU_KHUNG} {...common} />
      <Composition id="CuonThuUi4" component={CuonThuUi4} durationInFrames={CUON_THU_KHUNG} {...common} />
      <Composition id="CuonThuUi7" component={CuonThuUi7} durationInFrames={CUON_THU_KHUNG} {...common} />
      <Composition id="CuonThuUi8" component={CuonThuUi8} durationInFrames={CUON_THU_KHUNG} {...common} />
      <Composition id="CuonThuUi8En" component={CuonThuUi8} durationInFrames={CUON_THU_KHUNG} {...common} defaultProps={{ en: true }} />
      <Composition id="CuonThuUi10En" component={CuonThuUi10En} durationInFrames={CUON_THU_KHUNG} {...common} />
      <Composition id="CuonThuUi11En" component={CuonThuUi11En} durationInFrames={CUON_THU_KHUNG} {...common} />
      {CUON_THU_TEX_EN.map((t) => (
        <Composition key={t.id} id={t.id} component={() => <CuonThuTexEn kind={t.kind} />} durationInFrames={t.frames} width={1280} height={720} fps={30} />
      ))}
      <Composition id="XemNv2D" component={XemNv2D} durationInFrames={30} fps={30} width={XEM_W} height={XEM_H} />
      <GohaUiFolder />
      {XEM_NHAN_VAT.map((k) => (
        <Composition key={k.id} id={k.id} component={k.Component} durationInFrames={k.id === 'XemNvDong' ? 60 : 1} {...common} />
      ))}
    </>
  );
};
