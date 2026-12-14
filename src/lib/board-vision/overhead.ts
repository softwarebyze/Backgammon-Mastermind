import type { BoardCalibration, BoardObservation, PixelImage } from './types';
import { warmBoard } from './warm-board';

type Disk = { x: number; y: number; r: number; value: number; score: number };

function disks(image: PixelImage) {
  const { width, height, data } = image;
  const light = new Uint8Array(width * height);
  for (let i = 0; i < light.length; i++)
    light[i] = (data[4 * i]! + 2 * data[4 * i + 1]! + data[4 * i + 2]!) / 4;
  const hits: Disk[] = [];
  const unit = Math.min(width, height);
  for (let r = Math.max(5, unit / 75); r <= unit / 24; r *= 1.12) {
    const rays = Array.from({ length: 16 }, (_, i) => {
      const at = (s: number) => Math.round(Math.sin(i * Math.PI / 8) * r * s) * width + Math.round(Math.cos(i * Math.PI / 8) * r * s);
      return [at(0.58), at(0.91), at(1.08), at(1.24)] as const;
    });
    const step = Math.max(2, Math.round(r / 4));
    const pad = Math.ceil(1.25 * r);
    for (let y = pad; y < height - pad; y += step) {
      for (let x = pad; x < width - pad; x += step) {
        const k = y * width + x;
        const value = light[k]!;
        if (value < 70)
          continue;
        let score = 0;
        let misses = 0;
        for (const [a, b, c, d] of rays) {
          const inside = light[k + a]!;
          const edge = Math.min(light[k + b]!, light[k + c]!, light[k + d]!);
          if (Math.abs(inside - value) > 38 || inside - edge < Math.max(17, value * 0.15)) {
            if (++misses > 5)
              break;
          }
          else {
            score += 1 + Math.min(1, (inside - edge) / value) * 0.5;
          }
        }
        if (misses <= 5 && (score >= 19.2 || [-1, 1].every((sign) => {
          for (let j = Math.round(0.73 * r); j <= 1.32 * r; j++) {
            if (Math.abs(light[k + sign * j * width]! - value) > Math.max(19, value * 0.16))
              return true;
          }
          return false;
        }))) {
          const shade = Math.min(data[k * 4]!, data[k * 4 + 1]!, data[k * 4 + 2]!);
          hits.push({ x, y, r, value: shade, score });
        }
      }
    }
  }
  const result: Disk[] = [];
  for (const hit of hits.sort((a, b) => b.score - a.score)) {
    if (!result.some(p => Math.hypot(hit.x - p.x, hit.y - p.y) < Math.max(hit.r, p.r) * 1.4))
      result.push(hit);
    if (result.length === 130)
      break;
  }
  return { result, light };
}

function frame(hits: Disk[]) {
  let best;
  let score = 0;
  for (const a of hits) {
    for (const b of hits) {
      const pitch = (b.x - a.x) / 11.6;
      const span = b.y - a.y;
      if (pitch < 1.6 * a.r || pitch > 2.6 * a.r || pitch < 1.6 * b.r || pitch > 2.6 * b.r || span < 9 * pitch || span > 14 * pitch)
        continue;
      const aligned = hits.filter(p => p.r > 0.35 * pitch && p.r < 0.66 * pitch && p.y >= a.y - 0.3 * pitch && p.y <= b.y + 0.3 * pitch && p.x >= a.x - 0.3 * pitch && p.x <= b.x + 0.3 * pitch);
      const rows = [a, b].map(edge => aligned.filter(p => Math.abs(p.y - edge.y) < 0.3 * pitch));
      if (rows.some(row => row.length < 3))
        continue;
      const count = aligned.filter(p => aligned.some(q => Math.abs(q.x - p.x) < pitch * 0.25 && Math.abs(Math.abs(q.y - p.y) - pitch) < pitch * 0.25)).length;
      if (count < 16)
        continue;
      const corners = rows.flatMap(row => row.filter(p => Math.min(Math.abs(p.x - a.x), Math.abs(p.x - b.x)) < pitch * 0.3));
      const value = count + corners.length * 5 + rows.flat().reduce((sum, p) => sum + p.score / 24, 0);
      if (value <= score)
        continue;
      score = value;
      best = { pitch, aligned, top: a.y, bottom: b.y, left: a.x, right: b.x };
    }
  }
  return best;
}

