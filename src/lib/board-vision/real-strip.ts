import type { BoardCorners, PixelImage } from './types';
import { stripCountLogits, stripOffset, wideStripCountLogits } from './real-strip-model';

const CANVAS_WIDTH = 600;
const CANVAS_HEIGHT = 500;
const BAR_RATIO = 0.08;
const STRIP_HEIGHT = 80;
const STRIP_WIDTH = 16;
const WIDE_HEIGHT = 96;
const WIDE_WIDTH = 24;
const WIDE_LEFT = 4;
const TTA_DY = [0, 2];
const MARGIN_THRESHOLD = 0.5;
const NEG_OFFSET_CUTOFF = -1.5;
const NEG_OFFSET_DX = -2;
const POS_OFFSET_RANGE = [1, 2];
const POS_OFFSET_DX = 1;
const EDGE_SHRINK_MIN_COUNT = 6;
const EDGE_SHRINK_DX = 4;
const MAX_ON_BOARD = 30;
const SIGN_ROWS = [8, 18];
const SIGN_COLS = [4, 18];
const BAR_SCORE_MIN = 20;
const BAR_INNER_GRAD_MAX = 10;

type RectifiedRgb = { width: number; height: number; data: Float32Array };
type BarDetection = {
  cx: number;
  cy: number;
  r: number;
  score: number;
  innerGrad: number;
  rgb: [number, number, number];
  luma: number;
};
export type RealStripRead = {
  counts: number[];
  points: number[];
  bar: { positive: number; negative: number };
  borneOff: { positive: number; negative: number };
  threshold: number | null;
  offsets: number[];
  barDetection: BarDetection | null;
};

function roundHalfEven(value: number) {
  const floor = Math.floor(value);
  const fraction = value - floor;
  if (fraction < 0.5)
    return floor;
  if (fraction > 0.5)
    return floor + 1;
  return floor % 2 === 0 ? floor : floor + 1;
}

function rectifyStripRgb(image: PixelImage, corners: BoardCorners): RectifiedRgb {
  const [a, b, c, d] = corners;
  const dx = a.x - b.x + c.x - d.x;
  const dy = a.y - b.y + c.y - d.y;
  const denominator = (b.x - c.x) * (d.y - c.y) - (d.x - c.x) * (b.y - c.y);
  const g = (dx * (d.y - c.y) - (d.x - c.x) * dy) / denominator;
  const h = ((b.x - c.x) * dy - dx * (b.y - c.y)) / denominator;
  const data = new Float32Array(CANVAS_WIDTH * CANVAS_HEIGHT * 3);
  for (let y = 0; y < CANVAS_HEIGHT; y++) {
    const v = y / (CANVAS_HEIGHT - 1);
    for (let x = 0; x < CANVAS_WIDTH; x++) {
      const u = x / (CANVAS_WIDTH - 1);
      const w = g * u + h * v + 1;
      const px = ((b.x - a.x + g * b.x) * u + (d.x - a.x + h * d.x) * v + a.x) / w;
      const py = ((b.y - a.y + g * b.y) * u + (d.y - a.y + h * d.y) * v + a.y) / w;
      const sx = Math.fround(Math.min(image.width - 2, Math.max(0, px)));
      const sy = Math.fround(Math.min(image.height - 2, Math.max(0, py)));
      const ix = Math.floor(sx);
      const iy = Math.floor(sy);
      const fx = sx - ix;
      const fy = sy - iy;
      const out = (y * CANVAS_WIDTH + x) * 3;
      for (let channel = 0; channel < 3; channel++) {
        const topLeft = image.data[(iy * image.width + ix) * 4 + channel]!;
        const topRight = image.data[(iy * image.width + ix + 1) * 4 + channel]!;
        const bottomLeft = image.data[((iy + 1) * image.width + ix) * 4 + channel]!;
        const bottomRight = image.data[((iy + 1) * image.width + ix + 1) * 4 + channel]!;
        const top = topLeft * (1 - fx) + topRight * fx;
        const bottom = bottomLeft * (1 - fx) + bottomRight * fx;
        data[out + channel] = top * (1 - fy) + bottom * fy;
      }
    }
  }
  return { width: CANVAS_WIDTH, height: CANVAS_HEIGHT, data };
}

