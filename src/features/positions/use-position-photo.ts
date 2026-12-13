import type { PhotoDraft, PhotoTransform } from './photo-draft';
import type { SavedReview } from './photo-history';
import type { usePositionHistory } from './use-position-history';
import type { Position } from '@/lib/positions/position';
import { useLayoutEffect, useMemo, useRef, useState } from 'react';
import { Animated } from 'react-native';
import { photoDetails } from '@/lib/board-vision/photo-details';
import { mapPhotoPoint, photoDraftPosition, photoTotals, transformPhotoDraft } from './photo-draft';
import { usePhotoImport } from './photo-use-import';

type Orientation = Pick<SavedReview, 'mapping' | 'swapped'>;
type History = ReturnType<typeof usePositionHistory>;

export function usePositionPhoto(history: History, ready: (point: number) => void) {
  const [pending, setPending] = useState<SavedReview>();
  const [opacity] = useState(() => new Animated.Value(0));
  // Orientation belongs to the undo snapshot, never to exported game data.
  const orientations = useRef(new WeakMap<Position, Orientation>());
  const { position } = history;
  const orientation = orientations.current.get(position);
  const review = useMemo(() => pending ?? (orientation && { ...orientation, options: position, player: position.currentPlayer, draft: { points: position.points, bar: position.bar } }), [orientation, pending, position]);

  function apply(next: SavedReview) {
    const { draft, options, mapping, swapped } = next;
    const totals = photoTotals(draft);
    if (draft.conflicts?.length || totals.white > 15 || totals.black > 15 || (!totals.white && !totals.black)) {
      setPending(next);
      return;
    }
    const board = photoDraftPosition(draft, next.player ?? options.currentPlayer);
    const imported = { ...board, dice: options.dice, context: { ...options.context, turnOwner: options.context.doubleAction ? options.context.turnOwner : board.currentPlayer } };
    orientations.current.set(imported, { mapping, swapped });
    history.importPhoto(imported);
    setPending(undefined);
  }
  function close() {
    orientations.current = new WeakMap();
    setPending(undefined);
    scan.close();
  }
  const scan = usePhotoImport(({ photo, calibration, observation, saved }) => {
    orientations.current = new WeakMap();
    opacity.setValue(0);
    const previous = saved?.review;
    if (previous) {
      apply(previous);
    }
    else {
      const dice = photoDetails(photo.image, calibration).dice;
      const options = dice ? { ...position, dice: [dice[0].value, dice[1].value] as Position['dice'] } : position;
      apply({ draft: observation, options, player: position.currentPlayer, mapping: observation.points.map((_, i) => i), swapped: false });
    }
    ready(previous?.draft.conflicts?.[0] ?? observation.conflicts?.[0] ?? 1);
  });
  useLayoutEffect(() => {
    if (scan.observation && !review) {
      orientations.current = new WeakMap();
      scan.close();
    }
  }, [scan, review]);
  function change(next: Position) {
    if (orientation)
      orientations.current.set(next, orientation);
    history.change(next);
  }
  function transform(kind: PhotoTransform) {
    if (review)
      apply({ ...review, draft: transformPhotoDraft(review.draft, kind), swapped: kind === 'colors' ? !review.swapped : review.swapped, mapping: review.mapping.map(p => p ? mapPhotoPoint(p, kind) : 0) });
  }
  function correct(draft: PhotoDraft) {
    if (pending)
      apply({ ...pending, draft });
  }
  return { scan, opacity, review, pending, change, transform, correct, close };
}

export type PositionPhoto = ReturnType<typeof usePositionPhoto>;
