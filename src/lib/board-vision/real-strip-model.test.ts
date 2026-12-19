import { stripCountLogits, stripOffset, wideStripCountLogits } from './real-strip-model';

function input(length: number) {
  return new Float32Array(Array.from({ length }, (_, i) => ((i * 37) % 251) / 255));
}

it('runs the exported RGB strip weights in the training channel order', () => {
  const actual = stripCountLogits('rgb', input(3 * 80 * 16));
  const expected = [0.287889, -1.720132, 0.128653, 1.448683, 0.497077, 1.578074, -0.213357, -1.098509, -1.06779];
  expected.forEach((value, index) => expect(actual[index]).toBeCloseTo(value, 3));
});

it('runs the exported wide occupancy weights', () => {
  const actual = wideStripCountLogits(input(3 * 80 * 24));
  const expected = [2.455169, 0.260249, -0.137045, -0.093614, -0.641844, 0.078733, 0.234884, -0.142283, -0.109067];
  expected.forEach((value, index) => expect(actual[index]).toBeCloseTo(value, 3));
});

it('runs the exported offset weights', () => {
  expect(stripOffset(input(4 * 80 * 24))).toBeCloseTo(1.179958, 3);
});
