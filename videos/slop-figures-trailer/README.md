# slop-figures launch trailer

A ~40-second evil-twin launch trailer for the `slop-figures` skill inside `rstack`, built with [Remotion](https://www.remotion.dev) at 1920x1080 and 30 fps. Mirrors `videos/deslop-figures-trailer/` scene for scene, starting from a clean figure and ruining it on purpose.

The narration script lives in `inputs/script.md`. Each `##` heading is one scene, and each `>` line is one voiceover clip.

## Setup and render

```console
npm install
./scripts/sync_assets.sh
KOKORO_DIR=/path/to/kokoro-tts python3 scripts/make_vo.py af_heart 1.0
python3 scripts/make_music.py
npm run lint
python3 scripts/timings.py
npx remotion studio
npm run render
```

`npm run render` renders `output/slop-figures-trailer-master.mp4` and compresses the final web release (`~6 MB`, `+faststart`, ready for GitHub, X, and LinkedIn) directly to `output/slop-figures-trailer.mp4`.

Verify specific frames without a full render:

```console
node scripts/stills.mjs 68 172 450 715 990 1177
```

Generated audio (`public/vo/`, `public/music/`), synced repo copies (`public/figures/`, `public/fonts/`, `public/brand/`), `node_modules/`, and renders (`output/`) stay out of git. Run `./scripts/sync_assets.sh` and the two Python scripts above to regenerate everything from scratch.

## Layout

- `inputs/script.md`: scene-by-scene narration and visual cues.
- `scripts/sync_assets.sh`: copies the `rstack` icon, IBM Plex Sans fonts, and all 11 clean-to-slop before/after pairs from the parent repo into `public/`.
- `scripts/make_vo.py`: Kokoro TTS voiceover generator with phrase-level speed modulation, custom IPA overrides, pause stitching, and silence trimming.
- `scripts/make_music.py`: procedural studio soundtrack and SFX (`thud0..4`, `pop0..5`, `swipe`, `riser`, `click`, `sparkle`).
- `src/timeline.ts`: computes scene and line frame offsets directly from `src/vo.json`.
- `src/components/kit.tsx`: shared backdrop, headers, `FigureCard`, `WipeStage`, `Terminal`, `BrandMark`, and stamps.
- `src/scenes/`: four scenes (`HeroWipe.tsx`, `Slideshow.tsx`, `Books.tsx`, `CTA.tsx`).
- `src/Video.tsx`: sequences scenes, voiceover, music, SFX, captions, and optional review watermark (`WATERMARK`).
