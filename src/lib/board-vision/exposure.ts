// Ignore isolated highlights (dice pips and reflections). Cap the gain so
// a featureless dark photo cannot turn sensor noise into checker edges.
export function exposureGain(data: Uint8Array | Uint8ClampedArray, stride: 3 | 4) {
  const histogram = new Uint32Array(256);
  let samples = 0;
  for (let i = 0; i < data.length; i += stride * 7) {
    histogram[Math.max(data[i]!, data[i + 1]!, data[i + 2]!)]!++;
    samples++;
  }
  let remaining = samples * 0.015;
  for (let value = 255; value > 0; value--) {
    remaining -= histogram[value]!;
    if (remaining <= 0)
      return Math.max(1, Math.min(1.8, 205 / value));
  }
  return 1;
}
