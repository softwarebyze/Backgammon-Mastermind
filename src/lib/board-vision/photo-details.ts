import type { BoardCalibration, ImagePoint, PixelImage } from './types';
import { boardProjection } from './geometry';

type Mark = ImagePoint & { value: number };
type Region = { left: number; right: number; top: number; bottom: number };
export type Details = { dice?: [Mark, Mark]; cube?: Mark };

function lightness(image: PixelImage) {
  const gray = new Uint8Array(image.width * image.height);
  for (let i = 0; i < gray.length; i++)
    gray[i] = (image.data[4 * i]! + image.data[4 * i + 1]! * 2 + image.data[4 * i + 2]!) / 4;
  return gray;
}

// Four-connected components stay separate even on tightly spaced sixes.
function components(gray: Uint8Array, width: number, { left, right, top, bottom, bright = 207, visited }: Region & { bright?: number; visited?: Uint8Array }) {
  const seen = visited?.fill(0) ?? new Uint8Array(gray.length);
  const boxes = [];

  for (let y = top; y <= bottom; y++) {
    for (let x = left; x <= right; x++) {
      const start = y * width + x;
      if (seen[start])
        continue;
      const dark = gray[start]! < 95;
      if (!dark && gray[start]! < bright)
        continue;
      const pending = [start];
      seen[start] = 1;
      let minX = x;
      let maxX = x;
      let minY = y;
      let maxY = y;
      let count = 0;
      while (pending.length) {
        const i = pending.pop()!;
        count++;
        const u = i % width;
        const v = Math.floor(i / width);
        minX = Math.min(minX, u);
        maxX = Math.max(maxX, u);
        minY = Math.min(minY, v);
        maxY = Math.max(maxY, v);
        for (const j of [i + 1, i - 1, i + width, i - width]) {
          if (seen[j] || Math.abs(j % width - u) > 1 || j % width < left || j % width > right || j < top * width || j >= (bottom + 1) * width)
            continue;
          if (dark ? gray[j]! >= 95 : gray[j]! < bright)
            continue;
          seen[j] = 1;
          pending.push(j);
        }
      }
      if (count >= 3)
        boxes.push({ x: (minX + maxX) / 2, y: (minY + maxY) / 2, w: maxX - minX + 1, h: maxY - minY + 1, dark, count });
    }
  }
  return boxes;
}

type Dot = ReturnType<typeof components>[number];
const distance = (a: ImagePoint, b: ImagePoint) => Math.hypot(a.x - b.x, a.y - b.y);

function diceFaces(dots: Dot[], { gray, width, cell }: { gray: Uint8Array; width: number; cell: number }, spacing: number) {
  const faces = [];
  for (const dot of dots) {
    const size = Math.sqrt(dot.count);
    const group = [dot];
    for (const member of group) {
      for (const p of dots) {
        if (p.dark === dot.dark && p.count > dot.count * 0.38 && p.count < dot.count * 2.6 && distance(member, p) < Math.min(cell * (spacing > 6 ? 0.46 : 0.4), size * spacing) && !group.includes(p))
          group.push(p);
      }
      if (group.length > 6)
        break;
    }
    if (group.length > 6 || group.some(p => p.y < dot.y || (p.y === dot.y && p.x < dot.x)))
      continue;
    const x = group.reduce((s, p) => s + p.x, 0) / group.length;
    const y = group.reduce((s, p) => s + p.y, 0) / group.length;
    const radius = Math.max(...group.map(p => Math.hypot(p.x - x, p.y - y)));
    if (radius > size * (spacing > 6 ? 4.3 : 3.6))
      continue;
    // Opposite pips balance around the center. A missing corner on a six
    // must not turn the roll into a five, which has a pip at the center.
    if (group.length % 2 && !group.some(p => distance(p, { x, y }) <= size * 0.58))
      continue;
    if (group.some(p => !group.some(q => Math.hypot(p.x + q.x - 2 * x, p.y + q.y - 2 * y) < size * 1.15)))
      continue;
    let contrast = 0;
    for (let k = 0; k < 16; k++) {
      const angle = k * Math.PI / 8;
      const i = Math.round(y + Math.sin(angle) * (group.length === 1 ? size * 1.65 : radius + size * 0.5)) * width + Math.round(x + Math.cos(angle) * (group.length === 1 ? size * 1.65 : radius + size * 0.5));
      if (dot.dark ? gray[i]! > 145 : gray[i]! < 115)
        contrast++;
    }
    if (contrast >= (group.length === 1 ? 15 : group.length === 2 ? 13 : 7))
      faces.push({ x, y, size, value: group.length, contrast });
  }
  return faces;
}

