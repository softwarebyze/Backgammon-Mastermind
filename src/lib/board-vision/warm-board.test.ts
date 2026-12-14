import { warmBoard } from './warm-board';

function broadcast(withBar = true) {
  const width = 840;
  const height = 472;
  const data = new Uint8Array(width * height * 4);
  const yellow = [255, 233, 164, 255];
  const pink = [255, 198, 190, 255];
  const paint = (x: number, y: number, color: number[]) => data.set(color, 4 * (y * width + x));
  const disk = (x: number, y: number, color: number[]) => {
    for (let i = -12; i <= 12; i++) {
      for (let j = -12; j <= 12; j++) {
        const r = Math.hypot(i, j);
        if (r <= 12)
          paint(x + i, y + j, r < 10 ? color : [135, 86, 61, 255]);
      }
    }
  };
  const stacks = [[2, 0, 0, 0, 0, -5, 0, -3, 0, 0, 0, 5], [-2, 0, 0, 0, 0, 3, 0, 3, 0, 0, 0, -5]];
  for (const [row, counts] of stacks.entries()) {
    for (const [col, n] of counts.entries()) {
      const x = 480 + col * 24 + (col >= 6 ? 16 : 0);
      const y = row ? 391 : 140;
      const dir = row ? -1 : 1;
      for (let d = 0; d < 100; d++) {
        for (let i = -12; i < 12; i++) {
          if (Math.abs(i) < 12 - d * 0.12)
            paint(x + i, y + dir * d, col % 2 ? pink : yellow);
        }
      }
      for (let j = 0; j < Math.abs(n); j++)
        disk(x, y + dir * (12 + 24 * j), n > 0 ? yellow : pink);
    }
  }
  if (withBar)
    disk(620, 250, yellow);
  disk(620, 274, yellow);
  return { width, height, data };
}

it('separates clipped colors in a small inset board and counts both disks on the bar', () => {
  const result = warmBoard(broadcast());
  expect(result?.observation.points.slice(1).map(p => p.player === 'black' ? -p.count : p.count)).toEqual([
    -5,
    0,
    0,
    0,
    3,
    0,
    3,
    0,
    0,
    0,
    0,
    -2,
    2,
    0,
    0,
    0,
    0,
    -5,
    0,
    -3,
    0,
    0,
    0,
    5,
  ]);
  expect(result?.observation.bar).toEqual({ white: 2, black: 0 });
  expect(result?.observation.checkers).toHaveLength(30);
  expect(result?.observation.reviewRequired).toBe(true);
}, 30000);

it('leaves incomplete detections to the general reader instead of filling in pieces', () => {
  expect(warmBoard(broadcast(false))).toBeUndefined();
}, 30000);

it('declines a flat stripe through the last disk when its inner rim disappears', () => {
  const image = broadcast();
  for (let y = 163; y <= 218; y++) {
    for (let x = 473; x <= 487; x++)
      image.data.set([255, 233, 164, 255], 4 * (y * image.width + x));
  }
  expect(warmBoard(image)).toBeUndefined();
}, 30000);
