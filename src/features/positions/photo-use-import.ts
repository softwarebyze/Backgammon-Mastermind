import type { BoardCorners, BoardObservation, ImagePoint } from '@/lib/board-vision/types';
import { useEffect, useRef, useState } from 'react';
import { loadDemoPhoto, pickBoardPhoto } from '@/lib/board-vision/load-photo';
import { recognizeBoard } from '@/lib/board-vision/recognize';
import { translate } from '@/lib/i18n';

type Photo = Awaited<ReturnType<typeof loadDemoPhoto>>;

export function usePhotoImport() {
  const [photo, setPhoto] = useState<Photo | null>(null);
  const [corners, setCorners] = useState<ImagePoint[]>([]);
  const [barRatio, setBarRatio] = useState(0.08);
  const [observation, setObservation] = useState<BoardObservation | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const operation = useRef(0);
  useEffect(() => () => {
    operation.current++;
  }, []);
  const load = async (source: 'library' | 'camera' | 'demo') => {
    const token = ++operation.current;
    setBusy(true);
    setError('');
    try {
      const result = await (source === 'demo' ? loadDemoPhoto() : pickBoardPhoto(source));
      if (token !== operation.current || !result)
        return;
      setPhoto(result);
      setCorners(result.calibration?.corners ?? []);
      setBarRatio(result.calibration?.barRatio ?? 0.08);
      setObservation(null);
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
    if (!photo || corners.length !== 4 || busy)
      return;
    const token = ++operation.current;
    setBusy(true);
    setError('');
    // Let the spinner paint before the bounded local pixel-processing pass.
    await new Promise(resolve => setTimeout(resolve, 30));
    if (token !== operation.current)
      return;
    try {
      const result = recognizeBoard(photo.image, { corners: corners as BoardCorners, barRatio });
      if (result.checkers.length === 0) {
        setError(translate('positions.photo.no_checkers'));
        return;
      }
      setObservation(result);
    }
    catch { setError(translate('positions.photo.recognition_error')); }
    finally { setBusy(false); }
  };
  return {
    photo,
    corners,
    setCorners,
    barRatio,
    setBarRatio,
    observation,
    busy,
    error,
    load,
    recognize,
    recalibrate: () => {
      setObservation(null);
      setCorners([]);
      setError('');
    },
  };
}
