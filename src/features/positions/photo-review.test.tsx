import type { BoardObservation } from '@/lib/board-vision/types';
import { act, fireEvent, render, renderHook, screen } from '@testing-library/react-native';
import { Animated } from 'react-native';
import { loadDemoPhoto } from '@/lib/board-vision/load-photo';
import { overheadBoard } from '@/lib/board-vision/overhead';
import { newPosition } from '@/lib/positions/position';
import { PhotoBlend } from './photo-blend';
import { PhotoReview } from './photo-review';
import { usePositionHistory } from './use-position-history';
import { usePositionPhoto } from './use-position-photo';

jest.mock('@expo/vector-icons/Feather', () => () => null);
jest.mock('@/lib/i18n', () => ({ translate: (key: string) => key, getLayoutIsRTL: () => false }));
jest.mock('@/lib/board-vision/load-photo', () => ({ loadDemoPhoto: jest.fn() }));
jest.mock('@/lib/board-vision/overhead', () => ({ overheadBoard: jest.fn() }));
jest.mock('@/lib/board-vision/photo-details', () => ({ photoDetails: () => ({ dice: [{ value: 1 }, { value: 6 }] }) }));

async function setup(overrides: Partial<BoardObservation> = {}) {
  const { points, bar } = newPosition();
  const observation = { points, bar, reviewRequired: true as const, checkers: [], ...overrides };
  jest.mocked(loadDemoPhoto).mockResolvedValue({ uri: 'demo', image: { width: 64, height: 64, data: new Uint8Array(64 * 64 * 4) } });
  jest.mocked(overheadBoard).mockReturnValue({ observation, calibration: { corners: [{ x: 0, y: 0 }, { x: 63, y: 0 }, { x: 63, y: 63 }, { x: 0, y: 63 }], barRatio: 0.1 } });
  const { result } = renderHook(() => {
    const history = usePositionHistory(() => ({ ...newPosition(true), currentPlayer: 'black' as const, context: { ...newPosition().context, turnOwner: 'black' as const, matchLength: 7 } }));
    const session = usePositionPhoto(history, jest.fn());
    return { session, history };
  });
  await act(() => result.current.session.scan.load('demo'));
  return result;
}

it('uses the existing turn and match, reads dice, and undoes the import as one edit', async () => {
  const result = await setup();
  expect(result.current.history.position).toMatchObject({ currentPlayer: 'black', dice: [1, 6], context: { matchLength: 7 }, borneOff: { white: 0, black: 0 } });
  render(<PhotoReview session={result.current.session} onCrop={jest.fn()} point={1} setPoint={jest.fn()} />);
  expect(screen.queryByTestId('photo-confirm')).toBeNull();
  expect(screen.queryByTestId('photo-cube')).toBeNull();
  fireEvent.press(screen.getByTestId('photo-more'));
  fireEvent.press(screen.getByTestId('photo-mirror'));
  expect(result.current.session.review?.mapping[13]).toBe(24);
  expect(result.current.history.position.points[24]).toEqual(newPosition().points[13]);
  act(() => result.current.history.undo());
  expect(result.current.session.review?.mapping[13]).toBe(13);
  act(() => result.current.history.undo());
  expect(result.current.history.position.borneOff.white).toBe(15);
  expect(result.current.session.scan.photo).toBeNull();
});

it('keeps excess and conflicting counts out of the live editor until corrected', async () => {
  const result = await setup({ conflicts: [6], bar: { white: 1, black: 0 } });
  expect(result.current.history.canUndo).toBe(false);
  const draft = result.current.session.pending!.draft;
  act(() => result.current.session.correct({ ...draft, conflicts: [] }));
  expect(result.current.history.canUndo).toBe(false);
  act(() => result.current.session.correct({ ...draft, conflicts: [], bar: { white: 0, black: 0 } }));
  expect(result.current.session.pending).toBeUndefined();
  expect(result.current.history.position.points).toEqual(newPosition().points);
});

it('blends continuously and supports accessible adjustments and both endpoints', () => {
  const opacity = new Animated.Value(0);
  render(<PhotoBlend opacity={opacity} />);
  const slider = screen.getByTestId('photo-slider');
  fireEvent(slider, 'layout', { nativeEvent: { layout: { width: 124 } } });
  fireEvent(slider, 'responderGrant', { nativeEvent: { pageX: 162, locationX: 62 } });
  expect(slider.props.accessibilityValue.now).toBe(50);
  fireEvent(slider, 'responderMove', { nativeEvent: { pageX: 187 } });
  expect(slider.props.accessibilityValue.now).toBe(75);
  fireEvent.press(screen.getByTestId('photo-original'));
  expect(slider.props.accessibilityValue.now).toBe(100);
  fireEvent(slider, 'accessibilityAction', { nativeEvent: { actionName: 'decrement' } });
  expect(slider.props.accessibilityValue.now).toBe(90);
  fireEvent.press(screen.getByTestId('photo-board'));
  expect(slider.props.accessibilityValue.now).toBe(0);
});

it('keeps the slider in sync after rotating the device during comparison', () => {
  const opacity = new Animated.Value(0.6);
  render(<PhotoBlend opacity={opacity} />);
  expect(screen.getByTestId('photo-slider').props.accessibilityValue.now).toBe(60);
});
