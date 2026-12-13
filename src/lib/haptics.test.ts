import * as Haptics from 'expo-haptics';
import { hapticLight, hapticSelection } from './haptics';

jest.mock('expo-haptics', () => ({
  impactAsync: jest.fn(() => Promise.resolve()),
  selectionAsync: jest.fn(() => Promise.resolve()),
  notificationAsync: jest.fn(() => Promise.resolve()),
  ImpactFeedbackStyle: { Light: 'light' },
  NotificationFeedbackType: { Warning: 'warning' },
}));

beforeEach(() => {
  jest.useFakeTimers();
  jest.clearAllMocks();
});

afterEach(() => jest.useRealTimers());

it('fires one light impact per checker added', () => {
  hapticLight(3);
  expect(Haptics.impactAsync).toHaveBeenCalledTimes(1);
  jest.advanceTimersByTime(30);
  expect(Haptics.impactAsync).toHaveBeenCalledTimes(2);
  jest.advanceTimersByTime(30);
  expect(Haptics.impactAsync).toHaveBeenCalledTimes(3);
});

it('fires one selection tick per checker removed', () => {
  hapticSelection(2);
  expect(Haptics.selectionAsync).toHaveBeenCalledTimes(1);
  jest.advanceTimersByTime(30);
  expect(Haptics.selectionAsync).toHaveBeenCalledTimes(2);
});
