#!/bin/sh
# Each camera renders 192 frames plus 18 in phase with the start of the next lap.
set -eu
frames=${1:?Pass the folder containing wide/ and tall/}
output=${2:-public}
case ${4:-day} in
  day)
    name=coast
    h264_crf=27
    av1_crf=41
    ;;
  night)
    # Preserve the low-contrast ripples and lattice in the bridge shadow.
    name=coast-night
    h264_crf=25
    av1_crf=35
    ;;
  *) echo 'Use day or night as the fourth argument.' >&2; exit 1 ;;
esac
mkdir -p "$output"

encode() {
  source=$1
  file=$2
  resolution=$3
  shift 3
  input="$frames/$source/coast-%04d.png"
  # The sea and camera repeat, but the rocks and oxide patterns are unique.
  # Ease between matching wave phases, retaining the full 6.4 s of movement.
  ffmpeg -hide_banner -v error -y -xerror \
    -framerate 30 -start_number 1 -i "$input" -framerate 30 -start_number 193 -i "$input" \
    -filter_complex "[0:v]format=gbrp[lap];[1:v]trim=end_frame=18,format=gbrp[tail];\
[lap][tail]blend=all_expr='A+(B-A)*(0.5+0.5*cos(PI*T*30/17))':eof_action=pass:repeatlast=0,\
scale=$resolution:flags=lanczos:out_color_matrix=bt709,format=yuv420p[film]" \
    -map '[film]' -frames:v 192 -an \
    -colorspace bt709 -color_primaries bt709 -color_trc iec61966-2-1 "$@" -movflags +faststart "$output/$file.mp4"
}

camera() {
  i=1
  while [ "$i" -le 210 ]; do
    frame=$(printf '%s/%s/coast-%04d.png' "$frames" "$1" "$i")
    [ -s "$frame" ] || { echo "Missing frame: $frame" >&2; exit 1; }
    i=$((i+1))
  done
  encode "$1" "$2" "$3" -c:v libx264 -crf "$h264_crf" -g 192 -aq-mode 3 -preset veryslow -refs 5 -threads 6
  encode "$1" "$2-av1" "$3" -c:v libsvtav1 -crf "$av1_crf" -g 192 -preset 4 -svtav1-params tune=0:lp=6
}

if [ "${3:-both}" != tall ]; then
  camera wide "$name" 1536:864
fi
if [ "${3:-both}" != wide ]; then
  camera tall "$name-tall" 768:960
fi
