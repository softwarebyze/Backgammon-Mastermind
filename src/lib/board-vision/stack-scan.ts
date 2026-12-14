import type { PixelImage } from './types';

export type Candidate = { x: number; y: number; rx: number; ry: number; support: number; color: number[]; column: number };

const rays = Array.from({ length: 24 }, (_, i) => [Math.cos(i * Math.PI / 12), Math.sin(i * Math.PI / 12)] as const);
const median = (values: number[]) => values.sort((a, b) => a - b)[Math.floor(values.length / 2)]!;

function faceScore(image: PixelImage, disk: Candidate) {
  const { x, y, color, rx, ry } = disk;
  const delta = (u: number, v: number) => {
    if (u < 0 || v < 0 || u >= image.width || v >= image.height)
      return Infinity;
    const i = (v * image.width + u) * 4;
    return Math.max(Math.abs(image.data[i]! - color[0]!), Math.abs(image.data[i + 1]! - color[1]!), Math.abs(image.data[i + 2]! - color[2]!));
  };
  if (delta(x, y) > 32)
    return 0;
  let face = 0;
  let rim = 0;
  for (const [dx, dy] of rays) {
    const at = (s: number) => delta(Math.round(x + rx * s * dx), Math.round(y + ry * s * dy));
    if (at(0.68) > 42)
      continue;
    face++;
    const outside = at(1.15);
    if (outside !== Infinity && outside > 42)
      rim++;
  }
  return face >= 19 && rim >= 7 ? rim + face : 0;
}

function followStack(image: PixelImage, seed: Candidate) {
  const stack: Candidate[] = [];
  const direction = seed.y < image.height / 2 ? 1 : -1;
  const { rx, ry } = seed;
  let y = seed.y;
  for (let n = 0; n < 6 && Math.abs(y - image.height / 2) > ry; n++) {
    let best: Candidate | undefined;
    let score = 0;
    const range = n ? ry * 0.3 : ry * 0.85;
    for (let v = Math.round(y - range); v <= y + range; v += 2) {
      for (let u = Math.round(seed.x - rx * 0.52); u <= seed.x + rx * 0.52; u += 2) {
        const candidate = { ...seed, x: u, y: v };
        const match = faceScore(image, candidate);
        const value = match - Math.abs(v - y) * 0.28 - Math.abs(u - seed.x) * 0.12;
        if (value > score) {
          score = value;
          best = { ...candidate, support: match / 48 };
        }
      }
    }
    if (!best)
      break;
    stack.push(best);
    y = best.y + direction * 2 * ry;
  }
  const end = stack.at(-1);
  if (!end)
    return stack;
  // An empty point of the same color narrows continuously. A real stack
  // has a visible boundary just beyond the last checker.
  const edge = Math.round(end.y + direction * ry * 1.38);
  const different = [-4, 0, 4].filter(dx => end.color.some((v, i) => Math.abs(v - image.data[(edge * image.width + end.x + dx) * 4 + i]!) > 50));
  return different.length >= 2 ? stack : [];
}

// Recover flat, touching pieces whose rims merge into shadows. Fit each
// face to the observed colors and dimensions, never to a desired count.
export function scanStacks(image: PixelImage, barRatio: number, disks: Candidate[]) {
  if (disks.some(c => c.column === 12))
    return;
  const seeds = disks.filter(c => c.column !== 12 && c.support >= 0.72);
  if (seeds.length < 10)
    return;
  const light = (c: Candidate) => c.color[0]! + c.color[1]! * 2 + c.color[2]!;
  const mid = (Math.min(...seeds.map(light)) + Math.max(...seeds.map(light))) / 2;
  const groups = [seeds.filter(c => light(c) < mid), seeds.filter(c => light(c) >= mid)];
  if (groups.some(g => g.length < 3))
    return;
  const colors = groups.map(g => [0, 1, 2].map(i => median(g.map(c => c.color[i]!))));
  if (Math.max(...colors[0]!.map((v, i) => Math.abs(v - colors[1]![i]!))) < 95)
    return;
  const rx = median(seeds.map(c => c.rx));
  const ry = median(seeds.map(c => c.ry));
  const cell = image.width * (1 - barRatio) / 12;
  const result: Candidate[] = [];
  const totals = [0, 0];
  for (let column = 0; column < 12; column++) {
    const x = cell * (column + 0.5) + (column >= 6 ? image.width * barRatio : 0);
    for (const y of [ry, image.height - ry]) {
      let occupied = false;
      for (const [i, color] of colors.entries()) {
        const stack = followStack(image, { x, y, rx, ry, column, color, support: 0 });
        if (!stack.length)
          continue;
        if (occupied)
          return;
        occupied = true;
        totals[i]! += stack.length;
        result.push(...stack);
      }
    }
  }
  if (totals.every(n => n === 15))
    return result;
}
