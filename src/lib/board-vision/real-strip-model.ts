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
  const output = new Float32Array(outHeight * outWidth * layer.out);
  const weights = layer.weight;
  for (let out = 0; out < layer.out; out++) {
    const bias = layer.bias[out]!;
    for (let oy = 0; oy < outHeight; oy++) {
      for (let ox = 0; ox < outWidth; ox++) {
        let value = bias;
        const baseY = oy * layer.sh - layer.ph;
        const baseX = ox * layer.sw - layer.pw;
        for (let c = 0; c < channels; c++) {
          for (let ky = 0; ky < layer.kh; ky++) {
            const iy = baseY + ky;
            if (iy < 0 || iy >= height)
              continue;
            for (let kx = 0; kx < layer.kw; kx++) {
              const ix = baseX + kx;
              if (ix < 0 || ix >= width)
                continue;
              const wi = (((out * channels + c) * layer.kh + ky) * layer.kw + kx);
              value += input[c * height * width + iy * width + ix]! * weights[wi]!;
            }
          }
        }
        output[out * outHeight * outWidth + oy * outWidth + ox] = value > 0 ? value : 0;
      }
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