function rowTaps(nRows: number) {
  const taps = Array.from({ length: 4 }, () => new Int32Array(nRows));
  for (let row = 0; row < nRows; row++) {
    const base = Math.max(0, (row - 3.5) * CANVAS_HEIGHT / 144);
    const minus = Math.max(0, roundHalfEven(base - 1));
    const plus = Math.max(0, roundHalfEven(base + 1));
    taps[0]![row] = minus;
    taps[1]![row] = minus;
    taps[2]![row] = plus;
    taps[3]![row] = plus;
  }
  return taps;
}

function columnTaps(column: number, nCols: number) {
  const cell = CANVAS_WIDTH * (1 - BAR_RATIO) / 12;
  const center = (column + 0.5) * cell + (column >= 6 ? BAR_RATIO * CANVAS_WIDTH : 0);
  const taps = [new Int32Array(nCols), new Int32Array(nCols), new Int32Array(nCols), new Int32Array(nCols)];
  for (let col = 0; col < nCols; col++) {
    const u = center + (col - (nCols - 1) / 2) * cell / 12;
    const minus = Math.min(CANVAS_WIDTH - 1, Math.max(0, roundHalfEven(u - 1)));
    const plus = Math.min(CANVAS_WIDTH - 1, Math.max(0, roundHalfEven(u + 1)));
    taps[0]![col] = minus;
    taps[1]![col] = plus;
    taps[2]![col] = minus;
    taps[3]![col] = plus;
  }
  return taps;
}

const WIDE_ROW_TAPS = rowTaps(WIDE_HEIGHT);
const WIDE_COLUMN_TAPS = Array.from({ length: 12 }, (_, column) => columnTaps(column, WIDE_WIDTH));

function sampleWideStrips(rect: RectifiedRgb) {
  const all: Float32Array[] = [];
  for (let strip = 0; strip < 24; strip++) {
    const column = strip % 12;
    const bottom = strip >= 12;
    const taps = WIDE_COLUMN_TAPS[column]!;
    const out = new Float32Array(WIDE_HEIGHT * WIDE_WIDTH * 3);
    for (let row = 0; row < WIDE_HEIGHT; row++) {
      for (let col = 0; col < WIDE_WIDTH; col++) {
        let r = 0;
        let g = 0;
        let b = 0;
        for (let tap = 0; tap < 4; tap++) {
          const tapRow = WIDE_ROW_TAPS[tap]![row]!;
          const y = bottom ? CANVAS_HEIGHT - 1 - tapRow : tapRow;
          const x = taps[tap]![col]!;
          const index = (y * CANVAS_WIDTH + x) * 3;
          r += rect.data[index]!;
          g += rect.data[index + 1]!;
          b += rect.data[index + 2]!;
        }
        const outIndex = (row * WIDE_WIDTH + col) * 3;
        out[outIndex] = r / 4;
        out[outIndex + 1] = g / 4;
        out[outIndex + 2] = b / 4;
      }
    }
    all.push(out);
  }
  return all;
}

function stripIndexForPoint(point: number) {
  return point >= 13 ? point - 13 : 24 - point;
}

function stripSource(strip: Float32Array, location: { row: number; col: number; channel: number }, quantized: boolean) {
  const index = (location.row * WIDE_WIDTH + location.col) * 3 + location.channel;
  const value = strip[index]!;
  if (!quantized)
    return value;
  return Math.trunc(Math.min(255, Math.max(0, value)));
}

