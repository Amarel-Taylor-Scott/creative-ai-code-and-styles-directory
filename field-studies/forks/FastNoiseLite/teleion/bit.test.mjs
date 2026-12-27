import test from 'node:test';
import assert from 'node:assert/strict';
import { generate } from './bit.mjs';

test('default repeatability and closed level rings', () => {
  const result = generate();
  assert.deepEqual(result, generate({ seed: 17, density: 52, variation: 55 }));
  const { svg, metrics } = result;
  assert.deepEqual(metrics, { levels: 24, contours: 71, peaks: 4, samples: 216 });
  assert.match(svg, /viewBox="0 0 960 640"/);
  assert.doesNotMatch(svg, /NaN|Infinity|undefined|<script|href=/);
  const paths = Array.from(svg.matchAll(/stroke-opacity="[^"]+" stroke-width="[^"]+" d="([^"]+)"/g), m => m[1]);
  assert.equal(paths.length, metrics.levels);
  assert.equal(paths.join('').split('Z').length - 1, metrics.contours);
  for (const path of paths) assert.match(path, /^(?:M[-0-9., ]+Z)+$/);
});

test('control limits keep all samples unique and in frame', () => {
  for (const seed of [0, 99999]) {
    for (const density of [1, 100]) {
      for (const variation of [1, 100]) {
        const { fields, metrics, svg } = generate({ seed, density, variation });
        assert.equal(metrics.samples, density === 1 ? 54 : 486);
        assert.equal(metrics.levels, density === 1 ? 12 : 36);
        assert.equal(fields.length, metrics.samples);
        assert.equal(new Set(fields.map(String)).size, fields.length);
        assert.ok(fields.every(([x, y]) => x > 0 && x < 960 && y > 0 && y < 640));
        const cols = density === 1 ? 9 : 27;
        const side = 960 / cols;
        fields.forEach(([x, y], i) => {
          assert.equal(Math.floor(x / side), i % cols);
          assert.equal(Math.floor(y / side), Math.floor(i / cols));
        });
        assert.doesNotMatch(svg, /NaN|Infinity/);
      }
    }
  }
});

test('seed and roughness alter geometry while density preserves summits', () => {
  const base = generate();
  assert.notDeepEqual(base.fields, generate({ seed: 18 }).fields);
  assert.notDeepEqual(base.fields, generate({ variation: 90 }).fields);
  const summits = svg => svg.match(/translate\([^)]+\)/g);
  assert.deepEqual(summits(base.svg), summits(generate({ density: 99 }).svg));
});

test('invalid inputs fail explicitly', () => {
  for (const args of [{ seed: -1 }, { seed: 100000 }, { seed: 1.1 }, { density: 0 },
    { density: 101 }, { variation: NaN }, { variation: 105 }, { seed: '2' }]) {
    assert.throws(() => generate(args), RangeError);
  }
});
