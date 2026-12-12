import { locateBoard } from './locate-board';
import { recognizeBoard } from './recognize';
import { screenGrid } from './screen-grid';

// A replay with no visible rails, one column for the bar and arrows drawn
// over two checker centers. Build the pixels here to keep user photos private.
const top = [4, 0, -2, 0, -3, 1, 0, -4, 0, 0, 0, 0, 2];
const bottom = [-3, 0, 1, 0, 2, 0, 0, 3, 0, 2, -1, 0, -1];

function replay(stacked: boolean) {
  const width = 460;
  const height = 900;
  const data = new Uint8Array(width * height * 4);
  for (let i = 0; i < width * height; i++)
    data.set([38, 102, 113, 255], i * 4);
  const disk = (x: number, y: number, side: number) => {
    for (let dy = -13; dy <= 13; dy++) {
      for (let dx = -13; dx <= 13; dx++) {
        if (dx * dx + dy * dy <= 169)
          data.set(side > 0 ? [243, 243, 243, 255] : [35, 33, 39, 255], ((y + dy) * width + x + dx) * 4);
      }
    }
  };
  for (const row of [top, bottom]) {
    row.forEach((count, i) => {
      for (let n = 0; n < Math.min(Math.abs(count), stacked ? 5 : 1); n++)
        disk(28 + i * 32, row === top ? 110 + n * 27 : 425 - n * 27, count);
    });
  }
  disk(220, 196, -1);
  for (const [x, y] of [[28, 191], [92, 425]] as const) {
    for (let dy = -5; dy <= 5; dy++) {
      for (let dx = -5; dx <= 5; dx++) {
        if (dx * dx + dy * dy < 25)
          data.set([247, 180, 31, 255], ((y + dy) * width + x + dx) * 4);
      }
    }
  }
  return { width, height, data };
}

it('reads both colors through replay markings and keeps the black checker on the bar', () => {
  const image = replay(true);
  const crop = locateBoard(image);
  expect(crop?.screenGrid).toBe(true);
  expect(crop?.barRatio).toBeCloseTo(1 / 13);
  const board = recognizeBoard(image, crop!);
  const points = board.points.slice(1).map(p => p.player === 'black' ? -p.count : p.count);
  expect(points).toEqual([...bottom.filter((_, i) => i !== 6).reverse(), ...top.filter((_, i) => i !== 6)]);
  expect(board.bar).toEqual({ black: 1, white: 0 });
  expect(board.conflicts).toEqual([]);
}, 30000);

it('does not treat two rows of icons as a board', () => {
  expect(screenGrid(replay(false))).toBeUndefined();
});
