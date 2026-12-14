// Parity check: standalone TS port versus Python reference outputs
// from parity_reference.py. Run with Node type stripping, no build:
//   node parity-check.ts
// (Node 22.6+ needs --experimental-strip-types; Node 23.6+ and 24
// strip erasable types by default. No tsc or npm install needed.)
// Exits nonzero when any tolerance or agreement check fails.
// Tolerances: feature bytes byte-identical (float32 standardization
// emulation); logits and probabilities within the float32/float64
// accumulation gap stated below (observed max logit diff 4.6e-6,
// tolerance about 4x that); counts, flags, tiers, decline, and
// escalation exact.
// No em dashes.

import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  analyzeBoard,
  applyTemperature,
  extractFeatures,
  forwardStripLogits,
  predictProbsRaw,
  prepareWeights,
  probsToLabelSpace,
} from './board-vision-v14.ts';
import type { CornerMode, WeightsJson } from './board-vision-v14.ts';

const HERE = dirname(fileURLToPath(import.meta.url));

const TOL = {
  featMaxAbs: 0,
  featExactRateMin: 1,
  logitMaxAbs: 2e-5,
  probMaxAbs: 5e-6,
  chosenMaxAbs: 5e-6,
  marginMaxAbs: 5e-6,
};

interface RefFlag {
  strip: number;
  tier: string;
  queueRank: number;
}
interface RefBoard {
  cornerMode: CornerMode;
  positiveIsLighter: boolean;
  pointLogits: number[][];
  barLogits: number[][];
  probsLabel: number[][];
  counts: number[];
  chosenProb: number[];
  flags: RefFlag[];
  tiers: Array<string | null>;
  barEscalated: boolean;
  barMargin: number;
  barDecodedNetProb: number;
  minChosenProb: number;
  declined: boolean;
  declineReasons: string[];
}

const weights = prepareWeights(
  JSON.parse(readFileSync(join(HERE, 'weights-v14.json'), 'utf8')) as WeightsJson,
);
const reference = JSON.parse(
  readFileSync(join(HERE, 'parity-reference.json'), 'utf8'),
) as { nBoards: number; boards: RefBoard[] };
const inputs = gunzipSync(readFileSync(join(HERE, 'parity-inputs.bin.gz')));
const refFeats = gunzipSync(readFileSync(join(HERE, 'parity-feats.bin.gz')));
const BOARD_BYTES = 270 * 360 * 3;
const FEAT_BYTES = 28 * 1008;
if (inputs.length !== reference.nBoards * BOARD_BYTES) {
  throw new Error(`inputs size ${inputs.length}`);
}
if (refFeats.length !== reference.nBoards * FEAT_BYTES) {
  throw new Error(`feats size ${refFeats.length}`);
}

let featExact = 0;
let featTotal = 0;
let featMaxAbs = 0;
let logitMaxAbs = 0;
let probMaxAbs = 0;
let chosenMaxAbs = 0;
let marginMaxAbs = 0;
let argmaxAgree = 0;
let argmaxTotal = 0;
let countAgreeBoards = 0;
let countAgreeStrips = 0;
let flagAgreeBoards = 0;
let declineAgree = 0;
let escalateAgree = 0;
const failures: string[] = [];
const t0 = Date.now();

