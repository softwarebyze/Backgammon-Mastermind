import type { BoardCalibration, BoardCorners, ImagePoint, PixelImage } from './types';

import { exposureGain } from './exposure';
import { boardProjection } from './geometry';
import { recognizeBoard } from './recognize';
import { angledPhoto, hingeGrid, refineRimGrid, trimReplayTray } from './rim-grid';
import { screenGrid } from './screen-grid';
import { videoBand } from './video-band';

type Line = { at: number; slope: number; strength: number };
type Pair = { a: Line; b: Line; strength: number };
type Match = { corners: BoardCorners; barRatio: number; score: number; reach: number };

function sampleEdges(image: PixelImage) {
  const scale = Math.min(1, 300 / Math.max(image.width, image.height));
  const width = Math.round(image.width * scale);
  const height = Math.round(image.height * scale);
  const channels = new Uint8Array(width * height * 3);
  for (let y = 0; y < height; ++y) {
    for (let x = 0; x < width; ++x) {
      const src = 4 * (Math.round(y * (image.height - 1) / (height - 1)) * image.width + Math.round(x * (image.width - 1) / (width - 1)));
      for (let c = 0; c < 3; c++)
        channels[3 * (y * width + x) + c] = image.data[src + c]!;
    }
  }
  const gain = exposureGain(channels, 3);
  if (gain > 1) {
    for (let i = 0; i < channels.length; i++)
      channels[i] = Math.min(255, channels[i]! * gain);
  }
  const horizontal = new Uint8Array(width * height);
  const vertical = new Uint8Array(width * height);
  for (let y = 1; y < height - 1; y++) {
    for (let x = 1; x < width - 1; x++) {
      const i = y * width + x;
      for (let c = 0; c < 3; c++) {
        const k = i * 3 + c;
        horizontal[i] = Math.max(horizontal[i]!, Math.abs(channels[k - 3]! - channels[k + 3]!));
        vertical[i] = Math.max(vertical[i]!, Math.abs(channels[k - 3 * width]! - channels[k + 3 * width]!));
      }
    }
  }
  return { width, height, horizontal, vertical };
}

type Edges = ReturnType<typeof sampleEdges>;

// A board rail spans many pixels along a line. Saturating contrast lets long,
// low-contrast rails compete with short high-contrast text and checker rims.
function railPairs(edges: Edges, vertical: boolean, limit: number) {
  const axis = vertical ? edges.width : edges.height;
  const span = vertical ? edges.height : edges.width;
  const values = vertical ? edges.horizontal : edges.vertical;
  const candidates: Line[] = [];
  for (let at = 1; at < axis - 1; at++) {
    let best = { at, slope: 0, strength: 0 };
    for (let tilt = -limit; tilt <= limit; tilt++) {
      const slope = tilt * 0.025;
      let sum = 0;
      for (let t = 1; t < span - 1; t += 2) {
        const p = Math.round(at + slope * (t - (span - 1) / 2));
        if (p > 0 && p < axis - 1)
          sum += Math.min(55, values[vertical ? t * edges.width + p : p * edges.width + t]!);
      }
      const strength = sum / span;
      if (strength > best.strength)
        best = { at, slope, strength };
    }
    candidates.push(best);
  }
  candidates.sort((a, b) => b.strength - a.strength);
  const lines: Line[] = [];
  for (const candidate of candidates) {
    if (lines.every(l => Math.abs(l.at - candidate.at) > 2))
      lines.push(candidate);
    if (lines.length === 22)
      break;
  }
  for (const at of [0, axis - 1])
    lines.push({ at, slope: 0, strength: 2 });
  const pairs: Pair[] = [];
  for (const a of lines) {
    for (const b of lines) {
      if (b.at - a.at >= axis * 0.18 && Math.abs(a.slope - b.slope) <= (vertical ? 0.6 : 0.32))
        pairs.push({ a, b, strength: a.strength + b.strength });
    }
  }
  return pairs.sort((a, b) => b.strength - a.strength);
}

