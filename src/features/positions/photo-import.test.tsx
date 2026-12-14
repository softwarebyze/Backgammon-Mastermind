import { fireEvent, fireEventAsync, render, screen } from '@testing-library/react-native';
import { Platform } from 'react-native';
import { pickBoardPhoto } from '@/lib/board-vision/load-photo';
import { newPosition } from '@/lib/positions/position';
import { PhotoImport } from './photo-import';
import { usePositionHistory } from './use-position-history';
import { usePositionPhoto } from './use-position-photo';

function Sources({ onImport }: { onImport: () => void }) {
  const history = usePositionHistory(newPosition);
  const session = usePositionPhoto(history, onImport);
  return <PhotoImport session={session} point={1} setPoint={jest.fn()} />;
}

jest.mock('@expo/vector-icons/Feather', () => () => null);
jest.mock('@/lib/board-vision/load-photo', () => ({ pickBoardPhoto: jest.fn() }));
jest.mock('@/lib/i18n', () => ({ translate: (key: string) => key, getLayoutIsRTL: () => false }));

afterEach(() => {
  jest.restoreAllMocks();
  jest.resetAllMocks();
});

it('opens the combined browser picker in one tap and allows retry after dismissal', async () => {
  jest.replaceProperty(Platform, 'OS', 'web');
  const onImport = jest.fn();
  const pick = jest.mocked(pickBoardPhoto);
  pick.mockImplementationOnce(() => new Promise(() => {})).mockResolvedValueOnce(null);
  render(<Sources onImport={onImport} />);
  expect(screen.queryByTestId('photo-camera')).toBeNull();
  const button = screen.getByLabelText('positions.photo.title');
  fireEvent.press(button);
  expect(pick).toHaveBeenCalledWith('library', expect.any(Function));
  expect(screen.queryByText('positions.photo.processing')).toBeNull();
  expect(button).toBeEnabled();
  await fireEventAsync.press(button);
  expect(pick).toHaveBeenCalledTimes(2);
  expect(screen.queryByTestId('photo-error')).toBeNull();
  expect(onImport).not.toHaveBeenCalled();
});

it('keeps direct camera and library actions available on native', async () => {
  jest.mocked(pickBoardPhoto).mockResolvedValue(null);
  render(<Sources onImport={jest.fn()} />);
  for (const source of ['camera', 'library']) {
    await fireEventAsync.press(screen.getByTestId(`photo-${source}`));
    expect(pickBoardPhoto).toHaveBeenLastCalledWith(source, expect.any(Function));
  }
  expect(screen.getByTestId('photo-demo')).toBeEnabled();
});
