import type { BoardObservation } from '../../src/lib/board-vision/types';
import { validObservation } from './reconcile';

/** Research gate only. The caller must supply actual occlusion/quality evidence. */
export function createObservationGate(options = { frames: 3, spanMs: 600, maxGapMs: 1200 }) {
  if (!Number.isInteger(options.frames) || options.frames < 2 || !Number.isFinite(options.spanMs) || options.spanMs <= 0 || !Number.isFinite(options.maxGapMs) || options.maxGapMs <= 0)
    throw new Error('Invalid stability thresholds');
  let generation = 0;
  let lastTimestamp = -Infinity;
  let signature = '';
  let firstTimestamp = 0;
  let frames = 0;
  function clearCandidate() {
    signature = '';
    frames = 0;
  }
  return {
    /** Call on camera restart, board recalibration, or starting a new roll. */
    reset() {
      generation++;
      lastTimestamp = -Infinity;
      clearCandidate();
      return generation;
    },
    observe(input: { generation: number; capturedAt: number; unobstructed: boolean; observation: BoardObservation | null }) {
      const { capturedAt, observation } = input;
      if (input.generation !== generation || !Number.isFinite(capturedAt) || capturedAt <= lastTimestamp)
        return { status: 'stale' as const };
      if (capturedAt - lastTimestamp > options.maxGapMs)
        clearCandidate();
      lastTimestamp = capturedAt;
      if (!input.unobstructed || !observation || !validObservation(observation)) {
        clearCandidate();
        return { status: 'unusable' as const };
      }
      const nextSignature = JSON.stringify([observation.points.map(({ player, count }) => [player, count]), observation.bar.white, observation.bar.black]);
      if (nextSignature !== signature) {
        clearCandidate();
        signature = nextSignature;
        firstTimestamp = capturedAt;
      }
      frames = Math.min(frames + 1, options.frames);
      if (frames < options.frames || capturedAt - firstTimestamp < options.spanMs)
        return { status: 'settling' as const };
      // Detach retained observations from mutable camera/detector buffers.
      const stable: BoardObservation = {
        ...observation,
        points: observation.points.map(p => ({ ...p })),
        bar: { ...observation.bar },
        conflicts: [...(observation.conflicts ?? [])],
        checkers: observation.checkers.map(c => ({ ...c, center: { ...c.center } })),
      };
      return { status: 'stable' as const, observation: stable, reviewRequired: true as const };
    },
  };
}
