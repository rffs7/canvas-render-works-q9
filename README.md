# canvas-render-works

Experiments with programmatic 2D animation rendering: stick figures,
split-screen scenes, counters and synthesized instrumental audio,
rendered frame by frame with Pillow and encoded with FFmpeg.

## Layout
- `src/` — figure drawing, layout helpers, scenes, renderer
- `examples/` — small usage notes
- `notes/` — rendering notes and benchmarks
- `assets/` — placeholder for fonts and palettes

## Running locally
```bash
pip install pillow numpy
cd src && python3 render.py dia01
```
Output lands in `out/` as MP4 (1080x1920) plus a cover PNG.

CI renders on demand via the `ci` workflow and uploads the result
as a build artifact.
