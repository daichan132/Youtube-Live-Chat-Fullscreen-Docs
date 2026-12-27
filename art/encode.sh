#!/bin/sh
# Input folders contain the camera renders coast-0001.png ... coast-0192.png.
set -eu
frames=${1:?Pass the folder containing wide/ and tall/}
output=${2:-public}
mkdir -p "$output"

encode() {
  source=$1
  name=$2
  resolution=$3
  shift 3
  ffmpeg -hide_banner -v error -y -framerate 30 -i "$frames/$source/coast-%04d.png" \
    -frames:v 192 -an -vf "scale=$resolution:flags=lanczos:out_color_matrix=bt709,format=yuv420p" \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 "$@" -movflags +faststart "$output/$name.mp4"
}

if [ "${3:-both}" != tall ]; then
  encode wide coast 1280:720 -c:v libx264 -crf 22 -preset slow -threads 6
  encode wide coast-av1 1536:864 -c:v libsvtav1 -crf 34 -preset 5 -svtav1-params tune=0:lp=6
fi
if [ "${3:-both}" != wide ]; then
  encode tall coast-tall 736:920 -c:v libx264 -crf 22 -preset slow -threads 6
  encode tall coast-tall-av1 800:1000 -c:v libsvtav1 -crf 35 -preset 5 -svtav1-params tune=0:lp=6
fi
