import type { BoardCalibration, BoardObservation, PixelImage } from './types';
import { readRealStrip } from './real-strip';
import { recognizeBoard } from './recognize';

export function hasCheckers(observation: BoardObservation) {
  return observation.checkers.length > 0
    || observation.bar.white + observation.bar.black > 0
    || observation.points.some(point => point.count > 0);
}

function fromRealStrip(image: PixelImage, calibration: BoardCalibration): BoardObservation | undefined {
  try {
    const read = readRealStrip(image, calibration.corners);
    const points: BoardObservation['points'] = Array.from({ length: 25 }, () => ({ player: null, count: 0 }));
    for (let i = 0; i < read.points.length; i++) {
      const signed = read.points[i]!;
      if (!signed)
        continue;
      points[i + 1] = { player: signed > 0 ? 'white' : 'black', count: Math.abs(signed) };
    }
    const observation: BoardObservation = {
      points,
      bar: { white: read.bar.positive, black: read.bar.negative },
      checkers: [],
      reviewRequired: true,
    };
    return hasCheckers(observation) ? observation : undefined;
  }
  catch {
    return undefined;
  }
}

/** Reads a calibrated photo with the model-based reader and falls back to the geometric baseline. */
export function recognizePhotoBoard(image: PixelImage, calibration: BoardCalibration): BoardObservation {
  if (!Number.isFinite(calibration.barRatio) || calibration.barRatio < 0 || calibration.barRatio > 0.2)
    throw new Error('Invalid bar width');
  return fromRealStrip(image, calibration) ?? recognizeBoard(image, calibration);
}
