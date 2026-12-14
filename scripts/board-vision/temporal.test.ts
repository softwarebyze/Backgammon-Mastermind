import type { BoardObservation } from '../../src/lib/board-vision/types';
import { createPositionState } from '../../src/lib/game/create-position';
import { createObservationGate } from './temporal';

function board(): BoardObservation {
  const state = createPositionState({ useStandardSetup: true });
  return { points: state.points, bar: state.bar, checkers: [], reviewRequired: true };
}
function frame(capturedAt: number, observation = board()) {
  return { generation: 0, capturedAt, unobstructed: true, observation };
}

it('requires both independent frame timestamps and elapsed stability time', () => {
  const gate = createObservationGate();
  expect(gate.observe(frame(0)).status).toBe('settling');
  expect(gate.observe(frame(0)).status).toBe('stale');
  expect(gate.observe(frame(100)).status).toBe('settling');
  expect(gate.observe(frame(200)).status).toBe('settling');
  expect(gate.observe(frame(600)).status).toBe('stable');
});

it('rejects late results after recalibration and out-of-order captures', () => {
  const gate = createObservationGate();
  gate.observe(frame(100));
  expect(gate.observe(frame(99)).status).toBe('stale');
  const generation = gate.reset();
  expect(gate.observe(frame(5000)).status).toBe('stale');
  expect(gate.observe({ ...frame(0), generation }).status).toBe('settling');
  expect(gate.observe({ ...frame(300), generation }).status).toBe('settling');
  expect(gate.observe({ ...frame(600), generation }).status).toBe('stable');
});

it.each(['occluded', 'missing', 'invalid', 'changed', 'gap'])('breaks the observation streak on %s', (reason) => {
  const gate = createObservationGate();
  gate.observe(frame(0));
  gate.observe(frame(300));
  const seen = board();
  if (reason === 'invalid')
    seen.conflicts = [6];
  if (reason === 'changed')
    seen.points[6]!.count--;
  const at = reason === 'gap' ? 2000 : 600;
  gate.observe({ ...frame(at, seen), unobstructed: reason !== 'occluded', observation: reason === 'missing' ? null : seen });
  expect(gate.observe(frame(at + 100)).status).toBe('settling');
  expect(gate.observe(frame(at + 400)).status).toBe('settling');
  expect(gate.observe(frame(at + 700)).status).toBe('stable');
});

it('returns a detached review-required observation rather than committing anything', () => {
  const gate = createObservationGate();
  const seen = board();
  gate.observe(frame(0, seen));
  gate.observe(frame(300, seen));
  const result = gate.observe(frame(600, seen));
  expect(result.status).toBe('stable');
  if (result.status !== 'stable')
    throw new Error('Expected stable observation');
  seen.points[6]!.count = 0;
  seen.bar.white = 10;
  expect(result.observation.points[6]!.count).toBe(5);
  expect(result.observation.bar.white).toBe(0);
  expect(result.reviewRequired).toBe(true);
});
