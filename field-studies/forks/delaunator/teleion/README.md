# Sun over the aqueduct

A seeded architectural mosaic for the browser or Node. This local branch
uses [Delaunator 5.1.0](https://github.com/mapbox/delaunator/tree/282a39ad4b10d863782c7bd072215c3d273b3873)
to triangulate the entire drawing, including the three arches, river, sun and
ridges. All facets are simple paths with cream strokes. Each 960 × 640 SVG
works on its own, without external fonts, scripts or images.

## Run offline

From the Delaunator root with Node 22 or later, no npm install is needed.

```sh
node teleion/render.mjs > aqueduct.svg
node teleion/render.mjs 17 100 55 > small-panes.svg
node --test teleion/bit.test.mjs test/test.js
```

The renderer prints metrics to stderr. The ES module also works in a
browser bundle or on an HTTP server that serves JavaScript modules.

```js
import {generate} from './teleion/bit.mjs';

const {svg, metrics, fields} = generate({seed: 17, density: 52, variation: 55});
```

| Integer control | Default | Effect |
| --- | --- | --- |
| seed (0–99999) | 17 | Changes the sun, mountain profile, bridge dimensions, site placement and pane colors. |
| density (1–100) | 52 | Higher values add guide sites, increase sampling and thin the cream joints. |
| variation (1–100) | 55 | Increases the mountain relief and contrast between panes. |

The optional input `fields` is an array of `[x,y]` sites in the same view box.
For example, pass the `fields` from the Teleion FastNoiseLite adapter. Sites are
rounded to tenths of a pixel. The sampler skips sites outside the frame, sites
too close to neighbors, and sites that would obscure the aqueduct or sun.
These constraints preserve the silhouette when a dense terrain is supplied.
The input coordinates influence triangulation, while the scene layout is
controlled by the three integers. No height data passes between the adapters.

Metrics count all sites, accepted input sites (`imported`) and triangles.
The output `fields` contains up to 500 triangle centroids for the next generator.
A stride through Delaunator's advancing hull order preserves samples near the
edges as well as the middle. Each centroid refers to one actual SVG pane.

## Iteration notes

- At seed 17, early ridge heights placed the sun directly over a dark mountain.
  Limiting ridge height near the sun restored a band of sky in the default scene.
- With seed 17 and variation 55, densities 1, 52 and 100 yielded 460, 692 and
  1,461 panes. The default uses 383 sites. Coupling the default FastNoiseLite
  drawing accepted 170 of its 216 points and produced 964 panes from 519 sites.
- Tests check that every triangle has positive area, total area matches the
  canvas, and output centroids cover all 24 tiles of a 6 × 4 grid at the
  sampled control limits. Try 0 / 1 / 1 and 99999 / 100 / 100 for comparison.

## Source and attribution

Mapbox's ISC notice is in [LICENSE](../LICENSE). The only change to
`index.js` is a local import for the orientation predicate. This fork ships
the original `esm/orient2d.js` and `esm/util.js` from Vladimir Agafonkin's
[robust-predicates 3.0.3](https://www.npmjs.com/package/robust-predicates/v/3.0.3),
verified against the SHA-512 integrity value in the upstream package-lock.
Its [Unlicense](vendor/robust-predicates/LICENSE) accompanies those files.
The declaration file alongside them describes the one imported function.
