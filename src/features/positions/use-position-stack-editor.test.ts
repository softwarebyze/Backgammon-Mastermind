import type { Position } from '@/lib/positions/position';
import { act, renderHook } from '@testing-library/react-native';
import { fitBoardToViewport } from '@/features/game/hooks/use-board-dimensions';
import { playGameSfx } from '@/lib/game-sfx/play-game-sfx';
import { hapticLight, hapticSelection, hapticWarning } from '@/lib/haptics';
import { newPosition } from '@/lib/positions/position';
import { setPositionStack } from '@/lib/positions/set-stack';
import { usePositionStackEditor } from './use-position-stack-editor';

jest.mock('@/lib/haptics', () => ({ hapticLight: jest.fn(), hapticSelection: jest.fn(), hapticWarning: jest.fn() }));
jest.mock('@/lib/game-sfx/play-game-sfx', () => ({ playGameSfx: jest.fn() }));

const dims = fitBoardToViewport(398, 470, { extraHeight: 36 });
const spacing = Math.min(dims.checkerSize - 2, (dims.pointHeight - dims.checkerSize) / 4);
/** The press height that grabs `count` checkers on a bottom point. */
function pressAt(count: number) {
  return dims.pointHeight - dims.checkerSize / 2 - (count - 1) * spacing;
}

beforeEach(() => jest.clearAllMocks());
afterEach(() => jest.restoreAllMocks());

function tallStack(): Position {
  // White: 12 on the 6-point, 3 on the 8-point.
  const p = newPosition(true);
  p.points[6] = { player: 'white', count: 12 };
  p.points[8] = { player: 'white', count: 3 };
  p.borneOff.white = 0;
  return p;
}

it('never cuts a stack taller than the point can draw on a plain press', () => {
  const onChange = jest.fn();
  const { result } = renderHook(() => usePositionStackEditor({ position: tallStack(), color: 'white', location: null, dimensions: dims, onLocation: jest.fn(), onChange, onBlocked: jest.fn() }));
  // A press near the base of the 6-point (a bottom point) derives a small count.
  act(() => result.current.onStart(6, dims.pointHeight - dims.checkerSize));
  act(() => result.current.onEnd(6, true));
  // The tap changes nothing: the 12-checker stack stays whole.
  expect(onChange).not.toHaveBeenCalled();
});

it('still sizes an ordinary stack to the press', () => {
  const onChange = jest.fn();
  const { result } = renderHook(() => usePositionStackEditor({ position: tallStack(), color: 'white', location: null, dimensions: dims, onLocation: jest.fn(), onChange, onBlocked: jest.fn() }));
  act(() => result.current.onStart(8, dims.pointHeight - dims.checkerSize / 2));
  expect(onChange.mock.lastCall![0].points[8]).toEqual({ player: 'white', count: 1 });
});

it('sizes a tall stack from the press once the finger moves', () => {
  const onChange = jest.fn();
  const { result } = renderHook(() => usePositionStackEditor({ position: tallStack(), color: 'white', location: null, dimensions: dims, onLocation: jest.fn(), onChange, onBlocked: jest.fn() }));
  act(() => result.current.onStart(6, dims.pointHeight - dims.checkerSize));
  act(() => result.current.onDelta(6, 0));
  const pressed = onChange.mock.lastCall![0].points[6].count;
  expect(pressed).toBeLessThan(12);
  // Dragging on from the press removes more, down to an empty point.
  act(() => result.current.onEnd(6, false, 15));
  expect(onChange.mock.lastCall![0].points[6].count).toBe(0);
});

it('clicks when a checker is added and ticks when one is removed', () => {
  let position = newPosition(true);
  const { result, rerender } = renderHook(
    ({ p }: { p: Position }) => usePositionStackEditor({ position: p, color: 'white', location: null, dimensions: dims, onLocation: jest.fn(), onChange: (next) => { position = next; }, onBlocked: jest.fn() }),
    { initialProps: { p: position } },
  );
  const stroke = (count: number) => {
    act(() => {
      result.current.onStart(6, pressAt(count));
      result.current.onEnd(6, true);
    });
    rerender({ p: position });
  };
  // Tap an empty point: one checker lands with the solid placement click.
  stroke(1);
  expect(hapticLight).toHaveBeenCalledTimes(1);
  expect(hapticSelection).not.toHaveBeenCalled();
  expect(playGameSfx).toHaveBeenLastCalledWith('place', 0.35);
  // Press a higher slot to grow the stack to three: one click per checker.
  stroke(3);
  expect(hapticLight).toHaveBeenCalledTimes(2);
  expect(hapticLight).toHaveBeenLastCalledWith(2);
  expect(playGameSfx).toHaveBeenLastCalledWith('place', 0.35);
  // Press a lower slot to lift checkers away: one softer tick per checker.
  stroke(1);
  expect(hapticSelection).toHaveBeenCalledTimes(1);
  expect(hapticSelection).toHaveBeenLastCalledWith(2);
  expect(playGameSfx).toHaveBeenLastCalledWith('bearOff', 0.35);
  // Accessible increments/decrements follow the same add/remove feedback.
  act(() => result.current.onAdjust(6, 1));
  expect(hapticLight).toHaveBeenCalledTimes(3);
  expect(hapticLight).toHaveBeenLastCalledWith(1);
  expect(playGameSfx).toHaveBeenLastCalledWith('place', 0.35);
  act(() => result.current.onAdjust(6, -1));
  expect(hapticSelection).toHaveBeenCalledTimes(2);
  expect(hapticSelection).toHaveBeenLastCalledWith(1);
  expect(playGameSfx).toHaveBeenLastCalledWith('bearOff', 0.35);
  // Settling on the same count stays silent.
  const sounds = jest.mocked(playGameSfx).mock.calls.length;
  stroke(1);
  expect(hapticLight).toHaveBeenCalledTimes(3);
  expect(hapticSelection).toHaveBeenCalledTimes(2);
  expect(playGameSfx).toHaveBeenCalledTimes(sounds);
  expect(hapticWarning).not.toHaveBeenCalled();
});

