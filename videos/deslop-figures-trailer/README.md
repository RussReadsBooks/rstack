# deslop-figures launch trailer

A 39-second launch trailer for the `deslop-figures` skill inside `rstack`, built with [Remotion](https://www.remotion.dev) at 1920x1080 and 30 fps. Reuse this folder as a starting template for other `rstack` skills and plugin launches.

The narration script lives in `inputs/script.md`. Each `##` heading is one scene, and each `>` line is one voiceover clip.

## Setup and render

```console
npm install
./scripts/sync_assets.sh
PY=~/repos/esmv-video/.tts/venv/bin/python
$PY scripts/make_vo.py af_heart 1.0
$PY scripts/make_music.py
npm run lint
python3 scripts/timings.py
npx remotion studio
npx remotion render DeslopFiguresTrailer out/deslop-figures-trailer-master.mp4 --concurrency=8
```

Compress to ~6 MB with `+faststart` for GitHub README inline playback, X, and LinkedIn:

```console
ffmpeg -y -i out/deslop-figures-trailer-master.mp4 \
  -c:v libx264 -preset slow -crf 22 -profile:v high -level 4.1 -pix_fmt yuv420p \
  -c:a aac -b:a 128k -ar 44100 -ac 2 \
  -movflags +faststart \
  out/deslop-figures-trailer.mp4
```

Verify specific frames without a full render:

```console
node scripts/stills.mjs 68 172 450 715 990 1177
```

Generated audio (`public/vo/`, `public/music/`), synced repo copies (`public/figures/`, `public/fonts/`, `public/brand/`), `node_modules/`, and renders (`out/`) stay out of git. Run `./scripts/sync_assets.sh` and the two Python scripts above to regenerate everything from scratch.

## Layout

- `inputs/script.md`: scene-by-scene narration and visual cues.
- `scripts/sync_assets.sh`: copies the `rstack` icon, IBM Plex Sans fonts, and all 16 before/after figures from the parent repo into `public/`.
- `scripts/make_vo.py`: Kokoro TTS voiceover generator with phrase-level speed modulation, custom IPA overrides, pause stitching, and silence trimming.
- `scripts/make_music.py`: procedural studio soundtrack and diversified SFX (`thud0..4`, `pop0..5`, `swipe`, `riser`, `click`, `sparkle`).
- `src/timeline.ts`: computes scene and line frame offsets directly from `src/vo.json`.
- `src/components/kit.tsx`: shared backdrop, headers, `FigureCard`, `WipeStage`, `Terminal`, `BrandMark`, and stamps.
- `src/scenes/`: four scenes (`HeroWipe.tsx`, `Slideshow.tsx`, `Books.tsx`, `CTA.tsx`).
- `src/Video.tsx`: sequences scenes, voiceover, music, SFX, captions, and optional review watermark (`WATERMARK`).
