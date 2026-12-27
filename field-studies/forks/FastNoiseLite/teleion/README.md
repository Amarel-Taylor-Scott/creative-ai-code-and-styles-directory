# Teleion relief study

Generate an original, self-contained, 960 × 640 SVG contour map with corresponding
2D sample sites. The adapter imports the upstream MIT-licensed JavaScript
distribution in this checkout. No npm packages, build process or network access
are needed. The original noise library is unchanged.

## Run

From the FastNoiseLite repository root, use Node 22 or later. The renderer writes
SVG to standard output and numeric metrics to standard error.

```sh
node teleion/render.mjs > relief.svg
node teleion/render.mjs 42 50 50 > ridge.svg
node --test teleion/bit.test.mjs
```

Inside a browser bundle or a Node ES module, import the generator directly.

```js
import { generate } from './teleion/bit.mjs';
const { svg, metrics, fields } = generate({ seed: 17, density: 52, variation: 55 });
```

## Adjust the drawing

| Integer control | Default | Effect |
| --- | --- | --- |
| seed (0–99999) | 17 | Sets both the base noise and the displacement field. |
| density (1–100) | 52 | Controls 12–36 contour levels and 54–486 sites in discrete steps. The terrain stays fixed. |
| variation (1–100) | 55 | Raises the base frequency, fractal gain and domain warp to add smaller landforms. |

Each map normalizes its own height range. Cream marks lows, greens mark slopes,
and terracotta marks the highest ground. Triangles mark up to eight separated
local maxima. Heights are synthetic and carry no geographic units.

The generator evaluates four octaves of OpenSimplex2S on a four-pixel lattice.
It extracts contour loops with interpolated marching squares, resolves saddle
cells using the bilinear determinant, and closes loops beyond the viewport.
Even-odd fills preserve holes. Metrics report the number of levels, closed
contours including off-frame closures, marked peaks and sample sites.

For a downstream triangulation, `fields` provides row-major `[x, y]` pairs in SVG
coordinates. Each square tile contributes one point. The point follows the nearest
contour vertex within 40% of the tile width from its center, falling back to the
center in flat regions. These are evenly spaced sites for meshing, not ordered
contour paths.

## Compare iterations

1. Render `17 52 55`, then `17 90 55`. The same peaks should have more contour lines.
2. Render `17 52 95` to change the landforms while keeping level count fixed.
3. Run the tests after changes. They cover reproducibility, the default metrics,
   closed subpaths, control bounds, sample spacing by tile, and input validation.

For exact comparisons, record the fork revision along with the three controls.
This adapter was developed against [Auburn/FastNoiseLite at 785f37a](https://github.com/Auburn/FastNoiseLite/tree/785f37a9ad76e283586a379675085f2063ae03f7).
