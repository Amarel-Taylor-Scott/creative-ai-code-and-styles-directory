// The checked-in JS distribution works directly in Node and ES module bundles.
import Noise, { FractalType, NoiseType } from '../JavaScript/dist/FastNoiseLite.js';

const W = 960, H = 640, STEP = 4;
const NX = W / STEP + 5, NY = H / STEP + 5;
const round = n => Math.round(n * 10) / 10;

function terrain(seed, roughness) {
  const f = new Noise(seed), warp = new Noise(seed + 773);
  f.SetNoiseType(NoiseType.OpenSimplex2S);
  f.SetFrequency(0.00135 + roughness * 0.0009);
  f.SetFractalType(FractalType.FBm);
  f.SetFractalOctaves(4);
  f.SetFractalGain(0.24 + roughness * 0.19);
  warp.SetDomainWarpAmp(30 + roughness * 73);
  warp.SetFrequency(0.0028);
  // A submerged halo a full cell outside the frame makes every isoline
  // close off canvas, including when a mountain crosses a map boundary.
  const h = new Float64Array(NX * NY).fill(-1);
  let lo = Infinity, hi = -Infinity;
  for (let y = 1; y < NY - 1; y++) {
    for (let x = 1; x < NX - 1; x++) {
      const p = { x: (x - 2) * STEP, y: (y - 2) * STEP };
      warp.DomainWarp(p);
      const value = f.GetNoise(p.x, p.y);
      h[x + NX * y] = value;
      lo = Math.min(lo, value);
      hi = Math.max(hi, value);
    }
  }
  for (let i = 0; i < h.length; i++) h[i] = (h[i] - lo) / (hi - lo);
  return h;
}

function contours(h, level, sample) {
  // Edge IDs are twice the grid index of the top/left endpoint,
  // plus 1 for vertical edges. Neighbors therefore share exact IDs.
  const edges = new Map();
  function join(a, b) {
    if (!edges.has(a)) edges.set(a, []);
    if (!edges.has(b)) edges.set(b, []);
    edges.get(a).push(b);
    edges.get(b).push(a);
  }
  for (let y = 0; y < NY - 1; y++) {
    for (let k = y * NX; k < (y + 1) * NX - 1; k++) {
      const a = h[k] - level, b = h[k + 1] - level;
      const c = h[k + NX + 1] - level, d = h[k + NX] - level;
      const mask = (a >= 0) + 2 * (b >= 0) + 4 * (c >= 0) + 8 * (d >= 0);
      const top = 2 * k, right = top + 3, bottom = top + 2 * NX, left = top + 1;
      switch (mask) {
        case 1: case 14: join(top, left); break;
        case 2: case 13: join(top, right); break;
        case 3: case 12: join(left, right); break;
        case 4: case 11: join(right, bottom); break;
        case 6: case 9: join(top, bottom); break;
        case 7: case 8: join(left, bottom); break;
        // Bilinear asymptotic decider at saddle cells.
        case 5: case 10:
          if (a * c > b * d) { join(top, right); join(bottom, left); }
          else { join(top, left); join(bottom, right); }
      }
    }
  }
  const paths = [];
  for (const start of edges.keys()) {
    let id = start, prev = -1;
    const points = [];
    do {
      const k = id >> 1, vertical = id & 1;
      const t = (level - h[k]) / (h[k + (vertical ? NX : 1)] - h[k]);
      const x = round((k % NX - 2 + (vertical ? 0 : t)) * STEP);
      const y = round((Math.floor(k / NX) - 2 + (vertical ? t : 0)) * STEP);
      points.push(x + ',' + y);
      sample(x, y);
      const [a, b] = edges.get(id);
      edges.delete(id);
      [prev, id] = [id, prev === a ? b : a];
    } while (id !== start);
    paths.push('M' + points.join(' ') + 'Z');
  }
  return paths;
}

// One point per tile, snapped to its nearest isoline vertex when possible.
// Keep points away from tile boundaries so adjacent samples stay separated.
function sampler(n) {
  const step = 320 / n, cols = n * 3, rows = n * 2;
  const centers = Array.from({length: rows * cols}, (_, i) =>
    [(i % cols + 0.5) * step, (Math.floor(i / cols) + 0.5) * step]);
  const fields = centers.map(([x, y]) => [round(x), round(y)]);
  const best = new Float64Array(fields.length).fill((step * 0.4) ** 2);
  function sample(x, y) {
    if (x < 0 || x >= W || y < 0 || y >= H) return;
    const i = Math.floor(x / step) + cols * Math.floor(y / step);
    const [cx, cy] = centers[i];
    const d = (x - cx) ** 2 + (y - cy) ** 2;
    if (d < best[i]) { fields[i] = [x, y]; best[i] = d; }
  }
  return { fields, sample };
}

function stations(h) {
  const peaks = [];
  for (let y = 10; y < NY - 10; y++) {
    for (let x = 10; x < NX - 10; x++) {
      const k = x + y * NX;
      if (h[k] > 0.66 && [-1,1,-NX,NX,-NX-1,-NX+1,NX-1,NX+1].every(d => h[k] > h[k+d]))
        peaks.push({x: (x - 2) * STEP, y: (y - 2) * STEP, h: h[k]});
    }
  }
  const chosen = [];
  for (const p of peaks.sort((a, b) => b.h - a.h)) {
    if (chosen.every(q => (p.x - q.x) ** 2 + (p.y - q.y) ** 2 > 145 ** 2)) chosen.push(p);
    if (chosen.length === 8) break;
  }
  return chosen;
}

const colors = ['#f5f2ea','#eeeede','#e0e6cf','#c9d9ba','#acc6a5','#84aa8e',
  '#63927c','#427663','#275b4e','#194638','#cd6442','#a6432e'];

export function generate({seed = 17, density = 52, variation = 55} = {}) {
  for (const [name, value, min, max] of [
    ['seed', seed, 0, 99999], ['density', density, 1, 100], ['variation', variation, 1, 100]
  ]) {
    if (!Number.isInteger(value) || value < min || value > max)
      throw new RangeError(name + ' must be an integer in [' + min + ', ' + max + ']');
  }
  const h = terrain(seed, variation / 100);
  const { fields, sample } = sampler(3 + Math.round((density - 1) * 6 / 99));
  const levels = 12 + Math.round((density - 1) * 24 / 99);
  const layers = [];
  let rings = 0;
  for (let i = 1; i <= levels; i++) {
    const t = i / (levels + 1);
    const paths = contours(h, t, sample);
    rings += paths.length;
    const fill = colors[Math.floor(t * colors.length)];
    const stroke = t > 0.61 ? '#f5f2ea' : '#235544';
    const major = i % 4 === 0;
    layers.push(`<path fill="${fill}" stroke="${stroke}" stroke-opacity="${major ? 0.75 : 0.42}" stroke-width="${major ? 1.25 : 0.7}" d="${paths.join('')}"/>`);
  }
  const peaks = stations(h);
  const markers = peaks.map(({x, y}) => `<g transform="translate(${x} ${y})"><circle r="9" fill="#f5f2ea"/><path d="M0 -6 5.5 4.5H-5.5Z" fill="#b4472d"/><circle r="1.35" fill="#f5f2ea"/></g>`);
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="960" height="640" viewBox="0 0 960 640">
<title>Relief study · seed ${seed}</title>
<rect width="960" height="640" fill="#f5f2ea"/>
<g fill-rule="evenodd" stroke-linejoin="round">${layers.join('\n')}</g>
${markers.join('\n')}
</svg>`;
  return {svg, metrics: {levels, contours: rings, peaks: peaks.length, samples: fields.length}, fields};
}
