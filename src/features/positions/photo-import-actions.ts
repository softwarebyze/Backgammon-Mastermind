import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import type { BoardReaderId } from '@/lib/board-vision/reader';
import type { BoardCalibration, BoardObservation } from '@/lib/board-vision/types';
import { loadDemoPhoto, pickBoardPhoto } from '@/lib/board-vision/load-photo';
import { recognizeWithReader } from '@/lib/board-vision/reader';
import { VlmInvalidReadingError, VlmUnavailableError } from '@/lib/board-vision/vlm/recognize';
import { translate } from '@/lib/i18n';
import { scanPhoto } from './photo-scan';

function recognitionError(cause: unknown) {
  if (cause instanceof VlmUnavailableError)
    return translate('positions.photo.vlm_unavailable');
  if (cause instanceof VlmInvalidReadingError)
    return translate('positions.photo.vlm_invalid');
  return translate('positions.photo.recognition_error');
}

const paint = () => new Promise(resolve => setTimeout(resolve, 30));

export type PhotoImportSetters = {
  setPhoto: (photo: BoardPhoto | null) => void;
  setCalibration: (crop: BoardCalibration | null) => void;
  setInitial: (crop: BoardCalibration | null) => void;
  setObservation: (observation: BoardObservation | null) => void;
  setPrevious: (crop: BoardCalibration | null) => void;
  setRevision: (update: (n: number) => number) => void;
  setNeedsBox: (needsBox: boolean) => void;
  setBusy: (busy: boolean) => void;
  setError: (error: string) => void;
};

/** Shared load/read helpers keep the React hook under the line budget. */
export function createPhotoImportActions(
  operation: { current: number },
  getters: () => { photo: BoardPhoto | null; calibration: BoardCalibration | null; previous: BoardCalibration | null; busy: boolean; reader: BoardReaderId },
  setters: PhotoImportSetters,
) {
  const read = async (input: BoardPhoto, geometry: BoardCalibration, selected = getters().reader) => {
    try {
      const result = await recognizeWithReader(selected, input.image, geometry);
      if (result.checkers.length || selected === 'vlm') {
        setters.setObservation(result);
        setters.setPrevious(null);
        setters.setRevision(n => n + 1);
      }
      else {
        setters.setError(translate('positions.photo.no_checkers'));
      }
    }
    catch (cause) {
      setters.setError(recognitionError(cause));
    }
  };
  const load = async (source: 'library' | 'camera' | 'demo') => {
    const token = ++operation.current;
    setters.setError('');
    // Browser dismissal may never resolve. Only lock the editor after selection.
    const processing = () => token === operation.current && setters.setBusy(true);
    setters.setBusy(source === 'demo');
    try {
      const result = await (source === 'demo' ? loadDemoPhoto() : pickBoardPhoto(source, processing));
      if (token !== operation.current || !result)
        return;
      setters.setPhoto(result);
      setters.setPrevious(null);
      setters.setObservation(null);
      setters.setCalibration(null);
      await paint();
      if (token !== operation.current)
        return;
      const scanned = scanPhoto(result, getters().reader);
      setters.setNeedsBox(scanned.needsBox);
      setters.setInitial(scanned.crop);
      setters.setCalibration(scanned.crop);
      if (scanned.observation)
        setters.setObservation(scanned.observation);
      else if (scanned.detected)
        await read(result, scanned.crop);
    }
    catch {
      if (token === operation.current)
        setters.setError(translate('positions.photo.load_error'));
    }
    finally {
      if (token === operation.current)
        setters.setBusy(false);
    }
  };
  const recognize = async (crop = getters().calibration) => {
    const { photo, previous, busy } = getters();
    if (!photo || !crop || busy)
      return;
    const token = ++operation.current;
    setters.setBusy(true);
    setters.setError('');
    await paint();
    if (token === operation.current) {
      if (crop === previous)
        setters.setPrevious(null);
      else await read(photo, crop);
      setters.setBusy(false);
    }
  };
  return { read, load, recognize };
}
