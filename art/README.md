# Shiomi · Seaside Line

The demo tracks car 27 on a fictional electric railway. The extension's speech bubble appears on the train headboard and the enamel mug. The two characters on the destination blind spell 汐見 (Shiomi). They are individual strokes, so the model opens without installing a Japanese font.

The train, both camera shots, viaduct, bay, lighthouse, mug and ticket are built from geometry in this directory. The site serves pre-rendered media. Page visitors do not need a 3D renderer. The Blender scenes use procedural materials, Blender's built-in lettering and no external textures.

## Scene sources

| File | Purpose |
| --- | --- |
| [geometry.py](geometry.py) | Materials, meshes, tubes, lathing, lettering and motion drivers |
| [surfaces.py](surfaces.py) | Clear coat, roof metal, wood grain, polished rails and shared shader nodes |
| [railcar.py](railcar.py) | Body panels, bogies, windows, destination blind, headboard and pantograph |
| [interior.py](interior.py) | Open window frames, coated glass, motorman, seated passengers, lighting and suspended straps |
| [scenery.py](scenery.py) | Track, overhead lines, distant coast, boats and sunset water for the guide cover |
| [bridge.py](bridge.py) | Riveted steel trusses, check rails, walkways, weathering and wet granite piers |
| [spectrum.py](spectrum.py) | Wave displacement, crest compression and sunlight refracted onto the seabed |
| [tides.py](tides.py) | Sand, rocks, water shading and coastal lighting for both themes |
| [coast.py](coast.py) | Light, cameras, animation and output settings |
| [headlands.py](headlands.py) | Breakwaters, cottages, lighthouse beacon and articulated gulls |
| [shiomi.py](shiomi.py) | The ferry landing, hillside houses, hilltop shrine and fishing boat shared by the tracking shot and the sunset cover |
| [sky.py](sky.py) | High clouds, gulls and stars around the headline |
| [harbour.py](harbour.py) | Car 27 crossing the bay at sunset, seen from the side for the video guide |
| [souvenir.py](souvenir.py) | Car 27 coffee mug and punched ticket |
| [encode.sh](encode.sh) | AV1 and H.264 MP4 encodes for both cameras in daylight and at dusk |

The tracking camera, wheelsets and waves repeat every 192 frames (6.4 seconds at 30 fps). Render 210 frames per camera. The extra 18 frames match the motion at the beginning of the shot. The encoder blends those matching phases over the first 0.6 seconds to hide the change in seabed rocks and rust patterns. Still posters use frame 193 to match the first encoded frame.

The camera moves with the train. Both compositions leave water visible to the left of the chat. The bridge, pier foam and seabed pass at the same speed. Surface textures use local coordinates in metres so the grain stays attached to each moving object. The sleeper material uses the object pass index to vary the grain across the 64 sleepers in one loop.

The portrait camera uses a 33.4 mm lens and a smaller vertical movement. The carriage stays between 22% and 81% of the image width throughout the loop, with the wheels above 39% of the image height. Check the crop in the player at 320 × 568 and 390 × 844, including the LIVE badge, the first chat rows and the transport controls.

The two gulls glide and flap across the bay, leaving both cameras before the shot repeats. Each wing has a separate wrist that follows the inner wing with a short delay.