function cross(horizontal: Line, vertical: Line, edges: Edges): ImagePoint {
  const x0 = vertical.at - vertical.slope * (edges.height - 1) / 2;
  const y0 = horizontal.at - horizontal.slope * (edges.width - 1) / 2;
  const x = (x0 + vertical.slope * y0) / (1 - vertical.slope * horizontal.slope);
  return { x, y: y0 + horizontal.slope * x };
}

function railSupport(edges: Edges, corners: BoardCorners) {
  let total = 0;
  for (let side = 0; side < 4; side++) {
    const a = corners[side]!;
    const b = corners[(side + 1) % 4]!;
    let hits = 0;
    for (let k = 1; k < 32; k++) {
      const x = Math.round(a.x + (b.x - a.x) * k / 32);
      const y = Math.round(a.y + (b.y - a.y) * k / 32);
      if (x <= 0 || x >= edges.width - 1 || y <= 0 || y >= edges.height - 1) {
        hits += 15;
        continue;
      }
      const i = y * edges.width + x;
      const values = side % 2 ? edges.horizontal : edges.vertical;
      const step = side % 2 ? 1 : edges.width;
      hits += Math.min(65, Math.max(values[i]!, values[i - step]! * 0.6, values[i + step]! * 0.6));
    }
    total += hits / 31;
  }
  // Triangle bases and checker edges begin immediately inside the playing
  // surface. A case rim or a screenshot header can have a stronger outer edge.
  for (const end of [0, 1]) {
    const [a, b, c, d] = end === 0 ? corners : [corners[3], corners[2], corners[1], corners[0]] as const;
    const contrast = (v: number) => {
      let sum = 0;
      for (let k = 1; k < 97; k++) {
        const u = k / 97;
        const x = Math.round((a.x + (b.x - a.x) * u) * (1 - v) + (d.x + (c.x - d.x) * u) * v);
        const y = Math.round((a.y + (b.y - a.y) * u) * (1 - v) + (d.y + (c.y - d.y) * u) * v);
        if (x >= 0 && x < edges.width && y >= 0 && y < edges.height)
          sum += Math.min(70, edges.horizontal[y * edges.width + x]!);
      }
      return sum / 96;
    };
    total += 2.4 * (contrast(0.02) - contrast(-0.02));
  }
  return total / 4;
}

// At a point's base its two flanks are far apart; they converge towards its tip.
// Testing these edges at different heights rejects both parallel stripes and
// rectangular frames. Checkers may cover several points, so pool over both rows.
function pointScore(edges: Edges, { corners, barRatio: bar, reach }: Omit<Match, 'score'>, fine = true) {
  let total = 0;
  let worst = Infinity;
  const [tl, tr, br, bl] = corners;
  const depths = fine ? [0.085, 0.165, 0.245, 0.325] : [0.145, 0.285];
  for (const bottom of [false, true]) {
    let row = 0;
    for (const depth of depths) {
      const v = bottom ? 1 - depth : depth;
      const lx = tl.x + (bl.x - tl.x) * v;
      const ly = tl.y + (bl.y - tl.y) * v;
      const dx = tr.x + (br.x - tr.x) * v - lx;
      const dy = tr.y + (br.y - tr.y) * v - ly;
      const cell = (1 - bar) / 12;
      for (let j = 0; j < 12; j++) {
        const mid = (j + 0.5) * cell + (j >= 6 ? bar : 0);
        for (const sign of [-1, 1]) {
          const u = mid + sign * cell * 0.5 * (1 - depth / reach);
          const i = Math.round(ly + dy * u) * edges.width + Math.round(lx + dx * u);
          const e = Math.max(edges.horizontal[i]!, edges.horizontal[i - 1]! * 0.78, edges.horizontal[i + 1]! * 0.78);
          row += Math.min(90, e) - 0.42 * Math.min(90, edges.horizontal[i + sign * Math.max(2, Math.round(dx * cell * 0.19))]!);
        }
      }
    }
    row /= depths.length * 24;
    total += row;
    worst = Math.min(worst, row);
  }
  return total * 0.35 + worst * 0.3;
}

