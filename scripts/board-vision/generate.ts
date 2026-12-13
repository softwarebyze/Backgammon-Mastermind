import type { Scenario, Split } from './positions';
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { fixturePosition, positionKey, positionSplit, simulatePosition } from './positions';
import { renderSample } from './render';

async function main() {
  const { values } = parseArgs({ options: {
    out: { type: 'string', default: '/tmp/backgammon-vision' },
    count: { type: 'string', default: '24' },
    seed: { type: 'string', default: '4100' },
    split: { type: 'string', default: 'test' },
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
  const manifest: Array<{ image: string; label: string; seed: number; scenario: string; recoverable: boolean }> = [];
  let candidate = seed;
  for (let i = 0; i < count; i++) {
    let position = simulatePosition(candidate);
    // Identical positions have exactly one content-derived split, even across seeds.
    while (positionSplit(position) !== split || seen.has(positionKey(position)))
      position = simulatePosition(++candidate);
    seen.add(positionKey(position));
    const scenario: Scenario = i % 10 === 8 ? 'low-contrast' : i % 10 === 9 ? 'occlusion' : 'midgame';
    const sample = await renderSample(candidate, split, scenario, position);
    const stem = `${split}-${String(i).padStart(5, '0')}-${candidate}`;
    sample.metadata.image = `${stem}.png`;
    await writeFile(resolve(out, `${stem}.png`), sample.png);
    await writeFile(resolve(out, `${stem}.json`), `${JSON.stringify(sample.metadata, null, 2)}\n`);
    manifest.push({ image: `${stem}.png`, label: `${stem}.json`, seed: candidate, scenario, recoverable: sample.metadata.recoverable });
    candidate++;
  }
  if (values.fixtures) {
    const fixtures: Scenario[] = ['standard', 'bar', 'bearoff', 'tall-stack', 'low-contrast', 'occlusion'];
    for (const [i, scenario] of fixtures.entries()) {
      const sample = await renderSample(seed + i, split, scenario, fixturePosition(scenario));
      // Fixed edge cases are deliberately separate from partitioned benchmark data.
      sample.metadata.source = 'constructed-fixture';
      sample.metadata.image = `fixture-${scenario}.png`;
      await writeFile(resolve(out, sample.metadata.image), sample.png);
      await writeFile(resolve(out, `fixture-${scenario}.json`), `${JSON.stringify(sample.metadata, null, 2)}\n`);
    }
  }
  await writeFile(resolve(out, 'manifest.json'), `${JSON.stringify({ version: 1, split, seed, count, samples: manifest }, null, 2)}\n`);
  process.stdout.write(`Generated ${count} ${split} samples${values.fixtures ? ' and 6 separate edge-case fixtures' : ''} in ${out}\n`);
}
void main().catch((error: unknown) => {
  console.error(error);
  process.exitCode = 1;
});
