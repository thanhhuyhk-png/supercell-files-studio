#!/bin/sh
# Thu nhỏ ảnh PNG để xem nhanh: xem-nho.sh <thư mục ra> <ảnh...> (rộng 960, jpg)
out=$1; shift; mkdir -p "$out"
for f in "$@"; do n=$(basename "$f" .png); ffmpeg -loglevel error -y -i "$f" -vf scale=960:-1 -q:v 4 "$out/$n.jpg"; done
