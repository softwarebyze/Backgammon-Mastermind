import type { Scenario, Split } from '../board-vision/positions';
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { encodeBoardField } from '../../src/lib/board-vision/board-field';
import { BOARD_VLM_PROMPT } from '../../src/lib/board-vision/vlm/prompt';
import { fixturePosition, positionKey, positionSplit, simulatePosition } from '../board-vision/positions';
import { renderSample } from '../board-vision/render';

/** Emit image/prompt/target triples for offline VLM fine-tuning. Classical CV assets stay untouched. */
async function main() {
  const { values } = parseArgs({ options: {
    out: { type: 'string', default: '/tmp/board-vision-vlm' },
    count: { type: 'string', default: '24' },
    seed: { type: 'string', default: '92001' },
    split: { type: 'string', default: 'train' },
    fixtures: { type: 'boolean', default: false },
  } });
  const count = Number(values.count);
  const seed = Number(values.seed);
  const split = values.split as Split;
  if (!Number.isInteger(count) || count < 1 || count > 100000 || !Number.isSafeInteger(seed) || !['train', 'test', 'validation'].includes(split))
    throw new Error('Use --count 1..100000 --seed INTEGER --split train|validation|test');
  const out = resolve(values.out!);
  await mkdir(out, { recursive: true });
  const seen = new Set<string>();
  const manifest: Array<{ image: string; label: string; seed: number; scenario: string; target: string; recoverable: boolean }> = [];
  let candidate = seed;
  for (let i = 0; i < count; i++) {
    let position = simulatePosition(candidate);
    while (positionSplit(position) !== split || seen.has(positionKey(position)))
      position = simulatePosition(++candidate);
    seen.add(positionKey(position));
    const scenario: Scenario = i % 10 === 8 ? 'low-contrast' : i % 10 === 9 ? 'occlusion' : 'midgame';
    const sample = await renderSample(candidate, split, scenario, position);
    const target = encodeBoardField({ points: sample.metadata.position.points, bar: sample.metadata.position.bar });
    const stem = `${split}-${String(i).padStart(5, '0')}-${candidate}`;
    const label = {
      version: 1,
      track: 'vlm-board-field',
      prompt: BOARD_VLM_PROMPT,
      target,
      image: `${stem}.png`,
      classical: sample.metadata,
    };
    await writeFile(resolve(out, `${stem}.png`), sample.png);
    await writeFile(resolve(out, `${stem}.json`), `${JSON.stringify(label, null, 2)}\n`);
    manifest.push({ image: `${stem}.png`, label: `${stem}.json`, seed: candidate, scenario, target, recoverable: sample.metadata.recoverable });
    candidate++;
  }
  if (values.fixtures) {
    const fixtures: Scenario[] = ['standard', 'bar', 'bearoff', 'tall-stack', 'low-contrast', 'occlusion'];
    for (const [i, scenario] of fixtures.entries()) {
      const sample = await renderSample(seed + i, split, scenario, fixturePosition(scenario));
      const target = encodeBoardField({ points: sample.metadata.position.points, bar: sample.metadata.position.bar });
      const stem = `fixture-${scenario}`;
      const label = {
        version: 1,
        track: 'vlm-board-field',
        prompt: BOARD_VLM_PROMPT,
        target,
        image: `${stem}.png`,
        classical: { ...sample.metadata, source: 'constructed-fixture' as const },
      };
      await writeFile(resolve(out, `${stem}.png`), sample.png);
      await writeFile(resolve(out, `${stem}.json`), `${JSON.stringify(label, null, 2)}\n`);
    }
  }
  await writeFile(resolve(out, 'manifest.json'), `${JSON.stringify({ version: 1, track: 'vlm-board-field', split, seed, count, prompt: BOARD_VLM_PROMPT, samples: manifest }, null, 2)}\n`);
  process.stdout.write(`Exported ${count} ${split} VLM samples${values.fixtures ? ' and 6 fixtures' : ''} in ${out}\n`);
}

void main().catch((error: unknown) => {
  console.error(error);
  process.exitCode = 1;
});
