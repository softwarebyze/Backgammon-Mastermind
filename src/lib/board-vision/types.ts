import type { BoardPoint, Player } from '@/lib/game/types';

/** Coordinates in the decoded image, not screen points. */
export type ImagePoint = { x: number; y: number };
export type BoardCorners = [ImagePoint, ImagePoint, ImagePoint, ImagePoint];
export type PixelImage = { width: number; height: number; data: Uint8Array | Uint8ClampedArray };
export type BoardCalibration = { corners: BoardCorners; barRatio: number; screenGrid?: boolean; broadcast?: boolean; hingeGrid?: boolean; rimGrid?: boolean };
type CheckerDetection = {
  center: ImagePoint;
  radiusX: number;
  radiusY: number;
  player: Player;
  point: number | 'white-bar' | 'black-bar';
  /** Geometric edge support, not a probability of correctness. */
  support: number;
};
export type BoardObservation = {
  points: BoardPoint[];
  bar: Record<Player, number>;
  checkers: CheckerDetection[];
  conflicts?: number[];
  /** A photo never establishes off counts, turn, roll, or match context. */
  reviewRequired: true;
};