export function photoDetails(image: PixelImage, crop: BoardCalibration): Details {
  const { width, height } = image;
  const project = boardProjection(crop.corners);
  const cell = distance(project(0, 0.5), project(1, 0.5)) * (1 - crop.barRatio) / 12;
  if (cell < 18)
    return {};
  const gray = lightness(image);
  const bounds = (points: ImagePoint[]) => ({
    left: Math.max(0, Math.floor(Math.min(...points.map(p => p.x)))),
    right: Math.min(width - 1, Math.ceil(Math.max(...points.map(p => p.x)))),
    top: Math.max(0, Math.floor(Math.min(...points.map(p => p.y)))),
    bottom: Math.min(height - 1, Math.ceil(Math.max(...points.map(p => p.y)))),
  });
  const dice = readDice({ gray, width, cell }, project, bounds);
  const cubes: (Mark & { error: number })[] = [];
  for (const side of [0, 1]) {
    const outer = side === 0 ? -0.2 : 1.2;
    const area = bounds([project(side, 0.1), project(side, 0.9), project(outer, 0.1), project(outer, 0.9)]);
    if (area.right <= area.left || area.bottom <= area.top)
      continue;
    const digits = components(gray, width, area).filter(p => p.dark && p.count > cell * cell * 0.024 && Math.max(p.w, p.h) < cell * 0.74 && Math.max(p.w, p.h) > cell * 0.24);
    if (digits.length > 16)
      continue;
    for (const a of digits) {
      for (const b of digits) {
        if (a === b || distance(a, b) > cell * 0.53 || distance(a, b) < cell * 0.15)
          continue;
        const vertical = Math.abs(a.y - b.y) > Math.abs(a.x - b.x);
        const angle = vertical ? (b.y > a.y ? 1 : 3) : b.x > a.x ? 0 : 2;
        const match = readCubePair([a, b], angle, { gray, width });
        if (match)
          cubes.push({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, ...match });
      }
    }
  }
  // Each pair is evaluated in both directions. Require a clear winner.
  cubes.sort((a, b) => a.error - b.error);
  const [first, second] = cubes;
  const cube = first && (!second || second.error - first.error >= 5) ? first : undefined;
  return { dice, cube };
}

