import type { BoardCorners, BoardObservation } from '@/lib/board-vision/types';
import { fireEvent, render, screen } from '@testing-library/react-native';
import { newPosition } from '@/lib/positions/position';
import { PhotoReview } from './photo-review';

jest.mock('@expo/vector-icons/Feather', () => () => null);

jest.mock('@/lib/i18n', () => ({ translate: (key: string) => key, getLayoutIsRTL: () => false }));

const source = { photo: { uri: 'file:///board.jpg', image: { width: 100, height: 100, data: new Uint8Array(40000) } }, crop: { corners: [{ x: 0, y: 0 }, { x: 99, y: 0 }, { x: 99, y: 99 }, { x: 0, y: 99 }] as BoardCorners, barRatio: 0.08 } };

function observation(): BoardObservation {
  const p = newPosition();
  return { points: p.points, bar: p.bar, checkers: [], reviewRequired: true };
}

it('requires an explicit turn selection and confirmation before importing', () => {
  const onImport = jest.fn();
  render(<PhotoReview source={source} observation={observation()} onImport={onImport} onRecalibrate={jest.fn()} />);
  expect(screen.getByTestId('photo-use-position')).toBeDisabled();
  fireEvent.press(screen.getByTestId('photo-confirm'));
  expect(screen.getByTestId('photo-use-position')).toBeDisabled();
  fireEvent.press(screen.getByTestId('photo-turn-black'));
  expect(screen.getByTestId('photo-use-position')).toBeDisabled();
  fireEvent.press(screen.getByTestId('photo-confirm'));
  fireEvent.press(screen.getByTestId('photo-use-position'));
  expect(onImport).toHaveBeenCalledWith(expect.objectContaining({ currentPlayer: 'black', dice: [0, 0], borneOff: { white: 0, black: 0 } }));
});

it('resets confirmation after count edits and keeps the original observation immutable', () => {
  const original = observation();
  const snapshot = JSON.stringify(original);
  render(<PhotoReview source={source} observation={original} onImport={jest.fn()} onRecalibrate={jest.fn()} />);
  fireEvent.press(screen.getByTestId('photo-turn-white'));
  fireEvent.press(screen.getByTestId('photo-confirm'));
  fireEvent.press(screen.getByTestId('photo-original'));
  expect(screen.getByTestId('photo-plus')).toBeTruthy();
  fireEvent.press(screen.getByTestId('photo-board'));
  expect(screen.getByTestId('photo-use-position')).toBeEnabled();
  fireEvent.press(screen.getByTestId('photo-correct'));
  fireEvent.changeText(screen.getByTestId('photo-point-count'), '1');
  expect(screen.getByTestId('photo-use-position')).toBeDisabled();
  expect(JSON.stringify(original)).toBe(snapshot);
});

it('blocks extra checkers and lets the user correct the count', () => {
  const original = observation();
  original.bar.white = 2;
  render(<PhotoReview source={source} observation={original} onImport={jest.fn()} onRecalibrate={jest.fn()} />);
  expect(screen.queryByTestId('photo-confirm')).toBeNull();
  expect(screen.getByTestId('photo-use-position')).toBeDisabled();
  fireEvent.press(screen.getByTestId('photo-correct'));
  fireEvent.changeText(screen.getByTestId('photo-bar-white'), '0');
  expect(screen.getByTestId('photo-confirm')).toBeTruthy();
});

it('requires explicit correction of every conflicting point, even when totals are valid', () => {
  const original = { ...observation(), conflicts: [1, 2] };
  render(<PhotoReview source={source} observation={original} onImport={jest.fn()} onRecalibrate={jest.fn()} />);
  expect(screen.getByTestId('photo-conflicts')).toBeTruthy();
  expect(screen.queryByTestId('photo-confirm')).toBeNull();
  fireEvent.press(screen.getByTestId('photo-correct'));
  fireEvent.changeText(screen.getByTestId('photo-point-count'), '2');
  expect(screen.queryByTestId('photo-confirm')).toBeNull();
  fireEvent.press(screen.getByTestId('photo-point-next'));
  fireEvent.changeText(screen.getByTestId('photo-point-count'), '0');
  expect(screen.queryByTestId('photo-conflicts')).toBeNull();
  expect(screen.getByTestId('photo-confirm')).toBeTruthy();
});

