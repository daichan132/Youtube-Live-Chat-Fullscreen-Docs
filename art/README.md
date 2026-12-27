# Shiomi · Seaside Line

The demo tracks car 27 on a fictional electric railway. The extension's speech bubble appears on the train headboard and the enamel mug. The two characters on the destination blind spell 汐見 (Shiomi). They are individual strokes, so the model opens without installing a Japanese font.

The train, both camera shots, viaduct, bay, lighthouse, mug and ticket are built from geometry in this directory. The site serves pre-rendered media. Page visitors do not need a 3D renderer. The Blender scenes use procedural materials, Blender's built-in lettering and no external textures.

## Scene sources

| File | Purpose |
| --- | --- |
| [geometry.py](geometry.py) | Materials, meshes, tubes, lathing, lettering and motion drivers |
| [railcar.py](railcar.py) | Body panels, bogies, windows, destination blind, headboard and pantograph |
| [scenery.py](scenery.py) | Viaduct, overhead lines, shader for the water, distant coast and boats |
| [coast.py](coast.py) | Light, cameras, animation and output settings |
| [harbour.py](harbour.py) | The six-to-one sunset panorama behind the three guide illustrations |
| [souvenir.py](souvenir.py) | Car 27 coffee mug and punched ticket |
| [encode.sh](encode.sh) | AV1 and H.264 MP4 encodes for the two shots |

The tracking camera, wheelsets and bridge use a 192-frame cycle. At 30 fps it runs for 6.4 seconds. Frame 193 returns to the start of the motion and is omitted. The portrait camera reframes the action above the chat. The landscape composition keeps the train on the left.

## Render

Run these commands from the repository root with Blender 5.3.1 and FFmpeg with libx264 and libsvtav1. Use a fresh output directory with room for both sets of PNGs. The commands use Cycles on CPU. Add `--metal` after the argument separator in the train commands to use a compatible Apple GPU.

```sh
frames="$(mktemp -d)"
mkdir -p "$frames/wide" "$frames/tall"
blender -b --factory-startup --python-exit-code 1 -P art/coast.py -- \
  --width 1664 --samples 32 --frame 1 --end 192 \
  --save "$frames/Shiomi.blend" --out "$frames/wide/coast-"
blender -b --factory-startup --python-exit-code 1 -P art/coast.py -- \
  --portrait --width 896 --samples 24 --frame 1 --end 192 \
  --save "$frames/Shiomi-Portrait.blend" --out "$frames/tall/coast-"
sh art/encode.sh "$frames" public
```

The encoder replaces all four movies in `public/`. Pass `wide` or `tall` as its third argument to update one camera. Use `--frame 80` without `--end` and a PNG output path for a single inspection frame.

Posters and the small illustration are independent renders. Astro resizes them and produces responsive WebP files at build time.

```sh
blender -b --factory-startup --python-exit-code 1 -P art/coast.py -- \
  --width 2368 --samples 40 --out "$PWD/src/assets/shiomi.png"
blender -b --factory-startup --python-exit-code 1 -P art/coast.py -- \
  --portrait --width 1248 --samples 32 --out "$PWD/src/assets/shiomi-tall.png"
blender -b --factory-startup --python-exit-code 1 -P art/harbour.py -- \
  --samples 40 --save "$frames/Shiomi-Harbour.blend" --out "$PWD/src/assets/harbour.png"
blender -b --factory-startup --python-exit-code 1 -P art/souvenir.py -- \
  --samples 80 --save "$frames/Shiomi-Coffee.blend" --out "$PWD/src/assets/coffee.png"
```

The saved projects open in camera view. If rendering both train projects from Blender's UI, pick separate output directories first. Each defaults to `//frames/coast-`.

## Guide illustrations and video

[Guide.astro](../src/components/Guide.astro) shows three different crops of a single harbour render. The SVG pointer sits on top of the real chat switch, drag handle and color picker. With the [local production preview](../README.md) running, run `yarn guide` to capture these controls from the demo in Chromium at 4× scale. Rebuild to include the new files.

The two silent `public/guide-*.mp4` videos show the local player in Japanese and English. For a new take, use a 1024 × 576 viewport at 2× scale. Check that the captured frame is 2048 × 1152 and that all four edges are visible. Use the light theme and the extension defaults. Start with the player in fullscreen and chat switched off. Show chat, move it to the right and resize the lower left corner. Zoom to 1.55× around the background opacity control, then 1.62× around Chat-Only Mode. Close settings, hover over chat and move away. Leave time to see the input open and close. Export at 1536 × 864, 30 fps, H.264, yuv420p and faststart.

Edit each language's `public/guide-*.vtt` alongside the video. Keep the cues in plain text and match adjacent start and end times so the instructions stay visible. The dialog displays the active cue above the picture. Native fullscreen uses the same track with `line:4%` to keep the text clear of the playback bar. Check the longest cue at a width of 320 px and update the displayed duration if the edit changes length.

The Traditional Chinese track follows the English recording. The guide pages and video sitemap use posters taken from the recording just after resizing the chat. Regenerate both posters with FFmpeg from the repository root.

```sh
for lang in en ja; do
  ffmpeg -ss 8.5 -i "public/guide-$lang.mp4" -frames:v 1 -vf scale=1280:-2 -q:v 3 -update 1 "public/guide-$lang.jpg"
done
```

When publishing a new recording, update its publication date in [guides.ts](../src/lib/guides.ts). Keep the original date for routine rebuilds.

## Icons and previews

The speech bubble icon is from [extension v2.3.27](https://github.com/daichan132/Youtube-Live-Chat-Fullscreen/tree/385de6365572dbb9c2c2b64c116cbb168fb9a3bc).

```sh
git -C ../Youtube-Live-Chat-Fullscreen show 385de6365572dbb9c2c2b64c116cbb168fb9a3bc:public/icon/128.png > public/icon.png
```

The Chrome and Firefox marks are supplied by the corresponding `@browser-logos` packages. The link previews in `public/share-*.jpg` are browser captures of the running demo. See [the site README](../README.md) for the capture command.

## Fonts

The site serves DM Sans from Fontsource. The two handwritten hints use local Caveat and Yomogi subsets. After changing the English or Japanese hint, run `uv run art/subset_notes.py` after installing the Yarn dependencies. The script reads letters from the locale files. The SIL Open Font License notices are in `public/*-OFL.txt`.
