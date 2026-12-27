# Tidal lines

An offline Node 22+ module. Run from this checkout.

```sh
node --test teleion/bit.test.mjs
node --input-type=module -e 'import {generate} from "./teleion/bit.mjs"; console.log(generate({seed:17}).svg)' > ink.svg
```

The adapter takes a seed from 0 to 99999, density and variation from 1 to 100 and up to 500 optional [x,y] points in a 960 × 640 viewBox. It projects the incoming triangle centers onto a smooth density curve. That curve shapes rows of pen marks. Alternate rows reverse direction to shorten travel between rows. The SVG background is transparent.

A tolerance of 0 keeps every original point. From 0 to 2 drawing units the upstream high quality algorithm reduces each stroke separately. The adapter measures the distance from every original vertex to its own retained line segment. It rejects overshoot before export. This measures sampled geometry, not physical pen accuracy. Proof the scale, stroke spacing and pen order on the actual machine.

In the linked three-stage study at seed 17, density 52 and variation 55, tolerance 0.12 retained 6,480 points. At 1.5 it retained 1,587 with nearly 1.5 units of deviation. The default 0.4 kept 3,397 of 78,387 points with a measured maximum deviation of 0.399825 units.
