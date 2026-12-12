import { videoBand } from './video-band';

it('isolates the landscape player between phone controls and comments', () => {
  const width = 320;
  const height = 700;
  const data = new Uint8Array(width * height * 4);
  const image = { width, height, data };
  expect(videoBand(image)).toBeUndefined();
  for (let y = 0; y < height; y++) {
    if (y < 15 || (y >= 40 && y < 220) || y > 250)
      data.fill(160, y * width * 4, (y * width + 100) * 4);
  }
  const band = videoBand(image);
  expect(band?.top).toBe(40);
  expect(band?.frame.height).toBe(180);
  expect(band?.frame.data.byteOffset).toBe(40 * width * 4);
  expect(videoBand(band!.frame)).toBeUndefined();
});
