import type { BoardCalibration, BoardCorners, PixelImage } from './types';
import { boardProjection, rectifyBoard } from './geometry';
import { gradients } from './gradients';

const rays = Array.from({ length: 32 }, (_, i) => ({ x: Math.cos(i * Math.PI / 16), y: Math.sin(i * Math.PI / 16) }));
type Rim = { x: number; y: number; score: number };
// Search the padded 600 × 500 rectification independently of the
// predicted columns. Require radial edges in at least 24 of 32 directions.
function rims(image: PixelImage) {
  const { gx, gy } = gradients(image);
  const found: Rim[] = [];
  for (const r of [13, 15, 17, 19, 21]) {
    const offsets = rays.map(p => Math.round(p.x * r) + 600 * Math.round(p.y * r * 0.9));
    for (let y = 21; y < 479; y += 2) {
      if (y > 222 && y < 278)
        continue;
      for (let x = 24; x < 576; x += 2) {
        const start = y * 600 + x;
        let score = 0;
        for (let k = 0; k < 32; k++) {
          const i = start + offsets[k]!;
          const p = rays[k]!;
          const v = Math.abs(gx[i]! * p.x + gy[i]! * p.y);
          if (v > 0.8)
            score += v;
          if ((k === 7 && score < 4) || (k === 15 && score < 10) || (k === 23 && score < 16))
            break;
        }
        if (score > 24)
          found.push({ x, y, score });
      }
    }
  }
  const selected: Rim[] = [];
  for (const disk of found.sort((a, b) => b.score - a.score)) {
    if (!selected.some(other => Math.hypot(other.x - disk.x, other.y - disk.y) < 27))
      selected.push(disk);
  }
  return selected;
}
// Fit both sides of the hinge together. A one-column shift can still
// yield 30 convincing disks, so the two rails need independent support.
function barAxis(frame: PixelImage) {
  const samples = Array.from({ length: 40 }, (_, i) => {
    const y = 55 + i * 10;
    const line = new Float32Array(600);
    for (let x = 195; x < 405; x++) {
      const i = (y * 600 + x) * 4;
      line[x] = Math.min(90, Math.max(...[0, 1, 2].map(k => Math.abs(frame.data[i + 8 + k]! - frame.data[i - 8 + k]!))));
    }
    return { line, y };
  });
  let best = 0;
  let center = 300;
  let slope = 0;
  for (let tilt = -0.18; tilt < 0.181; tilt += 0.005) {
    const scores = new Float32Array(600);
    for (const { line, y } of samples) {
      const shift = Math.round((y - 250) * tilt);
      for (let x = 235; x <= 365; x++)
        scores[x]! += line[x + shift]! / 40;
    }
    for (let x = 235; x <= 325; x++) {
      for (let width = 27; width <= 47; width++) {
        const mid = x + width / 2;
        const value = Math.min(scores[x]!, scores[x + width]!) - Math.abs(mid - 300) * 0.25 - Math.abs(width - 36) * 0.35;
        if (value > best) {
          best = value;
          center = mid;
          slope = tilt;
        }
      }
    }
  }
  return best > 27 ? (y: number) => center + slope * (y - 250) : undefined;
}