it('warns instead of clicking when a placement is blocked', () => {
  let position = setPositionStack(newPosition(true), 6, 'white', 15);
  const { result, rerender } = renderHook(
    ({ p }: { p: Position }) => usePositionStackEditor({ position: p, color: 'white', location: null, dimensions: dims, onLocation: jest.fn(), onChange: (next) => { position = next; }, onBlocked: jest.fn() }),
    { initialProps: { p: position } },
  );
  act(() => {
    result.current.onStart(6, pressAt(15));
    result.current.onDelta(6, -1);
  });
  rerender({ p: position });
  // Asking for a sixteenth checker is rejected with the warning haptic, not a click.
  expect(hapticWarning).toHaveBeenCalledTimes(1);
  expect(hapticLight).not.toHaveBeenCalled();
  expect(playGameSfx).toHaveBeenCalledTimes(1);
  expect(playGameSfx).toHaveBeenCalledWith('blocked', 0.35);
});

it('warns without clicking when a placement is only partly possible', () => {
  const position = tallStack();
  position.borneOff.white = 2;
  position.points[6] = { player: 'white', count: 1 };
  position.points[8] = { player: 'white', count: 12 };
  const { result } = renderHook(() => usePositionStackEditor({ position, color: 'white', location: null, dimensions: dims, onLocation: jest.fn(), onChange: jest.fn(), onBlocked: jest.fn() }));
  act(() => result.current.onStart(6, pressAt(1)));
  // Ask for five while only two checkers remain off-tray: the stack grows,
  // but the write is still a rejection, so it warns and never clicks.
  act(() => result.current.onDelta(6, -4));
  expect(hapticWarning).toHaveBeenCalledTimes(1);
  expect(hapticLight).not.toHaveBeenCalled();
  expect(hapticSelection).not.toHaveBeenCalled();
  expect(playGameSfx).toHaveBeenCalledTimes(1);
  expect(playGameSfx).toHaveBeenCalledWith('blocked', 0.35);
});

it('switches from removal ticks back to placement clicks when a drag reverses', () => {
  const position = setPositionStack(newPosition(true), 6, 'white', 5);
  const { result } = renderHook(() => usePositionStackEditor({ position, color: 'white', location: null, dimensions: dims, onLocation: jest.fn(), onChange: jest.fn(), onBlocked: jest.fn() }));
  act(() => result.current.onStart(6, pressAt(5)));
  act(() => result.current.onDelta(6, 2));
  expect(hapticSelection).toHaveBeenCalledTimes(1);
  expect(hapticSelection).toHaveBeenLastCalledWith(2);
  expect(hapticLight).not.toHaveBeenCalled();
  // Back up through the original count: adding is a click, not another tick.
  act(() => result.current.onDelta(6, 0));
  expect(hapticLight).toHaveBeenCalledTimes(1);
  expect(hapticLight).toHaveBeenLastCalledWith(2);
  act(() => result.current.onDelta(6, -2));
  expect(hapticLight).toHaveBeenCalledTimes(2);
  expect(hapticLight).toHaveBeenLastCalledWith(2);
  act(() => result.current.onCancel());
});

it('plays one quiet sound per stroke based on the net change', () => {
  const position = setPositionStack(newPosition(true), 6, 'white', 5);
  const { result } = renderHook(() => usePositionStackEditor({ position, color: 'white', location: null, dimensions: dims, onLocation: jest.fn(), onChange: jest.fn(), onBlocked: jest.fn() }));
  act(() => {
    result.current.onStart(6, pressAt(5));
    result.current.onDelta(6, 2);
    result.current.onDelta(6, 0);
    result.current.onDelta(6, -2);
    result.current.onEnd(6, false, -2);
  });
  // Several haptic ticks, but only one sound for the whole stroke.
  expect(hapticSelection).toHaveBeenCalled();
  expect(hapticLight).toHaveBeenCalled();
  expect(playGameSfx).toHaveBeenCalledTimes(1);
  expect(playGameSfx).toHaveBeenLastCalledWith('place', 0.35);
});

it('stays silent when a stroke returns to its starting count', () => {
  const position = setPositionStack(newPosition(true), 6, 'white', 5);
  const { result } = renderHook(() => usePositionStackEditor({ position, color: 'white', location: null, dimensions: dims, onLocation: jest.fn(), onChange: jest.fn(), onBlocked: jest.fn() }));
  act(() => {
    result.current.onStart(6, pressAt(5));
    result.current.onDelta(6, 2);
    result.current.onDelta(6, 0);
    result.current.onEnd(6, false, 0);
  });
  expect(playGameSfx).not.toHaveBeenCalled();
});
