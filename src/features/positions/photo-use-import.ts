import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import type { BoardReaderId } from '@/lib/board-vision/reader';
import type { BoardCalibration, BoardObservation } from '@/lib/board-vision/types';
import { useEffect, useRef, useState } from 'react';
import { createPhotoImportActions } from './photo-import-actions';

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
  const [reader, setReader] = useState<BoardReaderId>('classical');
  const operation = useRef(0);
  const state = useRef({ photo, calibration, previous, busy, reader });
  state.current = { photo, calibration, previous, busy, reader };
  const actions = useRef<ReturnType<typeof createPhotoImportActions> | null>(null);
  actions.current ??= createPhotoImportActions(
    operation,
    () => state.current,
    { setPhoto, setCalibration, setInitial, setObservation, setPrevious, setRevision, setNeedsBox, setBusy, setError },
  );
  useEffect(() => () => {
    operation.current++;
  }, []);
  return {
    photo,
    calibration,
    initial,
    needsBox,
    observation,
    busy,
    error,
    load: actions.current.load,
    recognize: actions.current.recognize,
    reader,
    revision,
    editing: !!previous || !observation,
    adjust: (crop: BoardCalibration) => {
      setCalibration(crop);
      setError('');
    },
    chooseReader: (next: BoardReaderId) => {
      setReader(next);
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
