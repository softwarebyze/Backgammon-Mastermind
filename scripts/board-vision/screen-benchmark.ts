// End-to-end evaluation on full, independently rendered app screenshots.
// Positive counts are white, negative counts are black. Point order is 1–24.
import path from 'node:path';
import sharp from 'sharp';
import { locateBoard } from '../../src/lib/board-vision/locate-board';
import { recognizeBoard } from '../../src/lib/board-vision/recognize';

const standard = { 1: -2, 6: 5, 8: 3, 12: -5, 13: 5, 17: -3, 19: -5, 24: 2 };
const money = { 1: -2, 4: 2, 6: 4, 8: 3, 12: -4, 13: 4, 17: -3, 19: -4, 20: 2, 21: -2 };
const fixtures: { file: string; points?: Record<number, number> }[] = [
  { file: 'iphone-69-01-vs-computer.png', points: standard },
  { file: 'iphone-69-04-match-cube.png', points: money },
  { file: 'ipad-13-05-position.png', points: money },
  { file: 'iphone-69-03-lesson-hitting.png', points: { 5: -1, 8: 1 } },
  { file: 'iphone-69-02-tutor.png' },
  { file: 'iphone-69-07-learn-hub.png' },
];

async function main() {
  for (const { file, points } of fixtures) {
    const source = path.resolve('docs/marketing/app-store-screenshots/raw/en-US', file);
    const { data, info } = await sharp(source).resize({ width: 1000, height: 1000, fit: 'inside', withoutEnlargement: true }).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
    const image = { width: info.width, height: info.height, data };
    const calibration = locateBoard(image);
    if (!calibration || !points) {
      if (calibration || points)
        process.exitCode = 1;
      console.log(file, calibration ? 'unexpected board' : points ? 'manual alignment required' : 'correctly declined');
      continue;
    }
    const board = recognizeBoard(image, calibration);
    const wrong = board.points.flatMap(({ player, count }, point) => {
      const actual = player === 'black' ? -count : count;
      return point && actual !== (points[point] ?? 0) ? [point] : [];
    });
    const exact = !wrong.length && !board.bar.black && !board.bar.white && !board.conflicts?.length;
    if (!exact)
      process.exitCode = 1;
    console.log(file, exact ? 'exact' : 'needs correction', { incorrectPoints: wrong, bar: board.bar });
  }
}

void main();
