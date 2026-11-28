// Bảng màu và kiểu dữ liệu của nhân vật 2D vẽ vector (bản thẻ của thiết kế A vòng 8, xem
// tools/blender/goha-moi/nhan_vat/hinh.py): cùng màu Look, cùng da, tóc, gỗ để so «thẻ 2D vs khối 3D» trên một thiết kế.

export type Huong = 'den-long' | 'banh-bao';
export type Gioi = 'nam' | 'nu';
export type MauPhe = 'xanh' | 'hong' | 'tim' | 'nau' | 'xam';
export type BieuCam = 'binh-thuong' | 'vui' | 'buon' | 'so' | 'ngac-nhien' | 'gian' | 'nguong' | 'noi';
export type TuThe = 'dung' | 'vay' | 'vui' | 'buon' | 'so' | 'gian' | 'nguong' | 'cam-dien-thoai';
/** phía có đèn chính, tính theo người xem */
export type HuongDen = 'trai' | 'phai';

export const BIEU_CAM: BieuCam[] = ['binh-thuong', 'vui', 'buon', 'so', 'ngac-nhien', 'gian', 'nguong', 'noi'];
export const TU_THE: TuThe[] = ['dung', 'vay', 'vui', 'buon', 'so', 'gian', 'nguong', 'cam-dien-thoai'];
export const TEN_BIEU_CAM: Record<BieuCam, string> = {
  'binh-thuong': 'bình thường', vui: 'vui', buon: 'buồn', so: 'sợ', 'ngac-nhien': 'ngạc nhiên', gian: 'giận',
  nguong: 'ngượng', noi: 'nói',
};

export type Look = { ao: string; ao2: string; quan: string; giay: string; day: string; phu: string };
export const LOOK: Record<MauPhe, Look> = {
  xanh: { ao: '#27B0A0', ao2: '#1C8277', quan: '#3A3450', giay: '#ECE6DE', day: '#E8F4F0', phu: '#F2C14E' },
  hong: { ao: '#EE7FA2', ao2: '#C2587C', quan: '#4A3448', giay: '#F6E9E6', day: '#FBE6EE', phu: '#FFD36A' },
  tim: { ao: '#8F62D6', ao2: '#6744AA', quan: '#2C2436', giay: '#ECE6F2', day: '#EEE6FA', phu: '#7CE0C8' },
  nau: { ao: '#C47A45', ao2: '#8F522C', quan: '#3A2C26', giay: '#F0E4D4', day: '#F8ECDC', phu: '#7CC0F0' },
  // «xám buồn»: phe xanh đã mất màu
  xam: { ao: '#7E8C8A', ao2: '#5E6A69', quan: '#383A42', giay: '#C9CBCB', day: '#DADFDE', phu: '#9AA2A1' },
};

export const DA = '#E3A57A';
export const TOC = '#2A1C18';
export const GO = '#E9D4B2'; // tay, cổ giấy bồi của người đèn lồng
export const GO_SAM = '#3A2318'; // nắp, đáy gỗ tiện
export const TUA_NAM = '#D8392C';
/** màu bóng chung: bóng ngả tím như dải cel mềm của awaken */
export const BONG = '#2B1E4A';
/** viền sáng ấm mảnh ở mép phía có đèn */
export const VIEN_SANG = '#FFD9A0';

/** Đèn trong đầu đèn lồng đổi sáng và màu theo cảm xúc (như rig 3D vòng 7). */
export const DEN_THEO_CAM: Record<BieuCam, { k: number; mau: string }> = {
  'binh-thuong': { k: 1, mau: '#FFB45E' },
  vui: { k: 1.2, mau: '#FFC070' },
  buon: { k: 0.45, mau: '#7FA8FF' },
  so: { k: 0.75, mau: '#D6E4FF' },
  'ngac-nhien': { k: 1.9, mau: '#FFF0C8' },
  gian: { k: 1.5, mau: '#FF4A2A' },
  nguong: { k: 1.15, mau: '#FF8FB0' },
  noi: { k: 1.05, mau: '#FFB45E' },
};

// ------------------------------------------------------------------ pha màu
const rgb = (h: string): [number, number, number] => {
  const s = h.replace('#', '');
  return [0, 2, 4].map((i) => parseInt(s.slice(i, i + 2), 16)) as [number, number, number];
};
const hex = (c: number[]) =>
  '#' + c.map((v) => Math.round(Math.max(0, Math.min(255, v))).toString(16).padStart(2, '0')).join('');

/** trộn a → b theo t ∈ [0, 1] */
export const tron = (a: string, b: string, t: number) => {
  const A = rgb(a);
  const B = rgb(b);
  return hex(A.map((v, i) => v + (B[i] - v) * t));
};
/** sáng hơn (tiến về trắng) theo k, như K.sang_hon của Blender */
export const sangHon = (c: string, k: number) => tron(c, '#FFFFFF', k);
/** tối hơn theo k: nét may, gân bo (tối hơn nền 15–25 %) */
export const toiHon = (c: string, k: number) => hex(rgb(c).map((v) => v * (1 - k)));
/** nhân độ sáng (đèn lồng mờ khi buồn, loé khi ngạc nhiên) */
export const nhanSang = (c: string, k: number) => hex(rgb(c).map((v) => v * k));
