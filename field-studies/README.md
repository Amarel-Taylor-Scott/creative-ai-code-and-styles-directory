# Field studies

A deterministic visual experiment with three generators, a 65-repository catalog and six proposed integrations. Checked 27 December 2026.

![Contour, mosaic and pen drawing controls](preview.png)

[Download the standalone lab](https://raw.githubusercontent.com/Amarel-Taylor-Scott/creative-ai-code-and-styles-directory/teleion-generation-lab/field-studies/index.html) and save it as index.html to run it in a browser. [Test report](samples/report.json) · [Project index](catalog.json) · [Proposed integrations](trials/README.md)

**Measured baseline**. With seed 17, density 52, variation 55 and tolerance 0.4, 216 contour sites yielded 170 imported points and 964 mosaic triangles. The pen drawing retained 3,397 of 78,387 vertices. The largest sampled deviation was 0.399825 drawing units. All 28 recipes replayed twice with identical results in Node 24.22.3. No physical plotter was measured.

| Relief | Glass | Tide |
|---|---|---|
| ![Contours](samples/master-relief.svg) | ![Mosaic](samples/master-glass.svg) | ![Pen plot](samples/master-tide.svg) |

Open index.html locally. The three live drawing tools, controls, search and downloads run without a server. Only links to source material and Intel require internet access. The downloadable package includes all runtime code for these generators. No account or credentials are needed to use them.

## A first trial

1. Select Relief and note the sampled terrain sites. Select Glass and turn off the link. The arch layout remains while the face count changes.
2. Reset and select Tide. Change pen tolerance from 0 to 0.4, then to 1.5. Compare the saved point count with the maximum sampled deviation. Tolerance is in drawing units on a 960 by 640 canvas.
3. Use Save recipe, try seed 42 and load the saved JSON to recover the initial design. Save points exports the handoff data separately. Save SVG always exports the selected drawing. Tide is transparent for plotting.
4. In the repository index, filter for a file format, business use, tool or license. Each pairing is a suggested trial. Only the three-stage study and the separate Python contour experiment have been run.

## Run or extend the lab

Node 22 or newer runs the harness from this folder without installing packages.

```sh
node lab/sweep.mjs samples/master.json new-proof
node lab/sweep.mjs
node --test forks/*/teleion/bit.test.mjs
```

The first command writes an independent proof to new-proof. The second recreates samples and the 28-case report, rendering every recipe twice. The tests cover repeatability and extremes. To add a generator, import it in lab/pipeline.mjs, pass the preceding stage's fields when linked and return svg, metrics and fields. Add an isolated and a linked check in lab/sweep.mjs. The raw points are ordered [x, y] pairs in drawing units. The output report stores SHA-256 checksums and sizes. The browser includes a bundled copy of the code. After editing the generators, run npm ci --prefix tools --ignore-scripts then node lab/rebuild.mjs to rebuild the browser code with esbuild 0.25.12.

The optional Python contour experiment under contours/ has separate dependencies. It writes four SVGs and checks that fixed input settings generate identical ordered path coordinates within the same process. The provided SVGs can be viewed without Python.

## Provenance

forks.json pins each upstream commit and its local teleion branch commit. The source package includes runtime files, license notices and changes as patches. FastNoiseLite uses MIT, Delaunator uses ISC, robust-predicates uses the Unlicense and Simplify.js uses BSD-2-Clause. Their notices accompany the source and are embedded in the offline lab. The new lab code follows the directory’s MIT license. To apply a patch in a clean upstream checkout at the listed revision, use git apply with the corresponding file in patches/. This package contains no GitHub account configuration. It does not create hosted GitHub forks.

## Intel

The Intel catalog entries include suggestions for using connected tools. Published repository records may retain the original description even when their questions and connections change. An Intel link in the index opens the source record or a search. See [the submission topic](https://intel.teleionlabs.com/items.json?topic=procedural%20and%20parametric%20generation) for newly indexed items.

## A second test with retail labels

[Price-card procedure](retail/README.md) · [Fictional source CSV](retail/sample.csv) · [Eight-card print proof](retail/proof.svg)

The separate Python harness uses Zint to make a Code 128 barcode for each internal stock code. Independent software decoded all eight labels from page renders at 150 and 300 dpi. These checks cover the digital proof. A physical printer and a store scanner still need a separate test. The direct SVG layout is distinct from the proposed Scribus merge in the six trials.

## Source package scope

The fork directories here contain the runtime subset needed by the lab. The optional upstream tests mentioned in individual fork notes run in full checkouts with the patches applied. The tests in the quick start above run in this package as supplied.
