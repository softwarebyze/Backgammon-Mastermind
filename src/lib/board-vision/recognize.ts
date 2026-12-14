import type { Candidate } from './stack-scan';
import type { BoardCalibration, BoardObservation, PixelImage } from './types';
import { checkerProbability } from './checker-model';
import { exposureGain } from './exposure';
import { boardProjection, rectifyBoard } from './geometry';
import { gradients } from './gradients';
import { scanPoints } from './point-read';
import { scanStacks } from './stack-scan';

function centerColor(image: PixelImage, circle: Candidate): number[] {
  const values: number[][] = [[], [], []];
  for (let dy = -3; dy <= 3; dy++) {
    for (let dx = -3; dx <= 3; dx++) {
      const i = (Math.round(circle.y + dy) * image.width + Math.round(circle.x + dx)) * 4;
      for (let c = 0; c < 3; c++) values[c]!.push(image.data[i + c]!);
    }
  }
  return values.map(channel => channel.sort((a, b) => a - b)[24]!);
}

const angles = Array.from({ length: 32 }, (_, i) => ({ x: Math.cos(i * Math.PI / 16), y: Math.sin(i * Math.PI / 16) }));

function findCheckers(image: PixelImage, barRatio: number, spread = 0.15): Candidate[] {
  const { width, height } = image;
  const { gx, gy } = gradients(image);
  const cell = width * (1 - barRatio) / 12;
  const candidates: Candidate[] = [];
  // The 13th column is the central bar. Point geometry constrains false positives.
  for (let column = 0; column < (barRatio === 0 ? 12 : 13); column++) {
    const cx = column === 12 ? width / 2 : (column + 0.5) * cell + (column >= 6 ? width * barRatio : 0);
    for (let rx = cell * 0.37; rx <= cell * 0.54; rx += 2.5) {
      for (let ry = 12; ry <= 32; ry += 2.5) {
        const ring = angles.map(a => ({ dx: a.x * rx, dy: a.y * ry, nx: a.x / rx / Math.hypot(a.x / rx, a.y / ry), ny: a.y / ry / Math.hypot(a.x / rx, a.y / ry) }));
        for (let x = cx - cell * spread; x <= cx + cell * spread; x += 3) {
          // Checkers may touch the calibrated board edge. Permit a partial ring there.
          for (let y = ry - 4; y < height - ry + 4; y += 3) {
            if (column !== 12 && y > height * 0.45 && y < height * 0.55)
              continue;
            // Each quarter must contribute at least three hits. Most centers
            // miss the first quarter, so skip their remaining samples.
            let hits = 0;
            let quarter = 0;
            for (let i = 0; i < ring.length; i++) {
              const r = ring[i]!;
              const sampleX = Math.round(x + r.dx);
              const sampleY = Math.round(y + r.dy);
              if (sampleX >= 0 && sampleX < width && sampleY >= 0 && sampleY < height) {
                const offset = sampleY * width + sampleX;
                if (Math.abs(gx[offset]! * r.nx + gy[offset]! * r.ny) > 0.72)
                  quarter++;
              }
              if (i % 8 === 7) {
                if (quarter < 3) {
                  hits = 0;
                  break;
                }
                hits += quarter;
                quarter = 0;
              }
            }
            const support = hits / ring.length;
            if (support >= 0.56)
              candidates.push({ x, y, rx, ry, support, column, color: [] });
          }
        }
      }
    }
  }
  // A tall ellipse around two touching checkers can have as much support
  // as either face. Break ties by proximity to the typical strong ring.
  const heights = candidates.filter(c => c.support >= 0.9).map(c => c.ry).sort((a, b) => a - b);
  const typical = heights[Math.floor(heights.length / 2)];
  const sizePenalty = (c: Candidate) => typical ? Math.abs(Math.log(c.ry / typical)) * 0.16 : 0;
  candidates.sort((a, b) => b.support - sizePenalty(b) - (a.support - sizePenalty(a)) || b.rx * b.ry - a.rx * a.ry);
  const selected: Candidate[] = [];
  for (const candidate of candidates) {
    if (selected.some(other => Math.hypot((candidate.x - other.x) / Math.max(candidate.rx, other.rx), (candidate.y - other.y) / Math.max(candidate.ry, other.ry)) < 1.35))
      continue;
    if (checkerProbability(image, candidate.x, candidate.y, candidate.rx, candidate.ry) < 0.5)
      continue;
    candidate.color = centerColor(image, candidate);
    selected.push(candidate);
  }
  const strong = selected.filter(c => c.support >= 0.78);
  if (strong.length < 4)
    // Sparse boards cannot support a two-color model. Weak rings here
    // are often the triangle bases, not additional checkers.
    return strong;
  const sorted = [...strong].sort((a, b) => brightness(a.color) - brightness(b.color));
  let centers = [sorted[Math.floor(sorted.length * 0.15)]!.color, sorted[Math.floor(sorted.length * 0.85)]!.color];
  const distance = (a: number[], b: number[]) => Math.hypot(...a.map((v, i) => v - b[i]!));
  for (let iteration = 0; iteration < 8; iteration++) {
    centers = centers.map((center, index) => {
      const group = strong.filter(c => (distance(c.color, centers[0]!) < distance(c.color, centers[1]!) ? 0 : 1) === index);
      return group.length ? center.map((_, channel) => group.reduce((sum, c) => sum + c.color[channel]!, 0) / group.length) : center;
    });
  }
  const medianRx = strong.map(c => c.rx).sort((a, b) => a - b)[Math.floor(strong.length / 2)]!;
  const medianRy = strong.map(c => c.ry).sort((a, b) => a - b)[Math.floor(strong.length / 2)]!;
  return selected.filter((c) => {
    // Radius search uses 2.5 pixel steps. Allow rounding at the lower bound.
    if (c.rx + 0.5 < medianRx * 0.75 || c.rx >= medianRx * 1.3 || c.ry + 0.5 < medianRy * 0.75 || c.ry >= medianRy * 1.3)
      return false;
    if (centers.some(center => distance(c.color, center) < 45))
      return true;
    // Replay arrows can completely cover a checker's center. Only rescue
    // a well-supported disk if its exposed face agrees on one known color.
    // The bar may contain a numbered cube with a light border.
    if (c.column === 12 || c.support < 0.78)
      return false;
    const votes = centers.map(() => 0);
    for (const a of angles) {
      const x = Math.round(c.x + a.x * c.rx * 0.66);
      const y = Math.round(c.y + a.y * c.ry * 0.66);
      const i = (y * image.width + x) * 4;
      const color = [image.data[i]!, image.data[i + 1]!, image.data[i + 2]!];
      for (const [j, center] of centers.entries()) {
        if (distance(color, center) < 60)
          votes[j]!++;
      }
    }
    const matches = centers.filter((_, i) => votes[i]! >= angles.length * 0.6);
    if (matches.length !== 1)
      return false;
    c.color = matches[0]!;
    return true;
  });
}

