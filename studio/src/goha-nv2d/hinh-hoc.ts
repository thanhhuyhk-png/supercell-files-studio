// Hình học phẳng cho nhân vật 2D: đa giác elip, cắt nửa mặt phẳng / đa giác lồi, nét cọ thuôn hai đầu.
// Toạ độ tuỳ nơi gọi; hàm không giả định chiều trục y.

export type Diem = [number, number];

export const elip = (cx: number, cy: number, a: number, b: number, n = 48): Diem[] =>
  Array.from({ length: n }, (_, i) => {
    const t = (2 * Math.PI * i) / n;
    return [cx + a * Math.cos(t), cy + b * Math.sin(t)] as Diem;
  });

/** Giữ phần đa giác thoả nx*x + ny*y <= c (Sutherland–Hodgman một mặt). */
export const catNua = (pts: Diem[], nx: number, ny: number, c: number): Diem[] => {
  const ra: Diem[] = [];
  const f = (p: Diem) => nx * p[0] + ny * p[1] - c;
  for (let i = 0; i < pts.length; i++) {
    const p = pts[i];
    const q = pts[(i + 1) % pts.length];
    const fp = f(p);
    const fq = f(q);
    if (fp <= 0) ra.push(p);
    if (fp * fq < 0) {
      const t = fp / (fp - fq);
      ra.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]);
    }
  }
  return ra;
};

/** Giao với một đa giác lồi (đỉnh theo một chiều bất kỳ). */
export const catLoi = (pts: Diem[], loi: Diem[]): Diem[] => {
  // tâm đa giác lồi để biết phía «trong» của từng cạnh
  const cx = loi.reduce((s, p) => s + p[0], 0) / loi.length;
  const cy = loi.reduce((s, p) => s + p[1], 0) / loi.length;
  let ra = pts;
  for (let i = 0; i < loi.length && ra.length; i++) {
    const a = loi[i];
    const b = loi[(i + 1) % loi.length];
    let nx = b[1] - a[1];
    let ny = a[0] - b[0];
    let c = nx * a[0] + ny * a[1];
    if (nx * cx + ny * cy > c) {
      nx = -nx;
      ny = -ny;
      c = -c;
    }
    ra = catNua(ra, nx, ny, c);
  }
  return ra;
};

export const duong = (pts: Diem[], kin = true): string =>
  pts.length ? 'M' + pts.map((p) => `${p[0].toFixed(3)},${p[1].toFixed(3)}`).join('L') + (kin ? 'Z' : '') : '';

/** Đường cong mượt qua các điểm (Catmull-Rom → Bézier bậc ba). */
export const muot = (pts: Diem[], kin = true): string => {
  const n = pts.length;
  if (n < 3) return duong(pts, kin);
  const P = (i: number) => (kin ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))]);
  let d = `M${pts[0][0].toFixed(3)},${pts[0][1].toFixed(3)}`;
  const het = kin ? n : n - 1;
  for (let i = 0; i < het; i++) {
    const p0 = P(i - 1);
    const p1 = P(i);
    const p2 = P(i + 1);
    const p3 = P(i + 2);
    const c1: Diem = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2: Diem = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += `C${c1[0].toFixed(3)},${c1[1].toFixed(3)} ${c2[0].toFixed(3)},${c2[1].toFixed(3)} ${p2[0].toFixed(3)},${p2[1].toFixed(3)}`;
  }
  return d + (kin ? 'Z' : '');
};

export const bez = (p0: Diem, p1: Diem, p2: Diem, n = 20): Diem[] =>
  Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n;
    const u = 1 - t;
    return [u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0], u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]] as Diem;
  });