function normalizedInput(strip: Float32Array, options: { dy: number; dx: number; mode: 'rgb' | 'gray' | 'rgbg'; inputWidth: number }) {
  const { dy, dx, mode, inputWidth } = options;
  const left = WIDE_LEFT + (STRIP_WIDTH - inputWidth) / 2;
  const raw = dy === 0 && dx === 0;
  const sourceColumn = left + (raw ? 0 : dx);
  const size = STRIP_HEIGHT * inputWidth;
  const channels = mode === 'rgb' ? 3 : mode === 'gray' ? 1 : 4;
  const out = new Float32Array(channels * size);
  const mean = new Float64Array(channels);
  const squared = new Float64Array(channels);
  const luma = new Float32Array(size);
  for (let row = 0; row < STRIP_HEIGHT; row++) {
    const sourceRow = raw ? row : row + dy;
    for (let col = 0; col < inputWidth; col++) {
      const index = row * inputWidth + col;
      const r = stripSource(strip, { row: sourceRow, col: sourceColumn + col, channel: 0 }, !raw);
      const g = stripSource(strip, { row: sourceRow, col: sourceColumn + col, channel: 1 }, !raw);
      const b = stripSource(strip, { row: sourceRow, col: sourceColumn + col, channel: 2 }, !raw);
      if (mode === 'gray') {
        const value = r * 0.299 + g * 0.587 + b * 0.114;
        out[index] = value;
        mean[0]! += value;
        squared[0]! += value * value;
      }
      else {
        out[index] = r;
        out[size + index] = g;
        out[2 * size + index] = b;
        mean[0]! += r;
        mean[1]! += g;
        mean[2]! += b;
        squared[0]! += r * r;
        squared[1]! += g * g;
        squared[2]! += b * b;
        if (mode === 'rgbg') {
          const value = r * 0.299 + g * 0.587 + b * 0.114;
          luma[index] = value;
          mean[3]! += value;
          squared[3]! += value * value;
        }
      }
    }
  }
  for (let channel = 0; channel < channels; channel++) {
    const average = mean[channel]! / size;
    const std = Math.sqrt(Math.max(324, squared[channel]! / size - average * average));
    const offset = channel * size;
    for (let i = 0; i < size; i++) {
      const value = mode === 'rgbg' && channel === 3 ? luma[i]! : out[offset + i]!;
      out[offset + i] = (value - average) / std;
    }
  }
  return out;
}

function pointLogits(strips: Float32Array[], point: number, dx: number) {
  const out = new Float32Array(9);
  for (const kind of ['rgb', 'gray'] as const) {
    for (const dy of TTA_DY) {
      const logits = stripCountLogits(kind, normalizedInput(strips[point]!, { dy, dx, mode: kind, inputWidth: STRIP_WIDTH }));
      for (let k = 0; k < 9; k++) out[k]! += logits[k]!;
    }
  }
  const scale = 2 * TTA_DY.length;
  for (let k = 0; k < 9; k++) out[k] = out[k]! / scale;
  return out;
}

function ensembleLogits(strips: Float32Array[], dx: number) {
  const out = new Float32Array(24 * 9);
  for (let p = 0; p < 24; p++) out.set(pointLogits(strips, p, dx), p * 9);
  return out;
}

function occupancies(strips: Float32Array[], tta: number[]) {
  const out = new Float32Array(24 * 9);
  for (const dy of tta) {
    for (let p = 0; p < 24; p++) {
      const logits = wideStripCountLogits(normalizedInput(strips[p]!, { dy, dx: 0, mode: 'rgb', inputWidth: WIDE_WIDTH }));
      const offset = p * 9;
      for (let k = 0; k < 9; k++) out[offset + k]! += logits[k]!;
    }
  }
  for (let i = 0; i < out.length; i++) out[i] = out[i]! / tta.length;
  return out;
}

function argmax(logits: Float32Array, offset: number, length: number) {
  let best = 0;
  for (let i = 1; i < length; i++) {
    if (logits[offset + i]! > logits[offset + best]!)
      best = i;
  }
  return best;
}

function correctPoint(logits: Float32Array, offset: number, threshold: number) {
  const k = argmax(logits, offset, 9);
  if (k === 0)
    return 0;
  let lowerBest = 0;
  for (let i = 1; i < k; i++) {
    if (logits[offset + i]! > logits[offset + lowerBest]!)
      lowerBest = i;
  }
  return logits[offset + k]! - logits[offset + lowerBest]! < threshold ? lowerBest : k;
}

function correctCounts(logits: Float32Array, threshold: number) {
  const counts = new Int32Array(24);
  for (let p = 0; p < 24; p++) counts[p] = correctPoint(logits, p * 9, threshold);
  return counts;
}

