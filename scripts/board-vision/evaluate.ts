import type { BoardCalibration } from '../../src/lib/board-vision/types';
import { Buffer } from 'node:buffer';
import { readdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import sharp from 'sharp';
import { recognizeBoard } from '../../src/lib/board-vision/recognize';

async function main() {
  const directory = resolve(process.argv[2] ?? '/tmp/board-vision');
  const results = [];
  for (const file of (await readdir(directory)).filter(n => n.endsWith('.json') && n !== 'manifest.json' && n !== 'results.json')) {
    const label = JSON.parse(await readFile(resolve(directory, file), 'utf8'));
    if (!label.position || !label.corners)
      continue;
    const { data, info } = await sharp(resolve(directory, label.image ?? file.replace('.json', '.png'))).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
    const start = performance.now();
    const observation = recognizeBoard({ width: info.width, height: info.height, data }, { corners: label.corners, barRatio: label.barRatio } as BoardCalibration);
    const wrong = label.position.points.slice(1).flatMap((expected: { count: number; player: string | null }, i: number) => {
      const actual = observation.points[i + 1]!;
      return actual.count !== expected.count || actual.player !== expected.player ? [{ point: i + 1, expected, actual }] : [];
    });
    const barCorrect = observation.bar.white === label.position.bar.white && observation.bar.black === label.position.bar.black;
    const result = { file, recoverable: label.recoverable, source: label.source, exact: wrong.length === 0 && barCorrect, correctPoints: 24 - wrong.length, barCorrect, detected: observation.checkers.length, expected: label.checkers?.length, ms: Math.round(performance.now() - start), wrong };
    results.push(result);
    console.log(file, result.exact ? 'PASS' : 'FAIL', result.detected, '/', result.expected, `${result.correctPoints}/24`, `${result.ms}ms`);
    const svg = `<svg width="${info.width}" height="${info.height}">${observation.checkers.map(c => `<ellipse cx="${c.center.x}" cy="${c.center.y}" rx="${c.radiusX}" ry="${c.radiusY}" fill="none" stroke="${c.player === 'white' ? '#00ff80' : '#ff30ff'}" stroke-width="2"/>`).join('')}</svg>`;
    await sharp(resolve(directory, label.image ?? file.replace('.json', '.png'))).composite([{ input: Buffer.from(svg) }]).png().toFile(resolve(directory, file.replace('.json', '.detected.png')));
  }
  await writeFile(resolve(directory, 'results.json'), JSON.stringify(results, null, 2));
  console.log(`Exact: ${results.filter(r => r.exact).length}/${results.length}`);
}
void main();
