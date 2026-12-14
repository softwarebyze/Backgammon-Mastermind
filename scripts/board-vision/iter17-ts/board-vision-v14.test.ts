// Unit tests for the standalone v14 port. Run: node --test
// board-vision-v14.test.ts (Node 22+ type stripping; no deps).
// Parity against Python lives in parity-check.ts. No em dashes.

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import {
  FLAG_CUTS,
  analyzeBoard,
  applyTemperature,
  assignFlags,
  decodeBarDp,
  extractFeatures,
  prepareWeights,
  probsToLabelSpace,
} from './board-vision-v14.ts';
import type { WeightsJson } from './board-vision-v14.ts';

const HERE = dirname(fileURLToPath(import.meta.url));

function peakedProbs(peaks: Record<number, [number, number]>): Float64Array {
  // 28x17, each row uniform except an optional peak count/prob.
  const probs = new Float64Array(28 * 17).fill(0.001);
  for (let s = 0; s < 28; s++) {
    const peak = peaks[s];
    if (peak) probs[s * 17 + peak[0] + 8] = peak[1];
    let sum = 0;
    for (let c = 0; c < 17; c++) sum += probs[s * 17 + c];
    for (let c = 0; c < 17; c++) probs[s * 17 + c] /= sum;
  }
  return probs;
}

test('flag cuts are the iter16 candidate pair', () => {
  assert.deepEqual(FLAG_CUTS.manual, {
    priority: 0.53,
    needsCheck: 0.79,
    barEscalation: 0.38,
  });
  assert.deepEqual(FLAG_CUTS.auto, {
    priority: 0.5,
    needsCheck: 0.81,
    barEscalation: 0.35,
  });
});

test('assignFlags tiers, bar always flagged, escalation to priority', () => {
  const chosen = new Array(28).fill(0.95);
  chosen[0] = 0.4; // priority manual
  chosen[1] = 0.6; // needs-check manual
  chosen[2] = 0.8; // unflagged manual, needs-check auto
  const manual = assignFlags(chosen, 0.9, 'manual');
  assert.equal(manual.barEscalated, false);
  assert.equal(manual.tiers[0], 'priority-check');
  assert.equal(manual.tiers[1], 'needs-check');
  assert.equal(manual.tiers[2], null);
  assert.equal(manual.tiers[24], 'needs-check');
  assert.equal(manual.tiers[25], 'needs-check');
  assert.equal(manual.flags[0].strip, 0);
  assert.equal(manual.flags[0].queueRank, 0);
  const auto = assignFlags(chosen, 0.9, 'auto');
  assert.equal(auto.tiers[2], 'needs-check');
  const escalated = assignFlags(chosen, 0.3, 'manual');
  assert.equal(escalated.barEscalated, true);
  assert.equal(escalated.tiers[24], 'priority-check');
  assert.equal(escalated.tiers[25], 'priority-check');
});

test('decodeBarDp respects totals and single signed bar observation', () => {
  // Strip 0 wants +15 (clamped by class range to +8 peak), bar wants
  // net +2. Totals cap each side at 15, borne off is slack.
  const probs = peakedProbs({ 0: [8, 0.99], 24: [2, 0.99], 25: [2, 0.99] });
  const { counts, chosenProb } = decodeBarDp(probs);
  assert.equal(counts[0], 8);
  assert.equal(counts[24], 2);
  assert.equal(counts[25], 0);
  assert.equal(counts[26], 15 - 8 - 2);
  // No negative checkers read, so all 15 are borne-off slack.
  assert.equal(counts[27], -15);
  assert.equal(chosenProb[26], 1.0);
  assert.equal(chosenProb[27], 1.0);
});

test('decodeBarDp pair gamma suppresses matched bar pairs', () => {
  // Bimodal bar q(+1)=q(-1) with q(0) tiny: single-observation DP
  // must not read both sides on the bar.
  const probs = peakedProbs({});
  const q = new Float64Array(17).fill(0.001);
  q[8] = 0.01;
  q[9] = 0.49;
  q[7] = 0.49;
  let sum = 0;
  for (const v of q) sum += v;
  for (let s of [24, 25]) {
    for (let c = 0; c < 17; c++) probs[s * 17 + c] = q[c] / sum;
  }
  const { counts } = decodeBarDp(probs);
  assert.ok(!(counts[24] > 0 && counts[25] < 0), JSON.stringify(counts));
});

test('probsToLabelSpace sign flip swaps bar and tray pairs', () => {
  const probs = peakedProbs({ 0: [3, 0.9], 24: [2, 0.9], 26: [5, 0.9] });
  const same = probsToLabelSpace(probs, true);
  assert.deepEqual([...same], [...probs]);
  const flipped = probsToLabelSpace(probs, false);
  const argmax = (row: number) => {
    let best = 0;
    for (let c = 1; c < 17; c++) {
      if (flipped[row * 17 + c] > flipped[row * 17 + best]) best = c;
    }
    return best - 8;
  };
  assert.equal(argmax(0), -3);
  assert.equal(argmax(25), -2); // bar positive peak moves to strip 25
  assert.equal(argmax(27), -5); // tray positive peak moves to strip 27
});

test('temperature softens and renormalizes', () => {
  const probs = peakedProbs({ 0: [0, 0.99] });
  const tempered = applyTemperature(probs);
  let sum = 0;
  for (let c = 0; c < 17; c++) sum += tempered[c];
  assert.ok(Math.abs(sum - 1) < 1e-12);
  assert.ok(tempered[8] < probs[8]);
});

test('extractFeatures shape, bar mask, and input validation', () => {
  const rgb = new Uint8Array(270 * 360 * 3).fill(200);
  const feats = extractFeatures(rgb);
  assert.equal(feats.length, 28 * 1008);
  for (const s of [24, 25]) {
    for (const fx of [0, 1, 2, 9, 10, 11]) {
      const o = (s * 28 * 12 + fx) * 3;
      assert.equal(feats[o], 128);
      assert.equal(feats[o + 1], 128);
      assert.equal(feats[o + 2], 128);
    }
  }
  assert.throws(() => extractFeatures(new Uint8Array(10)));
});

test('analyzeBoard on a blank board declines into review', () => {
  const weights = prepareWeights(
    JSON.parse(
      readFileSync(join(HERE, 'weights-v14.json'), 'utf8'),
    ) as WeightsJson,
  );
  const rgb = new Uint8Array(270 * 360 * 3).fill(128);
  const result = analyzeBoard(weights, rgb);
  assert.equal(result.readerId, 'strip-v14-bardp');
  assert.equal(result.counts.length, 28);
  assert.equal(result.confidence.length, 28);
  assert.equal(result.strips.length, 26);
  assert.equal(result.reviewRequired, true);
  assert.equal(result.barReviewRequired, true);
  assert.equal(result.declined, true);
  assert.ok(result.flags.some((f) => f.strip === 24));
  assert.ok(result.flags.some((f) => f.strip === 25));
  const posTotal =
    result.counts.reduce((a, c, i) => a + (i < 24 && c > 0 ? c : 0), 0) +
    result.counts[24] +
    result.counts[26];
  const negTotal =
    result.counts.reduce((a, c, i) => a + (i < 24 && c < 0 ? -c : 0), 0) -
    result.counts[25] -
    result.counts[27];
  assert.equal(posTotal, 15);
  assert.equal(negTotal, 15);
});
