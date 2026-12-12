import type { BoardCalibration } from './types';
import { recognizeWithReader } from './reader';
import { recognizeBoard } from './recognize';
import { recognizeBoardVlm } from './vlm/recognize';

jest.mock('./recognize', () => ({ recognizeBoard: jest.fn() }));
jest.mock('./vlm/recognize', () => ({ recognizeBoardVlm: jest.fn() }));

const image = { width: 1, height: 1, data: new Uint8Array(4) };
const calibration: BoardCalibration = {
  corners: [{ x: 0, y: 0 }, { x: 1, y: 0 }, { x: 1, y: 1 }, { x: 0, y: 1 }],
  barRatio: 0.08,
};
const observation = { points: [], bar: { white: 0, black: 0 }, checkers: [], reviewRequired: true as const };

beforeEach(() => {
  jest.clearAllMocks();
});

it('dispatches to the classical recognizer by default path', async () => {
  jest.mocked(recognizeBoard).mockReturnValue(observation);
  await expect(recognizeWithReader('classical', image, calibration)).resolves.toBe(observation);
  expect(recognizeBoardVlm).not.toHaveBeenCalled();
});

it('dispatches to the parallel VLM recognizer without replacing classical', async () => {
  jest.mocked(recognizeBoardVlm).mockResolvedValue(observation);
  await expect(recognizeWithReader('vlm', image, calibration)).resolves.toBe(observation);
  expect(recognizeBoard).not.toHaveBeenCalled();
});
