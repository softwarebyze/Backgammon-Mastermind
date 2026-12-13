import type { BoardCalibration, BoardObservation, PixelImage } from './types';
import { recognizeBoard } from './recognize';
import { readStacks } from './stack-reader';

export type BoardReaderId = 'classical' | 'stack';

export function recognizeWithReader(
  reader: BoardReaderId,
  image: PixelImage,
  calibration: BoardCalibration,
): BoardObservation {
  if (reader === 'stack')
    return readStacks(image, calibration);
  return recognizeBoard(image, calibration);
}
