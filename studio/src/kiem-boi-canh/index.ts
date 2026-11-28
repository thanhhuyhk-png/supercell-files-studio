import { KiemComp } from './khung';
import { kiemPhongTro } from './phong-tro';
import { kiemNhaQue } from './nha-que';
import { kiemDienThoai } from './dien-thoai';
import { kiemVatDung } from './vat-dung';
import { kiemTuThe } from './tu-the';
import { kiemXeKhach } from './xe-khach';

export const KIEM_BOI_CANH: KiemComp[] = [...kiemPhongTro, ...kiemNhaQue, ...kiemDienThoai, ...kiemVatDung, ...kiemTuThe, ...kiemXeKhach];
