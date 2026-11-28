import bangVi from './du-lieu-ke-thua/animatic-canh.json';
import lopPhuVi from './du-lieu-ke-thua/lop-phu.json';
import bangEn from './du-lieu-ke-thua/en/animatic-canh-en.json';
import lopPhuEn from './du-lieu-ke-thua/en/lop-phu-en.json';

// Ngôn ngữ chữ của lớp phủ "Sinh tồn 365". Mặc định tiếng Việt (bản đã duyệt dựng lại y như cũ);
// REMOTION_GOHA_LANG=en lấy chữ tiếng Anh từ tap/sinh-ton-365/ke-hoach/en/ (sinh bằng tools/dich/ap-chu-en.py,
// chỉ khác dữ liệu Việt ở các trường chữ: cùng cảnh, cùng giờ, cùng chỗ gắn).
export const EN = process.env.REMOTION_GOHA_LANG === 'en';
export const BANG_CANH = (EN ? bangEn : bangVi) as typeof bangVi;
export const LOP_PHU = (EN ? lopPhuEn : lopPhuVi) as unknown as typeof lopPhuVi & { mac_dinh?: Record<string, string> };
const MAC_DINH = LOP_PHU.mac_dinh ?? {};
/** Chữ viết sẵn trong mã (nhãn dự phòng): bản Anh tra bảng mac_dinh của lop-phu-en.json. */
export const tr = (vi: string) => MAC_DINH[vi] ?? vi;
/** Số có ngăn nghìn: dấu chấm kiểu Việt, dấu phẩy kiểu Anh. */
export const soNghin = (n: number) => n.toLocaleString(EN ? 'en-US' : 'de-DE');