it('opens the tapped stack for correction and updates only that point', () => {
  const onImport = jest.fn();
  render(<PhotoReview source={source} observation={observation()} onImport={onImport} onRecalibrate={jest.fn()} />);
  fireEvent.press(screen.getByTestId('point-13'));
  expect(screen.getByTestId('photo-point-count').props.value).toBe('5');
  fireEvent.changeText(screen.getByTestId('photo-point-count'), '4');
  fireEvent.press(screen.getByTestId('photo-turn-white'));
  fireEvent.press(screen.getByTestId('photo-confirm'));
  fireEvent.press(screen.getByTestId('photo-use-position'));
  const expected = observation().points;
  expected[13] = { player: 'white', count: 4 };
  expect(onImport).toHaveBeenCalledWith(expect.objectContaining({ points: expected }));
});

it('explains incomplete counts until the missing stack is restored', () => {
  const original = observation();
  original.points[13]!.count--;
  render(<PhotoReview source={source} observation={original} onImport={jest.fn()} onRecalibrate={jest.fn()} />);
  expect(screen.getByTestId('photo-missing')).toBeTruthy();
  fireEvent.press(screen.getByTestId('point-13'));
  fireEvent.changeText(screen.getByTestId('photo-point-count'), '5');
  expect(screen.queryByTestId('photo-missing')).toBeNull();
});

it('requires complete dice and a cube owner before applying a corrected roll and stakes', () => {
  const onImport = jest.fn();
  render(<PhotoReview source={source} observation={observation()} onImport={onImport} onRecalibrate={jest.fn()} />);
  const tap = (id: string) => fireEvent.press(screen.getByTestId(`photo-${id}`));
  tap('turn-black');
  tap('dice');
  tap('die-0-1');
  expect(screen.queryByTestId('photo-confirm')).toBeNull();
  tap('die-1-6');
  tap('options-done');
  tap('confirm');
  expect(screen.getByTestId('photo-analyze')).toBeEnabled();
  tap('cube');
  tap('cube-2');
  expect(screen.queryByTestId('photo-confirm')).toBeNull();
  tap('owner-black');
  tap('options-done');
  expect(screen.getByTestId('photo-use-position')).toBeDisabled();
  tap('confirm');
  tap('use-position');
  expect(onImport).toHaveBeenCalledWith(expect.objectContaining({
    dice: [1, 6],
    context: expect.objectContaining({ cubeOwner: 'black', turnOwner: 'black', cubeExponent: 2 }),
  }));
});

it('updates the bar from the stepper and requires another review after a correction', () => {
  render(<PhotoReview source={source} observation={observation()} onImport={jest.fn()} onRecalibrate={jest.fn()} />);
  const tap = (id: string) => fireEvent.press(screen.getByTestId(`photo-${id}`));
  tap('turn-white');
  tap('confirm');
  tap('correct');
  expect(screen.getByTestId('photo-bar-minus-black')).toBeDisabled();
  tap('bar-plus-black');
  expect(screen.queryByTestId('photo-confirm')).toBeNull();
  tap('bar-minus-black');
  expect(screen.getByTestId('photo-confirm')).toBeTruthy();
  expect(screen.getByTestId('photo-use-position')).toBeDisabled();
});

it('opens detected positions on the game board and keeps edits when comparing the photo', () => {
  const detected = observation();
  detected.checkers.push({ point: 13, center: { x: 5, y: 5 }, radiusX: 4, radiusY: 4, support: 1, player: 'white' });
  render(<PhotoReview source={source} observation={detected} onImport={jest.fn()} onRecalibrate={jest.fn()} />);
  expect(screen.getByTestId('photo-reconstructed')).toBeVisible();
  expect(screen.queryByTestId('photo-source')).toBeNull();
  fireEvent.press(screen.getByTestId('point-13'));
  fireEvent.press(screen.getByTestId('photo-decrement'));
  fireEvent.press(screen.getByTestId('photo-original'));
  expect(screen.getByTestId('photo-source')).toBeTruthy();
  fireEvent.press(screen.getByTestId('photo-board'));
  expect(screen.getByTestId('photo-point-count').props.value).toBe('4');
});

it('opens the bar editor directly on the board and closes it without leaving review', () => {
  render(<PhotoReview source={source} observation={observation()} onImport={jest.fn()} onRecalibrate={jest.fn()} />);
  fireEvent.press(screen.getByTestId('board-bar'));
  fireEvent.press(screen.getByTestId('photo-bar-plus-black'));
  expect(screen.getByTestId('photo-bar-black').props.value).toBe('1');
  fireEvent.press(screen.getByTestId('photo-bar-done'));
  expect(screen.queryByTestId('photo-bar-black')).toBeNull();
  expect(screen.getByTestId('photo-reconstructed')).toBeVisible();
});
