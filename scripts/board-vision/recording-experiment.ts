import type { BoardObservation } from '../../src/lib/board-vision/types';
import type { Move } from '../../src/lib/game/types';
import { writeFile } from 'node:fs/promises';
import sharp from 'sharp';
import { recognizeBoard } from '../../src/lib/board-vision/recognize';
import { createPositionState } from '../../src/lib/game/create-position';
import { applyDiceRoll, applyMove, getLegalMoves, passTurn } from '../../src/lib/game/moves';
import { random } from './geometry';
import { simulatePosition } from './positions';
import { reconcileObservedTurn } from './reconcile';
import { renderSample } from './render';

/** End-to-end simulation for the recording research path, not a camera recorder. */
async function main() {
  const output = process.argv[2] ?? '/tmp/board-recording-experiment.json';
  const results = [];
  for (let index = 0; index < 12; index++) {
    const seed = 92000 + index;
    const rng = random(seed);
    const p = simulatePosition(seed);
    const before = { ...createPositionState({ currentPlayer: p.currentPlayer, mode: 'vs-human' }), points: p.points, bar: p.bar, borneOff: p.borneOff };
    const dice: [number, number] = [1 + Math.floor(rng() * 6), 1 + Math.floor(rng() * 6)];
    let after = applyDiceRoll(before, dice);
    const moves: Move[] = [];
    while (after.phase === 'moving') {
      const legal = getLegalMoves(after);
      const move = legal[Math.floor(rng() * legal.length)]!;
      moves.push(move);
      after = applyMove(after, move);
    }
    if (after.phase === 'no-move')
      after = passTurn(after);
    const truth: BoardObservation = { points: after.points, bar: after.bar, checkers: [], reviewRequired: true };
    const clean = reconcileObservedTurn({ before, dice, observation: truth });
    const rendered = await renderSample(seed, 'test', 'midgame', after);
    const { data, info } = await sharp(rendered.png).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
    const seen = recognizeBoard({ width: info.width, height: info.height, data }, { corners: rendered.metadata.corners, barRatio: rendered.metadata.barRatio });
    const inferred = reconcileObservedTurn({ before, dice, observation: seen });
    const key = (sequence: Move[]) => JSON.stringify(sequence.map(m => [m.from, m.to, m.die]));
    const result = {
      seed,
      dice,
      recoverable: rendered.metadata.recoverable,
      actualMoves: moves,
      truthStatus: clean.status,
      imageStatus: inferred.status,
      truthContainsActualPath: clean.candidates.some(c => key(c.moves) === key(moves)),
      imageContainsActualPath: inferred.candidates.some(c => key(c.moves) === key(moves)),
      imageCandidateCount: inferred.candidates.length,
      nodes: inferred.nodes,
    };
    results.push(result);
    console.log(seed, result.truthStatus, result.imageStatus, result.imageContainsActualPath);
  }
  await writeFile(output, `${JSON.stringify({ seed: 92000, count: results.length, assumptions: ['known roll', 'confirmed turn boundary', 'known board corners', 'no camera/video capture'], results }, null, 2)}\n`);
}
void main();
