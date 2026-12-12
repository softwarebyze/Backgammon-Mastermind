import type { Candidate } from './stack-scan';
import type { PixelImage } from './types';
import { pointPeaks } from './point-model';

type Peak = ReturnType<typeof pointPeaks>[number][number];
const distance = (a: number[], b: number[]) => Math.hypot(a[0]! - b[0]!, a[1]! - b[1]!, a[2]! - b[2]!);
function palette(samples: Peak[]) {
  const median = (arr: number[]) => arr.sort((a, b) => a - b)[Math.floor(arr.length / 2)]!;
  const clustered = samples.filter(p => samples.filter(q => distance(p.color, q.color) < 60).length >= 3);
  if (clustered.length < 6)
    return;
  let a = clustered[0]!.color;
  const farthest = (color: number[]) => clustered.reduce((best, p) => distance(p.color, color) > distance(best.color, color) ? p : best).color;
  let b = farthest(a);
  a = farthest(b);
  const nearer = (color: number[]) => distance(color, a) < distance(color, b);
  for (let i = 0; i < 5; i++) {
    const groups = [clustered.filter(p => nearer(p.color)), clustered.filter(p => !nearer(p.color))];
    if (groups.some(group => group.length < 3))
      return;
    const centers = groups.map(group => [0, 1, 2].map(k => median(group.map(p => p.color[k]!))));
    a = centers[0]!;
    b = centers[1]!;
  }
  if (distance(a, b) < 45)
    return;
  return [a, b];
}

function sequence(peaks: Peak[]) {
  const result: Peak[] = [];
  for (const p of peaks) {
    const last = result[result.length - 1];
    if (p.depth < 11 || p.score < 0.28 || p.depth > (last ? last.depth + 62 : 90))
      continue;
    if (last && p.depth < last.depth + 24) {
      if (p.score > last.score)
        result[result.length - 1] = p;
      continue;
    }
    result.push(p);
  }
  return result;
}

export function scanPoints(image: PixelImage, barRatio: number, previous: Candidate[]) {
  const stacks = pointPeaks(image, barRatio).map(sequence);
  const samples = stacks.flat().filter(p => p.score > 0.65);
  if (samples.length < 10)
    return;
  const colors = palette(samples);
  if (!colors)
    return;
  const cost = (p: Peak, color: number[]) => Math.min(120, distance(p.color, color));
  const nearest = (color: number[]) => colors.reduce((a, b) => distance(color, a) < distance(color, b) ? a : b);
  const result: Candidate[] = [];
  const rx = image.width * (1 - barRatio) / 26;
  for (const [n, stack] of stacks.entries()) {
    if (!stack.length)
      continue;
    const total = (c: number[]) => stack.reduce((v, p) => v + cost(p, c), 0);
    const color = colors.reduce((a, b) => total(a) < total(b) ? a : b);
    // Repeated triangles can produce peaks too. Require a matching face.
    if (!stack.some(p => distance(p.color, color) < 95))
      continue;
    if (stack.length === 1 && (distance(stack[0]!.color, color) > 85 || stack[0]!.depth > 60 || stack[0]!.score < 0.38))
      continue;
    for (const p of stack) {
      result.push({ x: p.x, y: p.y, rx, ry: 19, color, support: p.score, column: n % 12 });
    }
  }
  for (const disk of previous) {
    // Hinges and cube faces near the rail can resemble a bar checker.
    const nearRail = Math.min(disk.y, image.height - disk.y) < 60;
    if (disk.column === 12 && disk.support >= (nearRail ? 0.9 : 0.76) && distance(nearest(disk.color), disk.color) < 100)
      result.push({ ...disk, color: nearest(disk.color) });
  }
  return result.length >= 10 ? result : undefined;
}