/** Nét dày thay đổi dọc đường gấp khúc: bề dày nửa = w(t), t ∈ [0, 1]; trả về đa giác kín, đầu nét bo tròn. */
export const netDay = (P: Diem[], w: (t: number) => number): string => {
  const L = [0];
  for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  const tong = Math.max(L[L.length - 1], 1e-6);
  const trai: Diem[] = [];
  const phai: Diem[] = [];
  P.forEach((p, i) => {
    const a = P[Math.max(0, i - 1)];
    const b = P[Math.min(P.length - 1, i + 1)];
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const l = Math.hypot(dx, dy) || 1;
    const r = w(L[i] / tong);
    trai.push([p[0] - (dy / l) * r, p[1] + (dx / l) * r]);
    phai.push([p[0] + (dy / l) * r, p[1] - (dx / l) * r]);
  });
  // đầu nét: nửa vòng tròn 6 điểm, từ điểm biên `tu` quay qua hướng ra ngoài (p − q) sang biên bên kia
  const dau = (p: Diem, q: Diem, r: number, tu: Diem): Diem[] => {
    const vx = tu[0] - p[0];
    const vy = tu[1] - p[1];
    const g = Math.atan2(vy, vx);
    const chieu = vx * (p[1] - q[1]) - vy * (p[0] - q[0]) > 0 ? 1 : -1;
    return Array.from({ length: 6 }, (_, k) => {
      const a = g + (chieu * Math.PI * (k + 1)) / 7;
      return [p[0] + r * Math.cos(a), p[1] + r * Math.sin(a)] as Diem;
    });
  };
  const n = P.length - 1;
  const cuoi = dau(P[n], P[n - 1], w(1), trai[n]);
  const daut = dau(P[0], P[1], w(0), phai[0]);
  return duong([...trai, ...cuoi, ...phai.reverse(), ...daut]);
};

/** Nét cọ: mảnh hai đầu, dày ở giữa (sd_nhon của ve_mat.py). */
export const netCo = (p0: Diem, p1: Diem, p2: Diem, r: number): string =>
  netDay(bez(p0, p1, p2, 24), (t) => r * (0.35 + 0.65 * Math.sin(Math.PI * t)));

/** Nét thuôn r0 → r1 (sd_bez). */
export const netThuon = (p0: Diem, p1: Diem, p2: Diem, r0: number, r1 = r0): string =>
  netDay(bez(p0, p1, p2, 20), (t) => r0 + (r1 - r0) * t);

/** Đa giác bo góc: mỗi đỉnh bo bán kính r[i] bằng đường cong bậc hai, điểm điều khiển là chính đỉnh. */
export const boGoc = (pts: Diem[], r: number | number[]): string => {
  const n = pts.length;
  let d = '';
  for (let i = 0; i < n; i++) {
    const v = pts[i];
    const p = pts[(i - 1 + n) % n];
    const q = pts[(i + 1) % n];
    const ri = Array.isArray(r) ? r[i] : r;
    const lp = Math.hypot(p[0] - v[0], p[1] - v[1]) || 1;
    const lq = Math.hypot(q[0] - v[0], q[1] - v[1]) || 1;
    const kp = Math.min(ri / lp, 0.5);
    const kq = Math.min(ri / lq, 0.5);
    const a: Diem = [v[0] + (p[0] - v[0]) * kp, v[1] + (p[1] - v[1]) * kp];
    const c: Diem = [v[0] + (q[0] - v[0]) * kq, v[1] + (q[1] - v[1]) * kq];
    d += `${i ? 'L' : 'M'}${a[0].toFixed(3)},${a[1].toFixed(3)}Q${v[0].toFixed(3)},${v[1].toFixed(3)} ${c[0].toFixed(3)},${c[1].toFixed(3)}`;
  }
  return d + 'Z';
};

/** Lấy mẫu dày đường Catmull-Rom qua các điểm (đường mở). */
export const catmull = (pts: Diem[], k = 8): Diem[] => {
  const n = pts.length;
  const P = (i: number) => pts[Math.max(0, Math.min(n - 1, i))];
  const ra: Diem[] = [pts[0]];
  for (let i = 0; i < n - 1; i++) {
    const [p0, p1, p2, p3] = [P(i - 1), P(i), P(i + 1), P(i + 2)];
    for (let j = 1; j <= k; j++) {
      const t = j / k;
      const t2 = t * t;
      const t3 = t2 * t;
      const f = (a: number, b: number, c: number, d: number) =>
        0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
      ra.push([f(p0[0], p1[0], p2[0], p3[0]), f(p0[1], p1[1], p2[1], p3[1])]);
    }
  }
  return ra;
};
