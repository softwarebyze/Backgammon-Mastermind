import type { Candidate } from './stack-scan';
import type { PixelImage } from './types';
import { pointPeaks } from './point-model';
import { checkRails } from './rail-check';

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

function sequence(peaks: Peak[], broadcast: boolean) {
  const result: Peak[] = [];
  for (const p of peaks) {
    const last = result[result.length - 1];
    if (p.depth < (broadcast && p.score >= 0.8 ? 7 : 11) || p.score < 0.28 || p.depth > (last ? last.depth + 62 : 90))
      continue;
    if (last && p.depth < last.depth + 24) {
      if (p.score > last.score)
        result[result.length - 1] = p;
      continue;
    }
    // Small dice at a stack tip can register as a fourth checker. Require
    // both the spacing and the face color to disagree before rejecting it.
    const prior = result.at(-2);
    if (broadcast && prior && last && p.score < 0.8
      && p.depth - last.depth < (last.depth - prior.depth) * 0.88
      && distance(last.color, p.color) > 45 && distance(last.color, prior.color) < 28) {
      continue;
    }
    result.push(p);
  }
  return result;
}

// Off-center strips can avoid a reflection. A candidate must start at
// the rail and follow the checker spacing, even in the lifted shadows.
function recoverStrips(image: PixelImage, barRatio: number, centered: Peak[][]) {
  const stacks = centered.map(peaks => sequence(peaks, true));
  const lifted = { ...image, data: image.data.map(v => Math.sqrt(255 * v)) };
  const quality = (stack: Peak[]) => {
    if (!stack.length || stack[0]!.depth > 42)
      return 0;
    let score = 0;
    for (const [i, p] of stack.entries()) {
      if (i && Math.abs(p.depth - stack[i - 1]!.depth - 42) > 13)
        return 0;
      score += p.score;
    }
    return score;
  };
  for (const offset of [0, -8, 8, -12, 12, -15, 15]) {
    const strips = pointPeaks(offset === 0 ? lifted : image, barRatio, offset);
    for (const [i, peaks] of strips.entries()) {
      const stack = sequence(peaks, true);
      if (offset && stack.length < 4 && !centered[i]!.some(p => stack.some(q => Math.abs(q.depth - p.depth) < 14)) && !stacks[i]!.length)
        continue;
      if (stack.length >= 2 && quality(stack) > quality(stacks[i]!) + 0.15) {
        stacks[i] = offset ? stack : stack.map(p => ({ ...p, color: [0, 1, 2].map(k => image.data[(Math.round(p.y) * image.width + Math.round(p.x)) * 4 + k]!) }));
      }
    }
  }
  return distinctStacks(stacks, image.width * (1 - barRatio) / 12);
}

// Opposing offsets can put adjacent strips on the same stack. Only drop
// a stack if every face overlaps a stronger match on its neighbor.
export function distinctStacks(stacks: Peak[][], pitch: number) {
  return stacks.map((stack, i) => {
    const duplicate = (neighbor: Peak[]) => neighbor.length >= stack.length
      && distance(stack[0]!.color, neighbor[0]!.color) < 95
      && stack.every(p => neighbor.some(q =>
        Math.abs(p.x - q.x) < pitch * 0.7 && Math.abs(p.y - q.y) < 21 && q.score > p.score));
    if (stack.length >= 2 && ((i % 12 > 0 && duplicate(stacks[i - 1]!))
      || (i % 12 < 11 && duplicate(stacks[i + 1] ?? [])))) {
      return [];
    }
    return stack;
  });
}

export function scanPoints(image: PixelImage, { barRatio, broadcast = false, hingeGrid }: { barRatio: number; broadcast?: boolean; hingeGrid?: boolean }, previous: Candidate[]) {
  const centered = pointPeaks(image, barRatio);
  const stacks = hingeGrid ? recoverStrips(image, barRatio, centered) : centered.map(peaks => sequence(peaks, broadcast));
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
    if (stack.length === 1 && (distance(stack[0]!.color, color) > 85 || stack[0]!.depth > 60 || stack[0]!.score < (hingeGrid ? 0.5 : 0.38)))
      continue;
    for (const p of stack) {
      result.push({ x: p.x, y: p.y, rx, ry: 19, color, support: p.score, column: n % 12 });
    }
  }
  for (const disk of previous) {
    // Hinges and cube faces near the rail can resemble a bar checker.
    const nearRail = Math.min(disk.y, image.height - disk.y) < 60;
    if (disk.column !== 12)
      continue;
    const color = nearest(disk.color);
    const minimum = nearRail ? (broadcast ? 0.95 : 0.9) : 0.76;
    if (disk.support >= minimum && distance(color, disk.color) < (broadcast && nearRail ? 40 : 100))
      result.push({ ...disk, color });
  }
  if (result.length < 10)
    return;
  return broadcast ? checkRails(image, barRatio, result) : result;
}
