import type { BoardCalibration, BoardObservation, PixelImage } from './types';
import { boardProjection, rectifyBoard } from './geometry';
import { pointPeaks } from './point-model';

// In warm, overexposed broadcasts, the two sides can be equally bright.
// Fit the two sets of six triangles before looking at individual faces.
function bands(image: PixelImage) {
  const { width, height, data } = image;
  const unit = Math.min(height, width * 0.6);
  const hist = new Int32Array(width);
  for (let k = 0; k < width * height; k++) {
    const r = data[k * 4]!;
    const g = data[k * 4 + 1]!;
    const b = data[k * 4 + 2]!;
    if (r > 213 && g > 123 && r - g > 9 && r - b > 10)
      hist[k % width]!++;
  }
  const runs: [number, number][] = [];
  let start = 0;
  let end = -1;
  for (let x = 0; x < width; x++) {
    if (hist[x]! <= 0.115 * unit)
      continue;
    if (x - end > unit * 0.052 || end < 0) {
      if (end >= 0)
        runs.push([start, end]);
      start = x;
    }
    end = x;
  }
  runs.push([start, end]);
  const spans = runs.filter(([a, b]) => b - a >= 0.47 * unit && b - a <= 1.13 * unit);
  return { hist, unit, spans: spans.sort(([a, b], [c, d]) => (d - c) - (b - a)) };
}

function field(image: PixelImage): BoardCalibration | undefined {
  const { hist, unit, spans } = bands(image);
  const { width, height, data } = image;
  for (const [left, right] of spans) {
    const length = right - left;
    let best = 1.2 * unit;
    let center = 0;
    let pitch = 0;
    for (let p = length / 13.3; p < length / 11.6; p += 0.15) {
      for (let mid = (left + right - p) / 2; mid < (left + right + p) / 2; mid += 0.5) {
        if (mid < 6.34 * p || mid + 6.34 * p >= width - 1)
          continue;
        let score = 0;
        for (let j = 0; j < 6; j++) {
          for (const dir of [-1, 1]) {
            const x = mid + (j + 0.84) * p * dir;
            score += hist[Math.round(x)]! - 0.5 * (hist[Math.round(x + 0.48 * p)]! + hist[Math.round(x - 0.48 * p)]!);
          }
        }
        if (score > best) {
          best = score;
          center = mid;
          pitch = p;
        }
      }
    }
    const l = center - 6.34 * pitch;
    const r = center + 6.34 * pitch;
    if (pitch < 10 || l < 0 || r >= width - 1)
      continue;
    let top = height;
    let bottom = 0;
    let run = 0;
    for (let y = 0; y < height; y++) {
      let count = 0;
      for (let x = Math.round(l); x < r; x++) {
        const i = 4 * (y * width + x);
        if (data[i]! > 220 && data[i + 1]! > 148 && data[i + 2]! > 112)
          count++;
      }
      run = count > (r - l) * 0.59 ? run + 1 : 0;
      if (run > pitch * 0.55) {
        top = Math.min(top, y - run + 1);
        bottom = y;
      }
    }
    if (bottom - top >= 9 * pitch && bottom - top <= 13 * pitch) {
      return { corners: [{ x: l, y: top }, { x: r, y: top }, { x: r, y: bottom }, { x: l, y: bottom }], barRatio: 0.68 / 12.68, broadcast: true };
    }
  }
}

type Peak = ReturnType<typeof pointPeaks>[number][number];

function stackAt(variants: Peak[][]) {
  const strength = (peaks: Peak[]) => peaks.reduce((s, p) => s + (p.depth < 42 && p.depth > 10 ? p.score : 0), 0);
  const peaks = variants.sort((a, b) => strength(b) - strength(a))[0]!;
  const stack: Peak[] = [];
  for (const p of peaks) {
    const last = stack.at(-1);
    if (p.score < (last ? 0.36 : 0.26) || p.depth < 9 || p.depth > (last ? last.depth + 59 : 52))
      continue;
    // A single low-confidence response at the rail is often a triangle.
    if (!last && p.score < 0.36 && !variants.some(v => v !== peaks && v.some(other => Math.abs(other.depth - p.depth) < 8)))
      continue;
    if (!last || p.depth - last.depth >= 27)
      stack.push(p);
  }
  return stack;
}

// A die beside a point can trigger a checker peak on the flat triangle.
// Look for the inner rim across the middle of the lane. The median
// suppresses reflections and isolated dice pips at its edges.
function hasRim(frame: PixelImage, p: Peak, x: number) {
  // A lone peak far from the rail needs a stronger edge.
  const threshold = p.depth > 38 && p.depth <= 52 ? 15 : 5;
  const rows: number[] = [];
  for (let step = 0; step <= 13; step++) {
    const y = Math.round(p.y + (p.y < 250 ? 1 : -1) * (8 + step * 2));
    const samples: number[] = [];
    for (let dx = -8; dx <= 8; dx += 2)
      samples.push(frame.data[4 * (y * frame.width + Math.round(x) + dx) + 1]!);
    const median = samples.sort((a, b) => a - b)[4]!;
    if (step >= 3 && Math.abs(median - rows[step - 3]!) >= threshold)
      return true;
    rows.push(median);
  }
  return false;
}