function brightness(color: number[]): number {
  return color[0]! * 0.299 + color[1]! * 0.587 + color[2]! * 0.114;
}

// A triangle base can look round where it meets neighboring pieces. For a
// weak isolated disk, require an edge on the side facing the board center.
function hasInnerRim(image: PixelImage, c: Candidate) {
  const direction = c.y < image.height / 2 ? 1 : -1;
  const pixel = (r: number) => (Math.round(c.y + direction * r * c.ry) * image.width + Math.round(c.x)) * 4;
  const inner = pixel(0.6);
  for (let step = 8; step <= 13; step++) {
    const outer = pixel(step / 10);
    for (let k = 0; k < 3; k++) {
      if (Math.abs(image.data[inner + k]! - image.data[outer + k]!) >= 22)
        return true;
    }
  }
  return false;
}

function supportedDisks(image: PixelImage, barRatio: number, spread?: number) {
  const disks = findCheckers(image, barRatio, spread).filter(c => c.support >= 0.69);
  if (disks.length < 30) {
    const recovered = scanStacks(image, barRatio, disks);
    if (recovered)
      return recovered;
  }
  // A crop of just one half can align checker edges with alternate columns.
  // Decline a dense read dominated by partial arcs and ask for alignment.
  if (disks.length >= 12 && disks.filter(c => c.support >= 0.85).length * 2 < disks.length)
    return [];
  return disks.filter(c => c.support >= 0.81 || c.column === 12
    || disks.some(other => c !== other && c.column === other.column && Math.abs(c.y - other.y) < 3 * c.ry)
    || hasInnerRim(image, c));
}

