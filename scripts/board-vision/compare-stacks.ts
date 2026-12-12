import { evaluateCase, stressCases } from './stress-cases';

async function main() {
  const offset = Number(process.argv[2] ?? 0);
  if (!Number.isInteger(offset) || offset < 0 || offset >= 13)
    throw new Error('Use an offset from 0 to 12');
  const results: Record<string, Record<string, number>> = {};
  for (const sample of stressCases('polished')) {
    // Systematic sample across all seven surfaces, six variants per board.
    if (sample.index % 13 !== offset)
      continue;
    const { report, stackResult } = await evaluateCase(sample, true);
    for (const condition of ['all', report.condition]) {
      for (const [reader, result] of [['classic', report.result], ['stack', stackResult!]]) {
        const row = results[`${condition} ${reader}`] ??= { exact: 0, declined: 0, wrongFull: 0, wrong: 0, conflict: 0 };
        row[result] += 1;
      }
    }
  }
  console.table(results);
}

void main();
