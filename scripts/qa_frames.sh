#!/bin/bash
# 渲染后逐帧核验抽帧（硬性规范 §2）。
# 用法: qa_frames.sh <video.mp4> <outdir> [t1,t2,...]
# 不给时间点则自动：t=0.2 + 每 5 秒一个点。
set -euo pipefail
V="$1"; OUT="$2"; TS="${3:-}"
mkdir -p "$OUT"
if [ -z "$TS" ]; then
  DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$V")
  TS="0.2"
  t=5; while (( $(echo "$t < $DUR" | bc -l) )); do TS="$TS,$t"; t=$((t+5)); done
fi
IFS=',' read -ra ARR <<< "$TS"
for t in "${ARR[@]}"; do
  ffmpeg -v error -ss "$t" -i "$V" -frames:v 1 -vf scale=960:-1 "$OUT/t${t}.jpg" -y
done
echo "已抽 ${#ARR[@]} 帧到 $OUT —— 逐图检查：t=0.2 非空白 / 每画面有文字标识 / 字幕整句 / 无占位元素"
