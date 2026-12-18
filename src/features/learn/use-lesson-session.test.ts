import { act, renderHook } from '@testing-library/react-native';
import { useReducedMotion } from 'react-native-reanimated';

import { getLesson } from '@/lib/learn/curriculum';

import { useLessonSession } from './use-lesson-session';

jest.mock('posthog-react-native', () => ({ usePostHog: jest.fn().mockReturnValue({ capture: jest.fn() }) }));
jest.mock('@/lib/game-sfx/play-game-sfx', () => ({
  ensureGameSfxReady: async () => {},
  playGameSfx: jest.fn(),
  playGameSfxSequence: jest.fn(),
}));

it('clears the source selection on Undo so the original move can be replayed', () => {
  jest.mocked(useReducedMotion).mockReturnValue(true);
  const lesson = getLesson('app-tools')!;
  const { result } = renderHook(() => useLessonSession(lesson));
  act(() => result.current.selectDecision('preview-hint'));
  act(() => result.current.advance());
  act(() => result.current.selectDecision('take-back'));
  act(() => result.current.advance());

  act(() => result.current.onPointPress(8));
  act(() => result.current.onPointPress(5));
  expect(result.current.awaitingUndo).toBe(true);
  expect(result.current.state.points[8]?.count).toBe(1);

  act(() => result.current.undoLastMove());
  expect(result.current.state.selectedPoint).toBeNull();
  expect(result.current.state.remainingDice).toEqual([3, 1]);
  expect(result.current.state.points[8]?.count).toBe(2);

  act(() => result.current.onPointPress(8));
  act(() => result.current.onPointPress(5));
  act(() => result.current.onPointPress(6));
  act(() => result.current.onPointPress(5));
  expect(result.current.stepComplete).toBe(true);
  expect(result.current.earnedStars).toBe(3);
});

it('reveals identify targets only after a hint or solve and counts each hint once', () => {
  const { result } = renderHook(() => useLessonSession(getLesson('goal-board')!));
  act(() => result.current.advance());
  expect(result.current.emphasisPoints).toBeUndefined();

  act(() => result.current.showHint());
  act(() => result.current.showHint());
  expect(result.current.emphasisPoints).toContain(6);
  expect(result.current.earnedStars).toBe(2);

  act(() => result.current.onPointPress(6));
  expect(result.current.stepComplete).toBe(true);
});
