/**
 * @jest-environment jsdom
 */
import { hapticLight, hapticSelection, hapticWarning } from './haptics.web';

function setVibrate(value: ((pattern: number | number[]) => boolean) | undefined) {
  Object.defineProperty(navigator, 'vibrate', { value, configurable: true });
}

function setUserAgent(value: string) {
  Object.defineProperty(navigator, 'userAgent', { value, configurable: true });
}

describe('web haptics', () => {
  beforeEach(() => {
    setUserAgent('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/152.0 Safari/537.36');
  });

  afterEach(() => {
    jest.useRealTimers();
    jest.restoreAllMocks();
  });

  it('uses the Vibration API for add, remove and warning feedback', () => {
    const vibrate = jest.fn(() => true);
    setVibrate(vibrate);
    hapticLight();
    hapticSelection();
    hapticWarning();
    expect(vibrate.mock.calls).toEqual([[24], [16], [[32, 60, 32]]]);
  });

  it('pulses once per checker with a short gap', () => {
    jest.useFakeTimers();
    const vibrate = jest.fn(() => true);
    setVibrate(vibrate);
    hapticLight(3);
    expect(vibrate).toHaveBeenCalledTimes(1);
    jest.advanceTimersByTime(30);
    expect(vibrate).toHaveBeenCalledTimes(2);
    jest.advanceTimersByTime(30);
    expect(vibrate).toHaveBeenCalledTimes(3);
  });

  it('clicks the iOS switch when the Vibration API is missing', () => {
    setVibrate(undefined);
    setUserAgent('Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Safari/604.1');
    const click = jest.spyOn(HTMLLabelElement.prototype, 'click').mockImplementation(() => {});
    hapticLight();
    expect(click).toHaveBeenCalledTimes(1);
  });

  it('stays silent on desktop browsers without vibration', () => {
    setVibrate(undefined);
    const click = jest.spyOn(HTMLLabelElement.prototype, 'click').mockImplementation(() => {});
    expect(() => hapticWarning()).not.toThrow();
    expect(click).not.toHaveBeenCalled();
  });
});
