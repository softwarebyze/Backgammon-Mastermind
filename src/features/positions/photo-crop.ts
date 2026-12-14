import type { BoardCorners, ImagePoint } from '@/lib/board-vision/types';
import { boardProjection } from '@/lib/board-vision/geometry';

type Size = { width: number; height: number };
export type CropHandle = { kind: 'corner' | 'edge'; index: number } | { kind: 'draw' } | { kind: 'pan' };

export function midpoint(corners: BoardCorners, index: number) {
  const a = corners[index]!;
  const b = corners[(index + 1) % 4]!;
  return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
}

// Hit regions stay thumb-sized independent of the photo resolution.
export function cropHandle(corners: BoardCorners, start: ImagePoint, scale: number): CropHandle {
  let best: CropHandle = { kind: 'pan' };
  let distance = 26 / scale;
  for (let i = 0; i < 4; i++) {
    for (const kind of ['corner', 'edge'] as const) {
      const handle = kind === 'corner' ? corners[i]! : midpoint(corners, i);
      const d = Math.hypot(start.x - handle.x, start.y - handle.y);
      if (d < distance) {
        distance = d;
        best = { kind, index: i };
      }
    }
  }
  return best;
}

const clamp = (value: number, min: number, max: number) => Math.max(min, Math.min(max, value));

// Use the gesture's starting outline, so hitting a boundary doesn't accumulate drift.
export function dragCrop({ corners, handle, start }: { corners: BoardCorners; handle: CropHandle; start: ImagePoint }, end: ImagePoint, size: Size): BoardCorners | undefined {
  let next: BoardCorners;
  if (handle.kind === 'draw') {
    const left = Math.max(0, Math.min(start.x, end.x));
    const right = Math.min(size.width - 1, Math.max(start.x, end.x));
    const top = Math.max(0, Math.min(start.y, end.y));
    const bottom = Math.min(size.height - 1, Math.max(start.y, end.y));
    if (right - left < 24 || bottom - top < 24)
      return;
    next = [{ x: left, y: top }, { x: right, y: top }, { x: right, y: bottom }, { x: left, y: bottom }];
  }
  else {
    const moves = (i: number) => handle.kind === 'pan' || handle.index === i || (handle.kind === 'edge' && (handle.index + 1) % 4 === i);
    const moving = corners.filter((_, i) => moves(i));
    const xs = moving.map(p => p.x);
    const ys = moving.map(p => p.y);
    const dx = handle.kind === 'edge' && handle.index % 2 === 0 ? 0 : clamp(end.x - start.x, -Math.min(...xs), size.width - 1 - Math.max(...xs));
    const dy = handle.kind === 'edge' && handle.index % 2 === 1 ? 0 : clamp(end.y - start.y, -Math.min(...ys), size.height - 1 - Math.max(...ys));
    next = corners.map((p, i) => moves(i) ? { x: p.x + dx, y: p.y + dy } : p) as BoardCorners;
  }
  try {
    boardProjection(next);
    return next;
  }
  catch {
    return undefined;
  }
}
