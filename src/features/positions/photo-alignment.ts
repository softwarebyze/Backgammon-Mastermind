import type { BoardDimensions } from '@/features/game/hooks/use-board-dimensions';
import type { BoardCalibration, BoardObservation } from '@/lib/board-vision/types';
import { boardProjection } from '@/lib/board-vision/geometry';

// Match the editor's checker pitch to the photographed stacks without
// stretching the ends of the photo differently from the middle.
export function alignPhotoBoard(d: BoardDimensions, crop: BoardCalibration | null, reading: BoardObservation | null) {
  if (!crop || !reading)
    return d;
  const project = boardProjection(crop.corners);
  const pitches: number[] = [];
  for (let point = 1; point <= 24; point++) {
    const stack = reading.checkers.filter(c => c.point === point).sort((a, b) => a.center.y - b.center.y);
    if (stack.length < 2)
      continue;
    const column = point <= 12 ? 12 - point : point - 13;
    const x = (column + 0.5) * (1 - crop.barRatio) / 12 + (column >= 6 ? crop.barRatio : 0);
    const ys = stack.map(({ center }) => {
      // Invert the vertical coordinate of the projective column.
      let low = 0;
      let high = 1;
      for (let i = 0; i < 12; i++) {
        const mid = (low + high) / 2;
        if (project(x, mid).y < center.y)
          low = mid;
        else high = mid;
      }
      return low;
    });
    for (let i = 1; i < ys.length; i++)
      pitches.push(ys[i]! - ys[i - 1]!);
  }
  if (pitches.length < 3)
    return d;
  const pitch = pitches.sort((a, b) => a - b)[Math.floor(pitches.length / 2)]!;
  const checkerSize = Math.max(d.checkerSize, Math.min(d.colWidth, pitch * d.boardHeight + 2));
  const pointHeight = Math.min(d.pointHeight, Math.round(Math.max(5 * checkerSize, ((checkerSize - 2) / pitch - d.middleHeight) / 2)));
  const boardHeight = pointHeight * 2 + d.middleHeight;
  return { ...d, checkerSize, pointHeight, boardHeight, boardOuterHeight: boardHeight + d.boardFrameWidth * 2 };
}
