import type { BoardObservation } from '../../src/lib/board-vision/types';
import type { BoardPosition } from './positions';
import { Buffer } from 'node:buffer';
import sharp from 'sharp';
import { locateBoard } from '../../src/lib/board-vision/locate-board';
import { overheadBoard } from '../../src/lib/board-vision/overhead';
import { recognizeBoard } from '../../src/lib/board-vision/recognize';
import { readStacks } from '../../src/lib/board-vision/stack-reader';
import { renderSample, surfaces } from './render';

const pairs = {
  classic: ['#fffafa', '#151519'],
  ocean: ['#fffdea', '#158acc'],
  ruby: ['#ffecca', '#bd1939'],
  honey: ['#ecb827', '#472c21'],
  mint: ['#83dfbc', '#4f2875'],
  amber: ['#e48d39', '#305e9e'],
  close: ['#cfbf9e', '#ad9977'],
  vivid: ['#ec3953', '#2067b1'],
} as const;
const views = ['square', 'natural', 'roll', 'tilt'] as const;
const conditions = ['clean', 'dim', 'glare', 'hand', 'arrow', 'broadcast'];

function score(expected: BoardPosition, read?: BoardObservation) {
  if (!read || (!read.checkers.length && !read.points.some(p => p.count)))
    return 'declined';
  if (read.conflicts?.length)
    return 'conflict';
  if (expected.points.slice(1).every((p, i) => p.count === read.points[i + 1]!.count && p.player === read.points[i + 1]!.player)
    && expected.bar.white === read.bar.white && expected.bar.black === read.bar.black) {
    return 'exact';
  }
  const totals = { ...read.bar };
  for (const point of read.points) {
    if (point.player)
      totals[point.player] += point.count;
  }
  return totals.white === 15 && totals.black === 15 ? 'wrongFull' : 'wrong';
}

export function* stressCases(finish: 'polished' | 'flat' | 'ridged') {
  let index = 0;
  for (const surface of surfaces) {
    for (const [pair, [white, black]] of Object.entries(pairs)) {
      for (const view of views) {
        const seed = (finish === 'polished' ? 80000 : finish === 'flat' ? 81000 : 82000) + index++;
        for (const condition of conditions)
          yield { seed, finish, surface, pair, white, black, view, condition, index: index - 1 };
      }
    }
  }
}

type Sample = ReturnType<typeof stressCases> extends Generator<infer T> ? T : never;

export async function evaluateCase({ seed, finish, surface, pair, white, black, view, condition }: Sample, compareStacks = false) {
  const { png, metadata: m } = await renderSample(seed, 'test', condition === 'hand' ? 'occlusion' : 'midgame', undefined, { surface, white, black, view, finish });
  let frame = sharp(png);
  if (condition === 'dim')
    frame = frame.modulate({ brightness: 0.6 }).blur(1.4);
  if (condition === 'glare' || condition === 'arrow') {
    const { x, y } = m.checkers[0]!.center;
    const shape = condition === 'glare'
      ? '<ellipse rx="108" ry="90" fill="white" opacity="0.68"/>'
      : '<path d="M-400,-220 L0,0 -30,4 M0,0 L-8,-29" stroke="#ffdd66" stroke-width="9" fill="none"/>';
    frame = frame.composite([{ input: Buffer.from(`<svg width="900" height="760"><g transform="translate(${x} ${y})">${shape}</g></svg>`) }]);
  }
  if (condition === 'broadcast')
    frame = frame.resize(360).extend({ top: 80, bottom: 380 });
  const jpeg = await frame.jpeg({ quality: condition === 'clean' ? 95 : 70 }).toBuffer();
  const { data, info } = await sharp(jpeg).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  const image = { width: info.width, height: info.height, data };
  const overhead = overheadBoard(image);
  const crop = overhead ? undefined : locateBoard(image);
  const read = overhead?.observation ?? (crop && recognizeBoard(image, crop));
  const result = score(m.position, read);
  let stackResult;
  if (compareStacks) {
    const alignment = overhead ? locateBoard(image) : crop;
    try {
      stackResult = score(m.position, alignment && readStacks(image, alignment));
    }
    catch {
      stackResult = 'declined';
    }
  }
  return { jpeg, stackResult, report: { seed, finish, surface: surface.name, pair, view, condition, overlap: m.checkers.some(c => c.overlaps), bar: m.position.bar.white + m.position.bar.black, result, found: read?.checkers.length ?? 0 } };
}
