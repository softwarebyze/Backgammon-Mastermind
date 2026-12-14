import { readFile } from 'node:fs/promises';
import { checkerCropProbability } from '../../src/lib/board-vision/checker-model';

async function main() {
  const file = process.argv[2] ?? '/tmp/board-checker-training/parity.json';
  const probes = JSON.parse(await readFile(file, 'utf8')) as { patch: number[]; probability: number }[];
  const errors = probes.map(probe => Math.abs(checkerCropProbability(Float32Array.from(probe.patch)) - probe.probability));
  const maxError = Math.max(...errors);
  console.log(JSON.stringify({ probes: probes.length, maxAbsoluteError: maxError, passed: maxError < 0.00001 }));
  if (!probes.length || maxError >= 0.00001)
    process.exitCode = 1;
}
void main();
