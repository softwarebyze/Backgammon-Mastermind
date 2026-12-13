import type { PixelImage } from './types';
import weights from '../../../assets/board-vision/stack-model.json';

const layers = weights.map(layer => ({ ...layer, weight: new Float32Array(layer.weight) }));

// Strips start just above the rail. Align each point with the same
// coordinate frame as the synthetic trainer, including the lower row.
function strip(image: PixelImage, { x, cell, bottom }: { x: number; cell: number; bottom: boolean }) {
  const input = new Float32Array(3 * 16 * 80);
  const sum = [0, 0, 0];
  const squared = [0, 0, 0];
  for (let row = 0; row < 80; row++) {
    const y = Math.max(0, (row - 3.5) * image.height / 144);
    for (let col = 0; col < 16; col++) {
      const u = x + (col - 7.5) * cell / 12;
      for (let k = 0; k < 3; k++) {
        let value = 0;
        for (const dy of [-1, 1]) {
          const v = Math.max(0, Math.round(y + dy));
          const start = (bottom ? image.height - 1 - v : v) * image.width;
          for (const dx of [-1, 1]) {
            const i = start + Math.min(image.width - 1, Math.max(0, Math.round(u + dx)));
            value += image.data[i * 4 + k]! / 4;
          }
        }
        input[k * 1280 + row * 16 + col] = value;
        sum[k]! += value;
        squared[k]! += value * value;
      }
    }
  }
  for (let k = 0; k < 3; k++) {
    const avg = sum[k]! / 1280;
    const std = Math.sqrt(Math.max(324, squared[k]! / 1280 - avg * avg));
    for (let i = k * 1280; i < (k + 1) * 1280; i++)
      input[i] = (input[i]! - avg) / std;
  }
  return { data: input, width: 16, height: 80 };
}

function convolve(input: ReturnType<typeof strip>, layer: typeof layers[number]) {
  const { rows, cols, sy, sx, output, weight, bias } = layer;
  const height = input.height / sy;
  const width = 1 + Math.floor((input.width - cols) / sx);
  const data = new Float32Array(output * width * height);
  for (let ch = 0; ch < output; ch++) {
    for (let y = 0; y < height; y++) {
      const top = y * sy - (rows >> 1);
      for (let x = 0; x < width; x++) {
        let value = bias[ch]!;
        for (let k = 0; k < layer.input; k++) {
          const start = (ch * layer.input + k) * rows * cols;
          for (let r = Math.max(0, -top); r < rows && r + top < input.height; r++) {
            const offset = ((k * input.height + top + r) * input.width) + x * sx;
            for (let j = 0; j < cols; j++)
              value += weight[start + r * cols + j]! * input.data[offset + j]!;
          }
        }
        data[(ch * height + y) * width + x] = output === 1 ? 1 / (1 + Math.exp(-value)) : Math.max(0, value);
      }
    }
  }
  return { width, height, data };
}

export function pointPeaks(image: PixelImage, barRatio: number, offset = 0) {
  const cell = image.width * (1 - barRatio) / 12;
  return Array.from({ length: 24 }, (_, n) => {
    const column = n % 12;
    const x = offset + (column + 0.5) * cell + (column >= 6 ? barRatio * image.width : 0);
    const bottom = n >= 12;
    const scores = layers.reduce(convolve, strip(image, { x, cell, bottom })).data;
    const peaks = [];
    for (let i = 2; i <= 35; i++) {
      const score = scores[i]!;
      if (score < 0.15 || score < scores[i - 1]! || score <= scores[i + 1]!)
        continue;
      const delta = (scores[i + 1]! - scores[i - 1]!) / (score + scores[i + 1]! + scores[i - 1]!);
      const depth = (i + delta - 1.5) * image.height / 72;
      const y = bottom ? image.height - 1 - depth : depth;
      const color = [0, 0, 0];
      for (let v = -6; v <= 6; v += 3) {
        for (let u = -6; u <= 6; u += 3) {
          const pixel = (Math.max(0, Math.min(image.height - 1, Math.round(y) + v)) * image.width + Math.round(x) + u) * 4;
          for (let k = 0; k < 3; k++) color[k]! += image.data[pixel + k]! / 25;
        }
      }
      peaks.push({ x, y, depth, score, color });
    }
    return peaks;
  });
}
