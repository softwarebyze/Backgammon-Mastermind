import type { BoardCorners, ImagePoint } from '@/lib/board-vision/types';

type Size = { width: number; height: number };
export function fitPhoto(view: Size, image: Size, corners: BoardCorners) {
  const xs = corners.map(p => p.x);
  const ys = corners.map(p => p.y);
  const span = (a: number[]) => Math.max(...a) - Math.min(...a);
  const center = (a: number[]) => (Math.max(...a) + Math.min(...a)) / 2;
  const width = Math.max(1, view.width - 36);
  const height = Math.max(1, view.height - 36);
  const min = Math.min(width / image.width, height / image.height);
  const scale = Math.min(width / Math.max(1, span(xs)), height / Math.max(1, span(ys)), min * 8);
  return { min, scale, center: { x: center(xs), y: center(ys) } };
}

export function panPhoto(center: ImagePoint, delta: ImagePoint, image: Size) {
  return {
    x: Math.max(0, Math.min(image.width, center.x - delta.x)),
    y: Math.max(0, Math.min(image.height, center.y - delta.y)),
  };
}