export function refineRimGrid(image: PixelImage, crop: BoardCalibration): BoardCalibration | undefined {
  const project = boardProjection(crop.corners);
  const extended: BoardCorners = [project(-0.13, -0.13), project(1.13, -0.13), project(1.13, 1.13), project(-0.13, 1.13)];

  const frame = rectifyBoard(image, extended, true);
  const disks = rims(frame);
  if (disks.length < 18 || disks.length > 32)
    return;
  const axis = barAxis(frame);
  if (!axis)
    return;
  // The 13% margin puts the nominal rails at x=62 and x=537.
  // Fit each outer row to 12 points and a one-point-wide central bar.
  const fit = (bottom: boolean) => {
    const group = disks.filter(p => bottom ? p.y > 380 : p.y < 120);
    if (group.length < 3)
      return;
    const dir = bottom ? 1 : -1;
    const outer = group.sort((a, b) => dir * (b.y - a.y))[0]!;
    const row = group.filter(p => Math.abs(p.y - outer.y) < 21).sort((a, b) => a.x - b.x);
    if (row.length < 3)
      return;
    const x = row.reduce((s, p) => s + p.x, 0) / row.length;
    const y = row.reduce((s, p) => s + p.y, 0) / row.length;
    const slope = row.reduce((s, p) => s + (p.x - x) * (p.y - y), 0) / row.reduce((s, p) => s + (p.x - x) ** 2, 0);
    if (!Number.isFinite(slope) || Math.abs(slope) > 0.12)
      return;
    let best = Infinity;
    let left = 0;
    let right = 0;
    for (let pitch = 32; pitch <= 42; pitch += 0.25) {
      for (let start = 5; start < 115; start++) {
        const end = start + pitch * 13;
        if (end < 482 || end > 597)
          continue;
        const mid = (start + end) / 2;
        const error = mid - axis(y + (mid - x) * slope);
        if (Math.abs(error) > 8)
          continue;
        let cost = ((start - 62) ** 2 + (end - 537) ** 2) * 0.016 + error ** 2 * 1.4;
        for (const p of row) {
          const col = Math.round((p.x - start) / pitch - 0.5);
          cost += col === 6 || col < 0 || col > 12 ? 160 : Math.min(160, (p.x - start - (col + 0.5) * pitch) ** 2);
        }
        if (cost < best) {
          best = cost;
          left = start;
          right = end;
        }
      }
    }
    if (!Number.isFinite(best))
      return;
    const edge = (u: number) => ({ x: u, y: y + (u - x) * slope + dir * 17 });
    return [edge(left), edge(right)] as const;
  };
  const a = fit(false);
  const b = fit(true);
  if (!a || !b)
    return;
  // Perspective shifts the image of the midpoint away from the arithmetic
  // mean. Anchor both ends to the measured center line after projection.
  const map = boardProjection([a[0], a[1], b[1], b[0]]);
  for (const [v, row] of [a, b].entries()) {
    const mid = map(0.5, v);
    const dx = axis(mid.y) - mid.x;
    if (Math.abs(dx) > 28)
      return;
    for (const p of row)
      p.x += dx;
  }
  const toPhoto = boardProjection(extended);
  const corners = [a[0], a[1], b[1], b[0]].map(p => toPhoto(p.x / 599, p.y / 499)) as BoardCorners;
  if (corners.some(p => p.x < 0 || p.x >= image.width || p.y < 0 || p.y >= image.height))
    return;
  return { corners, barRatio: 1 / 13, rimGrid: true };
}

export function angledPhoto(image: PixelImage, crop: BoardCalibration) {
  if (crop.screenGrid || crop.broadcast || image.width > image.height * 1.48)
    return false;
  const [a, b, c, d] = crop.corners;
  const top = Math.hypot(a.x - b.x, a.y - b.y);
  const bottom = Math.hypot(c.x - d.x, c.y - d.y);
  return Math.max(top, bottom) > 1.15 * Math.min(top, bottom);
}

// In a steep broadcast view a dark tray can hide one edge of the field.
// Reflect the longer half about the measured hinge in rectified space.
export function hingeGrid(image: PixelImage, crop: BoardCalibration): BoardCalibration | undefined {
  const [a, b, c, d] = crop.corners;
  const near = c.x - d.x;
  const far = b.x - a.x;
  if (crop.rimGrid || crop.screenGrid || crop.barRatio >= 0.035 || Math.max(near, far) < 1.18 * Math.min(near, far))
    return;
  const axis = barAxis(rectifyBoard(image, crop.corners));
  if (!axis)
    return;
  const project = boardProjection(crop.corners);
  const edge = (y: number, direction: number) => {
    const mid = axis(y * 499) / 599;
    const half = Math.max(mid, 1 - mid);
    return project(mid + direction * (half + 0.007), y === 0 ? -0.014 : 1);
  };
  const corners: BoardCorners = [edge(0, -1), edge(0, 1), edge(1, 1), edge(1, -1)];
  if (corners.some(p => p.x < 0 || p.x >= image.width || p.y < 0 || p.y >= image.height))
    return;
  return { corners, barRatio: 0.06, broadcast: true, hingeGrid: true };
}

