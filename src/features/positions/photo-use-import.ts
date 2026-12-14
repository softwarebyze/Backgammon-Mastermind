import type { PhotoEntry } from './photo-history';
import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import type { BoardCalibration, BoardObservation } from '@/lib/board-vision/types';
import { useEffect, useRef, useState } from 'react';
import { loadDemoPhoto, pickBoardPhoto } from '@/lib/board-vision/load-photo';
import { locateBoard } from '@/lib/board-vision/locate-board';
import { overheadBoard } from '@/lib/board-vision/overhead';
import { recognizeBoard } from '@/lib/board-vision/recognize';
import { translate } from '@/lib/i18n';
import { restorePhoto } from './photo-history';

function imageFrame(photo: BoardPhoto): BoardCalibration {
  const x = photo.image.width - 1;
  const y = photo.image.height - 1;
  return { corners: [{ x: 0, y: 0 }, { x, y: 0 }, { x, y }, { x: 0, y }], barRatio: 0.08 };
}

function scanPhoto(photo: BoardPhoto) {
  const overhead = overheadBoard(photo.image);
  if (overhead)
    return { crop: overhead.calibration, observation: overhead.observation, needsBox: false, detected: true };
  let suggestion: BoardCalibration | undefined;
  const detected = locateBoard(photo.image, (crop) => {
    suggestion = crop;
  });
  return { crop: detected ?? suggestion ?? imageFrame(photo), needsBox: !detected && !suggestion, detected: !!detected, observation: null };
}

const paint = () => new Promise(resolve => setTimeout(resolve, 30));

function readBoard(input: BoardPhoto, geometry: BoardCalibration) {
  try {
    const result = recognizeBoard(input.image, geometry);
    return result.checkers.length ? result : translate('positions.photo.no_checkers');
  }
  catch { return translate('positions.photo.recognition_error'); }
}

type OnScan = (scan: { photo: BoardPhoto; calibration: BoardCalibration; observation: BoardObservation; saved?: PhotoEntry }) => void;

function useScanState(onScan?: OnScan) {
  const [photo, setPhoto] = useState<BoardPhoto | null>(null);
  const [calibration, setCalibration] = useState<BoardCalibration | null>(null);
  const [initial, setInitial] = useState<BoardCalibration | null>(null);
  const [observation, setObservation] = useState<BoardObservation | null>(null);
  const [previous, setPrevious] = useState<BoardCalibration | null>(null);
  const [needsBox, setNeedsBox] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [saved, setSaved] = useState<PhotoEntry>();
  const operation = useRef(0);
  useEffect(() => () => {
    operation.current++;
  }, []);
  const reset = (input: BoardPhoto | null, entry?: PhotoEntry) => {
    setSaved(entry);
    setPhoto(input);
    setPrevious(null);
    setObservation(null);
    setCalibration(null);
  };
  const read = (input: BoardPhoto, geometry: BoardCalibration) => {
    const result = readBoard(input, geometry);
    if (typeof result === 'string')
      return setError(result);
    onScan?.({ photo: input, calibration: geometry, observation: result });
    setObservation(result);
    setPrevious(null);
  };
  return { photo, calibration, setCalibration, initial, setInitial, observation, setObservation, read, previous, setPrevious, needsBox, setNeedsBox, busy, setBusy, error, setError, saved, operation, reset };
}

export function usePhotoImport(onScan?: OnScan) {
  const { photo, calibration, setCalibration, initial, setInitial, observation, setObservation, read, previous, setPrevious, needsBox, setNeedsBox, busy, setBusy, error, setError, saved, operation, reset } = useScanState(onScan);
  const load = async (source: 'library' | 'camera' | 'demo' | PhotoEntry) => {
    const token = ++operation.current;
    setError('');
    // Browser dismissal may never resolve. Only lock the editor after selection.
    const processing = () => token === operation.current && setBusy(true);
    setBusy(source === 'demo' || typeof source !== 'string');
    try {
      const result = typeof source === 'string' ? await (source === 'demo' ? loadDemoPhoto() : pickBoardPhoto(source, processing)) : restorePhoto(source);
      if (token !== operation.current || !result)
        return;
      const entry = typeof source === 'string' ? undefined : source;
      reset(result, entry);
      await paint();
      if (token !== operation.current)
        return;
      const { crop, needsBox, detected, observation } = entry ? { ...entry, detected: false } : scanPhoto(result);
      setNeedsBox(needsBox);
      setInitial(crop);
      setCalibration(crop);
      if (observation) {
        onScan?.({ photo: result, calibration: crop, observation, saved: entry });
        setObservation(observation);
      }
      else if (detected) {
        read(result, crop);
      }
    }
    catch {
      if (token === operation.current)
        setError(translate('positions.photo.load_error'));
    }
    finally {
      if (token === operation.current)
        setBusy(false);
    }
  };
  const recognize = async (crop = calibration) => {
    if (!photo || !crop || busy)
      return;
    const token = ++operation.current;
    setBusy(true);
    setError('');
    await paint();
    if (token === operation.current) {
      if (crop === previous)
        setPrevious(null);
      else read(photo, crop);
      setBusy(false);
    }
  };
  return {
    photo,
    calibration,
    initial,
    needsBox,
    applied: previous ?? calibration,
    adjust: (crop: BoardCalibration) => {
      setCalibration(crop);
      setError('');
    },
    observation,
    busy,
    error,
    saved,
    load,
    recognize,
    editing: !!previous || !observation,
    close: () => {
      operation.current++;
      reset(null);
      setBusy(false);
      setError('');
    },
    cancelAdjustment: () => {
      if (previous) {
        setCalibration(previous);
        setPrevious(null);
        setError('');
      }
    },
    recalibrate: () => {
      setPrevious(calibration);
      setError('');
    },
  };
}
