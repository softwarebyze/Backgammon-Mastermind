import type { BoardObservation } from '@/lib/board-vision/types';
import type { Player } from '@/lib/game/types';
import { newPosition, validatePosition } from '@/lib/positions/position';

export type PhotoDraft = Pick<BoardObservation, 'points' | 'bar' | 'conflicts'>;
export type PhotoTransform = 'mirror' | 'rotate' | 'colors';

export function photoTotals(draft: PhotoDraft): Record<Player, number> {
  const totals = { ...draft.bar };
  for (const point of draft.points) {
    if (point.player)
      totals[point.player] += point.count;
  }
  return totals;
}

/** Orientation changes point numbering, never the ownership of a bar checker. */
export function mapPhotoPoint(point: number, transform: PhotoTransform) {
  return transform === 'rotate' ? (point <= 12 ? point + 12 : point - 12) : transform === 'mirror' ? (point <= 12 ? 13 : 37) - point : point;
}
export function transformPhotoDraft(draft: PhotoDraft, transform: PhotoTransform): PhotoDraft {
  const points = draft.points.map(point => ({ ...point }));
  const targetPoint = (point: number) => mapPhotoPoint(point, transform);
  for (let point = 1; point <= 24; point++) {
    const target = targetPoint(point);
    const original = draft.points[point]!;
    points[target] = {
      count: original.count,
      player: transform === 'colors' && original.player ? (original.player === 'white' ? 'black' : 'white') : original.player,
    };
  }
  return { points, conflicts: draft.conflicts?.map(targetPoint), bar: transform === 'colors' ? { white: draft.bar.black, black: draft.bar.white } : { ...draft.bar } };
}

/** Missing checkers become off ONLY after the caller's explicit review acknowledgement. */
export function photoDraftPosition(draft: PhotoDraft, player: Player, reviewed: boolean) {
  if (!reviewed || draft.conflicts?.length)
    throw new Error('Photo review is required');
  const totals = photoTotals(draft);
  if (totals.white + totals.black === 0)
    throw new Error('No checkers were found');
  const position = newPosition(true);
  position.points = draft.points.map(point => ({ ...point }));
  position.bar = { ...draft.bar };
  position.borneOff = { white: 15 - totals.white, black: 15 - totals.black };
  position.currentPlayer = player;
  position.context.turnOwner = player;
  return validatePosition(position);
}
