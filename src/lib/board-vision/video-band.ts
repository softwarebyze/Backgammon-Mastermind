import type { PixelImage } from './types';

// A phone screenshot scales the video down twice if we build the rail
// search pyramid from the whole page. Isolate a landscape player between
// horizontal gutters first. Return image coordinates to the caller.
export function videoBand(image: PixelImage) {
  const { width, height, data } = image;
  if (height < width * 1.4 || width < 150)
    return;
  // Include uniform margins inside a player. Otherwise the playfield
  // of a square photo on a gray mat can look like a widescreen video.
  const reference = Math.floor(width / 2) * 4;
  const active = (y: number) => {
    let lo = 255;
    let hi = 0;
    for (let j = 1; j < 48; j++) {
      const i = (y * width + Math.floor(width * j / 48)) * 4;
      const v = (data[i]! + data[i + 1]! + data[i + 2]!) / 3;
      lo = Math.min(lo, v);
      hi = Math.max(hi, v);
    }
    const i = y * width * 4 + reference;
    return hi - lo > 28 || Math.abs(data[i]! - data[reference]!) > 30
      || Math.abs(data[i + 1]! - data[reference + 1]!) > 30
      || Math.abs(data[i + 2]! - data[reference + 2]!) > 30;
  };
  let start = -1;
  let last = -1;
  for (let y = 0; y < height; y++) {
    if (active(y)) {
      if (start < 0)
        start = y;
      last = y;
    }
    if (start < 0 || y - last < 5)
      continue;
    const span = last + 1 - start;
    if (span > width * 0.47 && span < width * 0.72 && start < height * 0.45) {
      return { top: start, frame: { width, height: span, data: data.subarray(start * width * 4, (last + 1) * width * 4) } };
    }
    start = -1;
  }
}
