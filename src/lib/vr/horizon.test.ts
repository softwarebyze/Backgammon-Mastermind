import { isHorizonBuild, isHorizonDevice } from './horizon';

jest.mock('expo-horizon-core', () => ({
  __esModule: true,
  default: {
    isHorizonDevice: true,
    isHorizonBuild: true,
    horizonAppId: null,
  },
}));

describe('horizon detection', () => {
  it('passes through the native module flags', () => {
    expect(isHorizonDevice).toBe(true);
    expect(isHorizonBuild).toBe(true);
  });
});
