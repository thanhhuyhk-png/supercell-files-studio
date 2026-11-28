# Thử một biến thể màu trên 6 cảnh đại diện; biến môi trường GOHA_* đặt trước lệnh.
# bash tools/kiem/thu-look.sh <ten-bien-the>  → studio/out/sinh-ton-365/look/<ten>.jpg (cột: XbX mẫu | hiện tại | biến thể)
set -e
cd "<THU_MUC_DU_AN>"
T=studio/out/sinh-ton-365/look; C="3,10,13,17,70,134"
/d/tools/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P tools/blender/goha3d/animatic.py -- tap/sinh-ton-365/ke-hoach/animatic-canh.json $T/$1 --canh $C 2>&1 | grep RESULT-ALL
L=""; for i in 003 010 013 017 070 134; do L="$L $T/mau/c$i.png studio/out/sinh-ton-365/animatic/c$i.png $T/$1/c$i.png"; done
python -X utf8 -I tools/kiem/ghep-luoi.py $T/$1.jpg 3 $L