// Use green minus blue to separate yellow and pink when red is clipped.
function hue(color: number[]) {
  return color[1]! - color[2]!;
}

function barDisks(frame: PixelImage) {
  const disks: { y: number; color: number[] }[] = [];
  let start = -1;
  let last = -1;
  for (let y = 128; y < 380; y++) {
    const k = (y * frame.width + 300) * 4;
    const [r, g, b] = [frame.data[k]!, frame.data[k + 1]!, frame.data[k + 2]!];
    if (r > 235 && g > 160 && b > 120) {
      if (start < 0)
        start = y;
      last = y;
    }
    if (start < 0 || y - last < 8)
      continue;
    const length = last - start + 1;
    const n = Math.round(length / 45);
    if (n > 0 && Math.abs(length - n * 45) < 12) {
      for (let j = 0; j < n; j++) {
        const center = Math.round(start + (j + 0.5) * length / n);
        const i = (center * frame.width + 300) * 4;
        disks.push({ y: center, color: Array.from(frame.data.slice(i, i + 3)) });
      }
    }
    start = -1;
  }
  return disks;
}

export function warmBoard(image: PixelImage) {
  if (image.width < 300 || image.height < 160)
    return;
  const calibration = field(image);
  if (!calibration)
    return;
  // The bright band can end inside a checker. Retry with a small margin
  // to expose the rim. Only retain a possible bearoff if two fits agree.
  const [tl, tr, br, bl] = calibration.corners;
  let partial: ReturnType<typeof readField>;
  for (const fraction of [0, 0.2, 0.12]) {
    if (fraction === 0.12 && !partial)
      break;
    const margin = (tr.x - tl.x) / 12.68 * fraction;
    if (tl.y < margin || bl.y + margin >= image.height)
      continue;
    const read = readField(image, {
      ...calibration,
      corners: [{ ...tl, y: tl.y - margin }, { ...tr, y: tr.y - margin }, { ...br, y: br.y + margin }, { ...bl, y: bl.y + margin }],
    });
    if (!read)
      continue;
    if (read.observation.checkers.length === 30)
      return read;
    const previous = partial?.observation;
    const { bar, points } = read.observation;
    if (previous && previous.bar.white === bar.white && previous.bar.black === bar.black
      && points.every((p, i) => p.player === previous.points[i]!.player && p.count === previous.points[i]!.count)) {
      return read;
    }
    partial = read;
  }
}

function readField(image: PixelImage, calibration: BoardCalibration) {
  const frame = rectifyBoard(image, calibration.corners);
  const project = boardProjection(calibration.corners);
  const variants = [0, -6, 6].map(dx => pointPeaks(frame, calibration.barRatio, dx));
  const points: BoardObservation['points'] = Array.from({ length: 25 }, () => ({ player: null, count: 0 }));
  const bar = { white: 0, black: 0 };
  const checkers: BoardObservation['checkers'] = [];
  const counts = { ...bar };
  const radius = (calibration.corners[1].x - calibration.corners[0].x) / 26;
  for (let i = 0; i < 24; i++) {
    const faces = stackAt(variants.map(peaks => peaks[i]!));
    const column = i % 12;
    const cell = frame.width * (1 - calibration.barRatio) / 12;
    const x = (column + 0.5) * cell + (column >= 6 ? calibration.barRatio * frame.width : 0);
    while (faces.length && !hasRim(frame, faces.at(-1)!, x))
      faces.pop();
    if (!faces.length)
      continue;
    if (faces.some(p => p.color[0]! < 218 || p.color[1]! < 130))
      return;
    const diffs = faces.map(p => hue(p.color)).sort((a, b) => a - b);
    const player = diffs[Math.floor(diffs.length / 2)]! > 26 ? 'white' : 'black';
    const point = i < 12 ? i + 13 : 24 - i;
    points[point] = { player, count: faces.length };
    counts[player] += faces.length;
    for (const p of faces)
      checkers.push({ point, player, center: project(p.x / 599, p.y / 499), radiusX: radius, radiusY: radius, support: p.score });
  }
  for (const disk of barDisks(frame)) {
    const player = hue(disk.color) > 26 ? 'white' : 'black';
    bar[player]++;
    counts[player]++;
    checkers.push({ point: `${player}-bar`, player, center: project(0.5, disk.y / 499), radiusX: radius, radiusY: radius, support: 0.8 });
  }
  if (counts.white > 15 || counts.black > 15 || Math.max(counts.white, counts.black) !== 15)
    return;
  if (checkers.length !== 30) {
    // One side can bear off only from its home quadrant. Keep review
    // mandatory even when all the visible faces are there.
    const player = counts.white < 15 ? 'white' : 'black';
    if (bar[player] || !counts[player] || points.some((p, i) => p.player === player && (player === 'white' ? i > 6 : i < 19)))
      return;
  }
  const observation: BoardObservation = { points, bar, checkers, conflicts: [], reviewRequired: true };
  return { calibration, observation };
}
