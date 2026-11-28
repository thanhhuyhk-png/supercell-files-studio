"""Nền sống động bến xe của cuộn v8: người chờ có dáng và mặt (the_gioi.nguoi_phu), vài người phản ứng (ngáp, nhìn bảng, xem đồng hồ),
người đi ngang, xe khách lăn vào. Mọi thứ là hàm của số khung (seed cố định); không keyframe, đặt lại từng khung trước khi dựng."""
import math

import bpy
from mathutils import Vector

import the_gioi
from the_gioi import loi, nguoi_phu


def ease(t, kieu='smooth'):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t) if kieu == 'smooth' else t


def xung(f, a, b, len_=6, xuong=6):
    """0 trước a, lên 1 trong len_ khung, giữ tới b, xuống 0 trong xuong khung."""
    if f < a or f > b + xuong:
        return 0.0
    if f < a + len_:
        return ease((f - a) / len_)
    if f <= b:
        return 1.0
    return 1.0 - ease((f - b) / xuong)


# Vai trò theo chỉ số người chờ (tên nguoi-cho{i}). yaw0: hướng thân gốc (độ, 0 = quay mặt về máy, 180 = quay lưng, hướng +Y là bảng).
# Mỗi sự kiện: (loại, khung đầu, khung cuối). Loại: 'ngap' (há miệng, nheo mắt, ngửa đầu), 'dong_ho' (giơ tay trái, cúi nhìn cổ tay),
# 'bang' (ngước nhìn bảng lật, nhướn mày), 'dt' (hai tay cầm máy, cúi đầu), 'lac' (lắc đầu chán nản).
VAI = {
    0: dict(yaw0=35, ev=[('lac', 20, 50)]),
    1: dict(yaw0=200, ev=[('dt', 0, 110)]),
    2: dict(yaw0=30, ev=[('bang', 4, 62), ('ngap', 80, 102)]),
    3: dict(yaw0=-30, ev=[('dong_ho', 6, 60)]),
    4: dict(yaw0=60, ev=[('ngap', 26, 52), ('bang', 70, 104)]),
    5: dict(yaw0=100, ev=[('dt', 0, 64), ('dong_ho', 72, 104)]),
    6: dict(yaw0=-20, ev=[('lac', 30, 60)]),
    7: dict(yaw0=-30, ev=[('dong_ho', 70, 104)]),
    8: dict(yaw0=190, ev=[('bang', 0, 110)]),
    9: dict(yaw0=45, ev=[('ngap', 72, 96)]),
}