for (let i = 0; i < reference.nBoards; i++) {
  const ref = reference.boards[i];
  const rgb = new Uint8Array(
    inputs.buffer,
    inputs.byteOffset + i * BOARD_BYTES,
    BOARD_BYTES,
  );
  const feats = extractFeatures(rgb);
  for (let j = 0; j < FEAT_BYTES; j++) {
    const d = Math.abs(feats[j] - refFeats[i * FEAT_BYTES + j]);
    if (d === 0) featExact++;
    if (d > featMaxAbs) featMaxAbs = d;
    featTotal++;
  }
  // Logits, point head all strips and bar head strips 24/25.
  const logits = new Float64Array(17);
  const checkLogits = (head: 'point' | 'bar', strip: number, row: number[]) => {
    forwardStripLogits(weights[head], feats, strip, logits);
    let tsArg = 0;
    let refArg = 0;
    for (let c = 0; c < 17; c++) {
      const d = Math.abs(logits[c] - row[c]);
      if (d > logitMaxAbs) logitMaxAbs = d;
      if (logits[c] > logits[tsArg]) tsArg = c;
      if (row[c] > row[refArg]) refArg = c;
    }
    argmaxTotal++;
    if (tsArg === refArg) argmaxAgree++;
    else failures.push(`board ${i} ${head} strip ${strip} argmax ${tsArg} vs ${refArg}`);
  };
  for (let s = 0; s < 28; s++) checkLogits('point', s, ref.pointLogits[s]);
  checkLogits('bar', 24, ref.barLogits[0]);
  checkLogits('bar', 25, ref.barLogits[1]);
  // Tempered label-space probabilities.
  const probsLabel = probsToLabelSpace(
    applyTemperature(predictProbsRaw(weights, feats)),
    ref.positiveIsLighter,
  );
  for (let s = 0; s < 28; s++) {
    for (let c = 0; c < 17; c++) {
      const d = Math.abs(probsLabel[s * 17 + c] - ref.probsLabel[s][c]);
      if (d > probMaxAbs) probMaxAbs = d;
    }
  }
  // Full assembled result.
  const result = analyzeBoard(weights, rgb, {
    cornerMode: ref.cornerMode,
    positiveIsLighter: ref.positiveIsLighter,
  });
  let boardCountsOk = true;
  for (let s = 0; s < 28; s++) {
    if (result.counts[s] === ref.counts[s]) countAgreeStrips++;
    else {
      boardCountsOk = false;
      failures.push(
        `board ${i} strip ${s} count ${result.counts[s]} vs ${ref.counts[s]}`,
      );
    }
    const d = Math.abs(result.confidence[s] - ref.chosenProb[s]);
    if (d > chosenMaxAbs) chosenMaxAbs = d;
  }
  if (boardCountsOk) countAgreeBoards++;
  const flagsOk =
    result.flags.length === ref.flags.length &&
    result.flags.every(
      (f, k) =>
        f.strip === ref.flags[k].strip &&
        f.tier === ref.flags[k].tier &&
        f.queueRank === ref.flags[k].queueRank,
    ) &&
    result.strips.every((s, k) => s.flagTier === ref.tiers[k]);
  if (flagsOk) flagAgreeBoards++;
  else failures.push(`board ${i} flags differ`);
  if (
    result.declined === ref.declined &&
    JSON.stringify(result.declineReasons) === JSON.stringify(ref.declineReasons)
  ) {
    declineAgree++;
  } else {
    failures.push(`board ${i} decline differs`);
  }
  if (result.barEscalated === ref.barEscalated) escalateAgree++;
  else failures.push(`board ${i} bar escalation differs`);
  marginMaxAbs = Math.max(
    marginMaxAbs,
    Math.abs(result.barMargin - ref.barMargin),
    Math.abs(result.barDecodedNetProb - ref.barDecodedNetProb),
    Math.abs(result.minChosenProb - ref.minChosenProb),
  );
}

const elapsedMs = Date.now() - t0;
const featExactRate = featExact / featTotal;
const checks: Array<[string, boolean]> = [
  ['feat max abs', featMaxAbs <= TOL.featMaxAbs],
  ['feat exact rate', featExactRate >= TOL.featExactRateMin],
  ['logit max abs', logitMaxAbs <= TOL.logitMaxAbs],
  ['prob max abs', probMaxAbs <= TOL.probMaxAbs],
  ['chosen max abs', chosenMaxAbs <= TOL.chosenMaxAbs],
  ['margin max abs', marginMaxAbs <= TOL.marginMaxAbs],
  ['argmax agreement', argmaxAgree === argmaxTotal],
  ['count board agreement', countAgreeBoards === reference.nBoards],
  ['flag board agreement', flagAgreeBoards === reference.nBoards],
  ['decline agreement', declineAgree === reference.nBoards],
  ['escalation agreement', escalateAgree === reference.nBoards],
];
const summary = {
  boards: reference.nBoards,
  tolerances: TOL,
  featExactRate,
  featMaxAbs,
  logitMaxAbs,
  probMaxAbs,
  chosenMaxAbs,
  marginMaxAbs,
  argmax: `${argmaxAgree}/${argmaxTotal}`,
  countBoards: `${countAgreeBoards}/${reference.nBoards}`,
  countStrips: `${countAgreeStrips}/${reference.nBoards * 28}`,
  flagBoards: `${flagAgreeBoards}/${reference.nBoards}`,
  declineBoards: `${declineAgree}/${reference.nBoards}`,
  escalationBoards: `${escalateAgree}/${reference.nBoards}`,
  elapsedMs,
  msPerBoardFullPipelinePlusLogits: elapsedMs / reference.nBoards,
  failures: failures.slice(0, 20),
  pass: checks.every(([, ok]) => ok),
};
console.log(JSON.stringify(summary, null, 2));
for (const [name, ok] of checks) {
  if (!ok) console.error(`FAIL ${name}`);
}
process.exit(summary.pass ? 0 : 1);
