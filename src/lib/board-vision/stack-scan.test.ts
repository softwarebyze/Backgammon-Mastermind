import type { Candidate } from './stack-scan';
import { scanPoints } from './point-read';
import { checkRails } from './rail-check';
import { scanStacks } from './stack-scan';

const ratio = 0.04;
const width = 600;
const height = 500;
const stacks = [[2, 0, 0, -1, 0, -4, 0, -3, 0, 0, 0, 5], [-2, 0, 0, 0, 0, 5, 0, 3, 0, 0, 0, -5]];

function fixture() {
  const data = new Uint8Array(width * height * 4).fill(118);
  const seeds: Candidate[] = [];
  for (const [row, counts] of stacks.entries()) {
    for (const [column, count] of counts.entries()) {
      for (let n = 0; n < Math.abs(count); n++) {
        const x = column * 48 + 24 + (column >= 6 ? 24 : 0);
        const y = row === 0 ? 19 + n * 36 : 481 - n * 36;
        const color = count > 0 ? [204, 199, 180] : [12, 47, 77];
        if (n % 2 === 0)
          seeds.push({ column, x, y, color, rx: 22, ry: 18, support: 0.8 });
        for (let i = -22; i <= 22; i++) {
          for (let j = -18; j <= 18; j++) {
            if ((i / 22) ** 2 + (j / 18) ** 2 <= 1)
              data.set([...color, 255], ((y + j) * width + x + i) * 4);
          }
        }
      }
    }
  }
  return { image: { data, width, height }, seeds };
}

it('recovers touching faces from a subset of reliable rims on both sides of a narrow bar', () => {
  const { image, seeds } = fixture();
  const read = scanStacks(image, ratio, seeds);
  expect(read).toHaveLength(30);
  for (const [row, counts] of stacks.entries()) {
    for (const [column, count] of counts.entries()) {
      const stack = read!.filter(c => c.column === column && Number(c.y > height / 2) === row);
      expect(stack.reduce((sum, c) => sum + (c.color[0]! > 100 ? 1 : -1), 0)).toBe(count);
    }
  }
});

it('does not overwrite bar checkers or guess a covered piece from totals', () => {
  const { image, seeds } = fixture();
  expect(scanStacks(image, ratio, [...seeds, { ...seeds[0]!, column: 12 }])).toBeUndefined();
  image.data.fill(118, 128 * width * 4, 180 * width * 4);
  expect(scanStacks(image, ratio, seeds)).toBeUndefined();
});

it('reads touching stacks without relying on individual rim detections in video', () => {
  const { image, seeds } = fixture();
  const read = scanPoints(image, { barRatio: ratio }, [{ ...seeds[0]!, column: 12, y: 460 }]);
  expect(read).toHaveLength(30);
  for (const [row, counts] of stacks.entries()) {
    for (const [column, count] of counts.entries()) {
      const stack = read!.filter(c => c.column === column && Number(c.y > height / 2) === row);
      expect(stack.reduce((sum, c) => sum + (c.color[0]! > 100 ? 1 : -1), 0)).toBe(count);
    }
  }
  image.data.fill(118);
  expect(scanPoints(image, { barRatio: ratio }, [])).toBeUndefined();
});

it('recovers a clipped single and a bar disk without inventing a missing stack from totals', () => {
  const data = new Uint8Array(width * height * 4).fill(24);
  const colors = [[245, 244, 235], [76, 168, 211]];
  const seeds: Candidate[] = [];
  const paint = (x: number, y: number, color: number[]) => {
    for (let j = -19; j <= 19; j++) {
      for (let i = -22; i <= 22; i++) {
        if (y + j >= 0 && (i / 22) ** 2 + (j / 19) ** 2 <= 1)
          data.set([...color, 255], ((y + j) * width + x + i) * 4);
      }
    }
  };
  for (const [side, color] of colors.entries()) {
    for (let column = 0; column < 5; column++)
      seeds.push({ column, x: 24 + column * 48, y: side ? 480 : 20, color, rx: 22, ry: 19, support: 1 });
  }
  const image = { data, width, height };
  expect(checkRails(image, ratio, seeds)).toHaveLength(10);
  paint(528, 13, colors[0]!);
  paint(296, 267, colors[1]!);
  const found = checkRails(image, ratio, seeds);
  expect(found.slice(10).map(p => [p.column, p.color])).toEqual([[10, colors[0]], [12, colors[1]]]);
  expect(seeds).toHaveLength(10);
});
