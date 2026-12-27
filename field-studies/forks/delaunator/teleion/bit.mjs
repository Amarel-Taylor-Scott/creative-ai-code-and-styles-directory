import Delaunator from '../index.js';

const W = 960;
const H = 640;
const TAU = Math.PI * 2;
const mortar = '#fff3d6';

function generator(seed) {
    // Mulberry32. Use independent streams for layout, sites and pigment.
    return () => {
        seed = (seed + 0x6d2b79f5) | 0;
        let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
        t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
        return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
}

const clamp = (v, lo, hi) => Math.max(lo, Math.min(v, hi));
const round = n => Math.round(n * 10) / 10;
const distance = (x, y, a, b) => Math.hypot(x - a, y - b);

// Each row runs from the shadowed side of a pane to its sunlit edge.
const paint = {
    sky:    ['#efbc80','#f3cb91','#ffdc9f','#ffe3b6','#ffe8c1','#ffefcd'],
    sun:    ['#df572b','#ee6a2e','#fe8535','#ff9942','#ffac4d','#ffc163'],
    peak:   ['#50776d','#688f80','#7d9d88','#94ad90','#b0bc94','#ced3a8'],
    stone:  ['#89372b','#a5442e','#b95532','#c7673d','#d67448','#e0864c'],
    ring:   ['#be522e','#d26a39','#de8050','#e98d58','#f2a15d','#ffbc73'],
    shade:  ['#4e2923','#662b25','#813323','#9e4024','#b55026','#ce602c'],
    hills:  ['#17494a','#215c56','#2c6b63','#357c71','#508d77','#67a081'],
    coast:  ['#053630','#0a453c','#165544','#286951','#377855','#548e62'],
    water:  ['#167674','#298a81','#3e9a90','#65aa97','#8ac3a6','#bbd8af'],
    field:  ['#40693a','#577e42','#769447','#94a649','#b5b857','#ddcd6f'],
    grove:  ['#062b27','#07332d','#074136','#13503c','#1e6547','#37764c']
};

/** Generate a 960 × 640 faceted landscape and up to 500 triangle centroids. */
export function generate({seed = 17, density = 52, variation = 55, fields = []} = {}) {
    for (const [key, value, min, max] of [['seed', seed, 0, 99999], ['density', density, 1, 100], ['variation', variation, 1, 100]]) {
        if (!Number.isInteger(value) || value < min || value > max) {
            throw new RangeError(`${key} must be an integer between ${min} and ${max}`);
        }
    }
    const layout = generator(seed), sample = generator(seed ^ 0x6d3f), tint = generator(seed ^ 0x4982);
    const d = clamp(density / 100, 0, 1), v = clamp(variation / 100, 0, 1);
    const sx = 215 + layout() * 530, sy = 93 + layout() * 35;
    const radius = 59 + layout() * 26;
    const phase = layout() * TAU;
    const deck = 251 + layout() * 39;
    const span = 252 + layout() * 40, opening = span * 0.388;
    const spring = deck + opening + 52;
    const arches = [W / 2 - span, W / 2, W / 2 + span];
    // Keep a band of sky between the solar disc and the mountains.
    const peak = x => Math.max(sy + radius + 16 - 0.003 * (x - sx) ** 2,
        177 + (51 + v * 30) * Math.sin(x / 166 + phase)
        + 22 * Math.cos(x / 59 - phase) + 15 * Math.sin(x / 23 + phase));
    const hills = x => 340 + 55 * Math.cos(x / 125 + phase) + 26 * Math.sin(x / 41);
    const coast = x => 421 + 46 * Math.sin(x / 98 + phase) + 21 * Math.sin(x / 47);
    const lake = x => 484 + 16 * Math.sin(x / 108 + phase);
    const lawn = x => 559 + 47 * Math.cos(x / 176 + phase) + 19 * Math.sin(x / 69);
    const grove = x => 624 + 44 * Math.sin(x / 104 + phase) + 19 * Math.cos(x / 66);
    const sites = [];
    const spacing = 65 - 39 * d;
    const near = (x, y, r) => sites.some(([a, b]) => (a - x) ** 2 + (b - y) ** 2 < r * r);
    function place(x, y, min = 5) {
        x = round(x);
        y = round(y);
        if (x < 0 || x > W || y < 0 || y > H || near(x, y, min)) return false;
        sites.push([x, y]);
        return true;
    }
    function across(f, interval, visible = () => true) {
        const n = Math.ceil(W / interval);
        for (let i = 0; i <= n; i++) {
            const x = W * i / n;
            if (visible(x, f(x))) place(x, f(x));
        }
    }

    // Landmarks are sites in the same triangulation, so the arcs and
    // landscape breaks are made of glass facets rather than overlays.
    for (const x of [0, W]) {
        for (const y of [0, H]) place(x, y);
        const n = Math.ceil(H / spacing);
        for (let i = 1; i < n; i++) place(x, H * i / n);
    }
    for (const y of [0, H, deck, deck + 19]) across(() => y, spacing * 1.2);
    const steps = 14 + Math.round(12 * d);
    for (let i = 0; i < steps; i++) {
        const a = i * TAU / steps;
        place(sx + radius * Math.cos(a), sy + radius * Math.sin(a));
    }
    place(sx, sy);
    for (const x of arches) {
        const n = 8 + Math.round(d * 8);
        for (let i = 0; i <= n; i++) {
            const a = i * Math.PI / n;
            for (const r of [opening, opening + 21]) place(x + r * Math.cos(a), spring - r * Math.sin(a));
        }
        for (const side of [-1, 1]) {
            const rim = x + side * opening;
            const count = Math.ceil((lawn(rim) - spring) / spacing);
            for (let i = 1; i <= count; i++) {
                const y = spring + i * (lawn(rim) - spring) / count;
                place(rim, y);
                place(rim + side * 21, y);
            }
        }
    }
    const archDist = (x, y) => Math.hypot(Math.min(...arches.map(c => Math.abs(x - c))), Math.min(0, y - spring));
    const through = (x, y) => archDist(x, y) < opening - 11;
    across(peak, spacing, (x,y) => y < deck - 12 && distance(x, y, sx, sy) > radius + 8);
    for (const f of [hills, coast, lake]) across(f, spacing, through);
    for (const f of [lawn, grove]) across(f, spacing);

    // Preserve incoming terrain coordinates before filling visual voids.
    let imported = 0;
    const source = Array.isArray(fields) ? fields : [];
    const accepts = (x, y) => {
        const a = archDist(x, y);
        if (y > deck - 7 && y < deck + 27) return false;
        if (y > deck && y < lawn(x) && a > opening - 9 && a < opening + 30) return false;
        return Math.abs(distance(x, y, sx, sy) - radius) > 8;
    };
    for (const xy of source) {
        if (!Array.isArray(xy) || !xy.slice(0, 2).every(Number.isFinite) || xy.length < 2) continue;
        const [x, y] = xy;
        if (accepts(x, y) && place(x, y, 7 + 10 * (1 - d))) imported++;
    }
    const budget = Math.round(70 + 500 * d * d);
    for (let i = 0; i < budget; i++) {
        const x = sample() * W, y = sample() * H;
        if (accepts(x, y)) place(x, y, spacing * 0.55);
    }

    function pigment(x, y) {
        const shade = (ramp, level) => {
            const choice = Math.round(level + (tint() - 0.5) * (1.7 + 4.2 * v));
            return paint[ramp][clamp(choice, 0, 5)];
        };
        if (y >= lawn(x)) {
            if (y > grove(x)) return shade('grove', 2.1 + Math.sin(x / 87));
            return shade('field', 2.9 + Math.cos(x / 95 + phase));
        }
        const a = archDist(x, y);
        if (y >= deck && a >= opening) {
            if (y < deck + 19) return shade('ring', 3.4);
            if (a < opening + 21) return shade('ring', y > spring ? 1.6 : 3.4);
            if (y > spring) return shade('shade', 2.8);
            return shade('stone', 3.8 - (y - deck) / 55);
        }
        if (y > lake(x)) return shade('water', 2 + Math.cos(x / 83));
        if (y > coast(x)) return shade('coast', 2.8 + Math.cos(x / 80 + phase));
        if (y > hills(x)) return shade('hills', 2.5 + Math.sin(x / 53 + phase));
        const r = distance(x, y, sx, sy);
        if (r < radius) return shade('sun', 2.5 + (sy - y) / radius);
        if (y > peak(x)) return shade('peak', 2.3 + Math.sin(x / 90 + phase));
        return shade('sky', 3.1 + Math.cos(12 * Math.atan2(y - sy, x - sx) + phase) + (y - sy) / 130);
    }

    const {triangles} = Delaunator.from(sites);
    const centers = [];
    const parts = [
        `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">`,
        '<title>Sun over the aqueduct</title>',
        `<rect width="${W}" height="${H}" fill="${mortar}"/>`,
        `<g stroke="${mortar}" stroke-width="${round(1.6 - d * 0.75)}" stroke-linejoin="round">`
    ];
    for (let i = 0; i < triangles.length; i += 3) {
        const a = sites[triangles[i]], b = sites[triangles[i + 1]], c = sites[triangles[i + 2]];
        const x = (a[0] + b[0] + c[0]) / 3, y = (a[1] + b[1] + c[1]) / 3;
        centers.push([x, y]);
        parts.push(`<path d="M${a}L${b}L${c}Z" fill="${pigment(x, y)}"/>`);
    }
    parts.push('</g></svg>');

    // Triangle order follows the advancing hull. Stride through that order
    // instead of truncating the list to retain sites near the borders.
    const count = Math.min(500, centers.length);
    return {
        svg: parts.join(''),
        metrics: {triangles: centers.length, sites: sites.length, imported},
        fields: Array.from({length: count}, (_, i) => centers[Math.floor(i * centers.length / count)])
    };
}