// Find the transition from a long rail to the field. Average across the
// board so a checker, clock or isolated caption cannot define that edge.
type Rail = { lo: number; hi: number; start: number; direction: number; vertical: boolean; tray?: boolean };

function railTransition(image: PixelImage, { lo, hi, start, direction, vertical, tray }: Rail) {
  const span = hi - lo;
  const delta = Math.max(2, Math.round(span * 0.013));
  const stride = vertical ? 1 : image.width;
  let best = 0;
  let edge = start;
  const reach = tray ? 0.23 : vertical ? 0.045 : 0.1;
  for (let i = tray ? delta : -delta; i <= span * reach; i++) {
    const v = Math.round(start) + i * direction;
    if (v <= delta || v + delta + 1 >= (vertical ? image.width : image.height))
      continue;
    let score = 0;
    for (let u = Math.ceil(lo + 0.08 * span); u < hi - 0.08 * span; u++) {
      const k = vertical ? u * image.width + v : v * image.width + u;
      const inside = 4 * (k + delta * stride * direction);
      const outside = 4 * (k - delta * stride * direction);
      // Weight light felt more than dark trim next to a black video gutter.
      const light = image.data[inside + 1]!;
      score += Math.min(110, light - image.data[outside + 1]!) * light / 140;
    }
    // On a sharp boundary prefer the innermost equally strong sample.
    if (score >= best) {
      best = score;
      edge = v;
    }
  }
  // Retain the shadow inside the tray rail so it does not clip the
  // first checker column.
  if (best > span * 21)
    return Math.max(0, Math.min((vertical ? image.width : image.height) - 1, edge - delta * direction * (tray ? 2 : 1)));
}

// A clock tray can add one false column to an otherwise square overhead
// board. Refit all four rails, then verify the center against the hinge.
export function trimReplayTray(image: PixelImage, crop: BoardCalibration): BoardCalibration | undefined {
  if (crop.rimGrid || crop.screenGrid || crop.barRatio < 0.08)
    return;
  const [a, b, c, d] = crop.corners;
  const near = c.x - d.x;
  const far = b.x - a.x;
  if (Math.max(near, far) > 1.1 * Math.min(near, far))
    return;
  const axis = barAxis(rectifyBoard(image, crop.corners));
  if (!axis)
    return;
  const top = axis(0) / 599;
  const bottom = axis(499) / 599;
  // A tray moves the midpoint by about half a checker. Require
  // consistent displacement at both ends of the bar.
  if (Math.abs(top - bottom) > 0.02 || [top, bottom].some(x => Math.abs(x - 0.5) < 0.022 || Math.abs(x - 0.5) > 0.09))
    return;
  const project = boardProjection(crop.corners);
  const mid = project((top + bottom) / 2, 0.5).x;
  const x0 = (a.x + d.x) / 2;
  const x1 = (b.x + c.x) / 2;
  const y0 = (a.y + b.y) / 2;
  const y1 = (c.y + d.y) / 2;
  const sides = { lo: y0, hi: y1, vertical: true };
  const ends = { lo: x0, hi: x1, vertical: false };
  const left = railTransition(image, { ...sides, start: x0, direction: 1, tray: top > 0.5 });
  const right = railTransition(image, { ...sides, start: x1, direction: -1, tray: top < 0.5 });
  const upper = railTransition(image, { ...ends, start: y0, direction: 1 });
  const lower = railTransition(image, { ...ends, start: y1, direction: -1 });
  if (left == null || right == null || upper == null || lower == null || Math.abs((left + right) / 2 - mid) > 0.025 * far)
    return;
  const corners: BoardCorners = [{ x: left, y: upper }, { x: right, y: upper }, { x: right, y: lower }, { x: left, y: lower }];
  return { corners, barRatio: 0.06, broadcast: true };
}
