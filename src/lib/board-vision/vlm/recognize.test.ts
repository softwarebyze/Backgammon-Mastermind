import type { BoardCalibration } from '../types';
import { createInitialState } from '@/lib/game/constants';
import { encodeBoardField } from '../board-field';
import { recognizeBoardVlm, VlmInvalidReadingError, VlmUnavailableError } from './recognize';
import { setBoardVlmRuntime } from './runtime';

const calibration: BoardCalibration = {
  corners: [{ x: 0, y: 0 }, { x: 99, y: 0 }, { x: 99, y: 99 }, { x: 0, y: 99 }],
  barRatio: 0.08,
};
const image = { width: 100, height: 100, data: new Uint8Array(100 * 100 * 4) };
const opening = encodeBoardField({
  points: createInitialState('vs-human').points,
  bar: createInitialState('vs-human').bar,
});

afterEach(() => setBoardVlmRuntime(null));

it('reads through a registered offline runtime', async () => {
  setBoardVlmRuntime({
    status: () => ({ available: true, modelId: 'test-stub' }),
    complete: async () => opening,
  });
  const observation = await recognizeBoardVlm(image, calibration);
  expect(observation.points[24]).toEqual({ player: 'white', count: 2 });
  expect(observation.reviewRequired).toBe(true);
});

it('fails closed when no runtime is installed', async () => {
  await expect(recognizeBoardVlm(image, calibration)).rejects.toBeInstanceOf(VlmUnavailableError);
});

it('rejects illegal model text', async () => {
  setBoardVlmRuntime({
    status: () => ({ available: true, modelId: 'test-stub' }),
    complete: async () => '--------------------------',
  });
  await expect(recognizeBoardVlm(image, calibration)).rejects.toBeInstanceOf(VlmInvalidReadingError);
});
