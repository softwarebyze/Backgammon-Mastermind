import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import type { BoardCalibration } from '@/lib/board-vision/types';
import { act, renderHook } from '@testing-library/react-native';
import { loadDemoPhoto, pickBoardPhoto } from '@/lib/board-vision/load-photo';
import { locateBoard } from '@/lib/board-vision/locate-board';
import { overheadBoard } from '@/lib/board-vision/overhead';
import { recognizeWithReader } from '@/lib/board-vision/reader';
import { newPosition } from '@/lib/positions/position';
import { usePhotoImport } from './photo-use-import';

jest.mock('@/lib/board-vision/load-photo', () => ({ loadDemoPhoto: jest.fn(), pickBoardPhoto: jest.fn() }));
jest.mock('@/lib/board-vision/locate-board', () => ({ locateBoard: jest.fn() }));
jest.mock('@/lib/board-vision/overhead', () => ({ overheadBoard: jest.fn() }));
jest.mock('@/lib/board-vision/reader', () => ({ recognizeWithReader: jest.fn() }));
jest.mock('@/lib/i18n', () => ({ translate: (key: string) => key }));

const photo: BoardPhoto = { uri: 'file:///photo.jpg', image: { width: 100, height: 100, data: new Uint8Array(40000) } };
const calibration: BoardCalibration = { corners: [{ x: 5, y: 3 }, { x: 95, y: 6 }, { x: 92, y: 90 }, { x: 6, y: 95 }], barRatio: 0.05 };
const position = newPosition();
const observation = { points: position.points, bar: position.bar, checkers: [{ center: { x: 5, y: 5 }, radiusX: 3, radiusY: 3, player: 'white' as const, point: 6, support: 0.8 }], reviewRequired: true as const };

beforeEach(() => {
  jest.resetAllMocks();
  jest.mocked(loadDemoPhoto).mockResolvedValue(photo);
  jest.mocked(pickBoardPhoto).mockResolvedValue(photo);
  jest.mocked(locateBoard).mockReturnValue(calibration);
  jest.mocked(recognizeWithReader).mockReturnValue(observation);
});

it.each(['demo', 'library', 'camera'] as const)('reads a %s image without requesting any corner taps', async (source) => {
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load(source));
  expect(locateBoard).toHaveBeenCalledWith(photo.image, expect.any(Function));
  expect(recognizeWithReader).toHaveBeenCalledWith('classical', photo.image, calibration);
  expect(result.current.observation).toBe(observation);
  expect(result.current.busy).toBe(false);
});

it('preserves the existing review when library selection is cancelled', async () => {
  jest.mocked(pickBoardPhoto).mockResolvedValue(null);
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('demo'));
  await act(() => result.current.load('library'));
  expect(result.current.photo).toBe(photo);
  expect(result.current.observation).toBe(observation);
  expect(result.current.busy).toBe(false);
});

it('surfaces load failures and clears the busy state', async () => {
  jest.mocked(pickBoardPhoto).mockRejectedValue(new Error('Permission denied'));
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('camera'));
  expect(result.current.error).toBe('positions.photo.load_error');
  expect(result.current.photo).toBeNull();
  expect(result.current.busy).toBe(false);
});

it('preserves review and edits when cancelling and only replaces them on successful re-read', async () => {
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('library'));
  const adjusted = { ...calibration, barRatio: 0.12 };
  const revision = result.current.revision;
  act(() => result.current.recalibrate());
  act(() => result.current.adjust(adjusted));
  expect(result.current.editing).toBe(true);
  jest.mocked(recognizeWithReader).mockReturnValueOnce({ ...observation, checkers: [] });
  await act(() => result.current.recognize());
  expect(result.current.editing).toBe(true);
  act(() => result.current.cancelAdjustment());
  expect(result.current.calibration).toBe(calibration);
  expect(result.current.observation).toBe(observation);
  expect(result.current.revision).toBe(revision);
  expect(result.current.editing).toBe(false);
  act(() => result.current.recalibrate());
  act(() => result.current.adjust(adjusted));
  await act(() => result.current.recognize());
  expect(recognizeWithReader).toHaveBeenLastCalledWith('classical', photo.image, adjusted);
  expect(result.current.revision).toBe(revision + 1);
  expect(result.current.editing).toBe(false);
});

it('suggests an uncertain crop without silently accepting it', async () => {
  jest.mocked(locateBoard).mockImplementation((_, suggest) => {
    suggest?.(calibration);
    return undefined;
  });
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('library'));
  expect(result.current.calibration).toBe(calibration);
  expect(result.current.editing).toBe(true);
  expect(recognizeWithReader).not.toHaveBeenCalled();
});

it('allows a full-frame screenshot or adjusted crop when the locator abstains', async () => {
  jest.mocked(locateBoard).mockReturnValue(undefined);
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('library'));
  expect(result.current.observation).toBeNull();
  expect(result.current.calibration!.corners).toEqual([{ x: 0, y: 0 }, { x: 99, y: 0 }, { x: 99, y: 99 }, { x: 0, y: 99 }]);
  expect(recognizeWithReader).not.toHaveBeenCalled();
  await act(() => result.current.recognize());
  expect(result.current.observation).toBe(observation);
});

it('reports a blank reading instead of importing an empty board', async () => {
  jest.mocked(recognizeWithReader).mockReturnValue({ ...observation, checkers: [] });
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('demo'));
  expect(result.current.observation).toBeNull();
  expect(result.current.error).toBe('positions.photo.no_checkers');
});

it('uses the overhead shortcut for the default classic reader', async () => {
  jest.mocked(overheadBoard).mockReturnValue({ calibration, observation });
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('demo'));
  expect(result.current.reader).toBe('classical');
  expect(result.current.observation).toBe(observation);
  expect(recognizeWithReader).not.toHaveBeenCalled();
});

it('reviews stack counts without individual checker detections or the overhead shortcut', async () => {
  const stacks = { ...observation, checkers: [] };
  jest.mocked(recognizeWithReader).mockReturnValue(stacks);
  const { result } = renderHook(usePhotoImport);
  act(() => result.current.chooseReader('stack'));
  await act(() => result.current.load('demo'));
  expect(overheadBoard).not.toHaveBeenCalled();
  expect(recognizeWithReader).toHaveBeenCalledWith('stack', photo.image, calibration);
  expect(result.current.observation).toBe(stacks);
  expect(result.current.editing).toBe(false);
  expect(result.current.error).toBe('');
});

it('keeps the crop editable after a stack recognition error', async () => {
  jest.mocked(recognizeWithReader).mockImplementationOnce(() => {
    throw new Error('Unreadable stacks');
  });
  const { result } = renderHook(usePhotoImport);
  act(() => result.current.chooseReader('stack'));
  await act(() => result.current.load('demo'));
  expect(result.current.error).toBe('positions.photo.recognition_error');
  expect(result.current.observation).toBeNull();
  expect(result.current.editing).toBe(true);
  expect(result.current.busy).toBe(false);
  act(() => result.current.chooseReader('classical'));
  await act(() => result.current.recognize());
  expect(recognizeWithReader).toHaveBeenLastCalledWith('classical', photo.image, calibration);
  expect(result.current.observation).toBe(observation);
  expect(loadDemoPhoto).toHaveBeenCalledTimes(1);
});