// A skewed board can fit several triangle grids. Check both projected
// edges of the central bar before trusting the inferred column spacing.
function refineBar(edges: Edges, candidate: Match) {
  const project = boardProjection(candidate.corners);
  const scores = (ratio: number) => {
    let weakest = Infinity;
    for (const sign of [-1, 1]) {
      let sum = 0;
      for (let i = 2; i < 40; i++) {
        const { x, y } = project((1 + sign * ratio) / 2, i / 40);
        const pos = Math.round(y) * edges.width + Math.round(x);
        const edge = edges.horizontal[pos] ?? 0;
        sum += Math.min(65, Math.max(edge, 0.7 * (edges.horizontal[pos - 1] ?? 0), 0.7 * (edges.horizontal[pos + 1] ?? 0)));
      }
      weakest = Math.min(weakest, sum / 38);
    }
    return weakest;
  };
  let ratio = candidate.barRatio;
  let score = pointScore(edges, candidate) + 0.5 * scores(ratio);
  for (let i = 4; i <= 40; i++) {
    const barRatio = i / 200;
    const support = scores(barRatio);
    if (support < 18)
      continue;
    const value = pointScore(edges, { ...candidate, barRatio }) + 0.5 * support;
    if (value > score) {
      score = value;
      ratio = barRatio;
    }
  }
  return ratio;
}

// JPEG chroma blocks can pull just one end of a rail into the board.
// Compare the slopes, not their absolute tilt, so rotation is harmless.
export function inconsistentRails([a, b, c, d]: BoardCorners) {
  return Math.abs((b.y - a.y) / (b.x - a.x) - (c.y - d.y) / (c.x - d.x)) > 0.09;
}

function replayFit(image: PixelImage, frame: PixelImage, top: number): BoardCalibration | undefined {
  const fit = locateBoard(frame);
  if (!fit || fit.corners[1].x - fit.corners[0].x < (fit.corners[3].y - fit.corners[0].y) * 0.85)
    return;
  const corners = fit.corners.map(p => ({ x: p.x, y: p.y + top })) as BoardCorners;
  const crop = { ...fit, corners, broadcast: true };
  return hingeGrid(image, crop) ?? crop;
}

export function locateBoard(image: PixelImage, suggestCrop?: (crop: BoardCalibration) => void): BoardCalibration | undefined {
  if (image.width < 48 || image.height < 48 || image.data.length !== image.width * image.height * 4)
    return;
  const band = videoBand(image);
  if (band) {
    const fit = replayFit(image, band.frame, band.top);
    // The hinge can outscore a dark outer rail and produce a half-board.
    // Resample the search pyramid inside the letterbox, never the checkers.
    if (!fit || (!fit.hingeGrid && fit.barRatio >= 0.14)) {
      for (const inset of [1, 2, 4]) {
        const cut = inset * image.width * 4;
        const frame = { ...band.frame, height: band.frame.height - 2 * inset, data: band.frame.data.subarray(cut, -cut) };
        const retry = replayFit(image, frame, band.top + inset);
        if (retry?.hingeGrid && !inconsistentRails(retry.corners) && completeRead(image, retry))
          return retry;
      }
    }
    if (fit?.hingeGrid && inconsistentRails(fit.corners)) {
      // Smooth only the rail search. Read checker faces from the original.
      const stride = image.width * 4;
      const data = image.data.map((v, i, pixels) =>
        (2 * v + (pixels[i - stride] ?? v) + (pixels[i + stride] ?? v)) / 4);
      const smoothed = { ...image, data };
      const player = videoBand(smoothed);
      const retry = player && replayFit(smoothed, player.frame, player.top);
      if (retry?.hingeGrid && !inconsistentRails(retry.corners) && completeRead(image, retry))
        return retry;
    }
    if (fit)
      return fit;
  }
  const crop = locateRails(image, 12, suggestCrop);
  if (!crop || crop.screenGrid || crop.rimGrid)
    return crop;
  if (image.width > image.height * 1.48) {
    const trimmed = trimReplayTray(image, crop);
    if (trimmed && completeRead(image, trimmed) && !completeRead(image, crop))
      return trimmed;
    return crop;
  }
  // Rotation plus perspective can push a side rail beyond the ordinary
  // slope search. Keep the first fit unless the wider search is verified
  // by the hinge, both rows of checker rims and the checker reader.
  const [a, b, c, d] = crop.corners;
  const steep = Math.max(Math.abs(a.x - d.x) / (d.y - a.y), Math.abs(b.x - c.x) / (c.y - b.y));
  if (steep >= 0.27 || Math.abs(a.y - b.y) > 0.075 * (b.x - a.x) || Math.abs(c.y - d.y) > 0.075 * (c.x - d.x)) {
    const wide = locateRails(image, 18);
    if (wide?.rimGrid && (crop.barRatio < 0.02 || !completeRead(image, crop)))
      return wide;
  }
  return crop;
}

