import { generate } from './bit.mjs';

const [seed, density, variation] = process.argv.slice(2).map(Number);
const { svg, metrics } = generate({ seed, density, variation });
console.error(JSON.stringify(metrics));
process.stdout.write(svg);
