import type { BoardCalibration, BoardObservation, PixelImage } from '../types';
import { rectifyBoard } from '../geometry';
import { parseVlmBoardText } from './parse';
import { BOARD_VLM_PROMPT } from './prompt';
import { getBoardVlmRuntime } from './runtime';

export class VlmUnavailableError extends Error {
  constructor(detail = 'Offline VLM weights are not installed') {
    super(detail);
    this.name = 'VlmUnavailableError';
  }
}

export class VlmInvalidReadingError extends Error {
  constructor(detail = 'VLM reading was incomplete or illegal') {
    super(detail);
    this.name = 'VlmInvalidReadingError';
  }
}

/**
 * Parallel reader: reuse classical crop geometry, replace checker assignment with a VLM.
 * Always requires human review. Declines rather than inventing borne-off checkers.
 */
export async function recognizeBoardVlm(image: PixelImage, calibration: BoardCalibration): Promise<BoardObservation> {
  if (!Number.isFinite(calibration.barRatio) || calibration.barRatio < 0 || calibration.barRatio > 0.2)
    throw new Error('Invalid bar width');
  const runtime = getBoardVlmRuntime();
  const status = runtime?.status();
  if (!runtime || !status?.available)
    throw new VlmUnavailableError(status?.detail);
  // Rectify so the model sees a consistent playing surface, matching the classical crop.
  const rectified = rectifyBoard(image, calibration.corners);
  const text = await runtime.complete(rectified, BOARD_VLM_PROMPT);
  const parsed = parseVlmBoardText(text);
  if (!parsed.ok)
    throw parsed.reason === 'unreadable' ? new VlmUnavailableError('Board unreadable') : new VlmInvalidReadingError();
  return parsed.observation;
}