/** Offline geometric baseline. Every result requires human review; no inferred dice/off counts. */
export function recognizeBoard(image: PixelImage, calibration: BoardCalibration): BoardObservation {
  const first = readBoard(image, calibration);
  // Narrow seams on distant boards are easily widened by resampling.
  // Only revisit an empty read. Two estimates must independently agree
  // on all points, colors and the bar before replacing a declined scan.
  if (!first.checkers.length && !calibration.broadcast && !calibration.screenGrid && !calibration.rimGrid
    && calibration.barRatio >= 0.03 && calibration.barRatio <= 0.08 && image.height > image.width) {
    const narrower = readBoard(image, { ...calibration, barRatio: calibration.barRatio - 0.01 });
    if (complete(narrower)) {
      const check = readBoard(image, { ...calibration, barRatio: calibration.barRatio - 0.02 });
      if (matchingFullBoards(narrower, check))
        return narrower;
    }
  }
  if (!(calibration.broadcast || image.width > image.height * 1.48)
    || calibration.screenGrid || calibration.rimGrid || complete(first)) {
    return first;
  }

  if (calibration.hingeGrid && first.checkers.length > 30 && !first.conflicts?.length)
    return verifyOverlap(image, calibration, first);

  // Tournament graphics and checker shadows can pull one end of a rail
  // off the playing field. Try a level view only for near-overhead video.
  const [a, b, c, d] = calibration.corners;
  const left = (a.x + d.x) / 2;
  const right = (b.x + c.x) / 2;
  const top = (a.y + b.y) / 2;
  const bottom = (c.y + d.y) / 2;
  const span = right - left;
  if (Math.max(Math.abs(a.y - b.y), Math.abs(d.y - c.y), Math.abs(a.x - d.x), Math.abs(b.x - c.x)) > span * 0.1)
    return first;
  for (const pad of [0, span / 64]) {
    if (left - pad < 0 || right + pad >= image.width)
      break;
    const corners: BoardCalibration['corners'] = [
      { x: left - pad, y: top },
      { x: right + pad, y: top },
      { x: right + pad, y: bottom },
      { x: left - pad, y: bottom },
    ];
    const alternative = readBoard(image, { ...calibration, corners, barRatio: pad ? Math.max(calibration.barRatio, 0.04) : calibration.barRatio });
    // A single extra bar reading can just be a hinge. Require fresh
    // evidence on the points too. Never fill a missing count by arithmetic.
    if (complete(alternative) && alternative.points.some((p, i) => p.count !== first.points[i]!.count))
      return alternative;
  }
  return first;
}

// A wide crop can let two strips sample the same checker faces. Retry
// inside the two rails. Never infer a particular stack from totals alone.
function verifyOverlap(image: PixelImage, calibration: BoardCalibration, first: BoardObservation) {
  const reads = new Map<number, BoardObservation>();
  for (const inset of [0.005, 0.01, 0.015]) {
    const corners = calibration.corners.map((p, i) => {
      const other = calibration.corners[i ^ 1]!;
      return { x: p.x + inset * (other.x - p.x), y: p.y + inset * (other.y - p.y) };
    }) as BoardCalibration['corners'];
    const next = readBoard(image, { ...calibration, corners });
    const removed = duplicatePoint(first, next);
    if (!removed)
      continue;
    if (reads.has(removed))
      return reads.get(removed)!;
    reads.set(removed, next);
  }
  return first;
}

export function duplicatePoint(first: BoardObservation, next: BoardObservation) {
  if (!complete(next) || first.bar.white !== next.bar.white || first.bar.black !== next.bar.black)
    return;
  const changed = first.points.flatMap((p, i) => {
    const q = next.points[i]!;
    return p.count !== q.count || p.player !== q.player ? [i] : [];
  });
  const point = changed[0];
  if (changed.length !== 1 || !point || next.points[point]!.count)
    return;
  const stack = first.points[point]!;
  const adjacent = [point - 1, point + 1].some((i) => {
    if (Math.ceil(i / 6) !== Math.ceil(point / 6))
      return false;
    const other = first.points[i]!;
    return other.player === stack.player && other.count >= stack.count;
  });
  if (adjacent && stack.count >= 2)
    return point;
}

export function matchingFullBoards(a: BoardObservation, b: BoardObservation) {
  return complete(a) && complete(b) && a.bar.white === b.bar.white && a.bar.black === b.bar.black
    && a.points.every((p, i) => p.player === b.points[i]!.player && p.count === b.points[i]!.count);
}

