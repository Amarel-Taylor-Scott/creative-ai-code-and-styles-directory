import test from 'node:test';
import assert from 'node:assert/strict';
import {generate} from './bit.mjs';

test('default scene can be regenerated exactly', () => {
    const drawing = generate();
    assert.deepEqual(drawing, generate({seed: 17, density: 52, variation: 55}));
    assert.deepEqual(drawing.metrics, {triangles: 692, sites: 383, imported: 0});
    assert.match(drawing.svg, /viewBox="0 0 960 640"/);
    assert.doesNotMatch(drawing.svg, /NaN|Infinity|undefined|<script|href=/);
    assert.notDeepEqual(drawing.fields, generate({seed: 18}).fields);
    assert.notDeepEqual(drawing.fields, generate({variation: 95}).fields);
    assert.ok(generate({density: 1}).metrics.triangles < generate({density: 100}).metrics.triangles);
});

test('every pane has area, the mesh fills the canvas, and outputs are real pane centers', () => {
    for (const seed of [0, 17, 99999]) {
        for (const density of [1, 100]) {
            for (const variation of [1, 100]) {
                const {svg, fields, metrics} = generate({seed, density, variation});
                let area = 0;
                const centers = new Set();
                for (const [, path] of svg.matchAll(/<path d="M([0-9.L,]+)Z"/g)) {
                    const [a, b, c, d, e, f] = path.split(/[L,]/).map(Number);
                    const paneArea = Math.abs((c - a) * (f - b) - (d - b) * (e - a)) / 2;
                    assert.ok(paneArea > 0);
                    area += paneArea;
                    centers.add(String([(a + c + e) / 3, (b + d + f) / 3]));
                }
                assert.ok(Math.abs(area - 960 * 640) < 1e-6);
                assert.equal(centers.size, metrics.triangles);
                assert.equal(fields.length, Math.min(500, metrics.triangles));
                assert.equal(fields.length, new Set(fields.map(String)).size);
                assert.ok(fields.every(p => centers.has(String(p))));
                const tiles = fields.map(([x, y]) => Math.floor(x / 160) + 6 * Math.floor(y / 160));
                assert.equal(new Set(tiles).size, 24);
            }
        }
    }
});

test('coupling changes the mesh and tolerates duplicate sites and invalid points', () => {
    const fields = Array.from({length: 216}, (_, i) => [25 + (i % 18) * 53, 26 + Math.floor(i / 18) * 53]);
    const result = generate({fields});
    assert.ok(result.metrics.imported > 100);
    assert.deepEqual(result, generate({fields: [...fields, ...fields, [NaN, 55], [990, 12], null]}));
    assert.notDeepEqual(result.fields, generate().fields);
});

test('rejects controls outside integer limits', () => {
    for (const bad of [{seed: -1}, {seed: 100000}, {seed: '17'}, {density: 1.5},
        {density: 0}, {variation: 101}, {variation: NaN}]) {
        assert.throws(() => generate(bad), RangeError);
    }
});
