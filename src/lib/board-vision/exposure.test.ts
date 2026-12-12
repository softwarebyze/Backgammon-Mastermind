import { exposureGain } from './exposure';

it('normalizes dim RGB and RGBA samples without amplifying glare or noise', () => {
  for (const stride of [3, 4] as const) {
    const pixels = new Uint8Array(1400 * stride).fill(128);
    if (stride === 4) {
      for (let i = 3; i < pixels.length; i += stride)
        pixels[i] = 255;
    }
    pixels[0] = 255;
    expect(exposureGain(pixels, stride)).toBeCloseTo(205 / 128);
    expect(exposureGain(pixels.fill(255), stride)).toBe(1);
    expect(exposureGain(pixels.fill(5), stride)).toBe(1.8);
    expect(exposureGain(pixels.fill(0), stride)).toBe(1);
  }
});
