import type { BoardCorners, ImagePoint, PixelImage } from './types';

/** Project the unit square onto four clockwise image corners. */
export function boardProjection(corners: BoardCorners): (x: number, y: number) => ImagePoint {
  if (corners.some(p => !Number.isFinite(p.x) || !Number.isFinite(p.y)))
    throw new Error('Invalid board corners');
  for (let i = 0; i < 4; i++) {
    const a = corners[i]!;
    const b = corners[(i + 1) % 4]!;
    const c = corners[(i + 2) % 4]!;
    if ((b.x - a.x) * (c.y - b.y) - (b.y - a.y) * (c.x - b.x) < 16)
      throw new Error('Select four clockwise corners of the playing surface');
  }
  const [a, b, c, d] = corners;
  const dx = a.x - b.x + c.x - d.x;
  const dy = a.y - b.y + c.y - d.y;
  const denominator = (b.x - c.x) * (d.y - c.y) - (d.x - c.x) * (b.y - c.y);
  const g = (dx * (d.y - c.y) - (d.x - c.x) * dy) / denominator;
  const h = ((b.x - c.x) * dy - dx * (b.y - c.y)) / denominator;
  return (x, y) => ({
    x: ((b.x - a.x + g * b.x) * x + (d.x - a.x + h * d.x) * y + a.x) / (g * x + h * y + 1),
    y: ((b.y - a.y + g * b.y) * x + (d.y - a.y + h * d.y) * y + a.y) / (g * x + h * y + 1),
  });
}

export function rectifyBoard(image: PixelImage, corners: BoardCorners): PixelImage {
  if (!Number.isInteger(image.width) || !Number.isInteger(image.height) || image.width < 32 || image.height < 32
    || image.width * image.height > 16000000 || image.data.length !== image.width * image.height * 4) {
    throw new Error('Invalid image');
  }
  if (corners.some(p => p.x < 0 || p.y < 0 || p.x >= image.width || p.y >= image.height))
    throw new Error('Board corners must be inside the image');
  const project = boardProjection(corners);
  const width = 600;
  const height = 500;
  const data = new Uint8ClampedArray(width * height * 4);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const p = project(x / (width - 1), y / (height - 1));
      const sx = Math.min(image.width - 2, Math.max(0, p.x));
      const sy = Math.min(image.height - 2, Math.max(0, p.y));
      const ix = Math.floor(sx);
      const iy = Math.floor(sy);
      const fx = sx - ix;
      const fy = sy - iy;
      for (let channel = 0; channel < 3; channel++) {
        const offset = (iy * image.width + ix) * 4 + channel;
        data[(y * width + x) * 4 + channel]
          = (image.data[offset]! * (1 - fx) + image.data[offset + 4]! * fx) * (1 - fy)
            + (image.data[offset + image.width * 4]! * (1 - fx) + image.data[offset + image.width * 4 + 4]! * fx) * fy;
      }
      data[(y * width + x) * 4 + 3] = 255;
    }
  }
  return { width, height, data };
}
