import type { BoardCalibration, PixelImage } from './types';

type Rank = { y: number; centers: number[]; diameter: number };

// In flat replay screenshots the frame can be invisible. Use the repeated
// light/dark disks along the two baseline rows as a ruler instead.
function ranks(image: PixelImage) {
  const { width, height, data } = image;
  const mask = new Uint8Array(width * height);
  for (let i = 0; i < mask.length; i++) {
    const r = data[i * 4]!;
    const g = data[i * 4 + 1]!;
    const b = data[i * 4 + 2]!;
    if (Math.max(r, g, b) < 73)
      mask[i] = 1;
    else if (Math.min(r, g, b) > 175)
      mask[i] = 2;
  }
  const rows: Rank[] = [];
  const min = Math.max(8, width / 27);
  const max = width / 12;
  for (let y = 0; y < height; y++) {
    const centers: number[] = [];
    const diameters: number[] = [];
    for (let x = 0; x < width;) {
      const start = x;
      const color = mask[y * width + x++]!;
      if (!color)
        continue;
      while (x < width && mask[y * width + x] === color)
        x++;
      const d = x - start;
      if (d < min || d > max)
        continue;
      const mid = Math.floor((start + x) / 2);
      const same = (dx: number, dy: number) => mask[(y + Math.round(d * dy)) * width + mid + Math.round(d * dx)] === color;
      // A horizontal chord near a disk's center has four interior
      // diagonal samples and four contrasting ones just outside the rim.
      let hits = 0;
      for (const sign of [-1, 1]) {
        for (const side of [-1, 1]) {
          if (same(sign * 0.24, side * 0.24) && !same(sign * 0.45, side * 0.45))
            hits++;
        }
      }
      if (hits === 4) {
        centers.push((start + x - 1) / 2);
        diameters.push(d);
      }
    }
    if (centers.length < 3)
      continue;
    const diameter = [...diameters].sort((a, b) => a - b)[Math.floor(centers.length / 2)]!;
    // Ignore smaller indicators in an adjacent bear-off tray.
    const matched = centers.filter((_, i) => Math.abs(diameters[i]! - diameter) <= diameter * 0.15);
    if (matched.length >= 3)
      rows.push({ y, centers: matched, diameter });
  }
  // One representative scanline per row of disks keeps the pair search
  // bounded and avoids anchoring on the first pixels at a disk's edge.
  const result: Rank[] = [];
  for (let i = 0; i < rows.length;) {
    const first = rows[i]!;
    let end = i + 1;
    while (end < rows.length && rows[end]!.y - first.y < first.diameter * 0.45)
      end++;
    const group = rows.slice(i, end);
    const middle = (first.y + group[group.length - 1]!.y) / 2;
    group.sort((a, b) => b.centers.length - a.centers.length || Math.abs(a.y - middle) - Math.abs(b.y - middle));
    result.push(group[0]!);
    i = end;
  }
  return result;
}

export function screenGrid(image: PixelImage): BoardCalibration | undefined {
  const rows = ranks(image);
  let score = 0;
  let best: BoardCalibration | undefined;
  for (const top of rows) {
    for (const bottom of rows) {
      const d = (top.diameter + bottom.diameter) / 2;
      const span = bottom.y - top.y;
      if (span < 8 * d || span > 16 * d || Math.abs(top.diameter - bottom.diameter) > d * 0.15)
        continue;
      const centers = [...top.centers, ...bottom.centers];
      const first = Math.min(...centers);
      const last = Math.max(...centers);
      // Six points on either side of a one-point-wide bar. Require
      // a second layer of checkers, so two rows of icons cannot qualify.
      const pitch = (last - first) / 12;
      if (pitch < d * 0.97 || pitch > d * 1.42 || centers.length < 8)
        continue;
      const columns = centers.map(x => (x - first) / pitch);
      if (columns.some(c => Math.round(c) === 6 || Math.abs(c - Math.round(c)) > 0.065))
        continue;
      const occupied = new Set(columns.map(Math.round));
      if (occupied.size < 6 || (!occupied.has(5) && !occupied.has(7)))
        continue;
      const stacked = rows.some(row => row.y > top.y + d * 0.7 && row.y < bottom.y - d * 0.7
        && row.centers.filter(x => centers.some(cx => Math.abs(cx - x) < d * 0.12)).length >= 3);
      if (!stacked)
        continue;
      const value = centers.length - columns.reduce((sum, c) => sum + Math.abs(c - Math.round(c)), 0);
      if (value <= score)
        continue;
      score = value;
      const left = Math.max(0, first - pitch / 2);
      const right = Math.min(image.width - 1, last + pitch / 2);
      const y = Math.max(0, top.y - d / 2);
      const end = Math.min(image.height - 1, bottom.y + d / 2);
      best = { screenGrid: true, barRatio: 1 / 13, corners: [{ x: left, y }, { x: right, y }, { x: right, y: end }, { x: left, y: end }] };
    }
  }
  return best;
}
