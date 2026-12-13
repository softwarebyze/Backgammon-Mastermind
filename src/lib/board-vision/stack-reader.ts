import type { BoardCalibration, BoardObservation, PixelImage } from './types';
import weights from '../../../assets/board-vision/stacks.json';
import { rectifyBoard } from './geometry';
import { recognizeBoard } from './recognize';

// Channel-first, stride 2, one pixel zero padding, fused ReLU.
function convolution(input: Float32Array, shape: [number, number, number], layer: number) {
  const [channels, height, width] = shape;
  const kernel = weights[layer]!;
  const biases = weights[layer + 1]!;
  const output = new Float32Array(biases.length * Math.ceil(height / 2) * Math.ceil(width / 2));
  let index = 0;
  for (const [filter, bias] of biases.entries()) {
    for (let y = 0; y < height; y += 2) {
      for (let x = 0; x < width; x += 2) {
        let sum = bias;
        let k = filter * channels * 9;
        for (let c = 0; c < channels; c++) {
          for (let row = y - 1; row <= y + 1; row++) {
            for (let col = x - 1; col <= x + 1; col++, k++) {
              if (row >= 0 && row < height && col >= 0 && col < width)
                sum += kernel[k]! * input[(c * height + row) * width + col]!;
            }
          }
        }
        output[index++] = Math.max(0, sum);
      }
    }
  }
  return output;
}

function dense(input: Float32Array, layer: number) {
  const kernel = weights[layer]!;
  return Float32Array.from(weights[layer + 1]!, (bias, i) => {
    let sum = bias;
    for (let j = 0; j < input.length; j++)
      sum += input[j]! * kernel[i * input.length + j]!;
    return layer === 6 ? Math.max(0, sum) : sum;
  });
}

function predict(strip: Float32Array) {
  const mean = strip.reduce((a, b) => a + b, 0) / strip.length;
  const variance = strip.reduce((a, b) => a + (b - mean) ** 2, 0) / (strip.length - 1);
  const normalized = strip.map(v => (v - mean) / Math.max(0.07, Math.sqrt(variance)));
  const first = convolution(normalized, [1, 72, 12], 0);
  const second = convolution(first, [8, 36, 6], 2);
  const third = convolution(second, [12, 18, 3], 4);
  const scores = dense(dense(third, 6), 8);
  const best = Math.max(...scores);
  const confidence = 1 / scores.reduce((sum, v) => sum + Math.exp(v - best), 0);
  return { count: scores.indexOf(best), confidence };
}

function sample(board: PixelImage, point: number, ratio: number) {
  const column = point >= 13 ? point - 13 : 12 - point;
  const cell = board.width * (1 - ratio) / 12;
  const left = column * cell + (column >= 6 ? ratio * board.width : 0);
  const strip = new Float32Array(72 * 12);
  let face = 0;
  for (let row = 0; row < 72; row++) {
    const depth = Math.floor((row + 0.5) * board.height / 144);
    const y = point >= 13 ? depth : board.height - 1 - depth;
    for (let col = 0; col < 12; col++) {
      const x = Math.floor(left + (col + 0.5) * cell / 12);
      const i = (y * board.width + x) * 4;
      const value = (board.data[i]! + board.data[i + 1]! + board.data[i + 2]!) / 765;
      strip[row * 12 + col] = value;
      if (row >= 4 && row < 8 && col >= 4 && col < 8)
        face += value / 16;
    }
  }
  return { ...predict(strip), face, point, strip };
}

// Small dice can look like stacked disks. Compare the central band to another
// empty triangle of the same parity, tolerating sparse outliers such as pips.
function matchesEmpty(strip: Float32Array, reference: Float32Array) {
  let similar = 0;
  for (let y = 3; y < 35; y++) {
    for (let x = 3; x < 9; x++) {
      const i = y * 12 + x;
      if (Math.abs(strip[i]! - reference[i]!) < 0.07)
        similar++;
    }
  }
  return similar > 0.7 * 192;
}

/** Count whole stacks, using disk evidence to protect against false empties. */
export function readStacks(image: PixelImage, calibration: BoardCalibration): BoardObservation {
  const ratio = calibration.barRatio;
  if (!Number.isFinite(ratio) || ratio < 0 || ratio > 0.2)
    throw new Error('Invalid bar width');
  const board = rectifyBoard(image, calibration.corners);
  const stacks = Array.from({ length: 24 }, (_, i) => sample(board, i + 1, ratio));
  const disks = recognizeBoard(image, calibration);
  const empty = stacks.filter(s => !s.count && s.confidence > 0.98);
  for (const stack of stacks) {
    if (stack.count >= 2 && !disks.points[stack.point]!.count
      && empty.some(ref => ref.point % 2 === stack.point % 2 && matchesEmpty(stack.strip, ref.strip))) {
      stack.count = 0;
    }
    else if (stack.confidence < 0.65 && disks.points[stack.point]!.count !== stack.count) {
      throw new Error('Uncertain stack counts');
    }
  }
  const occupied = stacks.filter(s => s.count);
  const low = Math.min(...occupied.map(s => s.face));
  const high = Math.max(...occupied.map(s => s.face));
  if (high - low < 0.12)
    throw new Error('Cannot separate checker colors');
  const points: BoardObservation['points'] = Array.from({ length: 25 }, () => ({ player: null, count: 0 }));
  const bar = disks.bar;
  const totals = { ...bar };
  for (const { point, face, count } of occupied) {
    const player = face > (low + high) / 2 ? 'white' : 'black';
    points[point] = { player, count };
    totals[player] += count;
  }
  if (totals.white > 15 || totals.black > 15)
    throw new Error('Uncertain stack counts');
  return { points, bar, checkers: [], reviewRequired: true };
}
