import type { Candidate } from './stack-scan';
import type { PixelImage } from './types';

const rays = Array.from({ length: 24 }, (_, i) => [Math.cos(i * Math.PI / 12), Math.sin(i * Math.PI / 12)] as const);

// Unlike a point of the same color, a checker has a broad face that
// ends abruptly on both sides. Look for the rim even on touching stacks.
function score(image: PixelImage, disk: Candidate) {
  const { x, y, rx, ry, color } = disk;
  const delta = (u: number, v: number) => {
    if (u < 0 || u >= image.width || v < 0 || v >= image.height)
      return -1;
    const k = (u + image.width * v) * 4;
    return Math.max(Math.abs(image.data[k]! - color[0]!), Math.abs(image.data[k + 1]! - color[1]!), Math.abs(image.data[k + 2]! - color[2]!));
  };
  if (delta(x, y) > 55)
    return 0;
  // A triangle matching the face color continues toward the center.
  const edge = y + Math.round((y < image.height / 2 ? 1 : -1) * ry * 1.32);
  if (Math.abs(y - image.height / 2) > ry && [-5, 0, 5].filter(dx => delta(x + dx, edge) > 60).length < 2)
    return 0;
  let face = 0;
  let edges = 0;
  let available = 0;
  for (const [dx, dy] of rays) {
    const at = (r: number) => delta(Math.round(x + rx * dx * r), Math.round(y + ry * dy * r));
    const inner = at(0.65);
    if (inner < 0)
      continue;
    available++;
    if (inner > 58)
      continue;
    face++;
    if (Math.max(at(0.93), at(1.06), at(1.2)) > inner + 44)
      edges++;
  }
  if (face < 19 || face < available - 3 || edges < 14 || edges < available * 0.68)
    return 0;
  return face + edges;
}

function search(image: PixelImage, seed: Candidate, bar: boolean) {
  let best: Candidate | undefined;
  let value = 0;
  const { x, y, ry } = seed;
  const range = bar ? 0.5 * ry : 0.74 * ry;
  for (let v = Math.round(y - range); v <= y + range; v += 2) {
    for (let u = Math.round(x - 16); u <= x + 16; u += 2) {
      const candidate = { ...seed, x: u, y: v };
      const match = score(image, candidate);
      const rank = match - Math.abs(u - x) * 0.13 - Math.abs(v - y) * 0.09;
      if (rank > value) {
        best = { ...candidate, support: match / 48 };
        value = rank;
      }
    }
  }
  return best;
}

export function checkRails(image: PixelImage, barRatio: number, disks: Candidate[]) {
  const cell = image.width * (1 - barRatio) / 12;
  const rx = cell * 0.46;
  const ry = image.height / 26;
  const colors = [...new Set(disks.map(p => p.color))];
  if (colors.length !== 2 || colors.some(c => disks.filter(p => p.color === c).length < 4))
    return disks;
  const result = [...disks];
  for (const color of colors) {
    const additions: Candidate[] = [];
    const count = disks.filter(p => p.color === color).length;
    if (count >= 15)
      continue;
    for (let column = 0; column < 12; column++) {
      const x = cell * (column + 0.5) + (column >= 6 ? barRatio * image.width : 0);
      for (const side of [1, -1]) {
        const stack = disks.filter(p => p.column === column && (p.y < 250) === (side === 1));
        if (stack.some(p => p.color !== color))
          continue;
        // A sixth disk can cross the center line, beyond the model strip.
        // Continue the measured pitch and require a full rim in that slot.
        if (stack.length === 5) {
          const first = stack[0]!;
          const last = stack[4]!;
          const pitch = (last.y - first.y) / 4;
          const disk = search(image, { ...last, y: last.y + pitch, ry: Math.abs(pitch) / 2 }, false);
          if (disk && disk.support >= 0.84 && Math.abs(disk.y - last.y) > ry * 1.6)
            additions.push({ ...disk, y: side === 1 ? Math.min(249, disk.y) : Math.max(251, disk.y) });
          continue;
        }
        const start = side === 1 ? ry : image.height - ry;
        let y = start;
        for (let i = 0; i < 5; i++) {
          const disk = search(image, { x, y, rx, ry, column, color, support: 0 }, false);
          if (!disk)
            break;
          if (i >= stack.length && stack.every(p => Math.abs(p.y - disk.y) > ry * 1.5))
            additions.push(disk);
          y = disk.y + side * ry * 2;
        }
      }
    }
    for (let y = ry * 3; y < image.height - ry * 2; y += ry) {
      const disk = search(image, { x: image.width / 2, y, rx, ry, column: 12, color, support: 0 }, true);
      if (disk && disk.support >= 0.9 && [...disks, ...additions].every(p => Math.hypot(p.x - disk.x, p.y - disk.y) > ry * 1.6))
        additions.push(disk);
    }
    if (count + additions.length <= 15)
      result.push(...additions);
  }
  return result;
}
