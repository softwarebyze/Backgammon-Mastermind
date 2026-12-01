import type { BoardObservation } from '../../src/lib/board-vision/types';
import type { GameState, Move } from '../../src/lib/game/types';
import { writeFile } from 'node:fs/promises';
import sharp from 'sharp';
import { recognizeBoard } from '../../src/lib/board-vision/recognize';
import { createPositionState } from '../../src/lib/game/create-position';
import { applyDiceRoll, applyMove, getLegalMoves, passTurn } from '../../src/lib/game/moves';
import { random } from './geometry';
import { simulatePosition } from './positions';
import { reconcileObservedTurn } from './reconcile';
import { renderSample } from './render';
import { createObservationGate } from './temporal';

function boardObservation(state: GameState): BoardObservation {
  return { points: state.points, bar: state.bar, checkers: [], reviewRequired: true };
}

async function observeRenderedBoard(seed: number, state: GameState) {
  const rendered = await renderSample(seed, 'test', 'midgame', state);
  const { corners, barRatio, recoverable } = rendered.metadata;
  const gate = createObservationGate();
  let stable: BoardObservation | undefined;
  let latest: BoardObservation | undefined;
  // Re-encode each image independently to exercise small compression changes.
  // This does not simulate movement, camera jitter, or detect occlusion.
  for (const [index, quality] of [94, 89, 96].entries()) {
    const jpeg = await sharp(rendered.png).jpeg({ quality }).toBuffer();
    const { data, info } = await sharp(jpeg).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
    latest = recognizeBoard({ width: info.width, height: info.height, data }, { corners, barRatio });
    const result = gate.observe({ generation: 0, capturedAt: index * 300, unobstructed: true, observation: latest });
    if (result.status === 'stable')
      stable = result.observation;
  }
  return { latest: latest!, stable, recoverable };
}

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
    const intermediate: GameState[] = [];
    while (after.phase === 'moving') {
      const legal = getLegalMoves(after);
      const move = legal[Math.floor(rng() * legal.length)]!;
      moves.push(move);
      after = applyMove(after, move);
      if (after.phase === 'moving')
        intermediate.push(after);
    }
    if (after.phase === 'no-move')
      after = passTurn(after);
    const truth = boardObservation(after);
    const clean = reconcileObservedTurn({ before, dice, observation: truth });
    const cleanTimeline = reconcileObservedTurn({ before, dice, observation: truth, checkpoints: intermediate.map(boardObservation) });
    const seen = await observeRenderedBoard(seed, after);
    const inferred = reconcileObservedTurn({ before, dice, observation: seen.latest });
    const checkpoints: BoardObservation[] = [];
    if (seen.stable) {
      for (const position of intermediate) {
        const frame = await observeRenderedBoard(seed, position);
        if (frame.stable)
          checkpoints.push(frame.stable);
      }
    }
    const timeline = seen.stable && reconcileObservedTurn({ before, dice, observation: seen.stable, checkpoints });
    const key = (sequence: Move[]) => JSON.stringify(sequence.map(m => [m.from, m.to, m.die]));
    const result = {
      seed,
      dice,
      recoverable: seen.recoverable,
      actualMoves: moves,
      truthStatus: clean.status,
      imageStatus: inferred.status,
      truthContainsActualPath: clean.candidates.some(c => key(c.moves) === key(moves)),
      imageContainsActualPath: inferred.candidates.some(c => key(c.moves) === key(moves)),
      imageCandidateCount: inferred.candidates.length,
      truthTimelineStatus: cleanTimeline.status,
      imageTimelineStatus: timeline ? timeline.status : 'unstable-final',
      imageTimelineContainsActualPath: !!timeline && timeline.candidates.some(c => key(c.moves) === key(moves)),
      stableCheckpoints: checkpoints.length,
      nodes: inferred.nodes,
    };
    results.push(result);
    console.log(seed, result.truthStatus, result.imageStatus, result.imageContainsActualPath);
  }
  await writeFile(output, `${JSON.stringify({ seed: 92000, count: results.length, assumptions: ['known roll', 'confirmed turn boundary', 'known board corners', 'no camera/video capture'], results }, null, 2)}\n`);
}
void main();
