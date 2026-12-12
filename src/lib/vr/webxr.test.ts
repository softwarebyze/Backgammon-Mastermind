import { isImmersiveVrSupported } from './webxr';

describe('isImmersiveVrSupported', () => {
  it('is false without a secure context, even with navigator.xr', async () => {
    const nav = { xr: { isSessionSupported: jest.fn().mockResolvedValue(true) } };
    await expect(isImmersiveVrSupported(nav, false)).resolves.toBe(false);
    expect(nav.xr.isSessionSupported).not.toHaveBeenCalled();
  });

  it('is false when navigator.xr is missing', async () => {
    await expect(isImmersiveVrSupported({}, true)).resolves.toBe(false);
    await expect(isImmersiveVrSupported(undefined, true)).resolves.toBe(false);
  });

  it('asks specifically for immersive-vr', async () => {
    const nav = { xr: { isSessionSupported: jest.fn().mockResolvedValue(true) } };
    await expect(isImmersiveVrSupported(nav, true)).resolves.toBe(true);
    expect(nav.xr.isSessionSupported).toHaveBeenCalledWith('immersive-vr');
  });

  it('is false when the browser reports no immersive-vr support', async () => {
    const nav = { xr: { isSessionSupported: jest.fn().mockResolvedValue(false) } };
    await expect(isImmersiveVrSupported(nav, true)).resolves.toBe(false);
  });

  it('swallows probe rejections instead of breaking the home screen', async () => {
    const nav = {
      xr: { isSessionSupported: jest.fn().mockRejectedValue(new Error('nope')) },
    };
    await expect(isImmersiveVrSupported(nav, true)).resolves.toBe(false);
  });
});
