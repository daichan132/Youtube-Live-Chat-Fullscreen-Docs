#!/bin/sh
# Each theme has wide/ and tall/ folders with coast-0001.png ... coast-0192.png.
set -eu
frames=${1:?Pass the folder containing wide/ and tall/}
output=${2:-public}
case ${4:-day} in
  day) name=coast ;;
  night) name=coast-night ;;
  *) echo 'Use day or night as the fourth argument.' >&2; exit 1 ;;
esac
mkdir -p "$output"

encode() {
  source=$1
  file=$2
  resolution=$3
  shift 3
  ffmpeg -hide_banner -v error -y -framerate 30 -i "$frames/$source/coast-%04d.png" \
    -frames:v 192 -an -vf "scale=$resolution:flags=lanczos:out_color_matrix=bt709,format=yuv420p" \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 "$@" -movflags +faststart "$output/$file.mp4"
}

if [ "${3:-both}" != tall ]; then
  encode wide "$name" 1280:720 -c:v libx264 -crf 22 -preset slow -threads 6
  encode wide "$name-av1" 1536:864 -c:v libsvtav1 -crf 34 -preset 5 -svtav1-params tune=0:lp=6
fi
if [ "${3:-both}" != wide ]; then
  encode tall "$name-tall" 736:920 -c:v libx264 -crf 22 -preset slow -threads 6
  encode tall "$name-tall-av1" 800:1000 -c:v libsvtav1 -crf 35 -preset 5 -svtav1-params tune=0:lp=6
fi
