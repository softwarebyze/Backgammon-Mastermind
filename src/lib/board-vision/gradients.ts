import type { PixelImage } from './types';

/** Strongest RGB-channel derivative preserves edges between equally bright colors. */
export function gradients(image: PixelImage) {
  const { width, height, data } = image;
  const gx = new Float32Array(width * height);
  const gy = new Float32Array(width * height);
  for (let y = 2; y < height - 2; y++) {
    for (let x = 2; x < width - 2; x++) {
      const i = y * width + x;
      let best = 0;
      for (let c = 0; c < 3; c++) {
        const dx = data[(i + 2) * 4 + c]! - data[(i - 2) * 4 + c]!;
        const dy = data[(i + width * 2) * 4 + c]! - data[(i - width * 2) * 4 + c]!;
        const magnitude = Math.sqrt(dx * dx + dy * dy);
        if (magnitude > best) {
          best = magnitude;
          gx[i] = dx / magnitude;
          gy[i] = dy / magnitude;
        }
      }
      if (best < 16) {
        gx[i] = 0;
        gy[i] = 0;
      }
    }
  }
  return { gx, gy };
}
