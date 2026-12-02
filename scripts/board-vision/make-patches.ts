/* eslint-disable max-params -- renderer and crop helpers take explicit geometric coordinates */
import type { Split } from './positions';
import { Buffer } from 'node:buffer';
import { mkdir, writeFile } from 'node:fs/promises';
import sharp from 'sharp';
import { checkerCrop } from '../../src/lib/board-vision/checker-model';
import { rectifyBoard } from '../../src/lib/board-vision/geometry';
import { inverse, project, random, squareToQuad } from './geometry';
import { positionKey, positionSplit, simulatePosition } from './positions';
import { renderSample } from './render';

async function main() {
  const out = process.argv[2] ?? '/tmp/board-checker-training';
  const boards = Number(process.argv[3] ?? 200);
  await mkdir(out, { recursive: true });
  for (const split of ['train', 'validation', 'test'] as Split[]) {
    const samples: Float32Array[] = [];
    const labels: number[] = [];
    const count = split === 'train' ? boards : Math.ceil(boards / 4);
    const base = split === 'train' ? 50000 : split === 'validation' ? 70000 : 90000;
    let seed = base;
    const seen = new Set<string>();
    for (let i = 0; i < count; i++) {
      let position = simulatePosition(seed);
      while (positionSplit(position) !== split || seen.has(positionKey(position))) position = simulatePosition(++seed);
      seen.add(positionKey(position));
      const rng = random(seed);
      const { png, metadata } = await renderSample(seed++, split, i % 7 === 0 ? 'low-contrast' : 'midgame', position);
      const { data, info } = await sharp(png).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
      const image = rectifyBoard({ data, width: info.width, height: info.height }, metadata.corners);
      const transform = inverse(squareToQuad(metadata.corners));
      const circles = metadata.checkers.filter(c => c.visible).map((c) => {
        const center = project(transform, c.center);
        const edge = project(transform, { x: c.center.x + c.radiusX, y: c.center.y });
        const rx = Math.abs(edge.x - center.x) * 599;
        return { x: center.x * 599, y: center.y * 499, rx, ry: rx * metadata.boardAspect * 499 / 599, overlaps: c.overlaps };
      });
      const add = (x: number, y: number, rx: number, ry: number, label: number) => {
        samples.push(checkerCrop(image, x, y, rx, ry));
        labels.push(label);
      };
      for (const c of circles) {
        for (let jitter = 0; jitter < 2; jitter++) {
          add(c.x + (rng() - 0.5) * 4, c.y + (rng() - 0.5) * 4, c.rx * (0.9 + rng() * 0.2), c.ry * (0.9 + rng() * 0.2), 1);
        }
      }
      for (let n = 0; n < 100; n++) {
        const col = Math.floor(rng() * 13);
        const x = col === 12 ? 300 : (col + 0.5) * 46 + (col >= 6 ? 48 : 0);
        const y = 15 + rng() * 470;
        if (circles.some(c => Math.hypot((x - c.x) / c.rx, (y - c.y) / c.ry) < 1.15))
          continue;
        add(x, y, 17 + rng() * 6, 15 + rng() * 17, 0);
      }
      if ((i + 1) % 25 === 0)
        console.log(split, i + 1, '/', count, samples.length);
    }
    const features = new Float32Array(samples.length * 576);
    samples.forEach((sample, index) => features.set(sample, index * 576));
    await writeFile(`${out}/${split}.f32`, Buffer.from(features.buffer));
    await writeFile(`${out}/${split}.labels`, Buffer.from(labels));
    console.log(split, 'saved', samples.length, 'crops');
  }
}
void main();