function locateRails(image: PixelImage, limit: number, suggestCrop?: (crop: BoardCalibration) => void): BoardCalibration | undefined {
  const edges = sampleEdges(image);
  if (Math.min(edges.width, edges.height) < 24)
    return;
  // On portrait replays, clocks and side panels can outscore the board
  // rails. Prefer a verified multi-row checker grid when one exists.
  if (image.height > image.width) {
    const grid = screenGrid(image);
    if (grid)
      return grid;
  }
  const rows = railPairs(edges, false, limit);
  const columns = railPairs(edges, true, limit);
  const shortlist: Match[] = [];
  for (const row of rows) {
    for (const col of columns) {
      const aspect = (col.b.at - col.a.at) / (row.b.at - row.a.at);
      if (aspect < 0.72 || aspect > 2.35)
        continue;
      const corners: BoardCorners = [cross(row.a, col.a, edges), cross(row.a, col.b, edges), cross(row.b, col.b, edges), cross(row.b, col.a, edges)];
      if (corners.some(p => p.x < -2 || p.y < -2 || p.x > edges.width + 1 || p.y > edges.height + 1))
        continue;
      const rails = railSupport(edges, corners);
      let best = { corners, score: -Infinity, barRatio: 0, reach: 0.43 };
      for (const barRatio of [0, 0.045, 0.08, 0.125]) {
        const score = pointScore(edges, { corners, barRatio, reach: best.reach }, false) + rails * 0.8;
        if (score > best.score)
          best = { ...best, score, barRatio };
      }
      if (shortlist.length < 12 || best.score > shortlist[shortlist.length - 1]!.score) {
        shortlist.push(best);
        shortlist.sort((a, b) => b.score - a.score);
        if (shortlist.length > 12)
          shortlist.pop();
      }
    }
  }
  let winner: Match | undefined;
  for (const candidate of shortlist) {
    let best = { ...candidate, score: pointScore(edges, candidate) + railSupport(edges, candidate.corners) * 0.8 };
    for (const step of [2, 1, 0.5]) {
      const rails = railSupport(edges, best.corners);
      for (const barRatio of [best.barRatio - step * 0.01, best.barRatio + step * 0.01]) {
        if (barRatio < 0 || barRatio > 0.2)
          continue;
        const score = pointScore(edges, { ...best, barRatio }) + rails * 0.8;
        if (score > best.score)
          best = { ...best, barRatio, score };
      }
      for (const reach of [best.reach - step * 0.015, best.reach + step * 0.015]) {
        const score = pointScore(edges, { ...best, reach }) + rails * 0.8;
        if (score > best.score)
          best = { ...best, reach, score };
      }
      for (let i = 0; i < 4; i++) {
        for (const key of ['x', 'y'] as const) {
          const current = best.corners;
          for (const sign of [-1, 1]) {
            const corners = current.map(p => ({ ...p })) as BoardCorners;
            corners[i]![key] += sign * step;
            const score = pointScore(edges, { ...best, corners }) + railSupport(edges, corners) * 0.8;
            if (score > best.score)
              best = { ...best, corners, score };
          }
        }
      }
    }
    if (!winner || best.score > winner.score)
      winner = best;
  }
  // Text rows and dialogs can have strong rails. Require the converging
  // triangle edges themselves to support the outline before suggesting it.
  // Preserve perspective fits on photographed boards. A low-contrast
  // screenshot can have a very clear checker grid but no visible rails.
  const confidence = winner ? pointScore(edges, winner) : 0;
  if (confidence < 28 && image.height <= image.width) {
    const grid = screenGrid(image);
    if (grid)
      return grid;
  }
  if (!winner || (confidence < 28 && (!suggestCrop || confidence < 16)))
    return;
  const corners = winner.corners.map(p => ({
    x: Math.min(image.width - 1, Math.max(0, p.x * (image.width - 1) / (edges.width - 1))),
    y: Math.min(image.height - 1, Math.max(0, p.y * (image.height - 1) / (edges.height - 1))),
  })) as BoardCorners;
  try {
    boardProjection(corners);
    const crop = { corners, barRatio: refineBar(edges, winner) };
    if (confidence >= 28)
      return refinePhoto(image, crop);
    // A tentative outline can save manual work but never triggers a read.
    suggestCrop?.(crop);
  }
  catch {
    // A non-convex outline needs manual alignment.
    return undefined;
  }
}

