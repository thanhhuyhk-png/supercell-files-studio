#!/usr/bin/env bash
# Chạy trên máy GPU thuê (Linux, RunPod). Giải nén gói rồi:  bash tools/may-thue/chay-tren-may-thue.sh [cảnh] [cỡ %]
#   cảnh: như --canh của animatic.py (mặc định 10, khoảng 109 khung); cỡ: 100 = Full HD (mặc định), 50 = như bản xem thử.
# Làm: cài Blender (một lần), đăng ký EGL của NVIDIA, kiểm Blender đang vẽ bằng GPU (dừng nếu rơi về CPU), render cảnh có
# máy chạy, in số giây mỗi khung. Ảnh ra ở ra/c###/####.png, nén thành ra.tar để tải về.
#   bash tools/may-thue/chay-tren-may-thue.sh song-song "61,64,70" "62,66" ...
#     dựng look toon (mặc định 50 %, 16 mẫu như phim nháp; RES_SS=100 SAMP_SS=48 cho bản cuối): mỗi đối số là danh sách cảnh của một tiến trình Blender, các
#     tiến trình chạy cùng lúc; log ở log/p<số>.log; xong thì nén ra.tar.
#     Bản tiếng Anh: BANG_CANH=tap/sinh-ton-365/ke-hoach/en/animatic-canh-en.json MAY_TAY=tap/sinh-ton-365/ke-hoach/en/may-tay-en.json
set -euo pipefail
cd "$(dirname "$0")/../.."
BV=5.2.2
if [ "${1:-}" = "song-song" ]; then shift; DS=("$@"); CANH=; RES=50; else DS=(); CANH=${1:-10}; RES=${2:-100}; fi

if [ ! -x blender/blender ]; then
  echo "== cài thư viện và Blender $BV"
  apt-get update -qq
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq wget xz-utils libegl1 libgl1 libglvnd0 libxi6 libxkbcommon0 \
    libsm6 libxrender1 libxxf86vm1 libxfixes3 libx11-6 >/dev/null
  wget -q "https://download.blender.org/release/Blender${BV%.*}/blender-${BV}-linux-x64.tar.xz"
  mkdir -p blender && tar -xf "blender-${BV}-linux-x64.tar.xz" --strip-components=1 -C blender
  rm -f "blender-${BV}-linux-x64.tar.xz"
fi

# EGL của NVIDIA phải được glvnd biết tới, nếu không Blender vẽ bằng CPU
if [ ! -f /usr/share/glvnd/egl_vendor.d/10_nvidia.json ]; then
  mkdir -p /usr/share/glvnd/egl_vendor.d
  echo '{"file_format_version":"1.0.0","ICD":{"library_path":"libEGL_nvidia.so.0"}}' > /usr/share/glvnd/egl_vendor.d/10_nvidia.json
fi
echo "== GPU: $(nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader)"
echo "== NVIDIA_DRIVER_CAPABILITIES=${NVIDIA_DRIVER_CAPABILITIES:-<chưa đặt>}"
if ! ./blender/blender -b --factory-startup --python-exit-code 1 -P tools/may-thue/kiem-gpu.py 2>&1 | grep KIEM-GPU; then
  echo "!! Blender đang vẽ bằng CPU hoặc không mở được GPU. Dừng lại để khỏi tốn tiền."
  echo "!! Tạo lại pod với biến môi trường NVIDIA_DRIVER_CAPABILITIES=all."
  exit 1
fi

if [ ${#DS[@]} -gt 0 ]; then
  mkdir -p log ra
  BAT=$(date +%s)
  for i in "${!DS[@]}"; do
    GOHA_LOOK=toon ./blender/blender -b --factory-startup --python-exit-code 1 -P tools/blender/goha3d/animatic.py --       "${BANG_CANH:-tap/sinh-ton-365/ke-hoach/animatic-canh.json}" ra --canh "${DS[$i]}" --chay --lop-phu       ${MAY_TAY:+--may-tay "$MAY_TAY"} --cat-mau studio/out/sinh-ton-365/nhap-toon/do/cat-mau.json --res "${RES_SS:-50}" --samples "${SAMP_SS:-16}" > "log/p$i.log" 2>&1 &
  done
  LOI=0; for j in $(jobs -p); do wait "$j" || LOI=1; done
  KHUNG=$(find ra -name '[0-9][0-9][0-9][0-9].png' | wc -l)
  echo "== song song xong: ${#DS[@]} tiến trình, $KHUNG khung trong $(( $(date +%s) - BAT )) s, lỗi=$LOI"
  grep -l "Traceback\|Error" log/*.log || true
  tar -cf ra.tar ra
  echo "== tải ra.tar về, rồi xoá pod"
  exit $LOI
fi

echo "== render cảnh $CANH ở $RES %"
BAT=$(date +%s)
./blender/blender -b --factory-startup --python-exit-code 1 -P tools/blender/goha3d/animatic.py -- \
  tap/sinh-ton-365/ke-hoach/animatic-canh.json ra --canh "$CANH" --lop-phu --chay --res "$RES" 2>&1 | grep -E "RESULT|LOI"
GIAY=$(( $(date +%s) - BAT ))
KHUNG=$(find ra -name '[0-9][0-9][0-9][0-9].png' | wc -l)
echo "== xong: $KHUNG khung trong $GIAY s, khoảng $(python3 -c "print(round($GIAY/max(1,$KHUNG),2))") s/khung (gồm cả dựng cảnh)"
tar -cf ra.tar ra
echo "== tải về file ra.tar, rồi DỪNG pod trên trang RunPod để ngừng tính tiền"
