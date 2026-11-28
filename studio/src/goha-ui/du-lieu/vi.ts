import type { DemoChu } from './kieu';

// Demo text in Vietnamese (full diacritics, capitals for on-screen graphics).
export const DEMO_VI: DemoChu = {
  phe: { a: 'BẠN', b: 'CƠ THỂ' },
  bangDiem: { a: 'BẠN', b: 'CƠ THỂ' },
  the: { so: '02', ten: 'ĐÊM THỨ BA', phu: 'KHI MẮT KHÔNG CHỊU NHẮM' },
  chip: { nhan: 'NGƯỜI ĐƯỢC KHẢO SÁT', nhan2: 'NGỦ MỖI ĐÊM' },
  nghi: { nhan: 'TIẾN ĐỘ ĐI NGỦ', chip: ['CƠM MẸ ĐỂ PHẦN?', 'TẮT QUẠT CHƯA?', 'KHÓA CỬA CHƯA?!'] },
  ten: { ten: 'CÚ ĐÊM', thoiQuen: '3 GIỜ SÁNG VẪN ONLINE' },
  dau: { dong: 'ĐÃ NGỦ', dong2: 'CHƯA KỊP' },
  kim: { tieuDe: 'THANG TỈNH TÁO', doan: ['TỈNH', 'LỜ ĐỜ', 'SẬP'], nhan: '72%' },
  lat: {
    tieuDe: 'BẢNG GIỜ NGỦ',
    hang: ['TỈNH     ĐÚNG GIỜ', 'BẠN      ĐANG TRỄ', 'MẸ       ĐÃ NGỦ  '],
    hangSau: ['TỈNH     ĐÚNG GIỜ', 'BẠN      TRỄ 6 PHÚT', 'MẸ       ĐÃ NGỦ  '],
  },
  tex: { nhan: 'TÍN HIỆU', danh: ['Mẹ gọi nhỡ', 'Cơm để phần', 'Tin nhắn chưa đọc', 'Báo thức 5:30', 'Nộp bài mai', 'Tắt quạt chưa?', 'Điện thoại 3%'] },
};