// A loose swipe can isolate a board surrounded by furniture or app controls.
// Leave a margin for under-drawing, and only snap to a nearby, confident fit.
export function refineDrawnBox(image: PixelImage, box: BoardCorners): BoardCalibration | undefined {
  const [a, , b] = box;
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const left = Math.max(0, Math.floor(a.x - dx * 0.12));
  const top = Math.max(0, Math.floor(a.y - dy * 0.12));
  const width = Math.min(image.width, Math.ceil(b.x + dx * 0.12) + 1) - left;
  const height = Math.min(image.height, Math.ceil(b.y + dy * 0.12) + 1) - top;
  if (width === image.width && height === image.height)
    return;
  const data = new Uint8Array(width * height * 4);
  for (let y = 0; y < height; y++) {
    const offset = ((y + top) * image.width + left) * 4;
    data.set(image.data.subarray(offset, offset + width * 4), y * width * 4);
  }
  const fit = locateBoard({ width, height, data });
  if (!fit)
    return;
  const corners = fit.corners.map(p => ({ x: p.x + left, y: p.y + top })) as BoardCorners;
  if (corners.every((p, i) => Math.abs(p.x - box[i]!.x) < dx * 0.2 && Math.abs(p.y - box[i]!.y) < dy * 0.2))
    return { ...fit, corners };
}

function completeRead(image: PixelImage, fit: BoardCalibration) {
  const read = recognizeBoard(image, fit);
  return !read.conflicts?.length && read.checkers.length === 30 && read.checkers.filter(c => c.player === 'white').length === 15;
}

function refinePhoto(image: PixelImage, crop: BoardCalibration) {
  if (!angledPhoto(image, crop))
    return crop;
  const improved = refineRimGrid(image, crop);
  if (!improved)
    return crop;
  // A missing bar can shift an entire quadrant while preserving totals.
  // Otherwise keep a complete read and never add disks to fill a quota.
  return (crop.barRatio < 0.02 || !completeRead(image, crop)) && completeRead(image, improved) ? improved : crop;
}
