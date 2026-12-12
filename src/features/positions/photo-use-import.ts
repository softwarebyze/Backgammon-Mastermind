import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import type { BoardCalibration, BoardCorners, BoardObservation, ImagePoint } from '@/lib/board-vision/types';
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
  const [observation, setObservation] = useState<BoardObservation | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const operation = useRef(0);
  useEffect(() => () => {
    operation.current++;
  }, []);
  const read = (input: BoardPhoto, geometry: BoardCalibration) => {
    try {
      const result = recognizeBoard(input.image, geometry);
      if (result.checkers.length)
        setObservation(result);
      else setError(translate('positions.photo.no_checkers'));
    }
    catch { setError(translate('positions.photo.recognition_error')); }
  };
  const load = async (source: 'library' | 'camera' | 'demo') => {
    const token = ++operation.current;
    setBusy(true);
    setError('');
    try {
      const result = await (source === 'demo' ? loadDemoPhoto() : pickBoardPhoto(source));
      if (token !== operation.current || !result)
        return;
      setPhoto(result);
      setObservation(null);
      setCalibration(null);
      await paint();
      if (token !== operation.current)
        return;
      setCalibration(imageFrame(result));
      const detected = locateBoard(result.image);
      if (detected) {
        setCalibration(detected);
        read(result, detected);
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
  const recognize = async () => {
    if (!photo || !calibration || busy)
      return;
    const token = ++operation.current;
    setBusy(true);
    setError('');
    await paint();
    if (token === operation.current) {
      read(photo, calibration);
      setBusy(false);
    }
  };
  const moveCorner = (point: ImagePoint, selected: number | null) => {
    if (!calibration)
      return;
    const distances = calibration.corners.map(p => Math.hypot(p.x - point.x, p.y - point.y));
    const index = selected ?? distances.indexOf(Math.min(...distances));
    const corners: BoardCorners = [...calibration.corners];
    corners[index] = point;
    setCalibration({ ...calibration, corners });
    setError('');
  };
  return {
    photo,
    calibration,
    moveCorner,
    setBarRatio: (barRatio: number) => calibration && setCalibration({ ...calibration, barRatio }),
    observation,
    busy,
    error,
    load,
    recognize,
    recalibrate: () => {
      setObservation(null);
      setError('');
    },
  };
}