const directions = Array.from({ length: 16 }, (_, i) => [Math.cos(i * Math.PI / 8), Math.sin(i * Math.PI / 8)] as const);
function search(pos: { x: number; y: number }, pitch: number, { image, light }: { image: PixelImage; light: Uint8Array }) {
  const { width, data } = image;
  let best: Disk | undefined;
  const off = Math.ceil(pitch * 0.27);
  for (let x = Math.round(pos.x) - off; x <= pos.x + off; x++) {
    for (let y = Math.round(pos.y) - off; y <= pos.y + off; y++) {
      const k = y * width + x;
      const v = light[k]!;
      if (v < 70)
        continue;
      let score = 0;
      let misses = 0;
      let vertical = false;
      for (const [dx, dy] of directions) {
        const at = (dist: number) => light[k + Math.round(dy * dist * pitch) * width + Math.round(dx * dist * pitch)]!;
        const face = at(0.29);
        const edge = Math.min(at(0.42), at(0.48), at(0.54), at(0.60));
        if (Math.abs(v - face) < 40 && face - edge > Math.max(15, v * 0.14)) {
          score += 1 + Math.min(1, (face - edge) / v) * 0.5;
        }
        else if (++misses > 4) {
          break;
        }
        if (Math.abs(dy) > 0.99 && Math.max(Math.abs(face - at(0.55)), Math.abs(face - at(0.49)), Math.abs(face - at(0.43)), Math.abs(face - at(0.62))) < Math.max(26, v * 0.17))
          vertical = true;
      }
      if (misses > 4 || (vertical && score < 19.5) || score < 16)
        continue;
      if (!best || score > best.score)
        best = { x, y, r: pitch / 2, value: Math.min(data[k * 4]!, data[k * 4 + 1]!, data[k * 4 + 2]!), score };
    }
  }
  return best;
}

// A straight overhead view may have a tray, clock and scoreboards outside
// the playing surface. Resolve stacks on the two six-point halves.
export function overheadBoard(image: PixelImage) {
  const warm = warmBoard(image);
  if (warm)
    return warm;
  if (image.height < image.width * 1.3)
    return;
  const { result, light } = disks(image);
  const fit = frame(result);
  if (!fit)
    return;
  const { pitch, aligned, top, bottom, left, right } = fit;
  const points: BoardObservation['points'] = Array.from({ length: 25 }, () => ({ player: null, count: 0 }));
  const checkers: BoardObservation['checkers'] = [];
  const values = aligned.map(p => p.value).sort((a, b) => a - b);
  const split = values.reduce((index, v, i) => i && v - values[i - 1]! > values[index]! - values[index - 1]! ? i : index, 1);
  if (split < 5 || values.length - split < 5 || values[split]! - values[split - 1]! < 20)
    return;
  const counts = { white: 0, black: 0 };
  for (const lower of [false, true]) {
    for (let i = 0; i < 12; i++) {
      const x = left + (i + (i >= 6 ? 0.6 : 0)) * pitch;
      const point = lower ? 12 - i : i + 13;
      for (let j = 0; j < 6; j++) {
        const y = lower ? bottom - j * pitch : top + j * pitch;
        const p = search({ x, y }, pitch, { image, light });
        if (!p)
          break;
        const player = p.value >= (values[split]! + values[split - 1]!) / 2 ? 'white' : 'black';
        const stack = points[point]!;
        if (stack.player && stack.player !== player)
          break;
        stack.player = player;
        stack.count++;
        counts[player]++;
        checkers.push({ center: { x: p.x, y: p.y }, radiusX: p.r, radiusY: p.r, player, point, support: p.score / 24 });
      }
    }
  }
  const l = left - pitch / 2;
  const r = right + pitch / 2;
  const t = top - pitch / 2;
  const b = bottom + pitch / 2;
  if (l < 0 || t < 0 || r >= image.width || b >= image.height)
    return;
  const calibration: BoardCalibration = { barRatio: 0.6 / 12.6, corners: [{ x: l, y: t }, { x: r, y: t }, { x: r, y: b }, { x: l, y: b }] };
  const observation: BoardObservation = { points, checkers, bar: { white: 0, black: 0 }, reviewRequired: true, conflicts: [] };
  // Only use this alternative for a fully accounted, unambiguous board.
  // Never fill in missing checkers to make totals match.
  if (counts.white === 15 && counts.black === 15)
    return { calibration, observation };
}
