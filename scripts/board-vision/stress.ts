import { evaluateCase, stressCases } from './stress-cases';

async function run() {
  const shard = Number(process.argv[2] ?? 0);
  const shards = Number(process.argv[3] ?? 1);
  const finish = process.argv[4] ?? 'polished';
  if (finish !== 'polished' && finish !== 'flat' && finish !== 'ridged')
    throw new Error('Expected polished, flat or ridged');
  if (!Number.isInteger(shard) || !Number.isInteger(shards) || shard < 0 || shard >= shards)
    throw new Error('Expected 0 <= shard < shards');
  let wrongFull = 0;
  for (const sample of stressCases(finish)) {
    if (sample.index % shards !== shard)
      continue;
    const { report } = await evaluateCase(sample);
    console.log(JSON.stringify(report));
    if (report.result === 'wrongFull')
      wrongFull++;
  }
  if (wrongFull)
    process.exitCode = 1;
}
void run();