// Compare normalized ink to the digits on two-digit doubling cube faces.
// An ambiguous face stays unmarked. The owner must be confirmed separately.
const glyphs: Record<string, string[]> = {
  1: ['00100', '01100', '00100', '00100', '00100', '00100', '11111'],
  2: ['01110', '10001', '00001', '00010', '00100', '01000', '11111'],
  3: ['11110', '00001', '00001', '01110', '00001', '00001', '11110'],
  4: ['00010', '00110', '01010', '01010', '10010', '11111', '00010'],
  6: ['01110', '10001', '10000', '11110', '10001', '10001', '01110'],
};
function readCubePair(digits: Dot[], angle: number, source: { gray: Uint8Array; width: number }) {
  const costs = digits.map((d) => {
    const ink = Array.from({ length: 35 }, (_, i) => {
      let sum = 0;
      for (const dx of [0.25, 0.75]) {
        for (const dy of [0.25, 0.75]) {
          const u = (i % 5 + dx) / 5 - 0.5;
          const v = (Math.floor(i / 5) + dy) / 7 - 0.5;
          const x = d.x + d.w * [u, -v, -u, v][angle]!;
          const y = d.y + d.h * [v, u, -v, -u][angle]!;
          sum += source.gray[Math.round(y) * source.width + Math.round(x)]! < 115 ? 0.25 : 0;
        }
      }
      return sum;
    });
    return (digit: string) => ink.reduce((s, val, i) => s + Math.abs(val - Number(glyphs[digit]![Math.floor(i / 5)]![i % 5])), 0);
  });
  const choices = ['16', '32', '64'].map(text => ({ value: Number(text), error: costs[0]!(text[0]!) + costs[1]!(text[1]!) })).sort((a, b) => a.error - b.error);
  const best = choices[0]!;
  return best.error <= 26 && choices[1]!.error - best.error >= 5 ? best : undefined;
}

type Sample = { gray: Uint8Array; width: number; cell: number };
type Project = ReturnType<typeof boardProjection>;
type Bounds = (points: ImagePoint[]) => Region;

function readDice(source: Sample, project: Project, bounds: Bounds) {
  // Compression can erase a row of light pips. Count only readings at
  // the same location and decline competing interpretations.
  const votes: { pair: [Mark, Mark]; count: number }[] = [];
  const visited = new Uint8Array(source.gray.length);
  for (const bright of [165, 180, 190, 198, 203, 207, 211, 216, 221, 226]) {
    const pair = readPair(source, project, points => ({ ...bounds(points), bright, visited }));
    if (!pair)
      continue;
    const vote = votes.find(v => v.pair.every((a, i) => a.value === pair[i]!.value && distance(a, pair[i]!) < source.cell * 0.14));
    if (vote)
      vote.count++;
    else
      votes.push({ pair, count: 1 });
  }
  const [best, next] = votes.sort((a, b) => b.count - a.count);
  return best && best.count >= 3 && best.count >= (next?.count ?? 0) + 2 ? best.pair : undefined;
}

function readPair(source: Sample, project: Project, bounds: Bounds) {
  const { gray, width, cell } = source;
  const pairs: [Mark, Mark][] = [];
  for (const side of [0, 1]) {
    const inner = side === 0 ? 0.45 : 0.55;
    const area = bounds([project(side, 0.32), project(inner, 0.32), project(side, 0.68), project(inner, 0.68)]);
    const dots = components(gray, width, area).filter(p => Math.max(p.w, p.h) < cell * 0.17 && p.w / p.h > 0.4 && p.w / p.h < 2.5);
    if (dots.length > 80)
      continue;
    // First look for tightly grouped pips, then allow a wider diagonal for twos.
    for (const spacing of [3.3, 5.9, 8.5]) {
      const before = pairs.length;
      const faces = diceFaces(dots.filter(p => p.count >= Math.max(3, cell * cell * 0.0014)), { gray, width, cell }, spacing).filter(f => Math.abs(f.y - project((f.x - project(0, 0.5).x) / (cell * 13), 0.5).y) < cell * 1.35);

      for (const a of faces) {
        for (const b of faces) {
          if (a.x >= b.x || a.size / b.size < 0.5 || a.size / b.size > 2)
            continue;
          const d = distance(a, b);
          if (d > cell * 1.5 || d < cell * (a.value === 1 && b.value === 1 ? 0.47 : 0.4) || d < Math.max(a.size, b.size) * 3.5)
            continue;
          if (a.contrast + b.contrast >= 20)
            pairs.push([a, b]);
        }
      }
      if (pairs.length === before + 1)
        break;
      // Isolated pips on the same die can otherwise be mistaken for several ones.
      pairs.length = before;
    }
  }
  return pairs.length === 1 ? pairs[0] : undefined;
}