function complete(read: BoardObservation) {
  return !read.conflicts?.length && read.checkers.length === 30
    && read.checkers.filter(p => p.player === 'white').length === 15
    && read.checkers.filter(p => p.player === 'black').length === 15;
}

function readBoard(image: PixelImage, calibration: BoardCalibration): BoardObservation {
  if (!Number.isFinite(calibration.barRatio) || calibration.barRatio < 0 || calibration.barRatio > 0.2)
    throw new Error('Invalid bar width');
  const rectified = rectifyBoard(image, calibration.corners);
  const gain = exposureGain(rectified.data, 4);
  if (gain > 1) {
    for (let i = 0; i < rectified.data.length; i++)
      rectified.data[i] = Math.min(255, rectified.data[i]! * gain);
  }
  // A weak partial arc can be a point tip, an overlay, or two touching
  // disks. Do not count it just because its center matches a checker.
  // Portrait replay grids already passed a separate alignment check across
  // multiple rows. Compression can weaken even genuine checker rims there.
  const original = calibration.screenGrid && image.height > image.width
    ? findCheckers(rectified, calibration.barRatio)
    : supportedDisks(rectified, calibration.barRatio, calibration.rimGrid ? 0.34 : undefined);
  const video = calibration.broadcast || image.width > image.height * 1.48;
  const retry = calibration.rimGrid && original.length !== 30;
  const needsRecovery = !calibration.screenGrid && (video || original.length !== 30 || retry);
  let recovered = needsRecovery
    ? scanPoints(rectified, { barRatio: calibration.barRatio, broadcast: !!video, hingeGrid: calibration.hingeGrid }, original)
    : undefined;
  let offset = needsRecovery
    ? scanPoints(rectified, { barRatio: calibration.barRatio, broadcast: !!video, hingeGrid: true }, original)
    : undefined;
  // A second pass can fill gaps but must not move a strong rim to the
  // neighboring point. A covered checker and an extra peak can cancel
  // each other out in the final totals.
  const gateRecovery = (peaks?: Candidate[]) => {
    if (!retry || !peaks)
      return peaks;
    const missingRim = original.some(disk => disk.support >= 0.8 && !peaks.some(peak =>
      peak.column === disk.column && Math.abs(peak.y - disk.y) < disk.ry));
    // Fill a covered base or an internal gap only. Extending a stack
    // past its last visible rim can turn a point tip into a checker.
    const unsupported = peaks.some(peak => peak.support < 0.55
      || (Math.min(peak.y, rectified.height - peak.y) > 35
        && !original.some(disk => disk.column === peak.column
          && (disk.y < 250) === (peak.y < 250)
          && Math.abs(disk.y - 250) <= Math.abs(peak.y - 250) + disk.ry)));
    return missingRim || unsupported ? undefined : peaks;
  };
  recovered = gateRecovery(recovered);
  offset = gateRecovery(offset);
  const baseline = observationFromCircles({ rectified, calibration, circles: original, recovered: false, video });
  const alternate = recovered
    ? observationFromCircles({ rectified, calibration, circles: recovered, recovered: true, video })
    : undefined;
  const offsetRead = offset
    ? observationFromCircles({ rectified, calibration, circles: offset, recovered: true, video })
    : undefined;
  return chooseObservation(baseline, alternate, offsetRead);
}

