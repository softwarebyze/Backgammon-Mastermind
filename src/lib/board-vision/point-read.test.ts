import { distinctStacks } from './point-read';

it('removes a duplicate strip only when every checker overlaps a stronger neighbor', () => {
  const stack = (x: number, score: number) => [20, 62].map(y => ({ x, y, depth: y, score, color: [24, 28, 26] }));
  const strong = stack(50, 0.9);
  const weak = stack(75, 0.6);
  expect(distinctStacks([strong, weak], 47)).toEqual([strong, []]);
  expect(distinctStacks([weak, strong], 47)).toEqual([[], strong]);
  const adjacent = stack(97, 0.6);
  expect(distinctStacks([strong, adjacent], 47)).toEqual([strong, adjacent]);
  const taller = [...weak, { ...weak[0]!, y: 104, depth: 104 }];
  expect(distinctStacks([strong, taller], 47)).toEqual([strong, taller]);
  const split = [weak[0]!, { ...weak[1]!, score: 0.95 }];
  expect(distinctStacks([strong, split], 47)).toEqual([strong, split]);
});
