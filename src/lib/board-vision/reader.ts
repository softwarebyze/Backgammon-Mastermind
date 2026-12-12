import type { BoardCalibration, BoardObservation, PixelImage } from './types';
import { recognizeBoard } from './recognize';
import { recognizeBoardVlm } from './vlm/recognize';

/** Classical CV (default) or experimental offline VLM. Both stay in the tree. */
export type BoardReaderId = 'classical' | 'vlm';

export async function recognizeWithReader(
  reader: BoardReaderId,
  image: PixelImage,
  calibration: BoardCalibration,
): Promise<BoardObservation> {
  if (reader === 'vlm')
    return recognizeBoardVlm(image, calibration);
  return recognizeBoard(image, calibration);
}
