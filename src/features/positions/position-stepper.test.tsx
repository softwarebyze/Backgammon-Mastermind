import { fireEvent, render, screen } from '@testing-library/react-native';
import { PositionStepper } from './position-stepper';

jest.mock('@/lib/haptics', () => ({ hapticSelection: jest.fn() }));

it('keeps minus and plus within the score range', () => {
  const change = jest.fn();
  const { rerender } = render(<PositionStepper label="Score" testID="s" value={0} min={0} max={2} onChange={change} />);
  expect(screen.getByTestId('s').props.accessibilityLabel).toBe('Score: 0');
  expect(screen.getByTestId('s-lower')).toBeDisabled();
  fireEvent.press(screen.getByTestId('s-higher'));
  expect(change).toHaveBeenLastCalledWith(1);
  rerender(<PositionStepper label="Score" testID="s" value={2} min={0} max={2} onChange={change} />);
  expect(screen.getByTestId('s-higher')).toBeDisabled();
});

it('supports screen-reader increments and decrements without going past the target', () => {
  const change = jest.fn();
  render(<PositionStepper label="Score" testID="s" value={4} min={0} max={4} onChange={change} />);
  fireEvent(screen.getByTestId('s'), 'accessibilityAction', { nativeEvent: { actionName: 'increment' } });
  expect(change).not.toHaveBeenCalled();
  fireEvent(screen.getByTestId('s'), 'accessibilityAction', { nativeEvent: { actionName: 'decrement' } });
  expect(change).toHaveBeenCalledWith(3);
});
