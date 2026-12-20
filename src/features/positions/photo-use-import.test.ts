import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import type { BoardCalibration, BoardObservation } from '@/lib/board-vision/types';
import { act, renderHook } from '@testing-library/react-native';
import { loadDemoPhoto, pickBoardPhoto } from '@/lib/board-vision/load-photo';
import { locateBoard } from '@/lib/board-vision/locate-board';
import { overheadBoard } from '@/lib/board-vision/overhead';
import { recognizePhotoBoard } from '@/lib/board-vision/recognize-photo';
import { newPosition } from '@/lib/positions/position';
import { usePhotoImport } from './photo-use-import';

jest.mock('@/lib/board-vision/load-photo', () => ({ loadDemoPhoto: jest.fn(), pickBoardPhoto: jest.fn() }));
jest.mock('@/lib/board-vision/locate-board', () => ({ locateBoard: jest.fn() }));
jest.mock('@/lib/board-vision/overhead', () => ({ overheadBoard: jest.fn() }));
jest.mock('@/lib/board-vision/recognize-photo', () => ({
  hasCheckers: (observation: BoardObservation) => observation.checkers.length > 0
    || observation.bar.white + observation.bar.black > 0
    || observation.points.some(point => point.count > 0),
  recognizePhotoBoard: jest.fn(),
}));
jest.mock('@/lib/i18n', () => ({ translate: (key: string) => key }));

const photo: BoardPhoto = { uri: 'file:///photo.jpg', image: { width: 100, height: 100, data: new Uint8Array(40000) } };
const calibration: BoardCalibration = { corners: [{ x: 5, y: 3 }, { x: 95, y: 6 }, { x: 92, y: 90 }, { x: 6, y: 95 }], barRatio: 0.05 };
const position = newPosition();
const observation = { points: position.points, bar: position.bar, checkers: [{ center: { x: 5, y: 5 }, radiusX: 3, radiusY: 3, player: 'white' as const, point: 6, support: 0.8 }], reviewRequired: true as const };
const empty = { ...observation, points: observation.points.map(() => ({ player: null, count: 0 })), bar: { white: 0, black: 0 }, checkers: [] };

beforeEach(() => {
  jest.resetAllMocks();
  jest.mocked(loadDemoPhoto).mockResolvedValue(photo);
  jest.mocked(pickBoardPhoto).mockResolvedValue(photo);
  jest.mocked(locateBoard).mockReturnValue(calibration);
  jest.mocked(overheadBoard).mockReturnValue(undefined);
  jest.mocked(recognizePhotoBoard).mockReturnValue(observation);
});

it.each(['demo', 'library', 'camera'] as const)('reads a %s image without requesting any corner taps', async (source) => {
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load(source));
  expect(locateBoard).toHaveBeenCalledWith(photo.image, expect.any(Function));
  expect(recognizePhotoBoard).toHaveBeenCalledWith(photo.image, calibration);
  expect(result.current.observation).toBe(observation);
  expect(result.current.busy).toBe(false);
});

it('routes a detected overhead board through the model first', async () => {
  const overheadCalibration = { ...calibration, barRatio: 0.08 };
  const overheadObservation = { ...observation };
  jest.mocked(overheadBoard).mockReturnValue({ calibration: overheadCalibration, observation: overheadObservation });
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('library'));
  expect(overheadBoard).toHaveBeenCalledWith(photo.image);
  expect(recognizePhotoBoard).toHaveBeenCalledWith(photo.image, overheadCalibration);
  expect(locateBoard).not.toHaveBeenCalled();
  expect(result.current.observation).toBe(observation);
});

it('falls back to the overhead reading when the model finds nothing', async () => {
  const overheadCalibration = { ...calibration, barRatio: 0.08 };
  const overheadObservation = { ...observation };
  jest.mocked(overheadBoard).mockReturnValue({ calibration: overheadCalibration, observation: overheadObservation });
  jest.mocked(recognizePhotoBoard).mockReturnValue(empty);
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('library'));
  expect(recognizePhotoBoard).toHaveBeenCalledWith(photo.image, overheadCalibration);
  expect(result.current.observation).toBe(overheadObservation);
  expect(result.current.error).toBe('');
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
  jest.mocked(recognizePhotoBoard).mockReturnValueOnce(empty);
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
  expect(recognizePhotoBoard).toHaveBeenLastCalledWith(photo.image, adjusted);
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
  expect(recognizePhotoBoard).not.toHaveBeenCalled();
});

it('allows a full-frame screenshot or adjusted crop when the locator abstains', async () => {
  jest.mocked(locateBoard).mockReturnValue(undefined);
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('library'));
  expect(result.current.observation).toBeNull();
  expect(result.current.calibration!.corners).toEqual([{ x: 0, y: 0 }, { x: 99, y: 0 }, { x: 99, y: 99 }, { x: 0, y: 99 }]);
  expect(recognizePhotoBoard).not.toHaveBeenCalled();
  await act(() => result.current.recognize());
  expect(result.current.observation).toBe(observation);
});

it('reports a blank reading instead of importing an empty board', async () => {
  jest.mocked(recognizePhotoBoard).mockReturnValue(empty);
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('demo'));
  expect(result.current.observation).toBeNull();
  expect(result.current.error).toBe('positions.photo.no_checkers');
});