function predictCounts(strips: Float32Array[]) {
  const baseLogits = ensembleLogits(strips, 0);
  const counts = correctCounts(baseLogits, MARGIN_THRESHOLD);
  const offsets = Array.from({ length: 24 }, (_, p) =>
    stripOffset(normalizedInput(strips[p]!, { dy: 0, dx: 0, mode: 'rgbg', inputWidth: WIDE_WIDTH })));
  const negative = offsets.map(offset => offset < NEG_OFFSET_CUTOFF);
  for (let p = 0; p < 24; p++) {
    if (negative[p]) {
      const candidate = correctPoint(pointLogits(strips, p, NEG_OFFSET_DX), 0, MARGIN_THRESHOLD);
      if (candidate > counts[p]!)
        counts[p] = candidate;
    }
  }
  for (let p = 0; p < 24; p++) {
    const offset = offsets[p]!;
    if (offset > POS_OFFSET_RANGE[0]! && offset < POS_OFFSET_RANGE[1]!) {
      const candidate = correctPoint(pointLogits(strips, p, POS_OFFSET_DX), 0, MARGIN_THRESHOLD);
      if (candidate > counts[p]!)
        counts[p] = candidate;
    }
  }
  for (let p = 0; p < 24; p++) {
    if (counts[p]! < EDGE_SHRINK_MIN_COUNT)
      continue;
    const left = correctPoint(pointLogits(strips, p, -EDGE_SHRINK_DX), 0, MARGIN_THRESHOLD);
    const right = correctPoint(pointLogits(strips, p, EDGE_SHRINK_DX), 0, MARGIN_THRESHOLD);
    if (left === right && left < counts[p]!)
      counts[p] = left;
  }
  const occ = occupancies(strips, TTA_DY);
  for (let p = 0; p < 24; p++) {
    if (argmax(occ, p * 9, 9) === 0)
      counts[p] = 0;
  }
  let total = 0;
  for (let p = 0; p < 24; p++) total += counts[p]!;
  while (total > MAX_ON_BOARD) {
    let bestP = -1;
    let bestGap = Infinity;
    for (let p = 0; p < 24; p++) {
      const k = counts[p]!;
      if (k <= 0 || k > 8)
        continue;
      const gap = baseLogits[p * 9 + k]! - baseLogits[p * 9 + k - 1]!;
      if (gap < bestGap) {
        bestP = p;
        bestGap = gap;
      }
    }
    if (bestP < 0)
      break;
    counts[bestP] = counts[bestP]! - 1;
    total--;
  }
  return { counts, baseLogits, offsets };
}

function pointLuma(strips: Float32Array[], occupied: number[]) {
  const values = occupied.map((p) => {
    const strip = strips[p]!;
    const channels: [number[], number[], number[]] = [[], [], []];
    for (let row = SIGN_ROWS[0]!; row < SIGN_ROWS[1]!; row++) {
      for (let col = SIGN_COLS[0]!; col < SIGN_COLS[1]!; col++) {
        const index = (row * WIDE_WIDTH + col) * 3;
        for (let c = 0; c < 3; c++) channels[c]!.push(strip[index + c]!);
      }
    }
    const median = channels.map((channel) => {
      channel.sort((a, b) => a - b);
      const middle = channel.length / 2;
      return (channel[middle - 1]! + channel[middle]!) / 2;
    });
    return 0.2126 * median[0]! + 0.7152 * median[1]! + 0.0722 * median[2]!;
  });
  return values;
}

function percentile(sorted: number[], q: number) {
  const position = (sorted.length - 1) * q / 100;
  const lower = Math.floor(position);
  const upper = Math.ceil(position);
  if (lower === upper)
    return sorted[lower]!;
  return sorted[lower]! + (sorted[upper]! - sorted[lower]!) * (position - lower);
}

function colorThreshold(strips: Float32Array[], occupied: number[]) {
  if (!occupied.length)
    return null;
  const values = pointLuma(strips, occupied).sort((a, b) => a - b);
  let low = percentile(values, 20);
  let high = percentile(values, 80);
  if (low === high)
    return null;
  for (let iteration = 0; iteration < 30; iteration++) {
    const groups = values.map(value => value > (low + high) / 2);
    if (groups.every(Boolean) || groups.every(value => !value))
      break;
    let lowSum = 0;
    let lowCount = 0;
    let highSum = 0;
    let highCount = 0;
    for (let i = 0; i < values.length; i++) {
      if (groups[i]) {
        highSum += values[i]!;
        highCount++;
      }
      else {
        lowSum += values[i]!;
        lowCount++;
      }
    }
    low = lowSum / lowCount;
    high = highSum / highCount;
  }
  if (low === high)
    return null;
  return (low + high) / 2;
}

