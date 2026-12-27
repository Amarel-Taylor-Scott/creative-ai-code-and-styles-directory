# Linking terrain, triangulation and pen drawings

On 27 December 2026 a design study used three local forks and one set of inputs to make three SVG files. The [browser lab](index.html) runs offline when downloaded. [The implementation and tests](README.md) include the pinned upstream revisions.

| Seed | Density | Variation | Tolerance | Coupling |
|---|---|---|---|---|
| 17 | 52 | 55 | 0.4 units | Enabled |

1. FastNoiseLite supplies a sampled field. Marching squares produced 71 rings and 216 representative sites.
2. The Delaunator adapter kept 170 sites and filled the remaining gaps around the aqueduct. With independent generation the same settings gave 692 triangles. With contour sites included the count rose to 964. A subset of 500 centers shaped the third drawing.
3. The Simplify.js adapter checked every sampled point against its corresponding retained segment. Thinning 87 strokes at tolerance 0.4 reduced 78,387 points to 3,397. The maximum deviation was 0.399825 drawing units. The SVG fell from 849,963 to 40,065 bytes.

![Relief](samples/master-relief.svg)
![Glass](samples/master-glass.svg)
![Tide](samples/master-tide.svg)

All 28 configurations were run twice under Node 24.22.3 and the output data and SVG strings matched within each pair. These measurements concern drawing geometry. They do not predict physical plotting time.

[Input recipe](samples/master.json) · [All measurements](samples/report.json) · [Searchable tool catalog data](catalog.json)
