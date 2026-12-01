import type { BoardObservation } from '../../src/lib/board-vision/types';
import type { GameState, Move } from '../../src/lib/game/types';
import { applyDiceRoll, applyMove, getLegalMoves, passTurn } from '../../src/lib/game/moves';

function sameBoard(state: GameState, observation: BoardObservation): boolean {
  return state.bar.white === observation.bar.white && state.bar.black === observation.bar.black
    && state.points.slice(1).every((point, index) => {
      const seen = observation.points[index + 1]!;
      return point.count === seen.count && point.player === seen.player;
    });
}

/**
 * Recording experiment: reconcile an explicitly completed turn with a KNOWN roll.
 * Off counts come from legal play, never missing image detections. Every outcome
 * still requires review: legal consistency cannot prove a photograph was read correctly.
 */
export function reconcileObservedTurn(input: {
  before: GameState;
  dice: [number, number];
  observation: BoardObservation;
  maxNodes?: number;
}) {
  const { before, dice, observation, maxNodes = 20000 } = input;
  if (before.phase !== 'rolling' || before.winner || before.match?.pendingOffer || before.match?.result)
    throw new Error('A confirmed position awaiting a roll is required');
  if (dice.length !== 2 || !dice.every(die => Number.isInteger(die) && die >= 1 && die <= 6))
    throw new Error('A known valid roll is required');
  if (!Number.isInteger(maxNodes) || maxNodes < 1 || maxNodes > 100000)
    throw new Error('Invalid search budget');
  const totals = { ...observation.bar };
  const validPoint = observation.points.length === 25 && observation.points.every((p, i) => {
    if (!Number.isInteger(p.count) || p.count < 0 || p.count > 15 || (p.count === 0 ? p.player !== null : p.player !== 'white' && p.player !== 'black'))
      return false;
    if (i === 0)
      return p.count === 0;
    if (p.player)
      totals[p.player] += p.count;
    return true;
  });
  if (!validPoint || observation.conflicts?.length || !Object.values(observation.bar).every(n => Number.isInteger(n) && n >= 0 && n <= 15) || totals.white > 15 || totals.black > 15)
    return { status: 'invalid-observation' as const, candidates: [], nodes: 0, reviewRequired: true as const };
  const rolled = applyDiceRoll(before, dice);
  const candidates: { moves: Move[]; after: GameState }[] = [];
  let nodes = 0;
  let exhausted = false;
  function visit(state: GameState, moves: Move[]) {
    if (++nodes > maxNodes) {
      exhausted = true;
      return;
    }
    if (state.phase === 'no-move') {
      if (sameBoard(state, observation))
        candidates.push({ moves, after: passTurn(state) });
      return;
    }
    if (state.phase !== 'moving') {
      if (sameBoard(state, observation))
        candidates.push({ moves, after: state });
      return;
    }
    for (const move of getLegalMoves(state)) {
      visit(applyMove(state, move), [...moves, move]);
      if (exhausted)
        return;
    }
  }
  visit(rolled, []);
  // Even one matching path is not unique when the rest of the search was cut off.
  const status = exhausted ? 'search-limit' : candidates.length === 0 ? 'no-legal-match' : candidates.length === 1 ? 'unique' : 'ambiguous';
  return { status, candidates, nodes, reviewRequired: true as const };
}
