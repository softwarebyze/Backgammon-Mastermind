import { clampShaderIntensity, hexToVec3, shaderClockSeconds } from './shader-utils';

describe('hexToVec3', () => {
  it('parses six digit hex colors into normalized channels', () => {
    expect(hexToVec3('#FF0000')).toEqual([1, 0, 0]);
    expect(hexToVec3('#3D1A0A')).toEqual([61 / 255, 26 / 255, 10 / 255]);
  });

  it('expands three digit shorthand and ignores case', () => {
    expect(hexToVec3('#0F8')).toEqual([0, 1, 136 / 255]);
    expect(hexToVec3('  #abc  ')).toEqual([170 / 255, 187 / 255, 204 / 255]);
  });

  it('rejects malformed colors', () => {
    expect(() => hexToVec3('#12')).toThrow('Invalid hex color');
    expect(() => hexToVec3('gold')).toThrow('Invalid hex color');
    expect(() => hexToVec3('#GGGGGG')).toThrow('Invalid hex color');
  });
});

describe('shaderClockSeconds', () => {
  it('converts milliseconds to speed-scaled seconds', () => {
    expect(shaderClockSeconds(0)).toBe(0);
    expect(shaderClockSeconds(1000)).toBe(1);
    expect(shaderClockSeconds(2500, 2)).toBe(5);
  });

  it('freezes the clock for reduced motion or bad input', () => {
    expect(shaderClockSeconds(5000, 1, false)).toBe(0);
    expect(shaderClockSeconds(Number.NaN)).toBe(0);
    expect(shaderClockSeconds(-1000)).toBe(0);
  });

  it('falls back to normal speed when speed is not positive', () => {
    expect(shaderClockSeconds(1000, 0)).toBe(1);
    expect(shaderClockSeconds(1000, -3)).toBe(1);
  });
});

describe('clampShaderIntensity', () => {
  it('clamps to the SkSL uniform range', () => {
    expect(clampShaderIntensity(0.5)).toBe(0.5);
    expect(clampShaderIntensity(-1)).toBe(0);
    expect(clampShaderIntensity(4)).toBe(1);
    expect(clampShaderIntensity(Number.NaN)).toBe(0);
  });
});
