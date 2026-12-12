import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import type { BoardCalibration, BoardObservation } from '@/lib/board-vision/types';
import { useEffect, useRef, useState } from 'react';
import { loadDemoPhoto, pickBoardPhoto } from '@/lib/board-vision/load-photo';
import { locateBoard } from '@/lib/board-vision/locate-board';
import { recognizeBoard } from '@/lib/board-vision/recognize';
import { translate } from '@/lib/i18n';

function imageFrame(photo: BoardPhoto): BoardCalibration {
  const x = photo.image.width - 1;
  const y = photo.image.height - 1;
  return { corners: [{ x: 0, y: 0 }, { x, y: 0 }, { x, y }, { x: 0, y }], barRatio: 0.08 };
}

const paint = () => new Promise(resolve => setTimeout(resolve, 30));

export function usePhotoImport() {
  const [photo, setPhoto] = useState<BoardPhoto | null>(null);
  const [calibration, setCalibration] = useState<BoardCalibration | null>(null);
  const [initial, setInitial] = useState<BoardCalibration | null>(null);
  const [observation, setObservation] = useState<BoardObservation | null>(null);
  const [previous, setPrevious] = useState<BoardCalibration | null>(null);
  const [revision, setRevision] = useState(0);
  const [needsBox, setNeedsBox] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const operation = useRef(0);
  useEffect(() => () => {
    operation.current++;
  }, []);
  const read = (input: BoardPhoto, geometry: BoardCalibration) => {
    try {
      const result = recognizeBoard(input.image, geometry);
      if (result.checkers.length) {
        setObservation(result);
        setPrevious(null);
        setRevision(n => n + 1);
      }
      else {
        setError(translate('positions.photo.no_checkers'));
      }
    }
    catch { setError(translate('positions.photo.recognition_error')); }
  };
  const load = async (source: 'library' | 'camera' | 'demo') => {
    const token = ++operation.current;
    setError('');
    // Open the picker within the tap. A browser can leave its promise
    // pending on dismissal, so never lock the editor while choosing a file.
    const processing = () => {
      if (token === operation.current)
        setBusy(true);
    };
    setBusy(source === 'demo');
    try {
      const result = await (source === 'demo' ? loadDemoPhoto() : pickBoardPhoto(source, processing));
      if (token !== operation.current || !result)
        return;
      setPhoto(result);
      setPrevious(null);
      setObservation(null);
      setCalibration(null);
      await paint();
      if (token !== operation.current)
        return;
      let suggestion: BoardCalibration | undefined;
      const detected = locateBoard(result.image, (crop) => {
        suggestion = crop;
      });
      const crop = detected ?? suggestion ?? imageFrame(result);
      setNeedsBox(!detected && !suggestion);
      setInitial(crop);
      setCalibration(crop);
      if (detected)
        read(result, detected);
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
      read(photo, crop);
      setBusy(false);
    }
  };
  return {
    photo,
    calibration,
    initial,
    needsBox,
    adjust: (crop: BoardCalibration) => {
      setCalibration(crop);
      setError('');
    },
    observation,
    busy,
    error,
    load,
    recognize,
    editing: !!previous || !observation,
    revision,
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
