import weights from '../../../assets/board-vision/real-strip-models.json';

type ConvLayer = {
  in: number;
  out: number;
  kh: number;
  kw: number;
  sh: number;
  sw: number;
  ph: number;
  pw: number;
  weight: number[];
  bias: number[];
};
type DenseLayer = { in: number; out: number; weight: number[]; bias: number[] };
type StripModel = {
  kind: 'count' | 'offset';
  channels: number;
  inputHeight: number;
  inputWidth: number;
  layers: ConvLayer[];
  dense: DenseLayer[];
};
type StripModels = {
  version: number;
  description: string;
  models: { rgb: StripModel; gray: StripModel; occupancy: StripModel; offset: StripModel };
};

const MODELS = weights as unknown as StripModels;

function convolution(input: Float32Array, size: { height: number; width: number; channels: number }, layer: ConvLayer) {
  const { height, width, channels } = size;
  const outHeight = Math.floor((height + 2 * layer.ph - layer.kh) / layer.sh) + 1;
  const outWidth = Math.floor((width + 2 * layer.pw - layer.kw) / layer.sw) + 1;
  const area = outHeight * outWidth;
  const output = new Float32Array(area * layer.out);
  for (let out = 0; out < layer.out; out++)
    output.fill(layer.bias[out]!, out * area, (out + 1) * area);
  const paddedHeight = height + 2 * layer.ph;
  const paddedWidth = width + 2 * layer.pw;
  const padded = new Float32Array(channels * paddedHeight * paddedWidth);
  for (let c = 0; c < channels; c++) {
    const source = c * height * width;
    const target = c * paddedHeight * paddedWidth + layer.ph * paddedWidth + layer.pw;
    for (let y = 0; y < height; y++)
      padded.set(input.subarray(source + y * width, source + (y + 1) * width), target + y * paddedWidth);
  }
  const weights = layer.weight;
  const stepX = layer.sw;
  for (let out = 0; out < layer.out; out++) {
    const outBase = out * area;
    for (let c = 0; c < channels; c++) {
      const inBase = c * paddedHeight * paddedWidth;
      const weightBase = (out * channels + c) * layer.kh * layer.kw;
      for (let ky = 0; ky < layer.kh; ky++) {
        const weightRow = weightBase + ky * layer.kw;
        for (let oy = 0; oy < outHeight; oy++) {
          const source = inBase + (oy * layer.sh + ky) * paddedWidth;
          const target = outBase + oy * outWidth;
          if (layer.kw === 3) {
            const w0 = weights[weightRow]!;
            const w1 = weights[weightRow + 1]!;
            const w2 = weights[weightRow + 2]!;
            let ix = source;
            for (let ox = 0; ox < outWidth; ox++, ix += stepX)
              output[target + ox]! += padded[ix]! * w0 + padded[ix + 1]! * w1 + padded[ix + 2]! * w2;
          }
          else {
            const weight = weights[weightRow]!;
            let ix = source;
            for (let ox = 0; ox < outWidth; ox++, ix += stepX)
              output[target + ox]! += padded[ix]! * weight;
          }
        }
      }
    }
    for (let i = outBase; i < outBase + area; i++) {
      if (output[i]! < 0)
        output[i] = 0;
    }
  }
  return { data: output, height: outHeight, width: outWidth, channels: layer.out };
}

function dense(input: Float32Array, layer: DenseLayer, relu: boolean) {
  const output = new Float32Array(layer.out);
  for (let out = 0; out < layer.out; out++) {
    let value = layer.bias[out]!;
    const base = out * layer.in;
    for (let i = 0; i < layer.in; i++)
      value += input[i]! * layer.weight[base + i]!;
    output[out] = relu && value < 0 ? 0 : value;
  }
  return output;
}

function features(model: StripModel, input: Float32Array) {
  let data = input;
  let height = model.inputHeight;
  let width = model.inputWidth;
  let channels = model.channels;
  for (const layer of model.layers) {
    const result = convolution(data, { height, width, channels }, layer);
    data = result.data;
    height = result.height;
    width = result.width;
    channels = result.channels;
  }
  return data;
}

/** RGB or grayscale strip input is 80×16 spatial, channel-first as in training. */
export function stripCountLogits(kind: 'rgb' | 'gray', input: Float32Array) {
  const model = MODELS.models[kind];
  let data: Float32Array = features(model, input);
  data = dense(data, model.dense[0]!, true);
  return dense(data, model.dense[1]!, false);
}

/** Wide RGB strip input is 80×24 spatial, channel-first as in training. */
export function wideStripCountLogits(input: Float32Array) {
  const model = MODELS.models.occupancy;
  let data: Float32Array = features(model, input);
  data = dense(data, model.dense[0]!, true);
  return dense(data, model.dense[1]!, false);
}

/** RGB+grey wide strip input is 80×24 spatial; expectation is centered on the strip. */
export function stripOffset(input: Float32Array) {
  const model = MODELS.models.offset;
  let data: Float32Array = features(model, input);
  data = dense(data, model.dense[0]!, true);
  const logits = dense(data, model.dense[1]!, false);
  let maximum = -Infinity;
  for (let i = 0; i < logits.length; i++) maximum = Math.max(maximum, logits[i]!);
  let total = 0;
  let expected = 0;
  for (let i = 0; i < logits.length; i++) {
    const probability = Math.exp(logits[i]! - maximum);
    total += probability;
    expected += probability * i;
  }
  return expected / total - 11.5;
}