class Song:
    def __init__(self, kq, ymin=-9.0):
        self.nguoi = [n for n in nguoi_phu.TAT_CA if n['ten'].startswith('nguoi-cho')]
        for n in self.nguoi:
            n['than'].scale = (1.45, 1.45, 1.45)
        self.goc = {n['ten']: (n['than'].location.copy(), n['than'].rotation_euler.copy()) for n in self.nguoi}
        self.xe = [o for o in bpy.data.objects if o.name.startswith('xe-')]
        self.xe_goc = {o.name: o.location.copy() for o in self.xe}
        mau = ('#E8D8A8', '#F08AC0', '#2F6FD8', '#E8323C', '#7ED8A0', '#FFB347')
        defs = [((-4.8, -1.2), (3.8, -1.7), 0, 150, 0), ((4.2, -0.6), (-3.0, -1.0), 20, 130, 1), ((-2.0, 3.5), (3.0, 3.2), 5, 160, 2),
                ((3.8, 3.6), (-1.0, 4.0), 30, 120, 3), ((-3.5, 0.0), (-3.0, 3.2), 0, 120, 4), ((-0.2, -2.6), (-1.6, -1.4), 55, 100, 5)]
        self.walk = []
        for i, (a, b, f0, dur, c) in enumerate(defs):
            n = nguoi_phu.tao(f'nguoi-di{i}', (0, 0, 0), 0, 1.45, mau[c], kieu=i + 2, co_dt=False, bieu_cam='thuong')
            self.walk.append((n, Vector((a[0], max(a[1], ymin), 0)), Vector((b[0], max(b[1], ymin), 0)), f0, dur))

    def _nguoi_cho(self, i, n, f):
        l0, r0 = self.goc[n['ten']]
        vai = VAI.get(i, dict(yaw0=math.degrees(r0[2]), ev=[]))
        ph = f * 0.11 + i * 1.7
        yaw0 = vai['yaw0']
        d = dict(cui=0.0, ngang=0.0, nghieng=2.5 * math.sin(ph * 0.7), ngap=0.0, nhay=0.0, tay_dt=0.0, tay_dh=0.0, may=0.0)
        than_cui = 0.0
        than_yaw = 0.0
        for loai, a, b in vai['ev']:
            w = xung(f, a, b)
            if loai == 'ngap':
                w = xung(f, a, b, len_=8, xuong=8)
                d['ngap'] = max(d['ngap'], w * (0.85 + 0.15 * math.sin(f * 0.7)))
                d['cui'] -= 14 * w
                d['nghieng'] += 6 * w
                than_cui -= 3 * w
            elif loai == 'dong_ho':
                d['tay_dh'] = max(d['tay_dh'], w)
                d['cui'] += 20 * w
                d['ngang'] += -16 * w
                d['nghieng'] += -6 * w
                than_yaw += 18 * w
            elif loai == 'bang':
                d['cui'] -= 17 * w
                d['may'] += 10 * w
                than_yaw += (30 if i % 2 else -30) * w
                d['ngang'] += math.sin(f * 0.07 + i) * 4 * w
            elif loai == 'dt':
                d['tay_dt'] = max(d['tay_dt'], w)
                d['cui'] += 13 * w
                than_cui += 4 * w
            elif loai == 'lac':
                d['ngang'] += 22 * math.sin((f - a) * 0.55) * w
                d['cui'] += 10 * w
        # chớp mắt tuần hoàn (3 khung)
        chu_ky = 62 + 7 * i
        pb = (f + 11 * i) % chu_ky
        if pb < 3:
            d['nhay'] = max(d['nhay'], 1.0 - abs(pb - 1) / 2.0)
        than = n['than']
        than.rotation_euler = (math.radians(than_cui) + 0.02 * math.sin(ph * 1.3), 0.03 * math.sin(ph),
                               math.radians(yaw0 + than_yaw + 4 * math.sin(ph * 0.6 + i)))
        than.location = (l0.x + 0.05 * math.sin(ph * 0.5), l0.y, l0.z + 0.006 * abs(math.sin(ph * 2.0)))
        than.scale = (1.45, 1.45, 1.45 * (1 + 0.012 * math.sin(ph * 1.6)))
        nguoi_phu.dat_dang(n, **d)

    def dat(self, f):
        for i, n in enumerate(self.nguoi):
            idx = int(n['ten'][len('nguoi-cho'):])
            self._nguoi_cho(idx, n, f)
        for n, a, b, f0, dur in self.walk:
            o = n['than']
            t = ((f + f0) % (dur + 40)) / dur
            hien = t <= 1.0
            for part in self._parts(n):
                part.hide_render = not hien
            if not hien:
                continue
            p = a.lerp(b, t)
            dv = b - a
            o.location = (p.x, p.y, 0.035 * abs(math.sin(f * 0.42 + f0)))
            o.rotation_euler = (0.03 * math.sin(f * 0.42 + f0), 0.05 * math.sin(f * 0.21 + f0), math.atan2(dv.x, -dv.y))
            nguoi_phu.dat_dang(n, cui=4 * math.sin(f * 0.21 + f0), nghieng=3 * math.sin(f * 0.17 + f0), nhay=1.0 if (f + f0) % 70 < 3 else 0.0)
        dx = 3.2 * ease((f - 1) / 110)
        for o in self.xe:
            g = self.xe_goc[o.name]
            o.location = (g.x + dx, g.y, g.z)

    @staticmethod
    def _parts(n):
        return [n['than'], n['dau'], n['mieng'], n['dt'], n['dong_ho']] + n['mat'] + n['anh'] + n['may'] + n['ma'] + n['tay']