function colorSigns(strips: Float32Array[], counts: Int32Array) {
  const signs = new Int32Array(24);
  const occupied: number[] = [];
  for (let p = 0; p < 24; p++) {
    if (counts[p]! > 0)
      occupied.push(p);
  }
  const threshold = colorThreshold(strips, occupied);
  if (threshold === null)
    return { signs, threshold };
  const values = pointLuma(strips, occupied);
  const scores = values.map(value => value - threshold);
  let totalCheckers = 0;
  for (const p of occupied) totalCheckers += counts[p]!;
  const lo = Math.max(0, totalCheckers - 15);
  const hi = Math.min(15, totalCheckers);
  if (lo > hi) {
    for (let j = 0; j < occupied.length; j++)
      signs[occupied[j]!] = values[j]! > threshold ? 1 : -1;
    return { signs, threshold };
  }
  const n = occupied.length;
  const stride = hi + 1;
  const dp = new Float64Array((n + 1) * stride).fill(-1e9);
  const take = new Uint8Array((n + 1) * stride);
  dp[0] = 0;
  for (let j = 0; j < n; j++) {
    const count = counts[occupied[j]!]!;
    const score = scores[j]!;
    for (let k = 0; k <= hi; k++) {
      const keep = dp[j * stride + k]!;
      dp[(j + 1) * stride + k] = keep;
      take[(j + 1) * stride + k] = 0;
      if (k >= count) {
        const candidate = dp[j * stride + k - count]! + score;
        if (candidate > dp[(j + 1) * stride + k]! + 1e-9) {
          dp[(j + 1) * stride + k] = candidate;
          take[(j + 1) * stride + k] = 1;
        }
      }
    }
  }
  let bestK = lo;
  for (let k = lo + 1; k <= hi; k++) {
    if (dp[n * stride + k]! > dp[n * stride + bestK]!)
      bestK = k;
  }
  const chosen = new Uint8Array(n);
  let k = bestK;
  for (let j = n; j > 0; j--) {
    if (take[j * stride + k]) {
      chosen[j - 1] = 1;
      k -= counts[occupied[j - 1]!]!;
    }
  }
  for (let j = 0; j < n; j++)
    signs[occupied[j]!] = chosen[j] ? 1 : -1;
  return { signs, threshold };
}

function barGradients(rect: RectifiedRgb) {
  const size = CANVAS_WIDTH * CANVAS_HEIGHT;
  const gray = new Float32Array(size);
  for (let i = 0; i < size; i++) {
    const offset = i * 3;
    gray[i] = (rect.data[offset]! + rect.data[offset + 1]! + rect.data[offset + 2]!) / 3;
  }
  const gx = new Float32Array(size);
  const gy = new Float32Array(size);
  for (let y = 0; y < CANVAS_HEIGHT; y++) {
    for (let x = 1; x < CANVAS_WIDTH - 1; x++) {
      const i = y * CANVAS_WIDTH + x;
      gx[i] = (gray[i + 1]! - gray[i - 1]!) / 2;
    }
  }
  for (let y = 1; y < CANVAS_HEIGHT - 1; y++) {
    for (let x = 0; x < CANVAS_WIDTH; x++) {
      const i = y * CANVAS_WIDTH + x;
      gy[i] = (gray[i + CANVAS_WIDTH]! - gray[i - CANVAS_WIDTH]!) / 2;
    }
  }
  return { gx, gy };
}