function observationFromCircles({ rectified, calibration, circles, recovered, video }: {
  rectified: PixelImage;
  calibration: BoardCalibration;
  circles: Candidate[];
  recovered: boolean;
  video: boolean;
}): BoardObservation {
  const project = boardProjection(calibration.corners);
  // Two brightness clusters; user can swap the light/dark mapping in review.
  // Point recovery already clustered the faces by RGB. Order those two
  // centers by luminance. With similar luma, use the median channel
  // to keep a single saturated channel from flipping sides across frames.
  const luminance = recovered && video
    ? (color: number[]) => 0.2126 * color[0]! + 0.7152 * color[1]! + 0.0722 * color[2]!
    : brightness;
  const levels = circles.map(c => luminance(c.color));
  const close = Math.max(...levels) - Math.min(...levels) < 25;
  const intensity = close
    ? (color: number[]) => {
        const median = [...color].sort((a, b) => a - b)[1]!;
        return median + (color[0]! - color[2]!) * 0.25 + brightness(color) * 0.01;
      }
    : luminance;
  const brightnesses = circles.map(c => intensity(c.color));
  const minimum = Math.min(...brightnesses);
  const maximum = Math.max(...brightnesses);
  let dark = minimum;
  let light = maximum;
  for (let iteration = 0; iteration < (recovered ? 0 : 8); iteration++) {
    const low = circles.filter(c => intensity(c.color) < (dark + light) / 2);
    const high = circles.filter(c => intensity(c.color) >= (dark + light) / 2);
    if (low.length)
      dark = low.reduce((sum, c) => sum + intensity(c.color), 0) / low.length;
    if (high.length)
      light = high.reduce((sum, c) => sum + intensity(c.color), 0) / high.length;
  }
  const points: BoardObservation['points'] = Array.from({ length: 25 }, () => ({ player: null, count: 0 }));
  const bar = { white: 0, black: 0 };
  const conflicts = new Set<number>();
  const checkers: BoardObservation['checkers'] = circles.map((c) => {
    const player = intensity(c.color) >= (dark + light) / 2 ? 'white' : 'black';
    const point = c.column === 12 ? `${player}-bar` as const : c.y < rectified.height / 2 ? c.column + 13 : 12 - c.column;
    if (typeof point === 'number') {
      if (points[point]!.player && points[point]!.player !== player)
        conflicts.add(point);
      // Contradictory colors at one point are retained in detections for review.
      points[point] = { player: points[point]!.player ?? player, count: points[point]!.count + 1 };
    }
    else {
      bar[player]++;
    }
    const center = project(c.x / 599, c.y / 499);
    const right = project((c.x + c.rx) / 599, c.y / 499);
    const below = project(c.x / 599, (c.y + c.ry) / 499);
    return { center, radiusX: Math.hypot(center.x - right.x, center.y - right.y), radiusY: Math.hypot(center.x - below.x, center.y - below.y), player, point, support: c.support };
  });
  return { points, bar, checkers, conflicts: [...conflicts], reviewRequired: true };
}

function chooseObservation(baseline: BoardObservation, ...alternates: (BoardObservation | undefined)[]) {
  const reads = [baseline, ...alternates.filter((read): read is BoardObservation => !!read)];
  const scores = reads.map(candidateScore);
  const groups = reads.map((read, index) => ({
    read,
    score: scores[index]!,
    peers: reads.filter((other, otherIndex) => otherIndex !== index && !mismatch(read, other)),
  }));
  const consensus = groups.filter(group => group.peers.length)
    .sort((a, b) => b.score.score - a.score.score)[0];
  const best = scores.reduce((index, score, i) => score.score > scores[index]!.score ? i : index, 0);
  const selected = consensus?.read ?? reads[best]!;
  if (selected.checkers.length > 30)
    return emptyObservation();
  const uncertain = !consensus ? reads.flatMap(read => mismatchedPoints(selected, read)) : [];
  if (uncertain.length)
    selected.conflicts = [...new Set([...(selected.conflicts ?? []), ...uncertain])];
  return selected;
}

function emptyObservation(): BoardObservation {
  return {
    points: Array.from({ length: 25 }, () => ({ player: null, count: 0 })),
    bar: { white: 0, black: 0 },
    checkers: [],
    conflicts: [],
    reviewRequired: true,
  };
}

function candidateScore(read: BoardObservation) {
  const totals = { white: read.bar.white, black: read.bar.black };
  for (const point of read.points) {
    if (point.player)
      totals[point.player] += point.count;
  }
  const conservation = 1 - Math.min(1, Math.abs(totals.white - 15) / 15) * 0.5
    - Math.min(1, Math.abs(totals.black - 15) / 15) * 0.5;
  const support = read.checkers.reduce((sum, checker) => sum + checker.support, 0) / Math.max(1, read.checkers.length);
  const count = read.checkers.length === 30 ? 1 : read.checkers.length > 30 ? 0 : read.checkers.length / 30;
  const completeRead = complete(read);
  return { complete: completeRead, score: (completeRead ? 2 : 0) + conservation + support * 0.35 + count * 0.5 };
}

function mismatch(a: BoardObservation, b: BoardObservation) {
  return mismatchedPoints(a, b).length > 0
    || a.bar.white !== b.bar.white || a.bar.black !== b.bar.black;
}

function mismatchedPoints(a: BoardObservation, b: BoardObservation) {
  const result: number[] = [];
  for (let point = 1; point <= 24; point++) {
    const x = a.points[point]!;
    const y = b.points[point]!;
    if (x.count !== y.count || x.player !== y.player)
      result.push(point);
  }
  return result;
}