The sea combines three directional [finite-depth wave spectra](https://wavespectra.readthedocs.io/en/latest/construction.html). Blender's bundled NumPy transforms them into a moving mesh with extra resolution near the camera. Surface compression and height control whitecaps. The pier wake follows the span length in `scenery.py`. Keep the pier footprint in `tides.py` and `spectrum.py` aligned with the stonework in `bridge.py`.

The spectrum rolls off short waves to make room for painted ripples. In `tides.py`, three layers of stretched noise shape the broad colour washes, broken edges and small glints. Two coordinates locate each stroke on the water and the other two follow a circle over the loop. The brightest strokes follow the sun's direction in `sky()`.

In daylight, rays bend through the waves and concentrate on a plane 1.5 m below the surface. The sand and stones share this [refracted light pattern](https://developer.nvidia.com/blog/generating-ray-traced-caustic-effects-in-unreal-engine-4-part-2/). At dusk, a gentler wave field reflects the sunset and harbour lights.

At dusk, two spotlights attached to the sprung body illuminate the rails and the beacon peaks twice per loop. To check a change, compare frames 1 and 193 with the same motion blur settings and watch the transition from 192 to 1.

## Render

Run the commands from the repository root with Blender 5.3.1 and FFmpeg with libx264 and libsvtav1. Use a fresh directory with room for the four PNG sequences. Add `--metal` after Blender's argument separator to use Cycles on an Apple GPU.

```sh
frames="$(mktemp -d)"
for theme in day night; do
  set --
  name=shiomi
  if [ "$theme" = night ]; then
    set -- --night
    name=shiomi-night
  fi
  dir="$frames/$theme"
  mkdir -p "$dir/wide" "$dir/tall"
  blender -b --factory-startup --python-exit-code 1 -P art/coast.py -- "$@" \
    --width 1536 --samples 15 --frame 1 --end 210 \
    --save "$dir/wide/Scene.blend" --out "$dir/wide/coast-"
  blender -b --factory-startup --python-exit-code 1 -P art/coast.py -- "$@" \
    --portrait --width 768 --samples 15 --frame 1 --end 210 \
    --save "$dir/tall/Scene.blend" --out "$dir/tall/coast-"
  sh art/encode.sh "$dir" public both "$theme"

  blender -b --factory-startup --python-exit-code 1 -P art/coast.py -- "$@" \
    --width 2368 --samples 40 --frame 193 --out "$PWD/src/assets/$name.png"
  blender -b --factory-startup --python-exit-code 1 -P art/coast.py -- "$@" \
    --portrait --width 1248 --samples 32 --frame 193 --out "$PWD/src/assets/$name-tall.png"
  blender -b --factory-startup --python-exit-code 1 -P art/sky.py -- "$@" \
    --save "$dir/Sky.blend" --out "$PWD/src/assets/sky-$theme.webp"
done
```

The saved projects open in camera view with the initial wave mesh. Use `coast.py` to recalculate waves and refracted light for each frame. Use `--frame 80` without `--end` and a PNG output path to inspect a single frame. The encoder writes H.264 and AV1 at 1536 × 864 for landscape and 768 × 960 for portrait. Pass `wide` or `tall` as its third argument to encode one camera.

The demo loads [shiomi.mp3](../public/shiomi.mp3) only when the viewer enables ambient sound and starts playback. The stereo track mixes separate AI-generated electric tram and harbour recordings from OpenAI Sound. Over 12.8 seconds the wheel rhythm repeats three times, the motor twice and the water once. Keep the audio separate so the water can continue across two video loops.

[Coast.astro](../src/components/Coast.astro) selects the active theme and camera. Astro produces responsive WebP posters from the PNGs. Each poster uses the same camera as its movie. The separate transparent 2400 × 400 sky sits behind the headline. Keep the top of the world shader in sync with `--sky` in [global.css](../src/styles/global.css). The [player styles](../src/styles/demo.css) blend the top of the shot into that sky and soften the landscape outside the interactive frame. The lighthouse, cottages and lighting belong to the moving scene.

The guide cover and mug are independent renders. The cover shows the evening train in profile from across the water. The wider span between the masts clears the car. This lower camera uses a stronger reflection to pick up the lit windows and sunset.

```sh
blender -b --factory-startup --python-exit-code 1 -P art/harbour.py -- \
  --samples 40 --save "$frames/Shiomi-Harbour.blend" --out "$PWD/src/assets/harbour.png"
blender -b --factory-startup --python-exit-code 1 -P art/souvenir.py -- \
  --samples 80 --save "$frames/Shiomi-Coffee.blend" --out "$PWD/src/assets/coffee.png"
```

## Guide illustrations and video

[Guide.astro](../src/components/Guide.astro) shows the chat switch, drag handle or color picker over a single sunset render. Hovering or focusing a numbered step changes the control and its SVG pointer without fetching the video. With the [local production preview](../README.md) running, run `yarn guide` to capture these controls from the demo in Chromium at 4× scale. Check the pointer positions after changing a crop. Rebuild to include the new files.

The two silent `public/guide-*.mp4` videos show the local player in Japanese and English. For a new take, use a 1024 × 576 viewport at 2× scale. Check that the captured frame is 2048 × 1152 and that all four edges are visible. Use the light theme and the extension defaults. Start with the player in fullscreen and chat switched off. Show chat, move it to the right and resize the lower left corner. Zoom to 1.55× around the background opacity control, then 1.62× around Chat-Only Mode. Close settings, hover over chat and move away. Leave time to see the input open and close. Export at 1536 × 864, 30 fps, H.264, yuv420p and faststart.

Edit each language's `public/guide-*.vtt` alongside the video. Keep the cues in plain text and match adjacent start and end times so the instructions stay visible. The dialog displays the active cue above the picture. Native fullscreen uses the same track with `line:4%` to keep the text clear of the playback bar. Check the longest cue at a width of 320 px. The numbered steps link to the first, second and fourth cues. If you reorder the steps, update `shots` in [Guide.astro](../src/components/Guide.astro) and check each link.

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