function detectBar(rect: RectifiedRgb): BarDetection | null {
  const { gx, gy } = barGradients(rect);
  const cosines = Array.from({ length: 48 }, (_, i) => Math.cos(i * 2 * Math.PI / 48));
  const sines = Array.from({ length: 48 }, (_, i) => Math.sin(i * 2 * Math.PI / 48));
  let bestScore = -1;
  let best: [number, number, number] | null = null;
  for (let radius = 17; radius <= 26; radius++) {
    for (let cy = 130; cy <= 370; cy += 2) {
      const ys = sines.map(sine => Math.min(498, Math.max(1, roundHalfEven(cy + radius * sine))));
      for (let cx = 288; cx <= 312; cx += 2) {
        const xs = cosines.map(cosine => Math.min(598, Math.max(1, roundHalfEven(cx + radius * cosine))));
        let clipped = 0;
        let total = 0;
        for (let i = 0; i < 48; i++) {
          const index = ys[i]! * CANVAS_WIDTH + xs[i]!;
          const radial = Math.abs(gx[index]! * cosines[i]! + gy[index]! * sines[i]!);
          clipped += Math.min(radial, 40);
          total += radial;
        }
        const score = clipped / 48 + 0.25 * total / 48;
        if (score > bestScore) {
          bestScore = score;
          best = [cx, cy, radius];
        }
      }
    }
  }
  if (!best || bestScore < BAR_SCORE_MIN)
    return null;
  const [cx, cy, radius] = best;
  const innerRadius = 0.55 * radius;
  const innerSquared = innerRadius * innerRadius;
  let gradientSum = 0;
  let count = 0;
  let r = 0;
  let g = 0;
  let b = 0;
  const minY = Math.max(0, Math.floor(cy - innerRadius));
  const maxY = Math.min(CANVAS_HEIGHT - 1, Math.ceil(cy + innerRadius));
  const minX = Math.max(0, Math.floor(cx - innerRadius));
  const maxX = Math.min(CANVAS_WIDTH - 1, Math.ceil(cx + innerRadius));
  for (let y = minY; y <= maxY; y++) {
    for (let x = minX; x <= maxX; x++) {
      if ((x - cx) ** 2 + (y - cy) ** 2 > innerSquared)
        continue;
      const index = y * CANVAS_WIDTH + x;
      gradientSum += Math.hypot(gx[index]!, gy[index]!);
      const pixel = index * 3;
      r += rect.data[pixel]!;
      g += rect.data[pixel + 1]!;
      b += rect.data[pixel + 2]!;
      count++;
    }
  }
  const innerGrad = gradientSum / count;
  if (innerGrad > BAR_INNER_GRAD_MAX)
    return null;
  r /= count;
  g /= count;
  b /= count;
  return { cx, cy, r: radius, score: bestScore, innerGrad, rgb: [r, g, b], luma: 0.2126 * r + 0.7152 * g + 0.0722 * b };
}

function readRectifiedRealStrip(rect: RectifiedRgb): RealStripRead {
  const strips = sampleWideStrips(rect);
  const byPoint = Array.from({ length: 24 }, (_, p) => strips[stripIndexForPoint(p + 1)]!);
  const { counts, offsets } = predictCounts(byPoint);
  const { signs, threshold } = colorSigns(byPoint, counts);
  const points = Array.from({ length: 24 }, (_, p) => counts[p]! * signs[p]!);
  const detection = detectBar(rect);
  let barPositive = 0;
  let barNegative = 0;
  if (detection && threshold !== null) {
    if (detection.luma >= threshold)
      barPositive = 1;
    else
      barNegative = 1;
  }
  let positiveOn = 0;
  let negativeOn = 0;
  for (const point of points) {
    if (point > 0)
      positiveOn += point;
    if (point < 0)
      negativeOn -= point;
  }
  barPositive = Math.min(barPositive, Math.max(0, 15 - positiveOn));
  barNegative = Math.min(barNegative, Math.max(0, 15 - negativeOn));
  const bornePositive = Math.max(0, 15 - positiveOn - barPositive);
  const borneNegative = Math.max(0, 15 - negativeOn - barNegative);
  return {
    counts: Array.from(counts),
    points,
    bar: { positive: barPositive, negative: barNegative },
    borneOff: { positive: bornePositive, negative: borneNegative },
    threshold,
    offsets,
    barDetection: detection,
  };
}

export function readRealStrip(image: PixelImage, corners: BoardCorners): RealStripRead {
  return readRectifiedRealStrip(rectifyStripRgb(image, corners));
}
