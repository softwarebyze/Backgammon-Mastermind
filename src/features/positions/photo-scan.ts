import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import type { BoardReaderId } from '@/lib/board-vision/reader';
import type { BoardCalibration, BoardObservation } from '@/lib/board-vision/types';
import { locateBoard } from '@/lib/board-vision/locate-board';
import { overheadBoard } from '@/lib/board-vision/overhead';

function imageFrame(photo: BoardPhoto): BoardCalibration {
  const x = photo.image.width - 1;
  const y = photo.image.height - 1;
  return { corners: [{ x: 0, y: 0 }, { x, y: 0 }, { x, y }, { x: 0, y }], barRatio: 0.08 };
}

/** Locate a crop for the selected reader. Classical may short-circuit via overhead. */
export function scanPhoto(photo: BoardPhoto, reader: BoardReaderId) {
  if (reader === 'classical') {
    const overhead = overheadBoard(photo.image);
    if (overhead)
      return { crop: overhead.calibration, observation: overhead.observation, needsBox: false, detected: true };
  }
  let suggestion: BoardCalibration | undefined;
  const detected = locateBoard(photo.image, (crop) => {
    suggestion = crop;
  });
  return { crop: detected ?? suggestion ?? imageFrame(photo), needsBox: !detected && !suggestion, detected: !!detected, observation: null as BoardObservation | null };
}
