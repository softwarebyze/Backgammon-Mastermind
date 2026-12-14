import type { PixelImage } from './types';
import weights from '../../../assets/board-vision/checker-model.json';

const SIZE = 24;

/** Contrast-normalized grayscale crop; training uses this exact sampler. */
// eslint-disable-next-line max-params -- a pixel buffer and an ellipse
export function checkerCrop(image: PixelImage, x: number, y: number, rx: number, ry: number): Float32Array {
  const patch = new Float32Array(SIZE * SIZE);
  let sum = 0;
  let squared = 0;
  for (let row = 0; row < SIZE; row++) {
    for (let col = 0; col < SIZE; col++) {
      const sx = Math.max(0, Math.min(image.width - 2, x + ((col + 0.5) / SIZE * 2 - 1) * rx * 1.4));
      const sy = Math.max(0, Math.min(image.height - 2, y + ((row + 0.5) / SIZE * 2 - 1) * ry * 1.4));
      const ix = Math.floor(sx);
      const iy = Math.floor(sy);
      const dx = sx - ix;
      const dy = sy - iy;
      let gray = 0;
      const luminance = [0.299, 0.587, 0.114];
      for (let c = 0; c < 3; c++) {
        const offset = (iy * image.width + ix) * 4 + c;
        gray += luminance[c]! * ((image.data[offset]! * (1 - dx) + image.data[offset + 4]! * dx) * (1 - dy)
          + (image.data[offset + image.width * 4]! * (1 - dx) + image.data[offset + image.width * 4 + 4]! * dx) * dy);
      }
      patch[row * SIZE + col] = gray;
      sum += gray;
      squared += gray * gray;
    }
  }
  const mean = sum / patch.length;
  const deviation = Math.max(12, Math.sqrt(Math.max(0, squared / patch.length - mean * mean)));
  for (let i = 0; i < patch.length; i++) patch[i] = Math.max(-3, Math.min(3, (patch[i]! - mean) / deviation));
  return patch;
}

type Layer = { weight: number[]; bias: number[]; input: number; output: number; kernel: number; stride: number };

function convolution(input: Float32Array, size: number, layer: Layer): Float32Array {
  const nextSize = Math.floor((size - layer.kernel) / layer.stride) + 1;
  const result = new Float32Array(nextSize * nextSize * layer.output);
  for (let out = 0; out < layer.output; out++) {
    for (let row = 0; row < nextSize; row++) {
      for (let col = 0; col < nextSize; col++) {
        let value = layer.bias[out]!;
        for (let channel = 0; channel < layer.input; channel++) {
          for (let ky = 0; ky < layer.kernel; ky++) {
            for (let kx = 0; kx < layer.kernel; kx++) {
              const wi = ((out * layer.input + channel) * layer.kernel + ky) * layer.kernel + kx;
              const ii = (channel * size + row * layer.stride + ky) * size + col * layer.stride + kx;
              value += input[ii]! * layer.weight[wi]!;
            }
          }
        }
        result[(out * nextSize + row) * nextSize + col] = Math.max(0, value);
      }
    }
  }
  return result;
}

function dense(input: Float32Array, layer: Layer, relu: boolean): Float32Array {
  const result = new Float32Array(layer.output);
  for (let out = 0; out < layer.output; out++) {
    let value = layer.bias[out]!;
    for (let i = 0; i < layer.input; i++) value += input[i]! * layer.weight[out * layer.input + i]!;
    result[out] = relu ? Math.max(0, value) : value;
  }
  return result;
}

/** Synthetic-trained object score, not calibrated real-photo correctness. */
export function checkerCropProbability(patch: Float32Array): number {
  const layers = weights.layers as Layer[];
  const first = convolution(patch, 24, layers[0]!);
  const second = convolution(first, 11, layers[1]!);
  const hidden = dense(second, layers[2]!, true);
  return 1 / (1 + Math.exp(-dense(hidden, layers[3]!, false)[0]!));
}

// eslint-disable-next-line max-params -- a pixel buffer and an ellipse
export function checkerProbability(image: PixelImage, x: number, y: number, rx: number, ry: number): number {
  return checkerCropProbability(checkerCrop(image, x, y, rx, ry));
}
